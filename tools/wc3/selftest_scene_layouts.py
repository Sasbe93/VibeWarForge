#!/usr/bin/env python3
"""Selftest for scene_layouts.py, scene_compose.py and check_scene_layouts.py.
  python3 tools/wc3/selftest_scene_layouts.py   (exit 1 on failure)"""
import json
import math
import os
import random
import sys
import tempfile
from collections import Counter

H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H]
import camp_props_fit as CPF
import doodad_terrain_fit as TRF
import doodad_tileset_fit as TSF
import scene_compose as SC
import scene_layouts as SL
import check_scene_layouts as CSL

FAILS = []


def expect(name, cond, detail=''):
    print(('  ok   ' if cond else '  FAIL ') + name + (f' ({detail})' if not cond and detail else ''))
    if not cond:
        FAILS.append(name)


def main():
    # 1. Dynamic composer passes check_scene_layouts --composer cleanly
    errs, warns, info = CSL.check_composer()
    expect('composer check no errors', not errs, str(errs))
    expect('composer check no warnings', not warns, str(warns))

    # 2. Ring is ONLY emitted for ritual-like purposes across many seeds
    non_ring_purposes = ('nest', 'trap', 'lair', 'camp', 'settlement', 'wreck', 'graveyard', 'ruin', 'landmark', 'farm', 'supply', 'battle_aftermath')
    ring_violations = []
    for p in non_ring_purposes:
        for terr in ('open', 'path', 'cliff', 'water', 'trees'):
            for seed in range(20):
                lt = SC.choose_layout(terrain=terr, purpose=p, seed=seed)
                if lt == 'ring':
                    ring_violations.append((p, terr, seed))
    expect('composer never picks ring for non-ring purposes', not ring_violations, str(ring_violations[:5]))

    ring_seen_for_ritual = any(
        SC.choose_layout(terrain='open', purpose='ritual', seed=s) == 'ring'
        for s in range(60)
    )
    expect('composer allows ring for ritual', ring_seen_for_ritual)

    # 3. Layout selection responds to terrain context
    path_cnt = Counter(SC.choose_layout(terrain='path', purpose='camp', seed=s) for s in range(120))
    cliff_cnt = Counter(SC.choose_layout(terrain='cliff', purpose='camp', seed=s) for s in range(120))
    open_cnt = Counter(SC.choose_layout(terrain='open', purpose='supply', seed=s) for s in range(120))
    grave_cnt = Counter(SC.choose_layout(terrain='open', purpose='graveyard', seed=s) for s in range(120))
    expect('path favors line_along_path', path_cnt.most_common(1)[0][0] == 'line_along_path', str(path_cnt.most_common(3)))
    expect('cliff favors against_backdrop or arc', cliff_cnt.most_common(1)[0][0] in ('against_backdrop', 'arc'), str(cliff_cnt.most_common(3)))
    expect('open supply favors pile', open_cnt.most_common(1)[0][0] == 'pile', str(open_cnt.most_common(3)))
    expect('graveyard favors rows_grid', grave_cnt.most_common(1)[0][0] == 'rows_grid', str(grave_cnt.most_common(3)))

    # 4. Variety across seeds and spots (same purpose produces different scenes)
    s1 = SC.compose(tileset='L', terrain='path', family='humanoid', purpose='camp', seed=101)
    s2 = SC.compose(tileset='L', terrain='cliff', family='humanoid', purpose='camp', seed=202, avoid_layouts=[s1['layout']])
    s3 = SC.compose(tileset='L', terrain='open', family='humanoid', purpose='camp', seed=303, avoid_layouts=[s1['layout'], s2['layout']])
    expect('same purpose across spots uses different layouts', len({s1['layout'], s2['layout'], s3['layout']}) == 3,
           f"{s1['layout']}, {s2['layout']}, {s3['layout']}")
    expect('same purpose across seeds varies doodad lists', s1['doodads'] != s2['doodads'] or s2['doodads'] != s3['doodads'])

    # 5. Only stock, tileset-fitting and family-fitting doodad IDs are emitted
    stock = TRF.table()
    bad_stock = []
    bad_ts = []
    bad_fam = []
    bad_farm = []
    bad_grave = []
    for ts in ('L', 'F', 'B', 'N', 'A', 'C', 'J'):
        for fam, purp, terr in (
            ('humanoid', 'camp', 'path'),
            ('arachnid', 'nest', 'cliff'),
            ('beast', 'lair', 'trees'),
            ('mindless_undead', 'ritual', 'open'),
            ('humanoid', 'graveyard', 'open'),
            ('humanoid', 'farm', 'open'),
            ('humanoid', 'supply', 'open'),
            ('humanoid', 'wreck', 'water'),
        ):
            sc = SC.compose(tileset=ts, terrain=terr, family=fam, purpose=purp, seed=7 + ord(ts))
            expect(f'compose({ts},{fam},{purp}) non-empty', len(sc['doodads']) >= 2, sc['summary'])
            for did in sc['doodads']:
                if did not in stock:
                    bad_stock.append((ts, purp, did))
                elif not TSF.fits(did, ts)[0]:
                    bad_ts.append((ts, purp, did))
                if CPF.forbidden(did, fam):
                    bad_fam.append((ts, fam, purp, did))
                if purp != 'farm' and did in SC.FARM_IDS:
                    bad_farm.append((ts, purp, did))
                if purp != 'graveyard' and did in SC.GRAVE_IDS:
                    bad_grave.append((ts, purp, did))
    expect('only stock doodad IDs emitted', not bad_stock, str(bad_stock[:5]))
    expect('only tileset-fitting IDs emitted', not bad_ts, str(bad_ts[:5]))
    expect('no family-forbidden IDs emitted', not bad_fam, str(bad_fam[:5]))
    expect('no farm props outside farm scenes', not bad_farm, str(bad_farm[:5]))
    expect('no graves outside graveyard scenes', not bad_grave, str(bad_grave[:5]))

    # 6. All 8 layout generators produce expected counts and distinct geometries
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

    # 7. Defaults never return ring for general purposes
    for p in ('nest', 'trap', 'lair', 'camp', 'settlement', 'wreck', 'graveyard', 'ruin', 'landmark'):
        lt = SL.default_layout(purpose=p, salt=0)
        expect(f'default_layout({p}) is not ring', lt != 'ring', lt)
    expect('default_layout(ritual) is ring', SL.default_layout(purpose='ritual') == 'ring')
    expect('place_offsets scales to cell units', max(abs(x) for x, y, _ in SL.place_offsets('pile', 4, rr=random.Random(1), radius_cells=1.7)) < 2.0)

    # 8. Checker catches bad fixtures and accepts good fixtures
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
