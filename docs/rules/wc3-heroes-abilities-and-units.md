# Warcraft III: heroes, abilities, units, races and icons

Rules learned from the owner's play-tests and reviews of earlier maps. Follow them unless the design note names an exception with a reason.

Each rule has a stable ID, the rule, **why** it exists (the concrete failure in an earlier map that caused it), how to
**verify** it, and its **enforcement**: `automated` (a check fails the map), `partial` (a check covers part, the rest is
your judgement) or `manual` (no tool can judge it; answer it in the design note and self-review). The rule-to-check
table is `docs/rules/traceability.md`; `python3 tools/check_rule_traceability.py` keeps both in sync.

### WC3-CLASSIC-HERO-KIT: Classic hero kit: three basics and an ultimate

- **Rule:** A classic hero has three basic abilities (learnable from level 1, three levels each) and one ultimate (one level, from level 6); at most one passive or aura among the basics. Never lock a basic ability that the level cap already allows.
- **Why:** A chapter hid a level-1 basic ability because a table listed it as new two chapters later.
- **Verify:** Checks: `check_hero_kit`. Hero kit check.
- **Enforcement:** automated

### WC3-HERO-LEVEL-CAP: Each mission caps hero levels

- **Rule:** Every mission sets a hero level cap fitting its campaign position (first mission about 3) and slower levelling; do not announce the cap.
- **Why:** A first mission reached level 4+.
- **Verify:** Checks: `check_hero_level`. Hero level check.
- **Enforcement:** automated

### WC3-NOVEL-ABILITIES: New abilities are really new

- **Rule:** When new abilities are asked for, never deliver a stock ability with a new name, icon or numbers. Each needs a novel mechanic and general combat value; mission-only abilities only as declared exceptions. Ultimates are powerful and novel. Detection alone is never a hero skill.
- **Why:** A "new" ultimate was a renamed Blizzard; "Bellow" was Taunt.
- **Verify:** Checks: `check_ability_novelty`. Ability novelty check.
- **Enforcement:** automated

### WC3-ABILITY-BALANCE: Abilities are benchmarked and have synergy

- **Rule:** Benchmark each custom ability against comparable stock abilities (mana, damage, duration, range, cooldown, targets) and give it a clear strength. Hero kits need natural complementarity, not scripted bonus interactions.
- **Why:** A 70-mana strike for 60 damage and a 1 s stun was far too weak.
- **Verify:** Checks: `check_ability_balance`. Ability balance check.
- **Enforcement:** automated

### WC3-ABILITY-VISUALS: Ability visuals match the description

- **Rule:** Custom abilities have fitting cast animations, missiles and effects (an owl strike shows an owl missile; arrow volleys use arrow missiles); strip channel visuals from channel-based abilities.
- **Why:** An owl strike played a generic channel animation.
- **Verify:** Checks: `check_ability_visuals`, `check_ability_visual_spec`. Ability visual checks.
- **Enforcement:** automated

### WC3-ABILITY-TARGETS-EXIST: Ability targets exist in the mission

- **Rule:** Abilities have targets that exist in the mission (no hero-only spells without enemy heroes). Scripted abilities that move or interrupt a unit re-issue its order, marching units get an idle watchdog, and abilities never target invisible or burrowed units.
- **Why:** A hero killed a burrowed unit with a lance, lost his order and stood still forever.
- **Verify:** Checks: `check_ability_purpose_fit`. Ability purpose fit and trapped unit checks; manual for watchdogs.
- **Enforcement:** partial

### WC3-BUFFS-VISIBLE: Effects show as dispellable buffs

- **Rule:** Every buff or debuff shows on the status bar (positive/negative correctly) and is removable by dispels as appropriate.
- **Why:** Hidden scripted effects could not be seen or dispelled.
- **Verify:** Manual / race test harness.
- **Enforcement:** manual

### WC3-ICONS-CORRECT: Icons exist and use the right variant

- **Rule:** Every icon path exists in all states (BTN, DISBTN, PASBTN, ATC, DISATC); passives use PASBTN; the gold-cornered autocast frame only for autocast abilities; learn icons match the ability icon. Icons fit their ability.
- **Why:** Green missing-texture squares in the command card.
- **Verify:** Checks: `check_icons`, `check_learn_icons`. Icon checks.
- **Enforcement:** automated

### WC3-BUTTONS-AND-HOTKEYS: Own command-card slot and hotkey

- **Rule:** Every ability and building has its own slot and unique hotkey (English client); autocast toggles keep their slot; the hotkey is not repeated in the tooltip; research goes in the second row of production buildings.
- **Why:** An autocast ability jumped slots when toggled.
- **Verify:** Checks: `check_button_layout`, `check_toggle_buttonpos`. Button layout and toggle checks.
- **Enforcement:** automated

### WC3-TOOLTIPS-BLIZZARD-STYLE: Concise Blizzard-style tooltips

- **Rule:** Tooltips are concise, never state the obvious, contain no meta notes ("unlocked in a later chapter"), and custom research has its own name, text and requirements.
- **Why:** Leftover base-upgrade text appeared on custom research.
- **Verify:** Checks: `check_unit_tooltips`, `check_tooltip_mission_terms`, `check_ability_tooltip_truth`. Tooltip checks.
- **Enforcement:** automated

### WC3-AUTOCAST-ON: Autocast is on where the role allows

- **Rule:** Units with autocast spells start with autocast enabled when their main role allows.
- **Why:** Healers started with autocast off.
- **Verify:** Checks: `check_autocast`. Autocast check.
- **Enforcement:** automated

### WC3-UNIQUE-MODELS: Unrelated units never share a model

- **Rule:** Two unrelated units never share a model unless attachments make them look very different; custom units and buildings have their own icon and model; a bird unit shows the bird on the map.
- **Why:** Two different units used the same model; a "crow" looked like a flying druid.
- **Verify:** Checks: `check_unique_models`. Unique model check; for a race package also run tools/wc3/check_unique_visuals.py on the pack (the mission gate does not).
- **Enforcement:** automated

### WC3-MODEL-QUALITY-AND-SCALE: Imported models: rated, credited, scaled

- **Rule:** Imported models come from Hive Workshop with a 4-5 star rating and several votes, credited with URL; compare size with role and other units; check projectile origin and selection circle. Proactively use imports where they improve quality.
- **Why:** An imported model was far too big, with projectiles launching from its feet.
- **Verify:** Checks: `check_model_scale`. Model scale check; provenance credits.
- **Enforcement:** partial

### WC3-VOICE-SETS-AND-GLOW: Sound sets, hero glow, death animations

- **Rule:** Every playable unit has a fitting sound set (gender and personality), custom heroes without glow get a glow attachment, and custom units have a death animation (or a fallback effect plus corpse).
- **Why:** Silent units; a female hero with a male voice; units that vanished on death.
- **Verify:** Checks: `check_unit_voice`, `check_hero_glow`, `check_death_anims`. Voice, glow and death checks.
- **Enforcement:** automated

### WC3-ATTACK-TYPE-AND-SPEED: Attack type and speed fit the model

- **Rule:** Set attack type explicitly (a magic bolt is Magic, not Pierce); foot units walk at foot speed (about 270-300).
- **Why:** A lich on foot ran as fast as a mounted hero.
- **Verify:** Checks: `check_attack_type`. Attack type check.
- **Enforcement:** automated

### WC3-WORKER-FUNCTION: Custom workers really work

- **Rule:** Custom workers deliver gold and lumber to the custom hall and show gather and repair animations; prove it in a unit test.
- **Why:** A custom worker gathered but never returned resources.
- **Verify:** Checks: `check_worker_return`, `check_worker_anims`. Worker return and animation checks.
- **Enforcement:** automated

### WC3-ALTAR-ONLY-REVIVES: Altar does not train extra heroes

- **Rule:** When the player has the campaign heroes, disable hero training (the altar only revives) unless a new hero is designed; a dead hero appears once in the revive list.
- **Why:** An altar offered stock heroes beside the campaign heroes.
- **Verify:** Checks: `check_hero_training`, `check_hero_revive`. Hero training and revive checks.
- **Enforcement:** automated

### WC3-NEW-UNIT-ROLES: New units have distinct roles

- **Rule:** New units have a distinct role and abilities the race lacks; never near-copies of stock units; a new unit replaces a stock role only if the stock unit is gone; new units for a race extend its own tech tree. Casters have three spells.
- **Why:** Footman and Rifleman look-alikes were added as "new units".
- **Verify:** Run tools/wc3/check_custom_race_design.py on the race design JSON (the mission gate cannot see it); the rest is judgement.
- **Enforcement:** manual

### WC3-CUSTOM-RACE-PACKAGE: Custom races: full tech tree first

- **Rule:** A custom race (only when the user wants an own people) delivers the full tech tree first: about 12 non-hero units, three distinct casters, no flying transports, a deliberate regeneration model, reusable as a package, tested on the race test harness.
- **Why:** Missions started before the race was complete.
- **Verify:** Checks: `check_custom_race_inheritance`. Custom race inheritance check; run tools/wc3/check_custom_race_design.py on the race JSON and the race test harness.
- **Enforcement:** partial

### WC3-SHOWCASE-NEW-CONTENT: New units get a showcase

- **Rule:** Units and abilities new in a chapter get situations where they can fulfil their role (documented in the design note).
- **Why:** A new caster had nothing to cast on.
- **Verify:** Checks: `check_showcase`, `ability_mission_use`. Showcase and ability use checks.
- **Enforcement:** automated

### WC3-DUMMY-CASTERS-INVISIBLE: Dummy casters are invisible, non-colliding and effect-clean

- **Rule:** Use dummy casters only when needed; they are invisible, unselectable (Locust), have low sight, no attack. A dummy caster used only to apply a buff, debuff, aura or periodic effect also has no collision, no visible model and no shadow: the Locust ability makes a unit unselectable but does not hide it, and a stock Locust unit still shows its model, so the dummy needs a blank model (and no shadow). It does not cast repeatedly, and it shows no visible cast, projectile or impact effect that reads as a real spell; a missile-based ability shows its missile even when the caster is hidden, so a buff-only dummy uses an ability without a visible missile or impact art, or applies the buff without one. The dummy is removed after the buff is applied. Intentionally visible totems, wards and summons are not dummy casters.
- **Why:** A visible dummy unit stood in a scene. In a later playtest, a dummy meant only to apply a buff could be seen and repeatedly showed an Incinerate-like effect, so it looked like an unexplained extra spell and unit (issue #32).
- **Verify:** Manual.
- **Enforcement:** manual

### WC3-BOSS-MECHANICS-ANIMATE: Boss mechanics play matching animations

- **Rule:** A boss mechanic such as submerging, diving or morphing plays the matching animations (submerge, morph, birth); the unit never just vanishes or teleports.
- **Why:** A wyrm boss disappeared and reappeared with no animation, which looked like a bug.
- **Verify:** Manual: watch the boss in the test map.
- **Enforcement:** manual

### WC3-WORKER-ANIMATIONS-PER-ABILITY: Custom workers show an animation for each worker ability

- **Rule:** A custom worker shows gather-gold, gather-lumber and repair animations for every worker ability it has; if the model lacks one, fake it (a carried prop while carrying, an attack or spell animation looped while repairing).
- **Why:** Custom workers harvested with no visible work.
- **Verify:** Manual: watch the race test map.
- **Enforcement:** manual

### WC3-HERO-ARCHETYPE-COHERENCE: Distinct hero name and coherent combat role

- **Rule:** Custom heroes must display a distinct in-game unit name/title rather than a stock unit name. An INT or caster-themed hero with a melee attack is unusual (not forbidden): report it as a warning and justify it in the Design Note (`HERO_ARCHETYPE_OK <heroId> :: <reason>`) when deliberate.
- **Why:** Reusing a base unit name confuses the hero with standard troops; inherited melee weapon settings can leave a caster hero fighting in melee by accident.
- **Verify:** Checks: `check_hero_archetype`. Hero display name and archetype check.
- **Enforcement:** automated

### WC3-ABILITY-TARGET-FLAGS: Explicit target flags matching tooltip wording

- **Rule:** Set ability target flags (`atar`) explicitly rather than inheriting them silently from the base ability. Tooltip wording (for example "enemy unit") must agree with effective target flags (no hidden `structure` or `friend`/`self` flags).
- **Why:** Inherited target flags let unit-targeted spells hit buildings or allies and contradict the tooltip.
- **Verify:** Checks: `check_ability_targets`. Ability target flag vs tooltip check.
- **Enforcement:** automated

### WC3-ABILITY-SCRIPT-TOOLTIP: Script caps and durations appear in tooltips

- **Rule:** Script-enforced ability caps, permanent summon rules, and timed durations must be written in the ability tooltip so players learn limits in game rather than by trial and error.
- **Why:** Hidden summon caps and permanent lifetimes leave players unable to judge spell value.
- **Verify:** Checks: `check_ability_script_tooltip`. Known static limit: traces direct ability ID literals, one-hop callees, and named max/cap/limit constants; indirect variable chains require manual review.
- **Enforcement:** partial

### WC3-EFFECT-CLEANUP: Destroy script-attached effects on every death path

- **Rule:** Effects attached to units via script must be destroyed on every death or end path, never gated behind a killer-ownership filter (for example only when the player lands the killing blow). Clear handle-ID hashtable entries to avoid recycling collisions.
- **Why:** Filtering cleanup by killer leaves orphaned visual effects attached to corpses after tower, neutral, or poison deaths.
- **Verify:** Checks: `check_effect_cleanup`. Known static limit: checks assigned/saved effect handles and killer-gated death handlers; arbitrary indirect trigger chains cannot be proven statically.
- **Enforcement:** partial

### WC3-NAMED-TARGET-IDENTITY: Renamed units and quest targets need distinct identity

- **Rule:** A renamed custom unit or building should differ from its stock base in stats, abilities, model, tint, or scale; quest and finale targets must never be unchanged stock clones behind a story name.
- **Why:** Story-named bosses or structures that play identically to ordinary stock units undermine payoff and visual clarity.
- **Verify:** Checks: `check_named_identity`. Renamed stock clone check (WARN for ordinary units, FAIL for quest/finale targets).
- **Enforcement:** automated

### WC3-ENEMY-ANSWERS: Reachable player answers for every enemy class

- **Rule:** Air, invisible/burrowing, heavily armored, and caster enemies require a reachable counter in the player's starting force, tech tree, hero kit, or shops (FAIL for missing anti-air or detection, WARN for heavy armor or casters).
- **Why:** Placing air or invisible enemies with no reachable counter forces frustrating attrition or soft-blocks camps.
- **Verify:** Checks: `check_enemy_answers`. Known static limit: verifies mission-wide type reachability rather than the exact minute a player first enters a camp.
- **Enforcement:** partial

### WC3-EFFECTS-SIGNALED-IN-WORLD: Gameplay effects are visible where they apply

- **Rule:** Every gameplay effect is visually signaled in the world where it applies. Area, lane, zone or aura bonuses (for example regeneration on a lane) get a visible ground marking, doodad, glow, particle or unit effect at that location while they are active or available, not only UI text, pings or tooltips. The marker covers the whole area the effect applies to (the whole lane or zone, not only one point or segment inside it, such as a river crossing in the middle of a lane), so players can see where the bonus is active; the area that is marked and the area that grants the bonus are the same. Repeated signals stay quiet and infrequent: effect volume, brightness and repetition rate are part of the signalling, and stacked effects pulsing several times per second become noise instead of information; prefer calm, low-frequency pulses. The marker is removed or changed when the effect ends. Ongoing stat modifiers (movement speed, attack speed, armor, damage) must also show a buff or debuff whose sign matches the actual effect: never apply a slow or penalty with no negative buff icon, and never leave a green bonus readout on a stat that is actually reduced. Deliberate invisible mechanics may remain when justified in the Design Note; purely informational states may stay in the UI.
- **Why:** A lane that granted life and mana regeneration showed no visual indication on the lane, a lane bonus animation appeared only at the river centre and pulsed three stacked effects every half second, so it was unclear where the bonus applied and the signal became noise (issue #39); and custom abilities/penalties slowed heroes with no negative buff icon while movement speed still displayed green as if bonused, misleading players about the game state.
- **Verify:** Self-review lists each area/zone/aura effect with its world marker and each ongoing stat modifier with its matching buff/debuff; verify buff polarity and HUD stat color in game (cannot be proven statically).
- **Enforcement:** manual

### WC3-CHANNEL-ORDERS: Channel abilities use valid engine order strings matching target type

- **Rule:** Every custom ability based on Channel (`ANcl`) must use a real Warcraft III engine order string in `Ncl6` (never a slot name such as `q`/`w`/`e`/`r`, a typo such as `rejuvenation` for `rejuvination`, or an invented name such as `stormbolt`/`warstomp`/`pocketfactory`). Choose an order whose target mode matches `Ncl2` (instant, unit, point, or unit/point), and keep orders distinct per ability on the same unit.
- **Why:** Unknown order strings evaluate to `OrderId == 0`, so `IssueOrder` returns `false` and scripts, AI and unit tests cannot cast the ability; orders chosen by ability slot instead of target type mismatch `Ncl2`.
- **Verify:** Checks: `check_channel_orders`. Validates `ANcl` `Ncl6` against stock `*abilityfunc.txt` order strings and warns on verified target-mode conflicts with `Ncl2`.
- **Enforcement:** automated

### WC3-AREA-ABILITY-READABLE: Area abilities show their real radius and affected units

- **Rule:** Every area ability shows its real radius on the ground (a ground circle, ring, splat or equivalent area effect sized to the actual radius) and marks every affected unit with an impact effect, a floating combat number, or both. The targeting area field (aare or the matching area data) must match the radius the script actually uses. A few decorative impact effects that do not trace the radius, or one flat targeting area reused for abilities with different radii, do not count. Deliberate hidden areas stay allowed when the Design Note justifies them.
- **Why:** A playtest named damage effects, but players could not see the area or which enemies were hit: impact effects sat in a cross, the damage area marked no targets, and the targeting area was a flat value for every radius. Without the radius and the affected units, players cannot dodge, aim or learn an area ability.
- **Verify:** Self-review lists each area ability with its ground radius marker, how affected units are marked, and the targeting area beside the scripted radius; confirm in game that the drawn area matches the hit area (cannot be proven statically).
- **Enforcement:** manual

### WC3-HERO-SKILL-POINT-PROGRESSION: Every hero skill point can be spent at the level that grants it

- **Rule:** Check hero skill progression level by level, from level 1 up to the hero level cap. At every hero level where the hero holds a skill point, at least one of its abilities must be learnable or upgradeable at that level. There must be no level where the hero holds a point but can learn nothing, for example because level requirements, level skips or abilities pre-learned by script block every choice, or because the starting points already cover everything available at the next level. Adjust the required hero levels, the pre-learned abilities or the granted points so each point has a real choice when it arrives.
- **Why:** A hero progression gave three learnable abilities at level 1, then a skill point at level 2 that could not upgrade any ability because level requirements blocked all choices; the point was dead.
- **Verify:** Checks: `check_hero_skill_points`. Searches every order in which the player could spend points and warns (`hero_skill_point_dead`) for a level that is dead in every order. Heuristic: assumes one point per hero level starting at level 1; script-driven skill point changes and heroes starting above level 1 are not modelled. Exemption: `SKILL_POINT_OK <heroId> :: <reason>`.
- **Enforcement:** partial

### WC3-SUMMON-MATCHES-TOOLTIP: A summon spawns exactly the unit its tooltip names

- **Rule:** Every summon ability spawns exactly the unit type named and described in its tooltip, whether the summon comes from ability data or from a trigger. If the design intentionally summons something else (for example a random or transforming summon), the tooltip itself must say so.
- **Why:** In a playtest, casting a hero summon whose tooltip described a wolf produced a lane-creep unit instead; players plan around the promised unit's role, stats and duration, and a check that only verifies the ability exists cannot catch the mismatch.
- **Verify:** Checks: `check_summon_tooltip_unit`. Compares creature words in the tooltip with the names of the unit types the ability data or the spell trigger creates, and warns (`summon_tooltip_mismatch`) on a mismatch. Heuristic: tooltips that describe a summon without naming it, random summons and indirect script chains are not judged; confirm summons in game. Exemption: `SUMMON_TOOLTIP_OK <abilId> :: <reason>`.
- **Enforcement:** partial

### WC3-CHARACTER-MODEL-FIT: Choose character models by age, humanity, silhouette, clothing and held items

- **Rule:** Select stock or custom models for named characters by matching their real traits: age (child vs adult), humanity (humanlike vs beast/ogre/monster), silhouette/build, clothing and held items/weapons, adjusting `modelScale` to fit height. Prefer child or apprentice models for a child protagonist (never a burly adult villager or generic monster) and a bulky, humanlike model without mismatched weapons/hoods for a large gentle guardian (for example a claw druid rather than an axe-wielding half-hood beastmaster). When no stock model fits without breaking the character's identity, import a fitting custom model within the file-size budget instead of settling for a poor substitute.
- **Why:** Mismatched character models (an adult father model for a child protagonist, an ogre or axe-and-half-hood beastmaster for a large bearded guardian) break character identity immediately before a single line of dialogue plays.
- **Verify:** Manual review of each named character's model assignment in the Design Note (age, humanity, build, clothing, held item, scale) and in-game/portrait preview inspection.
- **Enforcement:** manual
