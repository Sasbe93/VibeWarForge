# <Mission name> - Design Note

Single-player Warcraft III mission (TFT 1.31 format, <tileset>). One-paragraph premise.
Example: templates/Design_Note_example_wc3_mission.md.

## Game form and start state
GAME_FORM: <singleplayer|coop|competitive|survival|hybrid|melee> :: <player count, alliances, and mode>
SPECIAL_FEATURES: <special feature>; <special feature>      (multiplayer custom maps: every special feature the quest log must explain)
CREDITS: <who did what>      (only when the map has credits; multiplayer custom maps list them in the quest log)
FUNMAP_TYPE: <type>[, <type>]      (optional fun-map layout check hint: mazing_td, versus_td, random_defense, tower_survivor, auto_lane, hero_army, moba, survival_tag, hero_defense, hero_arena, orpg, minigame, board)
SPAWN_EXIT: <label> :: <x1>,<y1> -> <x2>,<y2>      (optional explicit ground spawn-to-exit check pair in world units)
START_STATE: <what the player owns and sees at t=0, initial enemy activity, and the obvious win point>
LEVEL_CAP_OK: <reason>      (only when MaxHeroLevel < 10 is deliberate, e.g. early campaign chapter)
INVULN_OK :: <unit or id> :: <reason>      (only when a non-critter unit stays invulnerable on purpose)
BOT_LEVEL: <simple|standard|advanced> :: <what the bots do>      (when computer player slots are scripted as bots)
MODEL_SOURCE: <stock|imported|new> :: <reason>      (when the map defines custom units or heroes)
TARGET_VERSION: <version> :: <reason>      (only when the map deliberately targets a newer game/editor version than TFT 1.31)

## Campaign outline
Chapter list of the campaign this mission belongs to (a stand-alone mission still gets a short outline first).
As a table with a Goal (or Pattern) column; neighbouring chapters use different patterns (objective type, pressure,
target count), e.g. not "destroy 3 targets before a countdown" twice in a row.

## Story
## Objectives
- Required: ...
  REQUIRED_WHY <objective> :: <story reason> :: <how the player sees it>   (one line per required objective)
- Required (defeat conditions, visible in the quest log): ...
- Optional (if any): ... Reward (if any): ...

## Rewards
One line per reward. The reward is what the objective yields in the story, with a source the player sees (freed
prisoners join, a captured storehouse gives its gold and lumber, a saved smith unlocks an upgrade, a won ally sends troops):
REWARD_WHY: <objective> :: <reward> :: <in-world source the player sees>

## Planned duration (every mission)
Declare how long the mission should take on Normal, and give each main and side objective a share of that time.
Walking is only a small part of the budget; the rest is fighting, choices and pressure. Path encounters scale with
that budget: about one real encounter or decision point per 1-2 minutes of the objective's time, and a rescue, reach
or escort route still has at least two threat sources (the two-encounter baseline). A survive or hold objective
gets scripted waves about every 60-120 seconds, rising, from more than one direction. The first real pressure arrives
in the first 2-4 minutes. A walk+fight estimate below about a third of the budget, or a main objective that can be
finished before the first wave or path encounter, means a redesign (or a shorter declared duration).
TARGET_DURATION: <Normal minutes> :: <Easy / Hard> :: <objective>=<minutes>; <objective>=<minutes>
POWER_BUDGET: <player start force, economy and income> :: <enemy forces, bases, outposts, waves and income> :: <why the enemy is a real challenge for the planned duration>
FIRST_CONTACT: <m:ss of the first fight> :: <what the first fight is and where> :: objective <m:ss, the earliest time the first main objective can be done>
VARIETY: <what is new compared with the previous mission> :: <mission type, start position, tileset, mechanic or enemy that differs>
(Design brief, checked by tools/lib/design_brief.py in the gate: the first contact must come before the earliest objective
completion, otherwise the objective is done without a fight; FIRST_CONTACT_LATE_OK: <reason> only when a quiet start is
the design. Estimate times from path lengths and wave timers, and say in the self-review which were not measured in game.)
OBJECTIVE_PATHS_EASY_OK waives the difficulty rules, not a missing TARGET_DURATION line.

## Objective paths (every mission)
For every main and side objective, trace the real path on the map (player start to each target, a rescue there and back,
scripted waves to the player base with travel and arrival times, approach directions and chokes) and judge whether the
mission is a challenge for its planned duration. Draw the paths on the routes PNG. A path whose encounters do not
match the budget, a survive timer that lets waves arrive less often than about every 120 s, or every wave through one
choke, means a redesign.
OBJECTIVE_PATHS: <objective> :: <path(s) with length in tiles and travel time> :: <threats on the way / waves and directions> :: <why it is a challenge>
OBJECTIVE_PATHS_EASY_OK: <reason>            (only when a short, safe or single-choke path is deliberate)

## Shortcuts
For each reach, rescue, capture or escort objective: which of the player's units, buildings and abilities could skip
the guarded path (flyers, Zeppelins, Blink, Mass Teleport, teleport items, invisibility,
uprooting or building next to the target), and how the mission blocks each one, or why skipping is fine.
OBJECTIVE_SHORTCUTS: <objective|location> :: <vectors the player has> :: <how each one is blocked>
SHORTCUT_OK: <objective|location> :: <vector> :: <why it is fine>      (only for an accepted shortcut)

## Pressure sources
Which bases or off-map sources feed the waves and the AI. At least two independent sources; one early-reachable base
that is not the objective must not switch off all attacks.
PRESSURE_SINGLE_OK: <reason>      (only when one source is the design)
ABILITY_SOFTLOCK_OK: <ability id> :: <reason>      (only when an objective spell may be lost with its casters)
HOLD_LOSE_OK: <quest title> :: <reason>      (only when a hold/defend objective deliberately has no lose condition)
SPAWN_ZERO_OK: <spawn function> :: <reason>      (only when a wave may spawn 0 units on purpose)
REWARD_SPAWN_OK: <reward> :: <reason>      (only when a reward appears far from the player and the objective on purpose)
ENEMY_NEAR_START_OK: <reason>      (only when an enemy beside the start at second 0 is the design)
QUEST_IDLE_OK: <quest or region> :: <reason>      (only when a quest may complete with nobody acting)
VOICE_FIT_OK: <unit id> :: <reason>      (only when a unit deliberately uses a soundset of another race/family)
TERRAIN_OK: empty_levels :: <reason>      (only when an empty height level is deliberate, e.g. an unreachable backdrop)
CAMPAIGN_REF_OK edge_tree_wall :: <reason>      (only when the edge tree band is the design)
(every *_OK reason needs 4+ concrete words; placeholders are refused)

## Tech level
TECH_LEVEL: <early|mid|late|full> :: <chapter, e.g. M2 of 8, or stand-alone> :: <what the player gets and why>

## Briefing and voice
- Briefing: who speaks (portraits), what the objectives screen shows.
- Voiced lines: every story line voiced with delivery notes (docs/wc3-storytelling-cinematics.md,
  docs/voice-delivery-markup.md); status lines only as text.
- Voice per character: engine voice, pitch/rate, filter, delivery profile.

## Map
- One line per area: what is there and why the player goes there (base, mine, camp, scene, quest, easter egg).
- Map edge: which edge sectors (forest, rocks, sea) and where the band retreats.
- Pathing blockers: none (campaign maps never use them).

## Flow
PHASES: base, explore, combat, defense, boss
1. ...

## Intended Playstyle
## Characters
### <Name>
- Trait:
- Goal:
- Weakness:
- Voice:
- Tone:
- Moments:

## New content
### <id> <Name> (unit/hero/building, role)

## Mechanics Reasoning
## Model & Voice
## Difficulty
## Campaign rules
## Mission design deviations
- none (or: rule, deviation, reason)

## Design Review
Pacing, rewards, fairness, abilities, fun, verdict (docs/quality-bar.md lists the questions).

## Design coherence (mandatory lines)
State every offered system, rescue pool, twist/choice, and main-base reserve explicitly. `tools/lib/design_brief.py`
refuses the map if any line is missing, still holds a placeholder, or lacks concrete words/numbers.
- Per offered system and key building (e.g. outpost upgrades, altar): what decision it creates, what it concretely gives, and what happens if ignored.
  SYSTEM_VALUE: <system or key building> :: <decision it creates> :: <concrete benefit> :: <what happens if ignored>
- Total rescuable units (use 0 if none): count, total resource/army value, and why that many.
  RESCUE_BUDGET: <total count> :: <total resource/army value> :: <why that many>
- Per twist or claimed choice (use none with reason if linear): can the player bypass it, is that intended, and do dialogue and quest text agree?
  CHOICE_INTEGRITY: <choice or twist> :: <bypassable? yes/no and how> :: <intended? do dialogue and quest text agree?>
- Main-base total resource reserve (deliberate number, not accidental stacked mines).
  MAIN_BASE_RESERVE: <total gold/resource number> :: <source breakdown and why that number>

Coherence exception/justification lines (only when needed; 4+ concrete words each):
- `HERO_ARCHETYPE_OK <heroId> :: <reason>` (when a hero intentionally pairs INT/caster traits with a melee attack; that is a WARN, never a FAIL)
- `HERO_NAME_OK <heroId> :: <reason>` (rare override when a custom hero shares a stock unit name)
- `ABILITY_TARGET_OK <abilId> :: <reason>` (intentional broader target flags than tooltip wording)
- `TOOLTIP_CONST_OK <abilId> :: <reason>` (script cap/duration intentionally omitted from tooltip)
- `EFFECT_CLEANUP_OK <funcOrVar> :: <reason>` (effect intentionally persistent or cleaned by an indirect system)
- `DROP_REPEAT_OK <itemId> :: <reason>` (intentional repeated item in drop/loot sources)
- `ENEMY_ANSWER_OK <air|invisible|heavy|caster> :: <reason>` (deliberately unanswerable enemy class)
- `COLOCATED_OK <x,y> :: <reason>` (intentional overlapping placement at x,y)
- `MAIN_BASE_RESOURCES: <reason>` (when the player's main base intentionally has 2+ gold mines, including Haunted/Entangled variants; WARN, never FAIL)
- `HERO_DEFEAT_ALTAR_OK: <reason>` (story reason hero death ends the mission even though a revive building exists)
- `IDENTITY_OK <unitId> :: <reason>` (renamed unit deliberately keeping stock stats and look)
- `GATE_SIGNAL_OK <funcOrVar> :: <reason>` (invulnerable target explained elsewhere or intentional)
- `DEAD_PAUSE_OK <func> :: <reason>` (deliberate silent wait > 20 s after completing an objective)
- `SIGNAL_OK <func> :: <reason>` (non-obvious zone-stay/channel interaction deliberately unannounced)

## Delivery gate
`python3 tools/deliver.py <map>` refuses this note if a required line or section is missing (TARGET_DURATION,
OBJECTIVE_PATHS, TECH_LEVEL, ## Characters, ## Design Review, REQUIRED_WHY, PHASES or ## Flow), if it is not
English, or if any check FAILs. It also measures the map against docs/quality-bar.md:
QUALITY_BAND_OK: <reason>     (only when the map is deliberately far below docs/quality-bar.md, e.g. a small interior map)
