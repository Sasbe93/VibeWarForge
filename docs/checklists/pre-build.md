# Pre-build checklist

Tick every line before you build a map. Each line points to the rule docs in `docs/rules/`.

- [ ] I read `AGENTS.md`, `docs/quality-bar.md`, `docs/rules/general.md` and the Warcraft III rule files.
- [ ] I build only what was asked; any extra idea goes into the report as a proposal (GEN-BUILD-ONLY-WHAT-WAS-ASKED).
- [ ] The design note exists from `templates/Design_Note_template.md` with TARGET_DURATION, POWER_BUDGET, FIRST_CONTACT and
      VARIETY filled with concrete values of this map.
- [ ] The enemy is clearly stronger than the player and owns more than one base or outpost (GEN-ENEMY-HAS-OUTPOSTS).
- [ ] The first fight comes before the main objective can be done (GEN-FIRST-CONTACT-BEFORE-COMPLETION).
- [ ] Characters have traits, goals and flaws; a recurring antagonist where the campaign has one.
- [ ] Terrain plan: several height levels with ramps, varied organic edges, landmarks, no large empty areas, a tileset
      that differs from the previous mission.
- [ ] Every objective, timer, hazard and special building is introduced in the story before the player meets it.
- [ ] Voice lines are planned for every spoken line, with delivery notes; dialogue never overlaps.
- [ ] Difficulty levels are planned with concrete wave sizes per level; the hardest level is winnable.
- [ ] Things that exist in the world are pre-placed; only arrivals are spawned, from a visible source.
- [ ] The prompt is logged in the provenance record before the first build.
- [ ] Design coherence lines are planned in the Design Note: `SYSTEM_VALUE:`, `RESCUE_BUDGET:`, `CHOICE_INTEGRITY:`, and `MAIN_BASE_RESERVE:`.
- [ ] Every custom hero has a distinct displayed name and an intentional weapon range/type (INT/caster melee heroes warn unless justified with `HERO_ARCHETYPE_OK`).
- [ ] Enemy classes (air, invisible, heavy armor, casters) have reachable player counters planned before first contact.
- [ ] Every claimed sacrifice or branching choice is checked for bypasses so dialogue, quest text, and difficulty agree.
- [ ] Map structure evaluated explicitly (separated levels vs connected world vs campaign chapter vs multiplayer variant); asked the user if ambiguous (GEN-EVALUATE-MAP-TYPE-FIRST).
- [ ] For real-world/template-based places (zoo, suburb, coast, village), reference traits are researched and listed in the Design Note; urban/suburban areas plan street grid, frontage, sidewalks, lamps, hedges/fences and interiors (WC3-TEMPLATE-PLACE-REFERENCE-FIRST, WC3-URBAN-TERRAIN-GUIDE, WC3-SUBURBAN-STREET-AND-INTERIOR).
- [ ] Named character models match age, humanity, silhouette, clothing and held items; imports planned if stock models fail (WC3-CHARACTER-MODEL-FIT).
- [ ] Story maps with distinct areas/phases plan original, seamless, size-mindful music loops ducked under voices (WC3-STORY-MUSIC-LOOPS).
- [ ] Mixed habitat ground tiles (if any) are declared with `MIXED_TILE_OK <TILE_ID> :: <reason>` within the 16-tile cap; cliffs remain main-tileset stock (WC3-MIXED-HABITAT-TILESET).
- [ ] For strictly separated level-based maps, each level defines distinct ground, water, buildings and a recognizable landmark silhouette matching its story place (no uniform brown discs) (WC3-DISTINCT-LEVEL-BIOMES).
- [ ] Every idea or approach the user proposed got a feasibility briefing before building: hard limits, what works, partial options with trade-offs, realistic alternatives; the user chose when it was not fully supported (GEN-IDEA-FEASIBILITY-BRIEFING, "Known limits" pointers in `docs/rules/general.md`).
- [ ] Every area the agent has not done before (for example portrait cameras and frame aspect, sound/voice data wiring, a new file format, a funmap genre) was researched before building: stock files and data, editor and format docs and community references inspected and concrete values noted; an own comparison against the reference designed; findings written as rules and checks before or while building; only then built, with unverified engine behaviour stated as untested (GEN-RESEARCH-BEFORE-BUILDING).
