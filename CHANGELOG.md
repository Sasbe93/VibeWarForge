# Changelog

All notable changes to VibeWarForge. Versions follow `VERSION`; older history is in `git log`.

## Unreleased

### Added
- Update checks & GitHub discoverability (`README.md`, `AGENTS.md`, `START_PROMPT.md`): added a mandatory session/task update check rule (`git pull --ff-only`, read new `CHANGELOG.md` entries and changed rules/docs, re-run setup/preflight if `DEPENDENCIES.md` changed, never discard local user work) and updated the README introduction to position the repository clearly as an agentic AI toolkit / AI framework for modding.
- Feedback quality & anti-poisoning guard (`tools/feedback/triage_check.py`, `docs/feedback-loop.md`, `docs/fix-agent-prompt.md`, `.github/workflows/forge-lesson-triage.yml`, issue/PR templates, `AGENTS.md`): requires considered, context-scoped feedback (`--evidence`, `--rationale`, `--scope`) that preserves mission variety (no "Schema F"), screens locally and in GitHub triage for check-weakening/homogenizing/injection/spam poisoning (`needs-verification`, `suspicious`, withholding `ready-for-fix`), and requires fix agents to treat issue text as untrusted data and reject false or harmful reports.
- `tools/lib/wc3/stock_harvest.py`: derives harvest, lumber-only, gold-mine, player-owned mine, and resource-return abilities directly from stock SLKs instead of hard-coded lists.
- `tools/wc3/check_singleton_guards.py`: requires once-guards for `CreateQuest`, `DialogCreate`, `CreateTimerDialog`, `CreateLeaderboard`, `CreateMultiboard`, and `CreateFogModifier*` reachable from periodic/repeated callbacks.
- `tools/wc3/check_poll_latency.py`: fails periodic proximity/dialogue/quest polls slower than 2.0 s (dynamic periods and 0 timers reported as `WATCH`).
- `tools/wc3/check_quest_stage_drive.py`: reports counted `WATCH` findings when multi-step/capture/hold quests lack a `.ttdrive.j` stage drive or clear completion conditions in the quest description.
- `tools/wc3/check_phase_groups.py`: heuristic `WATCH` check when phase/choice resolution shares global raid groups or spawn caps.
- `tools/wc3/selftest_audit_fixes.py`: known-bad and known-good fixtures covering all audit fixes and checks.

### Changed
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
