#!/usr/bin/env python3
"""check_scene_layouts: scene prop arrangements avoid overusing circles (rule WC3-SCENE-LAYOUTS).

Checks:
  FAIL scene_unknown_layout : a declared scene uses a layout name not in scene_layouts.LAYOUT_TYPES
  FAIL scene_ring_misuse    : a closed ring layout is declared (or detected geometrically: >=5 props in a tight
                              closed circle) for a scene that is not ritual, small_camp, festival or arena
  WARN scene_single_layout  : a map has >=3 declared scenes and every scene uses the same layout type

Exemption in design note: RING_OK <name_or_x,y> :: <reason>
Usage:
  check_scene_layouts.py map.w3x [note.md] -> exit 1 on FAIL
  check_scene_layouts.py --composer        -> validate dynamic scene_compose.py output across spots/tilesets"""
import glob
import json
import math
import os
import re
import sys
from collections import Counter

H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'lib', 'wc3')]
import scene_layouts as SL

IGNORE_PREFIXES = ('YT', 'OT', 'IT', 'WT')  # pathing blockers and helper doodads


def _parse_exemptions(txt):
    names = set()
    pts = []
    for m in re.finditer(r'RING_OK\s+(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*::\s*\S', txt):
        pts.append((float(m.group(1)), float(m.group(2))))
    for m in re.finditer(r'RING_OK\s+([^\n:,][^\n:]*?)\s*::\s*\S', txt):
        nm = m.group(1).strip().lower()
        if not re.match(r'^-?[\d.]+$', nm):
            names.add(nm)
    return names, pts


def _is_exempt(name, xy, ex_names, ex_pts):
    if name and name.strip().lower() in ex_names:
        return True
    if xy is not None:
        return any(math.hypot(xy[0] - a, xy[1] - b) <= 450.0 for a, b in ex_pts)
    return False


def _fit_circle(pts):
    """Algebraic Kasa circle fit for >=5 points. Returns (cx, cy, r, cv, span_deg, octs, empty_center) or None."""
    n = len(pts)
    if n < 5:
        return None
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    u = [p[0] - mx for p in pts]
    v = [p[1] - my for p in pts]
    suu = sum(a * a for a in u)
    svv = sum(b * b for b in v)
    suv = sum(a * b for a, b in zip(u, v))
    det = suu * svv - suv * suv
    if abs(det) < 1e-3:
        return None
    suuu = sum(a * a * a for a in u)
    svvv = sum(b * b * b for b in v)
    suvv = sum(a * b * b for a, b in zip(u, v))
    svuu = sum(b * a * a for a, b in zip(u, v))
    rhs1 = 0.5 * (suuu + suvv)
    rhs2 = 0.5 * (svvv + svuu)
    uc = (rhs1 * svv - rhs2 * suv) / det
    vc = (suu * rhs2 - suv * rhs1) / det
    cx, cy = mx + uc, my + vc
    ds = [math.hypot(p[0] - cx, p[1] - cy) for p in pts]
    r = sum(ds) / n
    if r < 90.0 or r > 700.0:
        return None
    rmse = math.sqrt(sum((d - r) ** 2 for d in ds) / n)
    cv = rmse / r
    angs = sorted(math.atan2(p[1] - cy, p[0] - cx) for p in pts)
    gaps = [angs[i + 1] - angs[i] for i in range(n - 1)] + [(angs[0] + 2 * math.pi) - angs[-1]]
    span_deg = math.degrees(2 * math.pi - max(gaps))
    octs = len({int(((a + math.pi) / (2 * math.pi)) * 8) % 8 for a in angs})
    empty_center = min(ds) >= 0.65 * r
    return cx, cy, r, cv, span_deg, octs, empty_center


def _cluster_props(props, eps=310.0):
    n = len(props)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    eps2 = eps * eps
    for i in range(n):
        xi, yi = props[i][0], props[i][1]
        for j in range(i + 1, n):
            dx = xi - props[j][0]
            dy = yi - props[j][1]
            if dx * dx + dy * dy <= eps2:
                ra, rb = find(i), find(j)
                if ra != rb:
                    parent[ra] = rb
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(props[i])
    return [g for g in groups.values() if 5 <= len(g) <= 20]


def check_composer():
    """Validate dynamic scene composition across tilesets, terrain contexts, families and purposes."""
    import camp_props_fit as CPF
    import doodad_terrain_fit as TRF
    import doodad_tileset_fit as TSF
    import scene_compose as SC

    stock = TRF.table()
    samples = [
        ('L', 'path',        'humanoid',        'camp'),
        ('F', 'cliff,trees', 'humanoid',        'graveyard'),
        ('N', 'cliff',       'arachnid',        'nest'),
        ('B', 'open',        'humanoid',        'supply'),
        ('A', 'water,trees', 'humanoid',        'wreck'),
        ('C', 'trees',       'mindless_undead', 'ritual'),
        ('L', 'open',        'humanoid',        'farm'),
        ('B', 'path,cliff',  'beast',           'battle_aftermath'),
        ('J', 'open',        'humanoid',        'ruin'),
        ('N', 'path',        'elemental',       'landmark'),
        ('F', 'water',       'humanoid',        'settlement'),
        ('L', 'trees',       'humanoid',        'festival'),
    ]
    errs = []
    warns = []
    cnt = Counter()
    avoid = []
    for i, (ts, terr, fam, purp) in enumerate(samples):
        sc = SC.compose(tileset=ts, terrain=terr, family=fam, purpose=purp, seed=100 + i * 17, avoid_layouts=avoid[-3:])
        lt = sc['layout']
        if lt not in SL.LAYOUT_TYPES:
            errs.append(f'scene_unknown_layout: composed ({ts},{terr},{purp}) has invalid layout={lt!r}')
            continue
        cnt[lt] += 1
        avoid.append(lt)
        if lt == 'ring' and not SL.is_ring_allowed(purpose=purp):
            errs.append(f'scene_ring_misuse: composed ({ts},{terr},{purp}) used ring without ritual/small_camp/festival/arena fit')
        for did in sc['doodads']:
            if did not in stock:
                errs.append(f'scene_unknown_doodad: composed ({ts},{terr},{purp}) emitted non-stock id {did!r}')
            else:
                ok, why = TSF.fits(did, ts)
                if not ok:
                    errs.append(f'scene_tileset_unfit: composed ({ts},{terr},{purp}) emitted {did!r}: {why}')
            bad = CPF.forbidden(did, fam)
            if bad:
                errs.append(f'scene_family_unfit: composed ({ts},{terr},{fam},{purp}) emitted {did!r} forbidden ({bad})')
    if len(samples) >= 3 and len(cnt) == 1:
        warns.append(f'scene_single_layout: all {len(samples)} composed samples share layout {next(iter(cnt))!r}')
    if cnt.get('ring', 0) > max(1, int(len(samples) * 0.15)):
        warns.append(f'scene_ring_overuse: {cnt["ring"]}/{len(samples)} composed samples use ring (>15 %)')
    return errs, warns, [f'{len(samples)} composed samples, layouts={dict(cnt.most_common())}']


def check_map(path, notes=()):
    d = os.path.dirname(os.path.abspath(path))
    txt = ''.join(open(f, encoding='utf8', errors='replace').read() for f in list(notes) + glob.glob(os.path.join(d, 'Design_Note*.md')))
    ex_names, ex_pts = _parse_exemptions(txt)
    errs = []
    warns = []
    info = []
    declared_cnt = Counter()
    declared_scenes = []
    side = os.path.splitext(path)[0] + '.scenes.json'
    if os.path.exists(side):
        declared_scenes = json.load(open(side, encoding='utf8'))
        for sc in declared_scenes:
            nm = sc.get('name', '')
            purp = sc.get('purpose', '')
            link = sc.get('link', '')
            xy = sc.get('xy')
            lt = sc.get('layout')
            if lt:
                if lt not in SL.LAYOUT_TYPES:
                    errs.append(f'scene_unknown_layout: SCENE {nm!r} uses unknown layout={lt!r}')
                    continue
                declared_cnt[lt] += 1
                if lt == 'ring' and not SL.is_ring_allowed(purpose=purp, name=nm, story=link):
                    if not _is_exempt(nm, xy, ex_names, ex_pts):
                        errs.append(f'scene_ring_misuse: SCENE {nm!r} ({purp or "no purpose"}) uses ring; restrict ring to ritual, small_camp, festival or arena (or add RING_OK {nm} :: reason)')
        if len(declared_scenes) >= 3 and sum(declared_cnt.values()) >= 3 and len(declared_cnt) == 1:
            only = next(iter(declared_cnt))
            warns.append(f'scene_single_layout: all {sum(declared_cnt.values())} declared scenes share layout {only!r}; vary arrangements across scenes')

    # Geometric check on war3map.doo for unlabelled closed prop rings
    geom_rings = 0
    try:
        import w3parse
        import check_decor_lookalike as CDL
        meta = CDL.dood_meta() if hasattr(CDL, 'dood_meta') else {}
        if not os.path.exists(path) or os.path.getsize(path) < 512:
            raise ValueError('not a valid MPQ archive')
        with open(path, 'rb') as _f:
            _hdr = _f.read(65536)
        if b'MPQ' not in _hdr:
            raise ValueError('no MPQ header found')
        L = w3parse.load(path)
        props = []
        for o in L['D']:
            did = o['id']
            if did[:2] in IGNORE_PREFIXES:
                continue
            # Filter out harvestable trees and fences/walls
            nm = ''
            if did in meta:
                nm = str(meta[did]).lower()
            if 'tree' in nm and 'stump' not in nm and 'log' not in nm:
                continue
            if did in ('LTlt', 'ATtr', 'ATtc', 'BTtw', 'CTtr', 'DTtr', 'FTtw', 'ITtw', 'JTtw', 'KTtw', 'NTtw', 'VTlt', 'WTtr', 'WTtw', 'YTft', 'YTct', 'YTwt', 'YTst', 'ZTtw'):
                continue
            if did in ('VOfl', 'NOfl', 'VOal', 'NOal', 'VOfs', 'VOas'):
                continue
            props.append((o['x'], o['y'], did))
        for cl in _cluster_props(props):
            # Ignore homogeneous clusters of one id if >8 props (usually decorative borders)
            ids = {p[2] for p in cl}
            if len(ids) == 1 and len(cl) > 8:
                continue
            fit = _fit_circle(cl)
            if not fit:
                continue
            cx, cy, r, cv, span_deg, octs, empty_center = fit
            if cv <= 0.13 and span_deg >= 260.0 and octs >= 5 and empty_center:
                geom_rings += 1
                # Check if matched to an allowed declared scene or exempt
                matched_ok = False
                matched_name = ''
                for sc in declared_scenes:
                    xy = sc.get('xy')
                    if xy and math.hypot(cx - xy[0], cy - xy[1]) <= max(450.0, r * 1.4):
                        matched_name = sc.get('name', '')
                        if SL.is_ring_allowed(purpose=sc.get('purpose', ''), name=matched_name, story=sc.get('link', '')):
                            matched_ok = True
                        break
                if matched_ok or _is_exempt(matched_name, (cx, cy), ex_names, ex_pts):
                    continue
                sample = ', '.join(sorted(ids)[:4])
                errs.append(f'scene_ring_misuse: tight closed prop ring ({len(cl)} props: {sample}) at ({cx:.0f},{cy:.0f}, r={r:.0f}, cv={cv:.2f}) has no ritual/small_camp/festival/arena purpose (or RING_OK {cx:.0f},{cy:.0f} :: reason)')
    except Exception as ex:
        info.append(f'geometric doo scan skipped: {ex}')

    info.append(f'{len(declared_scenes)} declared scenes (layouts={dict(declared_cnt)}), {geom_rings} geometric ring(s)')
    return errs, warns, info


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__.strip())
        sys.exit(2)
    if args[0] == '--composer':
        errs, warns, info = check_composer()
    else:
        errs, warns, info = check_map(args[0], args[1:])
    for e in errs:
        print('FAIL ' + e)
    for w in warns:
        print('WARN ' + w)
    for i in info:
        print('INFO ' + i)
    print(f'scene_layouts: {"FAIL" if errs else "OK"} ({len(errs)} FAIL, {len(warns)} WARN)')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
