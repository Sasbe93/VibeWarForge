#!/usr/bin/env python3
"""check_voice_delivery: every voiced dialogue line carries delivery notes (rule voice_delivery; VO markup v1,
docs/voice-delivery-markup.md, tools/lib/voice_delivery.py).
Derives dialogue function parameter indices independently from jass_story.j / Blizzard.j / war3map.j and
FAILs on drift from voice_tts.SPECS so generator and check cannot share a blind table.
Reports WATCH when 0 voiced lines are inspected (never silent PASS).
FAIL when a voiced line (a dialogue call whose sound is gVoice[k], also via mission wrappers)
  * has no `// VO: <script>` comment on its call line,
  * its script has no [emotion: ...] at the start,
  * its script words differ from the subtitle words (punctuation may differ),
  * the subtitle has a short clause (1-2 words between punctuation), an exclamation or a dramatic beat (ellipsis/dash)
    but the script has no *stress* and no pause marker ((0.3), (beat), ..., ' - '),
  * a pause inside the line is outside 0.1-0.6 s,
  * a speaker has no voice profile in Voice_Script*.md next to the map (written by voice_tts.apply from voices={...}),
  * voice_tts.SPECS disagrees with the actual JASS function signature (voice_specs_drift).
Usage: check_voice_delivery.py map.w3x [...]"""
import sys, os, re, glob
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
sys.path.insert(0, os.path.join(H, '..', 'lib'))
sys.path.insert(0, os.path.join(H, '..', 'lib', 'wc3'))
from w3common import open_map
import voice_tts as V, voice_delivery as VD

DIALOGUE_FUNCS = (
    'StorySay', 'StorySayType', 'StoryLine',
    'TransmissionFromUnitWithNameBJ', 'TransmissionFromUnitTypeWithNameBJ',
)


def _split_args(s):
    out = []; d = 0; q = False; cur = ''
    for i, ch in enumerate(s):
        if ch == '"' and (i == 0 or s[i - 1] != '\\'):
            q = not q
        if not q:
            if ch == '(': d += 1
            elif ch == ')': d -= 1
            elif ch == ',' and d == 0:
                out.append(cur.strip()); cur = ''; continue
        cur += ch
    if cur.strip(): out.append(cur.strip())
    return out


def _sig_spec(params_str):
    P = [(x.strip().split()[0], x.strip().split()[-1]) for x in params_str.split(',') if x.strip() and x.strip() != 'nothing']
    def find_idx(typ, names):
        for i, (t, n) in enumerate(P):
            if t == typ and n.lower() in names:
                return i
        return None
    snd_i = find_idx('sound', ('snd', 'soundhandle', 's'))
    dur_i = find_idx('real', ('dur', 'timeval', 'duration', 'd'))
    name_i = find_idx('string', ('unitname', 'name', 'speaker'))
    msg_i = find_idx('string', ('message', 'text', 'msg'))
    if None in (name_i, msg_i, snd_i, dur_i):
        return None
    return (name_i, msg_i, snd_i, dur_i)


def independent_specs(extra_jass=''):
    """Derive dialogue parameter index tuples directly from JASS declarations (not from voice_tts.SPECS)."""
    root = os.path.abspath(os.path.join(H, '..', '..'))
    hdr = os.environ.get('JASS_HEADERS') or os.path.join(root, 'external', 'jass')
    sources = []
    for cand in (os.path.join(H, 'jass_story.j'), os.path.join(hdr, 'Blizzard.j')):
        if os.path.isfile(cand):
            sources.append(open(cand, encoding='utf-8', errors='replace').read())
    if extra_jass:
        sources.append(extra_jass)
    specs = {}
    for text in sources:
        for m in re.finditer(r'(?m)^\s*function\s+(\w+)\s+takes\s+([^\n]*?)\s+returns\s+\w+', text):
            fn, ps = m.groups()
            if fn in DIALOGUE_FUNCS:
                sp = _sig_spec(ps)
                if sp is not None:
                    specs[fn] = sp
    return specs


def independent_wrappers(j, base_specs):
    W = {}
    for m in re.finditer(r'(?ms)^function (\w+) takes ([^\n]*?) returns \w+\n(.*?)^endfunction', j):
        fn, params, body = m.groups()
        if fn.startswith(('Story', 'Voice')) or ' sound ' not in ' ' + params + ' ':
            continue
        P = [x.strip().split()[-1] for x in params.split(',') if x.strip()]
        for c in re.finditer(r'call (\w+)\((.*)\)', body):
            sp = base_specs.get(c.group(1)) or W.get(c.group(1))
            if not sp:
                continue
            a = _split_args(c.group(2))
            if max(i for i in sp if i is not None) >= len(a) or a[sp[2]] not in P:
                continue
            i_of = lambda i: (P.index(a[i]) if i is not None and a[i] in P else None)
            if i_of(sp[1]) is None:
                continue
            W[fn] = (i_of(sp[0]), i_of(sp[1]), P.index(a[sp[2]]), i_of(sp[3]))
            break
    return W


def voiced_lines(j, base_specs=None):
    """[(line_no, speaker, subtitle, script)] for every dialogue call that plays gVoice[k]"""
    if base_specs is None:
        real_specs = independent_specs(j)
        base_specs = dict(real_specs)
        for k, v in V.SPECS.items():
            base_specs.setdefault(k, v)
    W = independent_wrappers(j, base_specs)
    specs = dict(base_specs, **W)
    out = []; fn = ''
    for n, l in enumerate(j.split('\n')):
        s = l.strip()
        if s.startswith('function '): fn = s.split()[1]
        if fn.startswith(('Story', 'Voice')) or fn in W: continue
        c = re.match(r'call (\w+)\((.*?)\)\s*(//.*)?$', s)
        if not c or c.group(1) not in specs: continue
        a = _split_args(c.group(2)); sp = specs[c.group(1)]
        if sp[2] >= len(a) or not a[sp[2]].startswith('gVoice[') or sp[1] >= len(a) or not a[sp[1]].startswith('"'): continue
        name = (V.jtext(a[sp[0]]) if a[sp[0]].startswith('"') else a[sp[0]]) if sp[0] is not None else c.group(1)
        out.append((n + 1, name, V.jtext(a[sp[1]]), V.vo_comment(s)))
    return out


def check_jass(j, profiles=None):
    """Check delivery notes and spec drift on raw JASS text. Returns (fails, warns, lines_inspected)."""
    E = []; WATCH = []
    real_specs = independent_specs(j)
    for fn_name, real_sp in real_specs.items():
        if fn_name in V.SPECS and V.SPECS[fn_name] != real_sp:
            E.append('voice_specs_drift: voice_tts.SPECS[%r]=%s disagrees with JASS signature %s' % (fn_name, V.SPECS[fn_name], real_sp))
    base_specs = dict(real_specs)
    for k, v in V.SPECS.items():
        base_specs.setdefault(k, v)
    L = voiced_lines(j, base_specs)
    for n, sp, txt, sc in L:
        for e in VD.check_line(txt, sc):
            E.append('j:%d %s: %s' % (n, sp, e))
    prof = profiles or {}
    for sp in sorted({x[1] for x in L}):
        if sp not in prof:
            E.append('speaker %r has no voice profile (voices={%r: {"type": ..., "profile": "..."}} -> Voice_Script_*.md next to the map)' % (sp, sp))
    if len(L) == 0 and not E:
        WATCH.append('0 voiced dialogue lines inspected')
    return E, WATCH, L


def check(path):
    m, _ = open_map(path); j = m.read('war3map.j').decode('utf8', 'replace')
    d = os.path.dirname(os.path.abspath(path)); prof = {}
    for f in glob.glob(os.path.join(d, 'Voice_Script*.md')) + glob.glob(os.path.join(d, '*', 'Voice_Script*.md')):
        prof.update({k: v for k, v in VD.read_script_md(f)[1].items() if v and v != 'MISSING PROFILE'})
    E, WATCH, L = check_jass(j, prof)
    for w in WATCH: print('  WATCH ' + w)
    for e in E[:30]: print('  FAIL ' + e)
    if len(E) > 30: print('  ... %d more' % (len(E) - 30))
    print('%s RESULT %s (%d voiced lines, %d with notes, %d FAIL, %d WATCH)' % (path, 'FAIL' if E else 'OK', len(L), sum(1 for x in L if x[3]), len(E), len(WATCH)))
    return E


if __name__ == '__main__':
    bad = 0
    for p in sys.argv[1:]: bad += bool(check(p))
    sys.exit(1 if bad else 0)
