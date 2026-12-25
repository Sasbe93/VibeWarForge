# Warcraft III: story, cinematics, dialogue and voice

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-OPENING-BUILDS-ATMOSPHERE: Openings build atmosphere before the objective

- **Rule:** (Campaign missions and story chapters only; multiplayer custom/fun maps do not require an intro cinematic unless justified in the Design Note. Skipping the intro also rules out an announcer voice-over or briefing played over a black or covered screen: the draft, lobby or core gameplay opens directly with the map visible.) A chapter opens with an establishing camera flight, then shows (does not tell) the situation (how factions stand toward each other, why people use the key object) before heroes name the goal. A campaign's first mission needs a strong in-engine intro or a separate cinematic-only prologue that hooks; no imported video unless the user approves.
- **Why:** An opening went straight to the objective in two shots; a first mission's intro was too weak to hook. A multiplayer start played an announcer while the screen was black before the draft became visible, which kept the delay of an intro and hid the map (issue #29).
- **Verify:** Checks: `check_cutscene_dynamics`. Cutscene dynamics check; manual.
- **Enforcement:** partial

### WC3-PROLOGUE-SHOWS-TRAGEDY: A prologue shows its key beat on screen

- **Rule:** A cinematic prologue makes the player see the tragedy or turning point (a family attacked, the hero's death and revival) and explains motives, not only where characters met. A prop a beat depends on is visible. Camera flights stay away from the map border, and the map actually ends (not only holds black after the game-end call).
- **Why:** A prologue never showed the killing it was about; the screen stayed black after the end without the map ending.
- **Verify:** Manual; compare with other interludes before writing.
- **Enforcement:** manual

### WC3-START-NOT-DARK: The mission never starts dark

- **Rule:** Start with a black fade-in that clears on every path including skip; start the intro immediately; never leave a fade or filter active.
- **Why:** Missions started with a dark screen that never cleared.
- **Verify:** Checks: `check_start_brightness`, `check_start_screen`. Start brightness and screen checks.
- **Enforcement:** automated

### WC3-CINEMATIC-PRESENTATION: Dynamic, readable cutscenes

- **Rule:** Dialogue in the bottom cinematic bar; characters move and gesture and face each other; camera orbits, pans, zooms and cuts while everything important stays visible (clear sightlines). Long pans that would reveal routes use fades instead. Cutscenes are Esc-skippable.
- **Why:** Static characters; cameras behind trees; a pan revealed the path to the enemy.
- **Verify:** Checks: `check_cutscene_dynamics`, `check_camera_pans`, `cam_sightline`. Cutscene dynamics, camera pan and sightline checks.
- **Enforcement:** automated

### WC3-CUTSCENE-ISOLATION: Cutscenes are isolated from gameplay

- **Rule:** At every cutscene start: no selection circles, user control off, units invulnerable, players temporarily passive, attacks stopped, AI, waves and timers paused, non-scene units out of camera; restore exactly afterwards, including on skip. Workers keep gathering. No leftover invulnerability after the intro.
- **Why:** Units fought during dialogue; critters stayed invulnerable after the intro.
- **Verify:** Checks: `check_cutscene_combat`, `check_cutscene_isolation`, `check_cutscene_selection`, `check_invulnerable_units`. Cutscene checks.
- **Enforcement:** automated

### WC3-NO-QUESTS-DURING-CINEMATICS: Quests never complete or appear during a cinematic

- **Rule:** Quests unlock only after the opening cinematic. Before the final cinematic (and before a mid-mission cinematic whose conditions are met) complete the quests first, then start the scene.
- **Why:** Quests were completed inside the ending cinematic, after the dialog choice.
- **Verify:** Checks: `check_quest_reveal`, `check_quest_completion`. Quest reveal and completion checks.
- **Enforcement:** partial

### WC3-WAIT-FOR-VOICED-LINE: Nothing cuts off a running line

- **Rule:** A cinematic or new line waits until the running voiced line has finished (line duration plus a short gap).
- **Why:** A death line of 5.5 s was cut off by a cinematic that started 0.5 s later.
- **Verify:** Checks: `check_phase_wait`. Phase wait check; manual timing review.
- **Enforcement:** partial

### WC3-EVERY-LINE-VOICED: Every subtitle line carries its sound

- **Rule:** Every dialogue line, including transmission or story-say calls by unit type, plays a voice file. Characters voiced female have a female voice and a female unit sound set.
- **Why:** Two ending lines used a transmission call with a null sound and played silently while the voice check still passed.
- **Verify:** Checks: `check_voiced_dialogue`, `check_voice_audio`, `voice_gender`. Voiced dialogue and voice gender checks; new voice audio check.
- **Enforcement:** automated

### WC3-CHOICES-HAVE-PAYOFF: A story choice has a real payoff

- **Rule:** A choice leads to a felt consequence (epilogue, playable consequence, a change carried into the next chapter), and the game makes clear whether the chapter is the finale.
- **Why:** After the second ending option the mission just ended after five lines.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-RECURRING-ANTAGONIST: At least one recurring antagonist

- **Rule:** A campaign has at least one recurring antagonist or rival who appears, escapes or returns across several chapters and is confronted at the end; not only one-off leaders per chapter.
- **Why:** Every chapter brought a new one-off enemy leader.
- **Verify:** Manual (campaign outline).
- **Enforcement:** manual

### WC3-COMPANIONS-STAY-CONSISTENT: Recurring companions keep their abilities

- **Rule:** A recurring named companion keeps the abilities of his unit type across a campaign (a worker stays a full worker) unless the story visibly explains a change.
- **Why:** A companion who was a normal worker suddenly could not build anything.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-HERO-NAMES: Heroes keep class name and get a proper name

- **Rule:** Named heroes keep their class as unit name and get the character name as hero proper name (proper-name setter or object data proper names); never rename the unit with the character name.
- **Why:** Heroes showed their character name as class and a random stock proper name.
- **Verify:** Checks: `check_name_fit`. Manual / name fit check.
- **Enforcement:** partial

### WC3-NAMES-FIT-FACTION: Visible names fit story and faction

- **Rule:** All visible names, including neutral buildings and creeps, fit the story and faction; rename stock objects that contradict it.
- **Why:** A tuskarr village showed "Ice Troll Hut".
- **Verify:** Checks: `check_name_fit`. Name fit check.
- **Enforcement:** automated

### WC3-SCRIPTED-BEHAVIOUR-HAS-A-REASON: Scripted behaviour has a visible reason

- **Rule:** Companions state what they wait for; pursuers stop only when something stops them (collapse, barrier, order); no invisible leashes. Scene progress conditions are announced plainly.
- **Why:** Pursuers stopped at an invisible line.
- **Verify:** Checks: `scripted_reason`. Scripted reason check.
- **Enforcement:** automated

### WC3-PORTRAITS-ARE-CHARACTERS: Transmission portraits show the character

- **Rule:** A speaker's portrait shows the actual character model, never a building.
- **Why:** A building spoke for a warlord.
- **Verify:** Checks: `check_dead_speaker`. Speaker checks.
- **Enforcement:** partial

### WC3-EASTER-EGGS: A few easter eggs

- **Rule:** Missions sometimes get 0-2 varied easter eggs (creative-use reactions, ambient life details), listed in the design note's spoiler section.
- **Why:** Maps felt mechanical.
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-QUESTION-EVERY-DECISION: Question every decision

- **Rule:** For props, models, scale, icons, abilities, triggers, placement and texts ask: why this, who made it in the story world, does it fit faction, region, role and neighbours? Record the answers in the design review.
- **Why:** Implausible captors, props and units slipped through.
- **Verify:** Checks: `design_review`. Design review section (gate checks presence).
- **Enforcement:** partial

### WC3-GATES-AND-DEAD-PAUSES: Explain invulnerable gates and avoid silent post-objective waits

- **Rule:** Invulnerable non-critter targets need an in-game explanation (dialogue, quest hint, floating text, ping, or effect). After marking a quest or objective complete, never wait longer than 20 s without player feedback (dialogue, timer dialog, quest update, scene, or ping).
- **Why:** Unexplained invulnerability reads as a bug; silent long waits after completing visible objectives make players assume the mission stalled.
- **Verify:** Checks: `check_gates_and_pauses`. Known static limit: checks the setting/completing function and direct variable references, not camera framing or unrelated concurrent triggers.
- **Enforcement:** partial

### WC3-NONOBVIOUS-SIGNALS: Signal zone-stay, dwell and channel interactions

- **Rule:** Non-obvious mechanics such as remaining inside a zone, standing near captives, or channelling to rescue/capture must show clear in-game feedback (effect, progress indicator, ping, or spoken/text hint).
- **Why:** Players ignore interactable objectives that give no visible cue that waiting or standing nearby makes progress.
- **Verify:** Checks: `check_nonobvious_signals`. Known static limit: heuristic trigger detection; also answer Self-Review Q12.
- **Enforcement:** partial
