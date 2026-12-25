# Knowledge base index

Everything an agent needs, in one place. `AGENTS.md` (repository root) is the mandatory entry point and wins on any difference.
The ten parts of an exportable agent and where they live in this repository:

| Part | Where |
|---|---|
| System prompt (role, identity, rules, goals) | `AGENTS.md`; pointers `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/warskillforge.mdc`, `.github/copilot-instructions.md` |
| Instructions | `AGENTS.md` (mandatory workflow), `docs/checklists/pre-build.md`, `docs/checklists/pre-delivery.md` |
| Forge info | `forge-info.md` (rough capability overview; shown when the user writes the forge info command, see `AGENTS.md`) |
| Skills | `skills/` (`skills/README.md` lists them) |
| Workflows | `docs/workflows.md`, `AGENTS.md` "Campaign mission" |
| Knowledge base | this page: the guides below, `data/`, `templates/` |
| Decision logic | `docs/decision-logic.md` |
| Tools | `tools/README.md`, `docs/tools-overview.md` (every script), `DEPENDENCIES.md` |
| Memory (experience and context) | `docs/rules/` (every rule with why, verify, enforcement), `docs/lessons.md` (working mistakes) |
| Examples (good and bad work) | `examples/good-vs-bad/`, `templates/` (worked design note), `tools/wc3/mission/example_mission.py` (pipeline skeleton only) |
| Quality control | `docs/quality-system.md`, `docs/quality-bar.md`, `docs/rules/traceability.md`, `docs/review-prompt.md`, `tools/deliver.py` (gate), `tools/selftest_*.py` |

> **Examples are for learning, never for copying.** Never copy layout, terrain, story, names, numbers or triggers from an example.

## Guides (Warcraft III)
| File | Topic |
|---|---|
| `wc3-campaign-design.md` | Campaign rules, rule levels, heroes, tech, objectives, paths, rewards |
| `wc3-map-design.md` | Terrain, bases, creeps, doodads, pacing, multiplayer and fun maps |
| `funmap-patterns.md` | Optional fun-map design patterns per type, with sources |
| `funmap-layouts.md` | Optional fun-map layouts, sizes and zone ranges per type (sourced + derived) |
| `wc3-storytelling-cinematics.md` | Cinematics, dialogue, quests, skip, pacing |
| `wc3-world-editor-technical.md` | File formats, JASS, object data, icons, tooltips, test maps |
| `wc3-custom-model-size-budget.md` | Map size limits by version, download behaviour, size budget before adding custom models (`WC3-MODEL-SIZE-BUDGET`) |
| `wc3-checker-conventions.md` | Files next to the map, script conventions, design-note fields, exemption markers |
| `wc3-stock-data.md` | Stock data the checks need |
| `wc3-mission-rules.md` | Mission rule index |
| `wc3-mission-checks-hollowdeep.md` | Mission check notes of one reference review |
| `wc3-new-units.md`, `wc3-modifying-units.md` | New and changed units, buildings, heroes, abilities |
| `wc3-custom-races.md`, `custom-race-techtree.md`, `race-test-harness.md` | Custom races, tech tree, test harness |
| `wc3-ranked-maps.md` | Ranked and melee maps |
| `mission-trigger-test.md` | Trigger test map |
| `campaign-design-catalog.md` | Gameplay and story pattern catalogue (inspiration only) |
| `voice-delivery-markup.md` | Voice delivery markup |

## Setup
| File | Topic |
|---|---|
| `install-options.md` | Installation mode (complete or specific), question list, recorded choices in `feedback/forge-install.json` |

## Process and quality
| File | Topic |
|---|---|
| `lessons.md` | Working mistakes and how to avoid them |
| `quality-bar.md`, `quality-system.md`, `review-prompt.md` | What delivery quality means, the gate, independent review |
| `provenance.md` | Provenance record |
| `decision-logic.md`, `workflows.md`, `tools-overview.md` | Decisions, step lists, every tool |
| `rules/` | One file per topic; `rules/traceability.md` is the generated rule-to-check table |
| `checklists/` | Pre-build and pre-delivery checklists |
| `feedback-loop.md`, `feedback-report.schema.json`, `fix-agent-prompt.md` | Sanitized, consent-gated error feedback loop, JSON schema, and ready-for-fix PR prompt |
