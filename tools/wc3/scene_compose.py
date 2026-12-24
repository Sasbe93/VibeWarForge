#!/usr/bin/env python3
"""scene_compose: dynamic, location-driven WC3 scene composition (rule WC3-SCENE-LAYOUTS).

Instead of drawing from a fixed catalogue of example scenes, callers derive each scene from:
  - tileset  (one-letter WC3 tileset code, bytes or full name)
  - terrain  (local context: path/road, cliff, water, trees/tree_line, open)
  - family   (creep family or faction: humanoid, arachnid, beast, mindless_undead, elemental,
              or a WC3 creep id prefix such as nwl, nfr, nsp, nmr, ngn)
  - purpose  (story kind: camp, small_camp, graveyard, ruin, farm, ritual, festival, arena,
              supply, nest, trap, lair, settlement, wreck, battle_aftermath, landmark)
  - density  (sparse | medium | dense)
  - seed     (integer seed for deterministic variety across spots and maps)

All candidate doodad IDs come strictly from the repository's stock tables
(tools/wc3/doodad_terrain_fit.json and tools/wc3/doodad_tileset_fit.json) and pass
doodad_tileset_fit.fits() and camp_props_fit.forbidden(). Blizzard-derived layout shares
from scene_layouts.py act only as soft weights, never as fixed recipes.

CLI:
  python3 tools/wc3/scene_compose.py --tileset L --terrain cliff --purpose camp --family humanoid --seed 1
"""
import argparse
import json
import os
import random
import re
import sys

H = os.path.dirname(os.path.abspath(__file__))
if H not in sys.path:
    sys.path.insert(0, H)

import camp_props_fit as CPF
import doodad_terrain_fit as TRF
import doodad_tileset_fit as TSF
import scene_layouts as SL
import scene_purpose as SPU

# Blizzard-derived empirical shares (~464 clusters) used strictly as soft base weights.
SOFT_LAYOUT_WEIGHTS = {
    'line_along_path': 49.0,
    'against_backdrop': 23.0,
    'pile': 13.0,
    'scattered_cluster': 5.0,
    'rows_grid': 4.5,
    'enclosure': 3.0,
    'arc': 3.0,
    'ring': 0.2,
}

TILESET_NAMES = {
    'lordaeron summer': 'L',
    'lordaeron fall': 'F',
    'lordaeron winter': 'W',
    'barrens': 'B',
    'ashenvale': 'A',
    'felwood': 'C',
    'northrend': 'N',
    'cityscape': 'Y',
    'dalaran': 'X',
    'dalaran ruins': 'J',
    'dungeon': 'D',
    'underground': 'G',
    'village': 'V',
    'village fall': 'Q',
    'sunken ruins': 'Z',
    'icecrown glacier': 'I',
    'outland': 'O',
    'black citadel': 'K',
}

TERRAIN_SYNONYMS = {
    'path': 'path',
    'road': 'path',
    'trail': 'path',
    'lane': 'path',
    'bridge': 'path',
    'wall': 'path',
    'fence': 'path',
    'caravan': 'path',
    'cliff': 'cliff',
    'ridge': 'cliff',
    'ledge': 'cliff',
    'overhang': 'cliff',
    'rock': 'cliff',
    'water': 'water',
    'shore': 'water',
    'coast': 'water',
    'river': 'water',
    'stream': 'water',
    'lake': 'water',
    'pond': 'water',
    'sea': 'water',
    'trees': 'trees',
    'tree': 'trees',
    'tree_line': 'trees',
    'treeline': 'trees',
    'forest': 'trees',
    'grove': 'trees',
    'woods': 'trees',
    'open': 'open',
    'open_ground': 'open',
    'field': 'open',
    'clearing': 'open',
    'plain': 'open',
    'meadow': 'open',
    'plateau': 'open',
}

# Standard WC3 creep id prefixes -> camp_props.json family
UNIT_PREFIX_FAMILY = {
    'nwl': 'beast',
    'nww': 'beast',
    'nbe': 'beast',
    'nbo': 'beast',
    'nwe': 'beast',
    'nha': 'beast',
    'ngs': 'beast',
    'ngr': 'beast',
    'nli': 'beast',
    'nhy': 'beast',
    'nre': 'elemental',
    'ngo': 'elemental',
    'nel': 'elemental',
    'nwi': 'elemental',
    'nsp': 'arachnid',
    'nne': 'arachnid',
    'nar': 'arachnid',
    'nsc': 'arachnid',
    'nsl': 'mindless_undead',
    'nsk': 'mindless_undead',
    'nzo': 'mindless_undead',
    'ngh': 'mindless_undead',
    'nwr': 'mindless_undead',
    'nmu': 'mindless_undead',
    'nfr': 'humanoid',
    'nog': 'humanoid',
    'nft': 'humanoid',
    'nfs': 'humanoid',
    'nko': 'humanoid',
    'ngn': 'humanoid',
    'nmr': 'humanoid',
    'nba': 'humanoid',
    'nro': 'humanoid',
    'nas': 'humanoid',
    'nen': 'humanoid',
    'nce': 'humanoid',
    'nsa': 'humanoid',
    'ntu': 'humanoid',
    'ntr': 'humanoid',
}

GRAVE_IDS = frozenset({'LOgr', 'LOpg', 'NOgv', 'NOtb', 'YOgr', 'ZOgr'})
FARM_IDS = frozenset({'LOhb', 'LOhc', 'LOrh', 'LOch', 'LOcb', 'LOrc', 'LOxx', 'LOtr', 'LOwb', 'LOwr', 'LOhp'})

# Extra semantic regexes beyond camp_props.json + scene_presets.json (matched on stock names).
EXTRA_CLASS_RE = {
    'farm': re.compile(r'\bhay\b|straw|hay cart|trough|wheelbarrel|wheelbarrow|hitching|fence', re.I),
    'fence': re.compile(r'\bfence\b|barricade|palisade', re.I),
    'ritual': re.compile(r'obelisk|totem|altar|shrine|brazier|lantern|pedestal|statue', re.I),
    'banner': re.compile(r'\bbanners?\b|\bflags?\b|pennant|totem|signpost', re.I),
    'supply': re.compile(r'\bcrates?\b|\bbarrels?\b|empty crates?|mine cart|empty mine cart|pile of junk|pile of treasure', re.I),
    'nature': re.compile(r'hollow stump|angled log|straight log|mushroom|bush|shrub|cattail|thorny vines|rock chunks|\brocks\b|pillar of rock|reeds', re.I),
    'battle': re.compile(r'impaled|corpse|skull|bones?|rib|broken column|ruined blocks|rubble|scorched|crater|spike', re.I),
    'grave': re.compile(r'\bgrave\b|\btombstone\b|headstone|peasant grave|stone grave', re.I),
    'boat': re.compile(r'\bship\b|\browboat\b|\bpier\b|floating box', re.I),
    'ruin': re.compile(r'broken column|obelisk|ruined blocks|rubble|statue|archway|\bpillar\b', re.I),
}

# Purpose -> (default_count, default_radius_wu, required_classes, preferred_classes)
PURPOSE_SPEC = {
    'camp':            (5, 300.0, {'fire': 1},                ['fire', 'supply', 'goods', 'banner', 'nature']),
    'small_camp':      (4, 240.0, {'fire': 1},                ['fire', 'supply', 'goods', 'nature']),
    'graveyard':       (6, 320.0, {'grave': 2, 'bones': 1},   ['grave', 'bones', 'ruin', 'nature']),
    'ruin':            (5, 320.0, {'ruin': 2},                ['ruin', 'bones', 'ritual', 'nature']),
    'farm':            (6, 320.0, {'farm': 2},                ['farm', 'goods', 'fence', 'nature']),
    'ritual':          (5, 280.0, {'ritual': 2},              ['ritual', 'fire', 'bones', 'banner', 'ruin']),
    'festival':        (6, 300.0, {'fire': 1, 'banner': 1},   ['fire', 'banner', 'goods', 'nature']),
    'arena':           (6, 320.0, {'banner': 1},              ['banner', 'fire', 'bones', 'ruin']),
    'supply':          (5, 240.0, {'supply': 2},              ['supply', 'goods', 'banner', 'nature']),
    'nest':            (7, 340.0, {'web': 2, 'egg': 1},       ['web', 'egg', 'victim', 'bones', 'burrow']),
    'trap':            (5, 280.0, {'web': 1, 'victim': 1},    ['web', 'victim', 'bones', 'nature']),
    'lair':            (5, 300.0, {'bones': 2},               ['bones', 'burrow', 'victim', 'nature']),
    'settlement':      (7, 360.0, {'fire': 1, 'supply': 2},   ['fire', 'supply', 'goods', 'banner', 'nature']),
    'wreck':           (4, 300.0, {'boat': 1},                ['boat', 'goods', 'bones', 'nature']),
    'battle_aftermath': (6, 320.0, {'bones': 1},              ['battle', 'bones', 'victim', 'ruin', 'burrow']),
    'landmark':        (3, 260.0, {'ruin': 1},                ['ruin', 'ritual', 'banner', 'nature']),
}

DENSITY_SCALE = {
    'sparse': 0.65,
    'medium': 1.0,
    'dense': 1.45,
}

# Skip stock entries that are helpers, buildings, cinematics, bridges, trees, fish, or unique named props.
_SKIP_CATS = frozenset({'P', 'B', 'Z', 'C'})
_SKIP_NAME_RE = re.compile(
    r'tutorial|gul.?dan|arthas|sargeras|clock tower|market\s*stall|fishing village|standard dimension|'
    r'floating box|world tree|frozen throne|underground dome|invulnerability|rising water|cave\d|'
    r'lever|portal|storm|volcano|rockin|igloo|res stone|shipyard|wharf|tree bridge|elevator|'
    r'dummy|placeholder|unused|test|\bbuilding\b|\bhouse\b|\btower\b|\bkeep\b|\bcastle\b|'
    r'\btemple\b|\bshop\b|\bfish\b|\bbirds?\b|waterfall|smoke|steam|bubbles|\bgate\b|'
    r'\bdoor\b|tree wall|canopy tree|\bbridge\b|ashen tree|summer tree|fall tree|winter tree|'
    r'village tree|ruins tree|felwood tree|barrens tree|outland tree|citadel tree|icecrown tree',
    re.I,
)
_SKIP_PREFIXES = ('YT', 'OT', 'IT', 'WT')

_CLASS_CACHE = None


def normalize_tileset(ts):
    """Accept bytes, 1-letter code, or full tileset name and return a 1-letter uppercase code."""
    if isinstance(ts, bytes):
        ts = ts.decode('latin1', 'replace')
    s = (ts or 'L').strip()
    if len(s) == 1 and s.isalpha():
        return s.upper()
    return TILESET_NAMES.get(s.lower(), s[:1].upper() if s else 'L')


def normalize_terrain(terrain):
    """Return a deduplicated tuple of canonical terrain tags."""
    if terrain is None:
        return ('open',)
    if isinstance(terrain, str):
        raw = [t for t in re.split(r'[,;\s+/]+', terrain.strip().lower()) if t]
    else:
        raw = [str(t).strip().lower() for t in terrain if str(t).strip()]
    out = []
    for tok in raw:
        norm = TERRAIN_SYNONYMS.get(tok)
        if norm and norm not in out:
            out.append(norm)
    return tuple(out) if out else ('open',)


def normalize_family(family):
    """Resolve a family name, unit description, or WC3 creep id prefix to a camp_props.json family."""
    if not family:
        return 'humanoid'
    if isinstance(family, bytes):
        family = family.decode('latin1', 'replace')
    s = str(family).strip().lower()
    if s in CPF.table()['families']:
        return s
    for pref in sorted(UNIT_PREFIX_FAMILY, key=len, reverse=True):
        if s.startswith(pref):
            return UNIT_PREFIX_FAMILY[pref]
    return CPF.family(s)


def normalize_purpose(purpose):
    p = (purpose or 'camp').strip().lower().replace('-', '_').replace(' ', '_')
    if p in PURPOSE_SPEC:
        return p
    if any(w in p for w in ('grave', 'cemetery', 'crypt', 'tomb')):
        return 'graveyard'
    if any(w in p for w in ('ritual', 'altar', 'shrine', 'summon', 'rune')):
        return 'ritual'
    if any(w in p for w in ('farm', 'crop', 'hay', 'pasture')):
        return 'farm'
    if any(w in p for w in ('battle', 'skirmish', 'aftermath', 'massacre', 'ambush')):
        return 'battle_aftermath'
    if any(w in p for w in ('supply', 'stash', 'cargo', 'store', 'crate', 'hoard')):
        return 'supply'
    if any(w in p for w in ('festival', 'feast', 'bonfire')):
        return 'festival'
    if any(w in p for w in ('arena', 'pit')):
        return 'arena'
    if any(w in p for w in ('nest', 'brood', 'clutch')):
        return 'nest'
    if any(w in p for w in ('trap', 'snare')):
        return 'trap'
    if any(w in p for w in ('lair', 'den', 'cave')):
        return 'lair'
    if any(w in p for w in ('wreck', 'shipwreck', 'flotsam')):
        return 'wreck'
    if any(w in p for w in ('ruin', 'pillar', 'temple')):
        return 'ruin'
    if any(w in p for w in ('settlement', 'village', 'outpost', 'town')):
        return 'settlement'
    if any(w in p for w in ('small_camp', 'campfire', 'bivouac')):
        return 'small_camp'
    if any(w in p for w in ('landmark', 'monument', 'statue')):
        return 'landmark'
    return 'camp'


def _prop_classes_map():
    """Map every usable stock doodad id -> frozenset of semantic classes."""
    global _CLASS_CACHE
    if _CLASS_CACHE is not None:
        return _CLASS_CACHE
    tbl = TRF.table()
    out = {}
    for did, meta in tbl.items():
        if did.startswith(_SKIP_PREFIXES):
            continue
        cat = meta.get('cat', '')
        name = meta.get('name', '') or ''
        model = meta.get('model', '') or ''
        if cat in _SKIP_CATS:
            continue
        if not name or name.strip() == '_':
            continue
        if 'buildings\\' in model.lower():
            continue
        if _SKIP_NAME_RE.search(name):
            continue
        if cat == 'D' and not (did in TSF.CULTURE or re.search(r'crates?|barrel|cage|egg sac', name, re.I)):
            continue
        cls = set(SPU.classes(did, name))
        for cname, cre in EXTRA_CLASS_RE.items():
            if cre.search(name):
                cls.add(cname)
        # Prevent egg sacks from being treated as generic supply goods.
        if did == 'DTes':
            cls.discard('goods')
        if did in GRAVE_IDS:
            cls.add('grave')
        if did in FARM_IDS:
            cls.add('farm')
        if cls:
            out[did] = frozenset(cls)
    _CLASS_CACHE = out
    return _CLASS_CACHE


def _fit_weight(did, ts, terrain_tags, tile=None, tiles=None):
    """Return >0 preference weight if stock doodad fits tileset, ground and terrain tag; else 0."""
    tbl = TRF.table()
    meta = tbl.get(did)
    if not meta:
        return 0.0
    tag = meta.get('tag', 'any')
    has_water = 'water' in terrain_tags
    if tag in ('water', 'floating', 'wreck') and not has_water:
        return 0.0
    ok, _ = TSF.fits(did, ts, tile=tile, tiles=tiles)
    if not ok:
        return 0.0
    fam = TSF.family(ts)
    if tag in ('icy', 'snowy') and fam != 'snow' and not TSF.snow_tile(tile):
        return 0.0
    st = TSF.data()['slk_tilesets'].get(did, '')
    if did in TSF.CULTURE:
        return 3.0
    if st == '*' or ts in st.split(','):
        return 6.0
    return 1.0


def choose_layout(terrain='open', purpose='camp', seed=0, avoid_layouts=(), name='', story=''):
    """Select a layout type from terrain context + purpose + Blizzard soft weights + variety."""
    tags = normalize_terrain(terrain)
    purp = normalize_purpose(purpose)
    w = dict(SOFT_LAYOUT_WEIGHTS)

    has_path = 'path' in tags
    has_backdrop = any(t in tags for t in ('cliff', 'water', 'trees'))
    only_open = not has_path and not has_backdrop

    if has_path:
        w['line_along_path'] *= 3.5
        w['enclosure'] *= 1.8
        w['against_backdrop'] *= 1.1
        w['arc'] *= 0.8
        w['pile'] *= 0.35
        w['scattered_cluster'] *= 0.35
    if has_backdrop:
        w['against_backdrop'] *= 4.0
        w['arc'] *= 6.0
        w['line_along_path'] *= 1.0
        w['scattered_cluster'] *= 1.6
        w['pile'] *= 0.6
    if only_open:
        w['pile'] *= 3.0
        w['scattered_cluster'] *= 6.0
        w['rows_grid'] *= 6.0
        w['enclosure'] *= 3.5
        w['arc'] *= 2.0
        w['line_along_path'] *= 0.12
        w['against_backdrop'] *= 0.12

    # Purpose tilts (soft, never hardcoded single recipes).
    if purp == 'graveyard':
        w['rows_grid'] *= 24.0
        w['enclosure'] *= 1.5
        w['pile'] *= 0.05
        w['scattered_cluster'] *= 0.2
        w['line_along_path'] *= 0.35
    elif purp == 'farm':
        w['rows_grid'] *= 12.0
        w['enclosure'] *= 8.0
        w['pile'] *= 0.35
        w['scattered_cluster'] *= 0.2
    elif purp in ('supply', 'wreck'):
        w['pile'] *= 8.0
        w['line_along_path'] *= 1.6
        w['scattered_cluster'] *= 0.7
    elif purp == 'trap':
        w['line_along_path'] *= 4.0
        w['arc'] *= 2.2
        w['against_backdrop'] *= 1.5
    elif purp == 'settlement':
        w['enclosure'] *= 8.0
        w['line_along_path'] *= 2.0
        w['rows_grid'] *= 2.2
    elif purp == 'camp':
        w['against_backdrop'] *= 2.0
        w['enclosure'] *= 2.4
        w['line_along_path'] *= 1.5
        w['arc'] *= 1.5
    elif purp == 'ruin':
        w['rows_grid'] *= 4.0
        w['against_backdrop'] *= 2.0
        w['arc'] *= 2.6
        w['scattered_cluster'] *= 2.0
    elif purp in ('nest', 'lair'):
        w['scattered_cluster'] *= 4.5
        w['against_backdrop'] *= 3.0
        w['pile'] *= 1.5
    elif purp == 'battle_aftermath':
        w['scattered_cluster'] *= 5.0
        w['pile'] *= 3.0
        w['line_along_path'] *= 1.5
    elif purp == 'landmark':
        w['arc'] *= 5.0
        w['against_backdrop'] *= 2.0
        w['rows_grid'] *= 2.0

    ring_ok = SL.is_ring_allowed(purpose=purp, name=name, story=story)
    if ring_ok:
        # Allowed, not mandatory: rituals/small camps/festivals/arenas still vary with arcs and backdrops.
        w['ring'] = 42.0
        w['arc'] *= 4.0
        w['against_backdrop'] *= 1.4
        w['enclosure'] *= 1.4
    else:
        w.pop('ring', None)

    avoid = set(avoid_layouts or ())
    if avoid and any(k not in avoid for k in w):
        for k in avoid:
            if k in w:
                w[k] *= 0.08

    # Guard against degenerate zero weights.
    items = [(k, max(v, 0.0)) for k, v in w.items() if v > 0]
    if not items:
        return SL.default_layout(purpose=purp, name=name, salt=seed)
    rr = random.Random(int(seed) * 2654435761 & 0xFFFFFFFF)
    total = sum(v for _, v in items)
    pick = rr.uniform(0.0, total)
    acc = 0.0
    for k, v in items:
        acc += v
        if pick <= acc:
            return k
    return items[-1][0]


def _pick_weighted(rr, cands):
    """cands: list of (did, weight)."""
    if not cands:
        return None
    total = sum(w for _, w in cands)
    pick = rr.uniform(0.0, total)
    acc = 0.0
    for did, w in cands:
        acc += w
        if pick <= acc:
            return did
    return cands[-1][0]


def _eligible_pool(ts, terrain_tags, fam, tile=None, tiles=None, ranked=False, ranked_o_only=False, purpose='camp'):
    """Return {class_name: [(did, weight), ...]} filtered strictly by tileset, terrain, family and ranked rules."""
    cmap = _prop_classes_map()
    tbl = TRF.table()
    by_class = {}
    for did, cls_set in cmap.items():
        if CPF.forbidden(did, fam):
            continue
        # Keep artificial scene-specific props inside matching scenes (applies broadly, not only ranked).
        if purpose != 'graveyard' and (did in GRAVE_IDS or 'grave' in cls_set):
            continue
        if purpose != 'farm' and (did in FARM_IDS or 'farm' in cls_set):
            continue
        # Egg sacs belong only at arachnid camps or nest/trap scenes.
        if did == 'DTes' and fam != 'arachnid' and purpose not in ('nest', 'trap'):
            continue
        # Avoid placing impaled/sitting corpses in benign everyday scenes.
        if 'victim' in cls_set and purpose not in ('nest', 'trap', 'lair', 'battle_aftermath', 'ritual'):
            continue
        # Exclude fences/tables from tight supply piles.
        if purpose == 'supply' and 'fence' in cls_set:
            continue
        if ranked and ranked_o_only and tbl[did].get('cat') != 'O' and did not in TSF.CULTURE:
            continue
        wt = _fit_weight(did, ts, terrain_tags, tile=tile, tiles=tiles)
        if wt <= 0.0:
            continue
        for c in cls_set:
            by_class.setdefault(c, []).append((did, wt))
    # Sort for deterministic ordering before seeded sampling.
    for c in by_class:
        by_class[c].sort(key=lambda x: x[0])
    return by_class


def compose(
    tileset='L',
    terrain='open',
    family='humanoid',
    purpose='camp',
    density='medium',
    seed=0,
    count=None,
    avoid_layouts=(),
    tile=None,
    tiles=None,
    ranked=False,
    ranked_o_only=False,
    facing=None,
    radius=None,
    name='',
    story='',
):
    """Dynamically compose a WC3 scene for one spot without any fixed scene catalogue.

    Returns a dict with: layout, purpose, family, tileset, terrain, density, radius, facing,
    doodads, classes, seed, summary.
    """
    ts = normalize_tileset(tileset)
    tags = normalize_terrain(terrain)
    fam = normalize_family(family)
    purp = normalize_purpose(purpose)
    dens_key = (density or 'medium').strip().lower()
    scale = DENSITY_SCALE.get(dens_key, 1.0)

    base_n, base_r, req_map, pref_classes = PURPOSE_SPEC[purp]
    target_n = int(count) if count is not None else max(2, int(round(base_n * scale)))
    rad = float(radius) if radius is not None else base_r

    rr = random.Random(int(seed) * 1009 + 13)
    # Small organic count jitter when count is not explicitly pinned.
    if count is None and target_n >= 4:
        target_n = max(2, target_n + rr.choice((-1, 0, 0, 1)))

    layout = choose_layout(tags, purp, seed=seed, avoid_layouts=avoid_layouts, name=name, story=story)
    by_class = _eligible_pool(
        ts, tags, fam, tile=tile, tiles=tiles,
        ranked=ranked, ranked_o_only=ranked_o_only, purpose=purp,
    )

    # Adapt required & preferred classes when inhabitant forbids them or terrain lacks water.
    fam_allowed = set(CPF.table()['families'].get(fam, {}).get('allowed', []))
    eff_pref = list(pref_classes)
    if fam != 'humanoid':
        # Non-humanoid inhabitants should not pull humanoid supply/fire/goods/tent props even via soft fallbacks.
        forb = set(CPF.table()['families'].get(fam, {}).get('forbidden', []))
        if 'goods' in forb:
            forb.add('supply')
            forb.add('farm')
        eff_pref = [c for c in eff_pref if c not in forb]
        # Push fitting inhabitant classes first so arachnids/beasts/undead read immediately.
        for c in ('web', 'egg', 'victim', 'bones', 'burrow'):
            if c == 'egg' and fam != 'arachnid' and purp not in ('nest', 'trap'):
                continue
            if c in by_class and (c in fam_allowed or c in ('egg', 'victim')) and c not in eff_pref:
                eff_pref.insert(0, c)
    if purp == 'wreck' and 'water' not in tags:
        eff_pref = ['goods', 'bones', 'ruin', 'nature']

    picked = []
    picked_counts = {}
    cmap = _prop_classes_map()

    def add_from_class(cname, allow_dup=True):
        cands = by_class.get(cname, [])
        if not cands:
            return False
        # Prefer variety: down-weight IDs already picked in this scene.
        adj = []
        for did, wt in cands:
            prev = picked_counts.get(did, 0)
            if not allow_dup and prev > 0:
                continue
            adj.append((did, wt / (1.0 + 2.5 * prev)))
        if not adj:
            return False
        chosen = _pick_weighted(rr, adj)
        if chosen is None:
            return False
        picked.append(chosen)
        picked_counts[chosen] = picked_counts.get(chosen, 0) + 1
        return True

    # 1. Satisfy fitting required classes first.
    for cname, req_n in req_map.items():
        if not by_class.get(cname):
            continue
        need = max(1, int(round(req_n * min(scale, 1.3))))
        for _ in range(need):
            if len(picked) >= target_n:
                break
            add_from_class(cname, allow_dup=True)

    # 2. Fill remaining slots from preferred classes in varied order.
    fallback_classes = [c for c in eff_pref if by_class.get(c)]
    if not fallback_classes:
        fallback_classes = sorted(c for c, lst in by_class.items() if lst)
    if fallback_classes:
        guard = 0
        while len(picked) < target_n and guard < target_n * 4:
            guard += 1
            cname = rr.choice(fallback_classes)
            add_from_class(cname, allow_dup=(guard > target_n))

    tbl = TRF.table()
    did_classes = {did: sorted(cmap.get(did, ())) for did in dict.fromkeys(picked)}
    names_short = ', '.join(f'{d}({tbl[d]["name"]})' for d in picked)
    summary = (
        f'[{ts} | {"+".join(tags)} | {fam} | {purp} | {dens_key} | seed={seed}] '
        f'layout={layout} ({len(picked)} props): {names_short}'
    )

    return {
        'layout': layout,
        'purpose': purp,
        'family': fam,
        'tileset': ts,
        'terrain': list(tags),
        'density': dens_key,
        'radius': rad,
        'facing': facing,
        'doodads': picked,
        'classes': did_classes,
        'seed': int(seed),
        'summary': summary,
    }


def main():
    ap = argparse.ArgumentParser(description='Dynamically compose a WC3 prop scene for one location.')
    ap.add_argument('--tileset', default='L')
    ap.add_argument('--terrain', default='open', help='comma-separated: path, cliff, water, trees, open')
    ap.add_argument('--family', default='humanoid')
    ap.add_argument('--purpose', default='camp')
    ap.add_argument('--density', default='medium', choices=('sparse', 'medium', 'dense'))
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--count', type=int, default=None)
    ap.add_argument('--avoid', default='', help='comma-separated layout types already used on this map')
    ap.add_argument('--ranked', action='store_true')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()
    avoid = [x.strip() for x in args.avoid.split(',') if x.strip()]
    res = compose(
        tileset=args.tileset,
        terrain=args.terrain,
        family=args.family,
        purpose=args.purpose,
        density=args.density,
        seed=args.seed,
        count=args.count,
        avoid_layouts=avoid,
        ranked=args.ranked,
    )
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(res['summary'])


if __name__ == '__main__':
    main()
