#!/usr/bin/env python3
"""Effect cleanup check: script-attached effects must be destroyed on every death or end path.

Static limits: checks direct variable assignments, SaveEffectHandle/LoadEffectHandle patterns and death handlers
gated by killer checks. It cannot prove runtime reachability across arbitrary indirect TriggerExecute chains.

Rules (war3map.j):
  effect_never_destroyed    FAIL: AddSpecialEffect(Target) result saved to a variable or hashtable without any
                            matching DestroyEffect call (instant DestroyEffect(AddSpecialEffect(...)) is OK).
  effect_death_owner_filter FAIL: a death event handler destroys/cleans an effect only after gating on the killer
                            (GetKillingUnit() owner/ally check), so non-player kills leak the effect on corpses.
  effect_handle_not_cleared WARN: a death handler loads an effect handle keyed by GetHandleId(u) without clearing
                            the child/saved handle (handle-ID recycling risk).
Exemption: 'EFFECT_CLEANUP_OK <funcOrVar> :: <reason>' (4+ words) downgrades FAIL to WARN.
Usage: check_effect_cleanup.py MAP.w3x|war3map.j [...]   Exit 1 on FAIL."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'wc3')]

from w3common import open_map

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")
FUNC_RE = re.compile(r'^function\s+(\w+)\b.*?^endfunction\b', re.S | re.M)
SET_EFF_RE = re.compile(r'\bset\s+(\w+)(?:\[[^\]]+\])?\s*=\s*AddSpecialEffect(?:Target(?:BJ)?|Loc(?:BJ)?)?\s*\(')
SAVE_EFF_RE = re.compile(r'\bSaveEffectHandle\s*\(')
LOAD_EFF_RE = re.compile(r'\bLoadEffectHandle\s*\(')
DESTROY_EFF_RE = re.compile(r'\bDestroyEffect(?:BJ)?\s*\(([^)]*)\)')
CLEAR_HT_RE = re.compile(r'\b(FlushChildHashtable|RemoveSavedHandle)\s*\(')
KILLER_GATE_RE = re.compile(
    r'\bif\b[^\n]*\bGetKillingUnit\s*\(\s*\)[^\n]*(?:Player\(|IsUnitAlly|IsUnitEnemy|!=\s*null|GetOwningPlayer)',
    re.I,
)


def _exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bEFFECT_CLEANUP_OK:?\s+(\w+)\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def _death_handler_funcs(jass_text):
    """Find functions registered as actions/conditions of death event triggers."""
    out = set()
    for m in re.finditer(r'TriggerRegister(?:Player)?UnitEvent\w*\s*\(\s*(\w+)\s*,[^\n]*EVENT_(?:PLAYER_)?UNIT_DEATH', jass_text):
        trig = m.group(1)
        for am in re.finditer(r'TriggerAdd(?:Action|Condition)\s*\(\s*' + re.escape(trig) + r'\s*,\s*(?:Condition\s*\()?\s*function\s+(\w+)', jass_text):
            out.add(am.group(1))
    # Also include functions whose name clearly says OnDeath / DeathHandler
    for m in re.finditer(r'^function\s+(\w*Death\w*)\s+takes\b', jass_text, re.M):
        if not m.group(1).startswith('InitTrig_'):
            out.add(m.group(1))
    return out


def check_jass(jass_text, notes_text=''):
    """Pure static check over JASS text. Returns (fails, warns, info, checked)."""
    ok = _exemptions(notes_text)
    funcs = {m.group(1): m.group(0) for m in FUNC_RE.finditer(jass_text)}
    fails, warns, info = [], [], []
    checked = 0

    destroyed_args = [m.group(1) for m in DESTROY_EFF_RE.finditer(jass_text)]
    destroyed_any = bool(destroyed_args)

    # 1) Variables assigned AddSpecialEffect* must be destroyed somewhere
    assigned_vars = sorted(set(SET_EFF_RE.findall(jass_text)))
    for var in assigned_vars:
        checked += 1
        if not any(re.search(r'\b' + re.escape(var) + r'\b', a) for a in destroyed_args):
            msg = f'effect variable {var} is assigned AddSpecialEffect* but never passed to DestroyEffect'
            if var in ok:
                warns.append(f'WARN effect_never_destroyed (EFFECT_CLEANUP_OK): {msg} - {ok[var]}')
            else:
                fails.append(f'FAIL effect_never_destroyed: {msg} (add DestroyEffect or EFFECT_CLEANUP_OK {var} :: <reason>)')

    # 2) SaveEffectHandle must have a DestroyEffect(LoadEffectHandle(...)) somewhere
    if SAVE_EFF_RE.search(jass_text):
        checked += 1
        if not destroyed_any or not LOAD_EFF_RE.search(jass_text):
            msg = 'SaveEffectHandle stores effect handle(s) without LoadEffectHandle + DestroyEffect cleanup'
            if 'SaveEffectHandle' in ok:
                warns.append(f'WARN effect_never_destroyed (EFFECT_CLEANUP_OK): {msg} - {ok["SaveEffectHandle"]}')
            else:
                fails.append(f'FAIL effect_never_destroyed: {msg}')

    # 3) Death handlers that clean effects must not gate cleanup behind a killer/owner filter
    death_funcs = _death_handler_funcs(jass_text)
    for fn in sorted(death_funcs):
        body = funcs.get(fn, '')
        if not body:
            continue
        has_cleanup = bool(DESTROY_EFF_RE.search(body)) or bool(LOAD_EFF_RE.search(body))
        if not has_cleanup:
            continue
        checked += 1

        # Find first killer-filter 'if' line vs first DestroyEffect line inside the function
        lines = body.splitlines()
        first_killer_if = None
        first_destroy = None
        depth = 0
        killer_depth = None
        for idx, line in enumerate(lines):
            s = line.split('//', 1)[0].strip()
            if not s:
                continue
            if re.match(r'^if\b', s):
                if KILLER_GATE_RE.search(s) and killer_depth is None:
                    first_killer_if = idx
                    killer_depth = depth
                depth += 1
            elif re.match(r'^endif\b', s):
                depth = max(0, depth - 1)
                if killer_depth is not None and depth == killer_depth:
                    killer_depth = None
            elif DESTROY_EFF_RE.search(s):
                if killer_depth is not None:
                    first_destroy = idx
                    break
        if first_killer_if is not None and first_destroy is not None:
            msg = (f'{fn}: DestroyEffect sits inside a GetKillingUnit() ownership/existence gate '
                   f'- deaths not caused by that killer leak the effect on the corpse')
            if fn in ok:
                warns.append(f'WARN effect_death_owner_filter (EFFECT_CLEANUP_OK): {msg} - {ok[fn]}')
            else:
                fails.append(f'FAIL effect_death_owner_filter: {msg} (move cleanup outside the killer check or EFFECT_CLEANUP_OK {fn} :: <reason>)')

        # 4) Handle-ID hashtable cleanup warning
        if LOAD_EFF_RE.search(body) and 'GetHandleId' in body and not CLEAR_HT_RE.search(body):
            warns.append(
                f'WARN effect_handle_not_cleared: {fn} loads an effect handle by GetHandleId without '
                f'FlushChildHashtable/RemoveSavedHandle'
            )

    return fails, warns, info, checked


def check_map(path):
    if path.endswith('.j'):
        j = open(path, encoding='utf8', errors='replace').read()
        notes = j
    else:
        m, names = open_map(path)
        j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
        notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    return check_jass(j, notes)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT effect_cleanup ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} effect site(s) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
