#!/usr/bin/env python3
"""Regression selftests for WarSkillForge GitHub issues #1-#8 (2026-12-23).

Verifies each fix against synthetic bad and good fixtures:
  #1 mission_builder_tags: unit tags containing 'd' (dryad, midNW) are safe with drop-tag parsing
  #2 check_map_design_wc3 / area_incentive_b: trigger/chapter test maps are excluded from comparison
  #3 check_difficulty: recognises DS_Count/DS_Scale and fixes branch-table else mapping
  #4 voice_tts: // VO: comments with commas and parentheses never corrupt rewritten JASS arguments
  #5/#6 check_stall_watchdog + gen_trigger_test + deliver: -spoiler on/off toggles FogEnable/FogMaskEnable
        both ways, on-screen hint is required, and deliver packs Tests/README.txt
  #7/#8 check_game_form: GAME_FORM, START_STATE, INVULN_OK, and LEVEL_CAP_OK checks
"""
import os
import sys
import tempfile
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'tools'),
    os.path.join(ROOT, 'tools', 'wc3'),
    os.path.join(ROOT, 'tools', 'ranked', 'wc3'),
    os.path.join(ROOT, 'tools', 'lib'),
    os.path.join(ROOT, 'tools', 'lib', 'wc3'),
]


def test_issue_1_drop_tags():
    import wc3melee
    # Ordinary unit tags containing 'd' must NOT be parsed as drop tags
    for tag in ('dryad', 'midNW', 'guard1', 'druid_leader', 'camp_dryad', 'defend'):
        assert wc3melee._drop_level(tag) is None, f'false positive drop tag on {tag!r}'
    # Standard ranked drop tags and explicit :drop= tags must still parse
    assert wc3melee._drop_level('camp0d2') == 2
    assert wc3melee._drop_level('camp12d5') == 5
    assert wc3melee._drop_level('boss_north:drop=4') == 4
    # Full Melee.jass generation with 'd'-containing tags must succeed without ValueError
    m = wc3melee.Melee(64, 'rot2', 1, 'TagTest', 2, 'desc')
    m.units = [
        dict(id='sloc', x=-1000.0, y=-1000.0, a=0.0, o=0, gold=0, tag=''),
        dict(id='sloc', x=1000.0, y=1000.0, a=0.0, o=1, gold=0, tag=''),
        dict(id='edry', x=0.0, y=0.0, a=90.0, o=0, gold=0, tag='dryad'),
        dict(id='hfoo', x=100.0, y=0.0, a=90.0, o=0, gold=0, tag='midNW'),
        dict(id='nogr', x=200.0, y=200.0, a=270.0, o=wc3melee.NA, gold=0, tag='camp0d3'),
    ]
    st = [u for u in m.units if u['id'] == 'sloc']
    j = m.jass(st, [-3000, -3000, 3000, 3000, -3000, 3000, 3000, -3000])
    assert 'SaveInteger(gDrop, GetHandleId(gg_unit_n004), 0, 3)' in j
    assert j.count('SaveInteger(gDrop') == 1


def test_issue_2_area_incentive_excludes_test_maps():
    import ranked_rules_area_incentive as AI
    for p in (
        'output/my_mission/Tests/MyMission_TriggerTest.w3x',
        'output/my_mission/MyMission_ChapterTest.w3x',
        'output/my_mission/MyMission_TriggerTest.w3x',
        'output/my_mission/MyMission_TestMap.w3x',
        'output/my_mission/MyMission_test.w3x',
    ):
        assert AI.is_test_map_path(p) is True, f'expected test map path: {p}'
    for p in (
        'output/my_mission/MyMission.w3x',
        'output/ranked/RiverFord.w3x',
        'output/example_mission/Example_Mission.w3x',
    ):
        assert AI.is_test_map_path(p) is False, f'real map wrongly flagged as test map: {p}'


def test_issue_3_difficulty_ds_count_and_branch_else():
    import check_difficulty as CD
    # DS_Count-only scaling must be recognized and pass >= 1.30
    j_ds = """function SpawnWave takes nothing returns nothing
    local integer wave = DS_Count(2, 4, 6, 8)
    call TriggerRegisterTimerEventPeriodic(tWave, DS_Scale(70.0, 60.0, 45.0, 35.0))
endfunction"""
    a_ds = CD.analyse(j_ds)
    assert a_ds is not None and a_ds['pressure'] >= 1.30, a_ds
    assert not a_ds['unscaled'], a_ds['unscaled']

    # Branch table with if gDiff == 0 / elseif gDiff == 1 / else (Hard) must not overwrite Normal
    j_br = """globals
    integer gDiff = 1
endglobals
function WaveCfg takes nothing returns nothing
    local integer waveCount = 0
    if gDiff == 0 then
        set waveCount = 2
    elseif gDiff == 1 then
        set waveCount = 4
    else
        set waveCount = 6
    endif
endfunction"""
    a_br = CD.analyse(j_br)
    assert a_br is not None and abs(a_br['wave'] - 1.5) < 1e-6, a_br

    # Flat / unscaled mission still fails (< 1.30)
    j_flat = """globals
    integer gDiff = 1
endglobals
function WaveFlat takes nothing returns nothing
    local integer waveCount = DS_Count(4, 4, 4, 4)
endfunction"""
    a_flat = CD.analyse(j_flat)
    assert a_flat is not None and a_flat['pressure'] < 1.30, a_flat


def test_issue_4_voice_tts_comment_split():
    import voice_tts as VT
    line = '    call StorySay(u, "Hero", "Stand fast!", null, 3.0) // VO: [emotion: young, defiant] Stand fast! (pause)'
    found = VT.find_lines(line)
    assert len(found) == 1, found
    _n, fn, args, sp = found[0]
    assert fn == 'StorySay'
    assert args[sp[3]] == '3.0', f'duration arg corrupted by VO comment: {args!r}'
    assert VT._args_balanced(args) is True
    assert VT._args_balanced(['u', '"Hero"', '3.0) // VO: [emotion: young']) is False
    # Strings containing // must not be truncated
    code, cm = VT._split_comment('    call StorySay(u, "Hero", "http://example", null, 3.0) // VO: [emotion: calm] test')
    assert '"http://example"' in code and cm.strip().startswith('// VO:')


def test_issue_5_and_6_spoiler_visibility_and_deliver_readme():
    import check_stall_watchdog as CSW
    import deliver
    # Bad test map: missing FogEnable/FogMaskEnable toggles and TT_ShowHint
    bad_j = """function TT_Run takes nothing returns nothing
endfunction
function TT_Chat takes nothing returns nothing
    call DisplayCineFilter(false)
    call TT_MiniCover(false)
endfunction
function TT_ShowHint takes nothing returns nothing
endfunction
function TT_Start takes nothing returns nothing
endfunction"""
    _kind, bad = CSW.check(bad_j)
    for tok in ('FogEnable(false)', 'FogMaskEnable(false)', 'FogEnable(true)', 'FogMaskEnable(true)', 'TT_ShowHint'):
        assert any(tok in msg for msg in bad), f'expected {tok} failure in {bad}'

    # Generator template itself must contain all 4 fog toggles in TT_Chat
    gen_src = open(os.path.join(ROOT, 'tools', 'wc3', 'mission_testmap', 'gen_trigger_test.py'), encoding='utf-8').read()
    for tok in ('call FogEnable(false)', 'call FogMaskEnable(false)', 'call FogEnable(true)', 'call FogMaskEnable(true)'):
        assert tok in gen_src, f'gen_trigger_test.py missing {tok}'

    # deliver.build_tests_readme must name the test map and commands
    readme = deliver.build_tests_readme(['/tmp/MyMap_TriggerTest.w3x'])
    for tok in ('MyMap_TriggerTest.w3x', '-spoiler on', '-spoiler off', 'Esc'):
        assert tok in readme, f'Tests/README.txt missing {tok}'


def test_issue_7_and_8_check_game_form():
    import check_game_form as CGF
    bad_j = """function InitBoss takes nothing returns nothing
    local unit boss = CreateUnit(Player(1), 'Ulic', 0.0, 0.0, 0.0)
    call SetUnitInvulnerable(boss, true)
endfunction"""
    bad_misc = "[Misc]\nMaxHeroLevel=6\n"
    F, W, _I = CGF.check_data(bad_j, note="# Minimal Note\nNo declarations here.\n", misc_txt=bad_misc)
    assert len(F) == 4, f'expected 4 FAILs on bad fixture, got {len(F)}: {F}'
    prefixes = {x.split(':')[0] for x in F}
    assert prefixes == {
        'game_form_missing',
        'start_state_missing',
        'invulnerable_unjustified',
        'level_cap_unjustified',
    }, prefixes

    # Good fixture with declarations and concrete justifications passes with 0 FAIL
    good_note = """# Good Note
GAME_FORM: coop :: 2 human players defend together against waves from the east
START_STATE: Both players start at the western bastion with heroes and workers; enemies attack from the east; destroy the eastern portal to win.
INVULN_OK :: Ulic :: Boss remains invulnerable until all three outer pylons are destroyed by the players
LEVEL_CAP_OK :: Early chapter hero cap keeps progression balanced across the campaign arc
"""
    F2, W2, _I2 = CGF.check_data(bad_j, note=good_note, misc_txt=bad_misc)
    assert len(F2) == 0, f'expected 0 FAILs on good fixture, got: {F2}'
    assert len(W2) == 2, f'expected 2 justified WARNs, got: {W2}'

    # Example mission Design Note must pass check_game_form
    ex_note = open(os.path.join(ROOT, 'templates', 'Design_Note_example_wc3_mission.md'), encoding='utf-8').read()
    F3, _W3, _I3 = CGF.check_data('', note=ex_note)
    assert len(F3) == 0, f'example mission Design Note failed check_game_form: {F3}'


def test_issue_19_quest_registry_and_hero_atar():
    import check_ability_targets as CAT
    import check_test_results as CTR
    # atar with hero without nonhero emits WARN (not FAIL) so deliberate hero-only spells stay allowed
    w3a = {'A001': ('ANcl', {'atar': {1: 'hero,enemy,ground'}, 'anam': {0: 'Test Spell'}})}
    F, W, _I, _n = CAT.check_data(w3a, stock_ab={'ANcl': {'targs1': '_'}})
    assert len(F) == 0, F
    assert any('target_hero_without_nonhero' in w for w in W), W
    # Adding nonhero clears the warning
    w3a_ok = {'A001': ('ANcl', {'atar': {1: 'hero,nonhero,enemy,ground'}, 'anam': {0: 'Test Spell'}})}
    F2, W2, _I2, _n2 = CAT.check_data(w3a_ok, stock_ab={'ANcl': {'targs1': '_'}})
    assert len(F2) == 0 and not any('target_hero_without_nonhero' in w for w in W2), (F2, W2)
    # Trigger test TT_RegQuest lazy init source check
    src = open(os.path.join(ROOT, 'tools', 'wc3', 'mission_testmap', 'gen_trigger_test.py'), encoding='utf-8').read()
    assert 'if gTTH == null then' in src and 'set gTTH = InitHashtable()' in src
    assert 'function TT_QName' in src and 'if gTTH != null and HaveSavedString' in src
    # Gate cast respects Ncl2 instead of hardcoding 'imm'
    assert "o = (list(mods['Ncl6'].values())[0], {1: 'target', 2: 'point', 3: 'point'}.get(_tt, 'imm'))" in src
    # check_test_results flags TT_RegQuest missing lazy init
    assert 'quest_registry: TT_RegQuest does not lazily initialize gTTH when null' in open(os.path.join(ROOT, 'tools', 'wc3', 'check_test_results.py'), encoding='utf-8').read()


def test_issue_20_channel_orders():
    import check_channel_orders as CCO
    known = CCO.load_stock_orders()
    assert len(known) >= 200, len(known)
    # Real orders cited in issue #20 must pass for matching Ncl2
    real = {
        'A001': ('ANcl', {'Ncl6': {1: 'stomp'}, 'Ncl2': {1: 0}}),
        'A002': ('ANcl', {'Ncl6': {1: 'spiritwolf'}, 'Ncl2': {1: 0}}),
        'A003': ('ANcl', {'Ncl6': {1: 'summonfactory'}, 'Ncl2': {1: 2}}),
        'A004': ('ANcl', {'Ncl6': {1: 'stasistrap'}, 'Ncl2': {1: 2}}),
        'A005': ('ANcl', {'Ncl6': {1: 'rejuvination'}, 'Ncl2': {1: 1}}),
        'A006': ('ANcl', {'Ncl6': {1: 'channel'}, 'Ncl2': {1: 3}}),
        'A007': ('ANcl', {'Ncl2': {1: 1}}),  # inherits default 'channel'
    }
    F, W, _I, n = CCO.check_data(real, known_orders=known)
    assert n == 7 and not F and not W, (F, W, n)
    # Unknown / typo / slot names must FAIL
    bad = {
        'A010': ('ANcl', {'Ncl6': {1: 'rejuvenation'}, 'Ncl2': {1: 1}}),
        'A011': ('ANcl', {'Ncl6': {1: 'stormbolt'}, 'Ncl2': {1: 1}}),
        'A012': ('ANcl', {'Ncl6': {1: 'warstomp'}, 'Ncl2': {1: 0}}),
        'A013': ('ANcl', {'Ncl6': {1: 'pocketfactory'}, 'Ncl2': {1: 2}}),
        'A014': ('ANcl', {'Ncl6': {1: 'q'}, 'Ncl2': {1: 0}}),
        'A015': ('ANcl', {'Ncl6': {1: ''}, 'Ncl2': {1: 0}}),
    }
    F2, _W2, _I2, _n2 = CCO.check_data(bad, known_orders=known)
    assert len(F2) == 6, F2
    # Exemption downgrades FAIL to WARN
    F3, W3, _I3, _n3 = CCO.check_data({'A014': bad['A014']}, notes_text='CHANNEL_ORDER_OK A014 :: custom test order verified in game', known_orders=known)
    assert not F3 and any('CHANNEL_ORDER_OK' in w for w in W3), (F3, W3)
    # Target-type mismatch warns without failing
    F4, W4, _I4, _n4 = CCO.check_data({'A020': ('ANcl', {'Ncl6': {1: 'stomp'}, 'Ncl2': {1: 1}}), 'A021': ('ANcl', {'Ncl6': {1: 'thunderbolt'}, 'Ncl2': {1: 0}})}, known_orders=known)
    assert not F4 and len(W4) == 2 and all('channel_order_target_mismatch' in w for w in W4), (F4, W4)
    # Verify gen_trigger_test does NOT force 1-USER / 11-COMPUTER slot normalization (issue #22 correction)
    gtt_src = open(os.path.join(ROOT, 'tools', 'wc3', 'mission_testmap', 'gen_trigger_test.py'), encoding='utf-8').read()
    assert 'SetPlayerSlotAvailable' not in gtt_src and 'MAP_CONTROL_COMPUTER' not in gtt_src


def test_issue_22_editor_compile_locals_and_pjass():
    import check_test_results as CTR
    bad_j = """function InitTrig_GS_Mission takes nothing returns nothing
    set gg_trg_GS_Mission = CreateTrigger()
    local integer x = 0
    call TT_Start()
endfunction"""
    fd_bad = dict(CTR.funcs(bad_j))
    assert CTR.find_locals_after_statement(fd_bad) == ['InitTrig_GS_Mission']
    good_j = """function InitTrig_GS_Mission takes nothing returns nothing
    // comment before locals is fine
    local integer x = 0
    local unit u = null
    set gg_trg_GS_Mission = CreateTrigger()
    call TT_Start()
endfunction"""
    fd_good = dict(CTR.funcs(good_j))
    assert CTR.find_locals_after_statement(fd_good) == []
    # start_checks reports editor_compile FAIL on local after statement
    fails = CTR.start_checks('__nonexistent__.w3x', bad_j, fd_bad, 'TT_FILE')
    assert any('local declaration after first statement' in f for f in fails), fails


def main():
    tests = [
        test_issue_1_drop_tags,
        test_issue_2_area_incentive_excludes_test_maps,
        test_issue_3_difficulty_ds_count_and_branch_else,
        test_issue_4_voice_tts_comment_split,
        test_issue_5_and_6_spoiler_visibility_and_deliver_readme,
        test_issue_7_and_8_check_game_form,
        test_issue_19_quest_registry_and_hero_atar,
        test_issue_20_channel_orders,
        test_issue_22_editor_compile_locals_and_pjass,
    ]
    for fn in tests:
        fn()
        print('PASS', fn.__name__)
    print(f'RESULT selftest_feedback_issues: PASS ({len(tests)} tests)')


if __name__ == '__main__':
    main()
