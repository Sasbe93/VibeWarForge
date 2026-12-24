#!/usr/bin/env python3
"""Selftest: the World-Editor conversion (tools/lib/wc3/wegen.py) is safe to run twice (issues #14, #15, #16).

Injectors and test-map generators drop war3map.wtg/wct so write_mpq regenerates them from war3map.j. When the input
script is already a converted (shipped) script, the second pass must keep:
  - the mission setup body of InitTrig_GS_Mission (start call, mission init)   (#15)
  - the editor-owned variable gg_trg_GS_Mission (never a user variable udg_gg_trg_GS_Mission)   (#16)
  - string-literal globals such as the results path RT_FILE / TT_FILE   (#14)
  - unit binding in GS_BindUnits, and functions a generator inserted (test driver, stage-drive stubs)
Run from the repository root: python3 tools/wc3/selftest_wegen_idempotent.py"""
import os, re, sys, glob, subprocess, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'lib', 'wc3'), os.path.join(ROOT, 'tools', 'wc3')]
import wegen
from mpqread import MPQ

FAILS = []
def check(name, cond, detail=''):
    print(('pass  ' if cond else 'FAIL  ') + name + ('' if cond else '  ' + str(detail)))
    if not cond: FAILS.append(name)

HAND = """globals
    unit gg_unit_hfoo_0001 = null
    string RT_FILE = "Proj\\\\unit_results.txt"
    integer N = 3
endglobals
function CreateAllUnits takes nothing returns nothing
    set gg_unit_hfoo_0001 = CreateUnit(Player(0), 'hfoo', 0.0, 0.0, 270.0)
endfunction
function Setup takes nothing returns nothing
    call DisplayTextToPlayer(Player(0), 0, 0, RT_FILE)
endfunction
function main takes nothing returns nothing
    call CreateAllUnits()
    call Setup()
endfunction
function config takes nothing returns nothing
endfunction
function InitCustomPlayerSlots takes nothing returns nothing
endfunction
"""

def body(j, fn):
    m = re.search(r'^function %s takes.*?^endfunction' % fn, j, re.S | re.M)
    return m.group(0) if m else ''

def verify(label, shipped):
    w1, c1, s1, _ = wegen.convert(shipped)
    w2, c2, s2, _ = wegen.convert(s1)
    check(label + ': second pass keeps war3map.j unchanged', s2 == s1)
    check(label + ': second pass keeps wtg/wct unchanged', (w2, c2) == (w1, c1))
    check(label + ': no user variable udg_gg_trg_GS_Mission', 'udg_gg_trg' not in s2 and 'udg_gg_trg' not in w2.decode('latin1'))
    b = body(s2, 'InitTrig_GS_Mission')
    check(label + ': InitTrig_GS_Mission keeps the mission setup', 'call Setup()' in b or 'call GS_BindUnits()' in b, b)
    check(label + ': InitTrig_GS_Mission does not call itself', 'call InitTrig_GS_Mission()' not in b)
    check(label + ': results path string kept', 'Proj' in s2 and 'unit_results.txt' in s2 and not re.search(r'set udg_RT_FILE = ""', s2))
    check(label + ': GS_BindUnits keeps the unit binding', 'GS_Bind(' in body(s2, 'GS_BindUnits'))

_, _, s1, _ = wegen.convert(HAND)
check('first pass: string literal global keeps its value', 'string udg_RT_FILE = "Proj\\\\unit_results.txt"' in s1, [l for l in s1.splitlines() if 'RT_FILE' in l])
check('first pass: mission setup moved into InitTrig_GS_Mission', 'call Setup()' in body(s1, 'InitTrig_GS_Mission'))
verify('synthetic', s1)

# Issue #22 (correction comment): non-literal global initializers + local declarations in main / InitTrig_GS_Mission
HAND_LOCALS = """globals
    hashtable gH = InitHashtable()
    timer gT = CreateTimer()
    unit gg_unit_hfoo_0001 = null
    string RT_FILE = "Proj\\unit_results.txt"
endglobals
function CreateAllUnits takes nothing returns nothing
    set gg_unit_hfoo_0001 = CreateUnit(Player(0), 'hfoo', 0.0, 0.0, 270.0)
endfunction
function Setup takes nothing returns nothing
    call DisplayTextToPlayer(Player(0), 0, 0, RT_FILE)
endfunction
function main takes nothing returns nothing
    local integer x = 0
    local unit u = null
    call CreateAllUnits()
    call Setup()
    set x = x + 1
endfunction
function config takes nothing returns nothing
endfunction
function InitCustomPlayerSlots takes nothing returns nothing
endfunction
"""
def _has_late_local(fn_body):
    seen = False
    for ln in fn_body.splitlines():
        s = ln.split('//', 1)[0].strip()
        if not s or s.startswith(('function ', 'endfunction')): continue
        if re.match(r'^local\b', s):
            if seen: return True
            continue
        seen = True
    return False
_, _, sl1, _ = wegen.convert(HAND_LOCALS)
_, _, sl2, _ = wegen.convert(sl1)
check('locals+nonlit first pass: no local after statement in InitTrig_GS_Mission', not _has_late_local(body(sl1, 'InitTrig_GS_Mission')), body(sl1, 'InitTrig_GS_Mission'))
check('locals+nonlit second pass: no local after statement in InitTrig_GS_Mission', not _has_late_local(body(sl2, 'InitTrig_GS_Mission')), body(sl2, 'InitTrig_GS_Mission'))
check('locals+nonlit second pass: script unchanged byte for byte', sl2 == sl1)


# shipped example maps and generated trigger test maps (repo examples only)
maps = sorted(glob.glob(os.path.join(ROOT, 'output', '**', '*.w3x'), recursive=True))
tmp = tempfile.mkdtemp()
for mp in list(maps):
    out = os.path.join(tmp, os.path.basename(mp).replace('.w3x', '_TriggerTest.w3x'))
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'wc3', 'mission_testmap', 'gen_trigger_test.py'), mp, '--out', out], capture_output=True, text=True)
    if os.path.exists(out): maps.append(out)
for mp in maps:
    m = MPQ(open(mp, 'rb').read())
    j = (m.read('war3map.j') or b'').decode('latin1')
    if 'function InitTrig_GS_Mission' not in j: continue
    label = os.path.relpath(mp, ROOT) if mp.startswith(ROOT) else os.path.basename(mp)
    w, c, s, _ = wegen.convert(j)
    check(label + ': reconversion keeps the shipped script byte for byte', s == j)
    b0 = body(j, 'InitTrig_GS_Mission')
    check(label + ': shipped InitTrig_GS_Mission has a setup body', len([l for l in b0.splitlines() if l.strip().startswith(('call', 'set'))]) >= 2, b0)
    check(label + ': no udg_gg_trg_GS_Mission', 'udg_gg_trg' not in s)
    if m.read('war3map.wct'):
        try:
            import check_jass_calls as CJ
            check(label + ': rebuilt wct equals the shipped wct', CJ.parse_wct(c) == CJ.parse_wct(m.read('war3map.wct')))
        except Exception as e:
            check(label + ': wct comparison ran', False, e)

print('RESULT selftest_wegen_idempotent: ' + ('PASS' if not FAILS else 'FAIL (%d)' % len(FAILS)))
sys.exit(1 if FAILS else 0)
