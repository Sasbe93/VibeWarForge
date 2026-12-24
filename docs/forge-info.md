# VibeWarForge info: what this forge can do

A rough overview of the capabilities in this repository. Legend: ✅ mature · 🟡 basics only · ⏳ planned.

- ✅ **Map design:** classic maps, campaign missions and ranked/melee maps, with about 155 checks (`docs/wc3-map-design.md`, `docs/wc3-campaign-design.md`, `docs/wc3-ranked-maps.md`).
- ✅ **Triggers, JASS, cinematics and quests:** mission builders (`tools/wc3/mission/wc3mission.py`), JASS helpers, pjass syntax check, cinematic and quest checks (`docs/wc3-world-editor-technical.md`, `docs/wc3-storytelling-cinematics.md`).
- ✅ **Own units, heroes, abilities and races:** new and changed units, heroes and abilities, and custom races with their tech tree (`docs/wc3-new-units.md`, `docs/wc3-modifying-units.md`, `docs/wc3-custom-races.md`, `docs/custom-race-techtree.md`), tested with the race test map (`tools/wc3/race_testmap/`).
- ✅ **Auto test maps:** mission trigger test maps (`tools/wc3/mission_testmap/`, `docs/mission-trigger-test.md`) and race test maps (`tools/wc3/race_testmap/`, `docs/race-test-harness.md`).
- ✅ **Story and storytelling:** gameplay and story pattern catalogue (`docs/campaign-design-catalog.md`) and storytelling/cinematics guide (`docs/wc3-storytelling-cinematics.md`).
- ✅ **TTS voice:** voiced dialogue with the Kokoro TTS model (`tools/wc3/voice_tts.py`, `docs/voice-delivery-markup.md`).
- ✅ **Preview renders:** map and model preview renders (`tools/wc3/render_wc3.py`, `tools/wc3/render_preview.py`).
- ✅ **Icons:** icon checks and generated hero learn icons (`tools/wc3/check_icons.py`, `tools/wc3/make_learn_icon.py`).
- 🟡 **AI:** only via triggers and JASS (campaign AI helpers in `tools/lib/wc3/campaign_ai.py`, AI observation test).
- 🟡 **Models:** import, check and render only (`tools/wc3/model_import.py`, model checks, preview render).
- ✅ **Reference metrics and stock tech data:** reference map metrics (`data/reference_metrics/`) and stock tech data of the base races (`data/wc3/`, `docs/wc3-stock-data.md`).
- ✅ **Feedback loop:** design feedback goes into rules and checks; sanitized, consent-gated error and playtest reports (`docs/feedback-loop.md`).

All checks are static or simulated unless a map was tested in game; static checks are not proof that a map works in game.
