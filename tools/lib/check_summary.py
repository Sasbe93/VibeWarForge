"""Summarise the raw outputs of a check run and decide pass or fail.

tools/wc3/run_all_checks.sh stores every check's full output in a log folder (plus optional .rc exit-code sidecars);
this module reads them back. A check counts as FAIL when one of its output lines is a FAIL finding (a line starting
with FAIL, or a RESULT line that reports a FAIL count other than 0). A check counts as CRASH when it prints a
Traceback, reports CRASH/TIMEOUT/MISSING, times out (rc=124/137), is missing (rc=127), or exits non-zero with
no recognised FAIL/WARN output (or leaves an empty output file).

usage: python3 tools/lib/check_summary.py LOGDIR      prints the FAIL list, exits 1 on any FAIL, 2 on a crash
       from check_summary import classify, summarise
"""
import sys, os, re, json

_SKIP = re.compile(r'^(INFO|OK|PASS|WATCH|WARN|#|--)\b')
_FAIL_START = re.compile(r'^(?:[\w./\\: -]*?:\s+)?FAIL\b')
_RESULT_FAIL = re.compile(r'\bRESULT\b.*\bFAIL\b')
_ZERO_FAIL = re.compile(r'\b0 FAILs?\b|\(0 fails?\)|\bPASS\b', re.I)
_N_FAIL = re.compile(r'\b([1-9]\d*) FAIL')
_CRASH_MARK = re.compile(r'^(?:CRASH|TIMEOUT|MISSING):', re.M)

def classify(text, rc=None):
    """-> (status, fail_lines) with status 'FAIL', 'CRASH', 'WARN' or 'OK'."""
    fails = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or _SKIP.match(line): continue
        if _FAIL_START.match(line) and not line.startswith(('INFO', 'OK ')):
            fails.append(line); continue
        if _RESULT_FAIL.search(line) and (not _ZERO_FAIL.search(line) or _N_FAIL.search(line)):
            fails.append(line)
    if 'Traceback (most recent call last)' in text:
        return 'CRASH', fails
    if _CRASH_MARK.search(text):
        marks = [l.strip() for l in text.splitlines() if _CRASH_MARK.match(l.strip())]
        return 'CRASH', (marks + fails)[:8]
    if rc is not None and rc in (124, 127, 137):
        reason = 'timeout' if rc in (124, 137) else 'missing script'
        return 'CRASH', [f'CRASH: {reason} (rc={rc})'] + fails
    if not text.strip():
        return 'CRASH', ['CRASH: empty check output']
    if fails:
        return 'FAIL', fails
    if rc is not None and rc != 0 and not re.search(r'^\s*(?:WARN|WATCH)\b', text, re.M):
        return 'CRASH', [f'CRASH: exited rc={rc} with no FAIL/WARN finding']
    if re.search(r'^\s*WARN\b', text, re.M):
        return 'WARN', []
    return 'OK', []

def summarise(logdir):
    res = {}
    for f in sorted(os.listdir(logdir)):
        if not f.endswith('.out'): continue
        name = f[:-4]
        text = open(os.path.join(logdir, f), encoding='utf8', errors='replace').read()
        rc = None
        rc_path = os.path.join(logdir, name + '.rc')
        if os.path.isfile(rc_path):
            try:
                rc = int(open(rc_path, encoding='utf8').read().strip())
            except ValueError:
                rc = None
        st, fl = classify(text, rc=rc)
        res[name] = {'status': st, 'fails': fl[:8]}
        if rc is not None:
            res[name]['rc'] = rc
    return res

def main():
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    res = summarise(sys.argv[1])
    nf = [k for k, v in res.items() if v['status'] == 'FAIL']; nc = [k for k, v in res.items() if v['status'] == 'CRASH']
    nw = [k for k, v in res.items() if v['status'] == 'WARN']
    if '--json' in sys.argv:
        print(json.dumps({'checks': res, 'fail': nf, 'crash': nc, 'warn': nw}, indent=1))
    else:
        for k in nf: print(f'== FAIL {k}: {res[k]["fails"][0][:240]}')
        for k in nc:
            msg = f': {res[k]["fails"][0][:240]}' if res[k].get('fails') else ''
            print(f'== CRASH {k}{msg}')
        print(f'== RESULT run_all_checks: {len(nf)} FAIL, {len(nc)} CRASH, {len(nw)} WARN, {len(res)} checks'
              + (' - NOT deliverable: fix every FAIL and CRASH' if nf or nc else ' - 0 FAIL'))
    if '--emit-reports' in sys.argv and (nf or nc):
        try:
            inbox = 'feedback/inbox'
            if '--report-inbox' in sys.argv:
                idx = sys.argv.index('--report-inbox')
                if idx + 1 < len(sys.argv): inbox = sys.argv[idx + 1]
            fb_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'feedback')
            if fb_dir not in sys.path: sys.path.insert(0, fb_dir)
            import report as FB_R
            items = [(k, res[k]['fails'][0] if res[k]['fails'] else f'{k} failed') for k in nf]
            items += [(k, f'{k} crashed') for k in nc]
            FB_R.emit_from_failures(items, inbox=inbox, severity='error')
        except Exception:
            pass
    sys.exit(2 if nc else 1 if nf else 0)

if __name__ == '__main__':
    main()
