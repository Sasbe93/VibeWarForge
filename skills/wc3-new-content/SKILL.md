---
name: wc3-new-content
description: Use when designing or building individual NEW Warcraft III custom units, buildings or heroes with WarSkillForge (for a mission or for an existing race, not a whole race) - role fit, ability review, model and voice, hero rules, checks and test map.
---
# New Warcraft III units, buildings and heroes

Guide: `docs/wc3-new-units.md`. Rules: `docs/rules/wc3-heroes-abilities-and-units.md`. Review sheet: `tools/wc3/ability_review/CHECKLIST.md`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Order of work
1. Role fit: what gap does the new object fill in its race or mission? Tech tree placement.
2. Ability review with the checklist: purpose fit (damage, autocast, cooldown, targeting), mana check, no duplicate buttons, no hidden-helper leaks.
3. Model and voice: new models mean imported models; a voice soundset of the same race or creep family; visually distinct from siblings; heroes follow the hero rules (glow, voice, revive, training). Before adding imported models, tell the user the map size limits and budget (`WC3-MODEL-SIZE-BUDGET`, `docs/wc3-custom-model-size-budget.md`).
4. Tooltips and icons in stock style; no green icons.
5. Ask the user how new content gets tested before building (README "Ask the user how new content gets tested").
6. Test map via `tools/wc3/race_testmap/gen_testmap.py` (`docs/race-test-harness.md`), then the mission checks.

Abilities that a unit gains must be introduced; a unit never suddenly has abilities the player has not been told about (`check_ability_novelty.py`).
