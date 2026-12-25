#!/usr/bin/env python3
"""check_end_dialogs: end-of-match victory/defeat dialogs only for human players who are playing.

FAIL end_dialog_unguarded_slot: a loop over player slots, or a ForForce enumeration, calls
CustomVictoryBJ or CustomDefeatBJ for each slot without checking both
GetPlayerController(...) == MAP_CONTROL_USER and GetPlayerSlotState(...) == PLAYER_SLOT_STATE_PLAYING
inside that loop or enumeration callback. Calling those dialogs for computer or open slots
throws the local human player out of the stats screen.

A direct call for one known human player, such as CustomVictoryBJ(Player(0), ...), is not flagged.
Usage: check_end_dialogs.py MAP.w3x|war3map.j [...]  |  check_end_dialogs.py --selftest
"""
import os, re, sys

END = re.compile(r'\b(CustomVictoryBJ|CustomDefeatBJ)\s*\(')
LOOP = re.compile(r'(?m)^\s*loop\s*$')
ENDLOOP = re.compile(r'(?m)^\s*endloop\s*$')

def script(p):
    if p.lower().endswith('.j'):
        return open(p, encoding='latin1').read()
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'wc3'))
    import mpqread
    m = mpqread.MPQ(open(p, 'rb').read())
    for n in ('war3map.j', 'scripts\\war3map.j'):
        d = m.read(n)
        if d:
            return d.decode('latin1')
    return ''

def funcs(j):
    F = {}
    for m in re.finditer(r'(?m)^function\s+(\w+)\s+takes.*?$(.*?)^endfunction', j, re.S):
        F[m.group(1)] = m.group(2)
    return F

def guarded(text):
    ctrl = 'GetPlayerController' in text and 'MAP_CONTROL_USER' in text
    slot = 'GetPlayerSlotState' in text and 'PLAYER_SLOT_STATE_PLAYING' in text
    return ctrl and slot

def slot_target(call_args):
    # variable slot: Player(i), Player(p), GetEnumPlayer(), or a player variable
    if re.search(r'Player\s*\(\s*[A-Za-z_]\w*\s*\)', call_args):
        return True
    if 'GetEnumPlayer' in call_args:
        return True
    if re.search(r'^\s*[A-Za-z_]\w*\s*,', call_args) and not re.search(r'Player\s*\(\s*\d+\s*\)', call_args):
        return True
    return False

def calls_in(text):
    out = []
    for m in END.finditer(text):
        # args until matching close, shallow
        i = m.end()
        depth = 1
        while i < len(text) and depth:
            if text[i] == '(':
                depth += 1
            elif text[i] == ')':
                depth -= 1
            i += 1
        out.append((m.group(1), text[m.end():i-1]))
    return out

def loop_bodies(body):
    spans = []
    starts = [m.start() for m in LOOP.finditer(body)]
    ends = [m.start() for m in ENDLOOP.finditer(body)]
    # pair by scanning
    tokens = [(m.start(), 'loop') for m in LOOP.finditer(body)] + [(m.start(), 'end') for m in ENDLOOP.finditer(body)]
    tokens.sort()
    stack = []
    for pos, kind in tokens:
        if kind == 'loop':
            stack.append(pos)
        elif stack:
            a = stack.pop()
            spans.append(body[a:pos])
    return spans

def check_text(j):
    E = []
    F = funcs(j)
    for name, body in F.items():
        for lb in loop_bodies(body):
            bad = [(fn, args) for fn, args in calls_in(lb) if slot_target(args)]
            if bad and not guarded(lb):
                E.append('%s: loop calls %s for a slot without GetPlayerController == MAP_CONTROL_USER and GetPlayerSlotState == PLAYER_SLOT_STATE_PLAYING' % (name, bad[0][0]))
        # ForForce callbacks defined as functions
    for m in re.finditer(r'ForForce\s*\([^,]+,\s*function\s+(\w+)\s*\)', j):
        cb = m.group(1)
        body = F.get(cb, '')
        bad = [(fn, args) for fn, args in calls_in(body) if slot_target(args) or 'GetEnumPlayer' in args]
        if bad and not guarded(body):
            E.append('%s: ForForce callback calls %s without GetPlayerController == MAP_CONTROL_USER and GetPlayerSlotState == PLAYER_SLOT_STATE_PLAYING' % (cb, bad[0][0]))
    return E

def check(p):
    j = script(p)
    E = check_text(j)
    print('%s: end dialogs' % p)
    for e in E:
        print('  FAIL end_dialog_unguarded_slot:', e)
    print('  RESULT', 'FAIL (%d)' % len(E) if E else 'OK')
    return not E

def _selftest():
    nl = chr(10)
    bad = nl.join([
        'function EndMatch takes nothing returns nothing',
        'local integer p = 0',
        'loop',
        'exitwhen p > 9',
        'if IsPlayerAlly(Player(p), Player(0)) then',
        'call CustomVictoryBJ(Player(p), true, true)',
        'else',
        'call CustomDefeatBJ(Player(p), true)',
        'endif',
        'set p = p + 1',
        'endloop',
        'endfunction',
        ''])
    good = nl.join([
        'function EndMatch takes nothing returns nothing',
        'local integer p = 0',
        'loop',
        'exitwhen p > 9',
        'if GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then',
        'if IsPlayerAlly(Player(p), Player(0)) then',
        'call CustomVictoryBJ(Player(p), true, true)',
        'else',
        'call CustomDefeatBJ(Player(p), true)',
        'endif',
        'endif',
        'set p = p + 1',
        'endloop',
        'endfunction',
        ''])
    single = nl.join([
        'function Win takes nothing returns nothing',
        'call CustomVictoryBJ(Player(0), true, true)',
        'endfunction',
        ''])
    enum_bad = nl.join([
        'function EndEnum takes nothing returns nothing',
        'call CustomDefeatBJ(GetEnumPlayer(), true)',
        'endfunction',
        'function EndMatch takes nothing returns nothing',
        'call ForForce(GetPlayersAll(), function EndEnum)',
        'endfunction',
        ''])
    cases = [
        ('unguarded slot loop fails', bad, True),
        ('guarded human playing loop passes', good, False),
        ('single human victory call passes', single, False),
        ('unguarded ForForce callback fails', enum_bad, True),
    ]
    fails = []
    for name, text, want in cases:
        got = bool(check_text(text))
        ok = got == want
        print(('  ok   ' if ok else '  FAIL ') + name)
        if not ok:
            fails.append(name)
    print('RESULT check_end_dialogs selftest: %s' % ('FAIL' if fails else 'PASS'))
    return not fails

if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if _selftest() else 1)
    sys.exit(0 if all([check(p) for p in sys.argv[1:]]) else 1)
