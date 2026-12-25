---
name: wc3-world-editor
description: Use for technical Warcraft III World Editor work with WarSkillForge - w3x/w3n/MPQ files, JASS, object data, icons, command buttons, tooltips, import-free packaging, validators, automatic test maps and engine pitfalls.
---
# Warcraft III World Editor technical work

Guides: `docs/wc3-world-editor-technical.md`, `docs/wc3-checker-conventions.md`, `docs/wc3-stock-data.md`, `docs/mission-trigger-test.md`, `docs/race-test-harness.md`. Rules: `docs/rules/wc3-editor-and-delivery.md`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Principles
- Verify ids (tiles, cliffs, doodads, units, abilities) against Blizzard data or stock SLKs, never from memory, and never let a check's allow-list come from your own generator.
- Maps must open in the World Editor and load in the game; `check_map_loadable.py` runs in the gate. Never commit Blizzard files or generated maps.
- JASS: no engine feature you have not verified (`common.j`, `common.ai`); pjass must pass. Without a `war3map.wtg` the script is misread by checkers; pass the generated trigger data.
- Icons and tooltips: no green (missing) icons, disabled and autocast variants exist, hotkeys are not duplicated in tooltips, strings follow stock style.
- Fragile engine features (custom movies, Reforged-only APIs): check current bug reports first and ship a fallback.
- Test maps: the player only watches, units stay vulnerable and targetable, and the setup must not change what is measured.
- Custom models: before importing custom models, tell the user the map size limit of the target version, the estimated size per model and how many fit; track the map size with `tools/wc3/check_size_budget.py` (`WC3-MODEL-SIZE-BUDGET`, `docs/wc3-custom-model-size-budget.md`).
- If a required tool or data set is missing, stop and say what to install (`DEPENDENCIES.md`, `external/README.md`).

## Tools
`tools/lib/wc3/` (MPQ, strings, object data, JASS generator), `tools/wc3/check_*.py`, `run_all_checks.sh`, `tools/wc3/mission_testmap/gen_trigger_test.py`, `tools/wc3/race_testmap/gen_testmap.py`. Full list: `docs/tools-overview.md`.
