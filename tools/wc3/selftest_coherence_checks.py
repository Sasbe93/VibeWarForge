#!/usr/bin/env python3
"""Selftest for the WC3 design-coherence checks (good, bad and exemption fixtures).

Run from the repository root:
  python3 tools/wc3/selftest_coherence_checks.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
for p in (HERE, os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'lib'), os.path.join(ROOT, 'tools', 'lib', 'wc3')):
    if p not in sys.path:
        sys.path.insert(0, p)

import check_hero_archetype as CHA
import check_ability_targets as CAT
import check_ability_script_tooltip as CAST
import check_effect_cleanup as CEC
import check_item_usefulness as CIU
import check_enemy_answers as CEA
import check_colocated as CCO
import check_main_base_resources as CMBR
import check_hero_revive as CHR
import check_named_identity as CNI
import check_gates_and_pauses as CGP
import check_nonobvious_signals as CNS

ERRORS = []


def need(cond, msg):
    if not cond:
        ERRORS.append(msg)
        print('  FAIL ' + msg)
    else:
        print('  ok   ' + msg)


# A1: Hero archetype coherence
def test_hero_archetype():
    stock_names = ({'Hpal': 'Paladin', 'Ulic': 'Lich', 'uban': 'Banshee'}, {'paladin', 'lich', 'banshee'})
    stock_bal = {'Hpal': {'Primary': 'STR'}, 'Ulic': {'Primary': 'INT'}}
    stock_weap = {'Hpal': {'rangeN1': '100', 'weapTp1': 'normal'}, 'Ulic': {'rangeN1': '600', 'weapTp1': 'missile'}}
    stock_skin = {'Hpal': {'file': 'HeroPaladin.mdx'}, 'Ulic': {'file': 'HeroLich.mdx'}}
    # Bad: custom hero named 'Banshee' (stock unit name) -> FAIL
    f, w, i, n = CHA.check_data({'H001': ('Ulic', {'unam': {0: 'Banshee'}})}, '', {}, stock_names, stock_bal, stock_weap, stock_skin, {})
    need(any('hero_name_stock' in x for x in f), 'A1a stock unit name on custom hero FAILs')
    # Unusual: INT hero with melee attack -> WARN ONLY, never FAIL!
    f, w, i, n = CHA.check_data({'H002': ('Ulic', {'unam': {0: 'Dusk Weaver'}, 'ua1r': {0: 100}, 'ua1w': {0: 'normal'}})}, '', {}, stock_names, stock_bal, stock_weap, stock_skin, {})
    need(not f and any('hero_archetype_melee' in x for x in w), 'A1b INT hero with melee attack WARNs and NEVER FAILs')
    # Justified INT melee hero -> OK (no WARN, no FAIL)
    note = 'HERO_ARCHETYPE_OK H002 :: deliberate battle-mage fighting with an enchanted blade'
    f, w, i, n = CHA.check_data({'H002': ('Ulic', {'unam': {0: 'Dusk Weaver'}, 'ua1r': {0: 100}, 'ua1w': {0: 'normal'}})}, note, {}, stock_names, stock_bal, stock_weap, stock_skin, {})
    need(not f and not w and any('justified' in x for x in i), 'A1b justified INT melee hero passes with OK')
    # Good: distinct name + ranged INT hero
    f, w, i, n = CHA.check_data({'H003': ('Ulic', {'unam': {0: 'Frost Cantor'}})}, '', {}, stock_names, stock_bal, stock_weap, stock_skin, {})
    need(not f and not w, 'A1 good ranged INT hero with distinct name passes')


# A2: Ability target flags vs tooltip
def test_ability_targets():
    stock_ab = {'Acri': {'targs1': 'ground,structure,enemy'}, 'Ahea': {'targs1': 'ground,friend,self'}}
    # Bad: inherited structure flag while tooltip says enemy unit
    f, w, _, _ = CAT.check_data({'A001': ('Acri', {'aub1': {1: 'Marks an enemy unit with a curse.'}})}, '', {}, stock_ab)
    need(any('target_structure_mismatch' in x for x in f) and any('target_flags_inherited' in x for x in w), 'A2 inherited structure flag FAILs and warns inherited')
    # Bad: ally flag while tooltip says enemy
    f, w, _, _ = CAT.check_data({'A002': ('Ahea', {'aub1': {1: 'Burns an enemy target.'}, 'atar': {1: 'ground,enemy,friend'}})}, '', {}, stock_ab)
    need(any('target_ally_mismatch' in x for x in f), 'A2 ally flag on enemy tooltip FAILs')
    # Good: explicit matching flags
    f, w, _, _ = CAT.check_data({'A003': ('Acri', {'aub1': {1: 'Marks an enemy unit with a curse.'}, 'atar': {1: 'ground,air,enemy,organic'}})}, '', {}, stock_ab)
    need(not f and not w, 'A2 explicit matching flags pass')


# A3: Script constants vs tooltip
def test_ability_script_tooltip():
    j_bad = """
function OnSpell_A001 takes nothing returns nothing
  if GetSpellAbilityId() == 'A001' then
    if CountUnitsInGroup(gSum) < 12 then
      call CreateUnit(Player(0), 'uske', 0, 0, 0)
    endif
  endif
endfunction
"""
    f, w, _, _ = CAST.check_data({'A001': ('ANcl', {'aub1': {1: 'Raises a skeleton from a fallen foe.'}})}, j_bad)
    need(any('tooltip_missing_cap' in x for x in f) and any('tooltip_permanent_summon' in x for x in f), 'A3 missing cap 12 and permanent summon both FAIL')
    f, w, _, _ = CAST.check_data({'A001': ('ANcl', {'aub1': {1: 'Raises a permanent skeleton (max 12 active).'}})}, j_bad)
    need(not f and not w, 'A3 tooltip stating max 12 and permanent passes')


# A4: Effect cleanup
def test_effect_cleanup():
    j_leak = """
function ApplyMark takes unit u returns nothing
  set gMarkFx = AddSpecialEffectTarget("Abilities\\Spells\\Other\\TalkToMe.mdx", u, "overhead")
endfunction
"""
    f, w, _, _ = CEC.check_jass(j_leak)
    need(any('effect_never_destroyed' in x for x in f), 'A4 un-destroyed effect variable FAILs')

    j_gate = """
function OnUnitDeath takes nothing returns nothing
  if GetOwningPlayer(GetKillingUnit()) == Player(0) then
    call DestroyEffect(gMarkFx)
  endif
endfunction
function InitTrig_D takes nothing returns nothing
  call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
  call TriggerAddAction(t, function OnUnitDeath)
endfunction
"""
    f, w, _, _ = CEC.check_jass(j_gate)
    need(any('effect_death_owner_filter' in x for x in f), 'A4 killer-gated DestroyEffect in death handler FAILs')

    j_good = """
function ApplyMark takes unit u returns nothing
  set gMarkFx = AddSpecialEffectTarget("fx.mdx", u, "overhead")
endfunction
function OnUnitDeath takes nothing returns nothing
  call DestroyEffect(gMarkFx)
endfunction
"""
    f, w, _, _ = CEC.check_jass(j_good)
    need(not f and not w, 'A4 unconditional DestroyEffect passes')


# A5: Item drops (useless + duplicate)
def test_item_drops():
    j_bad = """
function Setup takes nothing returns nothing
  call CreateItem('dust', 0, 0)
  call CreateItem('phea', 100, 0)
  call CreateItem('phea', 200, 0)
endfunction
"""
    bad, warn, _, _ = CIU.check_data({}, j_bad, [('hfoo', 1), ('htow', 0)])
    need(any('useless_drop' in x and 'dust' in x for x in bad), 'A5 useless dust drop without invis enemies FAILs')
    need(any('duplicate_drop' in x and 'phea' in x for x in bad), 'A5 duplicate drop phea FAILs')
    bad2, warn2, _, _ = CIU.check_data({}, j_bad, [('Obla', 1), ('htow', 0)], notes_text='DROP_REPEAT_OK phea :: healing potions placed at two separate camp chests')
    need(not bad2 and any('duplicate_drop' in x for x in warn2), 'A5 dust with invis enemy + justified repeat passes with WARN')


# A6: Enemy classes vs player answers
def test_enemy_answers():
    sbal = {'nhar': {'def': '0', 'defType': 'medium', 'manaN': '0'}, 'hfoo': {'def': '2', 'defType': 'large', 'manaN': '0'}, 'hrif': {'def': '0', 'defType': 'medium', 'manaN': '0'}}
    sweap = {'hfoo': {'targs1': 'ground,structure', 'atkType1': 'normal'}, 'hrif': {'targs1': 'ground,air', 'atkType1': 'pierce'}, 'nhar': {'targs1': 'ground,air', 'atkType1': 'pierce'}}
    sdat = {'nhar': {'movetp': 'fly'}, 'hfoo': {'movetp': 'foot'}, 'hrif': {'movetp': 'foot'}}
    # Bad: harpy air enemy vs only footmen (no anti-air)
    f, w, _, _ = CEA.check_data([('hfoo', 0), ('nhar', 1)], '', {}, '', sbal, sweap, sdat, {})
    need(any('no_anti_air' in x for x in f), 'A6 air enemy without anti-air FAILs')
    # Good: rifleman available
    f, w, _, _ = CEA.check_data([('hfoo', 0), ('hrif', 0), ('nhar', 1)], '', {}, '', sbal, sweap, sdat, {})
    need(not f, 'A6 air enemy with anti-air rifleman passes')


# A7: Co-located placements
def test_colocated():
    units_bad = [
        {'id': 'ngol', 'x': 100.0, 'y': 200.0, 'o': 15, 'src': 'doo'},
        {'id': 'ugol', 'x': 102.0, 'y': 200.0, 'o': 0, 'src': 'doo'},
    ]
    f, w, _, _ = CCO.check_data(units_bad, {}, '', '', {}, {})
    need(any('colocated_resource' in x for x in f), 'A7 overlapping Gold Mine and Haunted Mine FAILs')
    units_good = [
        {'id': 'ngol', 'x': 100.0, 'y': 200.0, 'o': 15, 'src': 'doo'},
        {'id': 'ugol', 'x': 2600.0, 'y': 200.0, 'o': 0, 'src': 'doo'},
    ]
    f, w, _, _ = CCO.check_data(units_good, {}, '', '', {}, {})
    need(not f and not w, 'A7 separated resource buildings pass')


# A8: Defeat on hero death while altar exists
def test_altar_hero_defeat():
    j_defeat = """
function OnHeroDeath takes nothing returns nothing
  if IsUnitType(GetTriggerUnit(), UNIT_TYPE_HERO) then
    call CustomDefeatBJ(Player(0), "Hero fell.")
  endif
endfunction
"""
    f, w, i = CHR.check_hero_defeat_with_altar(j_defeat, ['halt'], {'halt', 'Hpal'}, '')
    need(any('altar_with_hero_defeat' in x for x in f), 'A8 hero-death defeat with altar FAILs')
    f, w, i = CHR.check_hero_defeat_with_altar(j_defeat, ['halt'], {'halt', 'Hpal'}, 'HERO_DEFEAT_ALTAR_OK: the mission fails because the captain carries the only key')
    need(not f and any('justified' in x for x in i), 'A8 justified altar with hero defeat passes')


# A9: Named/renamed targets without identity
def test_named_identity():
    snames = {'hkni': 'Knight', 'hgtw': 'Guard Tower'}
    j_quest = """
function VictoryCheck takes nothing returns nothing
  if GetUnitTypeId(u) == 'n001' then
    call CustomVictoryBJ(Player(0), true, true)
  endif
endfunction
"""
    f, w, _, _ = CNI.check_data({'n001': ('hkni', { 'unam': {0: 'Gate Captain'} })}, j_quest, '', {}, snames, {})
    need(any('quest_target_stock_clone' in x for x in f), 'A9 quest target stock clone FAILs')
    f, w, _, _ = CNI.check_data({'n002': ('hgtw', { 'unam': {0: 'Outpost Watch Tower'} })}, '', '', {}, snames, {})
    need(not f and any('renamed_unit_stock_clone' in x for x in w), 'A9 ordinary renamed tower stock clone WARNs')
    f, w, _, _ = CNI.check_data({'n001': ('hkni', { 'unam': {0: 'Gate Captain'}, 'uhpm': {0: 1500} })}, j_quest, '', {}, snames, {})
    need(not f and not w, 'A9 quest target with custom HP passes')


# A10: Unexplained invulnerable gates & dead pauses
def test_gates_and_pauses():
    j_bad = """
function LockGate takes nothing returns nothing
  call SetUnitInvulnerable(gKeep, true)
endfunction
function FinishObjectives takes nothing returns nothing
  call QuestSetCompleted(gQ1, true)
  call TimerStart(gT, 75.0, false, function StartRaid)
endfunction
"""
    f, w, _, _ = CGP.check_data(j_bad, {}, '')
    need(any('invuln_unexplained' in x for x in f), 'A10 unexplained invulnerable gate FAILs')
    need(any('dead_pause_after_objectives' in x for x in f), 'A10 75 s dead pause after quest completion FAILs')
    j_good = """
function LockGate takes nothing returns nothing
  call SetUnitInvulnerable(gKeep, true)
  call StorySay("Shields hold until all relays fall.")
endfunction
function FinishObjectives takes nothing returns nothing
  call QuestSetCompleted(gQ1, true)
  call CreateTimerDialogBJ(gT, "Counterattack in")
  call TimerStart(gT, 75.0, false, function StartRaid)
endfunction
"""
    f, w, _, _ = CGP.check_data(j_good, {}, '')
    need(not f and not w, 'A10 explained gate and signalled timer pass')


# A11: Non-obvious interaction signalling
def test_nonobvious_signals():
    j_bad = """
function RescueDwellTick takes nothing returns nothing
  if IsUnitInRange(gHero, gCage, 250.0) then
    set gRescueProgress = gRescueProgress + 1
  endif
endfunction
"""
    f, w, _, _ = CNS.check_jass(j_bad, '')
    need(not f and any('nonobvious_unsignalled' in x for x in w), 'A11 unsignalled zone-stay rescue WARNs')
    f, w, _, _ = CNS.check_jass(j_bad, 'staying in the zone rescues the captives')
    need(any('nonobvious_unsignalled' in x for x in f), 'A11 unsignalled zone-stay rescue mentioned in Design Note FAILs')
    j_good = """
function RescueDwellTick takes nothing returns nothing
  if IsUnitInRange(gHero, gCage, 250.0) then
    set gRescueProgress = gRescueProgress + 1
    call AddSpecialEffect("fx.mdx", 0, 0)
  endif
endfunction
"""
    f, w, _, _ = CNS.check_jass(j_good, 'staying in the zone rescues the captives')
    need(not f and not w, 'A11 signalled zone-stay rescue passes')


def test_main_base_resources():
    base_units = [
        dict(id='sloc', x=0, y=0, o=0, src='doo'),
        dict(id='ngol', x=600, y=0, o=15, src='doo'),
        dict(id='ugol', x=-600, y=0, o=0, src='doo'),
    ]
    w, _, n = CMBR.check_data(base_units, {}, '', '')
    need(bool(w) and n == 2, 'main_base_resources: 2 gold mines (ngol + Haunted ugol) in main base -> WARN')

    good_below = [
        dict(id='sloc', x=0, y=0, o=0, src='doo'),
        dict(id='ngol', x=600, y=0, o=15, src='doo'),
        dict(id='ngol', x=3200, y=0, o=15, src='doo'),
    ]
    w2, _, n2 = CMBR.check_data(good_below, {}, '', '')
    need(not w2 and n2 == 1, 'main_base_resources: 1 mine in main base + far expansion -> OK')

    w3, _, n3 = CMBR.check_data(
        base_units, {}, '',
        'MAIN_BASE_RESOURCES: twin mines sustain a double-front holdout mission'
    )
    need(not w3 and n3 == 2, 'main_base_resources: 2 mines with MAIN_BASE_RESOURCES justification -> OK')


def main():
    test_hero_archetype()
    test_ability_targets()
    test_ability_script_tooltip()
    test_effect_cleanup()
    test_item_drops()
    test_enemy_answers()
    test_colocated()
    test_main_base_resources()
    test_altar_hero_defeat()
    test_named_identity()
    test_gates_and_pauses()
    test_nonobvious_signals()
    status = 'FAIL' if ERRORS else 'OK'
    print(f'RESULT selftest_coherence_checks: {status} ({len(ERRORS)} FAIL)')
    return 1 if ERRORS else 0


if __name__ == '__main__':
    sys.exit(main())
