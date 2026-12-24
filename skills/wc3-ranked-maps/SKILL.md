---
name: wc3-ranked-maps
description: Use when building or checking Warcraft III ranked/melee maps with WarSkillForge - reference pool, symmetry, expansions, creep camps, trees, borders, diversity dice, ranked checks and delivery.
---
# Warcraft III ranked maps

Guide: `docs/wc3-ranked-maps.md`. Generators: `tools/ranked/wc3/`. Check: `python3 tools/wc3/check_ranked_wc3.py MAP.w3x`. Gate: `python3 tools/deliver.py MAP --ranked`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Principles
- Model the map on the current ladder pool: measure it (data in `data/reference_metrics/`), do not guess.
- Symmetry within tolerance; fair expansions; gold mines with their back to a blocker and minimum distances.
- Camps: distance from bases, drops and behaviour real in the script; guards close to what they guard; neutral buildings guarded and not overused.
- Terrain variety and organic borders with trees inside, no large empty areas, wide enough main routes (not only narrow paths), every tree harvestable, buildings in standard facing.
- Use the diversity dice (`tools/ranked/wc3/dice.py`) so maps do not repeat each other's signature.
- Ranked rules never leak into campaign missions or the other way round unless a guide says so.
