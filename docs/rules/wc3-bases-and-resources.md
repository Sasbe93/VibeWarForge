# Warcraft III: bases, mines, trees and economy

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-ONE-MINE-PER-MAIN: One mine at the main base, real expansions elsewhere

- **Rule:** The main base gets one gold mine. Further mines are real expansions at distance, usually guarded by a creep camp (one stronger leader plus weaker creeps, scaled to the mine's value). A near second mine only as justified mission design.
- **Why:** A free second mine next to the start felt like a melee map.
- **Verify:** Checks: `check_gold_mines`. Gold mine checks.
- **Enforcement:** automated

### WC3-MINE-GROUND-CLEAR: Gold mines sit on flat, open, level ground

- **Rule:** Gold mines need flat, open, uniformly level ground on all sides within about four tiles plus room for a town hall. Never at a cliff edge or between rocks.
- **Why:** Workers entered a mine at a quarry cliff edge and never came out.
- **Verify:** Checks: `check_gold_mines`. Gold mine checks.
- **Enforcement:** partial

### WC3-HALL-DISTANCE: Town hall at the standard mine distance

- **Rule:** The main building stands at Blizzard distance from its mine (about 3-4 tiles gap; never closer than the engine allows). Simulate the resource exclusion rule before placing.
- **Why:** A hall was placed too close to the mine and could not be built there.
- **Verify:** Checks: `check_gold_mines`. Gold mine checks.
- **Enforcement:** automated

### WC3-RACE-MINES: Race-specific gold mines

- **Rule:** Undead bases get a Haunted Gold Mine, Night Elf bases an Entangled Gold Mine, never a plain mine.
- **Why:** An undead base had a plain mine.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-PLENTY-OF-TREES-NEAR-BASE: Plenty of choppable trees near every base

- **Rule:** In base missions plenty of choppable trees stand within good harvesting range of the player base (and of enemy bases, so they look alive), unless the design says otherwise. The tree-share cap is not proof: count trees a worker can reach from the base.
- **Why:** The nearest tree stood about 2000 wu from the player hall; another map had only 13 choppable trees within 1200 wu although the note said "wood all around".
- **Verify:** Count reachable trees near the hall; manual.
- **Enforcement:** manual

### WC3-WORKERS-BUSY-FROM-START: Workers work from the first second

- **Rule:** Player and AI workers already harvest or build during the opening cinematic and after it; no idle workers after the intro. Lumber harvesters are only ordered to trees when a building that accepts lumber exists. Cinematics never pause player economy units.
- **Why:** Ghouls chopped wood before any drop-off existed; workers stood idle after the intro.
- **Verify:** Checks: `check_start_workers`, `check_workers_idle_in_intro`, `check_cutscene_workers`. Worker checks.
- **Enforcement:** automated

### WC3-USABLE-EXTRA-WORKERS: Extra workers need a mine they can use

- **Rule:** Rescued or rewarded gold workers need a guarded expansion that is not the enemy objective base, or the reward is something else. Do not add a second mine beside the main base for it.
- **Why:** Three freed acolytes could only dig at the enemy base.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-START-FOOD: Enough food at start plus a buffer

- **Rule:** Missions start with enough max food plus a buffer. Campaign heroes cost 0 food where Blizzard's campaigns do; food-costing heroes only as a campaign rule.
- **Why:** A mission started food-capped.
- **Verify:** Checks: `check_start_food`. Start food check.
- **Enforcement:** automated

### WC3-MAP-STRUCTURES: Occasional usable map structures

- **Rule:** Like classic campaigns, occasionally place usable structures (fountains of health or mana, markets) at fitting spots, facing 270 degrees like all normal buildings.
- **Why:** Maps lacked any neutral structures.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-BUILDING-FACING: Buildings keep the standard facing

- **Rule:** Normal buildings and building-like units, including neutral functional buildings, keep the standard 270 degree facing; only walls and decorative doodads rotate.
- **Why:** Rotated shops looked broken.
- **Verify:** Checks: `check_map_design_wc3`. Map design checks.
- **Enforcement:** partial

### WC3-SIGNAL-SPOTS: Optional signal spots stay buildable

- **Rule:** Optional design: fitting doodads (graves) may hint at a build site for a matching building (graveyard), but the site must stay buildable.
- **Why:** Graves that looked like a graveyard site blocked building.
- **Verify:** Checks: `check_signal_sites`. Signal site check.
- **Enforcement:** automated

### WC3-NO-COLOCATED-RESOURCES: No overlapping resource or building placements

- **Rule:** Never place two resource buildings or ordinary buildings at the same coordinates (except an explicit scripted mine replacement after `RemoveUnit`). State the main base's total resource reserve deliberately in `MAIN_BASE_RESERVE:`.
- **Why:** Stacked gold mines silently double the base reserve and show overlapping models with no design intent.
- **Verify:** Checks: `check_colocated`. Preplaced and script placement overlap check.
- **Enforcement:** automated

### WC3-MAIN-BASE-RESOURCES: Main-base gold mine count

- **Rule:** A player's main base (within 2500 world units of the player's start location or main town hall) normally has one gold mine. Two or more gold mines (including Haunted Gold Mines `ugol`, Entangled Gold Mines `egol`, or custom copies) emit a `WARN` unless justified in the Design Note with `MAIN_BASE_RESOURCES: <reason>` (4+ words). Applies to missions, campaigns, and all other maps; never a `FAIL`.
- **Why:** Multiple gold mines in a main base silently multiply starting income unless explicitly intended by the map design.
- **Verify:** Checks: `check_main_base_resources`. Main-base resource count check (WARN only).
- **Enforcement:** partial
