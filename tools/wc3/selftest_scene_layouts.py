#!/usr/bin/env python3
"""Selftest for scene_layouts.py, check_scene_layouts.py and catalogues/wc3_scenes/scenes.json.
  python3 tools/wc3/selftest_scene_layouts.py   (exit 1 on failure)"""
import json
import math
import os
import random
import sys
import tempfile

H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H]
import scene_layouts as SL
import check_scene_layouts as CSL

FAILS = []


def expect(name, cond, detail=''):
    print(('  ok   ' if cond else '  FAIL ') + name + (f' ({detail})' if not cond and detail else ''))
    if not cond:
        FAILS.append(name)


def main():
    # 1. Catalogue passes validation cleanly with diverse layout types
    errs, warns, info = CSL.check_catalogue()
    expect('catalogue no errors', not errs, str(errs))
    expect('catalogue no warnings', not warns, str(warns))

    cat = json.load(open(os.path.join(H, '..', '..', 'catalogues', 'wc3_scenes', 'scenes.json'), encoding='utf8'))
    types_seen = {s.get('layout_type') for s in cat['scenes']}
    expect('catalogue covers all 8 layout types', types_seen == set(SL.LAYOUT_TYPES), str(types_seen))
    ring_scenes = [s for s in cat['scenes'] if s['layout_type'] == 'ring']
    expect('catalogue restricts rings (<=10%)', 1 <= len(ring_scenes) <= 10, str(len(ring_scenes)))
    bad_str = [s['id'] for s in cat['scenes'] if 'half circle behind/next to' in s.get('layout', '')]
    expect('catalogue has no boilerplate half-circle text', not bad_str, str(bad_str[:5]))

    # 2. All 8 layout generators produce expected counts and distinct geometries
    rr = random.Random(42)
    for lt in SL.LAYOUT_TYPES:
        pts = SL.place_layout(lt, 100.0, 200.0, 6, rr=rr, radius=240.0, facing=0.0)
        expect(f'place_layout {lt} count=6', len(pts) == 6)
        expect(f'place_layout {lt} finite', all(math.isfinite(x) and math.isfinite(y) and math.isfinite(a) for x, y, a in pts))

    line_pts = SL.place_layout('line_along_path', 0.0, 0.0, 6, rr=random.Random(1), radius=260.0, facing=0.0)
    dx_line = max(p[0] for p in line_pts) - min(p[0] for p in line_pts)
    dy_line = max(p[1] for p in line_pts) - min(p[1] for p in line_pts)
    expect('line_along_path elongated across facing', dy_line > dx_line * 2.0, f'dx={dx_line:.1f}, dy={dy_line:.1f}')

    pile_pts = SL.place_layout('pile', 0.0, 0.0, 6, rr=random.Random(1), radius=260.0, facing=0.0)
    max_r_pile = max(math.hypot(p[0], p[1]) for p in pile_pts)
    expect('pile stays compact (<0.6 radius)', max_r_pile < 156.0, f'max_r={max_r_pile:.1f}')

    ring_pts = SL.place_layout('ring', 0.0, 0.0, 6, rr=random.Random(1), radius=260.0, facing=0.0)
    fit = CSL._fit_circle([(p[0], p[1], 'LOcr') for p in ring_pts])
    expect('ring fits a closed circle', fit is not None and fit[4] >= 260.0 and fit[5] >= 5, str(fit))

    # 3. Defaults never return ring for general purposes
    for p in ('nest', 'trap', 'lair', 'camp', 'settlement', 'wreck', 'graveyard', 'ruin', 'landmark'):
        lt = SL.default_layout(purpose=p, salt=0)
        expect(f'default_layout({p}) is not ring', lt != 'ring', lt)
    expect('default_layout(ritual) is ring', SL.default_layout(purpose='ritual') == 'ring')
    expect('place_offsets scales to cell units', max(abs(x) for x, y, _ in SL.place_offsets('pile', 4, rr=random.Random(1), radius_cells=1.7)) < 2.0)

    # 4. Checker catches bad fixtures and accepts good fixtures
    with tempfile.TemporaryDirectory() as td:
        mp = os.path.join(td, 'test.w3x')
        side = os.path.join(td, 'test.scenes.json')
        open(mp, 'wb').close()

        # Bad: ring used on a graveyard
        json.dump([{'name': 'Old Graves', 'xy': [0, 0], 'purpose': 'graveyard', 'link': 'graves', 'layout': 'ring'}], open(side, 'w'))
        e, w, _ = CSL.check_map(mp)
        expect('flags ring on graveyard', any('scene_ring_misuse' in x for x in e), str(e))

        # Exempt via RING_OK
        note = os.path.join(td, 'Design_Note.md')
        open(note, 'w').write('RING_OK Old Graves :: intentional stone barrow circle\n')
        e, w, _ = CSL.check_map(mp, [note])
        expect('RING_OK exempts ring_misuse', not e, str(e))
        os.remove(note)

        # Good: ring used on a ritual scene + varied layouts
        json.dump([
            {'name': 'Blood Altar', 'xy': [0, 0], 'purpose': 'ritual', 'link': 'ritual', 'layout': 'ring'},
            {'name': 'Hill Camp', 'xy': [2000, 0], 'purpose': 'camp', 'link': 'camp', 'layout': 'against_backdrop'},
            {'name': 'Road Watch', 'xy': [4000, 0], 'purpose': 'trap', 'link': 'ambush', 'layout': 'line_along_path'},
        ], open(side, 'w'))
        e, w, _ = CSL.check_map(mp)
        expect('allows ring on ritual + varied layouts', not e and not w, f'e={e} w={w}')

        # Warn: all 3 declared scenes share one layout
        json.dump([
            {'name': 'Camp A', 'xy': [0, 0], 'purpose': 'camp', 'link': 'a', 'layout': 'against_backdrop'},
            {'name': 'Camp B', 'xy': [2000, 0], 'purpose': 'camp', 'link': 'b', 'layout': 'against_backdrop'},
            {'name': 'Camp C', 'xy': [4000, 0], 'purpose': 'camp', 'link': 'c', 'layout': 'against_backdrop'},
        ], open(side, 'w'))
        e, w, _ = CSL.check_map(mp)
        expect('warns on single shared layout across >=3 scenes', not e and any('scene_single_layout' in x for x in w), f'e={e} w={w}')

        # Bad: unknown layout
        json.dump([{'name': 'X', 'xy': [0, 0], 'purpose': 'camp', 'link': 'x', 'layout': 'spiral_bogus'}], open(side, 'w'))
        e, w, _ = CSL.check_map(mp)
        expect('flags unknown layout', any('scene_unknown_layout' in x for x in e), str(e))

    print(f'selftest_scene_layouts: {"FAIL" if FAILS else "OK"} ({len(FAILS)} failures)')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
