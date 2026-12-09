# Good examples

Learn the principle; **do not copy** layout, terrain, story, names, numbers or triggers (`examples/good-vs-bad/README.md`).
The registry is `good_examples.json`; `python3 tools/selftest_examples.py` re-checks every entry against the current checks.

| ID | What | What it teaches | How it is checked now |
|---|---|---|---|
| GOOD-WC3-DESIGN-NOTE | `templates/Design_Note_example_wc3_mission.md` | A complete design note with concrete lines for its own mission: story, characters, `TARGET_DURATION:`, `OBJECTIVE_PATHS:`, `POWER_BUDGET:`, `FIRST_CONTACT:`, `VARIETY:`, tech level, review | Gate steps: required lines, `design_brief`, `exception_reason`, English text |
| GOOD-WC3-RANKED-PIPELINE (full run) | `tools/ranked/wc3/example_2p.py` | The ranked generator pipeline and a map that passes the ranked checks | `--full` run, needs external stock data |

`tools/wc3/mission/example_mission.py` is deliberately **not** a good example: it is a pipeline skeleton that fails many
mission checks on purpose (`AGENTS.md`). Good principles for each topic are in the "Correct pattern" lines of the bad
cases.

## Examples that were moved to bad
None yet. When one is moved, it is listed in `good_examples.json` (`moved_to_bad`) with the reason and the replacement.
