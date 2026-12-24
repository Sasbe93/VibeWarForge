---
name: wc3-classic-races
description: Use when designing a complete new classic-style (Warcraft III-like) custom race with WarSkillForge - mission-independent full tech tree, concept, roster, casters, model and voice per unit, heroes, test harness.
---
# Classic custom races for Warcraft III

Guides: `docs/wc3-custom-races.md`, `docs/custom-race-techtree.md`, `docs/race-test-harness.md`. Data: `data/wc3/tech/` (stock tech trees as reference).

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Order of work
1. Concept first: identity, playstyle, what it is not.
2. Tech tree skeleton, tier gating, roster, upgrades; a race is mission-independent (a chapter restricts it with `TECH_LEVEL:`).
3. Every custom unit: model, voice, ability review (`tools/wc3/ability_review/`).
4. Race principles: visually distinct units, no transports unless designed, hero glow and speakers.
5. Data format and checks (`check_custom_race_design.py`, `check_custom_race_inheritance.py`, `race_fairness.py`).
6. Automated test map (`tools/wc3/race_testmap/`): the player only watches, every ability gets a challenge first.
