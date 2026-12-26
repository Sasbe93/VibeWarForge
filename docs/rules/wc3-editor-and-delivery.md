# Warcraft III: editor, imports, campaign files, test maps and delivery

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-OPENS-IN-WORLD-EDITOR: Every map opens and stays editable in the World Editor

- **Rule:** Never protect a map. Every delivered map loads in the game AND opens in the World Editor with valid war3map.wtg/war3map.wct, a full (listfile) and every object, doodad and region visible, because the owner opens campaign maps in the editor himself.
- **Why:** Maps that only ran in game could not be opened or edited; logic that lived only in a raw script was lost when the map was saved in the editor.
- **Verify:** Checks: `check_w3x`, `check_map_loadable`. Structural and loadability checks; the owner confirms in the editor.
- **Enforcement:** partial

### WC3-ONE-STRUCTURAL-CHECK: Repack maps only with the repository MPQ writer

- **Rule:** Write maps with the repository MPQ writer (raw repack keeps the 512-byte header) and re-run the structural check after every repack.
- **Why:** Hand-rolled archives lost the header or the listfile and stopped opening.
- **Verify:** Checks: `check_w3x`. check_w3x.
- **Enforcement:** automated

### WC3-HERO-PROPER-NAMES: Name heroes with the hero-name API

- **Rule:** Give a hero its proper name with BlzSetHeroProperName, or with the unit data proper-name fields (upro plus upru=1). Never use BlzSetUnitName on a hero: it replaces the class line and the hero shows the wrong text.
- **Why:** A hero showed its own name twice and lost its class line.
- **Verify:** Checks: `check_name_fit`. Name-fit check; read the hero panel in game.
- **Enforcement:** partial

### WC3-REISSUE-ORDERS-AFTER-MOVES: Moving a unit by script clears its orders

- **Rule:** SetUnitPosition clears a unit's orders. Re-issue orders after every scripted move and give scripted armies an idle watchdog that sends idle units back to their target.
- **Why:** A hero used an ability on a burrowed unit, killed it, and stood still for the rest of the mission; a wave stopped after a teleport.
- **Verify:** Checks: `check_raid_orders`, `check_stall_watchdog`. Raid-order and stall-watchdog checks; watch every scripted army until it reaches its target.
- **Enforcement:** partial

### WC3-PERIODIC-TIMER-RESUME: Do not pause and resume periodic timers

- **Rule:** PauseTimer followed by ResumeTimer turns a periodic timer into a one-shot. Rebuild periodic timers instead of resuming them after a cinematic.
- **Why:** Waves stopped for good after the first mid-mission cinematic.
- **Verify:** Checks: `check_resume_timer`. Resume-timer check.
- **Enforcement:** automated

### WC3-EVERY-SPEECH-PATH-HAS-SOUND: Every dialogue path plays its sound

- **Rule:** Every speech function (story lines, transmissions, typed variants, choice lines) plays its voice file. When a voice tool rewires one family of speech calls, check the others too.
- **Why:** One transmission variant was never rewired and the last line of a story choice was silent.
- **Verify:** Checks: `check_voiced_dialogue`. Voiced-dialogue check; play each choice branch.
- **Enforcement:** automated

### WC3-NO-INVULNERABLE-BY-ACCIDENT: Nothing is invulnerable by accident

- **Rule:** Important passive NPCs (quest givers, story characters) are invulnerable unless the story lets them die; everything else, including critters, is killable.
- **Why:** Builders left critters and decoration units invulnerable; a quest giver could be killed before he spoke.
- **Verify:** Checks: `check_invulnerable_units`. Invulnerable-units check.
- **Enforcement:** automated

### WC3-CAMPAIGN-UNLOCKS-NEXT: A campaign chapter unlocks the next one

- **Rule:** Every chapter that continues the campaign unlocks the next map button and actually loads it; interlude maps end and continue on their own.
- **Why:** An interlude stayed black and never continued; the mission selection stayed locked.
- **Verify:** Checks: `check_campaign_button_unlock`. Campaign button check; play each transition once.
- **Enforcement:** partial

### WC3-NO-IMPORTED-VIDEO-INTROS: In-engine cinematics, not imported video

- **Rule:** Build intros, prologues and interludes in the engine (cinematic mode, cameras, units). Do not rely on imported video files.
- **Why:** Imported video stayed black on the owner's game build.
- **Verify:** Manual: no video files among the imports.
- **Enforcement:** manual

### WC3-LOADING-SCREENS-PER-CHAPTER: A painted loading screen per chapter

- **Rule:** Each campaign chapter gets its own loading screen in genuine Warcraft III style: a painted motif from that chapter's story, title, and the loading-bar frame. No generic images.
- **Why:** Generic, reused loading images made chapters indistinguishable.
- **Verify:** Manual: look at each loading screen.
- **Enforcement:** manual

### WC3-MODELS-RATED-AND-CREDITED: Imported models are well rated and credited

- **Rule:** Import a custom model only when no stock model fits. Use models from a reputable model repository with a 4-5 star rating and several votes, record URL, author, rating, votes and licence in the credits, and prefer adapting a stock model (scale, proportions) so original textures and animations stay.
- **Why:** Unrated imports looked out of place and had no credits.
- **Verify:** Checks: `check_unique_models`. Model-import helper records credits; reviewer checks the credits file.
- **Enforcement:** partial

### WC3-MODEL-SIZE-BUDGET: Users are told the map size limits before custom models are added

- **Rule:** Before the first custom or imported model (or other large imported asset) is added, tell the user the map file size limit of the target version (4 MB before 1.24b, 8 MB from 1.24b, 128 MB from 1.27b, 256 MB later, about 500 MB in current Reforged), the estimated size per model including textures and portrait, how many such models fit, the download time for players in the lobby, and the budget tips. Record `SIZE_BUDGET: <MB> :: <target version> :: <reason>` in the design note, track the running map size with `python3 tools/wc3/check_size_budget.py <map.w3x> --target <version>`, and warn the user when it passes the warning threshold (default half of the version limit) or the planned models no longer fit. Details and sources: `docs/wc3-custom-model-size-budget.md`.
- **Why:** Custom models, especially Reforged HD models with several texture layers, can make a map too large to host or slow to download, and users should know the budget before models are built.
- **Verify:** Manual: the design note or delivery notes show that the user was informed and state the final map size; `tools/wc3/check_size_budget.py` reports the size and warns (standalone, not in the delivery gate).
- **Enforcement:** manual

### WC3-3D-PORTRAITS: Portraits are real 3D portrait models

- **Rule:** Unit portraits use 3D portrait models derived from the unit's own model (same geometry and textures, portrait and talk animations). A 2D image only on explicit request, in addition.
- **Why:** A flat 2D portrait looked broken in the HUD.
- **Verify:** Manual: select each custom unit in game.
- **Enforcement:** manual

### WC3-PLAN-NEW-CONTENT-PRESENTED: Present planned units and heroes before building them

- **Rule:** When a race gets new units or heroes, list them with role, abilities, models used and model links before building them, and ask how they will be tested.
- **Why:** Units were built with models the owner had never seen and could not judge.
- **Verify:** Manual: the plan is in the design note.
- **Enforcement:** manual

### WC3-TEST-MAPS-HAVE-DIFFICULTY-DIALOG: Test maps choose difficulty in a dialog

- **Rule:** A stand-alone test map (not a campaign chapter) lets the player choose the difficulty in a dialog at the start, and its default enemy strength is not lower than a real campaign mission.
- **Why:** Test missions were far too easy and could not be played on Hard without a campaign.
- **Verify:** Checks: `check_difficulty`. Difficulty check.
- **Enforcement:** partial

### WC3-TRIGGER-TESTS-ARE-SILENT: Trigger tests do not spoil the story

- **Rule:** Automatic trigger-test maps mute dialogue and voice unless the spoiler option is on; the player's test units must not be made invulnerable in an AI observation test.
- **Why:** A test map played the whole story to the owner before he had played the mission.
- **Verify:** Checks: `check_test_player_invulnerable`, `check_test_map_name`. Test-map checks.
- **Enforcement:** automated

### WC3-HOTKEY-SCHEME-IS-A-CAMPAIGN-RULE: Hotkey scheme is a campaign rule

- **Rule:** Classic standard: Blizzard default hotkeys. A QWER layout is an optional campaign rule, stated in the campaign design note and used consistently in every chapter.
- **Why:** Hotkeys changed between chapters of one campaign.
- **Verify:** Checks: `check_button_layout`. Button-layout check covers positions; the scheme is manual.
- **Enforcement:** partial

### WC3-ITEMS-DO-NOT-BOOST-ABILITIES: Items do not modify hero abilities by default

- **Rule:** Items must not change or strengthen a hero's abilities unless that is a deliberate campaign-wide rule stated in the campaign design note.
- **Why:** An item that doubled one ability made a hero trivialise a chapter.
- **Verify:** Checks: `check_item_usefulness`. Item-usefulness check lists item effects; the rule itself is manual.
- **Enforcement:** partial

### WC3-SCORESCREEN-ART: Score screen icons and art are valid

- **Rule:** Custom races and heroes have valid score-screen icons and art; no green missing textures anywhere in the HUD.
- **Why:** The score screen showed green squares for a custom race.
- **Verify:** Checks: `check_scorescreen_icons`. Score-screen icon check.
- **Enforcement:** automated

### WC3-TRIGGERS-EDITABLE-IN-THE-EDITOR: Map code stays editable in the trigger editor

- **Rule:** Trigger and ability code is plain JASS that the user can open and edit in the World Editor trigger editor, not only the compiled output of an external language.
- **Why:** Code generated only by an external toolchain could not be maintained in the editor.
- **Verify:** Manual: open the map in the World Editor.
- **Enforcement:** manual

### WC3-EDITOR-OPENS-CLEANLY: A delivered map opens in the target editor without errors

- **Rule:** A map that runs in game but shows errors when opened in the World Editor is not cleanly delivered. The forge builds the TFT 1.31 map format (`w3i` version 25, 1.31 object data and doodad strings). Keep delivered maps within that format unless the Design Note declares `TARGET_VERSION: <version> :: <reason>` for a deliberately newer target, and name the target version in the delivery report. If the user reports editor errors (missing `WESTRING_DOOD_*` strings, unknown database fields, environment map failures), treat the map as not cleanly delivered and check the file versions and object data against the declared target.
- **Why:** A delivered multiplayer map ran in game, but opening it in the editor produced many missing doodad strings, unknown database fields and a tileset environment map failure, because it carried newer-generation data than the editor understood.
- **Verify:** `w3i` version and object-data files match the declared target; user report of editor errors is handled as a delivery defect.
- **Enforcement:** manual

### WC3-END-DIALOGS-HUMAN-PLAYERS: End dialogs only for human players who are playing

- **Rule:** At the end of a multiplayer match, call the victory or defeat dialog (`CustomVictoryBJ`, `CustomDefeatBJ`) only for human players who are actually playing. A loop over slots, or a `ForForce` enumeration, must skip computer slots and slots that are not playing: require `GetPlayerController(...) == MAP_CONTROL_USER` and `GetPlayerSlotState(...) == PLAYER_SLOT_STATE_PLAYING` before the dialog call.
- **Why:** A multiplayer end sequence looped over every team slot and called the victory or defeat dialog regardless of controller or slot state. The stats screen then threw the local player out.
- **Verify:** Checks: `check_end_dialogs`. Flags `CustomVictoryBJ`/`CustomDefeatBJ` in a slot loop or `ForForce` callback that lacks both guards. Selftest: `python3 tools/wc3/check_end_dialogs.py --selftest`.
- **Enforcement:** automated

### WC3-TESTMAP-HINTS-AND-STAGE-DRIVE: Always pass hints to the race test generator and cover every phase

- **Rule:** Whenever generating a unit/ability test map with `tools/wc3/race_testmap/gen_testmap.py`, always pass `--hints <hints.json>` for custom abilities and inspect the printed `PLANNED TESTS` mode/order/metrics table before delivery so no active ability on a non-stock base silently falls back to `PASSIVE`. For staged or phase-chain missions, ship a complete `.ttdrive.j` stage drive walking every phase through the real mission tick functions before running delivery trigger tests.
- **Why:** Running `gen_testmap.py` without an existing hints file planned active abilities on non-stock bases as `PASSIVE` (mode 6) so they were never cast; an incomplete stage drive left late phases, quests and victory unreached.
- **Verify:** Checks: `check_quest_stage_drive`, plus `gen_testmap.py` warns when `--hints` is omitted (and names any sibling `*hints*.json`) and prints the full planned mode/order/metrics table; `plan.py` errors on silent active-as-PASSIVE bases (issue #50).
- **Enforcement:** partial

### WC3-TESTMAP-INSPECTABLE-UNITS: Auto and unit test maps allow selecting units for inspection

- **Rule:** Generated auto trigger tests and unit/ability test maps must let the observer click and select units to inspect name, stats, abilities and buffs when the map is visible. Do not disable selection or wipe the observer's selection every tick in visible mode; in race test maps remove only the single checked unit (`SelectUnitRemoveForPlayer`) when ending a selection check rather than calling `ClearSelectionForPlayer`. Keep spoiler-protected black screens non-selectable while hidden. Note honestly that JASS cannot tell player orders from script orders on Player 0's own units without risking breaking mission triggers, so the visible-mode hint asks the observer to inspect without issuing orders.
- **Why:** Repeated `EnableSelect(false)` and `ClearSelectionForPlayer` every 0.03 s prevented observers from inspecting any unit in trigger tests, and race tests wiped manual clicks after each check.
- **Verify:** Manual check in game when running `-spoiler on` / visible unit test maps, plus static assertions in `tools/wc3/selftest_audit_fixes.py`.
- **Enforcement:** manual

### WC3-STAGE-DRIVE-BUDGET: Stage drive budget must cover the whole phase chain

- **Rule:** In mission trigger tests with a `.ttdrive.j` stage drive, `TT_DRIVESTEPS` must be large enough to walk the entire phase chain (or each drive step must advance a complete phase). `gen_trigger_test.py` auto-sizes `TT_DRIVESTEPS` from the drive file (minimum 32, override with `--drive-steps N`). If the drive hits `TT_DRIVESTEPS` before reaching `gTTDriveDone`, victory or defeat, the harness must report a distinct `BUDGET EXHAUSTED` failure instead of silently stopping and letting late quests fail as broken mission logic.
- **Why:** A hardcoded 12-step budget ran out partway through a long multi-phase mission, producing misleading failures on late quests, timers and victory that had never been reached.
- **Verify:** Static assertions on `gen_trigger_test.py` (`estimate_drive_steps`, `--drive-steps`, `BUDGET EXHAUSTED`) in `tools/wc3/selftest_audit_fixes.py`.
- **Enforcement:** manual

### WC3-OBJ-BASE-ID-EXISTS: Every custom object orig/base id must exist in stock WC3 data

- **Rule:** Every entry in `war3map.w3a`, `war3map.w3u`, `war3map.w3t`, `war3map.w3b`, `war3map.w3d`, `war3map.w3h` and `war3map.w3q` must reference an `orig`/base id that exists in the corresponding stock WC3 data table (`abilitydata.slk`, `unitdata.slk`, `itemdata.slk`, `destructabledata.slk`, `doodads.slk`, `abilitybuffdata.slk`, `upgradedata.slk`, plus `*abilityfunc.txt`/`*unitfunc.txt`). A nonexistent base id silently leaves custom abilities at level 0 in game so casts never fire.
- **Why:** A custom ability built on a plausible-looking but nonexistent stock ability id passed delivery checks and failed in game with ability level 0 and rejected casts.
- **Verify:** Checks: `check_obj_base_ids`. Fails on any unknown `orig` id (supports v1/v2/v3 object data; emits `WATCH` when stock data is unavailable). Exemption: `OBJ_BASE_OK <id> :: <reason>`. Selftest: `python3 tools/wc3/check_obj_base_ids.py --selftest`.
- **Enforcement:** automated

### WC3-TESTMAP-POST-VICTORY-NO-STALL: No post-victory stall FAIL, true step upper bound, repeat collapse

- **Rule:** In generated mission trigger tests, reaching victory or defeat for the first time resets the watchdog clock, raises the limit for the outro/report phase and renames the active phase so the outro cannot falsely stall-fail as the previous hold step. Hold loops measure real elapsed game time via `gTTClock`, stage-drive waits exit immediately when victory fires, `TT_STEPS` is a true upper bound including stage-drive steps and final report checks, and consecutive identical `TT_Log` lines collapse with a repeat count so failures stay readable.
- **Why:** A mission run reached victory and then stall-failed in the outro at step 49 against a stated maximum of 47 steps because victory did not reset the watchdog, hold loops counted fixed ticks instead of elapsed time and `TT_STEPS` excluded drive/report steps.
- **Verify:** Static assertions on `gen_trigger_test.py` in `tools/wc3/selftest_audit_fixes.py`.
- **Enforcement:** manual

### WC3-LEVEL-CHAIN-STAGE-DRIVE: Level task-chain maps must ship a stage drive to victory

- **Rule:** Every level-based or staged mission whose required quest spans multiple levels, stages or a task chain must ship a sibling `<map>.ttdrive.j` stage drive (`TestStageDrive` + `TestStageRead`) that walks the hero through every level and real task tick function all the way to victory. Without it, MainRun cannot prove the victory path. (Complements `WC3-TESTMAP-HINTS-AND-STAGE-DRIVE` and `WC3-STAGE-DRIVE-BUDGET` from commit `d6bf47a`.)
- **Why:** A level-based task-chain map shipped without a `.ttdrive.j` drive file; MainRun ended with `OK 8 FAIL 2` with the required quest incomplete and victory unreached.
- **Verify:** Checks: `check_quest_stage_drive`. Fails (`quest_missing_stage_drive`) when a required wave-, phase-, stage- or level-chain quest lacks a valid sibling `.ttdrive.j` (bare "level" such as "Reach hero level 5" does not trigger FAIL). Exemption: `STAGE_DRIVE_OK <quest title or var> :: <reason>`.
- **Enforcement:** automated
