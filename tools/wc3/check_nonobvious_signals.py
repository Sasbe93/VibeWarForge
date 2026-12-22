#!/usr/bin/env python3
"""Non-obvious interaction signalling check: zone-stay, dwell or channel mechanics need visible or spoken feedback.

Static limits: detects heuristic zone-stay/dwell/channel rescue or capture functions and looks for effects,
floating text, timer dialogs, boards, pings or spoken/text hints in the function or a direct callee.

Rules (war3map.j):
  nonobvious_unsignalled  WARN (FAIL if the Design Note names a zone-stay/dwell/channel rescue or capture mechanic
                          without signalling): trigger/function implements proximity dwell or channelling logic
                          without any in-game effect, progress indicator, ping or hint.
Exemption: 'SIGNAL_OK <func> :: <reason>' (4+ words) silences the finding as OK.
Usage: check_nonobvious_signals.py MAP.w3x|war3map.j [...]   Exit 1 on FAIL."""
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
ZONE_RE = re.compile(r'\b(IsUnitInRange|RectContainsUnit|GroupEnumUnitsInRange|TriggerRegisterEnterRect\w*)\b')
PROGRESS_RE = re.compile(r'(progress|dwell|stay|hold|rescue|capture|claim|channel|tick|timer|charge)', re.I)
COUNTER_INC_RE = re.compile(r'set\s+(\w*(?:prog|dwell|tick|count|time|hold|charge)\w*)\s*=\s*\1\s*\+', re.I)
CHANNEL_EVENT_RE = re.compile(r'EVENT_(?:PLAYER_)?UNIT_SPELL_CHANNEL|EVENT_(?:PLAYER_)?UNIT_SPELL_ENDCAST')
SIGNAL_RE = re.compile(
    r'\b(AddSpecialEffect\w*|CreateTextTag\w*|SetTextTagText\w*|CreateLeaderboard\w*|CreateMultiboard\w*|'
    r'CreateTimerDialog\w*|PingMinimap\w*|StorySay|TransmissionFromUnit\w*|DisplayTextToPlayer|'
    r'DisplayTimedTextToPlayer|QuestSetDescription|QuestItemSetDescription|SetUnitVertexColor)\b'
)
NOTE_MECH_RE = re.compile(r'\b(stay(?:ing)?\s+in\s+(?:the\s+)?(?:zone|water|circle|area)|dwell|stand\s+near|channel\s+to\s+(?:rescue|capture))\b', re.I)


def _exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bSIGNAL_OK:?\s+(\w+)\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def check_jass(jass_text, notes_text=''):
    """Pure check over JASS text. Returns (fails, warns, info, checked)."""
    ok = _exemptions(notes_text)
    funcs = {m.group(1): m.group(0) for m in FUNC_RE.finditer(jass_text or '')}
    note_strict = bool(NOTE_MECH_RE.search(notes_text or ''))
    fails, warns, info = [], [], []
    checked = 0

    for fn, body in sorted(funcs.items()):
        if fn.startswith('InitTrig_'):
            continue
        is_dwell = bool(ZONE_RE.search(body) and (COUNTER_INC_RE.search(body) or (PROGRESS_RE.search(fn) and re.search(r'SetUnitOwner|Rescue|KillUnit', body))))
        is_channel = bool(CHANNEL_EVENT_RE.search(body) and PROGRESS_RE.search(body))
        if not (is_dwell or is_channel):
            continue
        checked += 1

        combined = body
        for callee in re.findall(r'\bcall\s+(\w+)\s*\(', body):
            if callee in funcs and callee != fn:
                combined += '\n' + funcs[callee]

        if SIGNAL_RE.search(combined):
            continue
        kind = 'zone-stay/dwell' if is_dwell else 'channel'
        msg = f'{fn}: {kind} interaction has no effect, progress indicator, ping or spoken/text hint'
        if fn in ok:
            info.append(f'OK nonobvious_unsignalled (justified): {msg} - {ok[fn]}')
        elif note_strict:
            fails.append(f'FAIL nonobvious_unsignalled: {msg} (add visible/spoken signalling or SIGNAL_OK {fn} :: <reason>)')
        else:
            warns.append(f'WARN nonobvious_unsignalled: {msg} (add visible/spoken signalling or SIGNAL_OK {fn} :: <reason>)')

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
        print(f'RESULT nonobvious_signals ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} interaction(s) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
