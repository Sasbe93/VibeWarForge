---
name: wc3-quality-gate
description: Use before delivering any Warcraft III map built with WarSkillForge - self-review, opening review, delivery gate, rule traceability, provenance record and the honest report.
---
# Quality gate and delivery

Files: `docs/quality-system.md`, `docs/quality-bar.md`, `docs/checklists/pre-build.md`, `docs/checklists/pre-delivery.md`, `docs/review-prompt.md`, `docs/provenance.md`.

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any example mission, note or case (good or bad). Take only the principle. Accidentally reusing a few general ideas is fine.

## Do this
1. Log every prompt that changes a map (`tools/provenance.py add-prompt`); write "unknown" for what you do not know.
2. `bash tools/wc3/run_all_checks.sh MAP` and `python3 tools/wc3/check_opening_review.py MAP --timeline`; read the opening as the player.
3. Fill `templates/Self_Review_template.md` with concrete names, places and times of this map; no shortcut admissions, no padding.
4. `python3 tools/deliver.py output/<map>.w3x`. Deliver only the ZIP. A FAIL blocks delivery; never edit a check to pass, never call a FAIL "known".
5. Optional: independent review with `docs/review-prompt.md`.
6. Report honestly: static, simulated or seen in game.
