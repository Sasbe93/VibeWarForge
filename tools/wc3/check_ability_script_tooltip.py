#!/usr/bin/env python3
"""Script constants vs ability tooltip check: caps, permanent summons and timed durations must be stated in the tooltip.

Static limits: detects direct script handlers referencing a custom ability ID literal ('A0xx') or linked constant
globals/locals in the same function. Indirect multi-function variable chains or dynamically computed limits cannot
always be traced statically.

Rules (custom abilities in war3map.w3a referenced in war3map.j):
  tooltip_missing_cap       FAIL: handler compares a counter/group count against a numeric cap (e.g. < 12 or >= MAX)
                            and that cap number does not appear in the ability's aub1/aut1 tooltip.
  tooltip_permanent_summon  FAIL: handler creates a unit via CreateUnit* without UnitApplyTimedLife, and tooltip
                            does not mention 'permanent', 'until killed', 'does not expire', 'forever' or 'lasts'.
  tooltip_timed_duration    WARN: handler calls UnitApplyTimedLife with a literal duration not shown in the tooltip.
Exemption: 'TOOLTIP_CONST_OK <abilId> :: <reason>' (4+ words) downgrades FAIL to WARN.
Usage: check_ability_script_tooltip.py MAP.w3x [...]   Exit 1 on FAIL."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'wc3')]

from w3common import open_map
from check_ability_balance import objs_lv

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")
PERM_WORD_RE = re.compile(r'\b(permanent\w*|until\s+(?:killed|destroyed|slain)|does\s+not\s+expire|no\s+(?:duration|time\s+limit)|forever|indefinite\w*)\b', re.I)
FUNC_RE = re.compile(r'^function\s+(\w+)\b.*?^endfunction\b', re.S | re.M)
CAP_CMP_RE = re.compile(r'(?:CountUnitsInGroup|BlzGroupGetSize|Alive|Summon\w*|Count\w*|g[A-Z]\w*Count|g[A-Z]\w*Alive)[^\n]{0,40}?(?:<|<=|>=|>)\s*(\d+)\b')
CREATE_UNIT_RE = re.compile(r'\bCreateUnit(?:AtLoc|AtLocByName|SaveLast)?\s*\(')
TIMED_LIFE_RE = re.compile(r'\bUnitApplyTimedLife\s*\([^,]+,[^,]+,\s*(\d+(?:\.\d+)?)\s*\)')
MAX_CONST_RE = re.compile(r'\b(?:constant\s+integer|set)\s+(\w*(?:MAX|CAP|LIMIT)\w*)\s*=\s*(\d+)\b', re.I)


def _strip_codes(s):
    return re.sub(r'\|c[0-9a-fA-F]{8}|\|r|\|n', ' ', str(s or '')).strip()


def _parse_wts(raw):
    if not raw:
        return {}
    txt = raw.decode('utf8', 'replace')
    return {int(k): v.strip() for k, v in re.findall(r'STRING\s+(\d+)\s*\{([^}]*)\}', txt)}


def _wts_resolve(val, wts):
    s = str(val or '')
    m = re.fullmatch(r'TRIGSTR_(\d+)', s.strip())
    if m and int(m.group(1)) in wts:
        return wts[int(m.group(1))]
    return s


def _all_tip_text(md, wts):
    parts = []
    for fid in ('aub1', 'aut1', 'atp1', 'anam'):
        for v in md.get(fid, {}).values():
            parts.append(_strip_codes(_wts_resolve(v, wts)))
    return ' '.join(parts)


def _exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bTOOLTIP_CONST_OK:?\s+(\w{4})\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def check_data(w3a_objs, jass_text, notes_text='', wts=None):
    """Check ability script handlers against tooltip text. Returns (fails, warns, info, checked)."""
    wts = wts or {}
    ok = _exemptions(notes_text)
    max_consts = {m.group(1): int(m.group(2)) for m in MAX_CONST_RE.finditer(jass_text)}
    funcs = {m.group(1): m.group(0) for m in FUNC_RE.finditer(jass_text)}

    fails, warns, info = [], [], []
    checked = 0
    for aid, (base, md) in sorted(w3a_objs.items()):
        tip = _all_tip_text(md, wts)
        if not tip:
            continue
        pat = re.compile(r"'" + re.escape(aid) + r"'")
        hit_funcs = [(fn, body) for fn, body in funcs.items() if pat.search(body)]
        if not hit_funcs:
            continue
        checked += 1

        # Include one-hop helper calls inside hit_funcs
        expanded = []
        for fn, body in hit_funcs:
            combined = body
            for callee in re.findall(r'\bcall\s+(\w+)\s*\(', body):
                if callee in funcs and callee != fn:
                    combined += '\n' + funcs[callee]
            expanded.append((fn, combined))

        for fn, body in expanded:
            # 1) Numeric caps (literal or named MAX/CAP/LIMIT constant)
            caps = set()
            for cm in CAP_CMP_RE.finditer(body):
                val = int(cm.group(1))
                if val >= 2:
                    caps.add(val)
            for cname, cval in max_consts.items():
                if cval >= 2 and re.search(r'\b' + re.escape(cname) + r'\b', body):
                    caps.add(cval)
            for cap in sorted(caps):
                if not re.search(r'\b' + str(cap) + r'\b', tip):
                    msg = f'{aid} in {fn}: script enforces cap {cap} not mentioned in tooltip'
                    if aid in ok:
                        warns.append(f'WARN tooltip_missing_cap (TOOLTIP_CONST_OK): {msg} - {ok[aid]}')
                    else:
                        fails.append(f'FAIL tooltip_missing_cap: {msg} (add cap to aub1 or TOOLTIP_CONST_OK {aid} :: <reason>)')

            # 2) Summon lifetime: permanent vs timed
            if CREATE_UNIT_RE.search(body):
                tl_matches = TIMED_LIFE_RE.findall(body)
                if not tl_matches:
                    if not PERM_WORD_RE.search(tip):
                        msg = f'{aid} in {fn}: summons unit(s) without UnitApplyTimedLife (permanent), but tooltip does not state this'
                        if aid in ok:
                            warns.append(f'WARN tooltip_permanent_summon (TOOLTIP_CONST_OK): {msg} - {ok[aid]}')
                        else:
                            fails.append(f'FAIL tooltip_permanent_summon: {msg} (mention permanent/until killed in aub1 or TOOLTIP_CONST_OK {aid} :: <reason>)')
                else:
                    for dur_s in sorted(set(tl_matches)):
                        dur_num = str(int(float(dur_s))) if float(dur_s).is_integer() else dur_s
                        if not re.search(r'\b' + re.escape(dur_num) + r'\b', tip):
                            warns.append(
                                f'WARN tooltip_timed_duration: {aid} in {fn} sets timed life {dur_num} s not found in tooltip'
                            )
    return fails, warns, info, checked


def check_map(path):
    m, names = open_map(path)
    wts = _parse_wts(m.read('war3map.wts')) if 'war3map.wts' in names else {}
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    w3a = objs_lv(m.read('war3map.w3a'), True) if 'war3map.w3a' in names else {}
    return check_data(w3a, j, notes, wts=wts)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT ability_script_tooltip ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} ability(ies) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
