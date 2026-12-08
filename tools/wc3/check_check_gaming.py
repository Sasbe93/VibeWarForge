"""check_check_gaming: the map passes the checks by being good, not by tricking them (anti-gaming, docs/quality-system.md).
   python3 tools/wc3/check_check_gaming.py MAP.w3x|war3map.j [Design_Note.md]      (read-only; exit 1 on FAIL)

Reviews of agent-built maps found maps that passed checks with tricks instead of fixes. FAIL rules:
1 copied_waves: four or more wave/spawn/raid functions with an identical body (copies padded to lift a wave or action
  count). Identical waves on purpose need 'WAVE_VARIETY_OK: <reason of 4+ words>' in the design note.
2 dummy_trigger: a trigger action function whose body does nothing (empty, only comments, 'return' or DoNothing), so a
  trigger exists only to be counted.
3 false_exception_comment: a script comment that annotates a line with an exception key ('// PAN_OK: ok', '// SHORTCUT_OK: fixture') with a
  placeholder or a reason of fewer than 4 words. Exceptions belong in the design note with a concrete reason.
4 dead_function: a wave/spawn/raid function that nothing calls or registers (content that only exists for a metric)."""
import sys, os, re, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'lib', 'wc3')]
WAVE = re.compile(r'wave|spawn|raid|attack|ambush|assault', re.I)
PLACEHOLDER = re.compile(r'^\s*(<[^>]*>|tbd|todo|fixture|ok|okay|n/?a|none|yes|intended|deliberate|by design|fine|-|\.|\?)?\s*$', re.I)


def funcs(J):
    return [(m.group(1), m.group(2)) for m in re.finditer(r'^function (\w+) takes[^\n]*\n(.*?)^endfunction', J, re.S | re.M)]


def norm(body):
    b = re.sub(r'//[^\n]*', '', body)
    return re.sub(r'\s+', ' ', b).strip()


def run(J, N=''):
    E = []; F = funcs(J); names = {n for n, _ in F}
    groups = {}
    for n, b in F:
        if WAVE.search(n) and norm(b): groups.setdefault(norm(b), []).append(n)
    if not re.search(r'^\s*WAVE_VARIETY_OK:\s*(\S+\s+){3,}\S', N, re.M):
        for b, ns in groups.items():
            if len(ns) >= 4:
                E.append(f'copied_waves: {len(ns)} wave functions have the same body ({", ".join(ns[:5])}): make each wave its own '
                         'composition and timing, or WAVE_VARIETY_OK: <reason>')
    acts = set(re.findall(r'TriggerAddAction\(\s*\w+\s*,\s*function\s+(\w+)\s*\)', J))
    body = dict(F)
    for a in sorted(acts):
        if a not in body: continue
        b = norm(re.sub(r'^\s*local [^\n]*$', '', body[a], flags=re.M))
        b = re.sub(r'\b(call DoNothing\(\s*\)|return)\b', '', b).strip()
        if not b: E.append(f'dummy_trigger: trigger action {a} does nothing (a trigger that only exists to be counted)')
    for m in re.finditer(r'(?:^|[^\'"/])//\s*([A-Z][A-Z0-9_]*_OK)\s*:\s*([^\n]*)', J, re.M):
        reason = m.group(2).split('::')[-1].strip()
        if PLACEHOLDER.match(reason) or len(re.findall(r'[A-Za-z]{2,}', reason)) < 4:
            E.append(f'false_exception_comment: script comment {m.group(1)} without a concrete reason ({m.group(0)[:80]!r}); '
                     'exceptions go into the design note with 4+ words of reason')
    calls = J
    for n, _ in F:
        if WAVE.search(n) and n not in acts and not re.search(r'(function\s+' + re.escape(n) + r'\b|call\s+' + re.escape(n) +
                                                              r'\s*\(|=\s*' + re.escape(n) + r'\s*\(|\b' + re.escape(n) + r'\s*\()',
                                                              calls.replace('function ' + n + ' takes', '')):
            E.append(f'dead_function: {n} is never called or registered (content that only exists for a metric)')
    return E


if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    p = sys.argv[1]
    if p.endswith('.j'): J = open(p, encoding='latin1').read()
    else:
        from mpqread import MPQ
        m = MPQ(open(p, 'rb').read())
        J = (m.read('war3map.j') or m.read('scripts\\war3map.j') or b'').decode('latin1')
    notes = sys.argv[2:] or glob.glob(os.path.join(os.path.dirname(os.path.abspath(p)), 'Design_Note*.md'))
    N = ''.join(open(f, encoding='utf8', errors='replace').read() for f in notes if os.path.exists(f))
    E = run(J, N)
    for e in E: print('FAIL', e)
    print('RESULT %s: %d gaming sign(s)' % ('FAIL' if E else 'PASS', len(E)))
    sys.exit(1 if E else 0)
