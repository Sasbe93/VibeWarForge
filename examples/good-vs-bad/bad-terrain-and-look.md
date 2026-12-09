# Bad examples: terrain, decoration and look (Warcraft III)

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any case. Accidentally reusing a few general ideas is fine.

Real failure cases, written as bad pattern, why it is bad, correct pattern and the check that catches it. Use them to
learn the principle. **Do not copy** layout, terrain, story, names, numbers or triggers from any case; accidentally
reusing a few general ideas is fine. Own text only: no Blizzard data, no maps.

### BAD-WC3-FLAT-FLOOR: An underground map with one flat floor
- **Bad pattern:** A cave chapter planned a raised "charnel hall" as height level 3, but the built camp sat on level 2 and
  91 % of the playable interior was that one layer. The design note excused the missing hills with "stone cellar floors".
- **Why it is bad:** The player sees a flat plain with decoration. A level counts in a metric from 2 % of the area, so tiny
  pockets passed while the map was still flat.
- **Correct pattern:** Measure the share of each cliff level and the level under the player start against the design note.
  Underground maps still get raised ledges, stairs and sunken pits. Never add an unused level only to lift a number.
- **Caught by:** `terrain_variety`, `quality_metrics`
- **Rules:** `WC3-ROLLING-HILLS`

### BAD-WC3-REPEATED-CLUSTERS: The same doodad cluster in every chapter
- **Bad pattern:** The same gallows-lantern-tombstone cluster appeared in every chapter, rock dots were sprinkled over open
  ground, and a later chapter reused the first chapter's scene cells and prop list.
- **Why it is bad:** Missions look identical even with different terrain; scattered single rocks read as noise.
- **Correct pattern:** Give each chapter its own scene list and place; group props naturally along cliffs, roads and edges
  with varied types, sizes and density. Never copy a previous mission's decoration or a build script's scene block.
- **Caught by:** `check_doodad_cluster_repeat`, `check_doodad_lines`
- **Rules:** `WC3-VARIED-DOODAD-CLUSTERS`, `WC3-OWN-VISUAL-IDENTITY`

### BAD-WC3-BLOCKY-TERRAIN: Square patches and right-angled shores that passed the rectangle check
- **Bad pattern:** Square ground-texture patches, white (missing) tiles in the grass, right-angled shorelines and a bridge that
  ended in a slope and a step. The automated rectangle check passed, the preview still showed blocks.
- **Why it is bad:** A check measures one pattern; the player sees the whole picture.
- **Correct pattern:** Use only textures of the tileset, irregular organic water edges, and look at the top-down preview and
  close-ups before delivery. If you find a new look fault, add a check with a known-bad fixture.
- **Caught by:** `check_water_shape`, `check_terrain_tiles`, `check_bridge_axis`
- **Rules:** `WC3-ORGANIC-WATER`, `WC3-VALID-GROUND-TEXTURES`, `GEN-STRAY-TILES`

### BAD-WC3-TREE-WALL-BORDERS: A corridor boxed by trees
- **Bad pattern:** Every border and choke was a tree wall, the playable edge was a solid tree band and a flat ring lay outside
  the playable area; every route was a narrow road between trees.
- **Why it is bad:** The map reads as a corridor, not a place; edges look like walls.
- **Correct pattern:** Vary borders: cliffs, water, ruins, mountains, tree islands; vary path widths with open ground and
  deliberate narrow chokes; let the landscape continue past the playable edge.
- **Caught by:** `check_boundary`, `edge_terrain`, `path_width_variety`, `check_campaign_reference`
- **Rules:** `WC3-EDGES-CONTINUE-LANDSCAPE`, `WC3-VARIED-PATH-WIDTHS`, `WC3-USE-MULTIPLAYER-LESSONS`

### BAD-WC3-PLATEAU-CHOKE-EVERY-TIME: The enemy base is always a plateau with one narrow passage
- **Bad pattern:** In four of five built chapters the enemy hall stood on raised ground behind one ramp.
- **Why it is bad:** It is occasionally fine; every time it becomes a template and "looks not good". A WARN does not make it a pass.
- **Correct pattern:** Vary base surroundings per mission: flat, ringed by cliffs, split by water, approached from several
  sides. Read repeated warnings across the campaign as a design fault.
- **Caught by:** `check_base_elevation`
- **Rules:** `GEN-VARIED-BASE-ELEVATION`

### BAD-WC3-PROPS-DO-NOT-FIT: Props that do not belong
- **Bad pattern:** Ice skulls on green grass, a bobbing boat on land, hay and troughs in an open field beside a market, heads on
  pikes decorating a good-aligned dwarf or human base, floating fires on bare ground.
- **Why it is bad:** Decoration must fit tileset, ground, faction and a scene with a purpose.
- **Correct pattern:** Props live in a scene with a reason (farm props only in a farm scene, fire only with a source); gruesome
  props belong to brutal factions; check tileset and ground fit.
- **Caught by:** `doodad_tileset_fit`, `doodad_terrain_fit`, `scene_purpose`, `camp_props_fit`
- **Rules:** `WC3-DOODADS-FIT-TILESET-AND-GROUND`, `WC3-PROPS-FIT-SCENE`, `WC3-FIRE-HAS-A-SOURCE`

### BAD-WC3-DOODADS-LIE: Solid-looking doodads units walk through, and trees nobody can chop
- **Bad pattern:** Units walked through large ice spires; only the first tree row was harvestable; the nearest harvestable
  tree stood about 2000 units from the player hall although the design note said "wood all around"; most trees sat on
  cliff-bound groves.
- **Why it is bad:** The player trusts what he sees. A doodad share is not lumber supply.
- **Correct pattern:** Solid-looking doodads block pathing; count reachable choppable trees near the base on foot.
- **Caught by:** `solid_doodad_pathing`, `check_doodad_pathing`
- **Rules:** `WC3-SOLID-DOODADS-BLOCK`, `WC3-TREES-HARVESTABLE`, `WC3-PLENTY-OF-TREES-NEAR-BASE`
