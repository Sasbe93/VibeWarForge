# Decision logic

How an agent working with WarSkillForge decides, in tables and trees. Everything here is derived from `AGENTS.md`,
`docs/rules/`, `docs/lessons.md`, the guides and the gate; where a decision is a rule, the rule ID or file is named.
If this page and `AGENTS.md` ever disagree, `AGENTS.md` wins and this page is stale: fix it.

> **Examples are for learning, never for copying.** Never copy layout, terrain, story, names, numbers or triggers from an
> example mission, design note or good/bad case. Take the principle only. Accidentally reusing a few general ideas is fine.

## 1. Which rule wins (rule levels)
Rules come in four levels (`GEN-RULE-LEVELS`). On a conflict the higher level wins:

| Level | What it is | Where it lives | A deviation needs |
|---|---|---|---|
| 1. Fixed rules | Always hold (scope, delivery, honesty, never gaming a check) | `AGENTS.md` "Never", `docs/rules/` | Nothing can waive them |
| 2. Mission design | A per-mission choice that departs from a default | The design note, with its reason | A named exception line with at least four words of its own reason |
| 3. Campaign rules | Optional, chosen once per campaign | The campaign's design notes | A line in every chapter that uses them |
| 4. Classic standards | Blizzard campaign defaults | The guides in `docs/` | A named exception line with a reason |

```
Is the thing a fixed rule?            -> follow it, no exception
Else does the design note name it?    -> follow the note (its exception line must carry a real reason)
Else is it a campaign rule?           -> follow the campaign's choice, consistently in every chapter
Else                                  -> follow the classic standard
```
A request from the user changes levels 2-4 for the work at hand; it never waives a fixed rule or a gate FAIL.

## 2. Ask the user, or proceed?
Decide design details yourself and defend sound designs (`GEN-DECIDE-AND-DEFEND`); build only what was asked
(`GEN-BUILD-ONLY-WHAT-WAS-ASKED`).

| Situation | Decision |
|---|---|
| The request is clear, only options differ (model, effect, setting, name) | Proceed and decide. Report the decision and why. No option menus. |
| The user questions a design that follows the rules | Explain why it is right first; change it only if the user still wants that. |
| The request is ambiguous about WHICH mission, map or file is meant | Ask (or verify) before changing anything. |
| An extra idea would improve the map but was not requested | Do not build it. Put it in the report as a proposal. |
| New or changed units, heroes, buildings or abilities | Ask how they get tested before building (README, "Ask the user how new content gets tested"). |
| A required tool or data set is missing (see `DEPENDENCIES.md`) | Install it yourself (`DEPENDENCIES.md`, `external/README.md`, `python3 tools/wc3/fetch_external.py`); stop and ask the user only if it is truly impossible without them. No silent downgrade, no flat placeholder map. |
| The map may have been edited in an editor | `python3 tools/provenance.py check MAP --record`; tell the user a rebuild replaces their editor changes. |
| Touching the user's PC or game | Never without explicit permission. The user runs tests locally and may send replays, logs or screenshots. |

## 3. Campaign and chapter selection
```
Request is "a mission", "a random mission", or "a map with a story"?
  -> it is a campaign mission: write the campaign outline FIRST, even for one mission
Outline: the whole campaign (all chapters: place in the story, what came before and after, tone)
  -> list gameplay patterns and story patterns SEPARATELY (docs/campaign-design-catalog.md)
Random chapter requested?  -> choose one chapter of the outline at random (a die, not a favourite); build that chapter
Specific chapter named?    -> build that chapter
Then: design note -> paths and shortcuts -> build -> gate
```
Neighbouring chapters never share the same side pattern, start setup, tileset or mission type (praise for a pattern
makes it a catalogue option, not a default). The catalogue is a list of examples to inspire, never a limit: invent
beyond it.

## 4. Difficulty, power budget and pacing
| Decision | Rule |
|---|---|
| How strong is the enemy? | Clearly stronger than the player and spread over more than one base or outpost, planned against the player's REAL power at that point of the campaign (`POWER_BUDGET:` in the design note). |
| When does the first fight happen? | Before the earliest time the first main objective can be done (`FIRST_CONTACT:`; late contact only with `FIRST_CONTACT_LATE_OK:` and a reason). |
| How long is the mission? | Declare `TARGET_DURATION:` with a time budget per objective. About one encounter or decision point per 1-2 minutes of an objective's budget (at least two on rescue, reach or escort routes); survive waves every 60-120 s from more than one direction. |
| Is the walk too short? | If walk plus fight is below about a third of the budget, or the main objective can be finished before the first wave, redesign the map or cut the declared duration. |
| Easy / Normal / Hard / Brutal | In-game difficulty selection with four levels (`WC3-FOUR-DIFFICULTIES`). Scale unit counts and wave sizes per level with concrete numbers in the design note, never hit points (`WC3-NO-HP-SCALING`). The hardest level must stay winnable. |
| Where does pressure come from? | At least two independent sources, so killing one nearby base never ends all pressure (`PRESSURE_SINGLE_OK:` only by design); it lasts until the victory can fire. |
| Which tech is available? | Restrict the tech tree to the chapter (`TECH_LEVEL:`); an early mission with the full tree fails. Check every shortcut the player's own units, buildings and abilities give (`OBJECTIVE_SHORTCUTS:` / `SHORTCUT_OK:`). |
| What does a reward look like? | It comes from a visible in-world source (`REWARD_WHY:`) and clearly outweighs its effort; no reward from thin air. |

## 5. Base, expansion and layout choices
| Question | Decision |
|---|---|
| Where does the main base get its gold? | One mine at the main (`WC3-ONE-MINE-PER-MAIN`); further mines are real expansions, usually guarded by a creep camp scaled to the mine's value. A near second mine only as justified mission design (`MINE_NEAR_OK:` with a reason). |
| Where do trees go? | Plenty of choppable, reachable trees within good harvesting range of every base (`WC3-PLENTY-OF-TREES-NEAR-BASE`); measure reachable trees from the base, not the doodad share. |
| Is the enemy base on a plateau with one choke? | Only occasionally. Vary the look: raised, flat, ringed by cliffs, split by water. A repeated plateau-and-choke layout is a design fault even when the check only warns. |
| Which tileset? | Different from the previous mission and fitting the plot (`docs/wc3-map-design.md`). |
| How many cliff levels? | At least three real levels with ramps; measure each level's share of the playable area against the design note. |
| Is a region empty? | Every reachable region needs a reason to go there; large empty areas are rare and declared. |
| Do doodads repeat? | Each area gets its own mix; never copy a previous mission's decoration or an example's scene list. |

## 6. Feedback: fix the library or rebuild the map?
```
User reports a problem with a delivered map
  |- Did the user ask to fix THAT map ("fix it", "rebuild it", an explicit map name and request)?
  |     yes -> fix scope = exactly what was marked; log the prompt, back up, rebuild, gate, deliver the ZIP
  |     no  -> LEARNING MODE (also when the user says "learning mode" or "I am only telling you"):
  |            1. Do NOT rebuild or redeliver that map. A new rule applies to future maps only.
  |            2. Find the root cause (generator, helper, check, guide), not the symptom.
  |            3. Check the whole class: which other maps, units, triggers share the property?
  |            4. Classify: game rule -> guide + `docs/rules/`; working mistake -> `docs/lessons.md`;
  |               measurable property -> a check with a known-bad and a known-good fixture, wired into the gate.
  |            5. Re-check the good examples against the new rule or check (`python3 tools/selftest_examples.py`);
  |               a good example that fails moves to the bad examples with the reason and is replaced.
  |            6. Run the selftests and `python3 tools/check_rule_traceability.py`; commit in English.
  |- While the user still gives feedback on a test map: only collect the criticism and verify suspected issues; report
  |  results, do not change that map.
  |- The user is frustrated about a repeated issue: say what went wrong and why first, then fix.
```

## 7. When does a FAIL block?
| Result | Decision |
|---|---|
| Any FAIL or crash in a check | Blocks delivery. Fix the map, or fix the check with a fixture if the check is wrong, and say so. Never call a FAIL "known" or "existing". |
| WARN | Does not block, but read it as the player would. A WARN repeated on every map (for example the same layout look) is a design fault, not a pass. |
| A required exception line (`*_OK:`) | Allowed only with a concrete reason of your own; the gate lists every exception in its report. |
| The gate refuses (design note, self-review, provenance, foreign map, black tiles, opening review) | Fix and rerun `python3 tools/deliver.py output/<map>.w3x`. Never deliver around the gate. |
| A check passes but the map looks wrong in the preview | The preview wins: fix the map, and if the property is measurable, add a check. |
| A check seems wrong | Verify against the game's own data or official maps first; a tool refusal is not a fact about the game. |

## 8. What counts as proof
| Level | Source | May be called |
|---|---|---|
| Static | Checks that read the map | "predicted": a check is a prediction, not proof |
| Simulated | the trigger test map (`tools/wc3/mission_testmap/gen_trigger_test.py`, `docs/mission-trigger-test.md`) and the AI observation test (`tools/wc3/ai_observation_test.py`) | "simulated" |
| Seen in the game | The user plays the map and sends results (replay, log, screenshot) | "tested in the game" |

Never write "works" for something only checked statically. Say in the report what was not tested in the game. A test
setup must not change what it measures (for example, never make units invulnerable to test an AI attack).

## 9. Testing decisions
| Situation | Decision |
|---|---|
| New or changed units, heroes, buildings, abilities | Ask the user how the new content gets tested before building (README "Ask the user how new content gets tested"); then race test map (`docs/race-test-harness.md`) or trigger test map. |
| Opening of every mission | Read `python3 tools/wc3/check_opening_review.py MAP.w3x --timeline` as the player would; fix what a player notices in the first five minutes. |
| Every scripted mechanic | Test every instance, every difficulty and every choice branch, statically or in simulation, and write down which. |

## 10. Using examples
| Question | Decision |
|---|---|
| May I copy from an example? | No. Never copy layout, terrain, story, names, numbers or triggers. Examples show the pipeline and the principles only. |
| An example breaks a new rule | Fix the example too (examples get copied), and re-check all good examples (`python3 tools/selftest_examples.py`). |
| A "good" example is later found to be bad | Move it to the bad examples with the reason and replace it by a better good example (`examples/good-vs-bad/README.md`). |

## 11. Where a new rule goes
Game rule -> the fitting guide in `docs/` and a rule in `docs/rules/` (rule, why, verify, enforcement); working mistake ->
`docs/lessons.md`; measurable property -> a check in `bash tools/wc3/run_all_checks.sh` (wire the new check into `tools/wc3/run_all_checks.sh`) with a known-bad and a known-good fixture; design-note
line -> `templates/Design_Note_template.md`. Then `python3 tools/check_rule_traceability.py --write`.
