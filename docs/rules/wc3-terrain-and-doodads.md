# Warcraft III: terrain, paths and doodads

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-ROLLING-HILLS: Visible rolling hills, no flat floors

- **Rule:** Every map has natural rolling hills with clearly visible ground-height variation (like the editor's raise/smooth tools), plus several cliff levels; paths and build areas stay readable. An underground or interior map is no excuse for a flat playable floor.
- **Why:** A cave chapter had 91% of its playable interior on one cliff layer; hills elsewhere were barely noticeable in game.
- **Verify:** Checks: `terrain_variety`, `quality_metrics`. Terrain-variety metrics; verify with an angled render.
- **Enforcement:** partial

### WC3-VISIBLE-CLIFFS-AND-RAMPS: Cliffs render, ramps are real

- **Rule:** Cliffs are visibly rendered; no invisible height steps units can walk over. Units cross levels only at proper ramps. A ramp uses three vertex rows (two lower plus one upper); two-row ramps are invisible or invalid. Height levels (terraces, plateaus, shrine platforms) get only the ramps that traffic actually needs, and their outlines stay organic: each ramp flattens a straight lip, so ramps on every side of a terrace turn it into straight cliff edges and rectangular ramp-tile patches.
- **Why:** Units walked over invisible height steps; two-row ramps did not render. Terraces with ramps on all four sides produced straight cliff edges (up to 10 cells) and rectangular ramp tile patches (issue #26).
- **Verify:** Checks: `check_map_design_wc3`. Map-design ramp checks.
- **Enforcement:** automated

### WC3-USE-MULTIPLAYER-LESSONS: Campaign maps use multiplayer map-design lessons

- **Rule:** Campaign missions use the lessons of good multiplayer maps: terrain variety, hills, cliffs and ramps, shallow water (on about half of a campaign's maps, chosen in the outline), mixed borders. Trees are not the only shielding; at most about 30% of doodads are trees. Borders between zones and lanes, including dense jungle borders, mix cliffs, raised ground, rocks, water and tree gaps instead of continuous tree-only walls; openings such as gaps at pocket terraces let cliffs and other terrain share the border.
- **Why:** Missions relied on tree walls for every border and choke. Dense tree columns between every lane pushed tree-only zone borders over the reference limit until tree gaps at pocket terraces let cliffs share the border (issue #27).
- **Verify:** Checks: `check_campaign_reference`, `check_campaign_shallow`. Campaign reference checks.
- **Enforcement:** automated

### WC3-VARIED-PATH-WIDTHS: Paths vary in width

- **Rule:** Mix wide open areas, medium lanes and narrow passes; never only narrow roads.
- **Why:** Every route was a narrow road between tree walls.
- **Verify:** Checks: `path_width_variety`. Path width variety metric.
- **Enforcement:** partial

### WC3-NO-UNINTENDED-ROUTES: No unintended walkable routes

- **Rule:** Shorelines and edges must not form walkable routes that bypass the intended layout; block every route not in the layout with dense trees, cliffs or deep water.
- **Why:** Walking along a shoreline bypassed the intended path to the objective.
- **Verify:** Checks: `check_unintended_routes`. Unintended-route reachability check.
- **Enforcement:** automated

### WC3-EDGES-CONTINUE-LANDSCAPE: Edges continue the landscape beyond the camera

- **Rule:** Use the darkened margin outside the camera bounds as scenery: make the map larger than the playable area and continue the world there. Never a uniform tree wall boxing the map with an unrelated plain ring outside.
- **Why:** A map was boxed by a tree wall with a flat ring outside the playable area, after the problem had been discussed.
- **Verify:** Checks: `check_boundary`, `edge_terrain`. Boundary and edge checks.
- **Enforcement:** automated

### WC3-ORGANIC-WATER: Organic shorelines and bridges that land properly

- **Rule:** No rectangular or stair-stepped water; shorelines are curved with natural depth transitions. Bridges span bank to bank at the right angle, with a flat dry landing at exactly bridge-end height at both ends. A river or stream that runs mainly in one direction (for example horizontally across the map) still gets a wobbly course and noise-broken banks; its overall direction never justifies axis-aligned straight shore segments.
- **Why:** Right-angled shorelines; a bridge ended in a slope and a step. A low-wobble horizontal river produced straight shores of 6-7 tiles (issue #26).
- **Verify:** Checks: `check_water_shape`, `check_bridge_axis`. Water shape and bridge checks.
- **Enforcement:** automated

### WC3-VALID-GROUND-TEXTURES: Only valid ground textures

- **Rule:** Use only ground textures that exist in the map's tileset; white or missing ground tiles block delivery.
- **Why:** White tiles appeared in the grass of a delivered map.
- **Verify:** Checks: `check_terrain_tiles`. Terrain tile check.
- **Enforcement:** automated

### WC3-DETAILED-REGIONS: Every region has small-scale detail and a vignette

- **Rule:** Add plenty of small-scale detail (varied ground textures, flowers, grass, mushrooms, roadside stones, fences and fields near settlements, campfire scenes, ruins, docks). Each map quarter gets at least one detailed vignette that tells the place's story; unwalkable raised or lowered terrain is dressed with doodads. Check every region in close-up renders.
- **Why:** Maps felt undetailed; a barren map was called "damn desolate".
- **Verify:** Checks: `check_quarters`, `quality_metrics`. Quarter and props metrics; close-up renders.
- **Enforcement:** partial

### WC3-VARIED-DOODAD-CLUSTERS: Varied, natural doodad clusters

- **Rule:** Vary doodad types, sizes, density and grouping; use natural clusters along cliffs and edges; avoid repetitive scattered rock clusters on open ground. Never reuse the same decoration cluster template at the same spots in every mission.
- **Why:** The same gallows-lantern-tombstone cluster appeared in every chapter; random rock dots covered open ground.
- **Verify:** Checks: `check_doodad_cluster_repeat`, `check_doodad_lines`. Doodad cluster repeat and line checks.
- **Enforcement:** automated

### WC3-DOODADS-FIT-TILESET-AND-GROUND: Doodads fit the tileset and the ground under them

- **Rule:** Only doodads that fit the tileset (no ice crystals in an autumn forest). Floating doodads (boats) only on water; stranded boats are static wrecks. Icy doodads only on white terrain.
- **Why:** Ice skulls lay on green grass; a bobbing boat stood on land.
- **Verify:** Checks: `doodad_tileset_fit`, `doodad_terrain_fit`. Doodad tileset and terrain fit checks.
- **Enforcement:** automated

### WC3-SET-PIECES-BLEND: Set pieces blend into cliffs

- **Rule:** Cave entrances and other set-piece doodads match the tileset and blend into the surrounding cliffs. Wall-mounted doodads (wall fountains) only against straight cliff faces, aligned and facing out, never in random prop scatter.
- **Why:** A wrongly coloured cave stood alone on open ground; a wall fountain stood diagonally on open ground at a pen.
- **Verify:** Visual check in context before delivery.
- **Enforcement:** manual

### WC3-DELIBERATE-DOODAD-FACING: Doodads face deliberately

- **Rule:** Orient man-made doodads by context: graves in rows facing one way, furniture toward fire or table, statues toward path or entrance, tents around the camp centre. Random rotation only for natural props.
- **Why:** Sarcophagi stood randomly rotated in a crypt.
- **Verify:** Checks: `check_doodad_facing`. Doodad facing check.
- **Enforcement:** automated

### WC3-SOLID-DOODADS-BLOCK: Solid doodads block their footprint

- **Rule:** Solid-looking doodads are not walk-through: block their visible footprint with pathing (never at trees). Pathing blockers are fine where they make sense; giant peaks may also block air. Keep solid doodads, especially rocks, at a scale whose visible footprint their pathing still covers: an oversized rock blocks less ground than it appears to cover, so cap its scale instead of scaling it up freely.
- **Why:** Units walked through large ice spires. Edge rocks scaled to 1.24-1.29 failed the solid doodad pathing check until their scale was capped (issue #27).
- **Verify:** Checks: `solid_doodad_pathing`, `check_doodad_pathing`. Solid doodad pathing check.
- **Enforcement:** automated

### WC3-TREES-HARVESTABLE: Trees stay harvestable

- **Rule:** Never bake tree cells as unwalkable into the terrain pathing map and never put pathing blockers at trees; otherwise only the front row can be chopped.
- **Why:** Only the first tree row was harvestable.
- **Verify:** Checks: `check_doodad_pathing`. Tree reachability check.
- **Enforcement:** automated

### WC3-SCENE-LAYOUTS: Scene layouts match their story; reserve rings for fitting scenes

- **Rule:** Derive each scene's props and spatial arrangement dynamically from the place, story, inhabitants and local terrain (`tools/wc3/scene_compose.py`) instead of picking from fixed example lists or placing every scene in a circle. Blizzard's empirical shares (35 Blizzard WC3 campaign and melee maps, 464 prop-scene clusters; 46 maps incl. 11 community ladder maps = 660 clusters) act only as soft weights: `line_along_path` (~49 %), `against_backdrop` (~23 %), `pile` (~13 %), `scattered_cluster` (~5 %), `rows_grid` (~4.5 %), `enclosure` (~3 %), `arc` (~3 %, open half-ring allowed for general scenes), and `ring` (~0.2 %). Reserve `ring` (closed circle) strictly for `ritual`, `small_camp`, `festival`, and `arena` scenes, and vary layout types across a map.
- **Why:** Fixed example scenes and default circles/half-circles made graveyards, camps, supply piles, ruins and mines look mechanical and repetitive.
- **Verify:** Checks: `check_scene_layouts`. Scene layout check on `<map>.scenes.json`, `war3map.doo`, and dynamic composer output (`--composer`). Exemption: `RING_OK <name_or_x,y> :: reason`.
- **Enforcement:** automated

### WC3-PROPS-FIT-SCENE: Props fit their scene, faction and lore

- **Rule:** Farm props only inside a farm scene; gruesome props only at brutal factions; every prop answers "who made it, who is the victim" in the story world. Camps and scenes look arranged, not pasted in. Explosive barrels damage nearby ground units when they explode.
- **Why:** Hay and troughs stood in an open field by a market; heads on pikes decorated a good-aligned base.
- **Verify:** Checks: `scene_purpose`, `camp_props_fit`. Scene purpose and camp prop checks.
- **Enforcement:** partial

### WC3-FIRE-HAS-A-SOURCE: Fire and effects have a source

- **Rule:** Fire burns on something (wood pile, trees, houses, corpses, braziers), never free-floating on bare ground. Effects in scenes come from a character or real event, never from a building used as a speaker.
- **Why:** Floating fires on bare ground.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-NO-DOODADS-OVER-BUILDINGS: Doodads do not cover buildings

- **Rule:** Doodads never stand over the player's buildings, so it stays clear what is underneath.
- **Why:** A large doodad hid a building.
- **Verify:** Manual review of the preview.
- **Enforcement:** manual

### WC3-WALLS-ALONG-EDGES: Walls only where meaningful, as continuous lines

- **Rule:** Walls are optional; use them as continuous lines along the edge they guard. Towers stand behind walls and gates, not in front. Verify wall orientation in a render.
- **Why:** Parallel wall stubs; towers in front of the wall.
- **Verify:** Checks: `check_towers_behind_walls`. Tower placement check.
- **Enforcement:** partial

### WC3-OCCASIONAL-TREE-ISLANDS: Tree islands break up open ground

- **Rule:** Scatter occasional small tree clusters across large open areas so there are fewer overly empty spaces.
- **Why:** Huge empty clearings.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-OWN-VISUAL-IDENTITY: Each chapter has its own visual identity

- **Rule:** Each chapter gets its own texture palette, doodad families, lighting and time of day and landmark style; never reuse another chapter's terrain preset unchanged. Vary tilesets across a campaign by plot (snow, desert, Outland, dungeon, swamp, city).
- **Why:** A late chapter used the same preset, textures, lighting and border doodads as an earlier one.
- **Verify:** Checks: `gate:design_brief`. Design brief variety line; manual comparison.
- **Enforcement:** partial

### WC3-BLACK-MASK-AND-FOG: Black mask and fog of war in campaigns

- **Rule:** Campaign missions use the black mask and fog of war; the map is never fully visible except for short scripted reveals. Camera bounds are correct so terrain outside them is darkened.
- **Why:** A mission started fully revealed.
- **Verify:** Checks: `check_map_design_wc3`. Map design checks.
- **Enforcement:** partial

### WC3-SUBAREA-BOUNDARIES-THEMATIC: Sub-area boundaries fit the place they enclose

- **Rule:** On a map with several themed sub-areas, each boundary that blocks or separates movement uses a material that belongs to the place it encloses (for example fences, hedges, walls, cliffs, water edges or tree lines chosen for that place). Do not repeat one boundary doodad set across unlike locations so densely that those places lose their identity. A ruin setting may use ruined arches or broken walls when the Design Note says why they belong there.
- **Why:** Ruined-arch wall doodads were used as the zone-boundary set across a modern suburb, a zoo and a coast, so separate areas read as one ruin landscape instead of their intended places.
- **Verify:** Manual review of the top-down preview and minimap: each sub-area boundary should still read as part of that place, and one repeated boundary doodad should not dominate unlike locations.
- **Enforcement:** manual

### WC3-TERRAIN-READS-AS-PLACE: Terrain and dressing read as the intended place

- **Rule:** Terrain, water, vegetation and structures must make the intended place readable from above, including on the minimap. Put water only where the story or the place needs it, not as scattered pools and streams across unrelated areas. A settlement or real-world setting shows the features that identify it: for example street terrain and building doodads or building units for a suburb, and fenced enclosures for a zoo, with tree cover and boundary walls kept from overwhelming those features. These are examples of place-identifying features, not a fixed dressing list. Keep boundary materials consistent with WC3-SUBAREA-BOUNDARIES-THEMATIC so unlike sub-areas do not collapse into one generic forest, ruin or island look.
- **Why:** A suburb, zoo and coast map read as a forested island: scattered pools and streams everywhere, dense tree groves, no street, no row of houses, no fenced enclosures, and a hotel without a building. Ruined arches and forest dominated, so the places were unrecognizable from above.
- **Verify:** Manual review of the top-down preview and minimap: a player should be able to name each intended place from terrain, water, vegetation and structures, without relying on labels.
- **Enforcement:** manual

### WC3-URBAN-TERRAIN-GUIDE: Urban and suburban terrain composition checklist

- **Rule:** When building a built environment (suburb, town, city, zoo, station or plaza), design it as a real built place rather than scattered buildings on forest ground:
  1. **Street grid and frontage:** continuous readable road/cobble/paved street terrain with buildings aligned along the street frontage and clear setbacks.
  2. **Sidewalks and borders:** curb or paving strips separating streets from lots, plus place-fitting fences, hedges, low walls or bollards (never ruined-arch walls across modern settings).
  3. **Street furniture:** lamps/lanterns, benches, signs, mailboxes, hydrants, carts or crates placed where people use them.
  4. **Plazas and variety:** small open squares/intersections, varied building doodads/models and roofs rather than repeating one structure, and pathing blockers inside hollow/facade building footprints so units cannot walk through walls.
  5. **Restrained nature:** trees and water belong in parks, yards, rivers or enclosures only, so the minimap and top-down preview read as a built place instead of a forested island.
- **Why:** A modern suburb and city map read as a forested island on the minimap (over one third water, hundreds of ruined-arch walls and trees, only four building units, no street frontage or sidewalks).
- **Verify:** Manual review of the top-down preview, minimap and Design Note checklist: street terrain share, building frontage, sidewalks, thematic borders and lamps/signs are clearly visible.
- **Enforcement:** manual

### WC3-SUBURBAN-STREET-AND-INTERIOR: Named suburban streets and usable house interiors

- **Rule:** A named suburban street must read unmistakably as a residential street: continuous paved/urban street surface, aligned house fronts, sidewalks, front-garden fences or hedges, driveways/flowerbeds and street lanterns spaced along the road. When domestic scenes matter to the story (talking indoors, searching rooms, opening mail or leaving a room), build a separate house-interior area reachable by door/teleport transition instead of staging domestic beats only in front of an exterior facade.
- **Why:** A playtest found that a named suburban street still lacked an urban road surface and lanterns, and that the main house had no separate interior area for its domestic scenes.
- **Verify:** Manual inspection of the top-down preview and playable street camera: road surface, house fronts, sidewalks, hedges/fences, street lanterns and (when domestic scenes exist) a separate interior region are all present.
- **Enforcement:** manual

### WC3-TEMPLATE-PLACE-REFERENCE-FIRST: Research template-based places before building

- **Rule:** Before building a real-world or template-based place (zoo, suburb, coast, village, harbour, station), look up how that place type actually looks and list its defining visual elements in the Design Note. Apply species- or place-specific detail: for example, zoo enclosures tailored to each animal (cold/snow ground and pool for penguins, pool and den for bears, wooded den for wolves, signs and viewing paths), rocky islets around a sea hut, and suburban front gardens with hedges, flowerbeds and driveways. Deliberate stylization stays valid when justified in the Design Note.
- **Why:** Generic filler enclosures and bare coastlines break immersion immediately; playtesters explicitly asked for species-appropriate habitats, rocky sea islets and real-world detail researched before building.
- **Verify:** Manual review of the Design Note reference list against the top-down preview and in-game shots.
- **Enforcement:** manual

### WC3-MIXED-HABITAT-TILESET: Thematic foreign-tileset ground floors via declared custom mix

- **Rule:** When a thematic sub-area needs ground tiles from another tileset (for example snow inside a summer zoo penguin enclosure, sand on a coast, or lava in a volcanic pit), use a declared custom tileset mix instead of substituting grey rock. Declare every foreign ground tile id as `MIXED_TILE_OK <TILE_ID> :: <reason>` in the Design Note or `war3map.j`, keep the total ground tile count within WC3's 16-tile hard limit, and keep all cliffs strictly within the main tileset's stock cliffs (foreign cliff ids can render black). Undeclared foreign ground tiles remain a `FAIL`.
- **Why:** Strict single-tileset rejection blocked legitimate habitat floors like winter snow inside a summer map and forced ugly rock substitutes, even though the World Editor custom tileset supports up to 16 mixed stock ground tiles.
- **Verify:** Checks: `check_map_loadable`. Rejects undeclared foreign ground tiles, validates declared `MIXED_TILE_OK` ids against stock `terrain.slk`, enforces the 16-tile cap, warns to verify the custom-tileset blend in game, and keeps foreign cliffs as `FAIL`.
- **Enforcement:** automated

### WC3-PHASE-VISIBLE-BOUNDARIES: Visible zone boundaries first; no leaking later-zone hostiles

- **Rule:** Every gate between phased zones must have a visible, thematic boundary first (fence, hedge, wall, cliff, water, closed gate or building line). Pathing blockers may only supplement a visible barrier, never stand alone as an invisible wall across open ground. Later-zone hostiles must not be able to reach, aggro or attack the player's start area at mission start (keep them separated by terrain/distance, paused or hidden until their phase activates). Every terrain elevation change needs a readable visual reason (cliff, ramp, terrace or shore), never an unexplained sunken patch.
- **Why:** A playtest immediately encountered attacking later-zone animals and keeper at mission start, ran into an invisible wall on an open field, and saw the start area inexplicably lowered.
- **Verify:** Checks: `check_opening_review`, `check_base_elevation`, plus manual walk-through of every zone boundary and elevation step in the top-down preview and in game.
- **Enforcement:** partial

### WC3-LEVEL-SEPARATION-AND-REGRESSION-CHECK: Level separation in player view, justified terrain height, regression checklist

- **Rule:** In a level-based map, level separation must hold in the player's view: units belonging to later levels stay hidden/paused and outside camera bounds or fog until their level starts, so no foreign-level unit appears in an earlier area. Start areas must not sit in an unexplained terrain depression; every height change between adjacent playable areas needs a visible reason (cliff, ramp, shore or `START_LOWERED_OK :: reason`). Before redelivering after playtest feedback, add every criticized point to a regression checklist and verify each item is actually fixed in the new build.
- **Why:** In a redelivered level-based map, later-level zoo keepers were visible in the start street from t=0 and the previously criticized lowered start area reappeared unchanged.
- **Verify:** Checks: `check_base_elevation`, `check_opening_review`. `check_base_elevation` warns on unexplained lowered start/base levels (`LOWERED-UNEXPLAINED`). Manual opening review lists every visible unit at t=0 with its assigned level and verifies the prior-feedback regression checklist.
- **Enforcement:** partial

### WC3-DISTINCT-LEVEL-BIOMES: Distinct ground, water, buildings and landmark silhouette per separated level

- **Rule:** In strictly separated level-based singleplayer maps, every level must look unmistakably different and match its story place across ground tiles/textures, water shape and treatment, building/doodad palette, and a recognizable landmark silhouette (for example a coastal harbour with piers and a lighthouse tower versus a suburban street versus a dense woodland). Never build sequential levels as near-identical brown discs or uniform rock/forest pads. A passing static gate never proves place readability: review the whole-map top-down render and each level's camera framing before delivery.
- **Why:** A whole-map screenshot of a level-based map showed uniform brown discs and look-alike rock/forest levels where neither the intended harbor nor the lighthouse landmark was readable, even though static gates passed.
- **Verify:** Manual review of the whole-map top-down preview and one camera-angle screenshot per separated level, verifying distinct ground/water/building palettes and each level's defining landmark silhouette without relying on labels.
- **Enforcement:** manual
