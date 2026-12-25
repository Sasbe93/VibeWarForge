#!/usr/bin/env python3
"""Report the size of a WC3 map and warn when it exceeds a size budget for the target version (WC3-MODEL-SIZE-BUDGET).

  python3 tools/wc3/check_size_budget.py MAP.w3x [MORE ...] [--target reforged|1.32|1.29|1.27b|1.26|1.24a] [--budget-mb N]

Prints the map file size, the version limit, the largest imported files (uncompressed) and WARN when the map is above
the budget (default: half of the target limit; reforged = 500 MB, 1.32 = 256 MB, 1.29 = 128 MB, 1.26 = 8 MB, 1.24a = 4 MB).
Also WARN when the map is above the version limit itself. Exit code 0 unless a file cannot be read (2).
Warning only and standalone: it is not part of the delivery gate and changes no other check.
Limits are from public sources, see docs/wc3-custom-model-size-budget.md; static sizes do not prove hosting works.
"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib', 'wc3'))
from mpqread import MPQ

LIMITS = {'reforged': 500, '1.32': 256, '1.31': 128, '1.29': 128, '1.27b': 128, '1.26': 8, '1.24b': 8, '1.24a': 4}
MB = 1024 * 1024
ASSET_EXT = ('.mdx', '.mdl', '.blp', '.dds', '.tga', '.mp3', '.wav', '.ogg', '.flac')

def imported(path):
    m = MPQ(open(path, 'rb').read())
    lf = m.read('(listfile)')
    if not lf: return None
    out = []
    for x in lf.decode('utf8', 'replace').split():
        n = x.replace('/', '\\').lower()
        if n in ('war3map.imp',) or n.endswith('vibeforge_provenance.json') or n in ('war3mapmap.blp', 'war3mappreview.tga'): continue
        if 'imported' in n or n.startswith('_hd.w3mod') or n.endswith(ASSET_EXT):
            b = m.read(x)
            out.append((len(b) if b else 0, x))
    return sorted(out, reverse=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('maps', nargs='+')
    ap.add_argument('--target', default='reforged', choices=sorted(LIMITS), help='target game version (default reforged)')
    ap.add_argument('--budget-mb', type=float, help='warning threshold in MB (default half of the target limit)')
    ap.add_argument('--top', type=int, default=10)
    a = ap.parse_args()
    limit = LIMITS[a.target]; budget = a.budget_mb if a.budget_mb is not None else limit / 2.0
    rc = 0
    for p in a.maps:
        try:
            size = os.path.getsize(p) / MB; imp = imported(p)
        except Exception as e:
            print('ERROR %s: %s' % (p, e)); rc = 2; continue
        print('%s: %.2f MB (target %s, limit %d MB, warning budget %.2f MB)' % (p, size, a.target, limit, budget))
        if imp is None: print('  imported files: no (listfile) in the archive, cannot list')
        elif imp:
            print('  imported/asset files: %d, %.2f MB uncompressed; largest:' % (len(imp), sum(s for s, _ in imp) / MB))
            for s, k in imp[:a.top]: print('    %8.2f MB  %s' % (s / MB, k))
        else: print('  imported/asset files: none')
        if size > limit:
            print('  WARN above the %s map size limit of %d MB (WC3-MODEL-SIZE-BUDGET)' % (a.target, limit))
        elif size > budget:
            print('  WARN size budget: %.2f MB > %.2f MB (WC3-MODEL-SIZE-BUDGET); tell the user and propose savings (docs/wc3-custom-model-size-budget.md)' % (size, budget))
        else:
            print('  OK within size budget %.2f MB (%.0f%% used)' % (budget, 100.0 * size / budget))
    sys.exit(rc)

if __name__ == '__main__':
    main()
