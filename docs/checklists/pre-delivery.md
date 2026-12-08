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
