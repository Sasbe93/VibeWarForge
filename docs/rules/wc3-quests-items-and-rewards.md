# Warcraft III: quests, captives, items and rewards

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-QUEST-MESSAGES-BLIZZARD-STYLE: Quest updates like Blizzard's

- **Rule:** New quest: DISCOVERED message; each progress step: UPDATED with the quest sound; COMPLETED and FAILED with their sounds. No raw "|n" codes. Requirement lines are short and fully readable in the quest log.
- **Why:** Quests changed silently; requirement lines were cut off.
- **Verify:** Checks: `check_quest_messages`, `check_quest_text_length`. Quest message and text length checks.
- **Enforcement:** automated

### WC3-QUESTS-COMPLETE-BEFORE-VICTORY: No victory with an open main quest

- **Rule:** All required quests are marked completed before victory, and victory never fires while a main quest is still open.
- **Why:** Killing the last enemy building ended the chapter while the escort quest was still open.
- **Verify:** Checks: `check_quest_completion`. Quest completion check.
- **Enforcement:** automated

### WC3-ARRIVAL-RADIUS-MATCHES-ROUTE: Arrival conditions match the route

- **Rule:** An escort or delivery arrival radius must include the route's last waypoint; test the arrival from where the units actually stop.
- **Why:** The last waypoint was 640 wu from the target while arrival needed under 520 wu; the quest never completed.
- **Verify:** Checks: `escort_orders`. Escort order check; trigger test.
- **Enforcement:** partial

### WC3-SURVIVAL-QUEST-TEXT: Survival quests say only who must survive

- **Rule:** Survival quests say "X must survive" without revealing until when; update them when a scripted death happens, and remove them once a base can revive the hero.
- **Why:** A "must survive" line stayed although an altar could revive the hero.
- **Verify:** Checks: `survival_quest_text`. Survival quest text check.
- **Enforcement:** automated

### WC3-QUEST-INTRODUCED-BY-A-LINE: Every quest discovery is introduced

- **Rule:** Every quest discovery is introduced by a character line or short cutscene right before; side quests are hinted early (after the 60-120 s post-intro delay), not only on arrival.
- **Why:** Quests popped up with no comment.
- **Verify:** Checks: `check_quest_reveal`. Quest reveal check.
- **Enforcement:** automated

### WC3-HINT-BEFORE-SPECIAL-SOLUTION: Hint before a special solution is needed

- **Rule:** If something can only be opened with a specific ability, the player gets a hint first (subtle is fine), except for easter eggs and secret paths. Every destroyable-looking object can also be destroyed by normal means.
- **Why:** A wall could only be broken by one ability nobody mentioned.
- **Verify:** Checks: `check_ability_gates`, `check_ability_softlock`. Ability gate and softlock checks.
- **Enforcement:** automated

### WC3-CAPTIVES-PLAUSIBLE: Captives look imprisoned and make story sense

- **Rule:** Captives are inside cages sized for them (or bound with a fitting effect), the captor/captive relationship makes sense, they are created or freed when their cage breaks and become player-controlled immediately, and rescued NPCs leave afterwards. Optional rescue quests require all captives; markers vanish when the quest is done.
- **Why:** Dwarves kept Crypt Fiends in tiny cages; prisoners stood freely among captors.
- **Verify:** Checks: `check_cages`, `captive_puzzle`, `rescue_order`. Cage and captive checks.
- **Enforcement:** automated

### WC3-REINFORCEMENTS-BEFORE-USE: Reinforcements are reachable before they are needed

- **Rule:** Rescuable reinforcements are reachable before the objective they help with; race timings are measured from the player's real position plus walking time.
- **Why:** Reinforcements could only be freed after the fight they were for.
- **Verify:** Checks: `check_objective_paths`. Manual / objective paths.
- **Enforcement:** partial

### WC3-ITEMS-HAVE-A-REASON: Every item has a reason to be there

- **Rule:** Items come from creep drops, crates, guarded camps, quest rewards or declared secrets; never loose at random spots. Only creeps and bosses drop items; attack waves drop nothing by default.
- **Why:** Items lay around unguarded; every wave unit dropped potions.
- **Verify:** Checks: `check_item_unguarded_loose`, `drop_economy`. Unguarded item and drop checks.
- **Enforcement:** automated

### WC3-ITEM-UNIQUENESS: Permanent items appear once per campaign

- **Rule:** Each permanent item type exists once per campaign (drops, rewards, shops combined); consumables may repeat within a potion cap. Unique items never in faction shops. Obtained items stay diverse across chapters.
- **Why:** The same ring dropped or started in four chapters.
- **Verify:** Checks: `check_campaign_items`, `item_uniqueness`. Campaign item and uniqueness checks.
- **Enforcement:** automated

### WC3-ITEM-MIX: Balanced item mix, few potions

- **Rule:** Each mission has a balanced mix of standard items and interesting non-consumables (passive, aura, on-hit, custom story items); consumables are a minority. Situational items only if usable in the mission.
- **Why:** Healing potions flooded the map.
- **Verify:** Checks: `check_item_usefulness`. Item usefulness check.
- **Enforcement:** automated

### WC3-REWARD-ITEMS-UNIQUE: Special reward items are distinctive

- **Rule:** Quest and boss rewards have a fitting, distinctive icon and a unique effect, never a renamed stat duplicate. Items do not boost hero abilities unless a campaign rule allows it.
- **Why:** A boss "fang" was +12 damage, identical to Claws of Attack +12.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-SHOP-LISTS: Campaign shops have custom sell lists

- **Rule:** Shops sell mostly consumables plus some once-only campaign items, never the default melee stock, and never the same item twice. Neutral shops (Goblin Merchant, Marketplace, Goblin Laboratory) sell through `usei` (Items Sold); race shops sell through `umki` (Items Made). A neutral shop that lists its items only in `umki` shows no custom items. Shops keep their stock shop abilities (neutral shops: `Aneu`/`Avul`/`Apit`); do not clear `uabi`. Each shop item's effect matches its tooltip: do not give several different items the same ability.
- **Why:** A campaign shop sold the melee stock with duplicates. A later playtest found shops with no buyable items because a neutral shop listed items in `umki` and its shop abilities were deleted with an empty `uabi`, and six items shared one ability while their tooltips described different effects.
- **Verify:** Checks: `check_shops`. Shop check: sell field matches the shop base type, `uabi` is not emptied and does not drop the stock shop abilities, and shop items that share one ability do not carry different tooltips. Selftest: `python3 tools/wc3/check_shops.py --selftest`.
- **Enforcement:** automated

### WC3-HIDDEN-ITEMS: Destructibles sometimes hide items

- **Rule:** Like classic campaigns, some crates, barrels or urns occasionally hide an item; creeps occasionally drop items tiered by camp strength. Creep gold only if it can be spent or carried over.
- **Why:** Exploration was never rewarded.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-NO-MUST-SURVIVE-HALL: No "main building must survive" by default

- **Rule:** Classic defeat is losing all buildings or a key hero; a must-survive building only as justified mission design.
- **Why:** A must-survive hall made a mission end on a single sniped building.
- **Verify:** Checks: `check_defeat_condition`, `check_building_defeat`. Defeat condition checks.
- **Enforcement:** automated

### WC3-HUD-SHOWS-WHAT-MATTERS: HUD rows matter now and timers act

- **Rule:** Multiboard rows appear when their phase begins and vanish when they stop mattering; no placeholder values; a countdown always causes something.
- **Why:** A multiboard showed "-:--" and a timer that did nothing.
- **Verify:** Checks: `check_mission_feedback_rules`. Mission feedback rule checks.
- **Enforcement:** automated

### WC3-NO-LEVEL-CAP-ANNOUNCEMENT: Do not announce the level cap

- **Rule:** Do not announce the hero level cap or attack timing in text unless it is part of the campaign design.
- **Why:** Every mission printed its level cap.
- **Verify:** Checks: `check_announce`. Announcement check.
- **Enforcement:** partial

### WC3-ITEM-DROP-USEFULNESS: Usable and varied item drops

- **Rule:** Situational items (reveal items like Dust of Appearance or Gem of True Seeing, Town Portal) must be usable in the mission whether sold, dropped, placed, or granted. Do not repeat the same item across drop tables/loot sources without a justified `DROP_REPEAT_OK <itemId> :: <reason>`.
- **Why:** Dead drops (reveal items with no invisible enemies) and repeated consumables flatten exploration rewards.
- **Verify:** Checks: `check_item_usefulness`. Shop and drop usefulness plus duplicate-drop check.
- **Enforcement:** automated

### WC3-ALTAR-HERO-DEFEAT: Justify hero-death defeat when a revive building exists

- **Rule:** Do not end the mission on hero death while Player 0 owns or receives a hero-reviving altar unless the Design Note states a clear story reason (`HERO_DEFEAT_ALTAR_OK: <reason>`).
- **Why:** An unusable altar beside a hero-must-survive defeat rule feels broken and deceptive.
- **Verify:** Checks: `check_hero_revive`. Checks double-revive, duplicate hero ownership, and altar-vs-defeat conflict.
- **Enforcement:** automated

### WC3-DESIGN-COHERENCE-BRIEF: Explicit systems, rescues, choices and main reserve

- **Rule:** Every Design Note must declare `SYSTEM_VALUE:` (per offered system/key building: decision, benefit, cost of ignoring), `RESCUE_BUDGET:` (count, total value, why that many), `CHOICE_INTEGRITY:` (bypassable? dialogue and quest text agree?), and `MAIN_BASE_RESERVE:` (explicit resource total).
- **Why:** Unchecked optional systems, excessive free rescues, fake sacrifice choices, and accidental double resources slip past technical checks.
- **Verify:** Checks: `gate:design_brief`. Enforced by `tools/lib/design_brief.py`.
- **Enforcement:** automated

### WC3-MP-QUEST-LOG-INFO: Multiplayer custom maps explain themselves in the quest log

- **Rule:** In multiplayer custom maps (MOBA, coop, competitive, survival and other fun-map variants), the quest log contains the victory condition, an explanation of every special feature, and the credits when the map has credits. Declare the special features in the Design Note as `SPECIAL_FEATURES: <name>; <name>` and credits as `CREDITS:` or a `## Credits` section. Campaign missions keep their story objectives; this rule does not change them.
- **Why:** A multiplayer custom map's quest log stated neither how to win nor what its special features do, and listed no credits, so new players could not learn the game mode in the game and credits were not findable (issue #24).
- **Verify:** Checks: `check_mp_quest_log`. A missing victory entry, missing feature explanations, undeclared features and missing credits are WARNs because text matching is heuristic; review them in the self-review. Selftest: `python3 tools/wc3/check_mp_quest_log.py --selftest`.
- **Enforcement:** partial

### WC3-MOBA-MATCH-INFORMATION: Hero matches show kills and item progression to everyone

- **Rule:** In MOBA, arena and similar multiplayer maps with heroes, the match information layer lets every human player follow the match state. A hero kill is announced to all players with the killer and the victim named (a kill feed or equivalent message), not only as a generic death notice. Item progression of computer-controlled heroes is visible too: bot purchases and pickups are announced to the human players, not only to the bot's own slot, and bots pick up nearby dropped items that suit them instead of ignoring ground loot. How and where this is shown (text, multiboard, icons) is a design choice.
- **Why:** In a playtest of a hero map, players could not tell who killed whom because a hero death announced only a generic notice, bot purchase messages went only to the bot slot, and bots never picked up dropped items, so bots never visibly gained items (issue #38).
- **Verify:** Self-review lists the hero-death announcement and checks that it names killer and victim, and lists how bot item purchases and pickups reach human players; confirm in a playtest (cannot be proven statically).
- **Enforcement:** manual

### WC3-GOLD-AWARD-FEEDBACK: Gold awards show amount and source

- **Rule:** Every gold award gives immediate player-visible feedback with the amount gained and its source (floating text, a message, or an equivalent display), so income from kills, objectives, periodic ticks and bonuses is attributable at the moment it happens. The standard engine bounty text, which already shows amount and source, satisfies this for the kills it covers. Custom gold changes that the engine does not announce need their own feedback. How the feedback is shown is a design choice.
- **Why:** In a playtest the gold total changed, but no floating text or message showed how much gold was gained or which action or source awarded it, so players could not tell whether kills, objectives or periodic income had paid out (issue #33).
- **Verify:** Manual: list each gold award in the self-review with the feedback that shows its amount and source, and confirm it in a playtest (scripted awards and their text cannot be matched reliably by a static check).
- **Enforcement:** manual
