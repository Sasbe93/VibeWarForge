# Changelog

All notable changes to WarSkillForge. Versions follow `VERSION`; older history is in `git log`.

## Unreleased

### Added
- WC3 scene layout types (`tools/wc3/scene_layouts.py`, `catalogues/wc3_scenes/scenes.json`, `WC3_Scene_Catalogue_100.md`): derived from an analysis of 35 Blizzard campaign and melee maps (464 prop clusters), all 100 catalogue scenes now specify a `layout_type` (`line_along_path`, `against_backdrop`, `pile`, `scattered_cluster`, `rows_grid`, `enclosure`, `arc`, `ring`) with `ring` explicitly restricted to `ritual`, `small_camp`, `festival` and `arena` scenes. `Mission.scene()` and `wc3ranked3.py` place props per layout type (graveyards in ordered rows rather than circles), and `tools/wc3/check_scene_layouts.py` (hooked into `run_all_checks.sh`, rule `WC3-SCENE-LAYOUTS`) flags misused rings and single-layout maps.
- Installation mode choice (`START_PROMPT.md`, new `docs/install-options.md`, `AGENTS.md`): at setup the agent asks for a complete or a specific installation. A specific installation asks which parts (AI-assisted and/or Creative), whether to install the Tech-Tree-Maker, TTS voice generation, auto-test maps, feedback opt-in, focus and automatic updates; a complete installation uses the defaults and asks only for download consent. The answers are recorded in the local `feedback/forge-install.json` and respected, including the update check. Forge info (`docs/forge-info.md`): the second part is renamed from "Vibecode" to "Creative"; models are listed under Creative; the Tech-Tree-Maker is mentioned. Listed in `docs/README.md`.
- Fun-map guidance: filled the "4. Fun maps" placeholder in `docs/wc3-map-design.md` with a short pointer to the new `docs/funmap-patterns.md` (optional design patterns per fun-map type, drawn from public guides, map pages and popularity listings, not play sessions; options, not templates; sources listed). Listed in `docs/README.md`.

### Fixed
- Editor conversion is safe to repeat (`tools/lib/wc3/wegen.py`, `tools/wc3/selftest_wegen_idempotent.py`): a second conversion of an already converted script (injector or test-map generator regenerating `wtg`/`wct`) keeps the shipped `war3map.j` byte for byte, so the mission setup in `InitTrig_GS_Mission` stays, the editor-owned `gg_trg_GS_Mission` is never turned into a user variable `udg_gg_trg_GS_Mission`, and string-literal globals such as the results path keep their value (issues #14, #15, #16).
- Race/ability test maps write `sloc` start-location records for every `DefineStartLocation`, so the editor shows the player start points (issue #16).

### Added
- `tools/wc3/check_test_results.py`: `editor_compile` (no `udg_gg_*`), `start_wired` (`InitTrig_GS_Mission` present with the setup), `start_locations` (a `sloc` record per `DefineStartLocation`) and `fog_off` (unit/race test maps turn fog and black mask off) for shipped test maps (issues #15, #16).
- Trigger test visibility follows the game form (`gen_trigger_test.py --visibility auto|protected|full`): tests of multiplayer custom maps start fully visible without spoiler protection or `-spoiler` command; campaign tests keep spoiler protection (`docs/mission-trigger-test.md`) (issue #12).
- Trigger test for multiplayer custom maps waits for a probe hero created after the start (hero draft), running the stage drive first, and counts a `CustomDefeatBJ` of an enemy player as the probe team's victory (issue #14).
- Trigger test closes any other dialog a map shows (draft, mode choice) right away and logs it as WATCH, so auto tests need no player choice (`docs/mission-trigger-test.md`) (issue #18).
- Docs: custom units, heroes or abilities require the unit/ability test map (`tools/wc3/race_testmap/gen_testmap.py`) in addition to the trigger test (`AGENTS.md`, `docs/mission-trigger-test.md`, `docs/checklists/pre-delivery.md`) (issue #13).
- Rules `GEN-BOT-COMPLEXITY` and `GEN-MODEL-SOURCE` (`docs/rules/general.md`, `templates/Design_Note_template.md`): record the chosen bot level and model source in the Design Note and delivery report; ask only when the request leaves it unclear (issues #9, #10).
- Rule `WC3-EFFECTS-SIGNALED-IN-WORLD` (`docs/rules/wc3-heroes-abilities-and-units.md`): gameplay effects are visually signaled in the world where they apply (issue #17).
- Rule `WC3-EDITOR-OPENS-CLEANLY` (`docs/rules/wc3-editor-and-delivery.md`, `templates/Design_Note_template.md`): a map that runs in game but errors on editor open is not cleanly delivered; newer targets are declared with `TARGET_VERSION:` (issue #11).

### Changed
- Former umbrella repository renamed from VibeModForge to ModSkillForge; docs and messages use the new name. Maps and provenance records that carry the old umbrella name are still recognised.
- Repository renamed from VibeWarForge to WarSkillForge: repository name, links, the info command (`#warskillforgeinfo`) and the Cursor rule file (`.cursor/rules/warskillforge.mdc`). Maps and provenance records built under the old name are still read.

### Added
- Forge info restructured (`docs/forge-info.md`): two clearly separated parts, AI-assisted (you make the creative decisions, the agent helps) first, then Vibecode (the agent itself becomes creative); capabilities that work both ways are listed in both parts, worded to fit each part. Maturity marks unchanged.
- Forge info command (`docs/forge-info.md`, `AGENTS.md`, `START_PROMPT.md`, `README.md`): `#warskillforgeinfo` shows a rough capability overview of WarSkillForge (✅ mature / 🟡 basics only / ⏳ planned); first setup tells the user about this command and shows the forge's skill list at the end of the setup report.
- `tools/wc3/check_game_form.py` (wired into `tools/wc3/run_all_checks.sh`) and rule `GEN-GAME-FORM-AND-START-STATE` (`docs/rules/general.md`, `templates/Design_Note_template.md`): require every map to declare `GAME_FORM:` and `START_STATE:`, ask multiplayer vs. singleplayer on ambiguous fun-map requests, and fail unjustified permanent invulnerability (`INVULN_OK`) or reduced hero level caps (`MaxHeroLevel < 10` without `LEVEL_CAP_OK`) (Fixes #7, #8).
- `tools/wc3/selftest_feedback_issues.py`: regression selftests covering WarSkillForge issues #1–#8.
- Update checks & GitHub discoverability (`README.md`, `AGENTS.md`, `START_PROMPT.md`): added a mandatory session/task update check rule (`git pull --ff-only`, read new `CHANGELOG.md` entries and changed rules/docs, re-run setup/preflight if `DEPENDENCIES.md` changed, never discard local user work) and updated the README introduction to position the repository clearly as an agentic AI toolkit / AI framework for modding.
- Feedback quality & anti-poisoning guard (`tools/feedback/triage_check.py`, `docs/feedback-loop.md`, `docs/fix-agent-prompt.md`, `.github/workflows/forge-lesson-triage.yml`, issue/PR templates, `AGENTS.md`): requires considered, context-scoped feedback (`--evidence`, `--rationale`, `--scope`) that preserves mission variety (no "Schema F"), screens locally and in GitHub triage for check-weakening/homogenizing/injection/spam poisoning (`needs-verification`, `suspicious`, withholding `ready-for-fix`), and requires fix agents to treat issue text as untrusted data and reject false or harmful reports.
- `tools/lib/wc3/stock_harvest.py`: derives harvest, lumber-only, gold-mine, player-owned mine, and resource-return abilities directly from stock SLKs instead of hard-coded lists.
- `tools/wc3/check_singleton_guards.py`: requires once-guards for `CreateQuest`, `DialogCreate`, `CreateTimerDialog`, `CreateLeaderboard`, `CreateMultiboard`, and `CreateFogModifier*` reachable from periodic/repeated callbacks.
- `tools/wc3/check_poll_latency.py`: fails periodic proximity/dialogue/quest polls slower than 2.0 s (dynamic periods and 0 timers reported as `WATCH`).
- `tools/wc3/check_quest_stage_drive.py`: reports counted `WATCH` findings when multi-step/capture/hold quests lack a `.ttdrive.j` stage drive or clear completion conditions in the quest description.
- `tools/wc3/check_phase_groups.py`: heuristic `WATCH` check when phase/choice resolution shares global raid groups or spawn caps.
- `tools/wc3/selftest_audit_fixes.py`: known-bad and known-good fixtures covering all audit fixes and checks.

### Changed
- `tools/ranked/wc3/wc3melee.py`: use an unambiguous regex (`camp<n>d<lvl>` / `:drop=<lvl>`) for drop-tag parsing so ordinary unit tags containing `d` (e.g. `dryad`, `midNW`) no longer break map building (Fixes #1).
- `tools/wc3/ranked_rules_area_incentive.py`: exclude generated trigger/chapter/race test maps (under `Tests/`, test-map filenames/titles, or test-harness metadata) from `area_incentive_b` peer-map tree comparisons (Fixes #2).
- `tools/wc3/check_difficulty.py`: recognize `DS_Count` / `DS_Scale` helpers from `Mission.difficulty_select()` and map branch-table `else` clauses to the missing difficulty tier instead of overwriting Normal (Fixes #3).
- `tools/wc3/voice_tts.py`: strip trailing `//` comments quote-aware before parsing dialogue call arguments and validate rewritten arguments so `// VO:` comments with commas and parentheses never leak into JASS (Fixes #4).
- `tools/wc3/mission_testmap/gen_trigger_test.py`, `tools/wc3/check_stall_watchdog.py`, and `tools/deliver.py`: `-spoiler on` / `-spoiler off` now toggle `FogEnable` and `FogMaskEnable` both ways (verified by `check_stall_watchdog.py` along with the on-screen `TT_ShowHint` command hint), and `deliver.py` packs `Tests/README.txt` and prints a tester command reminder whenever test maps are bundled (Fixes #5, #6).
- `tools/wc3/voice_tts.py`, `tools/wc3/check_voiced_dialogue.py`, and `tools/wc3/check_voice_delivery.py`: fixed `StorySayType` parameter indices to `(2, 3, 4, 5)`, derived specs independently from `jass_story.j` / `Blizzard.j` / `war3map.j`, fail on generator-vs-check drift, and emit `WATCH` on 0 inspected calls/lines.
- `tools/wc3/check_jass_calls.py`: added `war3map.j` -> `war3map.wct` drift checks, `--strict-wct`, and FAIL on 0 declarations/calls inspected.
- `tools/wc3/mission_testmap/gen_trigger_test.py` and `tools/wc3/race_testmap/injector_template.py`: drop stale `war3map.wtg` / `war3map.wct` before `write_mpq` so editor data is regenerated; embed SHA-256 fingerprint metadata (`vwf_test_meta.json`); boost only periodic timers; snapshot `TT_FastForward` and skip paused timers; wait for running transmissions before reporting; follow delayed timers in conditional victory/defeat analysis; support stock harvest/player-owned mine detection; remove dead early return in `TT_Watchdog` stall path.
- `tools/wc3/race_testmap/gen_testmap.py`: runs `check_jass_calls.py` on the generated test map.
- `tools/wc3/jass_story.j`: filter mines by player/neutral owner and send idle `Ahrl` units to trees only when a lumber drop-off exists.
- `tools/lib/check_summary.py` and `tools/wc3/run_all_checks.sh`: classify missing scripts, timeouts, crashes, empty outputs, and non-zero exits without findings as `CRASH`; wire all new checks cleanly.
- `tools/deliver.py`: bundle test maps inside `Tests/` in the single delivery ZIP, re-open and verify ZIP integrity/sizes/no `SECRET` leaks, bind test maps by SHA-256 fingerprint, require test maps by default for missions with map-specific triggers (with explicit `--no-tests "reason"` opt-out recorded as unchecked), and record `verification_scope` (static / simulated / not tested in-game).
- `docs/mission-trigger-test.md`, `docs/wc3-world-editor-technical.md`, and `docs/wc3-campaign-design.md`: unified single-ZIP `Tests/` guidance, documented editor re-save compile-proof requirements, dedicated phase/choice unit groups, and honest known limitations.

### Added (earlier unreleased)
- Error & playtest quality feedback loop (`docs/feedback-loop.md`, `docs/feedback-report.schema.json`, `tools/feedback/`): structured failure reports in `feedback/inbox/`, sanitizer, consent-gated GitHub issue submission (`submit.py`), diff-based PR guard (`guard_no_weakening.py`), GitHub issue/PR templates and triage/gate workflows, setup-time consent in `START_PROMPT.md`, and mandatory end-of-session consent template in `AGENTS.md`.
- Opt-in `--emit-reports` hook in `tools/lib/check_summary.py` (via `VWF_EMIT_REPORTS=1` in `tools/wc3/run_all_checks.sh`) without changing pass/fail behavior.
- `tools/wc3/check_jass_calls.py` (wired into `tools/wc3/run_all_checks.sh`): checks that every called JASS function in `war3map.wct` custom scripts / `war3map.j` matches an exact case-sensitive declaration, catches I-vs-l / O-vs-0 lookalikes ("did you mean ...?"), and detects header-vs-`war3map.j` drift. Regression fixtures in `tests/fixtures/jass_calls/`; selftest in `tools/wc3/selftest_jass_calls.py`.

## 0.11.0
- See `git log` for history prior to adding `CHANGELOG.md`.
