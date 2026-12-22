#!/usr/bin/env python3
"""Main-base resource count check (WARN only, never FAIL).

Emits a WARN when the player's main base has 2 or more gold mines (ngol, ugol Haunted Gold Mine,
egol Entangled Gold Mine, or custom copies thereof) within 2500 world units of the player's
start location (sloc, owner 0) or fallback main town hall, unless the Design Note justifies it
with 'MAIN_BASE_RESOURCES: <reason>' (4+ words).
Radius 2500 wu matches check_gold_mines.py.
Applies to missions, campaigns, and all other maps. Always exits 0.
Usage: check_main_base_resources.py MAP.w3x [...]"""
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
import w3parse

MAIN_BASE_RADIUS = 2500.0
THRESHOLD = 2
GOLD_MINES = {'ngol', 'ugol', 'egol'}
HALLS = {'htow', 'hkee', 'hcas', 'ogre', 'ostr', 'ofrt', 'unpl', 'unp1', 'unp2', 'etol', 'etoa', 'etoe'}
OK_WORD = re.compile(r"[A-Za-z][\w'-]+")


def _justification(notes_text):
    m = re.search(r'^\s*MAIN_BASE_RESOURCES:\s*(.*)$', notes_text or '', re.M)
    if not m:
        return None
    reason = m.group(1).strip()
    if '<' in reason or len(OK_WORD.findall(reason)) < 4:
        return None
    return reason


def check_data(units, w3u_objs=None, jass_text='', notes_text=''):
    """units: list of dicts {id, x, y, o, src}. Returns (warns, info, count)."""
    w3u_objs = w3u_objs or {}
    has_remove_swap = bool(re.search(r'\bRemoveUnit\b', jass_text or ''))

    def base_of(u):
        return w3u_objs[u][0] if u in w3u_objs else u

    anchors = [u for u in units if u['id'] == 'sloc' and u.get('o') == 0]
    if not anchors:
        anchors = [u for u in units if u.get('o') == 0 and base_of(u['id']) in HALLS][:1]
    if not anchors:
        anchors = [u for u in units if u['id'] == 'sloc'][:1]
    if not anchors:
        return [], ['OK main_base_resources: no player start location or main town hall found, 0 WARN'], 0

    anchor = anchors[0]
    raw_mines = [
        u for u in units
        if base_of(u['id']) in GOLD_MINES
        and math.hypot(u['x'] - anchor['x'], u['y'] - anchor['y']) <= MAIN_BASE_RADIUS
    ]

    # Deduplicate scripted ngol -> ugol/egol replacements at the same spot when RemoveUnit is used
    mines = []
    for u in raw_mines:
        replaced = False
        if has_remove_swap:
            for prev in mines:
                if math.hypot(u['x'] - prev['x'], u['y'] - prev['y']) <= 64.0 and (
                    u.get('src') == 'script' or prev.get('src') == 'script'
                ) and {base_of(u['id']), base_of(prev['id'])} <= GOLD_MINES and base_of(u['id']) != base_of(prev['id']):
                    replaced = True
                    break
        if not replaced:
            mines.append(u)

    warns, info = [], []
    if len(mines) >= THRESHOLD:
        why = _justification(notes_text)
        coords = ', '.join(f"{u['id']}({u['x']:.0f},{u['y']:.0f})" for u in mines)
        if why:
            info.append(
                f"OK main_base_resources: {len(mines)} gold mines in main base within {MAIN_BASE_RADIUS:.0f} wu "
                f"[{coords}] justified (MAIN_BASE_RESOURCES: {why})"
            )
        else:
            warns.append(
                f"WARN main_base_resources: player main base at ({anchor['x']:.0f}, {anchor['y']:.0f}) has "
                f"{len(mines)} gold mines within {MAIN_BASE_RADIUS:.0f} wu (threshold {THRESHOLD}+): {coords} "
                f"(add 'MAIN_BASE_RESOURCES: <reason>' in the Design Note if intentional)"
            )
    else:
        info.append(
            f"OK main_base_resources: {len(mines)} gold mine(s) in main base within {MAIN_BASE_RADIUS:.0f} wu "
            f"(threshold {THRESHOLD}+), 0 WARN"
        )
    return warns, info, len(mines)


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
            continue
        units.append(dict(id=uid, x=x, y=y, o=own, src='script'))
    return check_data(units, w3u, j, notes)


def main():
    for path in sys.argv[1:]:
        warns, info, n = check_map(path)
        for line in warns + info:
            print('  ' + line)
        status = f'WARN ({len(warns)})' if warns else 'OK'
        print(f'{path} RESULT main_base_resources: {status} ({n} mine(s) in main base)')
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main())
