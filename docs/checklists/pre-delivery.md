# Pre-delivery checklist

Tick every line before you hand a map over. The gate checks some lines itself; the rest is your judgement.

- [ ] `python3 tools/deliver.py output/<map>.w3x` ends with 0 problems. Deliver only the ZIP it writes, and never edit a check to pass.
- [ ] `python3 tools/check_rule_traceability.py` passes (the gate runs it too).
- [ ] I played the opening in my head from the opening review: nothing is done before the first fight, nobody stands
      idle, the start is not dark.
- [ ] I tested every instance of every scripted mechanic, every difficulty, and every choice branch, statically or in
      simulation, and I wrote down which.
- [ ] Every voice line plays real speech (the voice-audio check passed) and no line is cut off by a cinematic.
- [ ] Quests finish before cinematics, never during one; quest text reveals no reward and no boss mechanic.
- [ ] I looked at the top-down preview: no square patches, no straight shorelines, no empty quarter, no repeated
      doodad clusters, edges look like landscape.
- [ ] The map opens in the World Editor with everything visible.
- [ ] `Self_Review_<map>.md` answers every question with concrete names, places and times of this map, and admits no shortcut.
- [ ] My report says honestly what was not tested in game.
- [ ] Design-coherence checks pass: hero name/archetype, ability target flags vs tooltips, script caps/lifetimes vs tooltips, effect cleanup, item drop usefulness/variety, enemy answers, co-located placements, altar vs hero defeat, named target identity, unexplained gates/dead pauses, and non-obvious interaction signals.
- [ ] Self-Review Q9-Q12 are answered from the player's perspective with concrete in-game places, dialogue lines, quest texts, and the first 60 s after each phase transition.
- [ ] If the map has new or changed units, heroes or abilities (campaign or multiplayer custom map), the delivery includes the unit/ability test map built with `tools/wc3/race_testmap/gen_testmap.py`, not only the mission trigger test (issue #13).
- [ ] `check_obj_base_ids` passed (every custom/modified object `orig` id exists in stock WC3 data; no level-0 broken abilities).
- [ ] When building unit/ability test maps, `--hints` was passed to `gen_testmap.py` and the printed `PLANNED TESTS` mode/order/metrics table was reviewed (WC3-TESTMAP-HINTS-AND-STAGE-DRIVE).
- [ ] Level-based maps verified: no later-level units visible at t=0, no unexplained lowered start area, iconic intros are real cinematics (not stubs), and every prior playtest criticism has a regression-checklist line verified fixed (WC3-LEVEL-SEPARATION-AND-REGRESSION-CHECK, WC3-LEVEL-INTRO-REAL-CINEMATIC, WC3-PHASE-VISIBLE-BOUNDARIES).
- [ ] On level-based maps, I visually checked the whole-map top-down render and each level's view for distinct ground/water/buildings/landmarks (static gates alone do not prove place readability) (WC3-DISTINCT-LEVEL-BIOMES), and `check_quest_stage_drive` passed with a `.ttdrive.j` covering every level to victory (WC3-LEVEL-CHAIN-STAGE-DRIVE).
