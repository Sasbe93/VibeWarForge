#!/usr/bin/env python3
"""Co-located placement check: catches stacked resource buildings, buildings, or units at the same coordinates.

Rules (war3mapUnits.doo plus literal CreateUnit placements in war3map.j):
  colocated_resource  FAIL: two resource buildings (ngol, ugol, egol or custom copies) within 64 world units
                      without an explicit RemoveUnit swap in script or COLOCATED_OK.
  colocated_building  FAIL: two buildings within 32 world units (excluding Aloc helper dummies).
  colocated_unit      WARN: two non-building non-Aloc units of the same owner within 16 world units.
Exemption: 'COLOCATED_OK <x,y> :: <reason>' (4+ words) downgrades FAIL to WARN.
Usage: check_colocated.py MAP.w3x [...]   Exit 1 on FAIL."""
import glob
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'wc3')]

from w3common import open_map
from check_ability_balance import objs_lv
import stockunits as SU
import w3parse

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")
RESOURCE_BLDGS = {'ngol', 'ugol', 'egol'}


def _first(md, fid, default=None):
    d = md.get(fid)
    if not d:
        return default
    return d[0] if 0 in d else d[min(d)]


def _exemptions(notes_text):
    out = []
    for m in re.finditer(r'\bCOLOCATED_OK:?\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(3).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out.append((float(m.group(1)), float(m.group(2)), reason))
    return out


def _is_exempt(x, y, exemptions):
    for ex, ey, reason in exemptions:
        if math.hypot(x - ex, y - ey) <= 128.0:
            return reason
    return None


def check_data(units, w3u_objs=None, jass_text='', notes_text='', stock_bal=None, stock_abil=None):
    """units: list of dicts {id, x, y, o, src}. Returns (fails, warns, info, checked)."""
    w3u_objs = w3u_objs or {}
    bal = SU.load()['bal'] if stock_bal is None else stock_bal
    uab = SU.load()['abil'] if stock_abil is None else stock_abil
    exempt = _exemptions(notes_text)
    has_remove_swap = bool(re.search(r'\bRemoveUnit\b', jass_text or ''))

    def base_of(u):
        return w3u_objs[u][0] if u in w3u_objs else u

    def is_helper(u):
        b = base_of(u)
        md = w3u_objs.get(u, (b, {}))[1]
        ab = str(_first(md, 'uabi', uab.get(b, {}).get('abilList', '')) or '')
        return 'Aloc' in [a.strip() for a in ab.split(',')]

    def is_resource(u):
        return base_of(u) in RESOURCE_BLDGS

    def is_building(u):
        b = base_of(u)
        if b in RESOURCE_BLDGS:
            return True
        md = w3u_objs.get(u, (b, {}))[1]
        ub = _first(md, 'ubdg', None)
        if ub is not None:
            return int(ub) == 1
        # Stock heuristic: buildings have pathTex or isbldg in unitbalance/unitdata
        return str(bal.get(b, {}).get('defType', '')).lower() == 'fort'

    pts = [u for u in units if u['id'] != 'sloc' and not is_helper(u['id'])]
    fails, warns, info = [], [], []
    seen_pairs = set()

    for i in range(len(pts)):
        a = pts[i]
        for j in range(i + 1, len(pts)):
            b = pts[j]
            d = math.hypot(a['x'] - b['x'], a['y'] - b['y'])
            if d > 64.0:
                continue
            key = (i, j)
            if key in seen_pairs:
                continue
            seen_pairs.add(key)
            mx, my = (a['x'] + b['x']) / 2, (a['y'] + b['y']) / 2
            ex = _is_exempt(mx, my, exempt)

            if is_resource(a['id']) and is_resource(b['id']):
                # Scripted replacement of ngol with ugol after RemoveUnit is intentional
                if (a.get('src') == 'script' or b.get('src') == 'script') and has_remove_swap and {base_of(a['id']), base_of(b['id'])} == {'ngol', 'ugol'}:
                    info.append(f'OK resource swap ngol/ugol near ({mx:.0f},{my:.0f}) with RemoveUnit in script')
                    continue
                msg = f'resource buildings {a["id"]} and {b["id"]} overlap at ({mx:.0f}, {my:.0f}) (dist={d:.1f} wu)'
                if ex:
                    warns.append(f'WARN colocated_resource (COLOCATED_OK): {msg} - {ex}')
                else:
                    fails.append(f'FAIL colocated_resource: {msg} (remove duplicate or COLOCATED_OK {mx:.0f},{my:.0f} :: <reason>)')
            elif is_building(a['id']) and is_building(b['id']) and d <= 32.0:
                msg = f'buildings {a["id"]} and {b["id"]} overlap at ({mx:.0f}, {my:.0f}) (dist={d:.1f} wu)'
                if ex:
                    warns.append(f'WARN colocated_building (COLOCATED_OK): {msg} - {ex}')
                else:
                    fails.append(f'FAIL colocated_building: {msg} (separate or COLOCATED_OK {mx:.0f},{my:.0f} :: <reason>)')
            elif not is_building(a['id']) and not is_building(b['id']) and a['o'] == b['o'] and d <= 16.0:
                warns.append(f'WARN colocated_unit: units {a["id"]} and {b["id"]} (P{a["o"]}) overlap at ({mx:.0f}, {my:.0f}) (dist={d:.1f} wu)')

    return fails, warns, info, len(pts)


def check_map(path):
    m, names = open_map(path)
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    w3u = objs_lv(m.read('war3map.w3u'), False) if 'war3map.w3u' in names else {}
    units = []
    if 'war3mapUnits.doo' in names:
        for u in w3parse.units(m.read('war3mapUnits.doo')):
            units.append(dict(id=u['id'], x=u['x'], y=u['y'], o=u['o'], src='doo'))
    doo_keys = {(u['id'], u['o'], round(u['x']), round(u['y'])) for u in units}
    init_spans = [(fm.start(), fm.end()) for fm in re.finditer(
        r'^function\s+(CreateAll(?:Units)?|CreatePlayer\w+|CreateNeutral\w+)\b.*?^endfunction\b', j, re.S | re.M)]
    for mm in re.finditer(r"CreateUnit\w*\(\s*Player\((\d+)\)\s*,\s*'(\w{4})'\s*,\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)", j):
        uid, own, x, y = mm.group(2), int(mm.group(1)), float(mm.group(3)), float(mm.group(4))
        in_init = any(a <= mm.start() < b for a, b in init_spans)
        if in_init and (uid, own, round(x), round(y)) in doo_keys:
            continue  # serialized copy of the same preplaced war3mapUnits.doo unit
        units.append(dict(id=uid, x=x, y=y, o=own, src='script'))
    return check_data(units, w3u, j, notes)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT colocated ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} placement(s) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
