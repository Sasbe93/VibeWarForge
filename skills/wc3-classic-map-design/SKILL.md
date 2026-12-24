---
name: wc3-classic-map-design
description: Use when designing the layout and flow of a Warcraft III map or mission with WarSkillForge - terrain and height levels, bases, gold mines and expansions, creep camps, doodads and scenes, paths and chokepoints, pacing, difficulty, quests and cinematics (general, campaign, multiplayer and fun maps).
---
# Warcraft III classic map design

Guide: `docs/wc3-map-design.md` (general, campaign, multiplayer, fun maps). Rules: `docs/rules/wc3-terrain-and-doodads.md`, `wc3-bases-and-resources.md`, `wc3-enemies-ai-and-difficulty.md`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Principles
- Organic terrain: several cliff levels with visible ramps, varied edges, landmarks, no tile squares, no straight shorelines, no large empty areas.
- Every reachable region has a reason to go there (camp, scene, objective, secret). Items come from creep drops, crates or rewards, not from open ground.
- Doodads have a purpose and a mix: vary types, sizes, density and grouping; never repeat a cluster or copy a previous mission's decoration. Trees are harvestable and reachable near the base.
- Bases and mines: the main has a free build area, mines have their back to a blocker, minimum mine distances hold, enemy bases are not always raised with one choke.
- Creeps: camps have real behaviour in the script, face outward and stand at sensible distances.
- Pacing: first contact early, pressure from two sources, difficulty matched to the chapter position.

## Check yourself
Preview top-down (no square patches, no repeated clusters), then `bash tools/wc3/run_all_checks.sh MAP` (terrain, doodad, edge, creep and path checks). Rule IDs and the checks that enforce them: `docs/rules/traceability.md`. Worked failure cases: `examples/good-vs-bad/`.
