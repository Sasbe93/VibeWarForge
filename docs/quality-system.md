# Quality system

How WarSkillForge keeps agent-built Warcraft III maps at the owner's quality bar. Every point names the file that enforces it.
If a point says "manual", nothing checks it: answer it in the design note and the self-review.

1. **One entry point.** `AGENTS.md` at the repository root is the mandatory workflow. `CLAUDE.md`, `GEMINI.md`,
   `.cursor/rules/` and `.github/copilot-instructions.md` only point to it. Before building, read `docs/quality-bar.md`,
   `docs/rules/` and `docs/checklists/pre-build.md`; before delivering, work through `docs/checklists/pre-delivery.md`.
   `tools/selftest_agent_setup.py` keeps the pointers and named paths valid.
2. **Failing exit codes, one delivery path.** `tools/wc3/run_all_checks.sh` exits non-zero on any FAIL or crash. `tools/deliver.py` is
   the only way to deliver: it runs every check and packs the ZIP only when nothing fails.
   `tools/selftest_agent_setup.py` proves the runner fails and the gate refuses.
3. **Examples are structure only.** one example mission (tools/wc3/mission/example_mission.py); the gate refuses it as a delivery, and it does not pass every check, so it shows the pipeline only (gap: a second, different example is still missing).
4. **Every rule is traced.** Every rule in `docs/rules/*.md` has an enforcement (`automated`, `partial`, `manual`).
   `tools/check_rule_traceability.py` fails when an automated or partial rule names no check, names a check that does
   not exist or that the gate never runs, or when `docs/rules/traceability.md` is stale. The gate runs it.
5. **Anti-gaming.** tools/wc3/check_check_gaming.py (copied or padded waves, dummy trigger actions, exception comments without a reason, wave functions nothing calls) and the gate's exception-reason step; `tools/lib/voice_audio.py` (silent, tone-only, stub or reused voice files);
   `tools/lib/self_review.py` (admitted shortcuts and content added to reach a metric); the provenance record
   (`tools/provenance.py verify`) refuses maps with no logged prompt, no recorded build or unrecorded human edits.
   Fixtures: `tools/selftest_quality_system.py`, `tools/selftest_self_review.py`, `tools/selftest_provenance.py`.
6. **Briefing, voice, terrain and difficulty are required.** Dialogue, voice and briefing checks, the voice-audio check,
   terrain and cliff checks, and the difficulty checks run in the gate; see the Checks column of
   `docs/rules/traceability.md`.
7. **High-level API and one-command builds.** tools/wc3/mission/wc3mission.py (Mission class) and tools/lib/wc3/; every example builds with one command.
8. **Design brief.** The design note (`templates/Design_Note_template.md`) needs TARGET_DURATION, POWER_BUDGET,
   FIRST_CONTACT and VARIETY. `tools/lib/design_brief.py` (gate step `design_brief`) refuses missing, placeholder or thin
   lines, and refuses a first contact at or after the earliest objective completion.
9. **Self-review.** `Self_Review_<map>.md` from `templates/Self_Review_template.md`. The gate refuses it when it is
   missing, generic, copied, or admits a shortcut or metric padding.
10. **Provenance.** Every map carries a provenance record (`docs/provenance.md`): prompts, tool version, agent, model
    and human edits. Unknown values are written as "unknown", never guessed.
11. **Skills, decision logic, workflows, examples.** `skills/` (task skills), `docs/decision-logic.md`, `docs/workflows.md`,
    `docs/tools-overview.md` and `examples/good-vs-bad/` make the setup exportable. `tools/selftest_examples.py` checks them and
    re-runs the current gate checks over every good example; a good example that fails moves to the bad examples with a reason.
    Examples are for learning, never for copying.

What the system cannot do: judge how a map looks or plays. The owner plays every map locally and opens it in the
World Editor. Report what was only checked statically.
