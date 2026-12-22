#!/usr/bin/env python3
"""Unexplained gates and dead pauses check: invulnerable targets need explanation and long post-objective waits need feedback.

Static limits: checks script functions setting invulnerability or completing objectives followed by long timers;
cannot verify runtime camera position or whether a separate unrelated trigger speaks at the exact same second.

Rules (war3map.j and war3map.w3u):
  invuln_unexplained          FAIL: a non-critter unit/building is made invulnerable (SetUnitInvulnerable(..., true)
                              or Avul in w3u uabi) without any dialogue, quest hint, floating text, ping or effect
                              explaining it in the setting function or a linked encounter trigger.
  dead_pause_after_objectives FAIL: a function marks a quest/objective completed (QuestSetCompleted /
                              QuestItemSetCompleted) and then waits or starts a timer > 20 s without feedback
                              (dialogue, text, timer dialog, new quest, scene, or ping).
Exemptions: 'GATE_SIGNAL_OK <funcOrVar> :: <reason>' and 'DEAD_PAUSE_OK <func> :: <reason>' (4+ words).
Usage: check_gates_and_pauses.py MAP.w3x|war3map.j [...]   Exit 1 on FAIL."""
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
FUNC_RE = re.compile(r'^function\s+(\w+)\b.*?^endfunction\b', re.S | re.M)
SIGNAL_RE = re.compile(
    r'\b(StorySay|TransmissionFromUnit\w*|DisplayTextToPlayer|DisplayTimedTextToPlayer|'
    r'CreateQuest|QuestSetDescription|QuestItemSetDescription|QuestSetDiscovered|'
    r'CreateTimerDialog\w*|CreateTextTag\w*|AddSpecialEffect\w*|PingMinimap\w*|'
    r'CinematicModeBJ|StorySceneBegin)\b'
)
QUEST_DONE_RE = re.compile(r'\bQuest(?:Item)?SetCompleted\s*\([^,]+,\s*true\s*\)')
TIMER_RE = re.compile(r'\b(?:TimerStart|StartTimerBJ)\s*\([^,]+,\s*(\d+(?:\.\d+)?)')
SLEEP_RE = re.compile(r'\bTriggerSleepAction\s*\(\s*(\d+(?:\.\d+)?)\s*\)')
INVULN_CALL_RE = re.compile(r'\bSetUnitInvulnerable\s*\(\s*(\w+)\s*,\s*true\s*\)')
CRITTERS = {'nalb', 'ncrb', 'nder', 'ndog', 'ndwm', 'nech', 'necr', 'nfbr', 'nfro', 'nhmc', 'npig', 'npng', 'npnw', 'nrac', 'nrat', 'nsea', 'nshe', 'nshf', 'nshw', 'nskk', 'nsno', 'nvul', 'nsqt'}
LONG_PAUSE_S = 20.0
LIB_SKIP = {'StorySceneBegin', 'CinematicFreezeBegin', 'StoryFreezeUnit', 'StoryCinematicFreeze'}


def _first(md, fid, default=None):
    d = md.get(fid)
    if not d:
        return default
    return d[0] if 0 in d else d[min(d)]


def _exemptions(notes_text, tag):
    out = {}
    for m in re.finditer(r'\b' + re.escape(tag) + r':?\s+(\w+)\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def check_data(jass_text, w3u_objs=None, notes_text=''):
    """Pure check over JASS text and optional w3u objects. Returns (fails, warns, info, checked)."""
    w3u_objs = w3u_objs or {}
    gate_ok = _exemptions(notes_text, 'GATE_SIGNAL_OK')
    pause_ok = _exemptions(notes_text, 'DEAD_PAUSE_OK')
    funcs = {m.group(1): m.group(0) for m in FUNC_RE.finditer(jass_text or '')}
    fails, warns, info = [], [], []
    checked = 0

    # 1) SetUnitInvulnerable(var, true) must have explanation in the same func or another func referencing var + signal
    for fn, body in sorted(funcs.items()):
        if fn in LIB_SKIP or fn.startswith(('InitTrig_', 'StoryScene', 'CinematicFreeze')):
            continue
        inv_vars = sorted(set(INVULN_CALL_RE.findall(body)))
        if not inv_vars:
            continue
        # Skip cinematic freeze / outro / victory functions
        if re.search(r'\b(CustomVictoryBJ|CustomDefeatBJ|StorySceneBegin|CinematicModeBJ)\b', body):
            continue
        for var in inv_vars:
            checked += 1
            if SIGNAL_RE.search(body):
                continue
            # Check if another function references this variable AND signals the player
            explained_elsewhere = any(
                other != fn and re.search(r'\b' + re.escape(var) + r'\b', obody) and SIGNAL_RE.search(obody)
                for other, obody in funcs.items()
            )
            if explained_elsewhere:
                continue
            msg = f'{fn}: {var} is set invulnerable without any dialogue, quest hint, effect or text explaining why'
            key = var if var in gate_ok else (fn if fn in gate_ok else None)
            if key:
                warns.append(f'WARN invuln_unexplained (GATE_SIGNAL_OK): {msg} - {gate_ok[key]}')
            else:
                fails.append(f'FAIL invuln_unexplained: {msg} (add in-game explanation or GATE_SIGNAL_OK {var} :: <reason>)')

    # 2) Custom units with Avul in w3u (non-Aloc, non-critter)
    for uid, (base, md) in sorted(w3u_objs.items()):
        if base in CRITTERS:
            continue
        raw_abi = str(_first(md, 'uabi', '') or '')
        ab_set = {a.strip() for a in raw_abi.split(',') if a.strip()}
        if 'Avul' not in ab_set or 'Aloc' in ab_set:
            continue
        checked += 1
        explained = any(re.search("'" + re.escape(uid) + "'", obody) and SIGNAL_RE.search(obody) for obody in funcs.values())
        if not explained:
            msg = f'custom unit {uid} (base {base}) carries Avul (invulnerable) with no dialogue, quest hint or effect referencing it'
            if uid in gate_ok:
                warns.append(f'WARN invuln_unexplained (GATE_SIGNAL_OK): {msg} - {gate_ok[uid]}')
            else:
                fails.append(f'FAIL invuln_unexplained: {msg} (explain in game or GATE_SIGNAL_OK {uid} :: <reason>)')

    # 3) Dead pause > 20 s after completing a quest/objective
    for fn, body in sorted(funcs.items()):
        if not QUEST_DONE_RE.search(body):
            continue
        waits = [float(x) for x in TIMER_RE.findall(body)] + [float(x) for x in SLEEP_RE.findall(body)]
        long_waits = [w for w in waits if w > LONG_PAUSE_S]
        if not long_waits:
            continue
        checked += 1
        if SIGNAL_RE.search(body):
            continue
        mx = max(long_waits)
        msg = f'{fn}: marks objective complete then waits/timers {mx:.0f} s (>{LONG_PAUSE_S:.0f} s) with no dialogue, timer window, quest update or scene'
        if fn in pause_ok:
            warns.append(f'WARN dead_pause_after_objectives (DEAD_PAUSE_OK): {msg} - {pause_ok[fn]}')
        else:
            fails.append(f'FAIL dead_pause_after_objectives: {msg} (add immediate feedback or DEAD_PAUSE_OK {fn} :: <reason>)')

    return fails, warns, info, checked


def check_map(path):
    if path.endswith('.j'):
        j = open(path, encoding='utf8', errors='replace').read()
        w3u = {}
        notes = j
    else:
        m, names = open_map(path)
        j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
        w3u = objs_lv(m.read('war3map.w3u'), False) if 'war3map.w3u' in names else {}
        notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    return check_data(j, w3u, notes)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT gates_and_pauses ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} gate/pause site(s) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
