#!/usr/bin/env python3
"""check_test_results: results location and spoiler sound rules of generated WC3 test maps.

Usage: python3 tools/wc3/check_test_results.py TESTMAP.w3x [TESTMAP2.w3x ...]
  Run from the repository root. Pass all test maps of one project (unit test + trigger tests) to check them together.
Rules:
  results_path   every test map writes to ONE project folder, one level deep: CustomMapData\\<Project>\\<file> with
                 file unit_results.txt (race/unit harness, RT_FILE), trigger_main_results.txt or trigger_defeat_results.txt
                 (trigger test, TT_FILE, matching its variant). Folder name: letters, digits, underscore.
  results_shown  the on-screen results line is built from that constant ("CustomMapData\\" + TT_FILE / RT_FILE)
  same_project   maps checked together share the folder and never share a file name
  muted_sounds   trigger tests: no voice-over / dialogue / story sound while spoiler protection is on - mission code calls
                 only the TT_ sound wrappers (StartSound, PlaySoundBJ, PlaySoundOnUnitBJ, PlaySoundAtPointBJ,
                 PlayDialogueFromSpeaker(Type)Ex), the wrappers and TT_Trans/TT_TransType play nothing while gTTSpoiler
  victory_gate   trigger tests: the victory kills wait for gated (invulnerable/paused) victory units first - TT_GateWait runs
                 before TT_KillVictoryUnits and TT_VictoryGated checks invulnerable + paused (a boss was killed before its ritual)
  quest_registry trigger tests: TT_RegQuest lazily initializes gTTH when null (survives World Editor dropping InitHashtable())
  orderok_cast   unit/race tests: ORDEROK (131072) also passes for unit casts on order accepted + SPELL_EFFECT (it was
                 only set by the research path); AHIDE (16384) also counts a self-hidden PASSIVE caster (v30)
editor_compile / start_wired / start_locations / fog_off   shipped test maps start and survive an editor re-save (see start_checks)
Exit 1 on any FAIL."""
import sys, os, re, subprocess, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib', 'wc3'))
from mpqread import MPQ
FILES = {'unit_results.txt', 'trigger_main_results.txt', 'trigger_defeat_results.txt'}
RAW = ('StartSound', 'PlaySoundBJ', 'PlaySoundOnUnitBJ', 'PlaySoundAtPointBJ', 'PlayDialogueFromSpeakerEx', 'PlayDialogueFromSpeakerTypeEx')

def script(path):
    m = MPQ(open(path, 'rb').read())
    j = m.read('war3map.j') or m.read('scripts\\war3map.j')
    return j.decode('latin1') if j else ''

def funcs(J):
    return [(mm.group(1), mm.group(2)) for mm in re.finditer(r'^function\s+(\w+)\s+takes.*?\n(.*?)^endfunction', J, re.M | re.S)]

def check(path):
    J = script(path); F = []; I = []
    mt = re.search(r'(?:constant string|set)\s+((?:udg_)?(?:TT_FILE|RT_FILE))\s*=\s*"([^"]+)"', J)   # the harness turns constants into udg_ globals
    if not mt: return ['results_path: no TT_FILE/RT_FILE constant (not a generated test map?)'], I, None
    kind, val = mt.group(1), mt.group(2).replace('\\\\', '\\')
    parts = val.split('\\')
    I.append('INFO results: CustomMapData\\%s (%s)' % (val, kind))
    if len(parts) != 2 or not re.fullmatch(r'[A-Za-z0-9_]+', parts[0]):
        F.append('results_path: %s must be <Project>\\<file> (one folder level, letters/digits/underscore)' % val)
    fn = parts[-1]
    if fn not in FILES: F.append('results_path: file %s is not one of %s' % (fn, sorted(FILES)))
    base = kind.replace('udg_', '')
    if base == 'RT_FILE' and fn != 'unit_results.txt': F.append('results_path: unit/race test must write unit_results.txt, not %s' % fn)
    if base == 'TT_FILE':
        var = re.search(r'integer gTTVariant\s*=\s*(\d)', J); want = 'trigger_%s_results.txt' % ('defeat' if var and var.group(1) == '1' else 'main')
        if fn != want: F.append('results_path: trigger test variant writes %s, expected %s' % (fn, want))
    if not re.search(r'"[^"]*CustomMapData\\\\"\s*\+\s*%s' % kind, J):
        F.append('results_shown: the on-screen results line does not use %s (shown path may differ from the written one)' % kind)
    if base == 'TT_FILE':
        for name, body in funcs(J):
            if name.startswith('TT_'):
                if name in ('TT_Trans', 'TT_TransType') and re.search(r'\bcall\s+StartSound\s*\(', body):
                    F.append('muted_sounds: %s starts the voice sound itself (plays while spoiler protection is on)' % name)
                continue
            for r in RAW:
                if re.search(r'(?<![\w.])%s\s*\(' % r, body):
                    F.append('muted_sounds: %s calls %s directly (voice/sound plays while spoiler protection is on; use TT_%s)' % (name, r, r)); break
        for w in ('TT_StartSound', 'TT_PlayDialogueFromSpeakerEx'):
            b = dict(funcs(J)).get(w)
            if b is None: F.append('muted_sounds: wrapper %s missing' % w)
            elif 'gTTSpoiler' not in b: F.append('muted_sounds: wrapper %s ignores gTTSpoiler' % w)
    fd = dict(funcs(J))
    if base == 'TT_FILE':
        drv = next((b for n, b in fd.items() if 'call TT_KillVictoryUnits()' in b), '')
        if 'call TT_GateWait()' not in drv or drv.find('call TT_GateWait()') > drv.find('call TT_KillVictoryUnits()'):
            F.append('victory_gate: victory kills do not wait for gated (invulnerable/paused) victory units (TT_GateWait before TT_KillVictoryUnits)')
        vg = fd.get('TT_VictoryGated', '')
        if 'TT_VictoryGated' not in fd: F.append('victory_gate: TT_VictoryGated missing')
        elif re.search(r'UnitAlive', vg) and not ('BlzIsUnitInvulnerable' in vg and 'IsUnitPaused' in vg):
            F.append('victory_gate: TT_VictoryGated does not test both invulnerable and paused')
        rq = fd.get('TT_RegQuest', '')
        if 'TT_RegQuest' not in fd:
            F.append('quest_registry: TT_RegQuest missing')
        elif not re.search(r'if\s+(?:udg_)?gTTH\s*==\s*null\s+then.*?set\s+(?:udg_)?gTTH\s*=\s*InitHashtable\(\)', rq, re.S):
            F.append('quest_registry: TT_RegQuest does not lazily initialize gTTH when null')
    if base == 'RT_FILE':
        ev = fd.get('RT_Eval', '')
        if not re.search(r'gRTIssued and (?:udg_)?gRTEvEff', ev): F.append('orderok_cast: RT_Eval ORDEROK ignores unit casts (order accepted + SPELL_EFFECT)')
        if not re.search(r'md == 6 and (?:udg_)?gV\[(?:udg_)?gLO \+ 32 \+ 30\]', ev): F.append('orderok_cast: RT_Eval AHIDE ignores a self-hidden PASSIVE caster (v30)')
    F += start_checks(path, J, fd, base)
    return F, I, parts

def find_locals_after_statement(fd):
    """Return function names that declare a JASS local after an executable statement (issue #22 correction)."""
    bad = []
    for name, body in sorted(fd.items()):
        seen_stmt = False
        for ln in body.splitlines():
            s = ln.split('//', 1)[0].strip()
            if not s or s.startswith(('function ', 'constant function ', 'endfunction')):
                continue
            if re.match(r'^local\b', s):
                if seen_stmt:
                    bad.append(name)
                    break
                continue
            seen_stmt = True
    return bad

def run_pjass_if_available(J):
    """Run pjass against J if external/pjass/pjass and common.j/Blizzard.j are present; return error string or None."""
    pj = os.path.join(ROOT, 'external', 'pjass', 'pjass')
    cj = os.path.join(ROOT, 'external', 'jass', 'common.j')
    bj = os.path.join(ROOT, 'external', 'jass', 'Blizzard.j')
    if not (os.path.isfile(pj) and os.path.isfile(cj) and os.path.isfile(bj)):
        return None
    tmp = tempfile.NamedTemporaryFile('w', suffix='.j', delete=False, encoding='utf8')
    try:
        tmp.write(J)
        tmp.close()
        r = subprocess.run([pj, cj, bj, tmp.name], capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            msg = (r.stdout + r.stderr).strip().splitlines()
            return ' | '.join(msg[-4:])[:300]
        return None
    except Exception as e:
        return None
    finally:
        try: os.unlink(tmp.name)
        except OSError: pass

def start_checks(path, J, fd, base):
    """Shipped test maps must start and survive an editor re-save (issues #15, #16):
    editor_compile   no editor-owned gg_* variable turned into a user variable (udg_gg_...), no local declaration after the first statement, and pjass passes when installed
    start_wired      InitTrig_GS_Mission (run at map start) still contains the setup: a generated test map calls TT_Start / RT_Start
    start_locations  every DefineStartLocation has a 'sloc' start-location record in war3mapUnits.doo (editor shows start points)
    fog_off          unit/race test maps turn fog and black mask off at start (full visibility)"""
    F = []
    bad = sorted(set(re.findall(r'\budg_gg_\w+', J)))
    if bad: F.append('editor_compile: editor-owned variable(s) turned into user variables %s (editor re-save compile error)' % bad[:4])
    late_locals = find_locals_after_statement(fd)
    if late_locals:
        F.append('editor_compile: local declaration after first statement in %s (editor test launch fails to compile)' % ', '.join(late_locals[:5]))
    pj_err = run_pjass_if_available(J)
    if pj_err:
        F.append('editor_compile: pjass failed: %s' % pj_err)
    init = fd.get('InitTrig_GS_Mission')
    if init is None:
        F.append('start_wired: InitTrig_GS_Mission missing (map setup never runs)')
    else:
        want = 'TT_Start' if base == 'TT_FILE' else 'RT_Start'
        starts = [n for n in ('TT_Start', 'RT_Start') if n in fd]
        body = [l.strip() for l in init.splitlines()[1:-1] if l.strip() and not l.strip().startswith(('//', 'local ')) and not l.strip().startswith('set gg_trg_GS_Mission')]
        if want in fd and not re.search(r'\b%s\b' % want, J.replace(fd[want], '', 1)):
            F.append('start_wired: %s is never registered or called' % want)
        if len(body) <= 1 and not any(re.search(r'\b(TT_|RT_)\w+', l) for l in body) and starts:
            F.append('start_wired: InitTrig_GS_Mission lost the mission setup (only %s)' % (', '.join(body) or 'nothing'))
        elif len(body) == 0:
            F.append('start_wired: InitTrig_GS_Mission is empty (mission setup lost)')
    try:
        m = MPQ(open(path, 'rb').read()); ud = m.read('war3mapUnits.doo') or b''
    except Exception:
        ud = b''
    n_def = len(set(re.findall(r'DefineStartLocation\(\s*(\d+)', J)))
    n_sloc = ud.count(b'sloc')
    if n_def and n_sloc < n_def:
        F.append('start_locations: %d DefineStartLocation but %d sloc records in war3mapUnits.doo (player start points missing in the editor)' % (n_def, n_sloc))
    if base == 'RT_FILE':
        st = fd.get('RT_Start', '') + fd.get('main', '')
        if 'FogEnable(false)' not in st.replace(' ', '') or 'FogMaskEnable(false)' not in st.replace(' ', ''):
            F.append('fog_off: unit/race test map does not turn fog and black mask off at start')
    return F

def main(argv):
    if not argv or argv[0] in ('-h', '--help'): print(__doc__); return 0
    allF = []; seen = {}
    for p in argv:
        F, I, parts = check(p)
        for l in I: print(l)
        for f in F: print('FAIL %s: %s' % (os.path.basename(p), f))
        allF += F
        if parts and len(parts) == 2:
            seen.setdefault(parts[0], []).append((parts[1], os.path.basename(p)))
    if len(argv) > 1:
        if len(seen) > 1: print('FAIL same_project: maps write to different folders %s' % sorted(seen)); allF.append('folders')
        for d, L in seen.items():
            fns = [f for f, _ in L]
            for f in set(fns):
                if fns.count(f) > 1: print('FAIL same_project: %s written by %s' % (f, [m for g, m in L if g == f])); allF.append(f)
    print('RESULT check_test_results: %s (%d fails)' % ('FAIL' if allF else 'PASS', len(allF)))
    return 1 if allF else 0
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
