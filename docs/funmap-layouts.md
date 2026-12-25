# Fun-map layouts (Warcraft III)

Optional layout guidance, topologies and numeric ranges for Warcraft III fun maps, grouped by the same 13 types as
`docs/funmap-patterns.md`. Treat every entry here as a **menu of options and ranges, never as one fixed template**:
a good fun map may pick between topologies, adjust ranges for its pacing, mix two or more types (for example
hero defense + mazing, or ORPG + survival), or invent a layout no popular map uses. Popular maps are cited only to
show observed sizes and player counts; **no third-party map files, unit/item names, exact copied layouts or triggers
are included here**.

Summary in the design guide: `docs/wc3-map-design.md`, section "4. Fun maps".
Gameplay patterns: `docs/funmap-patterns.md`.
Rules: `docs/rules/wc3-funmap-layouts.md` (`WC3-FUNMAP-*`).
Check: `tools/wc3/check_funmap_layout.py` (wired into `tools/wc3/run_all_checks.sh`).

## How this guide was derived (and evidence level)

This repository derives layout guidance differently for each map class, depending on what reference archives exist:

| Map class | Reference set | Method | Evidence level |
|---|---|---|---|
| Ranked / melee | 14 public ladder `.w3x` maps | Automated measurement (`data/reference_metrics/wc3/`), converted into rules and `check_ranked_wc3.py` | Measured from `.w3x` files (not playtested by this forge) |
| Campaign missions | 10 official + 6 custom `.w3x` chapters | Automated measurement (`tools/lib/wc3/campaign_metrics.py`), calibrated into `check_campaign_reference.py` | Measured from `.w3x` files (plus owner playtest rules) |
| **Fun maps (this guide)** | **Public listings & guides for representative maps of all 13 types (no `.w3x` files bundled or parsed)** | Sourced map sizes & player counts from public map databases; structural patterns from public wikis/guides; internal cell/distance ranges estimated from WC3 engine geometry | **Sourced (sizes/players/structure) + derived/heuristic (cell widths, distances, travel times); NOT measured from `.w3x` archives and NOT playtested** |

Every table below tags values honestly:
- **[S]** = **sourced** directly from public map listings or guides (listed under Sources, read 24 December 2026).
- **[H]** = **heuristic / derived** from public structural descriptions plus WC3 engine geometry (cell size, unit footprints, walk speeds, sight ranges). Calibrate against a real playtest before turning a heuristic range into a hard rule.

## WC3 geometry reference (basis for derived ranges)

- **1 tile cell = 128 wu** (world units); **1 pathing sub-cell = 32 wu** (4×4 sub-cells per tile).
- **Playable area vs full map size:** listings on map sites report full grid size (for example 96×96 or 128×128). Standard editor camera margins typically leave **4–16 cells per edge** outside playable bounds, so playable width/height is commonly **8–32 cells smaller** than the listed map size.
- **Typical footprints [H]:** small tower/wall 2×2 cells (256 wu); medium production building 3×3 or 4×4 cells (384–512 wu); town hall/castle 4×4 to 5×5 cells.
- **Movement & travel time [H]:** typical WC3 hero speed ≈ 270 wu/s (~2.1 cells/s); slow/average wave creep ≈ 200–270 wu/s (~1.6–2.1 cells/s); fast creep ≈ 320–400 wu/s (~2.5–3.1 cells/s).
  - So a **24-cell** straight lane ≈ 11–15 s walk time; **48 cells** ≈ 23–30 s; **80 cells** ≈ 38–50 s.
- **Sight & camera [H]:** default day sight ≈ 1800 wu (~14 cells); standard gameplay camera view shows roughly 18–26 cells horizontally at default distance (varies with resolution and zoom).
- **Ground vs air:** placed buildings block ground pathing natively in WC3, **never** flying units unless custom air-pathing blockers are placed or air follows forced waypoint triggers.

## Optional Design Note keys for fun-map layout checks

Add under `## Game form and start state` (same style as `SPECIAL_FEATURES:` and `CREDITS:`):

- `FUNMAP_TYPE: <type>[, <type>]` — optional hint for `check_funmap_layout.py` (especially helpful when `GAME_FORM:` is broad like `coop`, `competitive` or `singleplayer`, or when a map mixes types). Valid ids:
  `mazing_td`, `versus_td`, `random_defense`, `tower_survivor`, `auto_lane`, `hero_army`, `moba`, `survival_tag`, `hero_defense`, `hero_arena`, `orpg`, `minigame`, `board`.
- `SPAWN_EXIT: <label> :: <x1>,<y1> -> <x2>,<y2>` — optional explicit ground spawn-to-exit pair(s) in world units so `check_funmap_layout.py` can verify walkability even when `war3map.w3r` uses custom region names.
- `FUNMAP_LAYOUT_OK <key> :: <reason>` — waive a specific layout check key with a concrete reason (4+ words), e.g. `FUNMAP_LAYOUT_OK map_size_range :: compact 1v1 training variant intentionally smaller`.

---

## Layout options per fun-map type

### 1. Cooperative / solo mazing tower defense
*Examples (for scale only):* Green TD, Burbenog TD, Element TD, Gem TD, Wintermaul.

- **Sourced map sizes & players [S]:** 96×96 (8–9 players, typical lane/maul variants) up to 159×161 or 185×167 (8–16 players, large individual maze pads).
- **Topology options:**
  1. *Parallel lanes / strips* — one vertical or horizontal strip per player feeding a shared final run.
  2. *Radial / wheel* — player pads arranged around a shared central leak zone or exit ring.
  3. *Individual isolated islands/pads* — each player has an independent spawn→waypoint→exit loop (easy to scale to arbitrary lobby sizes).
  4. *Shared mega-maze* — all players build on one open field with multiple entrances converging on one exit.
- **Start arrangement & symmetry:** identical build-pad footprint per player (rotational or translated copy) so difficulty is fair across slots; shared exit region or separate exit portals.
- **Zones & dimensions [H]:**
  - *Per-player maze pad:* ~14×18 to 26×32 cells (enough room for serpentine switchbacks without wasting travel time).
  - *Unmazed spawn→exit straight-line:* ~22–45 cells (≈10–22 s unmazed); folded maze multiplies effective path by ~2–4×.
  - *Entrance / waypoint / exit clearing:* ≥3×3 cells unbuildable around every spawn, checkpoint and exit so units never spawn trapped.
  - *Minimum legal path width:* ≥2 cells (256 wu) recommended if large boss/collision-heavy units appear; 1 cell works only with small/ghosted collision creeps.
- **Shops / builders / safe zones:** builder spawn and upgrade/research shops in a non-blocking alcove outside the creep path; shared income/life indicator area optional.
- **Terrain, height, blockers:** mostly flat buildable ground inside pads (cliffs/water disrupt mazing grids); unbuildable terrain/tile cue clearly separates build pad from creep track and borders; cliff walls or decorative dividers between player lanes.
- **Camera & visibility:** full visibility (fog & black mask off) is standard so players can inspect teammates' mazes and leaks.
- **Pitfalls:** accidentally allowing complete path blocking without a sell/anti-block check; air waves bypassing player mazes unintentionally if not given waypoints; unbuildable decorative doodads breaking maze symmetry; players on outer pads receiving slightly different creep turn distances in shared-exit layouts.

### 2. Versus tower defense / tower wars
*Examples (for scale only):* Legion TD, Line Tower Wars, Wintermaul Wars.

- **Sourced map sizes & players [S]:** 101×91 (6 players) to 106×150 (8 players, 1v1/2v2/4v4) and 112×160 or 128×128 (up to 11–12 players).
- **Topology options:**
  1. *Side-by-side lanes + team boss zone* — mirrored west/east team halves, each split into per-player build lanes converging on a shared team goal/king area.
  2. *Mirrored dual columns* — parallel north/south player strips separated by unwalkable lane walls; sends spawn directly at the opponent's lane entrance.
  3. *Split-island arena* — separate defend/build zone and central contested round-battle arena (units teleport in when waves clear or leak).
- **Start arrangement & symmetry:** **strict fairness** between opposing teams (mirror X/Y or 180° rotation) — equal lane dimensions, equal distance from spawn to leak goal, equal buildable cell count.
- **Zones & dimensions [H]:**
  - *Per-player lane width:* ~8–16 cells (narrower for placement-only auto-battlers, wider for mazing tower wars).
  - *Lane length (spawn→goal/leak):* ~28–55 cells (~13–28 s walk).
  - *Shared team defense zone (when used):* ~16×16 to 24×24 cells behind the team's lanes so leaks converge smoothly.
  - *Send/income shop area:* unblocked side margin or dedicated unit-selector building row off the lane, unreachable by creeps.
- **Central contested point / neutrals:** usually none (competition happens via sends); optional shared leak arena in the middle.
- **Terrain, height, blockers:** clean flat lane floors with unmistakable unbuildable lane dividers (cliff walls, chasms, deep water or pathing blockers) preventing creeps from crossing lanes; distinct tiles marking no-build strips around spawn/exit and teleport triggers.
- **Camera & visibility:** full map visible is common so players can scout opponent builds and income before deciding when to send; if hidden scouting is a design goal, document it.
- **Pitfalls:** asymmetric corner spawns giving one team shorter leak travel time; narrow exit gates jamming waves behind each other; send UI blocking build space; missing unbuildable buffers allowing players to trap spawned sends.

### 3. Random / lottery defense
*Examples (for scale only):* ORDR, 2pRF.

- **Sourced map sizes & players [S]:** typical compact-to-medium co-op arenas (public listings often bundle large imported assets, while playable combat space stays compact; individual map sizes vary widely across editions).
- **Topology options:**
  1. *Looping track around a build island* — creeps circle a central square/rectangular build pad (e.g. clockwise loop) until too many alive triggers defeat.
  2. *Shared track with individual outer build corners* — one central loop shared by co-op players, personal merge/crafting yards in outer pockets.
  3. *Per-player closed loops* — isolated square loops per player with optional teleport/send to allies.
- **Zones & dimensions [H]:**
  - *Central build pad (when surrounded by loop):* ~12×12 to 20×20 cells per player.
  - *Loop track width:* ~3–5 cells (wide enough that dozens of circling units never jam into unmoving clusters).
  - *Recipe / merge / gamble yard:* ~6×6 to 10×10 cells separated from the loop so units never accidentally intercept or get stuck.
- **Start arrangement & symmetry:** co-op equal pads (rotational or grid); if competitive, strict mirrored pad size and track perimeter.
- **Shops / neutrals / safe zones:** gamble/summon/recipe buildings cleanly lined up at one edge of the player's zone (easy hotkey/camera access); optional side boss/mission rooms reached by teleport or waypoint.
- **Terrain, height, blockers:** flat, high-contrast loop floor vs build grid; keep decorative doodads **outside** the track so circling units and visual AoE effects stay legible.
- **Camera & visibility:** full visibility over own pad + shared track; boss/mission pockets either visible or pinged clearly.
- **Pitfalls:** loop too narrow causing wave pile-ups and false unit-cap defeats; visual clutter from too many overlapping effects; side mission rooms hard to find without pings or camera hotkeys.

### 4. Survivor-like tower
*Examples (for scale only):* Tower Survivors.

- **Sourced map sizes & players [S]:** 128×128 full map (2–8 players; each player occupies a separate arena inside the shared map).
- **Topology options:**
  1. *Grid of identical closed arenas* — e.g. 2×4 or 2×2+2×2 separate squares/octagons arranged across the map, each with one stationary player tower at its exact centre.
  2. *Ring of arenas around a central leaderboard/spectator hall* — players can pan to watch neighbours or a shared final-boss stage.
- **Start arrangement & symmetry:** identical arena radius/shape and spawn perimeter per player so wave arrival timing is fair.
- **Zones & dimensions [H]:**
  - *Per-player arena radius:* ~14–22 cells from centre tower to outer spawn ring (full pad ≈28×28 to 44×44 cells for 4–8 players on a 128×128–160×160 map; tighter ~10–14 cells if 8 players share 128×128).
  - *Spawn ring margin:* spawn enemies slightly inside the wall (≥2 cells from cliff/blocker) to prevent spawning outside bounds.
  - *Tower footprint:* centred exactly; 100% open sightlines in every direction.
- **Shops / safe zones:** usually dialog- or command-card-driven random offers (no walking hero); if physical shops exist, place outside the spawn ring so enemies never attack them.
- **Terrain, height, blockers:** flat open killing field with subtle floor rings/tiles marking weapon range bands; minimal or zero interior obstacles (pure radial pressure), or small intentional pillars only if enemies should split.
- **Camera & visibility:** locked or softly centered on the player's own tower with full arena revealed; optional overview of other players' arenas.
- **Pitfalls:** non-circular/uneven spawn rings making diagonal waves arrive slower than cardinal waves; too many enemies overflowing per-player space and hitting JASS/pathing limits; arena walls too close causing melee spawns right on top of the tower.

### 5. Auto-spawn lane strategy (tug-of-war)
*Examples (for scale only):* Castle Fight, Survival Chaos, Direct Strike.

- **Sourced map sizes & players [S]:** 88×108 to 128×103 (2–6 players, Castle Fight variants), 96×96 (4-player Survival Chaos), 192×192 (3v3 Direct Strike).
- **Topology options:**
  1. *Horizontal / vertical tug-of-war (1–3 parallel lanes)* — West vs East (or South vs North) castles facing across 1, 2 or 3 straight/gently curved lanes, with build grids tucked behind each team's castle/front line.
  2. *Four-way radial / diamond (Survival Chaos style)* — 4 bases at the corners/cardinals, each sending 3 lanes: two along the perimeter to left/right neighbours and one diagonally through a contested centre to the opposite player.
  3. *Staging grid + shared push lane (Direct Strike style)* — players arrange formations inside a dedicated build grid; periodic waves clone and march down one wide shared lane (plus optional side objectives).
- **Start arrangement & symmetry:** strict mirror (2-team) or 90° rotational symmetry (4-player FFA/2v2). Equal distance from castle/spawn gate to lane midpoint.
- **Zones & dimensions [H]:**
  - *Build zone per team/player:* ~14×18 to 28×30 cells behind or beside the castle/front line, clearly separated from combat lanes (pathing blockers or elevation).
  - *Lane width:* ~6–12 cells for single/multi-lane tug-of-war; ~10–18 cells for wide army-clash Direct-Strike-style fronts.
  - *Castle-to-castle lane length:* ~50–90 cells (~24–45 s march so armies meet near the centre and reinforcement timing matters).
  - *Defensive towers / bunkers (if any):* staggered symmetrically along each lane outside the build zone.
- **Central contested point / neutrals:** optional central bridge, Shrine, or income zone in 4-way or 1-lane tug-of-war to break stalemates.
- **Terrain, height, blockers:** elevated or walled build platforms prevent stray fighting units from wandering into production buildings; smooth lane transitions (no tight bottlenecks that jam ranged armies behind melee); subtle height/bridge features mark lane midpoints.
- **Camera & visibility:** full lane visibility (fog off) is common so players can counter enemy compositions; fog-of-war build zones are an intentional variant (must be documented).
- **Pitfalls:** lane too narrow for large late-game armies (traffic jams favor ranged units massively); build grid too small forcing awkward selling; 4-way diagonal centre lane shorter or longer than perimeter lanes without compensation.

### 6. Hero + army team battle
*Examples (for scale only):* Footmen Frenzy, Footmen Wars.

- **Sourced map sizes & players [S]:** 64×64 to 65×63 (4–12 players, typically 4 corner teams of up to 3 players each).
- **Topology options:**
  1. *Four-corner arena + central contested landmark* — 4 team quadrants (each housing 1–3 bases with auto-spawning barracks), open central square holding neutral shops / healing fountain / boss or buff shrine.
  2. *Two-base opposing tug-of-war* — West vs East team bases with 1–2 wide lanes and central shops.
  3. *Three-way triangle* — 3 equal team corners around a central ring (use rotational fairness tolerance).
- **Start arrangement & symmetry:** 4-way rotational/mirror symmetry (corner teams equidistant from centre). Teammate bases inside one corner sit close enough for mutual defense (~8–14 cells apart) without blocking each other's spawn exits.
- **Zones & dimensions [H]:**
  - *Corner base pocket:* ~10×10 to 16×16 cells per team (room for barracks, towers, hero spawn/revive altar, and exit gate).
  - *Base-to-centre distance:* ~20–28 cells on a 64×64 map (~10–14 s walk).
  - *Central contested ring:* ~14×14 to 22×22 cells open combat space, flanked by 2–4 wide approaches (≥4–6 cells wide each) so armies don't choke fatally in entrances.
- **Shops, hero spawns, revives:** neutral item/consumable shops either **in the contested centre** (rewards map control) or **safe behind each corner base** (lowers snowballing). Hero revive altar/fountain safely inside each team's pocket.
- **Terrain, height, blockers:** gentle cliff frame or wall around each team's base with 1–2 wide exits (classic defensible pocket without dead-end corners); raised/ornate centre plaza makes the focal point unmistakable on the minimap.
- **Camera & visibility:** fog of war optional (often off in arena-style Footmen maps, or on around centre/shops for ambushes).
- **Pitfalls:** tiny base exits trapping newly spawned army stacks; central shops unreachable if one team snowballs early without back-base alternatives; diagonal corner distance asymmetry when non-square.

### 7. MOBA / AoS
*Examples (for scale only):* DotA Allstars.

- **Sourced map sizes & players [S]:** 128×128 (10 players, 5v5, standard classic WC3 MOBA scale).
- **Topology options:**
  1. *Diagonal 3-lane square (classic)* — opposing bases in SW and NE corners; Top, Mid, Bot lanes; diagonal river bisecting the map NW–SE; symmetrical-ish asymmetric jungle pockets between lanes.
  2. *Horizontal 2-lane or 1-lane simplified AoS* — ideal for smaller teams (2v2 / 3v3) or shorter scope; keeps full balance surface manageable.
  3. *Vertical 3-lane mirror* — simpler symmetry verification than diagonal, fewer corner-to-corner camera issues.
- **Start arrangement & symmetry:** opposing team bases on opposite corners/edges. Even when jungle contours are asymmetric for flavor, lane lengths, tower counts per lane, distance to river/central boss, and base-to-base path must match closely.
- **Zones & dimensions [H] (for classic 128×128 3-lane):**
  - *Team base compound:* ~22×22 to 28×28 cells per corner (fountain/revive well at far back, main ancient/throne, barracks behind 3 lane entrances).
  - *Lane width:* ~5–8 cells (enough for creep wave + flanking hero, narrow enough for tower zoning).
  - *Mid lane length (base edge to base edge):* ~70–85 cells (~30–40 s run); side lanes ~95–120 cells total around outer corners.
  - *River width:* ~4–7 cells crossing the centre, with shallow walkable ramp crossings (never blocking lane travel).
  - *Jungle pockets (between lanes):* neutral creep camps (easy→medium→hard tiers) separated by tree corridors/sight blockers enabling juking and ganks.
- **Shops, revives, central contested objectives:**
  - *Base fountain + home shop:* safe behind the main structure, instant heal/mana & revive spawn.
  - *Side/secret shops (optional):* near outer lanes or jungle edges so laners don't constantly walk home.
  - *Major contested objective (boss pit / rune spots):* near the river at roughly equal distance from both bases (or slightly offset intentionally, documented).
- **Terrain, height, blockers:** **high ground vs low ground** matters tactically (river = lowest layer; lanes & base entrances = elevated ramps giving uphill miss/vision advantage); dense tree clusters + line-of-sight blockers define gank routes without invisible dead ends.
- **Camera & visibility:** fog of war **on** (vision control is core gameplay); reveal only own units, allies, towers, and creeps.
- **Pitfalls:** mid lane or side lanes unequal in creep-meeting midpoint (gives one side free lane control); river cliffs missing valid ramps; boss pit accessible from only one team's jungle side without counter-routes; 10-player 3-lane balance scope too huge for small projects (start with 1–2 lanes if unsure).

### 8. Survival, asymmetric survival, tag
*Examples (for scale only):* Island Defense (174×174, full house), Jurassic Park Survival (128×128, 7 players), Zombie Defense (192×192, 4–11 players), Kodo Tag (128×128).

- **Sourced map sizes & players [S]:** 128×128 (7–11 players, classic survival/tag) up to 174×174 (Island Defense, asymmetric 10v1) and 192×192 (Zombie Defense, 4–11 players).
- **Topology options:**
  1. *Central hunter spawn + distributed hideout pockets* — hunter/titan spawns in a visible central lair; builders scatter to bases around a large island/continent linked by overlapping escape paths.
  2. *Fortress / city grid (zombie survival)* — interconnected streets, plazas, buildings and holdout rooms with chokepoints players can barricade and fall back through.
  3. *Open hunting ground + central rescue/jail zone (tag)* — fleeing players rescue captured teammates from a guarded central pen while avoiding roaming hunters.
- **Start arrangement & symmetry:** intentionally **asymmetric** between roles (builders vs hunter/monster); **fair** among starting base pockets (multiple viable spots so one spawn doesn't guarantee instant loss).
- **Zones & dimensions [H]:**
  - *Builder base pockets:* 10–18+ varied pockets across a 128×128–192×192 map; each has **1–2 narrow choke entrances** (1–3 cells wide for walling) plus open lumber/building space (~8×8 to 14×14 cells behind the choke).
  - *Minimum hunter-to-builder spawn distance:* ≥25–40 cells (plus optional initial spawn timer delay) so builders have time to orient and establish first walls.
  - *Central objective / jail / rescue zone:* ~10×10 to 16×16 cells near map centre, reachable from ≥3 directions.
  - *Escape routes:* interconnected loops around the map — avoid dead-end corridors unless clearly marked as risky base pockets.
- **Shops, neutrals, safe zones:** resource nodes (trees/gold) spread across pockets and contested outer zones; central neutral shop/altar/merchant rewards risky trips outside bases.
- **Terrain, height, blockers:** heavy use of cliffs, water coasts, forest corridors and height levels to create believable chokepoints and juke paths; ensure every resource pocket stays reachable by workers/builders.
- **Camera & visibility:** fog of war **on** (tension, scouting and ambushes depend on limited vision); short reveal flares/pings when hunter awakens or players get caught.
- **Pitfalls:** overly narrow map edges trapping fleeing players; one invincible "god base" pocket with a single 1-cell choke and infinite resources; central hunter lair too close to one unlucky builder spawn; eliminated/converted players left with nothing to do.

### 9. Hero defense
*Examples (for scale only):* Enfo's Team Survival (128×128, 6–8 players), Hero Line Wars (64×64 to 128×128, 2–10 players), X Hero Siege (255×97, 4–8 players).

- **Sourced map sizes & players [S]:** 64×64 to 128×128 (Enfo's / Hero Line Wars, 2–10 players) up to wide rectangular 255×97 (X Hero Siege, 4–8 players).
- **Topology options:**
  1. *Central defended castle + radiating lanes* — 1 central stronghold defended by heroes against 2, 4 or 8 incoming wave lanes (optional side boss rooms behind teleporters/gates).
  2. *Mirrored team lanes (Enfo's / HLW style)* — West vs East teams each defend their own lane/goal from spawned or enemy-sent waves, separated by an unwalkable wall (optional duel arena in the middle).
  3. *Horizontal siege corridor* — long wide map (like 255×97) with central castle/gate, heroes pushing outward to destroy spawners/mini-bosses between waves.
- **Start arrangement & symmetry:** team-vs-team hero defense needs mirrored lane length/width; co-op hero defense groups heroes symmetrically around the defended target so each player has clear responsibility.
- **Zones & dimensions [H]:**
  - *Defended lane length:* ~30–60 cells (enough reaction time for heroes to intercept leaks without waiting endlessly for waves).
  - *Lane width:* ~5–10 cells (wide enough for hero positioning and melee + ranged fighting).
  - *Safe town/shop zone:* immediately beside/behind the defended point (~10×10 to 16×16 cells) for fast buying between waves.
  - *Side boss / training / event rooms:* separate pocket zones with teleport pads so heroes aren't stuck walking long empty corridors.
- **Shops, hero spawns, revives:** fountain/altar + item shops directly behind the defended core; short walk (< 10 cells) from revive point to frontline.
- **Terrain, height, blockers:** clean lane boundaries (cliffs/walls/trees) prevent waves from dispersing weirdly; distinct elevated core/castle area gives a clear visual defend target.
- **Camera & visibility:** full lane view (or shared allied vision) over defended corridors; fog optional over outer side-boss pockets.
- **Pitfalls:** idle walking time too long between waves; one single bottleneck where heroes AoE-stall forever with zero flanking pressure; lane waves attacking shops instead of the core; unscaled difficulty when lobby has fewer players.

### 10. Hero arena
*Examples (for scale only):* Pudge Wars (32×32, 3v3 hook arena), Angel Arena (256×256, 4v4–6v6 large multi-zone arena).

- **Sourced map sizes & players [S]:** extreme valid spread depending on sub-style: **32×32** (tiny pure skill-shot duel arena, Pudge Wars) up to **256×256** (massive RPG-hybrid arena with farms/bosses/duels, Angel Arena).
- **Topology options:**
  1. *Pure split arena (micro skill-shot)* — compact symmetric square divided by an unwalkable river/chasm; teams fight purely across the divide (32×32 to 48×48).
  2. *Ring / colosseum FFA or team arena* — open circular/octagonal arena (~36×36 to 64×64) with sight-blocking pillars, rune/power-up spawn points and sheltered spawn alcoves.
  3. *Multi-zone RPG arena* — central duel pit surrounded by team bases, creep farming zones, boss chambers and secret shops linked by teleports (128×128 to 256×256).
- **Start arrangement & symmetry:** strict mirror (teams) or rotational ring (FFA) so distance to central power-ups/bosses and base fountain is identical.
- **Zones & dimensions [H]:**
  - *Combat pit:* compact (24×24 to 48×48 cells) so players meet enemies within 5–10 s.
  - *Spawn / revive alcove:* protected behind cliffs/invulnerable turrets/teleport exit to prevent **spawn camping**.
  - *Line-of-sight cover:* 2–6 symmetric pillars/trees/walls in combat pit for juking and hook/missile play (avoid cluttering pure melee brawls).
- **Shops, revives, central contested points:** central rune/healing/buff spawn encourages movement instead of passive camping; shops directly in safe spawn alcove (compact) or central hub (large RPG arena).
- **Terrain, height, blockers:** flat arena floor with high-contrast boundary; clear unwalkable river/cliff if cross-gap skill shots are the core mechanic.
- **Camera & visibility:** full visibility in compact skill-shot arenas (32×32–48×48); fog of war optional in large RPG-hybrid arenas (128×128+).
- **Pitfalls:** spawn camping (heroes reviving inside enemy AoE or melee range); oversized empty arena where players spend 30 s hunting each other; invisible/unfair wall gaps in a divider river; asymmetric terrain cover favoring one team's angles.

### 11. ORPG (Open RPG)
*Examples (for scale only):* Twilight's Eve ORPG / Evo (224×224, 10 players), TWRPG (352×384, 10 players — expanded map size).

- **Sourced map sizes & players [S]:** **224×224 to 352×384** (10 players; among the largest WC3 custom maps, using extended world dimensions where supported).
- **Topology options:**
  1. *Central hub town + radial biome progression* — safe starter hub in centre/edge surrounded by concentric or radiating regions scaling from low-level fields to high-level zones and raid dungeons.
  2. *Coastal/continent chain* — linear or branching overland journey (town → forest → desert → mountains → endgame citadel) linked by roads, bridges and waypoint teleporters.
  3. *Overworld + isolated dungeon/boss chambers* — compact overland map with teleported rectangular boss rooms tucked into unused corners/margins (saves terrain area and isolates encounter resets).
- **Start arrangement & symmetry:** no competitive symmetry required; **co-op safe town hub** where all players spawn with shops, class pickers, stash/bank and save/load helpers within sight.
- **Zones & dimensions [H]:**
  - *Main starter town / hub:* ~18×18 to 30×30 cells, non-hostile, clearly walled/marked with road exits.
  - *Leveling zone / biome:* ~25×25 to 50×50 cells per tier, room for spaced creep packs, quest NPCs, mini-bosses and harvesting/secrets.
  - *Boss / raid arena (isolated):* ~16×16 to 28×28 cells per encounter so mechanics have breathing room without pulling nearby trash mobs.
  - *Travel convenience:* road network + waypoint teleporters/town portals keeping town-to-zone trips under ~15–20 s.
- **Terrain, height, blockers:** strong biome differentiation (tileset palette, cliff height, lighting, weather, music) so players instantly read zone progression and danger; keep dungeons/cliffs wide enough for party positioning (≥4–6 cells in corridors).
- **Camera & visibility:** fog of war + black mask **on** (exploration drives progression); towns and waypoints revealed upon visit.
- **Pitfalls:** massive empty walking corridors with no encounters or landmarks; dungeons reachable by clipping over cliffs or walking along unblocked shorelines; boss arenas too tight for camera angles; no fast-travel causing late-game tedium.

### 12. Minigames / party
*Examples (for scale only):* Uther Party (128×148, ~8 players), Run Kitty Run (64×64 to 64×68, obstacle-course variant).

- **Sourced map sizes & players [S]:** **64×64 to 64×68** (single-course obstacle/runner party maps) up to **128×148** (multi-arena party compilation).
- **Topology options:**
  1. *Modular grid of isolated mini-arenas* — e.g. 6–12 distinct small arenas (16×16 to 30×30 cells each) tiled inside a larger map, separated by thick unwalkable void/cliffs; players teleport between rounds.
  2. *One reconfigurable central stage* — triggers swap props, units and hazards in a single 32×32 to 48×48 arena (memory-friendly, smaller map file).
  3. *Sequential obstacle course / race track* — continuous maze/track of straightaways, turns, safe checkpoints and patrolling hazards (Run Kitty Run style).
- **Start arrangement & symmetry:** strict fairness per minigame (circle/line equidistant from goals, identical lane lengths in races).
- **Zones & dimensions [H]:**
  - *Per mini-arena:* ~16×16 to 32×32 cells (rounds end fast, 15–90 s).
  - *Obstacle course lane width:* ~3–6 cells with clear safe-zone checkpoints (~5×5 to 8×8 cells) every ~15–25 cells.
  - *Arena separation margin:* ≥4–6 unwalkable cells between adjacent mini-arenas so spells, vision and stray units never leak between games.
- **Shops / safe zones:** usually minimal or none; optional central lobby/scoreboard staging room while waiting between rounds.
- **Terrain, height, blockers:** crisp color/tile coding distinguishing safe zones, death/hazard strips, checkpoints and finish lines; keep camera height/bounds locked per mini-arena during each round.
- **Camera & visibility:** full visibility of the active mini-arena (fog off); black mask/bounds over inactive arenas reduces visual distraction.
- **Pitfalls:** projectiles or vision leaking across adjacent mini-arenas; unfair spawn order in race/tag minigames; camera stuck panning over an empty corner after a round ends; checkpoints too small for all players at once.

### 13. Board / territory strategy
*Examples (for scale only):* Risk Europe (254×258, up to 23 players), Civilization Wars (128×96, 6 players 3v3 lane-hybrid).

- **Sourced map sizes & players [S]:** **128×96** (compact lane/territory hybrid) up to **254×258** (grand continent conquest with 16–23 players).
- **Topology options:**
  1. *Continent / archipelago province graph* — land regions grouped into bonus continents, joined by narrow land chokepoints, bridges and marked sea crossings (classic Risk style).
  2. *Symmetric geometric board (hex/square grid)* — fair abstract strategy with equal starting clusters.
  3. *Multi-lane territory war (Civilization Wars style)* — 3 parallel lanes linking two team bases across advancing ages.
- **Start arrangement & symmetry:** real-world geography maps rely on **balanced region value/income & neighbor count** rather than geometric mirroring; abstract board maps mirror strictly.
- **Zones & dimensions [H]:**
  - *Province / territory size:* ~10×10 to 24×24 cells (large enough to display owner color, control point/circle, garrison units and income marker clearly on both camera and minimap).
  - *Chokepoints & sea lanes:* deliberate narrow bridges/straits (2–4 cells wide) create defensible borders; keep sea routes unmistakably readable (buoys, dotted tiles, shallow water markers).
  - *Control point clearing:* flat ~4×4 cell pad centred in each region for the capture flag/building/circle.
- **Shops / neutrals:** central neutral regions or high-income trade hubs reward early expansion; avoid placing uncontrollable neutral blockers inside capture circles.
- **Terrain, height, blockers:** use cliffs, mountains and deep water as readable political borders; vary region tile hues slightly so neighbor ownership reads immediately at a glance on the minimap.
- **Camera & visibility:** full map visible (fog off) is standard for grand strategy so diplomacy and borders are clear; optional fog-of-war mode for scouting variants.
- **Pitfalls:** ambiguous region borders (players unsure which units belong to which province); invisible sea crossings; tiny provinces where armies overlap and become unclickable; snowballed corner continents with only 1 choke and massive income.

---

## Mixing types

Many popular WC3 fun maps blend two or three types (for example: hero defense + mazing TD, MOBA + RPG arena, auto-spawn + board strategy). When mixing types:
- Declare all active types in `FUNMAP_TYPE:` (comma-separated, e.g. `FUNMAP_TYPE: hero_defense, mazing_td`).
- Pick **one primary layout frame** (map size, symmetry, fog/visibility) and layer the secondary type's key zones on top (for example adding safe build pads or a central contested objective).
- Resolve conflicts explicitly in the Design Note (e.g. "fog kept ON despite TD sub-element because survival tension is the primary goal").

## What `check_funmap_layout.py` verifies

Scope matches `check_mp_quest_log.py`: applies when `GAME_FORM:` indicates a fun-map/multiplayer custom map (or when `FUNMAP_TYPE:` is explicitly declared). Campaign, singleplayer without `FUNMAP_TYPE:`, melee, ranked, skirmish and test maps are skipped.

- **FAIL (objective faults, exit 1):**
  - `spawn_exit_blocked` — a paired spawn and exit/goal region (from `war3map.w3r` or `SPAWN_EXIT:` lines in the Design Note) has no walkable ground path on `war3map.wpm`.
  - `spawn_region_unwalkable` — a declared spawn/start region contains 0 walkable cells.
- **WARN (heuristic, review manually):**
  - `map_size_range` — playable cell dimensions outside the broad derived range for the declared/inferred fun-map type.
  - `versus_start_asymmetry` — player start distances to the playable map centre differ by >15% in versus/competitive types.
  - `versus_region_asymmetry` — paired lane/team spawn-to-exit lengths differ by >20% in versus types.
  - `choke_narrow` — narrowest walkable choke along a measured spawn→exit route is < 2 cells (256 wu). Decoration can cause this: keep landmark scenes at lane crossings beside the lane, not on its centre line.
  - `spawn_exit_short` — measured spawn→exit ground path is < 18 cells for TD/lane types.
  - `camera_bounds_ratio` — playable area is < 35% (excessive dead margin) or > 99% (no camera border) of the full map grid.
  - `visibility_mismatch` — `war3map.j` fog/black-mask setting differs from the typical expectation for the type.
  - `mp_black_mask_start` — `FogMaskEnable(true)` leaves the black mask on and the script does not reveal explored start areas. Multiplayer custom maps start explored (black mask off, fog of war on) unless the type is ORPG exploration or the Design Note waives it with `FUNMAP_LAYOUT_OK mp_black_mask_start :: <reason>`.

## Sources

Read 24 December 2026. Public map listings, wikis and guides; **no third-party `.w3x` archives were parsed and none of these layouts was playtested by this forge**.

- WC3Maps, Green TD v36.0 (96×96, 9p): https://www.wc3maps.com/map/153802
- WC3Maps, Burbenog 8P TD v3.6a (96×96, 8p): https://wc3maps.com/map/320705
- WC3Maps, Element TD 4.3d (185×167, 16p): https://wc3maps.com/map/195674
- WC3Maps, Gem TD v6.9 Plus (159×161, 8p): https://www.wc3maps.com/map/200264
- WC3Maps, Wintermaul TD v8.30 (96×96, 9p): https://wc3maps.com/map/231264
- WC3Maps, Legion TD 11.2c-hf1 (106×150, 8p): https://wc3maps.com/map/398537
- WC3Maps, Line Tower Wars: Reforged 11.6a (112×160, 12p): https://wc3maps.com/map/406556
- WC3Maps, Wintermaul Wars 2019 (101×91, 6p): https://wc3maps.com/map/316998
- WC3Maps, Tower Survivors v1.91B (128×128, 2–8p): https://wc3maps.com/map-latest/409754
- WC3Maps, Castle Fight 1.25c (128×103, 4p) & DE Beta 9.33 (88×108, 6p): https://www.wc3maps.com/map/21607 , https://wc3maps.com/map/456058
- WC3Maps, Survival Chaos 4.32 (96×96, 4p): https://wc3maps.com/map/459542
- WC3Maps, Direct Strike 6.4 (192×192, 3v3): https://wc3maps.com/map/406983
- WC3Maps, Footmen Frenzy 11.0 (64×64, 4–12p): https://wc3maps.com/map/400194
- WC3Maps, Footman Wars Upgraded (65×63): https://wc3maps.com/map/305710
- WC3Maps, DotA Allstars v6.83d (128×128, 10p): https://www.wc3maps.com/map/75625
- WC3Maps, Island Defense 4.2.2h (192×192, 16p): https://wc3maps.com/map/218888
- W3Reforged, Island Defense (174×174, 10v1): https://maps.w3reforged.com/featured-maps/island-defense
- WC3Maps, Jurassic Park Survival EE v7.3j (128×128, 7p): https://www.wc3maps.com/map/305402
- WC3Maps, Zombie Defense 0.23k (192×192, 4–11p): https://wc3maps.com/map/250288/Zombie_Defense_0.23k
- WC3Maps, Kodo Tag: X-Treme 11.00 (128×128): https://www.wc3maps.com/map/98565
- WC3Maps, Enfo's Team Survival (128×128, 6–8p): https://wc3maps.com/map/7083
- WC3Maps, Hero Line Wars 9.3 (64×64) & Custom Hero LineWars v1.90 (128×128): https://wc3maps.com/map/4359 , https://www.wc3maps.com/map/204931
- WC3Maps, X Hero Siege 2024a / Xnd Hero Siege 1.55 (255×97, 4–8p): https://wc3maps.com/map/456084
- WC3Maps, Pudge Wars v2.03d (32×32, 3v3): https://wc3maps.com/map/68813
- WC3Maps, Angel Arena XV8 (256×256, 4v4–6v6): https://wc3maps.com/map/3176
- WC3Maps, Twilight's Eve Evo v7.12 (224×224, 10p): https://wc3maps.com/map/321635
- WC3Maps, The World RPG v0.32p (352×384, 10p): https://www.wc3maps.com/map/107345
- WC3Maps, Uther Party 1.06 (128×148, 8p): https://wc3maps.com/map/29154
- WC3Maps, Run Kitty Run (64×64) & 9.0 (64×68): https://wc3maps.com/map/334990/Run_Kitty_Run , https://wc3maps.com/map/49976/Run_Kitty_Run_9.0_
- WC3Maps, Risk Europe 4.10 (254×258, 23p): https://wc3maps.com/map/436962
- WC3Maps, Civilization Wars v3.5.10 (128×96, 3v3): https://www.wc3maps.com/map/128937
- Maul Tactics, Mazing Guide: https://maultactics.gg/articles/mazing-guide
- Maul Tactics, Wintermaul Wars history: https://maultactics.gg/articles/wintermaul-wars-history
- NamuWiki, Tower Survivors: https://en.namu.wiki/w/Tower%20Survivors
- Castle Fight DE site: https://castlefight.cfd/
- StrategyWiki, Footmen Frenzy: https://strategywiki.org/wiki/Warcraft_III:_The_Frozen_Throne/Footmen_Frenzy
- GoodGame.ru, Survival Chaos overview (3-lane-per-base diamond): https://goodgame.ru/articles/warcraft-iii/luchshie-karty-dlya-warcraft-3-kastomki-dlya-igry-odnomu-i-s-druzyami
