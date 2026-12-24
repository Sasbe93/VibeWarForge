---
name: wc3-modified-content
description: Use when changing EXISTING Warcraft III objects (stock or custom units, buildings, heroes, abilities, upgrades) with WarSkillForge - identity preservation, before/after diff, re-review, balance comparison, affected missions and regression test.
---
# Modifying existing Warcraft III content

Guide: `docs/wc3-modifying-units.md`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Steps
1. Scope and permission: change only what was asked; list the objects touched.
2. Preserve identity: role, look, voice and tier stay recognisable; say what changes and why.
3. Write a before/after diff of every changed field.
4. Re-run the ability review for every changed ability.
5. Keep consistency across the tech tree, tooltips, upgrades and icons.
6. Compare balance against the stock or previous version.
7. List the missions and maps that use the object; they are affected.
8. Regression test with the race test map or the mission trigger test.
