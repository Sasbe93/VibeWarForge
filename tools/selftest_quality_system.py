"""Selftest for the quality-system checks (docs/quality-system.md): design brief, voice audio, self-review shortcut
admissions, rule traceability and (Warcraft III) the anti-gaming script check, each on good and bad fixtures.
  python3 tools/selftest_quality_system.py        (run from the repository root; exit 1 if a fixture misbehaves)"""
import os, sys, io, wave, struct, math, random, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'lib')]
import design_brief as DB, voice_audio as VA, self_review as SR, check_rule_traceability as TR
F = []
def expect(name, got_fail, want_fail):
    ok = bool(got_fail) == want_fail
    print(('  ok   ' if ok else '  FAIL ') + name)
    if not ok: F.append(name)

GOOD = '''TARGET_DURATION: 12 :: Easy 15 / Hard 10 :: Hold the ford=12
POWER_BUDGET: hero and six footmen with one mine :: two enemy bases with towers and steady waves :: the enemy has twice the army
FIRST_CONTACT: 1:30 :: the first wave crosses the ford at the old mill :: objective 6:00 (ford held at the earliest)
VARIETY: first defence mission of the campaign on a river map :: start in the south-west instead of the north
SYSTEM_VALUE: outpost watchtowers :: spend lumber on defence or army :: delays waves by 30 s :: ignored outposts fall early
RESCUE_BUDGET: 4 :: 400 gold worth of workers :: capped at one mining line so the economy stays balanced
CHOICE_INTEGRITY: hold one ford or fall back :: holding both is blocked by simultaneous wave timing :: dialogue and quest text agree
MAIN_BASE_RESERVE: 12500 :: one stock gold mine beside the hall for the planned twelve minute hold
'''
expect('design_brief: complete brief passes', DB.problems(GOOD), False)
expect('design_brief: missing SYSTEM_VALUE fails', DB.problems(GOOD.replace('SYSTEM_VALUE:', 'X:')), True)
expect('design_brief: missing RESCUE_BUDGET fails', DB.problems(GOOD.replace('RESCUE_BUDGET:', 'X:')), True)
expect('design_brief: RESCUE_BUDGET without number fails', DB.problems(GOOD.replace('RESCUE_BUDGET: 4 ::', 'RESCUE_BUDGET: few ::')), True)
expect('design_brief: missing CHOICE_INTEGRITY fails', DB.problems(GOOD.replace('CHOICE_INTEGRITY:', 'X:')), True)
expect('design_brief: missing MAIN_BASE_RESERVE fails', DB.problems(GOOD.replace('MAIN_BASE_RESERVE:', 'X:')), True)
expect('design_brief: MAIN_BASE_RESERVE without number fails', DB.problems(GOOD.replace('MAIN_BASE_RESERVE: 12500 ::', 'MAIN_BASE_RESERVE: plenty ::')), True)
expect('design_brief: missing VARIETY fails', DB.problems(GOOD.replace('VARIETY:', 'X:')), True)
expect('design_brief: placeholder fails', DB.problems(GOOD.replace('the first wave crosses', '<what the first fight is>')), True)
late = GOOD.replace('FIRST_CONTACT: 1:30', 'FIRST_CONTACT: 7:00')
expect('design_brief: contact after the objective fails', DB.problems(late), True)
expect('design_brief: late contact with a real reason passes', DB.problems(late + 'FIRST_CONTACT_LATE_OK: the opening is a quiet scouting phase by design\n'), False)

def wav(samples, fr=16000):
    b = io.BytesIO(); w = wave.open(b, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(fr)
    w.writeframes(struct.pack('<%dh' % len(samples), *[max(-32767, min(32767, int(s))) for s in samples])); w.close(); return b.getvalue()
random.seed(1)
speech = wav([random.gauss(0, 6000) * abs(math.sin(i / 1600.0)) for i in range(16000 * 2)])
speech2 = wav([random.gauss(0, 6000) * abs(math.sin(i / 1300.0)) for i in range(16000 * 2)])
expect('voice_audio: two different speech-like lines pass', VA.problems({'a.wav': speech, 'b.wav': speech2}), False)
expect('voice_audio: silence fails', VA.problems({'a.wav': wav([0] * 32000)}), True)
expect('voice_audio: constant tone fails', VA.problems({'a.wav': wav([8000 * math.sin(i * 0.2) for i in range(32000)])}), True)
expect('voice_audio: 0.1 s stub fails', VA.problems({'a.wav': wav([5000] * 1600)}), True)
expect('voice_audio: tiny mp3 fails', VA.problems({'a.mp3': b'ID3' + b'\0' * 200}), True)
expect('voice_audio: one file reused for two lines fails', VA.problems({'a.wav': speech, 'b.wav': speech}), True)

expect('self_review: admitted shortcut is found', SR.shortcuts('I skipped the voice lines for time reasons.'), True)
expect('self_review: negated shortcut is not', SR.shortcuts('Nothing was faked and no work was skipped.'), False)
expect('self_review: metric admission is found', SR.admissions('the extra wave also carried the action count over the band'), True)

d = tempfile.mkdtemp(prefix='qs_trace_')
try:
    os.makedirs(os.path.join(d, 'docs', 'rules')); os.makedirs(os.path.join(d, 'tools', 'x'))
    open(os.path.join(d, 'tools', 'deliver.py'), 'w').write('# gate:design_brief\nimport check_real\n')
    open(os.path.join(d, 'tools', 'x', 'check_real.py'), 'w').write('')
    open(os.path.join(d, 'tools', 'x', 'check_idle.py'), 'w').write('')
    rule = '### R-{0}: t\n\n- **Rule:** r\n- **Why:** w\n- **Verify:** {1}\n- **Enforcement:** {2}\n\n'
    def setdoc(*rs): open(os.path.join(d, 'docs', 'rules', 'a.md'), 'w').write(''.join(rule.format(*r) for r in rs))
    setdoc(('A', 'Checks: `check_real`, `gate:design_brief`. x', 'automated'), ('B', 'by eye', 'manual'))
    TR.problems(d, write=True); expect('traceability: valid rules pass', TR.problems(d)[0], False)
    setdoc(('A', 'by eye', 'automated')); TR.problems(d, write=True)
    expect('traceability: automated rule without a check fails', TR.problems(d)[0], True)
    setdoc(('A', 'Checks: `check_missing`. x', 'partial')); TR.problems(d, write=True)
    expect('traceability: unknown check fails', TR.problems(d)[0], True)
    setdoc(('A', 'Checks: `check_idle`. x', 'partial')); TR.problems(d, write=True)
    expect('traceability: check the gate never runs fails', TR.problems(d)[0], True)
    setdoc(('A', 'Checks: `check_real`. x', 'automated'))
    expect('traceability: stale table fails', TR.problems(d)[0], True)
finally:
    shutil.rmtree(d)

g = os.path.join(ROOT, 'tools', 'wc3', 'check_check_gaming.py')
if os.path.isfile(g):
    sys.path.insert(0, os.path.dirname(g)); import check_check_gaming as CG
    wave_fn = 'function Wave{0} takes nothing returns nothing\n  call CreateUnit(Player(1), \'hfoo\', 0, 0, 0)\nendfunction\n'
    reg = 'function main takes nothing returns nothing\n' + ''.join('  call TimerStart(t, %d, false, function Wave%d)\n' % (i * 60, i) for i in range(1, 5)) + 'endfunction\n'
    J = ''.join(wave_fn.format(i) for i in range(1, 5)) + reg
    expect('check_gaming: four identical wave bodies fail', CG.run(J), True)
    expect('check_gaming: identical waves with WAVE_VARIETY_OK pass', CG.run(J, 'WAVE_VARIETY_OK: the drill sergeant sends identical squads\n'), False)
    J2 = 'function Act takes nothing returns nothing\n  // nothing\nendfunction\nfunction main takes nothing returns nothing\n  call TriggerAddAction(t, function Act)\nendfunction\n'
    expect('check_gaming: dummy trigger action fails', CG.run(J2), True)
    J3 = 'function main takes nothing returns nothing\n  call PanCameraToTimed(0, 0, 9) // PAN_OK: ok\nendfunction\n'
    expect('check_gaming: exception comment without a reason fails', CG.run(J3), True)
    J4 = 'function main takes nothing returns nothing\n  call PanCameraToTimed(0, 0, 9) // PAN_OK: the long pan follows the fleeing courier\nendfunction\n'
    expect('check_gaming: exception comment with a reason passes', CG.run(J4), False)
    J5 = wave_fn.format(9) + 'function main takes nothing returns nothing\nendfunction\n'
    expect('check_gaming: wave function nothing calls fails', CG.run(J5), True)

print('SELFTEST', 'PASS' if not F else 'FAIL (%d)' % len(F)); sys.exit(1 if F else 0)
