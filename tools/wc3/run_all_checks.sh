#!/bin/bash
# run every WC3 delivery check on one map; prints one line per check and a final RESULT summary.
# Exit code: 0 = 0 FAIL, 1 = at least one FAIL, 2 = a check crashed. A map is deliverable only with exit 0
# (tools/deliver.py enforces that). The full output of every check is kept in $VWF_CHECK_LOG (default: a temp folder).
[ -f "$1" ] || { echo "usage: bash tools/wc3/run_all_checks.sh MAP.w3x"; exit 2; }
M=$(readlink -f "$1"); D=$(dirname "$M"); T=tools/wc3
cd "$(dirname "$0")/../.."  # repository root
NCRASH=0
LOG=${VWF_CHECK_LOG:-$(mktemp -d -t vwf_checks.XXXXXX)}; mkdir -p "$LOG"; rm -f "$LOG"/*.out "$LOG"/*.rc
STOCK=${WC3_STOCK_DATA:-external/wc3data/warpack-stock-data-0.0.1/data}
[ -f "$STOCK/units/unitskin.txt" ] || echo "== MISSING DEPENDENCY: stock SLK data ($STOCK, see external/README.md); many checks will CRASH. Install it first."
keep() { printf '%s\n' "$2" > "$LOG/$1.out"; [ -n "${3:-}" ] && printf '%s\n' "$3" > "$LOG/$1.rc"; }   # keep(name, full output, rc)
run_step() {
  local name="$1"; shift
  local out rc sum
  out=$(timeout 300 "$@" 2>&1); rc=$?
  if [ $rc -eq 124 ] || [ $rc -eq 137 ]; then
    out="TIMEOUT: $name exceeded 300s (rc=$rc)"${out:+$'\n'"$out"}
    sum="CRASH: timeout after 300s (rc=$rc)"
    NCRASH=$((NCRASH+1))
  else
    sum=$(echo "$out" | grep -iE 'FAIL|WARN|WATCH|RESULT|PASS' | head -6 | tr '\n' ' ' | cut -c1-400)
    if [ $rc -ne 0 ] && echo "$out" | grep -q 'Traceback'; then
      sum="CRASH: $(echo "$out" | grep -E 'Error|Exception' | tail -1 | cut -c1-300)"
      NCRASH=$((NCRASH+1))
    elif [ $rc -eq 127 ]; then
      out="MISSING: $name exited 127"${out:+$'\n'"$out"}
      sum="CRASH: missing script (rc=127)"
      NCRASH=$((NCRASH+1))
    elif [ -z "$(echo "$out" | tr -d '[:space:]')" ]; then
      out="CRASH: $name produced empty output (rc=$rc)"
      sum="$out"
      NCRASH=$((NCRASH+1))
    elif [ $rc -ne 0 ] && [ -z "$sum" ]; then
      sum="CRASH: rc=$rc with no FAIL/WARN output: $(echo "$out" | tail -2 | tr '\n' ' ' | cut -c1-300)"
      NCRASH=$((NCRASH+1))
    fi
  fi
  keep "$name" "$out" "$rc"
  echo "-- $name rc=$rc :: $sum"
}
for c in check_map_design_wc3 check_bridge_axis check_w3x check_jass_calls check_map_loadable check_base_elevation cam_sightline check_icons check_doodad_purpose check_announce check_quest_reveal check_summon_food check_ability_balance check_ability_visuals check_hero_level check_cages check_mentions check_quarters check_shops check_end_dialogs check_boundary check_doodad_pathing check_creep_distance check_gold_mines check_doodad_facing check_spawn_cap check_path_guidance check_phases check_phase_groups check_playstyle_section check_cutscene_isolation check_cutscene_combat check_cutscene_dynamics check_staged_death_sound check_tooltip_mission_terms check_ability_tooltip_truth check_dialog_fade check_ability_novelty check_attack_type check_objective_guard check_phase_wait check_water_shape check_minimap_static check_item_usefulness check_difficulty check_defeat_condition check_preview check_mechanic_reasoning check_custom_race_inheritance check_defeat_visibility check_timer_sleep check_announced_events check_hero_kit check_autocast check_cutscene_selection check_busy_lock check_characters check_showcase check_button_layout check_unit_tooltips check_model_voice check_dead_speaker check_voiced_dialogue check_voice_delivery check_quest_text_length check_camera_pans check_ability_gates check_countdown_visible check_mission_story check_learn_icons check_tech_reachability check_hero_glow check_unit_voice check_hero_glow_voice check_camp_facing check_start_brightness check_toggle_buttonpos check_unique_models check_ability_visual_spec check_ability_purpose_fit doodad_terrain_fit tile_patch_shape camp_props_fit friendly_fire_orders solid_doodad_pathing scene_purpose check_scene_layouts scripted_reason difficulty_curve survival_quest_text race_fairness rescue_order ability_mission_use escort_orders captive_puzzle design_review check_name_fit check_sidequest_challenge check_unintended_routes check_escape_route_interceptable check_scorescreen_icons check_campaign_ai check_worker_return check_model_scale check_decor_lookalike organic_ability_use ability_uses_per_obstacle check_worker_anims check_death_anims path_width_variety drop_economy check_hero_revive difficulty_hp_scaling event_variety check_campaign_reference check_campaign_shallow check_start_screen check_start_workers check_invulnerable_units check_quest_messages check_quest_markers check_hero_training item_uniqueness check_cutscene_workers check_terrain_tiles check_doodad_lines check_trapped_units check_signal_sites check_building_defeat check_towers_behind_walls check_spawn_origin check_raid_orders check_ai_creeps check_enemy_roster check_test_player_invulnerable check_workers_idle_in_intro check_doodad_cluster_repeat check_item_unguarded_loose check_start_food check_player_color_unique check_required_objective_reason check_reward_reason check_objective_paths check_objective_shortcuts check_enemy_base_pressure check_tech_restriction check_ability_softlock check_objective_semantics check_opening_review check_check_gaming check_voice_audio check_singleton_guards check_poll_latency check_quest_stage_drive check_hero_archetype check_ability_targets check_channel_orders check_ability_script_tooltip check_effect_cleanup check_enemy_answers check_colocated check_main_base_resources check_named_identity check_gates_and_pauses check_nonobvious_signals check_game_form check_mp_quest_log check_funmap_layout check_hero_skill_points check_summon_tooltip_unit check_obj_base_ids; do
  if [ ! -f "$T/$c.py" ]; then
    keep "$c" "MISSING: check script $T/$c.py not found" 127
    NCRASH=$((NCRASH+1))
    echo "-- $c rc=127 :: CRASH: missing check script $T/$c.py"
    continue
  fi
  run_step "$c" python3 "$T/$c.py" "$M"
done
run_step trigger_test_gen python3 "$T/mission_testmap/gen_trigger_test.py" "$M" --check
case "$(basename "$M")" in *ChapterTest*|*TriggerTest*) run_step test_map_name python3 "$T/check_test_map_name.py" "$M";; esac
run_step resume_timer python3 "$T/check_resume_timer.py" "$M"
run_step quest_completion python3 "$T/check_quest_completion.py" "$M"
run_step mission_feedback_rules python3 "$T/check_mission_feedback_rules.py" "$M"
case "$(basename "$M")" in *ChapterTest*|*TriggerTest*|*Test*) run_step stall_watchdog python3 "$T/check_stall_watchdog.py" "$M";; esac
case "$(basename "$M")" in *ChapterTest*|*TriggerTest*|*Test*) run_step test_results python3 "$T/check_test_results.py" "$M";; esac
RACE=""; for r in "$D"/race_*.json; do [ -f "$r" ] && RACE="$RACE --race $r"; done
out=$(timeout 300 python3 data/wc3/tech/check_tech_wc3.py "$M" $RACE 2>&1); rc=$?; keep check_tech_wc3 "$out" "$rc"; echo "-- check_tech_wc3 rc=$rc :: $(echo "$out"|grep RESULT)"
out=$(timeout 300 python3 "$T/check_campaign_items.py" "$D" 2>&1); rc=$?; keep campaign_items "$out" "$rc"; echo "$out" | tail -2 | sed 's/^/-- campaign_items: /'
out=$(timeout 300 python3 "$T/check_campaign_shallow.py" "$D" 2>&1); rc=$?; keep campaign_shallow_half "$out" "$rc"; echo "$out" | tail -2 | sed 's/^/-- campaign_shallow_half: /'
out=$(timeout 300 python3 "$T/check_tech_progression.py" "$D" 2>&1); rc=$?; keep tech_progression "$out" "$rc"; echo "$out" | tail -2 | sed 's/^/-- tech_progression: /'
for W in "$D"/*.w3n; do [ -f "$W" ] && { out=$(timeout 300 python3 "$T/check_campaign_button_unlock.py" "$W" 2>&1); rc=$?; keep "campaign_button_unlock_$(basename "$W" .w3n)" "$out" "$rc"; echo "$out" | tail -1 | sed 's/^/-- campaign_button_unlock: /'; }; done
[ $NCRASH -gt 0 ] && echo "== $NCRASH check(s) CRASHED (see CRASH lines above)"
echo "== full outputs: $LOG"
EXTRA_ARGS=""; [ "${VWF_EMIT_REPORTS:-0}" = "1" ] && EXTRA_ARGS="--emit-reports"; [ -n "${VWF_REPORT_INBOX:-}" ] && EXTRA_ARGS="$EXTRA_ARGS --report-inbox $VWF_REPORT_INBOX"
python3 tools/lib/check_summary.py "$LOG" $EXTRA_ARGS; rc=$?
[ $NCRASH -gt 0 ] && exit 2
exit $rc
