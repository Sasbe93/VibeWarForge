# Warcraft III: enemies, AI, waves, creeps and difficulty

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-PLAN-AGAINST-REAL-POWER: Plan enemy strength against the player's real power

- **Rule:** Write a power budget: the player's heroes (levels), army and tech at each phase versus enemy bases, heroes, waves and creeps. The owner is an experienced player: missions are hard from the first chapter and get harder.
- **Why:** On Hard a late chapter had one weak enemy base, no enemy heroes and a first wave of about seven units against three level 7-8 heroes; both side quests were done before the first wave.
- **Verify:** Checks: `gate:design_brief`, `check_difficulty`. Design brief POWER_BUDGET line (gate); difficulty checks.
- **Enforcement:** partial

### WC3-FOUR-DIFFICULTIES: In-game difficulty selection: Easy, Normal, Hard, Brutal

- **Rule:** Every standalone mission has an in-game difficulty dialog with Easy, Normal, Hard and Brutal that scale noticeably (wave size and frequency, defenders, creep strength, timers). The screen is fully black during the selection. Hard must not play easy.
- **Why:** Hard played like Normal; units were visible behind the difficulty dialog.
- **Verify:** Checks: `check_difficulty`, `check_dialog_fade`, `check_start_screen`. Difficulty and dialog checks.
- **Enforcement:** automated

### WC3-NO-HP-SCALING: Difficulty never scales hit points

- **Rule:** Do not scale HP with handicap or max-HP multipliers unless a campaign rule says so; enemies keep stock HP. Scale with wave size and frequency, defenders, timers and creep strength.
- **Why:** Hard was made by inflating HP, which felt spongy.
- **Verify:** Checks: `difficulty_hp_scaling`. HP scaling check.
- **Enforcement:** automated

### WC3-PREPLACED-FUNDED-AI: Enemy AI bases are preplaced, funded and attack from the start

- **Rule:** Campaign AI opponents start with a complete preplaced base (production, tech, farms) and generous gold and lumber, run a Blizzard-style campaign AI script and launch their own attacks; workers gather like Blizzard campaign AI. Verify the AI launches attacks in simulation and on an observation test map.
- **Why:** An editor-template AI never attacked because it waited to discover the player under the black mask.
- **Verify:** Checks: `check_campaign_ai`, `ai_timeline`. Campaign AI checks and AI timeline.
- **Enforcement:** automated

### WC3-WAVES-AS-ONE-ARMY: Waves gather and arrive as one army

- **Rule:** Attack waves gather at a rally point and leave when complete, arrive together, attack-move (fight when attacked, pick sensible targets, regroup or retreat when losing) and attack into the base, re-issuing orders until dead; never idle in front of the base. Small raids only by design.
- **Why:** Units trickled in one by one and stood idle outside the base.
- **Verify:** Checks: `check_campaign_ai`, `check_raid_orders`. Campaign AI trickle and raid order checks.
- **Enforcement:** automated

### WC3-ENEMY-ROSTER-PLAUSIBLE: Every enemy unit type makes story sense

- **Rule:** Check each enemy unit type for story plausibility and replace implausible ones; where it fits give the enemy a signature attacking unit. Missions regularly feature enemy heroes or challenging bosses.
- **Why:** Stock units appeared that did not belong to the faction; missions had no enemy heroes.
- **Verify:** Checks: `check_enemy_roster`. Enemy roster check.
- **Enforcement:** automated

### WC3-AI-IGNORES-CREEPS: Enemy AI and creeps leave each other alone

- **Rule:** Enemy computer players do not attack creeps; make them mutually passive and route waves around camps (exception AI_CREEPS_OK by design).
- **Why:** Enemy waves wasted themselves on creep camps.
- **Verify:** Checks: `check_ai_creeps`. AI-creeps check.
- **Enforcement:** automated

### WC3-CREEP-DISTANCE: Creep camps keep their distance from bases

- **Rule:** Creep camps stay well outside acquisition range of any base (about 1200-1500+ wu from player buildings). In base missions creeps do not stand in the middle of roads.
- **Why:** Creeps attacked the base at second 1.
- **Verify:** Checks: `check_creep_distance`. Creep distance check.
- **Enforcement:** automated

### WC3-CREEP-CAMP-ARRANGEMENT: Creeps stand believably, scale with progress

- **Rule:** Creep camps are arranged naturally and loosely, facing the approach or the camp's focal point, never in neat rows. In versus and multiplayer maps the approach is still measured from the first player start (player 0), so a camp on the far side must also read as facing that approach or its focal point; facing only its own team's nearest road can leave it with its back to the measured approach. Guards stand on the open approach side of the mine or building. Strength and loot scale with campaign position.
- **Why:** Creeps stood in rows; late creeps were trivial while loot was high. In a versus map, jungle camps faced toward their own team's nearest base road, and 6 of 12 camps failed `camp_facing` because the check measures the approach from the player-0 start (issue #28).
- **Verify:** Checks: `check_camp_facing`, `camp_metrics`. Camp facing check.
- **Enforcement:** partial

### WC3-SPAWN-ORIGINS: Raider spawns have a plausible visible origin

- **Rule:** Spawn points are far from the player base and have a visible origin (camp, cave, gate, road at the map edge, building), with a strong arrival effect; never units appearing out of plain forest.
- **Why:** Raiders appeared out of a forest beside the base.
- **Verify:** Checks: `check_spawn_origin`. Spawn origin check.
- **Enforcement:** automated

### WC3-OBJECTIVE-GUARD-RESPONSE: Objective structures defend themselves

- **Rule:** Every attackable objective structure has a guard-response trigger so it cannot be sniped from out of range. Units never attack own or allied structures.
- **Why:** Objectives were sniped with no reaction; allied units attacked friendly buildings.
- **Verify:** Checks: `check_objective_guard`, `friendly_fire_orders`. Objective guard and friendly-fire checks.
- **Enforcement:** automated

### WC3-PRESSURE-SURVIVES-FIRST-BASE: Pressure survives the first enemy base

- **Rule:** Attacks come from at least two independent sources; an enemy base near the start must not remove all pressure when it falls early.
- **Why:** Destroying the nearest base ended all attacks.
- **Verify:** Checks: `check_enemy_base_pressure`. Enemy base pressure check.
- **Enforcement:** automated

### WC3-BOSSES: Bosses are strong, plausible and varied

- **Rule:** Bosses get real HP and damage, physically plausible mechanics with matching animations (a diving boss first retreats into water), stay within the difficulty curve, and vary their mechanics ("retreat at X% HP" is not a default).
- **Why:** A wyrm boss was too weak and vanished instead of submerging.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-NO-AUTO-TRANSITION-IN-COMBAT: No teleport or transition while combat is unresolved

- **Rule:** When an objective completes, never auto-transition or teleport while its attackers are still alive.
- **Why:** The player was teleported away mid-fight.
- **Verify:** Checks: `check_phase_wait`. Phase wait check.
- **Enforcement:** partial
