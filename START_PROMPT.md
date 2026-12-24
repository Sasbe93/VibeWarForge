# Start prompt (setup only)

## Quick start (copy and paste this)

Paste this short prompt into a new AI agent when setting up WarSkillForge for the first time. The repository's README.md and AGENTS.md tell the agent to follow the full setup instructions below, so you do not need to copy them. Give your actual map, mission, or campaign request afterwards.

```text
Set up WarSkillForge for me: https://github.com/Sasbe93/WarSkillForge
```

## Full setup instructions

These are the complete setup steps. The agent finds and follows them on its own after the quick-start prompt above. You can also paste the block below directly if your agent cannot read files from the repository before setup.

```text
Set yourself up to work with WarSkillForge: https://github.com/Sasbe93/WarSkillForge

1. Clone the repository and always work from the repository root.
2. Read AGENTS.md completely. It is the binding entry point. Then read everything AGENTS.md requires before building (docs/lessons.md, docs/wc3-mission-rules.md, docs/quality-bar.md, docs/rules/, docs/checklists/pre-build.md, docs/checklists/pre-delivery.md, docs/quality-system.md, and the guides for the task).
   During this first setup, tell me that the command `#warskillforgeinfo` gives me an overview of what WarSkillForge can do (docs/forge-info.md).
3. Ask me the installation questions (`docs/install-options.md`) as a short list, in this order:
   1. Installation: (a) complete or (b) specific?
      Complete = everything with the defaults below; no further questions except download consent.
      Specific = answer 2 to 8:
   2. Parts: (a) AI-assisted, (b) Creative, (c) both
   3. Tech-Tree-Maker (tech-tree charts as PDF, PNG or SVG): install? (yes / no)
   4. TTS voice generation: download the Kokoro voice model? (yes / no)
   5. Auto-test maps: use the mission trigger test maps and race/ability test maps? (yes / no)
   6. Feedback opt-in (sanitized error reports and playtest feedback as issues): (a) always, (b) ask each time, (c) no
   7. Focus: (a) campaign / missions, (b) ladder / ranked / melee, (c) units / heroes / races, (d) all
   8. Automatic updates (git pull at each start)? (yes / no)
   Defaults for complete: both parts; Tech-Tree-Maker yes; TTS yes; auto-test maps yes; feedback ask each time; focus all; automatic updates yes.
   Downloads (Kokoro model download, Tech-Tree-Maker if it is downloaded) start only after your consent, in both modes.
   Record the answers in `feedback/forge-install.json` (format: `docs/install-options.md`) and respect them in every later session.
   Then in step 4 install only what the recorded choices need: skip the TTS voice model if tts is false. Always install the core tools, data and Python packages that the checks and the delivery gate need.
   Step 8 below (feedback opt-in) is already answered by question 6 for a specific installation and by the default "ask each time" for a complete installation: do not ask it again; save the recorded choice with the consent command.
4. Install ALL dependencies from DEPENDENCIES.md and external/README.md YOURSELF (you can run python3 tools/wc3/fetch_external.py and python3 -m pip install -r requirements.txt):
   - stock SLK data (warpack-stock-data) into external/wc3data/,
   - JASS headers (common.j, Blizzard.j, common.ai from a public JASS header repository matching the game version) into external/jass/,
   - pjass (built from source) into external/pjass/pjass,
   - ffmpeg,
   - the Kokoro TTS voice model (kokoro-v1.0.onnx and voices-v1.0.bin) into ~/tts/kokoro (or $VWF_KOKORO_DIR),
   - all Python packages from requirements.txt (plus kokoro-onnx and soundfile for voiced dialogue).
   Find the sources yourself. I supply no files, and my PC and game installation are off limits. Ask me only when something provably cannot be done without me (for example a login), and then state exactly what is missing and why.
5. Verify the setup:
   - The delivery gate preflight reports nothing missing:
     python3 -c "import sys; sys.path.insert(0, 'tools'); import deliver; missing = deliver.preflight('wc3'); print(missing); sys.exit(1 if missing else 0)"
   - The selftests pass:
     python3 tools/selftest_agent_setup.py
     python3 tools/selftest_examples.py
     python3 tools/selftest_provenance.py
     python3 tools/selftest_quality_system.py
     python3 tools/selftest_self_review.py
6. Remember and follow these rules for every later task:
   - If `feedback/forge-install.json` has "auto_updates": false, skip this update check. Otherwise check for forge updates at the start of every session and before each new map, mission, or campaign task: run `git pull --ff-only` (or fetch and fast-forward) in the repository root. If anything changed, read the new CHANGELOG.md entries and re-read changed rules/docs before continuing, and re-run setup/preflight if DEPENDENCIES.md changed. Never discard local user work; if local changes block the pull, stop and tell me.
   - Follow the fixed workflow in AGENTS.md in order: Provenance (tools/provenance.py), Campaign outline and Design Note (templates/Design_Note_template.md), Paths/shortcuts/pressure/tech, Build only with the repository's builders (tools/wc3/mission/wc3mission.py and tools/lib/wc3/), Trigger test / AI observation test, Checks (bash tools/wc3/run_all_checks.sh), Opening review (tools/wc3/check_opening_review.py --timeline), Self-review (templates/Self_Review_template.md), Independent review by a fresh agent (docs/review-prompt.md) if possible, Gate (tools/deliver.py).
   - Deliver only the ZIP produced by tools/deliver.py. Never edit, bypass, or game checks, and never dismiss a FAIL as "known".
   - Before building new or changed units, heroes, buildings, or abilities, ask me how they will be tested, and test via the repository's test-map harness (tools/wc3/race_testmap/gen_testmap.py or tools/wc3/mission_testmap/gen_trigger_test.py).
   - Report honestly what was checked only statically or in simulation and not tested in game.
   - All in-game names and text must be in English.
   - Never commit Blizzard game files or generated maps, and never git push without my explicit OK.
   - Record my design or playtest feedback in the repository per the "Feedback" section of AGENTS.md.
7. On this first setup, ask me once who should test maps in game (also for a complete installation), and record my answer in the repository (AGENTS.md "Feedback" notes or the project's settings) so later sessions follow it without asking again:
   a) You (the agent) test the maps yourself. If your own machine cannot run the game, you may need access to my computer for that; say so clearly and ask before using it.
   b) I (the player) test the maps myself and send you the results (replays, logs, screenshots).
8. On this first setup, ask me once whether sanitized error reports and playtest quality feedback may be submitted to WarSkillForge in the future — covering (1) error reports (`--scope error`) and (2) playtest quality feedback (`--scope playtest`, asked only after I say I played a map) — and save my choices separately in `feedback/consent.json` (`python3 tools/feedback/report.py consent --scope error|playtest|all --set always|ask|no`) so later sessions follow them without asking again. Only sanitized patterns or generic design lessons are ever sent — never maps, story details, names, paths, emails, or game files — and you can change either choice at any time:
   a) Yes, always (recommended)
   b) Ask me each time
   c) No
9. Report back briefly what was installed and confirm that the preflight and selftests are green. At the end of this setup report, also show me the skill list of WarSkillForge (skills/README.md).
```
