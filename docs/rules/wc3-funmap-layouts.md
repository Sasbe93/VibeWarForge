# Warcraft III: fun-map layouts

Layout rules and numeric checks for Warcraft III fun maps, derived from public map listings, guides and WC3 engine
geometry (see `docs/funmap-layouts.md` for full per-type options, ranges and evidence tags). They are **options and
fairness/playability checks, not fixed templates**: mixing types and inventing new topologies is explicitly encouraged.

Each rule has a stable ID, the rule, **why** it exists, how to **verify** it, and its **enforcement**: `automated`
(a check fails the map on objective faults), `partial` (a check warns on heuristics, the rest is judgement), or `manual`
(judgement in the Design Note and self-review). The rule-to-check table is `docs/rules/traceability.md`;
`python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-FUNMAP-LAYOUT-OPTIONS: Choose a fitting fun-map topology, not a template

- **Rule:** When building a fun map, pick a topology and zone layout that fits the requested fun-map type (or mix of types) from `docs/funmap-layouts.md` — or invent a justified alternative — and document the key zones, player arrangement, lane/arena sizes, spawn/exit points and sight/visibility choice in the Design Note. Never copy one fixed template across maps.
- **Why:** `docs/funmap-patterns.md` covered gameplay loops but gave no layout guidance, leaving fun-map topology, distances and spacing unexamined.
- **Verify:** Manual review of Design Note and minimap/top-down render against `docs/funmap-layouts.md`.
- **Enforcement:** manual

### WC3-FUNMAP-SPAWN-EXIT-REACHABLE: Spawn and exit regions are walkable and connected

- **Rule:** Every ground spawn region has walkable cells, and every paired ground spawn-to-exit route (declared via `war3map.w3r` region pairs or `SPAWN_EXIT:` lines in the Design Note) has an open walkable path on `war3map.wpm`. Air-only lanes or intentionally teleported zones are exempted with `FUNMAP_LAYOUT_OK <key> :: <reason>`.
- **Why:** A blocked spawn region traps spawned units and a disconnected spawn-to-exit path stalls waves or breaks a TD/lane map outright.
- **Verify:** Checks: `check_funmap_layout`. Fails objectively on `spawn_exit_blocked` and `spawn_region_unwalkable`. Selftest: `python3 tools/wc3/check_funmap_layout.py --selftest`.
- **Enforcement:** automated

### WC3-FUNMAP-VERSUS-SYMMETRY: Versus fun maps give fair starts and lane lengths

- **Rule:** In competitive/versus fun maps (`versus_td`, `auto_lane`, `hero_army`, `moba`, `hero_arena`), player start positions are comparably spaced relative to the map centre/contested points, and paired team lanes have comparable spawn-to-exit distances. Purely visual decoration should vary freely as long as gameplay fairness holds.
- **Why:** Unequal base distances or shorter opposing lanes create silent structural win-rate bias independent of player skill.
- **Verify:** Checks: `check_funmap_layout`. Warns on `versus_start_asymmetry` (>15% spread in distance from the playable map centre) and `versus_region_asymmetry` (>20% spread in paired path lengths); full fairness review stays manual.
- **Enforcement:** partial

### WC3-FUNMAP-LANE-AND-BUILD-SPACE: Readable lane widths, path length and build clearance

- **Rule:** Fun-map lanes and corridors stay wide enough for intended unit sizes (≥2 cells / 256 wu advised for mixed/boss ground traffic), TD/lane spawn-to-exit paths allow meaningful reaction/damage time, and build/maze zones remain clearly separated from spawn/exit clearings and non-combat shops. Landmark and decoration scenes at lane crossings (river fords, bridges, mid-lane set pieces) sit beside the lane, on its banks or edges, not centred on the lane's centre line, so solid scene props never narrow the walkable lane or choke creep and unit traffic.
- **Why:** Overly narrow bottlenecks jam wave traffic and short unmazed tracks eliminate tactical build/intercept time. A dense landmark scene centred on a lane's river ford flanked the creep path with solid props and narrowed the lane to one walkable cell until the scene moved to the outer banks (issue #25).
- **Verify:** Checks: `check_funmap_layout`. Warns on `choke_narrow` (<2 walkable cells on measured route) and `spawn_exit_short` (<18 cells for TD/lane types); build-pad clarity and shop spacing remain manual.
- **Enforcement:** partial

### WC3-FUNMAP-LANE-READABILITY: Lanes are readable at a glance, and a bonus lane stands out

- **Rule:** On lane-based maps (MOBA, auto-lane, lane defense or assault, and other maps with several lanes or paths), the ground of each lane clearly contrasts with the terrain beside it, so players can see at a glance where a lane runs and where it ends. How the contrast is made is a design choice that fits the place and tileset: a different ground texture, a height or cliff edge, a tree or doodad border, or another readable boundary. A single-path map needs the same contrast between its path and the surrounding ground. When one lane has a special role, such as a bonus lane, that lane is marked distinctly from the other lanes (for example by its own terrain, doodads, a world effect, a minimap marker or signage), so players can identify it without prior knowledge. If the special role is a gameplay effect, its marking also follows `WC3-EFFECTS-SIGNALED-IN-WORLD` (the marker covers the whole affected lane and stays quiet). Lane contrast serves readability and must not erase the identity of the place (`WC3-TERRAIN-READS-AS-PLACE`). Deliberate camouflage or stealth terrain, where hiding the path is the design, stays allowed when the Design Note says why.
- **Why:** In a playtest, the grass and terrain on the lanes looked the same as the surrounding ground, so lane boundaries were hard to read, and nothing showed which lane was the bonus lane. Players who cannot see where lanes run or which lane carries a bonus cannot make the routing and contest decisions the map asks for.
- **Verify:** Manual review of the top-down preview and minimap: each lane or path is distinguishable from the adjacent off-lane terrain, and any bonus or special lane is identifiable without prior knowledge. No automatic check: lanes are not labelled in the map data, and tile contrast depends on how the tiles look in the tileset, so comparing tile ids would be unreliable.
- **Enforcement:** manual

### WC3-FUNMAP-MAP-SIZE-FOR-TYPE: Map dimensions fit the fun-map type and player count

- **Rule:** Playable dimensions fall within a sensible range for the fun-map type and lobby size (see `docs/funmap-layouts.md`), or carry a written justification (`FUNMAP_LAYOUT_OK map_size_range :: <reason>`).
- **Why:** Oversized maps create dead walking time; undersized maps crowd spawns, bases and wave pacing.
- **Verify:** Checks: `check_funmap_layout`. Warns on `map_size_range` when playable width/height falls outside the broad derived range for `FUNMAP_TYPE:`.
- **Enforcement:** partial

### WC3-FUNMAP-CAMERA-AND-VISIBILITY: Camera bounds and visibility match the fun-map type

- **Rule:** Camera margins leave playable bounds cleanly framed without huge unusable voids, and fog/black-mask settings fit the fun-map type (open visibility typical for TD/board/compact arenas; fog of war typical for MOBA/survival/ORPG). Deviations are deliberate and noted in the Design Note. Fog of war is not the black mask: multiplayer custom maps that are not exploration designs start explored like melee and MOBA maps, with the black mask off and fog of war on, the camera at the player's own base, and shared team vision. An ORPG or other exploration design may keep the black mask when the Design Note says so.
- **Why:** Dead outer margins waste map space and unintended fog or full-reveal settings undermine gameplay readability or tension. A multiplayer map that started campaign-dark, with the black mask on, no explored terrain and the camera not at the own base, hid lanes and bases from the first second.
- **Verify:** Checks: `check_funmap_layout`. Warns on `camera_bounds_ratio` (playable <35% or >99% of full map), `visibility_mismatch` (info/warn when fog flags differ from typical default) and `mp_black_mask_start` (`FogMaskEnable(true)` with no explored start areas, except ORPG exploration). Camera at the own base and shared team vision stay manual.
- **Enforcement:** partial
