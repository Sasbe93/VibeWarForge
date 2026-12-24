---
name: wc3-campaign-maps
description: Use when planning, building, fixing or delivering Warcraft III (The Frozen Throne) campaign missions (.w3x) or campaigns (.w3n) with WarSkillForge - campaign outline, chapter choice, design note, rule levels, heroes and tech per chapter, objectives and paths, cinematics, delivery gate.
---
# Warcraft III campaign maps

Entry point and mandatory order: `AGENTS.md` ("Mandatory" and "Campaign mission"). This skill only orients you.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Do this, in order
1. Read `docs/lessons.md`, `docs/wc3-mission-rules.md`, `docs/quality-bar.md`, `docs/rules/` (index: `docs/rules/traceability.md`), `docs/checklists/pre-build.md`.
2. Campaign outline first (`docs/campaign-design-catalog.md`: gameplay patterns and story patterns, two separate lists), pick the chapter, then the design note from `templates/Design_Note_template.md`. Decisions: `docs/decision-logic.md`.
3. Guides: `docs/wc3-campaign-design.md` (rule levels, heroes, tech, objectives, paths, duration), `docs/wc3-map-design.md`, `docs/wc3-storytelling-cinematics.md`, `docs/wc3-world-editor-technical.md`.
4. Trace every objective path against the planned duration (`TARGET_DURATION:`, `OBJECTIVE_PATHS:`), block or justify shortcuts, give pressure two independent sources, restrict tech per chapter (`TECH_LEVEL:`).
5. Build with `tools/wc3/mission/wc3mission.py`; voice every story line (`docs/voice-delivery-markup.md`); campaign AI from `tools/lib/wc3/campaign_ai.py`.
6. Trigger test and AI observation test (`docs/mission-trigger-test.md`), `bash tools/wc3/run_all_checks.sh MAP`, opening review, self-review.
7. `python3 tools/deliver.py output/<map>.w3x`; deliver only its ZIP. Campaigns: gate every chapter, then `check_campaign_button_unlock.py` on the `.w3n`.

## Rules that decide most reviews
- Four rule levels: fixed rules > mission design > campaign rules > classic standards (`GEN-RULE-LEVELS`).
- Things that exist in the world are pre-placed; only arrivals spawn, from a visible origin (`docs/rules/`).
- Enemy is clearly stronger and owns more than one base or outpost; the first fight comes before the main objective can finish.
- Rewards come from a visible in-world source (`REWARD_WHY:`); required objectives must feel required (`REQUIRED_WHY`).
- A new rule applies to future maps; never rebuild a delivered map unless asked (`docs/decision-logic.md`, section 6).

## Tools and checks
`tools/wc3/run_all_checks.sh`, `tools/wc3/check_objective_paths.py`, `check_objective_shortcuts.py`, `check_opening_review.py`, `quality_metrics.py`, `tools/deliver.py`. Full list: `docs/tools-overview.md`.

## Proof level
Static checks and simulations are predictions. Say what was not tested in the game.
