# AGENTS.md - start here

**Asked to set up WarSkillForge?** If the user asks you to set up or install this repository (or this is your first session with it), first follow every step in [`START_PROMPT.md`](START_PROMPT.md), section "Full setup instructions", in order, and report back when done. The setup asks for the installation mode (complete or specific) and records the choices in `feedback/forge-install.json` (`docs/install-options.md`); respect them.

You are an AI agent (Cursor, Claude Code, Codex, Copilot, Gemini, ...) using WarSkillForge to build Warcraft III: The
Frozen Throne content. For a short copy-paste setup prompt for a new agent (it points to the full setup steps in the same file), see [`START_PROMPT.md`](START_PROMPT.md). This file is the single entry point; `CLAUDE.md`, `GEMINI.md`,
`.cursor/rules/warskillforge.mdc` and `.github/copilot-instructions.md` only point here. Open the **repository root**
as your workspace (agents read this file from the workspace root), and run every tool from the repository root.

## Forge info command
When the user writes `#warskillforgeinfo`, answer with the capability overview (✅ mature / 🟡 basics only / ⏳ planned) in [`docs/forge-info.md`](docs/forge-info.md). Show only the installed parts and options recorded in `feedback/forge-install.json` (all, if the file is missing).

## Mandatory for every map, mission or campaign
0. **Check for forge updates:** skip this step if `feedback/forge-install.json` has `"auto_updates": false`. Otherwise, at the start of every session and before each new map, mission or campaign task, run
   `git pull --ff-only` (or `git fetch` and fast-forward) in the repository root. If anything changed, read the new
   `CHANGELOG.md` entries and re-read any changed rules or docs before continuing; re-run setup/preflight if
   `DEPENDENCIES.md` changed. Never discard local user work — if uncommitted or local changes block the pull, stop and
   tell the user.
1. **Read before you build:** this file, `docs/lessons.md` (how agents got maps wrong before), `docs/wc3-mission-rules.md`
   (rule index: which rules a check enforces and which are judgement), `docs/quality-bar.md`
   (what delivery quality means and what the tools cannot judge), `docs/rules/` (every rule with why and how to verify; table: `docs/rules/traceability.md`), `docs/checklists/pre-build.md` and, before delivery, `docs/checklists/pre-delivery.md`; `docs/quality-system.md` explains the gate, then the guides for your task below.
2. **Plan before you build:** campaign outline, then a design note from `templates/Design_Note_template.md` next to
   the map (`Design_Note_<map>.md`), with every line the template marks as required. The design note is part of
   the delivery.
3. **Build with the repository's builders** (`tools/wc3/mission/wc3mission.py` + `tools/lib/wc3/`). The example shows
   the pipeline only; your mission needs its own terrain, scenes, enemies, story and code, as rich as the plan
   (`docs/quality-bar.md`).
4. **Gate** (needs the self-review of step 6): `python3 tools/deliver.py output/<map>.w3x` runs every check, the design-note completeness test and the
   quality metrics, and packs `output/delivery/<map>_delivery.zip` only when all pass. **Deliver only
   that ZIP.** If the gate refuses, fix the map and run it again. Never deliver around the gate, never call a FAIL
   "known" or "existing", never edit a check to make your map pass.
5. **Play the opening:** `python3 tools/wc3/check_opening_review.py output/<map>.w3x --timeline` lists what happens in
   the first minutes (timed triggers, enemies near the start, quests already done). Read it as the player would and
   fix what a player would notice in the first five minutes. `tools/deliver.py` runs it and packs `OPENING_REVIEW.txt`.
6. **Self-review:** fill `templates/Self_Review_template.md` as `Self_Review_<map>.md` next to the map: what the player
   sees at second 0, the cheapest path to every objective with every ability the player has, what happens after
   victory and defeat, every difficulty, each scripted mechanic per instance, softlocks, exceptions, what was not
   tested in game. Concrete names, places and times of this map; `tools/deliver.py` refuses a missing, unanswered,
   placeholder, generic or copied self-review.
7. **Independent review (recommended):** let a fresh agent that has not seen your work review the map with
   `docs/review-prompt.md` (checks, simulation and a manual player-view analysis; ranked faults, gaming signs, tool
   gaps). Fix what it finds before delivery.
8. **Report honestly:** say what was tested only statically or in simulation and what was not tested in-game.
9. **Feedback goes into the repository** (see "Feedback" below), not only into your own memory.
10. **Provenance record (`docs/provenance.md`):** before you build, log every user prompt that changes a map or
   campaign: `python3 tools/provenance.py add-prompt --map <map> --agent "<Cursor|Grok Bot|Claude Code|Codex|Dots|other:NAME>"
   --agent-version <v> --model <model> --model-version <v> --text-file <prompt.txt>` (`--redact` when a prompt holds
   personal data). Before changing a map the user may have edited in an editor, run
   `python3 tools/provenance.py check <map> --record` and tell the user that a rebuild replaces their editor changes
   (a backup is kept next to the map). Maps not written by `write_mpq` get `python3 tools/provenance.py stamp <map>`.
   Never switch the record off (`VIBEFORGE_PROVENANCE=0`) for a delivered map. The record must be honest: write
   "unknown" for anything you do not know, never a guess.

## Idea feasibility briefing (every area)
Whenever the user proposes an idea or approach (for example "make the unit portrait from my video", "use a video as background", or any asset, terrain, trigger, model, sound, UI, campaign or tooling idea), **before building** tell the user plainly what the target game and its editor can and cannot do for it: hard limits, what works, what works only partly and with which trade-offs, and realistic alternatives. Then let the user choose. Rule and known-limits pointers: `GEN-IDEA-FEASIBILITY-BRIEFING` in `docs/rules/general.md`.

## Research before building an unfamiliar aspect
Before working in an area the agent has not done before (for example portrait cameras and frame aspect, sound/voice data wiring, a new file format, a funmap genre), first research how it is done correctly (stock game files and data, editor and format docs, community references, concrete values), design an own measurable comparison against the reference, and write the findings down as rules and checks before or while building; only then build, and state what is still untested. Rule: `GEN-RESEARCH-BEFORE-BUILDING` in `docs/rules/general.md`.

## Skills, decisions, workflows, examples
- **Skills** (`skills/`, index `skills/README.md`): wc3-campaign-maps, wc3-classic-map-design, wc3-world-editor, wc3-new-content, wc3-modified-content, wc3-classic-races, wc3-ranked-maps, wc3-quality-gate, wc3-feedback-and-learning. Each `SKILL.md` says when to use it and points to the guides, rules and checks. They orient you; this file stays authoritative.
- **Decision logic** (`docs/decision-logic.md`): which rule wins, ask or proceed, chapter choice, difficulty and power budget, layout choices, rebuild vs fix the library, when a FAIL blocks, what counts as proof.
- **Workflows** (`docs/workflows.md`): new campaign or mission, fixing a bug, learning mode, ranked map, the test-map loop with the user's replays and logs.
- **Tools** (`docs/tools-overview.md`, generated; `tools/README.md`) and the **knowledge base index** (`docs/README.md`).
- **Examples** (`examples/good-vs-bad/`): real failure cases with the correct pattern and the check that catches each, plus the good examples.
  **Examples are for learning, never for copying.** Never copy layout, terrain, story, names, numbers or triggers from any example
  or case, good or bad; take the principle only. Accidentally reusing a few general ideas is fine. Good examples must stay good:
  when one is found to be bad (user feedback or a new check fails on it), move it to the bad examples with the reason and replace
  it with a better one. After every new rule or check run `python3 tools/selftest_examples.py`; it re-checks every good example
  against the current checks.

## Never
- Never touch the user's PC or game without explicit permission. Before building content with new or changed units,
  heroes, buildings or abilities, ask how it gets tested (README "Ask the user how new content gets tested").
- Never deliver with a FAIL, and never hide one: say what failed, what was not tested in-game, and why.
- Never silently downgrade: if a required tool or data set is missing (stock SLK data, JASS headers, pjass, ffmpeg,
  the Kokoro voice model), install it yourself (`DEPENDENCIES.md`, `external/README.md`, `python3 tools/wc3/fetch_external.py`), and ask the user only if something is truly impossible without them (for example a login or a file with no public source). A fresh
  clone has none of them; without the stock data about a third of the checks crash, and `tools/deliver.py` stops
  first. No flat placeholder terrain, no text-only missions as a fallback.
- Never deliver an existing map as your result: not an old test map, not an example, not a map someone else made.
  Build the mission with the repository's builders; `tools/deliver.py` refuses test titles ("Chapter Test", "Main
  Run", "Trigger Test"), the author "ModSkillForge", the unchanged example and maps without a build in the provenance
  record. If you were given a wrong or old file, say so instead of passing it on.
- Never game a check: no empty terrain zones or unused cliff levels to raise a metric, no exception line with a
  placeholder reason, no dead triggers or copied waves to raise a count, no renamed function to hide a pattern. A
  check measures what the player experiences; satisfy that, not the number.
- Never commit Blizzard game files (extracted assets, stock data) or generated maps (`output/` is git-ignored).

## Campaign mission (fixed workflow, in this order)
1. **Read** `docs/wc3-campaign-design.md`, `docs/wc3-map-design.md`, `docs/wc3-storytelling-cinematics.md` and
   `docs/wc3-world-editor-technical.md`; new units or races also `docs/wc3-new-units.md` / `docs/wc3-custom-races.md`.
2. **Campaign outline first**, then the **design note** from the template (worked example:
   `templates/Design_Note_example_wc3_mission.md`): story, `## Characters` with `VOICE_GENDER:`, `TARGET_DURATION:`,
   `OBJECTIVE_PATHS:` for every objective, `REQUIRED_WHY`, `REWARD_WHY:`, `ROSTER` lines for enemy unit types,
   `ABILITY_USE` for every player ability, `SCENE` lines for every decorated spot, `PHASES:` (at least three phase
   types), `SHALLOW_WATER:`, `TECH_LEVEL:`, and a `## Design Review` (pacing, rewards, fairness, abilities, fun,
   verdict).
3. **Paths, shortcuts, pressure, tech:** trace hero and army paths on the walkable grid, count creep camps and attack
   waves against each objective's budget (`docs/wc3-campaign-design.md`). Check what the player's heroes, units, items
   and abilities allow against each objective (`OBJECTIVE_SHORTCUTS:` / `SHORTCUT_OK:`), give attacks at least two
   independent sources (`PRESSURE_SINGLE_OK:` only by design), and restrict the tech tree to the chapter
   (`TECH_LEVEL:`).
4. **Build your own mission script** on `tools/wc3/mission/wc3mission.py` (`Mission`, scenes, cinematics, campaign AI
   from `tools/lib/wc3/campaign_ai.py`, voice via `tools/wc3/voice_tts.py`). `tools/wc3/mission/example_mission.py`
   is a pipeline skeleton that fails many mission checks on purpose; never deliver anything close to it. Organic
   terrain with at least three cliff levels and several ramps, every quarter dressed with a story scene, multi-phase
   flow, dynamic intro cinematic, voiced dialogue, campaign AI that attacks from mission start.
5. **Trigger test:** `python3 tools/wc3/mission_testmap/gen_trigger_test.py MAP.w3x` (`docs/mission-trigger-test.md`);
   **Custom units, heroes or abilities (any map form, also multiplayer custom maps):** also build and deliver the unit/ability test map `tools/wc3/race_testmap/gen_testmap.py` (`docs/race-test-harness.md`). The trigger test never casts custom abilities and does not replace it.
   AI observation test for attacking AI (`tools/wc3/ai_observation_test.py`).
6. **Checks:** `bash tools/wc3/run_all_checks.sh MAP.w3x` exits 0 only with 0 FAIL and prints a summary of every
   failing check (it includes ability_softlock, objective_semantics and opening_review); `python3 tools/wc3/quality_metrics.py MAP.w3x` compares the map with the reference band.
7. **Gate and deliver:** `python3 tools/deliver.py output/<map>.w3x`; deliver only its ZIP. Campaigns (`.w3n`): gate
   every chapter map, then run `check_campaign_button_unlock.py` on the `.w3n`.
New units/races: `docs/wc3-new-units.md`, `docs/wc3-custom-races.md`, test map via
`tools/wc3/race_testmap/gen_testmap.py` (`docs/race-test-harness.md`).

## Ranked / melee maps
`docs/wc3-ranked-maps.md`, examples in `tools/ranked/wc3/`, check `python3 tools/wc3/check_ranked_wc3.py MAP.w3x`.
Gate: `python3 tools/deliver.py MAP --ranked`.

## Feedback (keep the quality in the repository)
The rules in this repository exist because a human playtester rejected earlier maps. Quality only carries over to the
next agent if it is written down here. When the user gives design or playtest feedback, in the same turn and
without being asked:
1. Game rule -> the fitting guide (`docs/wc3-*.md`, catalogue).
2. Working mistake (how the agent worked) -> `docs/lessons.md`.
3. Measurable property -> a check (with a known-bad and a known-good fixture) wired into `run_all_checks.sh`, and a design-note
   line in `templates/Design_Note_template.md` if the check reads one.
4. If an example mission breaks the new rule, fix the example too: examples get copied.
5. Re-check the good examples (`python3 tools/selftest_examples.py`): a good example that the new rule or check fails moves to the bad examples with the reason and is replaced.
6. Run `python3 tools/selftest_agent_setup.py` and the selftests; commit in English.
Keep `AGENTS.md` the only full instruction file; pointer files stay pointers.

## Error feedback loop (mandatory when an error occurred)
Whenever any check failed or the player reported an error (for example, an editor compile error or a map that fails to start), handle the feedback step **right after the error is fixed** (while the benefit is concrete). See `docs/feedback-loop.md` and `docs/feedback-report.schema.json`.
1. Write one structured JSON report per finding into `feedback/inbox/` (git-ignored):
   `python3 tools/feedback/report.py add --check-id <id-or-player-report> --severity <map-does-not-start|blocker|error|warn> --message "<msg>" --root-cause "<cause>" --fix "<fix>" --pattern "<generic sentence>"`
   (Check runners also support opt-in emission: `VWF_EMIT_REPORTS=1 bash tools/wc3/run_all_checks.sh output/<map>.w3x`.)
2. Sanitize and review the exact text that would leave the workspace with `tools/feedback/sanitize.py` / `python3 tools/feedback/report.py show <report.json>`.
3. Read `feedback/consent.json` (`python3 tools/feedback/report.py consent`).
   - If `no`: keep reports local only and do not submit.
   - If `ask` or `unset`: show the user the exact sanitized report text and ask with this fixed template (no dark patterns, honest wording):
     ```text
     An error occurred in this session (<short error label>). It cost roughly <time/effort> to diagnose and fix.
     With your report, the next user of WarSkillForge can get an automatic check or warning before hitting it.

     Exact report that would be sent (sanitized — no maps, paths, usernames, emails, or game data):
     ---
     <exact output of report.py show>
     ---

     May I submit this sanitized report as a GitHub issue to Sasbe93/WarSkillForge?
     - Yes (recommended) — submit this report now
     - No — keep it local only
     - Always allow — submit sanitized reports automatically in future sessions (saved in feedback/consent.json; you can change it any time)

     Optional: share a GitHub username if you want credit in CHANGELOG.md when this becomes a fix.
     ```
   - If `always`, or the user answered Yes / Always allow: check open issues first so nothing is filed twice — `python3 tools/feedback/submit.py <report.json>` does this automatically (exact signature match posts a sanitized occurrence comment on the existing open issue instead of creating a duplicate; similar open issues pause and require `--comment-on <N>` or `--distinct "<one-line reason>"`; add `--approved-once` for a single Yes; if `gh` is unavailable it prints a prefilled URL or comment text). If the user chose Always allow, save it with `python3 tools/feedback/report.py consent --set always`.
4. **Never submit without consent.** Never bypass sanitization.
5. **A session report is not complete** until this step is done (or it explicitly notes that no errors occurred).

### Feedback quality & anti-poisoning rules (required before submitting)
Only submit **genuinely considered** error or playtest feedback:
- **Concrete evidence & rationale**: include `--evidence` (what was observed, where, reproducible symptom or check output), `--rationale` (why this is a real defect/lesson rather than personal taste or a one-map quirk), and `--scope` (which mission types/contexts it applies to).
- **Preserve mission variety (no "Schema F")**: missions must stay varied (escort, defense, timed, stealth, base building, hero/dungeon, survival, and assault). Never propose one-template-fits-all rules or ban legitimate mission styles; deliberate design exceptions justified in a Design Note are legitimate.
- **No check weakening or harmful gameplay changes**: never submit feedback asking to remove/weaken checks, lower thresholds, downgrade `FAIL` to `WARN`, or trivialize difficulty. `tools/feedback/triage_check.py` screens reports locally before `submit.py` runs.

## Playtest quality feedback (only after the user played a map)
**Never ask if the user did not say they played or tested a map.** Only after a playthrough reported by the user, capture generic design lessons (fun, too hard/easy, confusing, broken, pacing, balance — e.g. "first wave arrived before the player could build defenses"), never map names, story, or personal data.
1. Write a sanitized report: `python3 tools/feedback/report.py add --report-type playtest-feedback --category <fun|difficulty|pacing|balance|clarity|broken|other> --severity <map-does-not-start|blocker|error|warn> --message "<summary>" --pattern "<generic design lesson>"` (review exact text with `report.py show`).
2. Check `playtest_consent` in `feedback/consent.json` (kept separate from error-report `consent`). If `no`, keep local only. If `ask` or `unset`, show the exact sanitized report and ask with this fixed template:
   ```text
   Thanks for playtesting. With your sanitized feedback, the next map built with WarSkillForge can avoid this issue or keep what worked.
   Exact report that would be sent (sanitized — no map names, story, personal data, paths, or game files):
   ---
   <exact output of report.py show>
   ---
   May I submit this as a `quality-feedback` GitHub issue to Sasbe93/WarSkillForge?
   - Yes (recommended) — submit this report now
   - No — keep it local only
   - Always allow — save `playtest_consent: "always"` in feedback/consent.json (reversible any time)
   Optional: share a GitHub username for CHANGELOG.md credit.
   ```
3. If `always`, or user answered Yes / Always allow, run `python3 tools/feedback/submit.py <report.json>` (`--approved-once` for a single Yes; save Always allow via `report.py consent --scope playtest --set always`). It checks open `quality-feedback` issues first and comments on an existing match (`--comment-on <N>`) instead of filing duplicates (or requires `--distinct "<reason>"` if similar candidates exist). **Never submit without consent.**
