#!/usr/bin/env python3
"""check_funmap_layout: layout checks for WC3 fun maps (see docs/funmap-layouts.md, rules WC3-FUNMAP-*).

Scope matches check_mp_quest_log.py: applies when GAME_FORM (in the Design Note) names a fun-map / multiplayer custom
form, OR when FUNMAP_TYPE: is explicitly declared. Campaign, singleplayer without FUNMAP_TYPE:, melee, ranked, skirmish
and test maps (*ChapterTest*, *TriggerTest*, *Test*) are skipped. Without GAME_FORM or FUNMAP_TYPE: the check is skipped.

Design Note optional keys (under '## Game form and start state'):
  FUNMAP_TYPE: <type>[, <type>]            (mazing_td, versus_td, random_defense, tower_survivor, auto_lane,
                                            hero_army, moba, survival_tag, hero_defense, hero_arena, orpg, minigame, board)
  SPAWN_EXIT: <label> :: x1,y1 -> x2,y2    (explicit ground spawn-to-exit pair in world units)
  FUNMAP_LAYOUT_OK <key> :: <reason>       (exemption with >= 4 concrete words)

Objective FAILs (exit 1):
  spawn_exit_blocked       paired ground spawn and exit regions (war3map.w3r or SPAWN_EXIT:) have no walkable ground path
  spawn_region_unwalkable  a declared spawn/start region contains 0 walkable sub-cells in war3map.wpm

Heuristic WARNs (exit 0 unless a FAIL also occurs):
  map_size_range           playable width/height outside the broad derived range for the resolved fun-map type(s)
  versus_start_asymmetry   start locations differ from playable map centre distance by >15% in versus/competitive types
  versus_region_asymmetry  paired lane path lengths differ by >20% in versus/competitive types
  choke_narrow             narrowest perpendicular walkable span along a measured spawn->exit route is < 2 cells
  spawn_exit_short         measured spawn->exit path is < 18 cells for TD / auto-lane / hero-defense types
  camera_bounds_ratio      playable area is < 35% (excessive dead margin) or > 99% (no border) of the full map grid
  visibility_mismatch      war3map.j fog/black-mask calls differ from the typical default for the primary type
  mp_black_mask_start      multiplayer custom map leaves FogMaskEnable(true) with no explored start areas

Usage: check_funmap_layout.py MAP.w3x [--doc NOTE.md] [...]   |   check_funmap_layout.py --selftest"""
import collections
import glob
import math
import os
import re
import struct
import sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '..', '..'))
sys.path[:0] = [H, os.path.join(R, 'tools', 'lib', 'wc3')]

# Broad heuristic playable-size ranges in cells (min_side, max_side) derived from docs/funmap-layouts.md.
# Sourced map sizes include margins (typically 8-32 cells smaller than full grid); ranges stay intentionally wide.
# Fields: size=(min_w_or_h, max_w_or_h), versus=bool, lane_min=bool, fog='open'|'fog'|'either'
TYPE_SPECS = {
    'mazing_td':      dict(size=(48, 224), versus=False, lane_min=True,  fog='open'),
    'versus_td':      dict(size=(56, 200), versus=True,  lane_min=True,  fog='open'),
    'random_defense': dict(size=(48, 200), versus=False, lane_min=False, fog='open'),
    'tower_survivor': dict(size=(56, 192), versus=False, lane_min=False, fog='open'),
    'auto_lane':      dict(size=(56, 224), versus=True,  lane_min=True,  fog='open'),
    'hero_army':      dict(size=(40, 144), versus=True,  lane_min=False, fog='either'),
    'moba':           dict(size=(64, 192), versus=True,  lane_min=True,  fog='fog'),
    'survival_tag':   dict(size=(64, 240), versus=False, lane_min=False, fog='fog'),
    'hero_defense':   dict(size=(48, 272), versus=False, lane_min=True,  fog='either'),
    'hero_arena':     dict(size=(20, 272), versus=True,  lane_min=False, fog='either'),
    'orpg':           dict(size=(128, 480), versus=False, lane_min=False, fog='fog'),
    'minigame':       dict(size=(40, 192), versus=False, lane_min=False, fog='open'),
    'board':          dict(size=(64, 280), versus=False, lane_min=False, fog='open'),
}

TYPE_ALIASES = {
    'td': 'mazing_td', 'mazing': 'mazing_td', 'mazingtd': 'mazing_td', 'tower_defense': 'mazing_td',
    'tower_wars': 'versus_td', 'vstd': 'versus_td', 'legion_td': 'versus_td',
    'lottery_defense': 'random_defense', 'random': 'random_defense',
    'survivor_tower': 'tower_survivor', 'tower_survivors': 'tower_survivor',
    'tug_of_war': 'auto_lane', 'castle_fight': 'auto_lane', 'direct_strike': 'auto_lane',
    'footmen': 'hero_army', 'hero_and_army': 'hero_army',
    'aos': 'moba', 'dota': 'moba',
    'survival': 'survival_tag', 'tag': 'survival_tag', 'asymmetric_survival': 'survival_tag',
    'hero_siege': 'hero_defense', 'hero_line_wars': 'hero_defense',
    'arena': 'hero_arena',
    'open_rpg': 'orpg', 'rpg': 'orpg',
    'party': 'minigame', 'mini_game': 'minigame', 'minigames': 'minigame',
    'territory': 'board', 'risk': 'board', 'board_strategy': 'board',
}

MP_FORMS = ('coop', 'co-op', 'cooperative', 'competitive', 'pvp', 'ffa', 'versus', 'survival', 'hybrid', 'arena',
            'defense', 'defence', 'rpg', 'moba', 'aos', 'fun map', 'fun-map', 'funmap', 'multiplayer', 'multi-player',
            'minigame', 'mini-game', 'party', 'tower', 'lane', 'board', 'tag')
NON_MP_FORMS = ('campaign', 'singleplayer', 'single-player', 'single player')
SKIP_FORMS = ('melee', 'ranked', 'skirmish')

SPAWN_KW = re.compile(r'(?:^|_)(spawn|start|entry|entrance|ingress|wave_in)(?:$|_|\d)', re.I)
EXIT_KW = re.compile(r'(?:^|_)(exit|goal|end|finish|leak|escape|egress)(?:$|_|\d)', re.I)
IGNORE_KW = re.compile(r'(?:^|_)(shop|camera|cam|sound|cine|cutscene|trigger|rect|decor|fx)(?:$|_)', re.I)
EXEMPT_RE = re.compile(r'(?im)^\s*FUNMAP_LAYOUT_OK\s+(\w+)\s*::\s*(.+?)\s*$')
SPAWN_EXIT_RE = re.compile(
    r'(?im)^\s*SPAWN_EXIT\s*:\s*([^:\n]+?)\s*::\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*->\s*'
    r'(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$'
)
PLACEHOLDER_WORDS = {'reason', 'todo', 'tbd', 'xxx', 'placeholder', 'none', 'na', 'n/a'}


def _field(note, key):
    return [m.group(1).strip() for m in re.finditer(r'(?im)^\s*' + re.escape(key) + r'\s*[:=]\s*(.+?)\s*$', note)]


def _parse_exemptions(note):
    out = {}
    for k, reason in EXEMPT_RE.findall(note or ''):
        words = [w for w in re.findall(r'[A-Za-z0-9]+', reason) if w.lower() not in PLACEHOLDER_WORDS]
        if len(words) >= 4:
            out[k.lower()] = reason.strip()
    return out


def find_note(path, explicit=None):
    if explicit and os.path.isfile(explicit):
        return explicit
    d = os.path.dirname(os.path.abspath(path))
    b = os.path.splitext(os.path.basename(path))[0]
    for c in (f'Design_Note_{b}.md', 'Design_Note.md'):
        p = os.path.join(d, c)
        if os.path.exists(p):
            return p
    cands = sorted(glob.glob(os.path.join(d, 'Design_Note*.md')))
    return cands[0] if cands else None


def normalize_type(raw):
    k = re.sub(r'[^a-z0-9]+', '_', (raw or '').strip().lower()).strip('_')
    if k in TYPE_SPECS:
        return k
    return TYPE_ALIASES.get(k)


def resolve_types(note):
    """Return list of canonical funmap type IDs from FUNMAP_TYPE:, or inferred from GAME_FORM."""
    out = []
    for line in _field(note or '', 'FUNMAP_TYPE'):
        for part in re.split(r'[,;/]+', line):
            t = normalize_type(part)
            if t and t not in out:
                out.append(t)
    if out:
        return out
    gf = ' '.join(_field(note or '', 'GAME_FORM')).lower()
    if re.search(r'\bmoba\b|\baos\b', gf):
        out.append('moba')
    elif re.search(r'\barena\b', gf):
        out.append('hero_arena')
    elif re.search(r'\bversus\b.*\b(td|tower)\b|\btower\s+wars\b', gf):
        out.append('versus_td')
    elif re.search(r'\brandom\s+(?:tower\s+)?defen[cs]e\b|\blottery\b', gf):
        out.append('random_defense')
    elif re.search(r'\btower\s+survivor', gf):
        out.append('tower_survivor')
    elif re.search(r'\bmazing\b|\btower\s+defen[cs]e\b|\btd\b', gf):
        out.append('mazing_td')
    elif re.search(r'\bauto[- ]?spawn\b|\btug[- ]of[- ]war\b', gf):
        out.append('auto_lane')
    elif re.search(r'\bhero\s+defen[cs]e\b|\bhero\s+siege\b', gf):
        out.append('hero_defense')
    elif re.search(r'\borpg\b|\bopen\s+rpg\b', gf):
        out.append('orpg')
    elif re.search(r'\bminigame|\bmini-game|\bparty\b', gf):
        out.append('minigame')
    elif re.search(r'\bboard\b|\bterritory\b|\brisk\b', gf):
        out.append('board')
    elif re.search(r'\bsurvival\b|\btag\b', gf):
        out.append('survival_tag')
    return out


def scope(note, basename=''):
    """Return (applies, reason)."""
    stem = os.path.splitext(basename)[0]
    if re.search(r'(ChapterTest|TriggerTest|Test)\b', stem):
        return False, 'test map'
    ft = _field(note or '', 'FUNMAP_TYPE')
    gf_list = _field(note or '', 'GAME_FORM')
    if ft:
        return True, f'FUNMAP_TYPE={ft[0]}'
    if not gf_list:
        return False, 'no GAME_FORM or FUNMAP_TYPE in Design Note'
    gf = ' '.join(gf_list).lower()
    if any(re.search(r'\b' + w + r'\b', gf) for w in SKIP_FORMS):
        return False, f'skipped game form ({gf_list[0][:40]})'
    has_mp = any(re.search(r'\b' + re.escape(w) + r'\b', gf) for w in MP_FORMS)
    if any(re.search(r'\b' + re.escape(w) + r'\b', gf) for w in NON_MP_FORMS) and not has_mp:
        return False, f'non-funmap game form ({gf_list[0][:40]})'
    if has_mp:
        return True, gf_list[0][:60]
    return False, f'not a fun-map form ({gf_list[0][:40]})'


def parse_w3r(data):
    """Parse war3map.w3r (v5) -> list of dicts {name, x0, y0, x1, y1, cx, cy}."""
    if not data or len(data) < 8:
        return []
    ver, count = struct.unpack_from('<ii', data, 0)
    if ver not in (5, 6) or count < 0 or count > 10000:
        return []
    o = 8
    out = []
    for _ in range(count):
        if o + 16 > len(data):
            break
        left, bottom, right, top = struct.unpack_from('<ffff', data, o)
        o += 16
        end = data.find(b'\0', o)
        if end < 0:
            break
        name = data[o:end].decode('utf-8', 'replace')
        o = end + 1
        if o + 8 > len(data):
            break
        o += 8  # creation_number (4) + weather_id (4)
        end = data.find(b'\0', o)
        if end < 0:
            break
        o = end + 1
        if o + 4 > len(data):
            break
        o += 4  # color RGBA
        x0, x1 = min(left, right), max(left, right)
        y0, y1 = min(bottom, top), max(bottom, top)
        out.append(dict(name=name, x0=x0, y0=y0, x1=x1, y1=y1, cx=(x0 + x1) / 2.0, cy=(y0 + y1) / 2.0))
    return out


def parse_wpm(data):
    """Parse war3map.wpm -> (pw, ph, bytes_grid) or None."""
    if not data or len(data) < 16 or data[:4] != b'MP3W':
        return None
    _ver, pw, ph = struct.unpack_from('<iii', data, 4)
    if pw <= 0 or ph <= 0 or len(data) < 16 + pw * ph:
        return None
    return pw, ph, data[16:16 + pw * ph]


def parse_w3i_dims(data):
    """Parse war3map.w3i -> (full_w, full_h, play_w, play_h, margins) or None."""
    if not data or len(data) < 64:
        return None
    try:
        ver = struct.unpack_from('<i', data, 0)[0]
        o = 12 + (16 if ver >= 28 else 0)
        for _ in range(4):
            o = data.index(b'\0', o) + 1
        o += 32  # 8 camera-bounds floats
        ml, mr, mb, mt = struct.unpack_from('<4i', data, o)
        pw, ph = struct.unpack_from('<ii', data, o + 16)
        if pw <= 0 or ph <= 0:
            return None
        full_w = pw + ml + mr
        full_h = ph + mb + mt
        return full_w, full_h, pw, ph, (ml, mr, mb, mt)
    except (ValueError, struct.error):
        return None


def parse_w3e_origin(data):
    """Extract (ox, oy, tile_w, tile_h) from war3map.w3e header, or None."""
    if not data or len(data) < 32 or data[:4] != b'W3E!':
        return None
    try:
        nt = struct.unpack_from('<i', data, 13)[0]
        o = 17 + 4 * nt
        nc = struct.unpack_from('<i', data, o)[0]
        o += 4 + 4 * nc
        vw, vh, ox, oy = struct.unpack_from('<iiff', data, o)
        if vw < 2 or vh < 2:
            return None
        return ox, oy, vw - 1, vh - 1
    except struct.error:
        return None


def parse_starts(jass_text):
    """Return list of (x, y) from DefineStartLocation calls in war3map.j."""
    out = []
    for m in re.finditer(r'DefineStartLocation\s*\(\s*\d+\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)', jass_text or ''):
        out.append((float(m.group(1)), float(m.group(2))))
    return out


def _last_enable_state(t, name):
    """Last explicit on/off for FogEnable or FogMaskEnable. True=on, False=off, None=never set."""
    state = None
    pat = re.compile(
        r'\b' + name + r'(On|Off)?\s*\(\s*(true|false)?\s*\)',
        re.I,
    )
    for m in pat.finditer(t or ''):
        suffix = (m.group(1) or '').lower()
        arg = (m.group(2) or '').lower()
        if suffix == 'on' or arg == 'true':
            state = True
        elif suffix == 'off' or arg == 'false':
            state = False
    return state


def has_explored_start(jass_text):
    """True if the script reveals terrain as explored (fogged) or visible, so a black mask does not hide the layout."""
    t = jass_text or ''
    return bool(re.search(
        r'\b(?:SetFogStateRect|SetFogStateRadius|SetFogStateRadiusLoc|'
        r'CreateFogModifierRect|CreateFogModifierRadius|CreateFogModifierRadiusLoc)\b'
        r'[\s\S]{0,240}?\bFOG_OF_WAR_(?:FOGGED|VISIBLE)\b',
        t, re.I,
    ))


def parse_fog_flags(jass_text):
    """Detect explicit fog/black-mask calls -> 'open', 'fog', 'mask', or 'default'.

    'mask' is the black mask left on with no explored start areas. It is not the same as
    fog of war: FogEnable(true) plus FogMaskEnable(true) used to be reported as 'fog'.
    'fog' means fog of war is on and the black mask is off or the start is explored.
    """
    t = jass_text or ''
    fog_off = bool(re.search(r'\bFogEnable\s*\(\s*false\s*\)|\bFogEnableOff\s*\(', t, re.I))
    mask_off = bool(re.search(r'\bFogMaskEnable\s*\(\s*false\s*\)|\bFogMaskEnableOff\s*\(', t, re.I))
    mask_on = _last_enable_state(t, 'FogMaskEnable') is True
    if mask_on and not has_explored_start(t):
        return 'mask'
    if fog_off and mask_off:
        return 'open'
    if re.search(r'\bFogEnable\s*\(\s*true\s*\)|\bFogEnableOn\s*\(', t, re.I):
        return 'fog'
    if mask_on and has_explored_start(t):
        return 'fog'
    return 'default'


def build_tile_walk_grid(pw, ph, grid_bytes, margins=(0, 0, 0, 0)):
    """Collapse 32-wu wpm sub-cells into 128-wu tile walk grid (H x W booleans) clipped to playable margins."""
    tw, th = pw // 4, ph // 4
    ml, mr, mb, mt = margins
    walk = [[False] * tw for _ in range(th)]
    for j in range(th):
        if j < mb or j >= th - mt:
            continue
        sy = j * 4 + 1
        row_off = sy * pw
        for i in range(tw):
            if i < ml or i >= tw - mr:
                continue
            sx = i * 4 + 1
            walk[j][i] = not (grid_bytes[row_off + sx] & 2)
    return walk


def region_has_walkable(reg, ox, oy, pw, ph, grid_bytes):
    """True if at least one 32-wu sub-cell overlapping reg is ground-walkable."""
    x0 = max(0, int(math.floor((reg['x0'] - ox) / 32.0)))
    x1 = min(pw - 1, int(math.floor((reg['x1'] - ox) / 32.0)))
    y0 = max(0, int(math.floor((reg['y0'] - oy) / 32.0)))
    y1 = min(ph - 1, int(math.floor((reg['y1'] - oy) / 32.0)))
    if x1 < x0 or y1 < y0:
        return False
    for sy in range(y0, y1 + 1):
        base = sy * pw
        for sx in range(x0, x1 + 1):
            if not (grid_bytes[base + sx] & 2):
                return True
    return False


def _nearest_walkable(walk, cx, cy, max_r=2):
    th, tw = len(walk), len(walk[0])
    if 0 <= cy < th and 0 <= cx < tw and walk[cy][cx]:
        return (cx, cy)
    for r in range(1, max_r + 1):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if abs(dx) != r and abs(dy) != r:
                    continue
                nx, ny = cx + dx, cy + dy
                if 0 <= ny < th and 0 <= nx < tw and walk[ny][nx]:
                    return (nx, ny)
    return None


def bfs_path(walk, start_cell, end_cell):
    """Return shortest 4-connected path [(x, y), ...] on tile grid, or None if disconnected."""
    if start_cell is None or end_cell is None:
        return None
    th, tw = len(walk), len(walk[0])
    sx, sy = start_cell
    ex, ey = end_cell
    if not (0 <= sy < th and 0 <= sx < tw and 0 <= ey < th and 0 <= ex < tw):
        return None
    if not walk[sy][sx] or not walk[ey][ex]:
        return None
    if start_cell == end_cell:
        return [start_cell]
    prev = {start_cell: None}
    q = collections.deque([start_cell])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= ny < th and 0 <= nx < tw and walk[ny][nx] and (nx, ny) not in prev:
                prev[(nx, ny)] = (x, y)
                if (nx, ny) == end_cell:
                    path = []
                    cur = end_cell
                    while cur is not None:
                        path.append(cur)
                        cur = prev[cur]
                    path.reverse()
                    return path
                q.append((nx, ny))
    return None


def min_corridor_width(walk, path):
    """Estimate minimum perpendicular walkable width (in tile cells) along interior cells of path."""
    if not path or len(path) < 3:
        return None
    th, tw = len(walk), len(walk[0])
    best_min = None
    for idx in range(1, len(path) - 1):
        x, y = path[idx]
        px, py = path[idx - 1]
        nx, ny = path[idx + 1]
        tx, ty = nx - px, ny - py
        if abs(tx) >= abs(ty):
            dx, dy = 0, 1
        else:
            dx, dy = 1, 0
        span = 1
        for sign in (-1, 1):
            step = 1
            while step <= 32:
                cx, cy = x + sign * dx * step, y + sign * dy * step
                if 0 <= cy < th and 0 <= cx < tw and walk[cy][cx]:
                    span += 1
                    step += 1
                else:
                    break
        if best_min is None or span < best_min:
            best_min = span
    return best_min


def _norm_key(name, pat):
    s = re.sub(r'[^a-z0-9]+', '_', (name or '').lower()).strip('_')
    s = pat.sub('_', s)
    s = re.sub(r'_+', '_', s).strip('_')
    return s


def pair_regions(regions):
    """Pair spawn and exit/goal regions from war3map.w3r -> (pairs, spawn_regs)."""
    spawns = []
    exits = []
    for r in regions:
        n = re.sub(r'[^a-z0-9]+', '_', r['name'].lower()).strip('_')
        if IGNORE_KW.search(n):
            continue
        is_s = bool(SPAWN_KW.search(n))
        is_e = bool(EXIT_KW.search(n))
        if is_s and not is_e:
            spawns.append((_norm_key(n, SPAWN_KW), r))
        elif is_e and not is_s:
            exits.append((_norm_key(n, EXIT_KW), r))
    pairs = []
    used_exits = set()
    for sk, sr in spawns:
        for idx, (ek, er) in enumerate(exits):
            if idx in used_exits:
                continue
            if sk == ek:
                pairs.append((sk or sr['name'], sr, er))
                used_exits.add(idx)
                break
    if not pairs and len(spawns) == 1 and len(exits) == 1:
        pairs.append((f"{spawns[0][1]['name']}->{exits[0][1]['name']}", spawns[0][1], exits[0][1]))
    return pairs, [sr for _, sr in spawns]


def check_data(note='', basename='', w3i_bytes=b'', w3e_bytes=b'', wpm_bytes=b'', w3r_bytes=b'', jass_text=''):
    """Run fun-map layout checks on raw map sections. Returns (fails, warns, infos)."""
    F, W, I = [], [], []
    applies, reason = scope(note, basename)
    if not applies:
        I.append(f'skipped ({reason})')
        return F, W, I

    exempt = _parse_exemptions(note)

    def emit(level, key, msg):
        if key.lower() in exempt:
            I.append(f'{key}: waived by FUNMAP_LAYOUT_OK ({exempt[key.lower()]}) — {msg}')
            return
        if level == 'FAIL':
            F.append(f'{key}: {msg}')
        elif level == 'WARN':
            W.append(f'{key}: {msg}')
        else:
            I.append(f'{key}: {msg}')

    types = resolve_types(note)
    if types:
        I.append(f'funmap_type: {", ".join(types)}')
    else:
        I.append('no_funmap_type: FUNMAP_TYPE not declared or inferred; running generic checks only')

    dims = parse_w3i_dims(w3i_bytes)
    origin = parse_w3e_origin(w3e_bytes)
    wpm = parse_wpm(wpm_bytes)
    regions = parse_w3r(w3r_bytes)

    margins = (0, 0, 0, 0)
    if dims:
        full_w, full_h, play_w, play_h, margins = dims
        I.append(f'map_size: full {full_w}x{full_h} cells, playable {play_w}x{play_h} cells (margins L/R/B/T={margins})')
        ratio = (play_w * play_h) / float(full_w * full_h)
        if ratio < 0.35:
            emit('WARN', 'camera_bounds_ratio',
                 f'playable area is only {ratio * 100:.0f}% of the full map ({play_w}x{play_h} of {full_w}x{full_h} cells)')
        elif ratio > 0.99:
            emit('WARN', 'camera_bounds_ratio',
                 f'playable area is {ratio * 100:.1f}% of the full map ({play_w}x{play_h} of {full_w}x{full_h}); '
                 'leaving no camera border margin can expose map edges')
        if types:
            lo = min(TYPE_SPECS[t]['size'][0] for t in types)
            hi = max(TYPE_SPECS[t]['size'][1] for t in types)
            if play_w < lo or play_h < lo or play_w > hi or play_h > hi:
                emit('WARN', 'map_size_range',
                     f'playable {play_w}x{play_h} cells outside broad derived range {lo}-{hi} for '
                     f'{", ".join(types)} (see docs/funmap-layouts.md)')

    is_versus = any(TYPE_SPECS[t]['versus'] for t in types) or bool(
        re.search(r'\b(versus|competitive|pvp)\b', ' '.join(_field(note or '', 'GAME_FORM')).lower())
    )
    starts = parse_starts(jass_text)
    if is_versus and len(starts) >= 2:
        if origin and dims:
            cx = origin[0] + (margins[0] + dims[2] / 2.0) * 128.0
            cy = origin[1] + (margins[2] + dims[3] / 2.0) * 128.0
        else:
            cx, cy = 0.0, 0.0
        dists = [math.hypot(p[0] - cx, p[1] - cy) for p in starts]
        max_d, min_d = max(dists), min(dists)
        if max_d > 512.0:
            spread = (max_d - min_d) / max_d
            I.append(f'start_symmetry: {len(starts)} starts, map-centre radii {[int(d) for d in dists]} wu (spread {spread * 100:.1f}%)')
            if spread > 0.15:
                emit('WARN', 'versus_start_asymmetry',
                     f'start locations vary by {spread * 100:.1f}% in distance from map centre ({[int(d) for d in dists]} wu, >15% heuristic)')

    fog = parse_fog_flags(jass_text)
    primary = types[0] if types else ''
    # ORPG exploration commonly keeps the black mask on; other multiplayer custom maps start explored.
    exploration_mask = fog == 'mask' and primary == 'orpg'
    if types:
        want = TYPE_SPECS[types[0]]['fog']
        if exploration_mask:
            I.append(f'visibility: mask (black mask is typical for orpg exploration)')
        elif want != 'either' and fog != 'default' and fog != want:
            emit('WARN', 'visibility_mismatch',
                 f'war3map.j sets visibility={fog}, whereas {types[0]} typically uses {want} (document intentional deviation)')
        else:
            I.append(f'visibility: {fog} (typical for {types[0]}: {want})')
    if fog == 'mask' and not exploration_mask:
        emit('WARN', 'mp_black_mask_start',
             'war3map.j leaves the black mask on (FogMaskEnable(true)) without explored start areas; '
             'multiplayer custom maps start explored like melee/MOBA (black mask off, fog of war on), '
             'unless exploration is the design (waive with FUNMAP_LAYOUT_OK mp_black_mask_start :: reason)')

    if wpm:
        pw, ph, grid_bytes = wpm
        tw, th = pw // 4, ph // 4
        if origin:
            ox, oy = origin[0], origin[1]
        else:
            ox, oy = -tw * 64.0, -th * 64.0
        walk = build_tile_walk_grid(pw, ph, grid_bytes, margins)

        pairs, spawn_regs = pair_regions(regions)
        for sr in spawn_regs:
            if not region_has_walkable(sr, ox, oy, pw, ph, grid_bytes):
                emit('FAIL', 'spawn_region_unwalkable',
                     f'spawn region "{sr["name"]}" ({sr["x0"]:.0f},{sr["y0"]:.0f}..{sr["x1"]:.0f},{sr["y1"]:.0f}) has 0 walkable sub-cells')

        for m in SPAWN_EXIT_RE.finditer(note or ''):
            label, x1, y1, x2, y2 = m.group(1).strip(), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5))
            sr = dict(name=f'{label}:spawn', x0=x1 - 64, y0=y1 - 64, x1=x1 + 64, y1=y1 + 64, cx=x1, cy=y1)
            er = dict(name=f'{label}:exit', x0=x2 - 64, y0=y2 - 64, x1=x2 + 64, y1=y2 + 64, cx=x2, cy=y2)
            pairs.append((label, sr, er))

        lane_lens = []
        wants_lane_min = any(TYPE_SPECS[t]['lane_min'] for t in types)
        for label, sr, er in pairs:
            sc = (int((sr['cx'] - ox) // 128.0), int((sr['cy'] - oy) // 128.0))
            ec = (int((er['cx'] - ox) // 128.0), int((er['cy'] - oy) // 128.0))
            s_walk = _nearest_walkable(walk, sc[0], sc[1], max_r=2)
            e_walk = _nearest_walkable(walk, ec[0], ec[1], max_r=2)
            path = bfs_path(walk, s_walk, e_walk)
            if path is None:
                emit('FAIL', 'spawn_exit_blocked',
                     f'no walkable ground path from "{sr["name"]}" to "{er["name"]}" (cells {sc} -> {ec})')
                continue
            plen = len(path) - 1
            lane_lens.append((label, plen))
            width = min_corridor_width(walk, path)
            I.append(f'lane[{label}]: walkable path {plen} cells, min perpendicular span {width} cell(s)')
            if width is not None and width < 2:
                emit('WARN', 'choke_narrow',
                     f'lane "{label}" narrows to {width} walkable cell (128 wu); >=2 cells advised for mixed/boss traffic; check whether solid scene or landmark props beside the route narrow it')
            if wants_lane_min and plen < 18:
                emit('WARN', 'spawn_exit_short',
                     f'lane "{label}" is only {plen} cells long (~{plen / 2.0:.0f} s unmazed walk); <18 cells heuristic')

        if is_versus and len(lane_lens) >= 2:
            lens = [l for _, l in lane_lens]
            if max(lens) > 0:
                lspread = (max(lens) - min(lens)) / float(max(lens))
                if lspread > 0.20:
                    emit('WARN', 'versus_region_asymmetry',
                         f'paired lane lengths vary by {lspread * 100:.1f}% ({lane_lens}, >20% heuristic)')
    elif (pairs_hint := SPAWN_EXIT_RE.findall(note or '')):
        I.append(f'spawn_exit: {len(pairs_hint)} SPAWN_EXIT pair(s) declared, but no war3map.wpm available to trace pathing')

    return F, W, I


def _make_w3i(pw, ph, ml=8, mr=8, mb=8, mt=8):
    hdr = struct.pack('<iii', 25, 1, 0) + b'Name\0Author\0Desc\0Players\0'
    cam = struct.pack('<8f', 0, 0, 0, 0, 0, 0, 0, 0)
    dims = struct.pack('<6i', ml, mr, mb, mt, pw, ph)
    return hdr + cam + dims


def _make_w3r(items):
    buf = bytearray(struct.pack('<ii', 5, len(items)))
    for idx, (name, x0, y0, x1, y1) in enumerate(items):
        buf += struct.pack('<ffff', x0, y0, x1, y1)
        buf += name.encode('utf-8') + b'\0'
        buf += struct.pack('<i4s', idx, b'\0\0\0\0')
        buf += b'\0'
        buf += bytes([255, 128, 64, 255])
    return bytes(buf)


def _make_wpm(tw, th, blocked_cells=()):
    pw, ph = tw * 4, th * 4
    grid = bytearray(pw * ph)
    for (cx, cy) in blocked_cells:
        if 0 <= cx < tw and 0 <= cy < th:
            for dy in range(4):
                for dx in range(4):
                    grid[(cy * 4 + dy) * pw + (cx * 4 + dx)] = 2
    return struct.pack('<4siii', b'MP3W', 0, pw, ph) + bytes(grid)


def _make_w3e_origin(tw, th):
    ox, oy = -tw * 64.0, -th * 64.0
    return struct.pack('<4siBii', b'W3E!', 11, ord('L'), 0, 0) + struct.pack('<iiiff', 0, tw + 1, th + 1, ox, oy)


def _selftest():
    # 1. Scope filtering: campaign, melee, ranked, test map, missing GAME_FORM skipped
    for note, bn in [
        ('GAME_FORM: singleplayer :: story campaign', 'M1.w3x'),
        ('GAME_FORM: melee :: 1v1 ladder', 'Melee.w3x'),
        ('GAME_FORM: ranked :: 2p', 'Ranked.w3x'),
        ('GAME_FORM: competitive :: 5v5 MOBA', 'ArenaChapterTest.w3x'),
        ('No form line at all', 'Custom.w3x'),
    ]:
        f, w, i = check_data(note, bn)
        assert not f and not w and 'skipped' in i[0], f'expected skip for {note!r}/{bn}: {f} {w} {i}'

    # 2. Scope applies on solo fun map with explicit FUNMAP_TYPE
    applies, _ = scope('GAME_FORM: singleplayer :: solo TD\nFUNMAP_TYPE: mazing_td', 'SoloTD.w3x')
    assert applies, 'expected solo fun map with FUNMAP_TYPE to be checked'

    # 3. Clean open mazing TD passes with 0 FAIL and 0 WARN
    tw, th = 64, 64
    ox, oy = -tw * 64.0, -th * 64.0
    w3i = _make_w3i(48, 48, 8, 8, 8, 8)
    w3e = _make_w3e_origin(tw, th)
    wpm_open = _make_wpm(tw, th)
    w3r_open = _make_w3r([
        ('lane1_spawn', ox + 12 * 128, oy + 20 * 128, ox + 14 * 128, oy + 22 * 128),
        ('lane1_exit',  ox + 44 * 128, oy + 20 * 128, ox + 46 * 128, oy + 22 * 128),
    ])
    j_open = 'call FogEnable(false)\ncall FogMaskEnable(false)\n'
    f, w, i = check_data('GAME_FORM: coop :: 4p TD\nFUNMAP_TYPE: mazing_td', 'GoodTD.w3x', w3i, w3e, wpm_open, w3r_open, j_open)
    assert not f and not w, f'expected clean pass: F={f} W={w} I={i}'

    # 4. Blocked spawn-to-exit wall produces objective FAIL spawn_exit_blocked
    wall = [(30, y) for y in range(th)]
    wpm_wall = _make_wpm(tw, th, wall)
    f, w, _ = check_data('GAME_FORM: coop :: 4p TD\nFUNMAP_TYPE: mazing_td', 'WallTD.w3x', w3i, w3e, wpm_wall, w3r_open, j_open)
    assert any('spawn_exit_blocked' in x for x in f), f'expected spawn_exit_blocked: {f}'

    # 5. Completely blocked spawn region produces objective FAIL spawn_region_unwalkable
    spawn_block = [(x, y) for x in range(11, 16) for y in range(19, 24)]
    wpm_sp = _make_wpm(tw, th, spawn_block)
    f, w, _ = check_data('GAME_FORM: coop :: 4p TD\nFUNMAP_TYPE: mazing_td', 'BlockedSpawn.w3x', w3i, w3e, wpm_sp, w3r_open, j_open)
    assert any('spawn_region_unwalkable' in x for x in f), f'expected spawn_region_unwalkable: {f}'

    # 6. Narrow 1-cell choke warns choke_narrow
    choke_wall = [(30, y) for y in range(th) if y != 21]
    wpm_choke = _make_wpm(tw, th, choke_wall)
    f, w, _ = check_data('GAME_FORM: coop :: 4p TD\nFUNMAP_TYPE: mazing_td', 'ChokeTD.w3x', w3i, w3e, wpm_choke, w3r_open, j_open)
    assert not f and any('choke_narrow' in x for x in w), f'expected choke_narrow WARN only: F={f} W={w}'

    # 7. Short lane warns spawn_exit_short
    w3r_short = _make_w3r([
        ('p1_spawn', ox + 20 * 128, oy + 20 * 128, ox + 22 * 128, oy + 22 * 128),
        ('p1_exit',  ox + 28 * 128, oy + 20 * 128, ox + 30 * 128, oy + 22 * 128),
    ])
    f, w, _ = check_data('GAME_FORM: coop :: TD\nFUNMAP_TYPE: mazing_td', 'ShortTD.w3x', w3i, w3e, wpm_open, w3r_short, j_open)
    assert not f and any('spawn_exit_short' in x for x in w), f'expected spawn_exit_short: F={f} W={w}'

    # 8. Out-of-range size warns map_size_range; FUNMAP_LAYOUT_OK waives it
    w3i_tiny = _make_w3i(32, 32, 4, 4, 4, 4)
    f, w, _ = check_data('GAME_FORM: coop :: ORPG\nFUNMAP_TYPE: orpg', 'TinyORPG.w3x', w3i_tiny, w3e, b'', b'', '')
    assert not f and any('map_size_range' in x for x in w), f'expected map_size_range: F={f} W={w}'
    f, w, i = check_data(
        'GAME_FORM: coop :: ORPG\nFUNMAP_TYPE: orpg\nFUNMAP_LAYOUT_OK map_size_range :: compact tutorial dungeon chapter',
        'TinyORPG.w3x', w3i_tiny, w3e, b'', b'', ''
    )
    assert not f and not any('map_size_range' in x for x in w), f'expected waiver: F={f} W={w} I={i}'

    # 9. Versus start asymmetry & lane asymmetry warn; fog mismatch warns on open type
    j_asym = (
        'call DefineStartLocation(0, -1000.0, 0.0)\n'
        'call DefineStartLocation(1, 2500.0, 0.0)\n'
        'call FogEnable(true)\n'
    )
    w3r_asym = _make_w3r([
        ('t1_spawn', ox + 10 * 128, oy + 16 * 128, ox + 12 * 128, oy + 18 * 128),
        ('t1_exit',  ox + 50 * 128, oy + 16 * 128, ox + 52 * 128, oy + 18 * 128),
        ('t2_spawn', ox + 10 * 128, oy + 40 * 128, ox + 12 * 128, oy + 42 * 128),
        ('t2_exit',  ox + 34 * 128, oy + 40 * 128, ox + 36 * 128, oy + 42 * 128),
    ])
    f, w, _ = check_data('GAME_FORM: competitive :: 2v2\nFUNMAP_TYPE: versus_td', 'AsymTD.w3x', w3i, w3e, wpm_open, w3r_asym, j_asym)
    assert not f, f'unexpected FAIL: {f}'
    assert any('versus_start_asymmetry' in x for x in w), f'expected versus_start_asymmetry: {w}'
    assert any('versus_region_asymmetry' in x for x in w), f'expected versus_region_asymmetry: {w}'
    assert any('visibility_mismatch' in x for x in w), f'expected visibility_mismatch: {w}'

    # 10. Explicit SPAWN_EXIT line in Design Note catches blocked path even with empty w3r
    se_note = f'GAME_FORM: competitive :: lane\nFUNMAP_TYPE: auto_lane\nSPAWN_EXIT: mid :: {ox + 10*128:.0f},{oy + 32*128:.0f} -> {ox + 50*128:.0f},{oy + 32*128:.0f}'
    f, w, _ = check_data(se_note, 'MidBlocked.w3x', w3i, w3e, wpm_wall, b'', j_open)
    assert any('spawn_exit_blocked' in x for x in f), f'expected SPAWN_EXIT fail: {f}'

    # 11. Mixed types widen valid size range cleanly
    w3i_huge = _make_w3i(240, 240, 8, 8, 8, 8)
    f, w, _ = check_data('GAME_FORM: coop :: mix\nFUNMAP_TYPE: hero_defense, orpg', 'Mixed.w3x', w3i_huge, w3e, b'', b'', '')
    assert not f and not any('map_size_range' in x for x in w), f'expected mixed range pass: F={f} W={w}'

    # 12. Black mask is not fog: MOBA with FogMaskEnable(true) and no explored start warns
    j_mask = 'call FogEnable(true)\ncall FogMaskEnable(true)\n'
    assert parse_fog_flags(j_mask) == 'mask', parse_fog_flags(j_mask)
    f, w, _ = check_data('GAME_FORM: competitive :: 5v5 MOBA\nFUNMAP_TYPE: moba', 'DarkMoba.w3x', w3i, w3e, wpm_open, b'', j_mask)
    assert not f and any('mp_black_mask_start' in x for x in w), f'expected mp_black_mask_start: F={f} W={w}'

    # 13. MOBA with fog of war on and black mask off is an explored start
    j_moba = 'call FogEnable(true)\ncall FogMaskEnable(false)\n'
    assert parse_fog_flags(j_moba) == 'fog', parse_fog_flags(j_moba)
    f, w, _ = check_data('GAME_FORM: competitive :: 5v5 MOBA\nFUNMAP_TYPE: moba', 'FogMoba.w3x', w3i, w3e, wpm_open, b'', j_moba)
    assert not f and not any('mp_black_mask_start' in x for x in w), f'expected explored moba start: F={f} W={w}'

    # 14. Black mask on, but start areas revealed as explored, is not a dark start
    j_revealed = j_mask + 'call SetFogStateRect(Player(0), FOG_OF_WAR_FOGGED, GetPlayableMapRect(), true)\n'
    assert parse_fog_flags(j_revealed) == 'fog', parse_fog_flags(j_revealed)
    f, w, _ = check_data('GAME_FORM: competitive :: 5v5 MOBA\nFUNMAP_TYPE: moba', 'RevealedMoba.w3x', w3i, w3e, wpm_open, b'', j_revealed)
    assert not any('mp_black_mask_start' in x for x in w), f'expected explored reveal to clear mask start: W={w}'

    # 15. ORPG exploration may keep the black mask; waiver also clears the warning
    f, w, i = check_data('GAME_FORM: coop :: ORPG\nFUNMAP_TYPE: orpg', 'ExploreORPG.w3x', w3i, w3e, b'', b'', j_mask)
    assert not any('mp_black_mask_start' in x for x in w), f'orpg black mask should not warn: W={w} I={i}'
    f, w, i = check_data(
        'GAME_FORM: competitive :: 5v5 MOBA\nFUNMAP_TYPE: moba\nFUNMAP_LAYOUT_OK mp_black_mask_start :: deliberate unexplored ambush opening for this mode',
        'DarkMoba.w3x', w3i, w3e, wpm_open, b'', j_mask)
    assert not any('mp_black_mask_start' in x for x in w), f'expected waiver: W={w} I={i}'

    print('RESULT check_funmap_layout selftest: PASS (15 cases)')
    return 0


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if '--selftest' in a:
        return _selftest()
    doc = None
    if '--doc' in a:
        i = a.index('--doc')
        doc = a[i + 1]
        del a[i:i + 2]
    paths = [x for x in a if not x.startswith('-')]
    if not paths:
        print(__doc__.strip())
        return 2
    rc = 0
    for p in paths:
        if not os.path.isfile(p):
            print(f'FAIL missing file: {p}')
            rc = 1
            continue
        from mpqread import MPQ
        mpq = MPQ(open(p, 'rb').read())
        w3i = mpq.read('war3map.w3i') or b''
        w3e = mpq.read('war3map.w3e') or b''
        wpm = mpq.read('war3map.wpm') or b''
        w3r = mpq.read('war3map.w3r') or b''
        j = (mpq.read('war3map.j') or mpq.read('scripts\\war3map.j') or b'').decode('utf-8', 'replace')
        np_ = find_note(p, doc)
        note = open(np_, encoding='utf-8', errors='replace').read() if np_ else ''
        F, W, I = check_data(note, os.path.basename(p), w3i, w3e, wpm, w3r, j)
        for x in I:
            print('INFO', x)
        for x in W:
            print('WARN', x)
        for x in F:
            print('FAIL', x)
        print(f'RESULT check_funmap_layout ({os.path.basename(p)}): {"FAIL" if F else "PASS"} ({len(F)} fail, {len(W)} warn)')
        if F:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
