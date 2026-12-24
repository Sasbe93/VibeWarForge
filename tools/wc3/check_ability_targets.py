#!/usr/bin/env python3
"""Ability target flags vs tooltip check: catches target flags silently inherited from a base ability.

Rules (custom abilities in war3map.w3a):
  target_structure_mismatch FAIL: tooltip says 'enemy unit'/'target unit'/'a unit'/'living unit'/'corpse'
                            without mentioning buildings/structures, yet effective targs1 allows 'structure'.
  target_ally_mismatch      FAIL: tooltip specifies 'enemy'/'foe' without mentioning allies/friendly/self,
                            yet effective targs1 allows 'friend', 'ally', or 'self'.
  target_flags_inherited    WARN: custom ability edits its tooltip or name without explicitly setting targs1 (atar).
Exemption: 'ABILITY_TARGET_OK <abilId> :: <reason>' (4+ words) downgrades FAIL to WARN.
Usage: check_ability_targets.py MAP.w3x [...]   Exit 1 on FAIL."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'wc3')]

from w3common import open_map
from check_ability_balance import objs_lv
import stockunits as SU

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")
UNIT_ONLY_RE = re.compile(r'\b(enemy unit|target unit|living unit|non-building|organic unit|a corpse|an enemy)\b', re.I)
BUILDING_WORD_RE = re.compile(r'\b(building|structure|fort|tower|edifice|wall|barrack|hall)s?\b', re.I)
ENEMY_ONLY_RE = re.compile(r'\b(enemy|enemies|foe|foes|hostile)\b', re.I)
ALLY_WORD_RE = re.compile(r'\b(ally|allies|allied|friendly|self|your own|any unit)s?\b', re.I)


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


def _val(md, fid):
    d = md.get(fid)
    if not d:
        return None
    if 1 in d:
        return d[1]
    if 0 in d:
        return d[0]
    return d[min(d)]


def _exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bABILITY_TARGET_OK:?\s+(\w{4})\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def _flags(s):
    return {t.strip().lower() for t in str(s or '').split(',') if t.strip() and t.strip() not in ('_', '-')}


def check_data(w3a_objs, notes_text='', wts=None, stock_ab=None):
    """Check parsed w3a objects against stock abilitydata.slk targs1. Returns (fails, warns, info, checked)."""
    wts = wts or {}
    if stock_ab is None:
        stock_ab = SU.slk('abilitydata.slk')
    ok = _exemptions(notes_text)
    fails, warns, info = [], [], []
    checked = 0

    for aid, (base, md) in sorted(w3a_objs.items()):
        checked += 1
        tip_raw = _val(md, 'aub1')
        name_raw = _val(md, 'anam')
        own_targs = _val(md, 'atar')
        edited_text = tip_raw is not None or name_raw is not None

        eff_targs_raw = own_targs if own_targs is not None else stock_ab.get(base, {}).get('targs1', '')
        flags = _flags(eff_targs_raw)
        tip = _strip_codes(_wts_resolve(tip_raw, wts)) if tip_raw is not None else ''
        disp = _strip_codes(_wts_resolve(name_raw, wts)) if name_raw is not None else aid

        if edited_text and own_targs is None and flags:
            warns.append(
                f'WARN target_flags_inherited: {aid} ({disp}, base {base}) edits name/tooltip without explicit '
                f'atar target flags (inherits: {",".join(sorted(flags))})'
            )

        # Hero-only target flag warning (issue #19): setting 'hero' without 'nonhero' blocks casting on creeps/regular units.
        # Kept as WARN so deliberate hero-only spells remain allowed.
        if 'hero' in flags and 'nonhero' not in flags and flags != {'self'} and aid not in ok:
            warns.append(
                f'WARN target_hero_without_nonhero: {aid} ({disp}, base {base}): targs1 allows hero without nonhero '
                f'({",".join(sorted(flags))}), so regular units and creeps cannot be targeted '
                f'(add nonhero or ABILITY_TARGET_OK {aid} :: <reason>)'
            )

        if not tip or not flags:
            continue

        # Structure mismatch
        if 'structure' in flags and UNIT_ONLY_RE.search(tip) and not BUILDING_WORD_RE.search(tip):
            msg = (f'{aid} ({disp}, base {base}): tooltip says unit/enemy without mentioning buildings, '
                   f'but effective targs1 allows structure ({",".join(sorted(flags))})')
            if aid in ok:
                warns.append(f'WARN target_structure_mismatch (ABILITY_TARGET_OK): {msg} - {ok[aid]}')
            else:
                fails.append(f'FAIL target_structure_mismatch: {msg} (set atar explicitly or ABILITY_TARGET_OK {aid} :: <reason>)')

        # Ally/self mismatch
        ally_flags = flags & {'friend', 'ally', 'self'}
        if ally_flags and ENEMY_ONLY_RE.search(tip) and not ALLY_WORD_RE.search(tip):
            msg = (f'{aid} ({disp}, base {base}): tooltip specifies enemies only, '
                   f'but effective targs1 allows {",".join(sorted(ally_flags))} ({",".join(sorted(flags))})')
            if aid in ok:
                warns.append(f'WARN target_ally_mismatch (ABILITY_TARGET_OK): {msg} - {ok[aid]}')
            else:
                fails.append(f'FAIL target_ally_mismatch: {msg} (set atar explicitly or ABILITY_TARGET_OK {aid} :: <reason>)')

    return fails, warns, info, checked


def check_map(path):
    m, names = open_map(path)
    wts = _parse_wts(m.read('war3map.wts')) if 'war3map.wts' in names else {}
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    w3a = objs_lv(m.read('war3map.w3a'), True) if 'war3map.w3a' in names else {}
    return check_data(w3a, notes, wts=wts)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT ability_targets ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} custom ability(ies) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
