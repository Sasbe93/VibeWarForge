# Fun-map patterns (Warcraft III)

Optional design patterns for Warcraft III fun maps, grouped by type. Use them as a menu of ideas when designing a fun map.
They are **options, not templates or requirements**: a good fun map may mix types, leave out any pattern here, or work in a way
no popular map does. The user's request and the Design Note decide the design. Popular maps are named only as examples of a
type; no third-party map content (layouts, numbers, names of units or items, triggers) is reproduced here.

Layout options, map sizes, lane/zone ranges and symmetry guidance per type: `docs/funmap-layouts.md` (rules `WC3-FUNMAP-*`, check `tools/wc3/check_funmap_layout.py`).
Summary and placement in the design guide: `docs/wc3-map-design.md`, section "4. Fun maps". The game form is declared as
`GAME_FORM:` (rule GEN-GAME-FORM-AND-START-STATE).

## Evidence level

Everything below comes from public guides, map pages, popularity listings and community discussions (see Sources), **not from
play sessions**. None of these patterns has been tested in Warcraft III by this forge. Treat "what makes it work" statements as
hypotheses to check in a playtest, and replace or extend them with rules only when real playtest feedback supports them.

## Options that apply across types

- **Readable core loop.** Many popular fun maps reduce play to a few repeated decisions (where to place, what to buy, when to
  send, which lane to push). Auto-battling units are common because they leave decisions to the player instead of micro.
- **Fixed rhythm.** Rounds, waves, spawn ticks or day/night cycles give a predictable beat; announcing phase changes (countdown,
  text, sound) helps players plan.
- **Economy as the strategy.** Most popular types make spending a trade-off (defense vs. sending, income vs. army, tier upgrade
  vs. items). Showing income and costs clearly supports that choice.
- **Comeback and endgame valves.** Trailing players or teams can get a way back, and long games can get a way to end.
- **Lobby and team setup.** Team maps often need a full lobby; options for uneven lobbies are AI fill or difficulty scaled by
  player count.
- **Replay value** tends to come from variety at the start (hero, race or tower choice, random draws) plus modes and
  difficulties, rather than from longer games.
- **No default intro cinematic.** Unlike campaign missions, multiplayer fun maps do not require or default to an introductory scenario or cinematic. A short announcer or briefing may accompany the start, but not as a voice-over over a black or covered screen: the draft, lobby or core gameplay opens directly with the map visible, so players reach it quickly. An intro remains a deliberate option when justified in the Design Note.
- **Quest log as rule book.** In multiplayer custom maps the quest log states the victory condition, explains every
  special feature, and lists credits when the map has credits (rule `WC3-MP-QUEST-LOG-INFO`, check `check_mp_quest_log`).
- **Feedback and UI.** Multiboards, leaderboards, wave counters, leak/life counters and ping or chat commands help in every type.
- **Technical base.** JASS (Lua in Reforged) with custom units, abilities, items, shops, dialogs, multiboards, leaderboards and
  game caches for save/load. Practical limits: the JASS operation limit per thread (still reachable in huge late-game battles),
  handle leaks, array and variable sizes. Light periodic loops and heavy work split across ticks help.

## Patterns per type

| Type (examples) | Core loop | Options seen in popular maps | Pitfalls to watch | Feasibility in WC3 |
|---|---|---|---|---|
| Cooperative / solo mazing tower defense (Green TD, Burbenog TD, Element TD, Gem TD, Wintermaul) | Waves path from entrance to exit, towers block and kill, leaks cost lives, kills pay gold | Mazing makes placement spatial; a combination theme (elements, gems); boss or special waves on a schedule; shared or per-player lives | One dominant maze or tower build; waves scaling faster than income; blocked paths trapping units; unclear air/ground rules | Easy; pathing around placed buildings is native; needs spawner, leak detection, life counters |
| Versus tower defense / tower wars (Legion TD, Line Tower Wars, Wintermaul Wars) | Defend own lane and spend to send creeps to the enemy, sending often raises income | Build-vs-send dilemma; team coordination and gold sharing; income as a visible score; shared leak penalty | Income snowball for leaders; sending or building always better; stalemates | Easy; per-player lanes, send buttons, income timers |
| Random / lottery defense (ORDR, 2pRF) | Co-op players draw random units, place and combine them via recipes against escalating waves | Randomness for variety; recipes reward knowledge; co-op roles | Bad draws without mitigation (rerolls, selling); recipe walls (in-game recipe list); large imported assets | Good; custom units and dialogs; keep unit counts and effects in check |
| Survivor-like tower (Tower Survivors) | The player is a stationary tower; short rounds with random purchase offers and rerolls; fixed end, e.g. a final boss | Short decision cycles, build variety, fixed end, ranking among players | Offer RNG deciding the game; performance with hundreds of enemies | Good; dialog or shop UI, unit caps |
| Auto-spawn lane strategy (Castle Fight, Survival Chaos, Direct Strike) | Buildings auto-produce units that march and fight; players decide buildings, upgrades, placement, sometimes hero or spell use | Macro without micro; separate fronts per lane; kill gold links battle and economy; distinct factions | Snowball from early lane losses; stalemates; unclear which lane is losing | Good; spawn timers, attack-move to lane waypoints, kill bounties |
| Hero + army team battle (Footmen Frenzy, Footmen Wars) | Each player picks a hero; the base auto-spawns an army; tiers upgrade the army; shops sell items | Low entry barrier with hero depth; team play; central contested point; tier choice; late tier to break stalemates | Leavers, stalemates, hero imbalance | Good; periodic spawners, tier buildings, shops, hero revival |
| MOBA / AoS (DotA) | One hero per player, lanes with AI creep waves, towers, levelling, items; destroy the enemy main building | Hero variety, last-hitting economy, team fights, comeback through bounties | Huge balance surface, long games, leavers | Possible but very large; a simplified version (fewer heroes, one lane) is realistic |
| Survival, asymmetric survival, tag (Zombie Defense, Island Defense, Jurassic Survival, Kodo Tag) | A group survives waves or hunts/escapes; sometimes one player is the monster; killed players may join the other side | Role asymmetry, escalating pressure, conversion keeps everyone playing | Idle eliminated players; one side too strong; griefing in conversion | Good; regions, spawn timers, player-state changes on death |
| Hero defense (Enfo's Team Survival, Hero Line Wars, X Hero Siege) | Heroes defend a point or lane against waves, levelling and buying between waves | Hero progression in one game, co-op roles, bosses | Idle time between waves; one hero carrying | Good |
| Hero arena (Pudge Wars, Angel Arena) | Heroes fight in an arena, respawn, buy items; team or FFA score | Fast respawn loops, item choices | Spawn camping, snowball | Good; respawn logic, arena boundaries |
| ORPG (TWRPG, Twilight's Eve Evo RPG) | Persistent characters, quests, loot, bosses; save/load carries progress | Long-term progression | Save-code cheating, grind, content volume | Possible; game-cache save/load is a large system |
| Minigames / party (Uther Party, Run Kitty Run) | Short, randomly selected minigames with scoring between rounds | Variety, short rounds, comeback via random choice | Randomness deciding the winner; long transitions | Good; each minigame a small trigger set with a shared score |
| Board / territory strategy (Risk Europe, Civilization Wars) | Territory control, turns or real-time conquest, diplomacy | Strategic planning | UI-heavy | Possible |

## Sources

Read 24 December 2026. Guides and listings; none of this was verified by play.

- WC3 Tracker, most played maps all-time: https://wc3tracker.com/stats/most-played-maps
- RankedBoost, WC3 custom map categories: https://rankedboost.com/warcraft-3/custom-maps/
- Maul Tactics, WC3 custom maps that became real games: https://maultactics.gg/articles/wc3-custom-maps-standalone-games
- Maul Tactics, Wintermaul Wars history: https://maultactics.gg/articles/wintermaul-wars-history
- StrategyWiki, Footmen Frenzy: https://strategywiki.org/wiki/Warcraft_III:_The_Frozen_Throne/Footmen_Frenzy
- StrategyWiki, Footmen Wars: https://strategywiki.org/wiki/Warcraft_III:_Reign_of_Chaos/Footmen_Wars
- Survival Chaos overview: https://grokipedia.com/page/Survival_Chaos
- Island Defense description: https://maps.w3reforged.com/featured-maps/island-defense
- Castle Fight site: https://castlefight.cfd/
- Tower Survivors (NamuWiki): https://en.namu.wiki/w/Tower%20Survivors
- Tower Survivors map page: https://wc3maps.com/map/458821
- Gem TD map page: https://wc3maps.com/map/200264
- ORDR map page: https://wc3maps.com/map/354722
- Reddit, ORDR lobby dominance: https://www.reddit.com/r/warcraft3/comments/1l2cire/logging_into_warcraft_3_custom_games_only_to_be/
- Uther Party: https://maps.w3reforged.com/maps/categories/mini-games/uther-party
- Enfo's Team Survival variant: https://wc3maps.com/map/7083
- Twilight's Eve: https://twilights-eve-evo.fandom.com/wiki/Twilight%C2%B4s_Eve_Evo_Wiki
- JASS op limit discussion: https://us.forums.blizzard.com/en/warcraft3/t/hitting-operation-limit-op-limit-freezes/38006
