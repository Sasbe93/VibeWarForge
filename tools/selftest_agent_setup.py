"""Selftest: the agent entry point and the delivery gate stay wired up.

Checks that AGENTS.md is the single entry point and every agent's pointer file points to it, that every repository
path AGENTS.md names exists, that the check-output classifier and the design-note test of tools/deliver.py behave on
fixtures, and that run_all_checks.sh ends with the FAIL summary and a failing exit code. Run from the repository root:
  python3 tools/selftest_agent_setup.py
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib'))
from check_summary import classify
import deliver

E = []
def need(cond, msg):
    if not cond: E.append(msg)

def read(p):
    f = os.path.join(ROOT, p)
    return open(f, encoding='utf8').read() if os.path.isfile(f) else None

agents = read('AGENTS.md')
need(agents is not None, 'AGENTS.md missing at the repository root')
for p, rx in [('CLAUDE.md', r'^@\.?/?AGENTS\.md\s*$'), ('GEMINI.md', r'^@\.?/?AGENTS\.md\s*$'),
              ('.github/copilot-instructions.md', r'AGENTS\.md'), ('.cursor/rules/warskillforge.mdc', r'AGENTS\.md')]:
    t = read(p)
    need(t is not None, f'{p} missing')
    if t: need(re.search(rx, t, re.M), f'{p} does not point to AGENTS.md')
    if t and p != '.cursor/rules/warskillforge.mdc': need(len(t) < 2000, f'{p} is longer than a pointer file: keep rules in AGENTS.md')
mdc = read('.cursor/rules/warskillforge.mdc') or ''
need(re.match(r'---\n(.*\n)*?alwaysApply:\s*true\n(.*\n)*?---\n', mdc), '.cursor rule lacks frontmatter with alwaysApply: true')
for p in ('README.md', 'AGENTS.md', 'tools/README.md'):
    t = read(p) or ''
    need(not re.search(r'tools/bw/|docs/bw-|data/bw/|\.scx\b', t), f'{p} names a Brood War path (this repository is Warcraft III only)')
if agents:
    for path in sorted(set(re.findall(r'`((?:tools|docs|templates|data)/[^`\s]+)`', agents))):
        if any(c in path for c in '<*>'): continue
        need(os.path.exists(os.path.join(ROOT, path)), f'AGENTS.md names {path}, which does not exist')
    for must in ('tools/deliver.py', 'docs/lessons.md', 'docs/quality-bar.md', 'Feedback'):
        need(must in agents, f'AGENTS.md no longer mentions {must}')

# classifier fixtures
for text, want in [('RESULT OK (0 FAIL, 0 WARN)', 'OK'), ('  FAIL x: y', 'FAIL'), ('RESULT FAIL objective_paths (3 FAIL)', 'FAIL'),
                   ('INFO hill (mission; FAIL < 25, WARN < 40)\nRESULT check: PASS (0 fails)', 'OK'), ('  WARN z', 'WARN'),
                   ('RESULT FAIL: 1 FAIL', 'FAIL'), ('RESULT OK m.w3x (0 FAIL, 4 WATCH)', 'OK'),
                   ('Traceback (most recent call last):\n  File x', 'CRASH')]:
    got = classify(text)[0]
    need(got == want, f'classify({text[:40]!r}) = {got}, want {want}')

# design-note completeness
need(deliver.note_problems('wc3', read('templates/Design_Note_example_wc3_mission.md') or '') == [],
     'the example design note no longer has every line the gate requires: ' + '; '.join(deliver.note_problems('wc3', read('templates/Design_Note_example_wc3_mission.md') or '')))
need(len(deliver.note_problems('wc3', '# empty note')) >= 6, 'an empty design note is not refused')
tmp = os.path.join(ROOT, 'output', '_selftest_note.md'); os.makedirs(os.path.dirname(tmp), exist_ok=True)
open(tmp, 'w', encoding='utf8').write('The hero walks north.\nDer Held geht nach Norden und kämpft.\n')
need(len(deliver.english_problems(tmp)) == 1, 'German text in a delivered note is not detected')
os.remove(tmp)

sh = read('tools/wc3/run_all_checks.sh') or ''
need('check_summary.py' in sh and 'exit $rc' in sh, 'run_all_checks.sh no longer ends with the FAIL summary and its exit code')

for c in ('check_ability_softlock', 'check_objective_semantics', 'check_opening_review'):
    need(c in sh and os.path.isfile(os.path.join(ROOT, 'tools', 'wc3', c + '.py')), f'{c} is not wired into run_all_checks.sh')
dv = read('tools/deliver.py') or ''
need('check_opening_review.py' in dv and 'OPENING_REVIEW.txt' in dv, 'tools/deliver.py no longer runs the opening review')
need('def foreign_map' in dv, 'tools/deliver.py no longer refuses existing/foreign maps')
for t, bad in (('Old Campaign Chapter Test (Main Run)', True), ('Trigger Test', True), ('River Ford', False), ('The Ashen Testament', False)):
    need(bool(deliver.TEST_TITLE.search(t)) == bad, f'TEST_TITLE misjudges {t!r}')
ag = read('AGENTS.md') or ''
for must in ('Play the opening', 'Never deliver an existing map', 'Never game a check'):
    need(must in ag, f'AGENTS.md lost {must!r}')


# self-review, exceptions, review prompt, rules index
for f in ('templates/Self_Review_template.md', 'tools/lib/self_review.py', 'docs/review-prompt.md', 'docs/wc3-mission-rules.md', 'tools/selftest_self_review.py'):
    need(os.path.isfile(os.path.join(ROOT, f)), f + ' is missing')
_dv = read('tools/deliver.py') or ''
need('self_review(mp, rep' in _dv and 'exceptions(text, rep)' in _dv, 'tools/deliver.py no longer runs the self-review and the exception list')
_r = {'problems': []}; deliver.exceptions('SHORTCUT_OK: North Relay :: lift-off :: <reason>\nWAVE_VARIETY_OK: the siege waves are identical on purpose because the story says so\n', _r)
need(len(_r['problems']) == 1 and len(_r['exceptions']) == 2, 'deliver.exceptions does not list both lines and refuse only the placeholder')
_ag = read('AGENTS.md') or ''
for must in ('Self-review', 'docs/review-prompt.md', 'docs/wc3-mission-rules.md'):
    need(must in _ag, f'AGENTS.md lost {must!r}')
for must in ('git pull', 'CHANGELOG.md'):
    need(must in _ag, f'AGENTS.md lost update-check rule ({must!r})')
_sp = read('START_PROMPT.md') or ''
for must in ('git pull', 'CHANGELOG.md'):
    need(must in _sp, f'START_PROMPT.md lost update-check rule ({must!r})')

for e in E: print('FAIL', e)
print('SELFTEST PASS' if not E else f'SELFTEST FAIL ({len(E)})')
sys.exit(1 if E else 0)
