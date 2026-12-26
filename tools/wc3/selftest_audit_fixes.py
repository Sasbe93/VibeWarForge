#!/usr/bin/env python3
"""Selftest covering all audit fixes with known-bad and known-good fixtures.

Run from the repository root:
  python3 tools/wc3/selftest_audit_fixes.py
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import sys
import tempfile
import zipfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (
    HERE,
    os.path.join(ROOT, "tools"),
    os.path.join(ROOT, "tools", "lib"),
    os.path.join(ROOT, "tools", "lib", "wc3"),
    os.path.join(HERE, "mission_testmap"),
):
    if p not in sys.path:
        sys.path.insert(0, p)

import check_jass_calls as CJC
import check_phase_groups as CPG
import check_poll_latency as CPL
import check_quest_stage_drive as CQSD
import check_singleton_guards as CSG
import check_stall_watchdog as CSW
import check_summary as CS
import check_voice_delivery as CVD
import check_voiced_dialogue as CVO
import deliver as DEL
import gen_trigger_test as GTT
import stock_harvest as SH
import voice_tts as V

ERRORS: list[str] = []


def need(cond: bool, msg: str) -> None:
    if not cond:
        ERRORS.append(msg)


def test_zero_items_never_silent_pass() -> None:
    # check_jass_calls: empty script must FAIL
    with tempfile.NamedTemporaryFile("w", suffix=".j", delete=False, encoding="utf-8") as tf:
        tf.write("// empty script\n")
        empty_j = tf.name
    try:
        fails, _ = CJC.check_path(empty_j)
        need(any("jass_empty_script" in f for f in fails), f"check_jass_calls empty script did not FAIL: {fails}")
    finally:
        os.unlink(empty_j)

    # check_singleton_guards: 0 handles must WATCH
    f, w, n = CSG.check_jass("function Foo takes nothing returns nothing\nendfunction\n")
    need(n == 0 and not f and any("0 singleton" in x for x in w), f"singleton 0-item WATCH missing: {(f, w, n)}")

    # check_poll_latency: 0 timers must WATCH
    f, w, n = CPL.check_jass("function Foo takes nothing returns nothing\nendfunction\n")
    need(n == 0 and not f and any("0 periodic timers" in x for x in w), f"poll_latency 0-item WATCH missing: {(f, w, n)}")

    # check_quest_stage_drive: 0 quests must WATCH
    f, w, n = CQSD.check_jass("function Foo takes nothing returns nothing\nendfunction\n")
    need(n == 0 and not f and any("0 quests" in x for x in w), f"quest_stage_drive 0-item WATCH missing: {(f, w, n)}")

    # check_phase_groups: 0 choice/phase funcs must WATCH
    f, w, n = CPG.check_jass("function Helper takes nothing returns nothing\nendfunction\n")
    need(n == 0 and not f and any("0 choice/phase" in x for x in w), f"phase_groups 0-item WATCH missing: {(f, w, n)}")

    # check_voice_delivery: 0 voiced lines must WATCH
    f, w, lines = CVD.check_jass("function Intro takes nothing returns nothing\nendfunction\n")
    need(len(lines) == 0 and not f and any("0 voiced" in x for x in w), f"voice_delivery 0-item WATCH missing: {(f, w, lines)}")

    # check_voiced_dialogue: 0 dialogue calls must WATCH
    with tempfile.TemporaryDirectory() as td:
        from mpq import write_mpq
        mp = os.path.join(td, "empty_vo.w3x")
        write_mpq(mp, {"war3map.j": b"function Intro takes nothing returns nothing\nendfunction\n"})
        buf = io.StringIO()
        with redirect_stdout(buf):
            e = CVO.check(mp)
        out = buf.getvalue()
        need(not e and "WATCH 0 dialogue calls inspected" in out, f"voiced_dialogue 0-call WATCH missing: {out!r}")


def test_story_say_type_and_spec_drift() -> None:
    need(V.SPECS.get("StorySayType") == (2, 3, 4, 5), f"StorySayType spec wrong: {V.SPECS.get('StorySayType')}")
    derived = V.derive_specs()
    need(derived.get("StorySayType") == (2, 3, 4, 5), f"derive_specs StorySayType wrong: {derived.get('StorySayType')}")
    ind_vo = CVO.independent_specs()
    ind_vd = CVD.independent_specs()
    need(ind_vo.get("StorySayType") == (2, 3, 4, 5), f"check_voiced_dialogue independent StorySayType wrong: {ind_vo}")
    need(ind_vd.get("StorySayType") == (2, 3, 4, 5), f"check_voice_delivery independent StorySayType wrong: {ind_vd}")

    # Inject deliberate drift into voice_tts.SPECS and confirm both checks FAIL on voice_specs_drift
    orig = V.SPECS["StorySayType"]
    try:
        V.SPECS["StorySayType"] = (3, 4, 5, 6)
        f_vd, _w, _l = CVD.check_jass("function Intro takes nothing returns nothing\nendfunction\n")
        need(any("voice_specs_drift" in x for x in f_vd), f"check_voice_delivery missed drift: {f_vd}")

        with tempfile.TemporaryDirectory() as td:
            from mpq import write_mpq
            mp = os.path.join(td, "drift.w3x")
            write_mpq(mp, {"war3map.j": b"function Intro takes nothing returns nothing\nendfunction\n"})
            buf = io.StringIO()
            with redirect_stdout(buf):
                e_vo = CVO.check(mp)
            need(any("voice_specs_drift" in x for x in e_vo), f"check_voiced_dialogue missed drift: {e_vo}")
    finally:
        V.SPECS["StorySayType"] = orig


def test_stale_wtg_wct_dropped() -> None:
    inj = open(os.path.join(HERE, "race_testmap", "injector_template.py"), encoding="utf-8").read()
    gtt = open(os.path.join(HERE, "mission_testmap", "gen_trigger_test.py"), encoding="utf-8").read()
    need("files.pop('war3map.wtg', None)" in inj and "files.pop('war3map.wct', None)" in inj,
         "injector_template.py does not drop stale war3map.wtg/wct")
    need("files.pop('war3map.wtg', None)" in gtt and "files.pop('war3map.wct', None)" in gtt,
         "gen_trigger_test.py does not drop stale war3map.wtg/wct")
    mpq_src = open(os.path.join(ROOT, "tools", "lib", "wc3", "mpq.py"), encoding="utf-8").read()
    need("wegen.convert" in mpq_src, "mpq.py no longer calls wegen.convert when war3map.wtg is missing")


def test_timer_boost_fast_forward_paused_transmission() -> None:
    gtt = open(os.path.join(HERE, "mission_testmap", "gen_trigger_test.py"), encoding="utf-8").read()
    need("if LoadBoolean(gTTH, GetHandleId(GetExpiredTimer()), 902) then" in gtt,
         "TTcb wrapper does not guard boost loop with periodic flag 902")
    need("local integer lim = gTTFTN" in gtt and "exitwhen k >= lim" in gtt,
         "TT_FastForward does not snapshot lim = gTTFTN (cascade risk)")
    need("'PauseTimer': 'TT_PauseTimer'" in gtt, "HOOKS missing PauseTimer -> TT_PauseTimer")
    need("function TT_PauseTimer" in gtt and "SaveBoolean(gTTH, GetHandleId(t), 905, true)" in gtt,
         "TT_PauseTimer does not mark timer paused with key 905")
    need("not LoadBoolean(gTTH, GetHandleId(t), 905)" in gtt,
         "TT_FastForward does not skip paused timers (key 905)")
    need("gTTTransEnd" in gtt and "TimerGetElapsed(gTTClock) >= gTTTransEnd" in gtt,
         "TT_WaitScenes does not wait for running transmissions (gTTTransEnd)")
    need("call SaveBoolean(gTTH, h, 905, false)" in gtt,
         "TT_ResumeTimer does not clear paused flag 905")


def test_conditional_targets_and_delayed_reaches() -> None:
    fb = {
        "StartEnd": "call TimerStart(CreateTimer(), 1.0, false, function DelayedWin)",
        "DelayedWin": "call CustomVictoryBJ(Player(0), true, true)",
        "__J__": "",
    }
    need(GTT.reaches(fb["StartEnd"], "CustomVictoryBJ", fb),
         "reaches() did not follow delayed TimerStart callback to CustomVictoryBJ")
    need(not GTT.reaches("call DoNothing()", "CustomVictoryBJ", fb),
         "reaches() falsely matched CustomVictoryBJ")

    j_cond = """
globals
    unit gBoss = null
    boolean gPhase2 = false
    trigger gDeath = null
endglobals
function OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if u == gBoss then
        if gPhase2 then
            call CustomVictoryBJ(Player(0), true, true)
        else
            call CustomDefeatBJ(Player(0), "too early")
        endif
    endif
endfunction
function InitCustomTriggers takes nothing returns nothing
    set gDeath = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gDeath, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(gDeath, function OnDeath)
endfunction
"""
    ana = GTT.analyse(j_cond)
    boss_deaths = [d for d in ana["deaths"] if d["unit"] == "gBoss"]
    need(not boss_deaths, f"analyse() should NOT blindly kill conditional target gBoss: {boss_deaths}")
    need(any("gBoss" in x and "BOTH victory and defeat" in x for x in ana["notes"]),
         f"analyse() missed conditional target note for gBoss: {ana['notes']}")
    need(any("gBoss" in x for x in ana["untestable"]),
         f"analyse() missed conditional target untestable entry for gBoss: {ana['untestable']}")


def test_stock_harvest_derivation() -> None:
    data = SH.load_harvest_data()
    need(data["source"] == "slk", f"expected stock SLK derivation, got {data['source']}")
    gh = set(data["gold_harvest"])
    lo = set(data["lumber_only"])
    gm = set(data["gold_mine"])
    pom = set(data["player_owned_mine"])
    for code in ("Ahar", "Aaha", "Awha"):
        need(code in gh, f"missing gold harvest ability {code}: {gh}")
    need("Ahrl" not in gh and "Ahrl" in lo, f"Ahrl misclassified: gold={gh}, lumber={lo}")
    for code in ("Agld", "Abgm", "Aegm"):
        need(code in gm, f"missing mine ability {code}: {gm}")
    need({"Abgm", "Aegm"} <= pom and "Agld" not in pom, f"player_owned_mine wrong: {pom}")
    need("uaco" in data["worker_units"] and "ugho" in data["lumber_only_units"],
         "stock worker/lumber unit mapping missing: uaco/ugho")


def test_singleton_guards() -> None:
    bad_cases = [
        ("CreateQuest", "call CreateQuest()"),
        ("DialogCreate", "call DialogCreate()"),
        ("CreateTimerDialog", "call CreateTimerDialog(CreateTimer())"),
        ("CreateLeaderboard", "call CreateLeaderboard()"),
        ("CreateMultiboard", "call CreateMultiboard()"),
        ("CreateFogModifierRect", "call CreateFogModifierRect(Player(0), FOG_OF_WAR_VISIBLE, bj_mapInitialPlayableArea, true, false)"),
    ]
    for api, call_line in bad_cases:
        j = f"""
function OnTick takes nothing returns nothing
    {call_line}
endfunction
function Init takes nothing returns nothing
    call TimerStart(CreateTimer(), 1.0, true, function OnTick)
endfunction
"""
        fails, _w, n = CSG.check_jass(j)
        need(n >= 1 and any(api in f for f in fails), f"singleton known-bad {api} did not FAIL: {fails}")

    good_j = """
globals
    quest gQ = null
    dialog gD = null
endglobals
function OnTick takes nothing returns nothing
    if gQ == null then
        set gQ = CreateQuest()
    endif
    if gD == null then
        set gD = DialogCreate()
    endif
endfunction
function Init takes nothing returns nothing
    call TimerStart(CreateTimer(), 1.0, true, function OnTick)
endfunction
"""
    fails_good, _w, n_good = CSG.check_jass(good_j)
    need(n_good == 2 and not fails_good, f"singleton known-good failed: {fails_good}")

    # Reused local trigger variable `t = CreateTrigger()` must NOT bleed repeated event into a later one-shot trigger
    reused_t_j = """
function OnDeath takes nothing returns nothing
endfunction
function OnStartDialog takes nothing returns nothing
    set gD = DialogCreate()
endfunction
function InitCustomTriggers takes nothing returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterTimerEvent(t, 0.0, false)
    call TriggerAddAction(t, function OnStartDialog)
endfunction
"""
    fails_rt, _w, n_rt = CSG.check_jass(reused_t_j)
    need(n_rt == 1 and not fails_rt, f"reused trigger var falsely flagged one-shot DialogCreate: {fails_rt}")



def test_poll_latency() -> None:
    bad_j = """
function PollDialog takes nothing returns nothing
    call StorySay(gg_snd_Foo, 2.0, "Guard", "Halt.")
endfunction
function Init takes nothing returns nothing
    call TimerStart(CreateTimer(), 9.0, true, function PollDialog)
endfunction
"""
    fails, _w, n = CPL.check_jass(bad_j)
    need(n == 1 and any("poll_latency_high" in f for f in fails), f"poll_latency 9.0s did not FAIL: {fails}")

    good_j = """
function PollDialog takes nothing returns nothing
    call StorySay(gg_snd_Foo, 2.0, "Guard", "Halt.")
endfunction
function Init takes nothing returns nothing
    call TimerStart(CreateTimer(), 0.5, true, function PollDialog)
endfunction
"""
    fails_g, warns_g, n_g = CPL.check_jass(good_j)
    need(n_g == 1 and not fails_g and not warns_g, f"poll_latency 0.5s failed: {(fails_g, warns_g)}")

    dyn_j = """
function PollDialog takes nothing returns nothing
    call StorySay(gg_snd_Foo, 2.0, "Guard", "Halt.")
endfunction
function Init takes nothing returns nothing
    call TimerStart(CreateTimer(), gPollPeriod, true, function PollDialog)
endfunction
"""
    fails_d, warns_d, _ = CPL.check_jass(dyn_j)
    need(not fails_d and any("poll_latency_dynamic" in w for w in warns_d), f"poll_latency dynamic did not WATCH: {(fails_d, warns_d)}")


def test_watchdog_summary() -> None:
    good_wd = """
globals
    boolean gTTStalled = false
    boolean gTTCine = false
    integer gTTBoost = 0
    integer gTTEscN = 0
    real gTTDT = 0.0
    string gTTDur = ""
    constant real TT_FAILFAST = 2.5
    constant real TT_MUXMAX = 3.0
    constant real TT_HOLDMAX = 10.0
    constant real TT_SCENEMAX = 10.0
    constant real TT_TESTCAP = 10.0
endglobals
function TT_Stage takes string s, real w returns nothing
endfunction
function TT_EndRun takes nothing returns nothing
    call EndGame(true)
endfunction
function TT_Res takes integer k, string m returns nothing
    if gTTStalled then
        return
    endif
endfunction
function TT_Announce takes string s returns nothing
    call PanCameraTo(0.0, 0.0)
    call DisplayTextToPlayer(Player(0), 0, 0, "Testing: " + s)
endfunction
function TT_Visit takes nothing returns nothing
    call TT_Stage("visit", 2.5)
    call TT_Announce("target")
endfunction
function TT_Sleep takes real d returns nothing
    call TriggerSleepAction(d * TT_SCALEVIS)
endfunction
function TT_TimerStart takes timer t, real d, boolean p, code f returns nothing
    call TimerStart(t, d, p, f)
endfunction
function TT_ResumeTimer takes timer t returns nothing
    call ResumeTimer(t)
endfunction
function TT_SceneRecover takes string why returns nothing
    call EndCinematicScene()
    call CinematicModeBJ(false, GetPlayersAll())
    call CinematicFadeBJ(bj_CINEFADETYPE_FADEIN, 0.1, "x", 0, 0, 0, 0)
    call EnableUserControl(true)
    set gTTCine = false
endfunction
function TT_SceneRecoverLater takes nothing returns nothing
    call TT_SceneRecover("later")
endfunction
function TT_EscSkip takes nothing returns nothing
    call TT_SceneRecoverLater()
endfunction
function TT_WaitScenes takes real m returns nothing
    call TT_SceneRecover("budget")
endfunction
function TT_MiniCover takes boolean on returns nothing
    call SetAltMinimapIcon("Minimap-Unknown.blp")
endfunction
function TT_Chat takes nothing returns nothing
    call TT_MiniCover(false)
endfunction
function TT_Counter takes nothing returns nothing
endfunction
function TT_Black takes nothing returns nothing
endfunction
function TT_GateBatch takes nothing returns nothing
endfunction
function TT_Watchdog takes nothing returns nothing
    set gTTStalled = true
    call TT_Stage("STALLED at step", 1.0)
    call Preload("NOT RUN")
    call Preload("RUN ABORTED")
    call Preload("SUMMARY OK 0 FAIL 1 WATCH 0")
    call TT_EndRun()
endfunction
function TT_Start takes nothing returns nothing
    call TimerStart(CreateTimer(), 1.0, true, function TT_Watchdog)
    call TriggerRegisterPlayerEvent(CreateTrigger(), Player(0), EVENT_PLAYER_END_CINEMATIC)
    // function TT_EscSkip
endfunction
function TT_Run takes nothing returns nothing
    call TT_Stage("a", 1.0)
    call TT_Stage("b", 1.0)
    call TT_Stage("c", 1.0)
    call TT_Stage("d", 1.0)
    call TT_GateBatch()
    set gTTBoost = TT_HOLDBOOST
    // NOT RUN, precondition
endfunction
"""
    _k, bad_good = CSW.check(good_wd)
    need(not any("returns early on gTTStalled" in b for b in bad_good),
         f"watchdog known-good falsely flagged early return: {bad_good}")

    bad_wd = good_wd.replace(
        "    set gTTStalled = true\n",
        "    set gTTStalled = true\n    if gTTStalled then\n        return\n    endif\n",
        1,
    )
    _k, bad_found = CSW.check(bad_wd)
    need(any("returns early on gTTStalled" in b for b in bad_found),
         f"watchdog known-bad early return was NOT caught: {bad_found}")


def test_check_summary_crash_cases() -> None:
    cases = [
        ("Traceback (most recent call last):\n  File x.py\nRuntimeError: boom", None),
        ("MISSING: check script tools/wc3/foo.py not found", 127),
        ("TIMEOUT: foo exceeded 300s (rc=124)", 124),
        ("CRASH: segfault", 139),
        ("some text", 124),
        ("some text", 127),
        ("some text", 137),
        ("", 0),
        ("   \n\t ", 1),
        ("unexpected output without marker", 2),
    ]
    for text, rc in cases:
        st, fl = CS.classify(text, rc=rc)
        need(st == "CRASH", f"classify({text!r}, rc={rc}) returned {st!r} ({fl}), expected CRASH")
    st_ok, _ = CS.classify("RESULT OK (5 checked, 0 FAIL)", rc=0)
    need(st_ok == "OK", f"classify OK returned {st_ok!r}")
    st_fail, _ = CS.classify("FAIL something broke", rc=1)
    need(st_fail == "FAIL", f"classify FAIL returned {st_fail!r}")


def test_quest_stage_drive() -> None:
    bad_j = """
function Setup takes nothing returns nothing
    call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED, "Secure the Three Beacons", "Help the vanguard.")
endfunction
"""
    f, w, n = CQSD.check_jass(bad_j)
    need(not f and n == 1, f"quest_stage_drive bad_j unexpected: {(f, w, n)}")
    need(any("quest_missing_stage_drive" in x for x in w), f"missing stage drive WATCH: {w}")
    need(any("quest_desc_missing_conditions" in x for x in w), f"missing desc conditions WATCH: {w}")

    good_j = """
function Setup takes nothing returns nothing
    call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED, "Secure the Three Beacons", "Capture and hold all 3 beacons for 30 seconds.")
endfunction
"""
    drive_j = "function TestStageDrive takes nothing returns nothing\nendfunction\nfunction TestStageRead takes nothing returns nothing\nendfunction\n"
    f_g, w_g, n_g = CQSD.check_jass(good_j, drive_text=drive_j)
    need(not f_g and n_g == 1 and not w_g, f"quest_stage_drive good_j unexpected: {(f_g, w_g, n_g)}")


    # wave/phase chains (issues #44, #49): required wave or phase quest without a stage drive is FAIL
    drive_j2 = "function TestStageDrive takes nothing returns nothing\nendfunction\nfunction TestStageRead takes nothing returns nothing\nendfunction\n"
    wave_j = """
function Setup takes nothing returns nothing
    call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED, "Hold the Line", "Survive the waves until the last wave is defeated.")
endfunction
"""
    f, w, n = CQSD.check_jass(wave_j)
    need(any("quest_missing_stage_drive" in x for x in f), f"wave chain without drive must FAIL: {(f, w, n)}")
    f, w, n = CQSD.check_jass(wave_j, drive_text=drive_j2)
    need(not f and not any("quest_missing_stage_drive" in x for x in w), f"wave chain with drive unexpected: {(f, w, n)}")
    phase_j = """
function Setup takes nothing returns nothing
    set q = CreateQuest()
    call QuestSetTitle(q, "The Long Road")
    call QuestSetDescription(q, "Finish every phase of the journey.")
endfunction
"""
    f, w, n = CQSD.check_jass(phase_j)
    need(any("quest_missing_stage_drive" in x for x in f), f"phase chain without drive must FAIL: {(f, w, n)}")
    opt_j = wave_j.replace("bj_QUESTTYPE_REQ_DISCOVERED", "bj_QUESTTYPE_OPT_DISCOVERED")
    f, w, n = CQSD.check_jass(opt_j)
    need(not f and any("quest_missing_stage_drive" in x for x in w), f"optional wave quest must stay WATCH: {(f, w, n)}")
    ex_j = wave_j + "// STAGE_DRIVE_OK Hold the Line :: waves are driven by the test timer\n"
    f, w, n = CQSD.check_jass(ex_j)
    need(not f, f"STAGE_DRIVE_OK exemption must still apply: {(f, w, n)}")

    # Issue #69: level task-chain required quests require a .ttdrive.j stage drive; hero level quests do not false-FAIL
    lvl_j = (
        'function InitQuests takes nothing returns nothing\n'
        '    call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED, "Complete all levels", "Finish the task chain from Level 1 to the finale.", "icon.blp")\n'
        'endfunction\n'
    )
    f, w, n = CQSD.check_jass(lvl_j)
    need(len(f) == 1 and "quest_missing_stage_drive" in f[0], f"level task chain without drive must FAIL: {(f, w, n)}")
    drv = "function TestStageRead takes nothing returns nothing\nendfunction\nfunction TestStageDrive takes nothing returns nothing\nendfunction\n"
    f_ok, _w_ok, _n_ok = CQSD.check_jass(lvl_j, drive_text=drv)
    need(not f_ok, f"level task chain with drive must PASS: {f_ok}")
    hero_lvl_j = (
        'function InitQuests takes nothing returns nothing\n'
        '    call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED, "Train Hero", "Reach hero level 5 to prove your strength.", "icon.blp")\n'
        'endfunction\n'
    )
    f_hl, _w_hl, _n_hl = CQSD.check_jass(hero_lvl_j)
    need(not f_hl, f"hero level quest must not false-FAIL as level task chain: {f_hl}")


def test_phase_groups() -> None:
    bad_j = """
function SpawnRaidWave takes nothing returns nothing
    call CreateUnit(Player(1), 'hfoo', 0, 0, 0)
    call GroupAddUnit(gRaidGroup, GetLastCreatedUnit())
endfunction
function ResolveChoiceBranch takes nothing returns nothing
    if CountUnitsInGroup(gRaidGroup) == 0 and gRaidCount < gSpawnCap then
        call CreateUnit(Player(1), 'hrif', 0, 0, 0)
    endif
endfunction
"""
    f, w, n = CPG.check_jass(bad_j)
    need(not f and n == 1, f"phase_groups bad_j unexpected: {(f, w, n)}")
    need(any("phase_shared_raid_group" in x for x in w), f"missing shared raid group WATCH: {w}")
    need(any("phase_shared_spawn_cap" in x for x in w), f"missing shared spawn cap WATCH: {w}")

    good_j = """
function SpawnRaidWave takes nothing returns nothing
    call GroupAddUnit(gRaidGroup, GetLastCreatedUnit())
endfunction
function ResolveChoiceBranch takes nothing returns nothing
    if CountUnitsInGroup(gChoiceOwnGroup) == 0 then
        call CreateUnit(Player(1), 'hrif', 0, 0, 0)
    endif
endfunction
"""
    f_g, w_g, n_g = CPG.check_jass(good_j)
    need(not f_g and n_g == 1 and not w_g, f"phase_groups good_j unexpected: {(f_g, w_g, n_g)}")


def test_deliver_zip_fingerprint_and_required_tests() -> None:
    from mpq import write_mpq

    with tempfile.TemporaryDirectory() as td:
        mp = os.path.join(td, "Sample_Mission.w3x")
        j_src = b"function InitTrig_Main takes nothing returns nothing\n    call CreateQuest()\nendfunction\n"
        write_mpq(mp, {"war3map.j": j_src})

        need(DEL.has_map_triggers(mp), "has_map_triggers returned False for triggered mission")

        rep_miss = {"problems": [], "checks": {}}
        DEL.check_test_map_bindings(mp, rep_miss)
        need(rep_miss.get("tests_required") is True, "tests_required should be True")
        need(bool(rep_miss["problems"]), "missing test maps should FAIL by default for triggered mission")

        rep_opt = {"problems": [], "checks": {}}
        DEL.check_test_map_bindings(mp, rep_opt, no_tests="manual campaign playthrough only")
        need(not rep_opt["problems"], f"--no-tests should not FAIL: {rep_opt['problems']}")
        need(rep_opt.get("tests_opt_out_reason") == "manual campaign playthrough only", "opt-out reason missing")
        need(any("manual campaign playthrough only" in x for x in rep_opt.get("unchecked_items", [])),
             f"opt-out not recorded in unchecked_items: {rep_opt}")

        tests_dir = os.path.join(td, "Tests")
        os.makedirs(tests_dir, exist_ok=True)
        tm = os.path.join(tests_dir, "Sample_Mission_ChapterTest_MainRun.w3x")
        write_mpq(tm, {
            "war3map.j": b"function TT_Run takes nothing returns nothing\nendfunction\n",
            "war3mapImported\\vwf_test_meta.json": json.dumps({"source_sha256": "0" * 64}).encode("utf-8"),
        })
        rep_stale = {"problems": [], "checks": {}}
        DEL.check_test_map_bindings(mp, rep_stale)
        need(any("stale test map" in p for p in rep_stale["problems"]),
             f"stale fingerprint did not FAIL: {rep_stale['problems']}")

        real_hash = hashlib.sha256(open(mp, "rb").read()).hexdigest()
        write_mpq(tm, {
            "war3map.j": b"function TT_Run takes nothing returns nothing\nendfunction\n",
            "war3mapImported\\vwf_test_meta.json": json.dumps({"source_sha256": real_hash}).encode("utf-8"),
        })
        rep_ok = {"problems": [], "checks": {"trigger_test_gen": {"status": "OK"}}}
        DEL.check_test_map_bindings(mp, rep_ok)
        need(not rep_ok["problems"], f"matching fingerprint failed: {rep_ok['problems']}")
        zp, _files = DEL.package(mp, rep_ok, os.path.join(td, "out"))
        with zipfile.ZipFile(zp, "r") as z:
            names = z.namelist()
        need(any("/Tests/Sample_Mission_ChapterTest_MainRun.w3x" in n.replace("\\", "/") for n in names),
             f"delivery ZIP missing Tests/ map: {names}")
        need(bool(DEL.verify_zip(zp, {"nonexistent": 10})), "verify_zip missed missing entry")
        bad_zp = os.path.join(td, "secret.zip")
        with zipfile.ZipFile(bad_zp, "w") as z:
            z.writestr("Sample/SECRET_notes.txt", b"leak")
        need(any("SECRET" in x for x in DEL.verify_zip(bad_zp, {})), "verify_zip missed SECRET leak")


def test_detection_metric() -> None:
    """detection_metric (issue #43): detection descriptions use INVSEEN, self/ally invisibility keeps AHIDE."""
    sys.path.insert(0, os.path.join(HERE, "race_testmap"))
    import plan as RP
    names = lambda m: {k for k, v in RP.M.items() if m & v}
    for d in ("Reveals nearby invisible units.", "Detects invisible enemies within 900.", "Can see invisible units.", "True Sight."):
        got = names(RP.metrics(d, "PASSIVE"))
        need("INVSEEN" in got and "AHIDE" not in got, f"detection {d!r} -> {sorted(got)}, expected INVSEEN without AHIDE")
    for d in ("Becomes invisible.", "Hides the caster and nearby allies.", "Makes nearby allies invisible."):
        got = names(RP.metrics(d, "PASSIVE"))
        need("AHIDE" in got and "INVSEEN" not in got, f"invisibility {d!r} -> {sorted(got)}, expected AHIDE without INVSEEN")


def test_concise_pass_log() -> None:
    """concise_pass_log (issue #42): DIAG/STAGE lines are buffered per lane and written only before a non-OK RESULT."""
    rt = os.path.join(HERE, "race_testmap")
    lib = open(os.path.join(rt, "testlib.j"), encoding="utf-8").read()
    drv = open(os.path.join(rt, "driver.j"), encoding="utf-8").read()
    gen = open(os.path.join(rt, "gen_testmap.py"), encoding="utf-8").read()
    need("hashtable gDiagH" in gen and "boolean gDiagDirect" in gen, "per-lane DIAG/STAGE buffer globals missing in gen_testmap.py")
    log = lib[lib.index("function RT_Log takes"):]
    log = log[:log.index("endfunction")]
    need("RT_Detail(s)" in log and "SaveStr(gDiagH, gAct" in log and "not gDiagDirect" in log,
         "RT_Log must buffer DIAG/STAGE lines per lane (except inside RT_Diag)")
    diag = lib[lib.index("function RT_Diag takes"):]
    diag = diag[:diag.index("endfunction")]
    need("set gDiagDirect = true" in diag and "set gDiagDirect = false" in diag, "RT_Diag detail must still be written for failures")
    f1 = drv[drv.index("function RT_Finish1 takes"):]
    f1 = f1[:f1.index("endfunction")]
    need("if res != 1 then" in f1 and f1.index("call RT_BufFlush(gAct)") < f1.index('call RT_Log("RESULT "'),
         "RT_Finish1 must flush the lane buffer before a non-OK RESULT")
    fin = drv[drv.index("function RT_Finish takes"):]
    fin = fin[:fin.index("endfunction")]
    need(fin.index("call RT_BufClear(gAct)") > fin.rindex("call RT_Finish1("),
         "RT_Finish must clear the buffer only after the chained sub-results")
def test_active_never_silent_passive() -> None:
    """active_never_silent_passive (issue #50): an active ability that would be tested as PASSIVE is an error naming it,
    unless the hints set "passive_ok": true or "mode": "PASSIVE"; an explicit hint mode is never overwritten to PASSIVE;
    unmatched abilities (no object id / no base) only warn."""
    sys.path.insert(0, os.path.join(HERE, "race_testmap"))
    import plan as RP

    def anam(n: str) -> dict:
        return {"anam": {0: n}}

    A = {"X001": ("ACev", anam("Seed Song")), "X002": ("Ahea", anam("Bolt"))}
    U = {"u001": ("hfoo", {"uabi": {0: "X001,X002"}})}

    def race(kind: str = "active") -> dict:
        return {"units": [{"id": "u001", "name": "Singer", "kind": "unit", "abilities": [
            {"name": "Seed Song", "kind": kind, "desc": "Plants a seed that grows into a building."},
            {"name": "Bolt", "kind": "active", "desc": "Strikes an enemy for 50 damage."}]}]}

    def run(r: dict, hints: dict):
        RP.WARN.clear()
        RP.ERRORS.clear()
        T = RP.build(r, A, U, None, hints)
        return T, list(RP.ERRORS), list(RP.WARN)

    T, errs, warns = run(race(), {})
    need(len(errs) == 1 and "X001" in errs[0] and "Seed Song" in errs[0],
         f"active ability on passive base without hint must be one error naming it, got {errs}")
    _, errs, _ = run(race(), {"X001": {"passive_ok": True}})
    need(not errs, f"passive_ok must allow PASSIVE, got {errs}")
    _, errs, _ = run(race(), {"X001": {"mode": "PASSIVE"}})
    need(not errs, f"explicit mode PASSIVE must allow PASSIVE, got {errs}")
    T, errs, _ = run(race(), {"X001": {"mode": "WORKERSTRUCT"}})
    modes = [t["mode"] for t in T if t["label"] == "Singer - Seed Song"]
    need(not errs and modes == ["WORKERSTRUCT"], f"explicit hint mode must be kept, got {modes}, errors {errs}")
    _, errs, _ = run(race("passive"), {})
    need(not errs, f"passive ability on passive base must not error, got {errs}")
    r = race()
    r["units"][0]["abilities"].append({"name": "Stock Spell", "kind": "active", "desc": "Stock hero spell."})
    _, errs, warns = run(r, {})
    need(not any("Stock Spell" in e for e in errs) and any("Stock Spell" in w and "unmatched" in w for w in warns),
         f"unmatched active ability must only warn, got errors {errs}, warnings {warns}")
    RP.WARN.clear()
    RP.ERRORS.clear()




def test_daily_issues_52_to_67() -> None:
    import subprocess
    import struct
    import tempfile
    import importlib
    from pathlib import Path
    root = Path(ROOT)
    # Issue #52: gen_testmap warns when --hints omitted and prints PLANNED TESTS
    gt_src = (root / "tools" / "wc3" / "race_testmap" / "gen_testmap.py").read_text(encoding="utf-8")
    need("--hints not passed" in gt_src and "PLANNED TESTS" in gt_src,
         "gen_testmap.py must warn on missing --hints and print PLANNED TESTS table (issue #52)")

    # Issue #53: race_testmap preserves observer selection; trigger test allows inspection when visible
    tl_src = (root / "tools" / "wc3" / "race_testmap" / "testlib.j").read_text(encoding="utf-8")
    drv_src = (root / "tools" / "wc3" / "race_testmap" / "driver.j").read_text(encoding="utf-8")
    sel_end = tl_src.split("function RT_SelEnd", 1)[1].split("endfunction", 1)[0]
    need("SelectUnitRemoveForPlayer(u, Player(0))" in sel_end and "ClearSelectionForPlayer" not in sel_end,
         "RT_SelEnd must remove only the test unit, not wipe observer selection (issue #53)")
    rt_fin = drv_src.split("function RT_Finish takes", 1)[1].split("endfunction", 1)[0]
    need("ClearSelectionForPlayer" not in rt_fin,
         "RT_Finish must not clear observer selection (issue #53)")

    gtt_src = (root / "tools" / "wc3" / "mission_testmap" / "gen_trigger_test.py").read_text(encoding="utf-8")
    noc = gtt_src.split("function TT_NoControl", 1)[1].split("endfunction", 1)[0]
    need("if gTTSpoiler then" in noc and "EnableSelect(true, true)" in noc,
         "TT_NoControl must allow selection when visible (issue #53)")

    # Issue #55: auto-sized drive budget and explicit BUDGET EXHAUSTED message
    sys.path.insert(0, str(root / "tools" / "wc3" / "mission_testmap"))
    import gen_trigger_test as GTT
    need(GTT.estimate_drive_steps("") == 12, "empty drive keeps default 12")
    big_drive = "\n".join(f"if gTTDriveStage == {i} then" for i in range(25))
    ds = GTT.estimate_drive_steps(big_drive)
    need(ds >= 40, f"expected >= 40 drive steps for 25 stages, got {ds}")
    need("BUDGET EXHAUSTED" in gtt_src and "--drive-steps" in gtt_src,
         "gen_trigger_test.py must report BUDGET EXHAUSTED and support --drive-steps (issue #55)")

    # Issue #58: post-victory watchdog reset, elapsed hold clock, exit on victory, TT_STEPS upper bound, log repeat collapse
    vic = gtt_src.split("function TT_Victory", 1)[1].split("endfunction", 1)[0]
    need("gTTLastT = TimerGetElapsed(gTTClock)" in vic and "outro / report (after victory)" in vic,
         "TT_Victory must reset watchdog and rename phase (issue #58)")
    need("exitwhen gTTDriveStage != s0 or gTTDriveDone or t >= TT_STEPMAX or gTTVictory > 0 or gTTDefeat > 0" in gtt_src,
         "TT_StageDrive wait loop must exit on victory (issue #58)")
    need("set t = TimerGetElapsed(gTTClock) - t0" in gtt_src,
         "Hold loop must count real elapsed time (issue #58)")
    need("(_ds if A.get('drive') else 0)" in gtt_src,
         "TT_STEPS must include stage-drive budget (issue #58)")
    need("TT_LogFlushRepeat" in gtt_src and "gTTPrevLogN" in gtt_src,
         "TT_Log must collapse consecutive identical lines (issue #58)")

    # Issue #56: check_obj_base_ids selftest passes
    r56 = subprocess.run([sys.executable, str(root / "tools" / "wc3" / "check_obj_base_ids.py"), "--selftest"],
                         capture_output=True, text=True)
    need(r56.returncode == 0, f"check_obj_base_ids --selftest failed: {r56.stdout} {r56.stderr}")

    # Issue #57: check_map_loadable mixed tileset declaration check (logic via temp MPQ)
    sys.path.insert(0, str(root / "tools" / "lib" / "wc3"))
    sys.path.insert(0, str(root / "tools" / "wc3"))
    from mpq import write_mpq
    import check_map_loadable as CML
    W, H = 8, 8
    VW, VH = W + 1, H + 1
    tiles = [b"Ldrt", b"Lgrs", b"Wsnw"]
    w3e = bytearray(b"W3E!" + struct.pack("<i", 11) + b"L" + struct.pack("<ii", 1, len(tiles))) + b"".join(tiles)
    w3e += struct.pack("<i", 1) + b"CLdi" + struct.pack("<iiff", VW, VH, 0.0, 0.0)
    w3e += bytes([0, 0x20, 0, 0x20, 0, 0, 2]) * (VW * VH)
    w3i = struct.pack("<iii", 25, 1, 6059) + b"T\0A\0D\0R\0" + bytes(32 + 16) + struct.pack("<iii", W, H, 0x0041) + b"L"
    def mk_map(j_body, design_note=None, w3e_bytes=None, name="MixTest"):
        td = tempfile.mkdtemp()
        mp = os.path.join(td, "mix.w3x")
        j_src = (
            "function InitCustomPlayerSlots takes nothing returns nothing\nendfunction\n"
            "function config takes nothing returns nothing\nendfunction\n"
            f"function main takes nothing returns nothing\n{j_body}\nendfunction\n"
        )
        files = {
            "war3map.w3i": w3i,
            "war3map.w3e": w3e_bytes if w3e_bytes is not None else bytes(w3e),
            "war3map.j": j_src.encode("utf-8"),
            "war3mapMap.blp": b"BLP1" + bytes(16),
            "war3mapPreview.tga": bytes(18),
            "war3map.wts": f"STRING 1\n{{\n{name}\n}}\n".encode("utf-8"),
            "_rolled": True,
        }
        hdr = b"HM3W" + struct.pack("<i", 0) + name.encode("utf-8") + b"\0" + struct.pack("<ii", 0x0041, 1)
        hdr += bytes(512 - len(hdr))
        write_mpq(mp, files, prefix=hdr)
        if design_note is not None:
            with open(os.path.join(td, "Design_Note_mix.md"), "w", encoding="utf-8") as nf:
                nf.write(design_note)
        return mp
    # 1) Undeclared foreign tile -> FAIL
    f1, _w1 = CML.check(mk_map("    // no mix declaration"))
    need(any("foreign tilesets" in x and "Wsnw" in x for x in f1), f"undeclared foreign tile must FAIL, got {f1}")
    # 2) Declared in sibling Design_Note*.md -> allowed with WARN
    f2, w2 = CML.check(mk_map("", design_note="MIXED_TILE_OK Wsnw :: penguin enclosure snow floor\n"))
    need(not any("foreign tilesets" in x or "MIXED_TILE_OK" in x for x in f2), f"declared stock mixed tile (Design_Note) must not FAIL, got {f2}")
    need(any("custom tileset mix declared" in x and "Wsnw" in x for x in w2), f"declared mixed tile (Design_Note) should WARN, got {w2}")
    # 3) Declared inside main() body (preserved by wegen.convert) -> allowed with WARN
    f2b, w2b = CML.check(mk_map("    // MIXED_TILE_OK Wsnw :: coastal snow habitat"))
    need(not any("foreign tilesets" in x or "MIXED_TILE_OK" in x for x in f2b), f"declared stock mixed tile (in main) must not FAIL, got {f2b}")
    need(any("custom tileset mix declared" in x and "Wsnw" in x for x in w2b), f"declared mixed tile (in main) should WARN, got {w2b}")
    # 4) Invalid declared tile id that IS in the map -> FAIL when stock data present
    w3e_bad = bytearray(b"W3E!" + struct.pack("<i", 11) + b"L" + struct.pack("<ii", 1, 2)) + b"LdrtQzzz"
    w3e_bad += struct.pack("<i", 1) + b"CLdi" + struct.pack("<iiff", VW, VH, 0.0, 0.0)
    w3e_bad += bytes([0, 0x20, 0, 0x20, 0, 0, 2]) * (VW * VH)
    f4, _w4 = CML.check(mk_map("", design_note="MIXED_TILE_OK Qzzz :: invalid\n", w3e_bytes=bytes(w3e_bad), name="MixBad"))
    if any("not found in stock terrain" in x for x in f4) or os.environ.get("WC3_STOCK_DATA"):
        need(any("not found in stock terrain" in x and "Qzzz" in x for x in f4), f"invalid declared tile must FAIL when stock data present, got {f4}")
    importlib.reload(CML)

    # Issue #67: check_base_elevation warns on unexplained lowered start
    be_src = (root / "tools" / "wc3" / "check_base_elevation.py").read_text(encoding="utf-8")
    need("LOWERED-UNEXPLAINED" in be_src and "START_LOWERED_OK" in be_src,
         "check_base_elevation.py must warn on unexplained lowered start (issue #67)")


def main() -> int:
    tests = [
        test_zero_items_never_silent_pass,
        test_story_say_type_and_spec_drift,
        test_stale_wtg_wct_dropped,
        test_timer_boost_fast_forward_paused_transmission,
        test_conditional_targets_and_delayed_reaches,
        test_stock_harvest_derivation,
        test_singleton_guards,
        test_poll_latency,
        test_watchdog_summary,
        test_check_summary_crash_cases,
        test_quest_stage_drive,
        test_phase_groups,
        test_deliver_zip_fingerprint_and_required_tests,
        test_detection_metric,
        test_concise_pass_log,
        test_active_never_silent_passive,
        test_daily_issues_52_to_67,
    ]
    for fn in tests:
        fn()
    for e in ERRORS:
        print("FAIL", e)
    print(f"RESULT selftest_audit_fixes: {'FAIL' if ERRORS else 'OK'} ({len(tests)} tests, {len(ERRORS)} FAIL)")
    return 1 if ERRORS else 0


if __name__ == "__main__":
    raise SystemExit(main())
