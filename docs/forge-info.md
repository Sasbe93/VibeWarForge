# WarSkillForge info: what this forge can do

A rough overview of the capabilities in this repository. Legend: ✅ mature · 🟡 basics only · ⏳ planned.

**AI-assisted:** you make the creative decisions and the agent helps with checks, technical work, reviews and fixes. **Creative:** the agent itself becomes creative and designs or writes the content. Capabilities that work both ways are listed in both parts.

The overview shows the parts chosen at installation (`feedback/forge-install.json`, `docs/install-options.md`); without that file it shows all parts.

## 1. AI-assisted

- ✅ **Map design:** the agent checks and reviews classic maps, campaign missions and ranked/melee maps that you design (`docs/wc3-map-design.md`, `docs/wc3-campaign-design.md`, `docs/wc3-ranked-maps.md`), with about 155 checks.
- ✅ **Triggers, JASS, cinematics and quests:** the agent builds triggers and JASS from your instructions (mission builders `tools/wc3/mission/wc3mission.py`, JASS helpers), runs the pjass syntax check, checks your cinematics and quests (`docs/wc3-world-editor-technical.md`, `docs/wc3-storytelling-cinematics.md`) and fixes bugs.
- ✅ **Own units, heroes, abilities and races:** the agent edits unit, hero, ability and race data as you specify (`docs/wc3-modifying-units.md`), checks your designs (`docs/wc3-new-units.md`, `docs/wc3-custom-races.md`) and tests them with the race test map (`tools/wc3/race_testmap/`).
- ✅ **Auto test maps:** mission trigger test maps (`tools/wc3/mission_testmap/`, `docs/mission-trigger-test.md`) and race test maps (`tools/wc3/race_testmap/`, `docs/race-test-harness.md`).
- ✅ **Story and storytelling:** the agent checks and polishes your plot, quest texts and cinematics (`docs/wc3-storytelling-cinematics.md`).
- ✅ **TTS voice:** the agent turns dialogue you wrote into voiced lines with the Kokoro TTS model (`tools/wc3/voice_tts.py`, `docs/voice-delivery-markup.md`).
- ✅ **Preview renders:** map and model preview renders (`tools/wc3/render_wc3.py`, `tools/wc3/render_preview.py`).
- ✅ **Icons:** icon checks and generated hero learn icons (`tools/wc3/check_icons.py`, `tools/wc3/make_learn_icon.py`).
- 🟡 **AI:** checks of campaign AI built with triggers and JASS (campaign AI helpers in `tools/lib/wc3/campaign_ai.py`, AI observation test).
- 🟡 **Models:** import, check and render models only (`tools/wc3/model_import.py`, model checks, preview render).
- ✅ **Reference metrics and stock tech data:** reference map metrics (`data/reference_metrics/`) and stock tech data and tech-tree charts of the base races (`data/wc3/`, `docs/wc3-stock-data.md`).
- ✅ **Feedback loop:** design feedback on your maps is reviewed and goes into rules and checks; sanitized, consent-gated error and playtest reports (`docs/feedback-loop.md`).

## 2. Creative

- ✅ **Map design:** the agent designs classic maps, campaign missions and ranked/melee maps itself (`docs/wc3-map-design.md`, `docs/wc3-campaign-design.md`, `docs/wc3-ranked-maps.md`).
- ✅ **Triggers, JASS, cinematics and quests:** the agent writes the triggers, JASS, cinematics and quests of its missions (`tools/wc3/mission/`, `docs/wc3-storytelling-cinematics.md`).
- ✅ **Own units, heroes, abilities and races:** the agent creates new units, heroes and abilities and whole custom races with their tech tree (`docs/wc3-new-units.md`, `docs/wc3-custom-races.md`, `docs/custom-race-techtree.md`).
- ✅ **Story and storytelling:** the agent writes the campaign plot, quests and cinematics, using the gameplay and story pattern catalogue (`docs/campaign-design-catalog.md`, `docs/wc3-storytelling-cinematics.md`).
- ✅ **TTS voice:** the agent writes and voices the dialogue of its missions (`tools/wc3/voice_tts.py`, `docs/voice-delivery-markup.md`).
- 🟡 **AI:** the agent scripts enemy AI for its missions with triggers and JASS (`tools/lib/wc3/campaign_ai.py`).
- 🟡 **Models:** import, check and render models (`tools/wc3/model_import.py`, model checks, preview render).
- ⏳ **Tech-Tree-Maker:** optional companion app for drawing tech trees (editor, PDF, PNG and SVG export). Not bundled with this repository; installed only if chosen at installation.

All checks are static or simulated unless a map was tested in game; static checks are not proof that a map works in game.
