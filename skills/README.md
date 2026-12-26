# Skills

Self-contained skill files (`SKILL.md` with YAML frontmatter: `name` and a `description` that says when to use it) for
agents that load skills (Cursor, Claude Code and others). Each skill is short and points to the guides, rules, tools
and checks of this repository. `AGENTS.md` stays the single mandatory entry point; the skills split its content by task.

| Skill | Use it when |
|---|---|
| [`wc3-campaign-maps`](wc3-campaign-maps/SKILL.md) | planning, building, fixing or delivering a Warcraft III campaign mission or campaign |
| [`wc3-classic-map-design`](wc3-classic-map-design/SKILL.md) | designing terrain, bases, creeps, doodads, pacing and objectives of any WC3 map |
| [`wc3-world-editor`](wc3-world-editor/SKILL.md) | technical work: `.w3x`/`.w3n`, JASS, object data, icons, tooltips, test maps, validators |
| [`wc3-new-content`](wc3-new-content/SKILL.md) | designing new custom units, buildings or heroes |
| [`wc3-modified-content`](wc3-modified-content/SKILL.md) | changing existing stock or custom objects |
| [`wc3-classic-races`](wc3-classic-races/SKILL.md) | designing a complete new classic-style custom race |
| [`wc3-ranked-maps`](wc3-ranked-maps/SKILL.md) | building and checking ranked/melee maps |
| [`wc3-quality-gate`](wc3-quality-gate/SKILL.md) | self-review, the delivery gate, provenance and honest reporting |
| [`wc3-tech-tree-layout`](wc3-tech-tree-layout/SKILL.md) | drawing, laying out, reviewing or fixing a Warcraft III tech tree chart (tiers, placement, researches, badges, requirement edges, self-review checklist) |
| [`wc3-feedback-and-learning`](wc3-feedback-and-learning/SKILL.md) | handling playtest feedback, learning mode, keeping examples current |

**Rule for every skill: examples are for learning, never for copying.** Do not copy layout, terrain, story, names,
numbers or triggers from any example mission, design note or good/bad case. Take only the principle. Accidentally
reusing a few general ideas is fine. See `examples/good-vs-bad/README.md`.

The decision rules behind the skills are in `docs/decision-logic.md`, the step lists in `docs/workflows.md`.

**Idea feasibility briefing (every skill):** when the user proposes an idea or approach, first tell them what the game and its editor can and cannot do for it (hard limits, what works, partial options with trade-offs, realistic alternatives) and let them choose before building (`GEN-IDEA-FEASIBILITY-BRIEFING`, `docs/rules/general.md`).

**Research before building an unfamiliar aspect (every skill):** before working in an area not done before, research how it is done correctly (stock files and data, editor and format docs, community references), design an own comparison against the reference, and record the findings as rules and checks before or while building (`GEN-RESEARCH-BEFORE-BUILDING`, `docs/rules/general.md`).
