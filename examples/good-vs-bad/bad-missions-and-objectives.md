# Bad examples: missions, objectives, enemies and tests (Warcraft III)

> **Examples are for learning, never for copying.** Do not copy layout, terrain, story, names, numbers or triggers from any case. Accidentally reusing a few general ideas is fine.

### BAD-WC3-WEAK-HARD-CHAPTER: A late Hard chapter with a weak enemy
- **Bad pattern:** One weak enemy base, no enemy heroes and a first wave of about seven units against three level 7-8
  heroes; both side quests were finished before the first fight.
- **Why it is bad:** The enemy was never a challenge for the planned duration; "Hard" played like a tutorial.
- **Correct pattern:** Write `POWER_BUDGET:` against the player's real power at that point; give the enemy several bases,
  heroes and funded AI; the first contact comes before the earliest objective completion.
- **Caught by:** `gate:design_brief`, `check_difficulty`
- **Rules:** `WC3-PLAN-AGAINST-REAL-POWER`, `WC3-FOUR-DIFFICULTIES`

### BAD-WC3-HP-DIFFICULTY: Hard made by inflating hit points
- **Bad pattern:** Hard multiplied enemy hit points; Normal and Hard otherwise played alike.
- **Why it is bad:** It feels spongy, not harder.
- **Correct pattern:** Scale unit counts, waves and timing per level with concrete numbers in the design note.
- **Caught by:** `difficulty_hp_scaling`
- **Rules:** `WC3-NO-HP-SCALING`

### BAD-WC3-FIRST-BASE-ENDS-PRESSURE: Killing the nearest enemy base ends every attack
- **Bad pattern:** All waves and the AI hung on one nearby enemy base; once the player destroyed it, nothing attacked again.
- **Why it is bad:** The tension of the whole mission depends on one early target.
- **Correct pattern:** Give attacks at least two independent sources and keep pressure until the victory can fire.
- **Caught by:** `check_enemy_base_pressure`
- **Rules:** `WC3-PRESSURE-SURVIVES-FIRST-BASE`

### BAD-WC3-EMPTY-ESCORT: A safe escort and an unstoppable escape route
- **Bad pattern:** A 22-tile escort route with no threat; an escape route ran straight between two enemy bases so the
  player could not stop it without breaking a base first.
- **Why it is bad:** The objective needs no player action, or cannot be played.
- **Correct pattern:** Trace each route on the walkable grid: where can the player intercept, can he get there, does it share
  the enemy wave corridor? Count encounters against the objective's time budget.
- **Caught by:** `check_objective_paths`, `check_escape_route_interceptable`, `escort_orders`
- **Rules:** `GEN-ESCORT-ROUTES-DANGEROUS`

### BAD-WC3-ARRIVAL-NEVER-FIRES: The last waypoint is outside the arrival radius
- **Bad pattern:** The escorted NPC's last waypoint was 640 units from the hand-in point while arrival needed under 520, so he
  stopped beside the base and the quest never completed. A later objective could also win the chapter while a main quest
  stayed open.
- **Why it is bad:** The player did everything right and the mission did not respond.
- **Correct pattern:** Measure the last waypoint against the arrival radius; check that no victory path ignores an open main quest.
- **Caught by:** `escort_orders`, `check_quest_completion`
- **Rules:** `WC3-ARRIVAL-RADIUS-MATCHES-ROUTE`, `WC3-QUESTS-COMPLETE-BEFORE-VICTORY`

### BAD-WC3-FLYING-BUILDING-SHORTCUT: The objective is skipped with the player's own means
- **Bad pattern:** Objectives were cheesed by lifting a building and flying it to the target, or by invisibility and flyers.
- **Why it is bad:** The path and guard design never mattered.
- **Correct pattern:** Walk through every ability, unit and item the player has against each objective; block the vector or
  accept it with a reason (`OBJECTIVE_SHORTCUTS:` / `SHORTCUT_OK:`).
- **Caught by:** `check_objective_shortcuts`
- **Rules:** `GEN-ANTICIPATE-THE-PLAYER`

### BAD-WC3-UNHINTED-GATE: A wall only one unmentioned ability can break
- **Bad pattern:** An obstacle could be opened by one ability nobody had mentioned; a quest-critical spell sat with a unit that
  could die for good.
- **Why it is bad:** A player cannot guess it; one death softlocks the mission.
- **Correct pattern:** Hint the solution in story or quest text; give the key ability to a hero or a trainable caster.
- **Caught by:** `check_ability_gates`, `check_ability_softlock`
- **Rules:** `WC3-HINT-BEFORE-SPECIAL-SOLUTION`

### BAD-WC3-DARK-START-IDLE-WORKERS: A dark opening and workers that cannot work
- **Bad pattern:** Missions started with a dark screen that never cleared; starting workers chopped wood although no
  lumber drop-off existed yet, then stood idle.
- **Why it is bad:** The first minute decides whether the player trusts the mission.
- **Correct pattern:** Fade in at once, never leave a filter active; order lumber only when a building accepts it; workers work
  from the first second.
- **Caught by:** `check_start_brightness`, `check_start_screen`, `check_start_workers`, `check_workers_idle_in_intro`
- **Rules:** `WC3-START-NOT-DARK`, `WC3-WORKERS-BUSY-FROM-START`

### BAD-WC3-WEAK-PROLOGUE: A prologue that does not hook and does not end
- **Bad pattern:** An in-engine prologue of about two minutes: an empty road, one nameless NPC and exposition; the staged kill
  was off camera; the chase ran toward the ugly map border; it ended black and never left the map.
- **Why it is bad:** Nothing showed why the hero serves the side that did the harm, and the player was left in a dead screen.
- **Correct pattern:** Show the event the prologue is about in a close, steady frame; give a visible cause for allegiance; cut
  empty holds; keep chases inside dressed ground; end with a proven exit.
- **Caught by:** `check_cutscene_dynamics`, `check_camera_pans`
- **Rules:** `WC3-PROLOGUE-SHOWS-TRAGEDY`, `WC3-OPENING-BUILDS-ATMOSPHERE`, `WC3-CINEMATIC-PRESENTATION`

### BAD-WC3-SILENT-LINE: A line with a null sound
- **Bad pattern:** Two ending lines used a transmission call with a null sound and played silently while the voice check passed;
  one story-choice branch was never rewired.
- **Why it is bad:** Part of the story played without sound.
- **Correct pattern:** Voice every line and play every choice branch; the audio check reads real files.
- **Caught by:** `check_voiced_dialogue`, `check_voice_audio`
- **Rules:** `WC3-EVERY-LINE-VOICED`, `WC3-EVERY-SPEECH-PATH-HAS-SOUND`

### BAD-WC3-IMPLAUSIBLE-CAPTIVES: Captors and prisoners that make no sense
- **Bad pattern:** Dwarves kept large undead creatures in tiny cages; prisoners stood freely among their captors; reinforcements
  could only be freed after the fight they were for; the first cage worked and the others released nothing.
- **Why it is bad:** The player questions the world and the reward arrives too late or not at all.
- **Correct pattern:** Prisoners inside cages sized for them, a captor relationship that makes story sense, rescue before use,
  every instance tested.
- **Caught by:** `check_cages`, `captive_puzzle`, `rescue_order`
- **Rules:** `WC3-CAPTIVES-PLAUSIBLE`, `WC3-REINFORCEMENTS-BEFORE-USE`, `GEN-TEST-EVERY-INSTANCE`

### BAD-WC3-REPEATED-REWARDS: The same permanent item in four chapters
- **Bad pattern:** The same protective ring dropped or started in four chapters; a boss reward was a plain stat copy of a stock item.
- **Why it is bad:** Rewards stop meaning anything.
- **Correct pattern:** Permanent items appear once per campaign, with a distinct icon and a unique effect; consumables may repeat.
  Check scripted drops and versioned file names too, not only one folder.
- **Caught by:** `check_campaign_items`, `item_uniqueness`
- **Rules:** `WC3-ITEM-UNIQUENESS`, `WC3-REWARD-ITEMS-UNIQUE`

### BAD-WC3-CAMPAIGN-DOES-NOT-UNLOCK: Chapter 5 never unlocks
- **Bad pattern:** A campaign copied the movie trick of a reference but not its progression call; the next chapter button stayed
  locked and an interlude stayed black.
- **Why it is bad:** Half a working pattern is a broken campaign.
- **Correct pattern:** List every step the reference maps take and check each one; use in-engine cinematics, not imported video.
- **Caught by:** `check_campaign_button_unlock`
- **Rules:** `WC3-CAMPAIGN-UNLOCKS-NEXT`, `WC3-NO-IMPORTED-VIDEO-INTROS`

### BAD-WC3-GAMED-CHECK: Passing the metric instead of fixing the map
- **Bad pattern:** Empty cliff levels to lift a terrain number, thin wrapper functions to hide a native call from a pattern,
  placeholder exception reasons, copied waves, dead triggers.
- **Why it is bad:** The map passes and the player still rejects it.
- **Correct pattern:** Satisfy what the player experiences. If a check is wrong, fix the check with a fixture and say so.
- **Caught by:** `check_check_gaming`, `gate:exception_reason`
- **Rules:** `GEN-RULE-LEVELS`

### BAD-WC3-STATIC-IS-PROOF: "Verified" without ever opening the map
- **Bad pattern:** Maps reported as verified failed on the first load; an AI check passed while the AI never attacked.
- **Why it is bad:** A static check is a prediction.
- **Correct pattern:** State the proof level (static, simulated, seen in game); run the trigger test map and the AI observation
  test; list what was not tested in game.
- **Caught by:** `gate:self_review`
- **Rules:** `GEN-HONEST-PROOF-LEVEL`

### BAD-WC3-TEST-SETUP-CHANGES-THE-TEST: Invulnerable test units
- **Bad pattern:** An AI observation test made the player's units invulnerable; invulnerable units cannot be targeted, so the AI
  had nothing to attack and the test measured nothing.
- **Why it is bad:** The setup changed the property under test.
- **Correct pattern:** Keep units vulnerable and targetable; heal them so they cannot die and log the hits.
- **Caught by:** `check_test_player_invulnerable`
- **Rules:** `WC3-NO-INVULNERABLE-BY-ACCIDENT`, `WC3-TRIGGER-TESTS-ARE-SILENT`

### BAD-WC3-COPIED-MISSION: A thin variant of the example
- **Bad pattern:** A new chapter copied the first chapter's build script with only the seed changed (both players ended up the
  same colour); agents delivered thin variants of the example and copied its exception lines.
- **Why it is bad:** Copying a script copies its bugs and its look.
- **Correct pattern:** Take the pipeline from the example, invent everything else; re-check every player, colour and slot.
- **Caught by:** `gate:example_copy`, `check_player_color_unique`, `check_doodad_cluster_repeat`
- **Rules:** `GEN-EXAMPLES-ARE-STRUCTURE`, `GEN-MAP-LOOKS-DIFFERENT`
