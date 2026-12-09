# Good and bad examples

Real failure cases and the patterns that fix them, so an agent learns the principles instead of repeating old mistakes.

> **Do NOT copy from the examples.** Never copy layout, terrain, story, names, numbers or triggers from any example,
> good or bad. They exist only to teach principles. Accidentally reusing a few general ideas is fine; a mission that
> copies an example's design is rejected (`GEN-EXAMPLES-ARE-STRUCTURE`, gate `example_copy`).

## What is here
| File | Content |
|---|---|
| `bad-terrain-and-look.md` | Bad cases about terrain, doodads and look, each with bad pattern, why it is bad, correct pattern, the check that catches it and the rule IDs |
| `bad-missions-and-objectives.md` | Bad cases about objectives, enemies, openings, story, rewards, delivery and tests |
| `good-examples.md` | The good examples (what each teaches, how they are checked) |
| `good_examples.json` | Machine-readable registry of good examples, and of examples that were moved to bad |

Cases use only own text. No Blizzard data, no maps, no owner chat details.

## Maintenance rule: good examples must stay good
A good example is only good until a newer rule or a playtest shows otherwise. Keep them current:
1. **Re-check on every new rule or check.** `python3 tools/selftest_examples.py` runs the current gate checks (design-note
   completeness, design brief, exception reasons, English text) over every good example in `good_examples.json` and fails if
   one no longer passes. Run it in the same turn you add a rule, a check or a lesson (`docs/workflows.md`, section 3).
2. **When a good example turns out to be bad** (the owner says so, or a new check fails on it): do not just edit it.
   Move its entry from `good` to `moved_to_bad` in `good_examples.json` with `id`, `reason`, `date`, the new bad case
   `case` and `replaced_by` (a better good example), write the bad case in a `bad-*.md` file with the reason, and add or
   promote the replacement. The selftest checks that the case and the replacement exist.
3. **If an example breaks a rule, fix or replace it immediately.** Examples get copied.
4. **Every bad case names a check or says why none exists** and names the rule IDs it relates to; the selftest verifies that
   each named check and rule exists.

## Add a new case
Copy the block format of the existing cases (`### BAD-...: title`, then `Bad pattern`, `Why it is bad`, `Correct pattern`,
`Caught by`, optional `Rules`). Describe a real failure recorded in `docs/lessons.md` or in the rules' "Why" lines, in your own
words. Run `python3 tools/selftest_examples.py`.
