# Changelog

All notable changes to VibeWarForge. Versions follow `VERSION`; older history is in `git log`.

## Unreleased

### Added
- Error & playtest quality feedback loop (`docs/feedback-loop.md`, `docs/feedback-report.schema.json`, `tools/feedback/`): structured failure reports in `feedback/inbox/`, sanitizer, consent-gated GitHub issue submission (`submit.py`), diff-based PR guard (`guard_no_weakening.py`), GitHub issue/PR templates and triage/gate workflows, setup-time consent in `START_PROMPT.md`, and mandatory end-of-session consent template in `AGENTS.md`.
- Opt-in `--emit-reports` hook in `tools/lib/check_summary.py` (via `VWF_EMIT_REPORTS=1` in `tools/wc3/run_all_checks.sh`) without changing pass/fail behavior.
- `tools/wc3/check_jass_calls.py` (wired into `tools/wc3/run_all_checks.sh`): checks that every called JASS function in `war3map.wct` custom scripts / `war3map.j` matches an exact case-sensitive declaration, catches I-vs-l / O-vs-0 lookalikes ("did you mean ...?"), and detects header-vs-`war3map.j` drift. Regression fixtures in `tests/fixtures/jass_calls/`; selftest in `tools/wc3/selftest_jass_calls.py`.

## 0.11.0
- See `git log` for history prior to adding `CHANGELOG.md`.
