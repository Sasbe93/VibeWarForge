#!/usr/bin/env python3
"""scene_layouts: non-circular spatial arrangements for WC3 scenes and camp dressing.

Derived from an analysis of 35 Blizzard WC3 campaign/melee maps (464 prop-scene clusters of 3-24 props;
46 maps incl. 11 community ladder maps = 660 clusters). Closed rings are rare in shipped maps (~0.2 %);
real scenes are overwhelmingly lines, backdrop bands, tight piles, organic scatters, ordered rows,
U-shaped enclosures and open arcs:
  - line_along_path   (~49 %): linear strip along a path, cliff rim, wall, shore or bridgehead
  - against_backdrop  (~23 %): shallow band tucked against a cliff, tree line, water edge or wall
  - pile              (~13 %): tight compact heap (crates, barrels, rubble, bones, eggs, loot)
  - scattered_cluster (~5 %):  organic irregular 2D scatter (groves, nests, debris, fire scars)
  - rows_grid         (~4.5 %): parallel rows or symmetric avenue (graves, crops, pillars, torches)
  - enclosure         (~3 %):  U-shaped / 3-sided fenced or barricaded area with an open front
  - arc               (~3 %):  open semicircular frame (~165 deg) leaving the approach side open
  - ring              (~0.2 %): closed circle (~360 deg); RESTRICTED to ritual, small_camp, festival, arena
"""
import math
import random

LAYOUT_TYPES = (
    'line_along_path',
    'against_backdrop',
    'pile',
    'scattered_cluster',
    'rows_grid',
    'enclosure',
    'arc',
    'ring',
)

# Closed circular rings are restricted to scene kinds where a circle makes in-world sense.
RING_ALLOWED_KINDS = frozenset({'ritual', 'small_camp', 'festival', 'arena'})

# Sensible defaults for scene_purpose presets and explicit ring kinds (never defaulting general scenes to 'ring').
DEFAULT_LAYOUT_BY_PURPOSE = {
    'nest': 'scattered_cluster',
    'trap': 'line_along_path',
    'lair': 'against_backdrop',
    'camp': 'against_backdrop',
    'settlement': 'enclosure',
    'wreck': 'pile',
    'graveyard': 'rows_grid',
    'ruin': 'rows_grid',
    'landmark': 'arc',
    'ritual': 'ring',
    'small_camp': 'ring',
    'festival': 'ring',
    'arena': 'ring',
}

NON_RING_FALLBACKS = ('line_along_path', 'against_backdrop', 'scattered_cluster', 'pile', 'rows_grid', 'arc')


def default_layout(purpose=None, name=None, salt=0):
    """Return a fitting default layout type for a scene preset/name (never defaulting general scenes to 'ring')."""
    p = (purpose or '').strip().lower()
    if p in RING_ALLOWED_KINDS:
        return 'ring'
    if p in DEFAULT_LAYOUT_BY_PURPOSE:
        if p == 'camp':
            return ('against_backdrop', 'line_along_path', 'enclosure')[abs(int(salt)) % 3]
        if p == 'ruin':
            return ('rows_grid', 'against_backdrop', 'arc')[abs(int(salt)) % 3]
        return DEFAULT_LAYOUT_BY_PURPOSE[p]
    nl = (name or '').strip().lower()
    if any(w in nl for w in ('grave', 'cemetery', 'crypt', 'tomb', 'churchyard', 'farm', 'field', 'garden', 'avenue', 'colonnade')):
        return 'rows_grid'
    if any(w in nl for w in ('circle', 'arena', 'festival')):
        return 'ring'
    if any(w in nl for w in ('ritual', 'altar', 'shrine', 'feast')):
        return 'arc'
    if any(w in nl for w in ('bridge', 'road', 'trail', 'caravan', 'wall', 'gallows', 'watch', 'lookout', 'dam', 'dock')):
        return 'line_along_path'
    if any(w in nl for w in ('pen', 'outpost', 'fort', 'tower', 'gate', 'market', 'mill', 'cabin', 'workshop')):
        return 'enclosure'
    if any(w in nl for w in ('hoard', 'pile', 'store', 'crate', 'wreck', 'rubble', 'quarry', 'bones', 'clutch', 'cart')):
        return 'pile'
    if any(w in nl for w in ('cave', 'grotto', 'den', 'lair', 'mine', 'cliff', 'overhang', 'shelter', 'niche')):
        return 'against_backdrop'
    if any(w in nl for w in ('nest', 'grove', 'glade', 'swamp', 'beach', 'scar', 'pit', 'spring', 'lake', 'mushroom')):
        return 'scattered_cluster'
    return NON_RING_FALLBACKS[abs(int(salt)) % len(NON_RING_FALLBACKS)]


def is_ring_allowed(purpose='', name='', story=''):
    """True only when a closed circular ring fits the scene kind (ritual, small_camp, festival, arena)."""
    p = (purpose or '').strip().lower()
    if p in RING_ALLOWED_KINDS:
        return True
    txt = f'{name} {story}'.lower()
    keywords = (
        'ritual', 'circle', 'altar', 'summon', 'conjure', 'sacrifice', 'rune', 'obelisk',
        'arena', 'pit fight', 'stone ring', 'festival', 'bonfire', 'feast',
        'campfire', 'orbit', 'small camp',
    )
    return any(k in txt for k in keywords)


def place_layout(layout_type, x0, y0, n, rr=None, radius=260.0, facing=None):
    """Compute n world-space (x, y, angle_rad) placements around (x0, y0) for the given layout type.

    facing: angle (radians) pointing toward the open approach / viewer direction (default: seed-varied).
    Returns a list of n tuples (px, py, ang_rad).
    """
    if n <= 0:
        return []
    if rr is None:
        rr = random.Random(0)
    lt = (layout_type or 'against_backdrop').strip().lower()
    if lt not in LAYOUT_TYPES:
        raise ValueError(f'unknown layout_type: {layout_type!r} (expected one of {LAYOUT_TYPES})')
    f = rr.random() * 2 * math.pi if facing is None else float(facing)
    fx, fy = math.cos(f), math.sin(f)
    tx, ty = -fy, fx
    pts = []

    if lt == 'line_along_path':
        step = max(95.0, min(180.0, (2.2 * radius) / max(n - 1, 1)))
        total = step * (n - 1)
        back = -0.35 * radius
        for k in range(n):
            u = -total * 0.5 + k * step + rr.uniform(-18.0, 18.0)
            v = back + rr.uniform(-38.0, 38.0)
            px = x0 + tx * u + fx * v
            py = y0 + ty * u + fy * v
            pts.append((px, py, f + rr.uniform(-0.22, 0.22)))

    elif lt == 'against_backdrop':
        span = math.radians(105.0)
        for k in range(n):
            t = 0.0 if n == 1 else (k / (n - 1) - 0.5)
            a = (f + math.pi) + t * span + rr.uniform(-0.08, 0.08)
            rad = radius * rr.uniform(0.78, 1.05)
            px = x0 + math.cos(a) * rad
            py = y0 + math.sin(a) * rad
            pts.append((px, py, f + rr.uniform(-0.35, 0.35)))

    elif lt == 'pile':
        base_a = rr.random() * 2 * math.pi
        for k in range(n):
            if k == 0:
                rad = rr.uniform(0.0, radius * 0.14)
                a = base_a
            else:
                rad = radius * (0.20 + 0.26 * math.sqrt(k / max(n - 1, 1))) + rr.uniform(-12.0, 14.0)
                a = base_a + k * 2.3999632 + rr.uniform(-0.35, 0.35)
            px = x0 + math.cos(a) * rad
            py = y0 + math.sin(a) * rad
            pts.append((px, py, rr.random() * 2 * math.pi))

    elif lt == 'scattered_cluster':
        min_d = max(55.0, min(115.0, radius * 0.42))
        placed = []
        for _k in range(n):
            best = None
            for _ in range(18):
                a = rr.random() * 2 * math.pi
                rad = radius * math.sqrt(rr.uniform(0.08, 1.05))
                px = x0 + math.cos(a) * rad
                py = y0 + math.sin(a) * rad
                if not placed or min(math.hypot(px - qx, py - qy) for qx, qy in placed) >= min_d:
                    best = (px, py)
                    break
                if best is None:
                    best = (px, py)
            placed.append(best)
            pts.append((best[0], best[1], rr.random() * 2 * math.pi))

    elif lt == 'rows_grid':
        cols = max(2, math.ceil(n / 2))
        rows_total = math.ceil(n / cols)
        row_gap = max(130.0, radius * 0.85)
        col_step = max(95.0, min(160.0, (1.9 * radius) / max(cols - 1, 1)))
        for k in range(n):
            row = k // cols
            col = k % cols
            u = (col - (cols - 1) * 0.5) * col_step
            v = (row - (rows_total - 1) * 0.5) * row_gap
            px = x0 + fx * u + tx * v + rr.uniform(-8.0, 8.0)
            py = y0 + fy * u + ty * v + rr.uniform(-8.0, 8.0)
            if rows_total == 2:
                ang = math.atan2(-ty * (1 if row == 1 else -1), -tx * (1 if row == 1 else -1))
            else:
                ang = f
            pts.append((px, py, ang))

    elif lt == 'enclosure':
        back_n = max(1, (n + 2) // 3)
        side_n = n - back_n
        left_n = side_n // 2
        right_n = side_n - left_n
        hw = radius * 0.90
        hd = radius * 0.78
        for i in range(back_n):
            t = 0.0 if back_n == 1 else (i / (back_n - 1) - 0.5) * 2.0
            px = x0 - fx * hd + tx * (t * hw)
            py = y0 - fy * hd + ty * (t * hw)
            pts.append((px, py, f))
        for i in range(left_n):
            t = (i + 1) / (left_n + 1)
            px = x0 - tx * hw + fx * (-hd + t * 1.8 * hd)
            py = y0 - ty * hw + fy * (-hd + t * 1.8 * hd)
            pts.append((px, py, math.atan2(ty, tx)))
        for i in range(right_n):
            t = (i + 1) / (right_n + 1)
            px = x0 + tx * hw + fx * (-hd + t * 1.8 * hd)
            py = y0 + ty * hw + fy * (-hd + t * 1.8 * hd)
            pts.append((px, py, math.atan2(-ty, -tx)))

    elif lt == 'arc':
        span = math.radians(165.0)
        for k in range(n):
            t = 0.0 if n == 1 else (k / (n - 1) - 0.5)
            a = (f + math.pi) + t * span
            rad = radius + rr.uniform(-22.0, 28.0)
            px = x0 + math.cos(a) * rad
            py = y0 + math.sin(a) * rad
            pts.append((px, py, math.atan2(-math.sin(a), -math.cos(a))))

    else:  # 'ring': closed circle, restricted to ritual, small_camp, festival, arena
        a0 = rr.random() * 2 * math.pi if facing is None else f
        for k in range(n):
            a = k * 2 * math.pi / n + a0
            rad = radius + rr.uniform(-32.0, 42.0)
            px = x0 + math.cos(a) * rad
            py = y0 + math.sin(a) * rad
            pts.append((px, py, math.atan2(-math.sin(a), -math.cos(a))))

    return pts


def place_offsets(layout_type, n, rr=None, radius_cells=1.7, facing=0.0):
    """Cell-unit convenience wrapper returning [(dx, dy, ang_rad), ...] for ranked camp dressing."""
    raw = place_layout(layout_type, 0.0, 0.0, n, rr=rr, radius=radius_cells * 128.0, facing=facing)
    return [(x / 128.0, y / 128.0, a) for x, y, a in raw]
