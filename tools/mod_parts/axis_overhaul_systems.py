"""Dreimaechtepakt v2.0 systems: Game Rules, Factory AI Limiter, GER Polycracy UI/DM, ITA/JAP/Tripartite Mechanics."""

from __future__ import annotations

from pathlib import Path

from .consolidated_map_data import VANILLA_LOCKED_TEMPLATES

MICROSTATE_PASSIVE_TAGS = ["NEP", "BHU", "OMA", "YEM", "LIB", "HAI", "DOM"]

HUMAN_UNLOCK_TEMPLATES = [
    "SS-Verfügungstruppe",
    "Waffen-SS Division",
    "NKVD Pogranichnaya Diviziya",
    "Leichte-Brigade",
    "Truppe Irregolari a Cavallo",
    "Banda Indigena Irregolare",
    "Camicie Nere",
    "Banda Irregolare Eritrea",
    "Banda Irregolare Somala",
    "Banda Irregolare Libica",
    "Kantō-gun Hohei Shidan",
    "Dai-Nippon Teikoku Rikugun Hohei Shidan",
    "Ashigaru Levy",
    "Kokumin Giyū Sentōtai",
    "Waffen-SS Panzerverband",
    "SA-Sturm-Korps",
    "Camicie Nere Scelte",
    "Azad Hind Fauj",
]


def write_axis_game_rules(mod_dir: Path) -> None:
    """Create common/game_rules/zz_axis_game_rules.txt."""
    out = mod_dir / "common" / "game_rules" / "zz_axis_game_rules.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    content = """AXIS_RULE_AI_DIV_CAP = {
\tname = "AXIS_RULE_AI_DIV_CAP_NAME"
\tgroup = "RULE_GROUP_AXIS_OVERHAUL"
\ticon = "GFX_decision_generic_operation"

\tdefault = {
\t\tname = "FACTORY_DYNAMIC"
\t\ttext = "AXIS_RULE_AI_DIV_CAP_DYNAMIC"
\t\tdesc = "AXIS_RULE_AI_DIV_CAP_DYNAMIC_DESC"
\t}
\toption = {
\t\tname = "STRICT_PERF"
\t\ttext = "AXIS_RULE_AI_DIV_CAP_STRICT"
\t\tdesc = "AXIS_RULE_AI_DIV_CAP_STRICT_DESC"
\t}
\toption = {
\t\tname = "VANILLA_UNLIMITED"
\t\ttext = "AXIS_RULE_AI_DIV_CAP_VANILLA"
\t\tdesc = "AXIS_RULE_AI_DIV_CAP_VANILLA_DESC"
\t}
}

AXIS_RULE_WORLD_MAP = {
\tname = "AXIS_RULE_WORLD_MAP_NAME"
\tgroup = "RULE_GROUP_AXIS_OVERHAUL"
\ticon = "GFX_decision_generic_operation"

\tdefault = {
\t\tname = "HISTORICAL_MICRO_PASSIVE"
\t\ttext = "AXIS_RULE_WORLD_MAP_HIST"
\t\tdesc = "AXIS_RULE_WORLD_MAP_HIST_DESC"
\t}
\toption = {
\t\tname = "CONSOLIDATED_CLEAN_MAP"
\t\ttext = "AXIS_RULE_WORLD_MAP_CLEAN"
\t\tdesc = "AXIS_RULE_WORLD_MAP_CLEAN_DESC"
\t}
\toption = {
\t\tname = "FULL_VANILLA_MAP"
\t\ttext = "AXIS_RULE_WORLD_MAP_FULL"
\t\tdesc = "AXIS_RULE_WORLD_MAP_FULL_DESC"
\t}
}

AXIS_RULE_USA_DIPLOMACY = {
\tname = "AXIS_RULE_USA_DIPLOMACY_NAME"
\tgroup = "RULE_GROUP_AXIS_OVERHAUL"
\ticon = "GFX_decision_generic_operation"

\tdefault = {
\t\tname = "HISTORICAL_USA"
\t\ttext = "AXIS_RULE_USA_HIST"
\t\tdesc = "AXIS_RULE_USA_HIST_DESC"
\t}
\toption = {
\t\tname = "ISOLATED_USA"
\t\ttext = "AXIS_RULE_USA_ISOLATED"
\t\tdesc = "AXIS_RULE_USA_ISOLATED_DESC"
\t}
}

AXIS_RULE_EASTER_EGGS = {
\tname = "AXIS_RULE_EASTER_EGGS_NAME"
\tgroup = "RULE_GROUP_AXIS_OVERHAUL"
\ticon = "GFX_decision_generic_operation"

\tdefault = {
\t\tname = "HISTORICAL_ONLY"
\t\ttext = "AXIS_RULE_EASTER_OFF"
\t\tdesc = "AXIS_RULE_EASTER_OFF_DESC"
\t}
\toption = {
\t\tname = "ENABLED"
\t\ttext = "AXIS_RULE_EASTER_ON"
\t\tdesc = "AXIS_RULE_EASTER_ON_DESC"
\t}
}

COP_RULE_STANDALONE_DIPLO = {
\tname = "COP_RULE_STANDALONE_DIPLO_NAME"
\tgroup = "RULE_GROUP_AXIS_OVERHAUL"
\ticon = "GFX_decision_generic_operation"

\tdefault = {
\t\tname = "ENABLED"
\t\ttext = "COP_RULE_STANDALONE_ON"
\t\tdesc = "COP_RULE_STANDALONE_ON_DESC"
\t}
\toption = {
\t\tname = "BRIDGE_ONLY"
\t\ttext = "COP_RULE_STANDALONE_BRIDGE"
\t\tdesc = "COP_RULE_STANDALONE_BRIDGE_DESC"
\t}
}
"""
    out.write_text(content, encoding="utf-8")


def write_axis_div_limiter(mod_dir: Path, army_unit_ids: list[str]) -> None:
    """Write human template unlocker, factory-based dynamic AI division limiter, and AI strategies."""
    all_unlock_templates = list(dict.fromkeys([*HUMAN_UNLOCK_TEMPLATES, *VANILLA_LOCKED_TEMPLATES]))
    unlock_blocks = "\n".join(
        f'\tif = {{\n'
        f'\t\tlimit = {{ has_template = "{tpl}" }}\n'
        f'\t\tset_division_template_lock = {{ division_template = "{tpl}" is_locked = no }}\n'
        f'\t}}'
        for tpl in all_unlock_templates
    )
    micro_checks = "\n\t\t\t\t".join(f"original_tag = {t}" for t in MICROSTATE_PASSIVE_TAGS)

    eff_out = mod_dir / "common" / "scripted_effects" / "zz_axis_div_limiter.txt"
    eff_out.parent.mkdir(parents=True, exist_ok=True)
    eff_out.write_text(
        f"""axis_unlock_human_templates = {{
\tcountry_lock_all_division_template = no
{unlock_blocks}
}}

axis_update_country_div_cap = {{
\tif = {{
\t\tlimit = {{ is_ai = no }}
\t\tclr_country_flag = axis_ai_at_div_cap
\t\taxis_unlock_human_templates = yes
\t}}
\telse = {{
\t\tif = {{
\t\t\tlimit = {{
\t\t\t\thas_global_flag = axis_cap_vanilla_unlimited
\t\t\t}}
\t\t\tclr_country_flag = axis_ai_at_div_cap
\t\t\tcountry_lock_all_division_template = no
\t\t}}
\t\telse_if = {{
\t\t\tlimit = {{
\t\t\t\thas_war = no
\t\t\t\tNOT = {{ has_global_flag = axis_map_full_vanilla }}
\t\t\t\tOR = {{
\t\t\t\t\t{micro_checks}
\t\t\t\t}}
\t\t\t}}
\t\t\tif = {{
\t\t\t\tlimit = {{ NOT = {{ has_idea = pve_disabled_country_spirit }} }}
\t\t\t\tadd_ideas = pve_disabled_country_spirit
\t\t\t}}
\t\t\tif = {{
\t\t\t\tlimit = {{ NOT = {{ has_focus_tree = pve_disabled_focus }} }}
\t\t\t\tload_focus_tree = {{ tree = pve_disabled_focus keep_completed = no }}
\t\t\t}}
\t\t\tdelete_unit = {{ disband = yes }}
\t\t\tset_country_flag = axis_ai_at_div_cap
\t\t\tcountry_lock_all_division_template = yes
\t\t\tset_variable = {{ axis_max_divs = 0 }}
\t\t}}
\t\telse = {{
\t\t\tif = {{
\t\t\t\tlimit = {{ has_idea = pve_disabled_country_spirit NOT = {{ has_country_flag = axis_clean_map_disabled_flag }} }}
\t\t\t\tremove_ideas = pve_disabled_country_spirit
\t\t\t}}
\t\t\tif = {{
\t\t\t\tlimit = {{ has_focus_tree = pve_disabled_focus NOT = {{ has_country_flag = axis_clean_map_disabled_flag }} }}
\t\t\t\tload_focus_tree = {{ tree = generic_focus keep_completed = no }}
\t\t\t}}
\t\t\tset_temp_variable = {{ cap = num_of_factories }}
\t\t\tif = {{
\t\t\t\tlimit = {{ is_major = yes }}
\t\t\t\tif = {{
\t\t\t\t\tlimit = {{ has_war = yes }}
\t\t\t\t\tmultiply_temp_variable = {{ cap = 1.65 }}
\t\t\t\t\tadd_to_temp_variable = {{ cap = 30 }}
\t\t\t\t}}
\t\t\t\telse = {{
\t\t\t\t\tmultiply_temp_variable = {{ cap = 1.15 }}
\t\t\t\t\tadd_to_temp_variable = {{ cap = 16 }}
\t\t\t\t}}
\t\t\t}}
\t\t\telse = {{
\t\t\t\tif = {{
\t\t\t\t\tlimit = {{ has_war = yes }}
\t\t\t\t\tmultiply_temp_variable = {{ cap = 1.25 }}
\t\t\t\t\tadd_to_temp_variable = {{ cap = 6 }}
\t\t\t\t\tclamp_temp_variable = {{ var = cap min = 6 max = 72 }}
\t\t\t\t}}
\t\t\t\telse = {{
\t\t\t\t\tmultiply_temp_variable = {{ cap = 0.85 }}
\t\t\t\t\tadd_to_temp_variable = {{ cap = 4 }}
\t\t\t\t\tclamp_temp_variable = {{ var = cap min = 4 max = 36 }}
\t\t\t\t}}
\t\t\t}}
\t\t\tif = {{
\t\t\t\tlimit = {{ has_global_flag = axis_cap_strict_perf }}
\t\t\t\tmultiply_temp_variable = {{ cap = 0.70 }}
\t\t\t}}
\t\t\tclamp_temp_variable = {{ var = cap min = 4 max = 450 }}
\t\t\tset_variable = {{ axis_max_divs = cap }}
\t\t\tif = {{
\t\t\t\tlimit = {{ check_variable = {{ num_divisions < axis_max_divs }} }}
\t\t\t\tclr_country_flag = axis_ai_at_div_cap
\t\t\t\tcountry_lock_all_division_template = no
\t\t\t}}
\t\t\telse = {{
\t\t\t\tset_country_flag = axis_ai_at_div_cap
\t\t\t\tcountry_lock_all_division_template = yes
\t\t\t}}
\t\t}}
\t}}
}}
""",
        encoding="utf-8",
    )

    cap_strategies = "\n".join(
        f"\tai_strategy = {{\n\t\ttype = build_army\n\t\tid = {uid}\n\t\tvalue = -9999\n\t}}"
        for uid in army_unit_ids
    )
    ai_out = mod_dir / "common" / "ai_strategy" / "zz_pve_disabled_ai.txt"
    ai_out.parent.mkdir(parents=True, exist_ok=True)
    ai_out.write_text(
        f"""axis_dynamic_div_cap_stop_building = {{
\tallowed = {{
\t\talways = yes
\t}}

\tenable = {{
\t\tis_ai = yes
\t\thas_country_flag = axis_ai_at_div_cap
\t}}

\tabort_when_not_enabled = yes

{cap_strategies}
\tai_strategy = {{
\t\ttype = garrison
\t\tvalue = -9999
\t}}
}}

pve_usa_no_allies_ai = {{
\tallowed = {{
\t\toriginal_tag = USA
\t}}

\tenable = {{
\t\tis_ai = yes
\t\thas_global_flag = axis_usa_isolated
\t}}

\tabort_when_not_enabled = yes

\tai_strategy = {{
\t\ttype = alliance
\t\tid = "ENG"
\t\tvalue = -9999
\t}}
}}

pve_eng_no_usa_ally_ai = {{
\tallowed = {{
\t\toriginal_tag = ENG
\t}}

\tenable = {{
\t\tUSA = {{ is_ai = yes }}
\t\thas_global_flag = axis_usa_isolated
\t}}

\tabort_when_not_enabled = yes

\tai_strategy = {{
\t\ttype = alliance
\t\tid = "USA"
\t\tvalue = -9999
\t}}
}}
""",
        encoding="utf-8",
    )


def _write_polycracy_gui(mod_dir: Path) -> None:
    sg_dir = mod_dir / "common" / "scripted_guis"
    sg_dir.mkdir(parents=True, exist_ok=True)
    (sg_dir / "zz_axis_scripted_gui.txt").write_text(
        """scripted_gui = {
\tger_polycracy_decision_ui = {
\t\tcontext_type = decision_category
\t\twindow_name = "ger_polycracy_decision_ui_window"
\t}
}
""",
        encoding="utf-8",
    )

    ui_dir = mod_dir / "interface"
    ui_dir.mkdir(parents=True, exist_ok=True)
    factions = [
        ("weh", "GFX_ger_fac_wehrmacht", "GER_POLY_WEH_NAME", "GER_POLY_WEH_TT", "GER_POLY_WEH_INF", "GER_POLY_WEH_LOY", 36),
        ("ss", "GFX_ger_fac_ss", "GER_POLY_SS_NAME", "GER_POLY_SS_TT", "GER_POLY_SS_INF", "GER_POLY_SS_LOY", 80),
        ("nsdap", "GFX_ger_fac_nsdap", "GER_POLY_NSDAP_NAME", "GER_POLY_NSDAP_TT", "GER_POLY_NSDAP_INF", "GER_POLY_NSDAP_LOY", 124),
        ("sa", "GFX_ger_fac_sa", "GER_POLY_SA_NAME", "GER_POLY_SA_TT", "GER_POLY_SA_INF", "GER_POLY_SA_LOY", 168),
        ("speer", "GFX_ger_fac_speer", "GER_POLY_SPEER_NAME", "GER_POLY_SPEER_TT", "GER_POLY_SPEER_INF", "GER_POLY_SPEER_LOY", 212),
    ]
    rows: list[str] = []
    for key, sprite, name_loc, tt_loc, inf_loc, loy_loc, y in factions:
        rows.append(
            f'\t\ticonType = {{\n'
            f'\t\t\tname = "ger_{key}_icon"\n'
            f'\t\t\tspriteType = "{sprite}"\n'
            f'\t\t\tposition = {{ x = 10 y = {y} }}\n'
            f'\t\t}}\n'
            f'\t\tinstantTextBoxType = {{\n'
            f'\t\t\tname = "ger_{key}_name_text"\n'
            f'\t\t\tposition = {{ x = 56 y = {y + 10} }}\n'
            f'\t\t\tfont = "hoi_18mbs"\n'
            f'\t\t\ttext = "{name_loc}"\n'
            f'\t\t\tformat = left\n'
            f'\t\t\tmaxWidth = 185\n'
            f'\t\t\tmaxHeight = 24\n'
            f'\t\t}}\n'
            f'\t\tinstantTextBoxType = {{\n'
            f'\t\t\tname = "ger_{key}_tooltip_fake"\n'
            f'\t\t\tposition = {{ x = 10 y = {y} }}\n'
            f'\t\t\tfont = "hoi_18mbs"\n'
            f'\t\t\tmaxWidth = 235\n'
            f'\t\t\tmaxHeight = 38\n'
            f'\t\t\tpdx_tooltip = {tt_loc}\n'
            f'\t\t}}\n'
            f'\t\tinstantTextBoxType = {{\n'
            f'\t\t\tname = "ger_{key}_inf_text"\n'
            f'\t\t\tposition = {{ x = 245 y = {y + 10} }}\n'
            f'\t\t\tfont = "hoi_18mbs"\n'
            f'\t\t\ttext = "{inf_loc}"\n'
            f'\t\t\tformat = center\n'
            f'\t\t\tmaxWidth = 110\n'
            f'\t\t\tmaxHeight = 24\n'
            f'\t\t}}\n'
            f'\t\tinstantTextBoxType = {{\n'
            f'\t\t\tname = "ger_{key}_loy_text"\n'
            f'\t\t\tposition = {{ x = 365 y = {y + 10} }}\n'
            f'\t\t\tfont = "hoi_18mbs"\n'
            f'\t\t\ttext = "{loy_loc}"\n'
            f'\t\t\tformat = center\n'
            f'\t\t\tmaxWidth = 130\n'
            f'\t\t\tmaxHeight = 24\n'
            f'\t\t}}'
        )

    gui_txt = (
        "guiTypes = {\n"
        '\tcontainerWindowType = {\n'
        '\t\tname = "ger_polycracy_decision_ui_window"\n'
        '\t\tposition = { x = 0 y = 0 }\n'
        '\t\tsize = { width = 100% height = 260 }\n\n'
        '\t\tinstantTextBoxType = {\n'
        '\t\t\tname = "ger_poly_inst_header"\n'
        '\t\t\tposition = { x = 56 y = 4 }\n'
        '\t\t\tfont = "hoi_18mbs"\n'
        '\t\t\ttext = "GER_POLY_HEADER_INST"\n'
        '\t\t\tformat = left\n'
        '\t\t\tmaxWidth = 180\n'
        '\t\t\tmaxHeight = 24\n'
        '\t\t}\n'
        '\t\tinstantTextBoxType = {\n'
        '\t\t\tname = "ger_poly_inf_header"\n'
        '\t\t\tposition = { x = 245 y = 4 }\n'
        '\t\t\tfont = "hoi_18mbs"\n'
        '\t\t\ttext = "GER_POLY_HEADER_INF"\n'
        '\t\t\tformat = center\n'
        '\t\t\tmaxWidth = 110\n'
        '\t\t\tmaxHeight = 24\n'
        '\t\t}\n'
        '\t\tinstantTextBoxType = {\n'
        '\t\t\tname = "ger_poly_loy_header"\n'
        '\t\t\tposition = { x = 365 y = 4 }\n'
        '\t\t\tfont = "hoi_18mbs"\n'
        '\t\t\ttext = "GER_POLY_HEADER_LOY"\n'
        '\t\t\tformat = center\n'
        '\t\t\tmaxWidth = 130\n'
        '\t\t\tmaxHeight = 24\n'
        '\t\t}\n'
        + "\n".join(rows)
        + "\n\t}\n}\n"
    )
    (ui_dir / "zz_axis_polycracy.gui").write_text(gui_txt, encoding="utf-8")

    sl_dir = mod_dir / "common" / "scripted_localisation"
    sl_dir.mkdir(parents=True, exist_ok=True)
    sl_blocks: list[str] = []
    for func_name, var_name in (
        ("GetGerWehLoyalty", "ger_weh_loy"),
        ("GetGerSsLoyalty", "ger_ss_loy"),
        ("GetGerNsdapLoyalty", "ger_nsdap_loy"),
        ("GetGerSaLoyalty", "ger_sa_loy"),
        ("GetGerSpeerLoyalty", "ger_speer_loy"),
    ):
        sl_blocks.append(
            f"defined_text = {{\n"
            f"\tname = {func_name}\n"
            f"\ttext = {{\n"
            f"\t\ttrigger = {{ GER = {{ check_variable = {{ {var_name} > 69 }} }} }}\n"
            f"\t\tlocalization_key = AXIS_LOY_LOYAL\n"
            f"\t}}\n"
            f"\ttext = {{\n"
            f"\t\ttrigger = {{ GER = {{ check_variable = {{ {var_name} > 39 }} }} }}\n"
            f"\t\tlocalization_key = AXIS_LOY_NEUTRAL\n"
            f"\t}}\n"
            f"\ttext = {{\n"
            f"\t\tlocalization_key = AXIS_LOY_DISLOYAL\n"
            f"\t}}\n"
            f"}}\n"
        )
    (sl_dir / "zz_axis_scripted_loc.txt").write_text("\n".join(sl_blocks), encoding="utf-8")


def write_axis_overhaul_mechanics(mod_dir: Path) -> None:
    """Write Dynamic Modifiers, Scripted Effects, GUI, Ideas, Decisions, and Events for GER/ITA/JAP."""
    _write_polycracy_gui(mod_dir)

    # 1. Dynamic Modifiers
    dm_dir = mod_dir / "common" / "dynamic_modifiers"
    dm_dir.mkdir(parents=True, exist_ok=True)
    (dm_dir / "zz_axis_dynamic_modifiers.txt").write_text(
        """GER_polycratic_regime_dm = {
\ticon = GFX_ger_fac_nsdap
\tenable = { has_government = fascism }
\tarmy_org_factor = ger_weh_org_bonus
\tplanning_speed = ger_weh_plan_bonus
\tresistance_target = ger_ss_res_bonus
\tcompliance_gain = ger_ss_comp_bonus
\tspecial_forces_attack_factor = ger_ss_sf_bonus
\tpolitical_power_gain = ger_nsdap_pp_bonus
\twar_support_factor = ger_nsdap_ws_bonus
\tconsumer_goods_factor = ger_nsdap_cg_penalty
\tconscription = ger_sa_conscript_bonus
\ttraining_time_factor = ger_sa_train_bonus
\tindustrial_capacity_factory = ger_speer_ic_bonus
\tproduction_factory_max_efficiency_factor = ger_speer_cap_bonus
\tproduction_speed_buildings_factor = ger_speer_build_bonus
}

ITA_regia_riforma_dm = {
\ticon = GFX_idea_ITA_regio_esercito_1
\tenable = { original_tag = ITA }
\tarmy_org_factor = ita_rf_org
\tarmy_attack_factor = ita_rf_attack
\torg_loss_when_moving = ita_rf_orgloss
\tbreakthrough_factor = ita_rf_breakthrough
\tindustrial_capacity_dockyard = ita_rf_dock
\tnaval_night_attack = ita_rf_nav_night
\trefit_ic_cost = ita_rf_refit
}

JAP_gozen_kaigi_dm = {
\ticon = GFX_idea_jap_interservice_rivalry_balanced
\tenable = { original_tag = JAP }
\tnavy_max_range_factor = jap_gk_range
\tinvasion_preparation = jap_gk_inv_prep
\tsortie_efficiency = jap_gk_sortie
\tnavy_fuel_consumption_factor = jap_gk_nav_fuel
\tbreakthrough_factor = jap_gk_breakthrough
\twinter_attrition_factor = jap_gk_winter
\tland_reinforce_rate = jap_gk_reinforce
\tindustrial_capacity_factory = jap_gk_ic
\tindustrial_capacity_dockyard = jap_gk_dock
\tfuel_gain_factor_from_states = jap_gk_fuel_gain
\tproduction_speed_buildings_factor = jap_gk_build
}
""",
        encoding="utf-8",
    )

    # 2. Scripted Effects (Polycracy math, Init helpers, Gozen Kaigi doctrines)
    se_dir = mod_dir / "common" / "scripted_effects"
    se_dir.mkdir(parents=True, exist_ok=True)
    (se_dir / "zz_axis_overhaul_effects.txt").write_text(
        """ger_recalc_polycracy_modifiers = {
\tclamp_variable = { var = ger_weh_inf min = 5 max = 80 }
\tclamp_variable = { var = ger_ss_inf min = 5 max = 80 }
\tclamp_variable = { var = ger_nsdap_inf min = 5 max = 80 }
\tclamp_variable = { var = ger_sa_inf min = 5 max = 80 }
\tclamp_variable = { var = ger_speer_inf min = 5 max = 80 }

\tclamp_variable = { var = ger_weh_loy min = 0 max = 100 }
\tclamp_variable = { var = ger_ss_loy min = 0 max = 100 }
\tclamp_variable = { var = ger_nsdap_loy min = 0 max = 100 }
\tclamp_variable = { var = ger_sa_loy min = 0 max = 100 }
\tclamp_variable = { var = ger_speer_loy min = 0 max = 100 }

\t# Normalize influence shares to sum ~100
\tset_temp_variable = { sum_inf = ger_weh_inf }
\tadd_to_temp_variable = { sum_inf = ger_ss_inf }
\tadd_to_temp_variable = { sum_inf = ger_nsdap_inf }
\tadd_to_temp_variable = { sum_inf = ger_sa_inf }
\tadd_to_temp_variable = { sum_inf = ger_speer_inf }
\tif = {
\t\tlimit = { check_variable = { sum_inf > 0 } }
\t\tmultiply_variable = { ger_weh_inf = 100 }
\t\tdivide_variable = { ger_weh_inf = sum_inf }
\t\tmultiply_variable = { ger_ss_inf = 100 }
\t\tdivide_variable = { ger_ss_inf = sum_inf }
\t\tmultiply_variable = { ger_nsdap_inf = 100 }
\t\tdivide_variable = { ger_nsdap_inf = sum_inf }
\t\tmultiply_variable = { ger_sa_inf = 100 }
\t\tdivide_variable = { ger_sa_inf = sum_inf }
\t\tmultiply_variable = { ger_speer_inf = 100 }
\t\tdivide_variable = { ger_speer_inf = sum_inf }
\t}

\t# Wehrmacht
\tset_variable = { ger_weh_org_bonus = ger_weh_inf }
\tmultiply_variable = { ger_weh_org_bonus = 0.002 }
\tset_variable = { ger_weh_plan_bonus = ger_weh_inf }
\tmultiply_variable = { ger_weh_plan_bonus = 0.0025 }
\tif = {
\t\tlimit = { check_variable = { ger_weh_loy < 35 } }
\t\tadd_to_variable = { ger_weh_org_bonus = -0.10 }
\t}

\t# SS & RSHA
\tset_variable = { ger_ss_res_bonus = ger_ss_inf }
\tmultiply_variable = { ger_ss_res_bonus = -0.0025 }
\tset_variable = { ger_ss_comp_bonus = ger_ss_inf }
\tmultiply_variable = { ger_ss_comp_bonus = 0.0005 }
\tset_variable = { ger_ss_sf_bonus = ger_ss_inf }
\tmultiply_variable = { ger_ss_sf_bonus = 0.002 }

\t# NSDAP & Gauleiter
\tset_variable = { ger_nsdap_pp_bonus = ger_nsdap_inf }
\tmultiply_variable = { ger_nsdap_pp_bonus = 0.0025 }
\tset_variable = { ger_nsdap_ws_bonus = ger_nsdap_inf }
\tmultiply_variable = { ger_nsdap_ws_bonus = 0.002 }
\tif = {
\t\tlimit = { check_variable = { ger_nsdap_inf > 45 } }
\t\tset_variable = { ger_nsdap_cg_penalty = 0.05 }
\t}
\telse = {
\t\tset_variable = { ger_nsdap_cg_penalty = 0 }
\t}

\t# SA
\tset_variable = { ger_sa_conscript_bonus = ger_sa_inf }
\tmultiply_variable = { ger_sa_conscript_bonus = 0.0003 }
\tset_variable = { ger_sa_train_bonus = ger_sa_inf }
\tmultiply_variable = { ger_sa_train_bonus = -0.0025 }

\t# Speer / Armaments
\tset_variable = { ger_speer_ic_bonus = ger_speer_inf }
\tmultiply_variable = { ger_speer_ic_bonus = 0.0025 }
\tset_variable = { ger_speer_cap_bonus = ger_speer_inf }
\tmultiply_variable = { ger_speer_cap_bonus = 0.0015 }
\tset_variable = { ger_speer_build_bonus = ger_speer_inf }
\tmultiply_variable = { ger_speer_build_bonus = 0.002 }
}

ger_init_polycracy = {
\tset_variable = { ger_weh_inf = 35 }
\tset_variable = { ger_ss_inf = 15 }
\tset_variable = { ger_nsdap_inf = 25 }
\tset_variable = { ger_sa_inf = 10 }
\tset_variable = { ger_speer_inf = 15 }
\tset_variable = { ger_weh_loy = 70 }
\tset_variable = { ger_ss_loy = 85 }
\tset_variable = { ger_nsdap_loy = 80 }
\tset_variable = { ger_sa_loy = 55 }
\tset_variable = { ger_speer_loy = 75 }
\tif = {
\t\tlimit = { NOT = { has_dynamic_modifier = { modifier = GER_polycratic_regime_dm } } }
\t\tadd_dynamic_modifier = { modifier = GER_polycratic_regime_dm }
\t}
\tger_recalc_polycracy_modifiers = yes
}

ita_init_regia_riforma = {
\tset_variable = { ita_rf_org = 0 }
\tset_variable = { ita_rf_attack = 0 }
\tset_variable = { ita_rf_orgloss = 0 }
\tset_variable = { ita_rf_breakthrough = 0 }
\tset_variable = { ita_rf_dock = 0 }
\tset_variable = { ita_rf_nav_night = 0 }
\tset_variable = { ita_rf_refit = 0 }
\tif = {
\t\tlimit = { NOT = { has_dynamic_modifier = { modifier = ITA_regia_riforma_dm } } }
\t\tadd_dynamic_modifier = { modifier = ITA_regia_riforma_dm }
\t}
}

jap_reset_gozen_vars = {
\tset_variable = { jap_gk_range = 0 }
\tset_variable = { jap_gk_inv_prep = 0 }
\tset_variable = { jap_gk_sortie = 0 }
\tset_variable = { jap_gk_nav_fuel = 0 }
\tset_variable = { jap_gk_breakthrough = 0 }
\tset_variable = { jap_gk_winter = 0 }
\tset_variable = { jap_gk_reinforce = 0 }
\tset_variable = { jap_gk_ic = 0 }
\tset_variable = { jap_gk_dock = 0 }
\tset_variable = { jap_gk_fuel_gain = 0 }
\tset_variable = { jap_gk_build = 0 }
}

jap_init_gozen_kaigi = {
\tjap_reset_gozen_vars = yes
\tif = {
\t\tlimit = { NOT = { has_dynamic_modifier = { modifier = JAP_gozen_kaigi_dm } } }
\t\tadd_dynamic_modifier = { modifier = JAP_gozen_kaigi_dm }
\t}
}

jap_set_gozen_nanshin = {
\tjap_reset_gozen_vars = yes
\tset_variable = { jap_gk_range = 0.15 }
\tset_variable = { jap_gk_inv_prep = -0.20 }
\tset_variable = { jap_gk_sortie = 0.12 }
\tset_variable = { jap_gk_nav_fuel = -0.12 }
}

jap_set_gozen_hokushin = {
\tjap_reset_gozen_vars = yes
\tset_variable = { jap_gk_breakthrough = 0.10 }
\tset_variable = { jap_gk_winter = -0.30 }
\tset_variable = { jap_gk_reinforce = 0.08 }
\tset_variable = { jap_gk_ic = 0.05 }
}

jap_set_gozen_zaibatsu = {
\tjap_reset_gozen_vars = yes
\tset_variable = { jap_gk_ic = 0.12 }
\tset_variable = { jap_gk_dock = 0.12 }
\tset_variable = { jap_gk_fuel_gain = 0.20 }
\tset_variable = { jap_gk_build = 0.10 }
}
""",
        encoding="utf-8",
    )

    # 3. Ideas
    idea_dir = mod_dir / "common" / "ideas"
    idea_dir.mkdir(parents=True, exist_ok=True)
    (idea_dir / "zz_axis_overhaul_ideas.txt").write_text(
        """ideas = {
\tcountry = {
\t\tITA_decima_mas_triumph = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_navy_bonus
\t\t\tmodifier = {
\t\t\t\tnaval_invasion_capacity = 10
\t\t\t\tnaval_torpedo_hit_chance_factor = 0.12
\t\t\t\tnaval_strike_attack_factor = 0.10
\t\t\t}
\t\t}

\t\tENG_harbor_sabotaged_by_mas = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_coastal_defense_ships
\t\t\tmodifier = {
\t\t\t\tnaval_defense_factor = -0.15
\t\t\t\trepair_speed_factor = -0.15
\t\t\t}
\t\t}

\t\tJAP_azad_hind_offensive = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_manpower_bonus
\t\t\tmodifier = {
\t\t\t\theat_attrition_factor = -0.15
\t\t\t}
\t\t\ttargeted_modifier = {
\t\t\t\ttag = ENG
\t\t\t\tattack_bonus_against = 0.10
\t\t\t}
\t\t\ttargeted_modifier = {
\t\t\t\ttag = RAJ
\t\t\t\tattack_bonus_against = 0.15
\t\t\t}
\t\t}

\t\tGER_yanagi_rubber_shipments = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_production_bonus
\t\t\tmodifier = {
\t\t\t\tlocal_resources_factor = 0.10
\t\t\t\tnaval_torpedo_hit_chance_factor = 0.08
\t\t\t}
\t\t}

\t\tJAP_yanagi_german_blueprints = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = german_advisors
\t\t\tmodifier = {
\t\t\t\tproduction_factory_efficiency_gain_factor = 0.12
\t\t\t\tresearch_speed_factor = 0.06
\t\t\t}
\t\t}

\t\tAXIS_steel_pact_staff_idea = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = german_advisors
\t\t\tmodifier = {
\t\t\t\tproduction_factory_max_efficiency_factor = 0.08
\t\t\t\tplanning_speed = 0.10
\t\t\t\texperience_gain_army = 0.08
\t\t\t}
\t\t}

\t\tAXIS_triumphant_new_order = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = triumphant_will
\t\t\tmodifier = {
\t\t\t\tstability_factor = 0.10
\t\t\t\tpolitical_power_gain = 0.15
\t\t\t\tcompliance_gain = 0.02
\t\t\t}
\t\t}
\t}
}
""",
        encoding="utf-8",
    )

    # 4. Decision Categories
    cat_dir = mod_dir / "common" / "decisions" / "categories"
    cat_dir.mkdir(parents=True, exist_ok=True)
    (cat_dir / "zz_axis_overhaul_cat.txt").write_text(
        """GER_polycracy_category = {
\ticon = power_struggle
\tpicture = GFX_dec_cat_ger_polycracy
\tpriority = 220
\tscripted_gui = ger_polycracy_decision_ui

\tallowed = {
\t\toriginal_tag = GER
\t}

\tvisible = {
\t\thas_government = fascism
\t\tis_subject = no
\t}
}

JAP_axis_gozen_kaigi_category = {
\ticon = generic_formable_nations
\tpicture = GFX_dec_cat_tripartite_council
\tpriority = 195

\tallowed = {
\t\toriginal_tag = JAP
\t}

\tvisible = {
\t\tis_subject = no
\t}
}

AXIS_tripartite_council_category = {
\ticon = military_operation
\tpicture = GFX_dec_cat_tripartite_council
\tpriority = 185

\tallowed = {
\t\tOR = {
\t\t\toriginal_tag = GER
\t\t\toriginal_tag = ITA
\t\t\toriginal_tag = JAP
\t\t}
\t}

\tvisible = {
\t\tOR = {
\t\t\thas_government = fascism
\t\t\thas_government = neutrality
\t\t}
\t}
}
""",
        encoding="utf-8",
    )

    # 5. Decisions (GER Polycracy, GER Geopolitics, ITA Imperium, JAP Gozen Kaigi, Shared Tripartite)
    dec_dir = mod_dir / "common" / "decisions"
    dec_dir.mkdir(parents=True, exist_ok=True)
    (dec_dir / "zz_axis_overhaul_decisions.txt").write_text(
        """GER_polycracy_category = {

\tGER_poly_empower_generalstab = {
\t\ticon = GFX_ger_fac_wehrmacht
\t\tcost = 40
\t\tdays_re_enable = 90

\t\tcomplete_effect = {
\t\t\tadd_to_variable = { ger_weh_inf = 10 }
\t\t\tadd_to_variable = { ger_ss_inf = -5 }
\t\t\tadd_to_variable = { ger_sa_inf = -5 }
\t\t\tadd_to_variable = { ger_weh_loy = 8 }
\t\t\tadd_to_variable = { ger_ss_loy = -5 }
\t\t\tarmy_experience = 25
\t\t\tger_recalc_polycracy_modifiers = yes
\t\t}

\t\tai_will_do = { factor = 15 }
\t}

\tGER_poly_expand_waffen_ss = {
\t\ticon = GFX_ger_fac_ss
\t\tcost = 50
\t\tdays_re_enable = 120

\t\tavailable = {
\t\t\thas_manpower > 15000
\t\t\t64 = { is_controlled_by = ROOT }
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_to_variable = { ger_ss_inf = 10 }
\t\t\tadd_to_variable = { ger_weh_inf = -5 }
\t\t\tadd_to_variable = { ger_nsdap_inf = -5 }
\t\t\tadd_to_variable = { ger_ss_loy = 5 }
\t\t\tadd_to_variable = { ger_weh_loy = -8 }
\t\t\tif = {
\t\t\t\tlimit = { NOT = { has_template = "Waffen-SS Panzerverband" } }
\t\t\t\tdivision_template = {
\t\t\t\t\tname = "Waffen-SS Panzerverband"
\t\t\t\t\tdivision_names_group = GER_Arm_01
\t\t\t\t\tpriority = 2
\t\t\t\t\tregiments = {
\t\t\t\t\t\tmedium_armor = { x = 0 y = 0 }
\t\t\t\t\t\tmedium_armor = { x = 0 y = 1 }
\t\t\t\t\t\tmedium_armor = { x = 0 y = 2 }
\t\t\t\t\t\tmedium_armor = { x = 0 y = 3 }
\t\t\t\t\t\tmotorized = { x = 1 y = 0 }
\t\t\t\t\t\tmotorized = { x = 1 y = 1 }
\t\t\t\t\t\tmotorized = { x = 1 y = 2 }
\t\t\t\t\t\tmotorized = { x = 1 y = 3 }
\t\t\t\t\t\tmot_artillery_brigade = { x = 2 y = 0 }
\t\t\t\t\t}
\t\t\t\t\tsupport = {
\t\t\t\t\t\tengineer = { x = 0 y = 0 }
\t\t\t\t\t\tlogistics_company = { x = 0 y = 1 }
\t\t\t\t\t\tanti_air = { x = 0 y = 2 }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\t64 = {
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"Waffen-SS Panzerverband\\" start_experience_factor = 0.70"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t}
\t\t\tger_recalc_polycracy_modifiers = yes
\t\t}

\t\tai_will_do = { factor = 12 }
\t}

\tGER_poly_rsha_foreign_legions = {
\t\ticon = GFX_ger_fac_ss
\t\tcost = 50
\t\tdays_re_enable = 180

\t\tavailable = {
\t\t\tOR = {
\t\t\t\thas_war_with = SOV
\t\t\t\thas_war_with = ENG
\t\t\t}
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_manpower = 60000
\t\t\tadd_war_support = 0.03
\t\t\tadd_to_variable = { ger_ss_inf = 6 }
\t\t\tadd_to_variable = { ger_weh_inf = -3 }
\t\t\tadd_to_variable = { ger_speer_inf = -3 }
\t\t\tger_recalc_polycracy_modifiers = yes
\t\t}

\t\tai_will_do = { factor = 20 }
\t}

\tGER_poly_bormann_gauleiter_decree = {
\t\ticon = GFX_ger_fac_nsdap
\t\tcost = 35
\t\tdays_re_enable = 90

\t\tcomplete_effect = {
\t\t\tadd_stability = 0.05
\t\t\tadd_war_support = 0.05
\t\t\tadd_to_variable = { ger_nsdap_inf = 10 }
\t\t\tadd_to_variable = { ger_speer_inf = -5 }
\t\t\tadd_to_variable = { ger_weh_inf = -5 }
\t\t\tadd_to_variable = { ger_nsdap_loy = 8 }
\t\t\tadd_to_variable = { ger_speer_loy = -4 }
\t\t\tger_recalc_polycracy_modifiers = yes
\t\t}

\t\tai_will_do = { factor = 8 }
\t}

\tGER_poly_sa_wehrertuechtigung = {
\t\ticon = GFX_ger_fac_sa
\t\tcost = 45
\t\tdays_re_enable = 120

\t\tavailable = {
\t\t\t64 = { is_controlled_by = ROOT }
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_to_variable = { ger_sa_inf = 12 }
\t\t\tadd_to_variable = { ger_ss_inf = -6 }
\t\t\tadd_to_variable = { ger_weh_inf = -6 }
\t\t\tadd_to_variable = { ger_sa_loy = 10 }
\t\t\tadd_to_variable = { ger_ss_loy = -5 }
\t\t\tadd_to_variable = { ger_weh_loy = -5 }
\t\t\tif = {
\t\t\t\tlimit = { NOT = { has_country_flag = ger_sa_feldherrnhalle_formed } }
\t\t\t\tset_country_flag = ger_sa_feldherrnhalle_formed
\t\t\t\tdivision_template = {
\t\t\t\t\tname = "SA-Sturm-Korps"
\t\t\t\t\tdivision_names_group = GER_Inf_01
\t\t\t\t\tpriority = 2
\t\t\t\t\tregiments = {
\t\t\t\t\t\tmotorized = { x = 0 y = 0 }
\t\t\t\t\t\tmotorized = { x = 0 y = 1 }
\t\t\t\t\t\tmotorized = { x = 0 y = 2 }
\t\t\t\t\t\tmotorized = { x = 1 y = 0 }
\t\t\t\t\t\tmotorized = { x = 1 y = 1 }
\t\t\t\t\t\tmotorized = { x = 1 y = 2 }
\t\t\t\t\t\tmot_artillery_brigade = { x = 2 y = 0 }
\t\t\t\t\t\tmot_artillery_brigade = { x = 2 y = 1 }
\t\t\t\t\t}
\t\t\t\t\tsupport = {
\t\t\t\t\t\tengineer = { x = 0 y = 0 }
\t\t\t\t\t\tanti_air = { x = 0 y = 1 }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t64 = {
\t\t\t\t\tcreate_unit = {
\t\t\t\t\t\tdivision = "division_template = \\"SA-Sturm-Korps\\" start_experience_factor = 0.65"
\t\t\t\t\t\towner = ROOT
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\tger_recalc_polycracy_modifiers = yes
\t\t}

\t\tai_will_do = { factor = 4 }
\t}

\tGER_poly_sa_second_revolution = {
\t\ticon = GFX_ger_fac_sa
\t\tfire_only_once = yes
\t\tcost = 100

\t\tvisible = {
\t\t\tcheck_variable = { ger_sa_inf > 24 }
\t\t}

\t\tavailable = {
\t\t\tcheck_variable = { ger_sa_inf > 44 }
\t\t\thas_template = "SA-Sturm-Korps"
\t\t\t64 = { is_controlled_by = ROOT }
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_stability = -0.05
\t\t\tadd_war_support = 0.10
\t\t\tadd_to_variable = { ger_sa_inf = 15 }
\t\t\tadd_to_variable = { ger_ss_inf = -10 }
\t\t\tadd_to_variable = { ger_weh_inf = -5 }
\t\t\tadd_to_variable = { ger_sa_loy = 25 }
\t\t\t64 = {
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"SA-Sturm-Korps\\" start_experience_factor = 0.75"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"SA-Sturm-Korps\\" start_experience_factor = 0.75"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t}
\t\t\tger_recalc_polycracy_modifiers = yes
\t\t}

\t\tai_will_do = { factor = 0 }
\t}

\tGER_poly_speer_ruestungswunder = {
\t\ticon = GFX_ger_fac_speer
\t\tcost = 60
\t\tdays_re_enable = 120

\t\tcomplete_effect = {
\t\t\tadd_to_variable = { ger_speer_inf = 12 }
\t\t\tadd_to_variable = { ger_nsdap_inf = -6 }
\t\t\tadd_to_variable = { ger_sa_inf = -6 }
\t\t\tadd_to_variable = { ger_speer_loy = 10 }
\t\t\tadd_to_variable = { ger_nsdap_loy = -6 }
\t\t\tger_recalc_polycracy_modifiers = yes
\t\t\tcountry_event = { id = axis_overhaul.2 hours = 0 }
\t\t}

\t\tai_will_do = { factor = 25 }
\t}

\tGER_poly_fuehrer_arbitration = {
\t\ticon = GFX_ger_fac_nsdap
\t\tcost = 50
\t\tdays_re_enable = 150

\t\tcomplete_effect = {
\t\t\tcountry_event = { id = axis_overhaul.1 hours = 0 }
\t\t}

\t\tai_will_do = { factor = 10 }
\t}
}

GER_pve_reichsordnung_cat = {

\tGER_axis_establish_ordensstaat_burgund = {
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 75

\t\tvisible = {
\t\t\thas_government = fascism
\t\t\tOR = {
\t\t\t\tcheck_variable = { ger_ss_inf > 19 }
\t\t\t\thas_completed_focus = GER_form_the_reichskommissariats
\t\t\t}
\t\t}

\t\tavailable = {
\t\t\tis_subject = no
\t\t\tOCC = { exists = no }
\t\t\t18 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t27 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t20 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t785 = { is_controlled_by_ROOT_or_subject = yes }
\t\t}

\t\thighlight_states = {
\t\t\thighlight_state_targets = { state = 18 state = 20 state = 27 state = 785 }
\t\t}

\t\tcomplete_effect = {
\t\t\tset_country_flag = GER_axis_burgund_created
\t\t\tevery_state = {
\t\t\t\tlimit = {
\t\t\t\t\tOR = { state = 18 state = 20 state = 27 state = 785 }
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t}
\t\t\t\tadd_core_of = OCC
\t\t\t\ttransfer_state_to = OCC
\t\t\t\tset_compliance = 65
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { 845 = { is_controlled_by_ROOT_or_subject = yes owner = { NOT = { original_tag = FRA } } } }
\t\t\t\t845 = { add_core_of = OCC transfer_state_to = OCC }
\t\t\t}
\t\t\tset_autonomy = { target = OCC autonomy_state = autonomy_integrated_puppet }
\t\t\tOCC = {
\t\t\t\tset_cosmetic_tag = OCC_SS_ORDENSSTAAT_BURGUND
\t\t\t\tset_politics = { ruling_party = fascism elections_allowed = no }
\t\t\t\tset_popularities = { fascism = 100 }
\t\t\t\tcreate_country_leader = {
\t\t\t\t\tname = "Theodor Eicke"
\t\t\t\t\tpicture = GFX_portrait_GER_heinrich_himmler
\t\t\t\t\texpire = "1965.1.1"
\t\t\t\t\tideology = nazism
\t\t\t\t\ttraits = { GER_reichskommissar_trait }
\t\t\t\t}
\t\t\t\tinherit_technology = GER
\t\t\t\tadd_manpower = 45000
\t\t\t\tadd_offsite_building = { type = arms_factory level = 3 }
\t\t\t\tadd_offsite_building = { type = industrial_complex level = 2 }
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { is_faction_leader = yes OCC = { NOT = { is_in_faction_with = ROOT } } }
\t\t\t\tadd_to_faction = OCC
\t\t\t}
\t\t\tcountry_event = { id = axis_overhaul.3 hours = 0 }
\t\t}

\t\tai_will_do = { factor = 0 }
\t}

\tGER_axis_british_isles_settlement = {
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 75

\t\tvisible = {
\t\t\tOR = {
\t\t\t\t126 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t\tENG = { has_capitulated = yes }
\t\t\t}
\t\t}

\t\tavailable = {
\t\t\t126 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t125 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t127 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\tOR = {
\t\t\t\t126 = { is_owned_by = ROOT }
\t\t\t\tENG = { has_capitulated = yes }
\t\t\t\tENG = { exists = no }
\t\t\t}
\t\t}

\t\thighlight_states = {
\t\t\thighlight_state_targets = { state = 126 state = 125 state = 127 }
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_political_power = 100
\t\t\tadd_stability = 0.05
\t\t\t58 = {
\t\t\t\tif = {
\t\t\t\t\tlimit = { is_owned_and_controlled_by = ROOT }
\t\t\t\t\tadd_extra_state_shared_building_slots = 2
\t\t\t\t\tadd_building_construction = { type = dockyard level = 2 instant_build = yes }
\t\t\t\t}
\t\t\t}
\t\t\t126 = { set_compliance = 75 set_resistance = 0 }
\t\t\t125 = { set_compliance = 75 set_resistance = 0 }
\t\t\t127 = { set_compliance = 75 set_resistance = 0 }
\t\t}

\t\tai_will_do = { factor = 25 }
\t}

\tGER_axis_middle_east_oil_pact = {
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 60

\t\tvisible = {
\t\t\tOR = {
\t\t\t\tIRQ = { exists = yes NOT = { has_war_with = ROOT } }
\t\t\t\tPER = { exists = yes NOT = { has_war_with = ROOT } }
\t\t\t}
\t\t}

\t\tavailable = {
\t\t\tOR = {
\t\t\t\t453 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t\t447 = { controller = { is_in_faction_with = ROOT } }
\t\t\t\t229 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t}
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_fuel = 100000
\t\t\t676 = {
\t\t\t\tadd_resource = { type = oil amount = 18 }
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { IRQ = { exists = yes is_subject = no NOT = { has_war_with = ROOT } } }
\t\t\t\tIRQ = {
\t\t\t\t\tset_rule = { can_join_factions = yes }
\t\t\t\t\tgive_resource_rights = { receiver = ROOT state = 676 resources = { oil } }
\t\t\t\t}
\t\t\t\tif = {
\t\t\t\t\tlimit = { is_faction_leader = yes IRQ = { is_in_faction = no } }
\t\t\t\t\tadd_to_faction = IRQ
\t\t\t\t}
\t\t\t}
\t\t}

\t\tai_will_do = { factor = 20 }
\t}
}

ITA_pve_imperium_cat = {

\tITA_axis_reform_binary_divisions = {
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 50

\t\tavailable = {
\t\t\thas_army_experience > 34
\t\t}

\t\tcomplete_effect = {
\t\t\tarmy_experience = -35
\t\t\tadd_to_variable = { ita_rf_org = 0.10 }
\t\t\tadd_to_variable = { ita_rf_attack = 0.08 }
\t\t\tadd_to_variable = { ita_rf_orgloss = -0.10 }
\t\t}

\t\tai_will_do = { factor = 40 }
\t}

\tITA_axis_mvsn_assault_legions = {
\t\ticon = generic_military
\t\tfire_only_once = yes
\t\tcost = 50

\t\tavailable = {
\t\t\t2 = { is_controlled_by = ROOT }
\t\t\thas_manpower > 20000
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_war_support = 0.05
\t\t\tadd_to_variable = { ita_rf_breakthrough = 0.06 }
\t\t\tdivision_template = {
\t\t\t\tname = "Camicie Nere Scelte"
\t\t\t\tdivision_names_group = ITA_INF_01
\t\t\t\tpriority = 2
\t\t\t\tregiments = {
\t\t\t\t\tinfantry = { x = 0 y = 0 }
\t\t\t\t\tinfantry = { x = 0 y = 1 }
\t\t\t\t\tinfantry = { x = 0 y = 2 }
\t\t\t\t\tinfantry = { x = 1 y = 0 }
\t\t\t\t\tinfantry = { x = 1 y = 1 }
\t\t\t\t\tinfantry = { x = 1 y = 2 }
\t\t\t\t\tinfantry = { x = 2 y = 0 }
\t\t\t\t\tinfantry = { x = 2 y = 1 }
\t\t\t\t\tinfantry = { x = 2 y = 2 }
\t\t\t\t\tartillery_brigade = { x = 3 y = 0 }
\t\t\t\t}
\t\t\t\tsupport = {
\t\t\t\t\tengineer = { x = 0 y = 0 }
\t\t\t\t\tanti_air = { x = 0 y = 1 }
\t\t\t\t\tartillery = { x = 0 y = 2 }
\t\t\t\t}
\t\t\t}
\t\t\t2 = {
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"Camicie Nere Scelte\\" start_experience_factor = 0.65"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"Camicie Nere Scelte\\" start_experience_factor = 0.65"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t}
\t\t}

\t\tai_will_do = { factor = 30 }
\t}

\tITA_axis_modernize_regia_marina = {
\t\ticon = generic_naval
\t\tfire_only_once = yes
\t\tcost = 50

\t\tavailable = {
\t\t\thas_navy_experience > 24
\t\t\t115 = { is_owned_and_controlled_by = ROOT }
\t\t}

\t\tcomplete_effect = {
\t\t\tnavy_experience = -25
\t\t\tadd_to_variable = { ita_rf_dock = 0.15 }
\t\t\tadd_to_variable = { ita_rf_nav_night = 0.10 }
\t\t\tadd_to_variable = { ita_rf_refit = -0.10 }
\t\t\t115 = {
\t\t\t\tadd_extra_state_shared_building_slots = 2
\t\t\t\tadd_building_construction = { type = dockyard level = 2 instant_build = yes }
\t\t\t}
\t\t}

\t\tai_will_do = { factor = 30 }
\t}

\tITA_axis_decima_mas_raid = {
\t\ticon = generic_naval
\t\tcost = 40
\t\tdays_re_enable = 180

\t\tvisible = {
\t\t\thas_war_with = ENG
\t\t}

\t\tavailable = {
\t\t\thas_war_with = ENG
\t\t}

\t\tcomplete_effect = {
\t\t\tnavy_experience = 40
\t\t\tadd_timed_idea = { idea = ITA_decima_mas_triumph days = 180 }
\t\t\tENG = {
\t\t\t\tadd_timed_idea = { idea = ENG_harbor_sabotaged_by_mas days = 120 }
\t\t\t}
\t\t\tcountry_event = { id = axis_overhaul.4 hours = 0 }
\t\t}

\t\tai_will_do = { factor = 25 }
\t}

\tITA_axis_viceroyalty_of_egypt = {
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 60

\t\tvisible = {
\t\t\t446 = { is_controlled_by_ROOT_or_subject = yes }
\t\t}

\t\tavailable = {
\t\t\tEGY = { exists = no }
\t\t\t446 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t447 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t453 = { is_controlled_by_ROOT_or_subject = yes }
\t\t}

\t\thighlight_states = {
\t\t\thighlight_state_targets = { state = 446 state = 447 state = 453 }
\t\t}

\t\tcomplete_effect = {
\t\t\tevery_state = {
\t\t\t\tlimit = {
\t\t\t\t\tis_core_of = EGY
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t}
\t\t\t\ttransfer_state_to = EGY
\t\t\t\tset_compliance = 70
\t\t\t}
\t\t\tset_autonomy = { target = EGY autonomy_state = autonomy_integrated_puppet }
\t\t\tEGY = {
\t\t\t\tset_cosmetic_tag = EGY_ITA_PROTECTORATE
\t\t\t\tset_politics = { ruling_party = fascism elections_allowed = no }
\t\t\t\tset_popularities = { fascism = 75 neutrality = 25 }
\t\t\t}
\t\t\tadd_offsite_building = { type = industrial_complex level = 2 }
\t\t}

\t\tai_will_do = { factor = 40 }
\t}

\tITA_axis_south_tyrol_accord = {
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 35

\t\tvisible = {
\t\t\tis_in_faction_with = GER
\t\t\t39 = { is_owned_and_controlled_by = ROOT }
\t\t}

\t\tavailable = {
\t\t\tis_in_faction_with = GER
\t\t\t39 = { is_owned_and_controlled_by = ROOT }
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_political_power = 50
\t\t\tadd_offsite_building = { type = arms_factory level = 2 }
\t\t\tGER = { add_manpower = 25000 }
\t\t}

\t\tai_will_do = { factor = 20 }
\t}
}

JAP_axis_gozen_kaigi_category = {

\tJAP_axis_convene_gozen_kaigi = {
\t\ticon = jap_pacific_guardian
\t\tcost = 40
\t\tdays_re_enable = 180

\t\tcomplete_effect = {
\t\t\tcountry_event = { id = axis_overhaul.5 hours = 0 }
\t\t}

\t\tai_will_do = { factor = 35 }
\t}

\tJAP_axis_establish_far_east_protectorate = {
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 65

\t\tvisible = {
\t\t\t408 = { is_controlled_by_ROOT_or_subject = yes }
\t\t}

\t\tavailable = {
\t\t\tFER = { exists = no }
\t\t\t408 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t409 = { is_controlled_by_ROOT_or_subject = yes }
\t\t}

\t\thighlight_states = {
\t\t\thighlight_state_targets = { state = 408 state = 409 state = 655 }
\t\t}

\t\tcomplete_effect = {
\t\t\tif = {
\t\t\t\tlimit = { 655 = { is_controlled_by_ROOT_or_subject = yes } }
\t\t\t\t655 = {
\t\t\t\t\tadd_core_of = JAP
\t\t\t\t\ttransfer_state_to = JAP
\t\t\t\t\tadd_resource = { type = oil amount = 18 }
\t\t\t\t}
\t\t\t}
\t\t\tevery_state = {
\t\t\t\tlimit = {
\t\t\t\t\tis_core_of = FER
\t\t\t\t\tNOT = { state = 655 }
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t}
\t\t\t\ttransfer_state_to = FER
\t\t\t\tset_compliance = 75
\t\t\t}
\t\t\tset_autonomy = { target = FER autonomy_state = autonomy_integrated_puppet }
\t\t\tFER = {
\t\t\t\tset_cosmetic_tag = FER_JAP_KYOKUTO
\t\t\t\tset_politics = { ruling_party = fascism elections_allowed = no }
\t\t\t\tset_popularities = { fascism = 80 neutrality = 20 }
\t\t\t\tinherit_technology = JAP
\t\t\t\tadd_offsite_building = { type = arms_factory level = 2 }
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { is_faction_leader = yes FER = { NOT = { is_in_faction_with = ROOT } } }
\t\t\t\tadd_to_faction = FER
\t\t\t}
\t\t}

\t\tai_will_do = { factor = 40 }
\t}

\tJAP_axis_proclaim_azad_hind = {
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 50

\t\tvisible = {
\t\t\tOR = {
\t\t\t\thas_war_with = ENG
\t\t\t\thas_war_with = RAJ
\t\t\t}
\t\t}

\t\tavailable = {
\t\t\tOR = {
\t\t\t\t288 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t\t430 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t\t431 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t}
\t\t}

\t\tcomplete_effect = {
\t\t\tadd_timed_idea = { idea = JAP_azad_hind_offensive days = 365 }
\t\t\tdivision_template = {
\t\t\t\tname = "Azad Hind Fauj"
\t\t\t\tdivision_names_group = JAP_INF_01
\t\t\t\tpriority = 2
\t\t\t\tregiments = {
\t\t\t\t\tinfantry = { x = 0 y = 0 }
\t\t\t\t\tinfantry = { x = 0 y = 1 }
\t\t\t\t\tinfantry = { x = 0 y = 2 }
\t\t\t\t\tinfantry = { x = 1 y = 0 }
\t\t\t\t\tinfantry = { x = 1 y = 1 }
\t\t\t\t\tinfantry = { x = 1 y = 2 }
\t\t\t\t\tinfantry = { x = 2 y = 0 }
\t\t\t\t\tinfantry = { x = 2 y = 1 }
\t\t\t\t\tinfantry = { x = 2 y = 2 }
\t\t\t\t\tartillery_brigade = { x = 3 y = 0 }
\t\t\t\t\tartillery_brigade = { x = 3 y = 1 }
\t\t\t\t}
\t\t\t\tsupport = {
\t\t\t\t\tengineer = { x = 0 y = 0 }
\t\t\t\t\tlogistics_company = { x = 0 y = 1 }
\t\t\t\t\tanti_air = { x = 0 y = 2 }
\t\t\t\t}
\t\t\t}
\t\t\trandom_state = {
\t\t\t\tlimit = {
\t\t\t\t\tOR = { state = 430 state = 431 state = 288 }
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t}
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"Azad Hind Fauj\\" start_experience_factor = 0.65"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"Azad Hind Fauj\\" start_experience_factor = 0.65"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t\tcreate_unit = {
\t\t\t\t\tdivision = "division_template = \\"Azad Hind Fauj\\" start_experience_factor = 0.65"
\t\t\t\t\towner = ROOT
\t\t\t\t}
\t\t\t}
\t\t}

\t\tai_will_do = { factor = 40 }
\t}

\tJAP_axis_southern_resource_extraction = {
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 50

\t\tvisible = {
\t\t\tOR = {
\t\t\t\t672 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t\t334 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t}
\t\t}

\t\tavailable = {
\t\t\t672 = { is_controlled_by_ROOT_or_subject = yes }
\t\t\t334 = { is_controlled_by_ROOT_or_subject = yes }
\t\t}

\t\tcomplete_effect = {
\t\t\t672 = {
\t\t\t\tadd_resource = { type = oil amount = 24 }
\t\t\t\tadd_resource = { type = rubber amount = 16 }
\t\t\t\tadd_extra_state_shared_building_slots = 2
\t\t\t\tadd_building_construction = { type = synthetic_refinery level = 1 instant_build = yes }
\t\t\t\tadd_building_construction = { type = fuel_silo level = 1 instant_build = yes }
\t\t\t}
\t\t\t334 = {
\t\t\t\tadd_resource = { type = oil amount = 16 }
\t\t\t\tadd_extra_state_shared_building_slots = 2
\t\t\t\tadd_building_construction = { type = synthetic_refinery level = 1 instant_build = yes }
\t\t\t\tadd_building_construction = { type = fuel_silo level = 1 instant_build = yes }
\t\t\t}
\t\t}

\t\tai_will_do = { factor = 45 }
\t}
}

AXIS_tripartite_council_category = {

\tAXIS_unlock_special_templates_human = {
\t\ticon = GFX_decision_generic_operation
\t\tcost = 0
\t\tdays_re_enable = 7

\t\tvisible = {
\t\t\tis_ai = no
\t\t}

\t\tcomplete_effect = {
\t\t\taxis_unlock_human_templates = yes
\t\t}

\t\tai_will_do = { factor = 0 }
\t}

\tAXIS_yanagi_submarine_exchange = {
\t\ticon = generic_naval
\t\tcost = 40
\t\tdays_re_enable = 180

\t\tvisible = {
\t\t\tOR = { original_tag = GER original_tag = JAP }
\t\t\tGER = { exists = yes NOT = { has_war_with = JAP } }
\t\t\tJAP = { exists = yes }
\t\t}

\t\tavailable = {
\t\t\tGER = { OR = { has_government = fascism has_government = neutrality } }
\t\t\tJAP = { OR = { has_government = fascism has_government = neutrality } }
\t\t\tOR = {
\t\t\t\tNOT = { has_global_flag = axis_yanagi_cooldown }
\t\t\t\thas_global_flag = { flag = axis_yanagi_cooldown days > 180 }
\t\t\t}
\t\t}

\t\tcomplete_effect = {
\t\t\tclr_global_flag = axis_yanagi_cooldown
\t\t\tset_global_flag = axis_yanagi_cooldown
\t\t\tGER = {
\t\t\t\tnavy_experience = 35
\t\t\t\tadd_timed_idea = { idea = GER_yanagi_rubber_shipments days = 180 }
\t\t\t\tadd_tech_bonus = { name = AXIS_yanagi_nav bonus = 1.0 uses = 1 category = naval_equipment }
\t\t\t\tcountry_event = { id = axis_overhaul.6 hours = 0 }
\t\t\t}
\t\t\tJAP = {
\t\t\t\tarmy_experience = 35
\t\t\t\tair_experience = 35
\t\t\t\tadd_timed_idea = { idea = JAP_yanagi_german_blueprints days = 180 }
\t\t\t\tadd_tech_bonus = { name = AXIS_yanagi_arm bonus = 1.0 uses = 1 category = armor }
\t\t\t\tadd_tech_bonus = { name = AXIS_yanagi_air bonus = 1.0 uses = 1 category = air_equipment }
\t\t\t\tcountry_event = { id = axis_overhaul.6 hours = 0 }
\t\t\t}
\t\t}

\t\tai_will_do = { factor = 25 }
\t}

\tAXIS_berlin_rome_armaments_commission = {
\t\ticon = ger_military_buildup
\t\tcost = 35
\t\tdays_re_enable = 180

\t\tvisible = {
\t\t\tOR = { original_tag = GER original_tag = ITA }
\t\t\tGER = { exists = yes is_in_faction_with = ITA }
\t\t}

\t\tavailable = {
\t\t\tGER = { is_in_faction_with = ITA }
\t\t}

\t\tcomplete_effect = {
\t\t\tGER = { add_timed_idea = { idea = AXIS_steel_pact_staff_idea days = 180 } }
\t\t\tITA = { add_timed_idea = { idea = AXIS_steel_pact_staff_idea days = 180 } }
\t\t}

\t\tai_will_do = { factor = 25 }
\t}

\tAXIS_seventieth_meridian_treaty = {
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 75

\t\tvisible = {
\t\t\tOR = { original_tag = GER original_tag = JAP }
\t\t\tGER = { exists = yes NOT = { has_war_with = JAP } }
\t\t\tJAP = { exists = yes }
\t\t}

\t\tavailable = {
\t\t\tOR = {
\t\t\t\tSOV = { has_capitulated = yes }
\t\t\t\tSOV = { exists = no }
\t\t\t\tAND = {
\t\t\t\t\t219 = { controller = { OR = { original_tag = GER is_subject_of = GER is_in_faction_with = GER } } }
\t\t\t\t\t408 = { controller = { OR = { original_tag = JAP is_subject_of = JAP is_in_faction_with = JAP } } }
\t\t\t\t}
\t\t\t}
\t\t}

\t\tcomplete_effect = {
\t\t\tevery_state = {
\t\t\t\tlimit = {
\t\t\t\t\tis_core_of = FER
\t\t\t\t\tNOT = { state = 655 }
\t\t\t\t\tOR = {
\t\t\t\t\t\tis_owned_by = GER
\t\t\t\t\t\towner = { is_subject_of = GER }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tif = {
\t\t\t\t\tlimit = { FER = { exists = yes is_subject_of = JAP } }
\t\t\t\t\tFER = { transfer_state = PREV }
\t\t\t\t}
\t\t\t\telse = {
\t\t\t\t\tJAP = { transfer_state = PREV }
\t\t\t\t}
\t\t\t}
\t\t\t655 = {
\t\t\t\tif = {
\t\t\t\t\tlimit = { OR = { is_owned_by = GER owner = { is_subject_of = GER } } }
\t\t\t\t\tadd_core_of = JAP
\t\t\t\t\tJAP = { transfer_state = 655 }
\t\t\t\t}
\t\t\t}
\t\t\tGER = { add_political_power = 100 add_ideas = AXIS_triumphant_new_order }
\t\t\tITA = { add_political_power = 100 add_ideas = AXIS_triumphant_new_order }
\t\t\tJAP = { add_political_power = 100 add_ideas = AXIS_triumphant_new_order }
\t\t}

\t\tai_will_do = { factor = 35 }
\t}
}
""",
        encoding="utf-8",
    )

    # 6. Events using custom generated GFX event pictures!
    ev_dir = mod_dir / "events"
    ev_dir.mkdir(parents=True, exist_ok=True)
    (ev_dir / "zz_axis_overhaul_events.txt").write_text(
        """add_namespace = axis_overhaul

country_event = {
\tid = axis_overhaul.1
\ttitle = axis_overhaul.1.t
\tdesc = axis_overhaul.1.desc
\tpicture = GFX_axis_evt_reichskanzlei
\tis_triggered_only = yes

\toption = {
\t\tname = axis_overhaul.1.a
\t\tadd_to_variable = { ger_weh_loy = 12 }
\t\tadd_to_variable = { ger_ss_loy = 12 }
\t\tadd_to_variable = { ger_nsdap_loy = 12 }
\t\tadd_to_variable = { ger_sa_loy = 12 }
\t\tadd_to_variable = { ger_speer_loy = 12 }
\t\tger_recalc_polycracy_modifiers = yes
\t}

\toption = {
\t\tname = axis_overhaul.1.b
\t\tadd_to_variable = { ger_weh_inf = 8 }
\t\tadd_to_variable = { ger_speer_inf = 8 }
\t\tadd_to_variable = { ger_nsdap_inf = -8 }
\t\tadd_to_variable = { ger_ss_inf = -8 }
\t\tger_recalc_polycracy_modifiers = yes
\t}

\toption = {
\t\tname = axis_overhaul.1.c
\t\tadd_to_variable = { ger_ss_inf = 8 }
\t\tadd_to_variable = { ger_nsdap_inf = 8 }
\t\tadd_to_variable = { ger_weh_inf = -8 }
\t\tadd_to_variable = { ger_sa_inf = -8 }
\t\tger_recalc_polycracy_modifiers = yes
\t}
}

country_event = {
\tid = axis_overhaul.2
\ttitle = axis_overhaul.2.t
\tdesc = axis_overhaul.2.desc
\tpicture = GFX_axis_evt_speer_armaments
\tis_triggered_only = yes

\toption = {
\t\tname = axis_overhaul.2.a
\t\trandom_owned_controlled_state = {
\t\t\tlimit = { is_core_of = ROOT }
\t\t\tadd_extra_state_shared_building_slots = 2
\t\t\tadd_building_construction = { type = arms_factory level = 2 instant_build = yes }
\t\t}
\t}

\toption = {
\t\tname = axis_overhaul.2.b
\t\tadd_tech_bonus = { name = axis_speer_armor bonus = 1.0 uses = 1 category = armor }
\t\tadd_tech_bonus = { name = axis_speer_ind bonus = 1.0 uses = 1 category = industry }
\t}
}

country_event = {
\tid = axis_overhaul.3
\ttitle = axis_overhaul.3.t
\tdesc = axis_overhaul.3.desc
\tpicture = GFX_axis_evt_burgundy_order
\tis_triggered_only = yes

\toption = {
\t\tname = axis_overhaul.3.a
\t\tadd_to_variable = { ger_ss_inf = 8 }
\t\tadd_to_variable = { ger_nsdap_inf = -4 }
\t\tadd_to_variable = { ger_sa_inf = -4 }
\t\tger_recalc_polycracy_modifiers = yes
\t}
}

country_event = {
\tid = axis_overhaul.4
\ttitle = axis_overhaul.4.t
\tdesc = axis_overhaul.4.desc
\tpicture = GFX_axis_evt_decima_mas
\tis_triggered_only = yes

\toption = {
\t\tname = axis_overhaul.4.a
\t\tadd_war_support = 0.03
\t}
}

country_event = {
\tid = axis_overhaul.5
\ttitle = axis_overhaul.5.t
\tdesc = axis_overhaul.5.desc
\tpicture = GFX_axis_evt_tokyo_conference
\tis_triggered_only = yes

\toption = {
\t\tname = axis_overhaul.5.a
\t\tjap_set_gozen_nanshin = yes
\t}

\toption = {
\t\tname = axis_overhaul.5.b
\t\tjap_set_gozen_hokushin = yes
\t}

\toption = {
\t\tname = axis_overhaul.5.c
\t\tjap_set_gozen_zaibatsu = yes
\t}
}

country_event = {
\tid = axis_overhaul.6
\ttitle = axis_overhaul.6.t
\tdesc = axis_overhaul.6.desc
\tpicture = GFX_axis_evt_yanagi_submarines
\tis_triggered_only = yes

\toption = {
\t\tname = axis_overhaul.6.a
\t}
}
""",
        encoding="utf-8",
    )


def write_axis_v2_localisation(mod_dir: Path) -> None:
    """Write complete German & English localisation for v2.0 features plus clean historical country/party/faction names."""
    v2_de: dict[str, str] = {
        # Game Rules
        "RULE_GROUP_AXIS_OVERHAUL": "Konzert der Mächte: Weltordnung & Performance",
        "AXIS_RULE_AI_DIV_CAP_NAME": "Dynamisches KI-Truppenlimit (Performance)",
        "AXIS_RULE_AI_DIV_CAP_DYNAMIC": "Dynamisch nach Fabriken (Empfohlen)",
        "AXIS_RULE_AI_DIV_CAP_DYNAMIC_DESC": "Begrenzt jede KI anhand ihrer Fabriken und des Kriegsstatus. Verhindert Late-Game-Einheiten-Spam ohne unhistorische leere Staaten.",
        "AXIS_RULE_AI_DIV_CAP_STRICT": "Strenges Limit (Maximale FPS)",
        "AXIS_RULE_AI_DIV_CAP_STRICT_DESC": "Senkt das fabrikbasierte KI-Truppenlimit auf 70 Prozent für maximale Spielgeschwindigkeit.",
        "AXIS_RULE_AI_DIV_CAP_VANILLA": "Kein Limit (Vanilla)",
        "AXIS_RULE_AI_DIV_CAP_VANILLA_DESC": "Deaktiviert die KI-Divisionsbegrenzung vollständig.",
        "AXIS_RULE_WORLD_MAP_NAME": "Weltkarte & Kleinstaaten",
        "AXIS_RULE_WORLD_MAP_HIST": "Historisch (7 Mikrostaaten passiv)",
        "AXIS_RULE_WORLD_MAP_HIST_DESC": "Alle Länder behalten ihre historischen Grenzen und Fokus-Bäume; nur winzige Statisten (Nepal, Bhutan, Oman, Jemen, Liberia, Haiti, Dominikanische Republik) bleiben im Frieden passiv.",
        "AXIS_RULE_WORLD_MAP_CLEAN": "PvE Clean Map (Randregionen konsolidiert)",
        "AXIS_RULE_WORLD_MAP_CLEAN_DESC": "Aktiviert die optionale Kartenkonsolidierung (u. a. Südamerika, Mittelamerika, China-Warlords, Baltikum) für maximale Performance.",
        "AXIS_RULE_WORLD_MAP_FULL": "Vollständig historisch (Alle aktiv)",
        "AXIS_RULE_WORLD_MAP_FULL_DESC": "Belässt auch sämtliche Mikrostaaten vollständig aktiv.",
        "AXIS_RULE_USA_DIPLOMACY_NAME": "US-Bündnisverhalten",
        "AXIS_RULE_USA_HIST": "Historisch",
        "AXIS_RULE_USA_HIST_DESC": "Die Vereinigten Staaten dürfen sich historisch den Alliierten anschließen.",
        "AXIS_RULE_USA_ISOLATED": "Isoliert (Keine europäischen Alliierten)",
        "AXIS_RULE_USA_ISOLATED_DESC": "Verhindert einen automatischen Beitritt der USA zum Bündnis mit Großbritannien.",
        "AXIS_RULE_EASTER_EGGS_NAME": "Bonus- & Alt-History-Inhalte",
        "AXIS_RULE_EASTER_ON": "Aktiviert (inkl. König Arian I. & SA-Volksheer)",
        "AXIS_RULE_EASTER_ON_DESC": "Aktiviert alle besonderen Alt-History-Entscheidungen und Easter-Eggs.",
        "AXIS_RULE_EASTER_OFF": "Nur historisch-immersiv (Standard)",
        "AXIS_RULE_EASTER_OFF_DESC": "Blendet Easter-Egg-Entscheidungen (wie König Arian I. von Albanien) standardmäßig aus.",
        "COP_RULE_STANDALONE_DIPLO_NAME": "In-Game KI-Depeschen (Ohne Python-Bridge)",
        "COP_RULE_STANDALONE_ON": "Aktiviert (Empfohlen)",
        "COP_RULE_STANDALONE_ON_DESC": "Auch ohne gestartete KI-API-Bridge senden KI-Nationen proaktive diplomatische Angebote direkt im Spiel (schaltet automatisch stumm, sobald die Live-Bridge aktiv ist).",
        "COP_RULE_STANDALONE_BRIDGE": "Nur über Live KI-API Bridge",
        "COP_RULE_STANDALONE_BRIDGE_DESC": "Deaktiviert die eingebauten Clausewitz-Depeschen, falls du ausschließlich über das externe In-Game-Staatskanzlei-Overlay spielst.",
        # GER Polycracy UI & Decisions
        "GER_polycracy_category": "Polykratisches Machtgefüge des Reiches",
        "GER_polycracy_category_desc": "Im Dritten Reich ringen fünf Machtblöcke um Einfluss, Rüstungsgüter und die Gunst der Führung: OKW/Wehrmacht, SS & RSHA, NSDAP-Parteikanzlei, SA und Speers Rüstungsrat.",
        "GER_POLY_HEADER_INST": "Machtfaktor",
        "GER_POLY_HEADER_INF": "Einfluss",
        "GER_POLY_HEADER_LOY": "Loyalität",
        "GER_POLY_WEH_NAME": "OKW & Wehrmacht",
        "GER_POLY_SS_NAME": "SS & RSHA",
        "GER_POLY_NSDAP_NAME": "NSDAP & Gauleiter",
        "GER_POLY_SA_NAME": "SA-Oberste Führung",
        "GER_POLY_SPEER_NAME": "Speer / Rüstungsrat",
        "GER_POLY_WEH_INF": "§Y[?GER.ger_weh_inf|0]%§!",
        "GER_POLY_SS_INF": "§Y[?GER.ger_ss_inf|0]%§!",
        "GER_POLY_NSDAP_INF": "§Y[?GER.ger_nsdap_inf|0]%§!",
        "GER_POLY_SA_INF": "§Y[?GER.ger_sa_inf|0]%§!",
        "GER_POLY_SPEER_INF": "§Y[?GER.ger_speer_inf|0]%§!",
        "GER_POLY_WEH_LOY": "[GetGerWehLoyalty]",
        "GER_POLY_SS_LOY": "[GetGerSsLoyalty]",
        "GER_POLY_NSDAP_LOY": "[GetGerNsdapLoyalty]",
        "GER_POLY_SA_LOY": "[GetGerSaLoyalty]",
        "GER_POLY_SPEER_LOY": "[GetGerSpeerLoyalty]",
        "AXIS_LOY_LOYAL": "§GLoyal§!",
        "AXIS_LOY_NEUTRAL": "§YAbwartend§!",
        "AXIS_LOY_DISLOYAL": "§ROppositionell§!",
        "GER_POLY_WEH_TT": "OKW & Generalstab stärkt Armee-Organisation (+[?GER.ger_weh_org_bonus|%1]) und Planungstempo (+[?GER.ger_weh_plan_bonus|%1]). Bei Loyalität unter 35 droht schwerer Organisationsverlust (-10%).",
        "GER_POLY_SS_TT": "SS & RSHA senkt Partisanenwiderstand ([?GER.ger_ss_res_bonus|%1]), steigert Kollaboration (+[?GER.ger_ss_comp_bonus|%2]) und verstärkt Spezialtruppen (+[?GER.ger_ss_sf_bonus|%1]).",
        "GER_POLY_NSDAP_TT": "Parteikanzlei & Gauleiter liefert Politische Macht (+[?GER.ger_nsdap_pp_bonus|%1]) und Kriegsunterstützung (+[?GER.ger_nsdap_ws_bonus|%1]). Über 45% Einfluss belastet jedoch Konsumgüter (+5%).",
        "GER_POLY_SA_TT": "Die SA erhöht durch Wehrertüchtigung die rekrutierbare Bevölkerung (+[?GER.ger_sa_conscript_bonus|%2]) und verkürzt die Ausbildungszeit ([?GER.ger_sa_train_bonus|%1]).",
        "GER_POLY_SPEER_TT": "Speers Rüstungsrat steigert Fabrikleistung (+[?GER.ger_speer_ic_bonus|%1]), Effizienz-Cap (+[?GER.ger_speer_cap_bonus|%1]) und Bautempo (+[?GER.ger_speer_build_bonus|%1]).",
        "GER_polycratic_regime_dm": "Polykratisches Machtgefüge",
        "GER_poly_empower_generalstab": "Vollmachten des Generalstabs ausweiten",
        "GER_poly_empower_generalstab_desc": "Stärkt OKW und Generalstab zulasten der Parteiorganisationen.",
        "GER_poly_expand_waffen_ss": "Waffen-SS Panzerverband aufstellen",
        "GER_poly_expand_waffen_ss_desc": "Stärkt die Waffen-SS und stellt eine kampferprobte Panzerdivision in Berlin auf.",
        "GER_poly_rsha_foreign_legions": "Ausländische Freiwilligenlegionen des RSHA",
        "GER_poly_rsha_foreign_legions_desc": "Mobilisiert europäische Freiwilligenverbände (+60.000 Rekruten).",
        "GER_poly_bormann_gauleiter_decree": "Parteikanzlei-Erlass & Gauleiter-Mobilisierung",
        "GER_poly_bormann_gauleiter_decree_desc": "Erhöht Stabilität und Kriegsunterstützung unter Kontrolle der Gauleiter.",
        "GER_poly_sa_wehrertuechtigung": "SA-Wehrertüchtigung & Standarte Feldherrnhalle",
        "GER_poly_sa_wehrertuechtigung_desc": "Reaktiviert die SA für paramilitärische Ausbildung und stellt beim ersten Aufruf das SA-Sturm-Korps auf.",
        "GER_poly_sa_second_revolution": "Alt-History: Das SA-Volksheer proklamieren",
        "GER_poly_sa_second_revolution_desc": "Erhebt die SA zur dominanten Massenarmee des Reiches und formiert zwei frische Sturm-Korps.",
        "GER_poly_speer_ruestungswunder": "Speers Zentrale Rüstungskommission",
        "GER_poly_speer_ruestungswunder_desc": "Bündelt Rüstungsfertigung, Normung und Rohstofflenkung unter Albert Speer.",
        "GER_poly_fuehrer_arbitration": "Führer-Schiedsspruch in der Neuen Reichskanzlei",
        "GER_poly_fuehrer_arbitration_desc": "Befriedet rivalisierende Ministerien und setzt die strategische Linie im Inneren neu.",
        # GER Geopolitics v2
        "GER_axis_establish_ordensstaat_burgund": "SS-Ordensstaat Burgund proklamieren",
        "GER_axis_establish_ordensstaat_burgund_desc": "Errichtet in Ostfrankreich zwischen Champagne, Franche-Comté und Picardie den Ordensstaat Burgund als eigenständigen SS-Pufferstaat.",
        "OCC_SS_ORDENSSTAAT_BURGUND": "SS-Ordensstaat Burgund",
        "OCC_SS_ORDENSSTAAT_BURGUND_fascism": "SS-Ordensstaat Burgund",
        "OCC_SS_ORDENSSTAAT_BURGUND_DEF": "der SS-Ordensstaat Burgund",
        "OCC_SS_ORDENSSTAAT_BURGUND_ADJ": "burgundisch",
        "GER_axis_british_isles_settlement": "Neuordnung der Britischen Inseln",
        "GER_axis_british_isles_settlement_desc": "Sichert deutsche Besatzungsstützpunkte nach der Niederringung Großbritanniens.",
        "GER_axis_middle_east_oil_pact": "Unternehmen Orient: Bagdad-Ölpakt",
        "GER_axis_middle_east_oil_pact_desc": "Sichert den Achsenmächten irakische Ölfelder und Nahost-Zugang.",
        # ITA v2
        "ITA_regia_riforma_dm": "Regia Riforma (Militärreform)",
        "ITA_axis_reform_binary_divisions": "Heeresreform: Abschaffung der Binär-Divisionen",
        "ITA_axis_reform_binary_divisions_desc": "Baut die italienische Infanteriestruktur auf schlagkräftige dreigliedrige Divisionen um.",
        "ITA_axis_mvsn_assault_legions": "MVSN-Sturmlegionen Camicie Nere Scelte",
        "ITA_axis_mvsn_assault_legions_desc": "Stellt zwei kampfkräftige Elite-Sturmdivisionen in Rom auf.",
        "ITA_axis_modernize_regia_marina": "Flottenbauprogramm Mare Nostrum",
        "ITA_axis_modernize_regia_marina_desc": "Erweitert Werften in Sizilien und modernisiert Nachtkampf- und Umrüstkapazitäten der Regia Marina.",
        "ITA_axis_decima_mas_raid": "Kommandounternehmen der Xª Flottiglia MAS",
        "ITA_axis_decima_mas_raid_desc": "Entsendet Kampfschwimmer und bemannte Torpedos gegen britische Mittelmeerhäfen.",
        "ITA_decima_mas_triumph": "Erfolge der Decima MAS",
        "ENG_harbor_sabotaged_by_mas": "Hafensabotage durch Decima MAS",
        "ITA_axis_viceroyalty_of_egypt": "Vizekönigreich Ägypten & Suez-Direktorat",
        "ITA_axis_viceroyalty_of_egypt_desc": "Errichtet ein italienisches Protektorat am Nil und sichert den Suezkanal.",
        "EGY_ITA_PROTECTORATE": "Vizekönigreich Ägypten",
        "EGY_ITA_PROTECTORATE_fascism": "Vizekönigreich Ägypten",
        "EGY_ITA_PROTECTORATE_DEF": "das Vizekönigreich Ägypten",
        "ITA_axis_south_tyrol_accord": "Brenner-Abkommen: Deutsch-Italienischer Ausgleich",
        "ITA_axis_south_tyrol_accord_desc": "Regelt die Alpen-Zusammenarbeit mit Deutschland im Gegenzug für Rüstungshilfe.",
        # JAP v2
        "JAP_axis_gozen_kaigi_category": "Gozen Kaigi: Kaiserlicher Kriegsrat",
        "JAP_axis_gozen_kaigi_category_desc": "Koordiniert zwischen Kaiserlicher Armee, Marine und den Zaibatsu-Konzernen die Großstrategie im Pazifik und in Asien.",
        "JAP_gozen_kaigi_dm": "Direktive des Kaiserlichen Kriegsrats",
        "JAP_axis_convene_gozen_kaigi": "Gozen Kaigi einberufen (Strategiewechsel)",
        "JAP_axis_convene_gozen_kaigi_desc": "Bestimmt den Schwerpunkt des Kaiserreichs: Südmeer-Flotte (Nanshin-ron), Sibirien (Hokushin-ron) oder Zaibatsu-Wirtschaft.",
        "JAP_axis_establish_far_east_protectorate": "Protektorat Fernost Kyokutō & Nord-Sachalin",
        "JAP_axis_establish_far_east_protectorate_desc": "Gliedert Nord-Sachalin in das Kaiserreich ein und errichtet einen fernöstlichen Pufferstaat um Wladiwostok.",
        "FER_JAP_KYOKUTO": "Protektorat Kyokutō",
        "FER_JAP_KYOKUTO_fascism": "Protektorat Kyokutō",
        "FER_JAP_KYOKUTO_DEF": "das Protektorat Kyokutō",
        "JAP_axis_proclaim_azad_hind": "Provisorische Regierung Azad Hind ausrufen",
        "JAP_axis_proclaim_azad_hind_desc": "Formiert drei indische Befreiungsdivisionen für den Vormarsch auf Kalkutta und Delhi.",
        "JAP_azad_hind_offensive": "Azad-Hind-Befreiungsoffensive",
        "JAP_axis_southern_resource_extraction": "Südmeer-Erdölkombinat Palembang & Balikpapan",
        "JAP_axis_southern_resource_extraction_desc": "Schöpft die Öl- und Kautschukvorkommen Sumatras und Borneos maximal aus.",
        # Tripartite Council v2
        "AXIS_tripartite_council_category": "Dreimächtepakt-Kriegsrat",
        "AXIS_tripartite_council_category_desc": "Gemeinsame Operationen, Technologietransfer und globale Teilungsabkommen zwischen Berlin, Rom und Tokio.",
        "AXIS_unlock_special_templates_human": "Spezial- & Miliz-Templates entsperren",
        "AXIS_unlock_special_templates_human_desc": "Hebt Vorlagensperren für eigene Elite-, Kolonial- und Milizdivisionen sofort auf (nur Spieler).",
        "AXIS_yanagi_submarine_exchange": "Operation Yanagi: U-Boot-Technologietausch",
        "AXIS_yanagi_submarine_exchange_desc": "Langstrecken-U-Boote tauschen deutsche Panzer-/Luftfahrtpläne gegen japanischen Kautschuk und Torpedotechnik.",
        "GER_yanagi_rubber_shipments": "Yanagi-Kautschuklieferungen",
        "JAP_yanagi_german_blueprints": "Deutsche Yanagi-Konstruktionspläne",
        "AXIS_berlin_rome_armaments_commission": "Stahlpakt-Rüstungskommission Berlin–Rom",
        "AXIS_berlin_rome_armaments_commission_desc": "Verknüpft deutsche und italienische Stäbe sowie Rüstungsnormen.",
        "AXIS_steel_pact_staff_idea": "Stahlpakt-Rüstungskommission",
        "AXIS_seventieth_meridian_treaty": "Eurasischer Teilungsvertrag am 70. Längengrad",
        "AXIS_seventieth_meridian_treaty_desc": "Regelt nach dem Zusammenbruch der Sowjetunion die Grenzen Eurasiens zwischen Deutschland, Italien und Japan.",
        "AXIS_triumphant_new_order": "Neue Ordnung des Dreimächtepakts",
        # Events
        "axis_overhaul.1.t": "Schiedsspruch in der Neuen Reichskanzlei",
        "axis_overhaul.1.desc": "Die Oberhäupter von Wehrmacht, SS, Partei, SA und Rüstungsrat treten in der Reichskanzlei vor den Regierungschef, um Zuständigkeiten und Prioritäten für das kommende Kriegsjahr festzulegen.",
        "axis_overhaul.1.a": "Alle Säulen des Reiches befrieden (+12 Loyalität überall)",
        "axis_overhaul.1.b": "Vorrang für Wehrmacht & Rüstungsrat",
        "axis_overhaul.1.c": "Vorrang für SS & Parteikanzlei",
        "axis_overhaul.2.t": "Speers Rüstungswunder",
        "axis_overhaul.2.desc": "Durch zentrale Typisierung und Ausschaltung bürokratischer Doppelarbeit vermeldet das Rüstungsministerium neue Überkapazitäten.",
        "axis_overhaul.2.a": "Zwei neue Rüstungswerke sofort in Betrieb nehmen",
        "axis_overhaul.2.b": "Forschungsdurchbruch für Panzer & Industrietechnik",
        "axis_overhaul.3.t": "Errichtung des Ordensstaates Burgund",
        "axis_overhaul.3.desc": "Mit Bannern auf den alten Zinnen von Dijon übernimmt der neue Reichsstatthalter die Verwaltung zwischen Champagne und Franche-Comté.",
        "axis_overhaul.3.a": "Die Westmark ist gesichert.",
        "axis_overhaul.4.t": "Handstreich der Xª Flottiglia MAS",
        "axis_overhaul.4.desc": "Italienische Kampfschwimmer schleusen bemannte Torpedos durch die Netzsperren und treffen britische Großkampfschiffe mitten im Hafenbecken.",
        "axis_overhaul.4.a": "Mare Nostrum gehört uns!",
        "axis_overhaul.5.t": "Gozen Kaigi im Kaiserpalast",
        "axis_overhaul.5.desc": "Armee, Marine und Industrie legen Seiner Majestät drei strategische Gesamtpläne zur Auswahl vor.",
        "axis_overhaul.5.a": "Nanshin-ron: Vorstoß ins Südmeer & Pazifik-Offensive",
        "axis_overhaul.5.b": "Hokushin-ron: Sibirischer Festlandkrieg",
        "axis_overhaul.5.c": "Zaibatsu-Totalmobilisierung: Maximale Rüstungsproduktion",
        "axis_overhaul.6.t": "Operation Yanagi erfolgreich",
        "axis_overhaul.6.desc": "Nach wochenlanger Feindfahrt treffen deutsche und japanische Blockadebrecher-U-Boote im Atlantik bzw. Indischen Ozean zur Frachtübergabe zusammen.",
        "axis_overhaul.6.a": "Die Achse spannt sich um die ganze Welt.",
    }

    v2_en: dict[str, str] = {
        "RULE_GROUP_AXIS_OVERHAUL": "Concert of Powers: World Order & Performance",
        "AXIS_RULE_AI_DIV_CAP_NAME": "Dynamic AI Division Limiter (Performance)",
        "AXIS_RULE_AI_DIV_CAP_DYNAMIC": "Dynamic by Factories (Recommended)",
        "AXIS_RULE_AI_DIV_CAP_DYNAMIC_DESC": "Caps each AI country dynamically based on total factories and war status without disabling non-microstate minors.",
        "AXIS_RULE_AI_DIV_CAP_STRICT": "Strict Cap (Maximum FPS)",
        "AXIS_RULE_AI_DIV_CAP_STRICT_DESC": "Lowers factory-scaled AI division limits to 70% for maximum late-game speed.",
        "AXIS_RULE_AI_DIV_CAP_VANILLA": "Unlimited (Vanilla)",
        "AXIS_RULE_AI_DIV_CAP_VANILLA_DESC": "Disables AI division caps completely.",
        "AXIS_RULE_WORLD_MAP_NAME": "World Map & Minor Countries",
        "AXIS_RULE_WORLD_MAP_HIST": "Historical World (7 Microstates Passive)",
        "AXIS_RULE_WORLD_MAP_HIST_DESC": "Restores all countries and focus trees; only tiny non-WW2 microstates (NEP, BHU, OMA, YEM, LIB, HAI, DOM) remain passive in peacetime.",
        "AXIS_RULE_WORLD_MAP_CLEAN": "PvE Clean Map (Consolidated Minors)",
        "AXIS_RULE_WORLD_MAP_CLEAN_DESC": "Applies optional regional consolidation in Latin America, China, and the Baltics for peak performance.",
        "AXIS_RULE_WORLD_MAP_FULL": "Full Vanilla World (All Active)",
        "AXIS_RULE_WORLD_MAP_FULL_DESC": "Keeps every single microstate fully active.",
        "AXIS_RULE_USA_DIPLOMACY_NAME": "US Alliance Behavior",
        "AXIS_RULE_USA_HIST": "Historical",
        "AXIS_RULE_USA_HIST_DESC": "The United States follows normal Allied diplomacy.",
        "AXIS_RULE_USA_ISOLATED": "Isolated (No UK Alliance)",
        "AXIS_RULE_USA_ISOLATED_DESC": "Prevents AI USA from joining the British Allies.",
        "AXIS_RULE_EASTER_EGGS_NAME": "Bonus & Easter-Egg Alt-History",
        "AXIS_RULE_EASTER_ON": "Enabled (incl. King Arian I & SA Army)",
        "AXIS_RULE_EASTER_ON_DESC": "Enables all custom bonus alt-history decisions and easter eggs.",
        "AXIS_RULE_EASTER_OFF": "Historical Immersion Only (Default)",
        "AXIS_RULE_EASTER_OFF_DESC": "Hides easter-egg decisions such as King Arian I of Albania by default.",
        "COP_RULE_STANDALONE_DIPLO_NAME": "In-Game AI Dispatches (Without Python Bridge)",
        "COP_RULE_STANDALONE_ON": "Enabled (Recommended)",
        "COP_RULE_STANDALONE_ON_DESC": "AI nations send proactive diplomatic offers inside pure HOI4 even without running the external LLM API bridge (auto-silenced once Live Bridge connects).",
        "COP_RULE_STANDALONE_BRIDGE": "Live KI-API Bridge Only",
        "COP_RULE_STANDALONE_BRIDGE_DESC": "Disables built-in Clausewitz dispatches when playing exclusively with the external AI Chancellery overlay.",
        "GER_polycracy_category": "Polycratic Balance of the Reich",
        "GER_polycracy_category_desc": "Five rival power centers vie for influence and war resources in Germany: OKW/Wehrmacht, SS & RSHA, NSDAP Party Chancellery, SA, and Speer's Armaments Council.",
        "GER_POLY_HEADER_INST": "Faction",
        "GER_POLY_HEADER_INF": "Influence",
        "GER_POLY_HEADER_LOY": "Loyalty",
        "GER_POLY_WEH_NAME": "OKW & Wehrmacht",
        "GER_POLY_SS_NAME": "SS & RSHA",
        "GER_POLY_NSDAP_NAME": "NSDAP & Gauleiters",
        "GER_POLY_SA_NAME": "SA High Command",
        "GER_POLY_SPEER_NAME": "Speer Armaments",
        "GER_POLY_WEH_INF": "§Y[?GER.ger_weh_inf|0]%§!",
        "GER_POLY_SS_INF": "§Y[?GER.ger_ss_inf|0]%§!",
        "GER_POLY_NSDAP_INF": "§Y[?GER.ger_nsdap_inf|0]%§!",
        "GER_POLY_SA_INF": "§Y[?GER.ger_sa_inf|0]%§!",
        "GER_POLY_SPEER_INF": "§Y[?GER.ger_speer_inf|0]%§!",
        "GER_POLY_WEH_LOY": "[GetGerWehLoyalty]",
        "GER_POLY_SS_LOY": "[GetGerSsLoyalty]",
        "GER_POLY_NSDAP_LOY": "[GetGerNsdapLoyalty]",
        "GER_POLY_SA_LOY": "[GetGerSaLoyalty]",
        "GER_POLY_SPEER_LOY": "[GetGerSpeerLoyalty]",
        "AXIS_LOY_LOYAL": "§GLoyal§!",
        "AXIS_LOY_NEUTRAL": "§YCautious§!",
        "AXIS_LOY_DISLOYAL": "§RDisloyal§!",
        "GER_POLY_WEH_TT": "OKW strengthens Army Organization (+[?GER.ger_weh_org_bonus|%1]) and Planning Speed (+[?GER.ger_weh_plan_bonus|%1]). Loyalty below 35 inflicts -10% Army Org.",
        "GER_POLY_SS_TT": "SS & RSHA suppresses Resistance ([?GER.ger_ss_res_bonus|%1]), boosts Compliance (+[?GER.ger_ss_comp_bonus|%2]), and empowers Special Forces (+[?GER.ger_ss_sf_bonus|%1]).",
        "GER_POLY_NSDAP_TT": "NSDAP Chancellery boosts Political Power (+[?GER.ger_nsdap_pp_bonus|%1]) and War Support (+[?GER.ger_nsdap_ws_bonus|%1]), but >45% influence adds +5% Consumer Goods.",
        "GER_POLY_SA_TT": "SA premilitary training grants Recruitable Population (+[?GER.ger_sa_conscript_bonus|%2]) and faster Training ([?GER.ger_sa_train_bonus|%1]).",
        "GER_POLY_SPEER_TT": "Speer's Council boosts Factory Output (+[?GER.ger_speer_ic_bonus|%1]), Efficiency Cap (+[?GER.ger_speer_cap_bonus|%1]), and Construction Speed (+[?GER.ger_speer_build_bonus|%1]).",
        "GER_polycratic_regime_dm": "Polycratic Regime Balance",
        "GER_poly_empower_generalstab": "Expand General Staff Authority",
        "GER_poly_expand_waffen_ss": "Raise Elite Waffen-SS Panzer Formation",
        "GER_poly_rsha_foreign_legions": "RSHA Foreign Volunteer Legions",
        "GER_poly_bormann_gauleiter_decree": "Party Chancellery & Gauleiter Mobilization",
        "GER_poly_sa_wehrertuechtigung": "SA Premilitary Training & Feldherrnhalle",
        "GER_poly_sa_second_revolution": "Alt-History: Proclaim the SA People's Army",
        "GER_poly_speer_ruestungswunder": "Speer's Central Armaments Commission",
        "GER_poly_fuehrer_arbitration": "Reich Chancellery Arbitration Summit",
        "GER_axis_establish_ordensstaat_burgund": "Proclaim SS-Ordensstaat Burgund",
        "OCC_SS_ORDENSSTAAT_BURGUND": "SS-Ordensstaat Burgund",
        "OCC_SS_ORDENSSTAAT_BURGUND_fascism": "SS-Ordensstaat Burgund",
        "GER_axis_british_isles_settlement": "New Order in the British Isles",
        "GER_axis_middle_east_oil_pact": "Operation Orient: Baghdad Oil Pact",
        "ITA_regia_riforma_dm": "Regia Riforma (Military Reform)",
        "ITA_axis_reform_binary_divisions": "Army Reform: Abolish Binary Divisions",
        "ITA_axis_mvsn_assault_legions": "Raise MVSN Camicie Nere Scelte Legions",
        "ITA_axis_modernize_regia_marina": "Mare Nostrum Naval Expansion",
        "ITA_axis_decima_mas_raid": "Decima Flottiglia MAS Harbor Raid",
        "ITA_decima_mas_triumph": "Decima MAS Triumph",
        "ENG_harbor_sabotaged_by_mas": "Harbor Sabotaged by Decima MAS",
        "ITA_axis_viceroyalty_of_egypt": "Establish Viceroyalty of Egypt & Suez",
        "EGY_ITA_PROTECTORATE": "Viceroyalty of Egypt",
        "EGY_ITA_PROTECTORATE_fascism": "Viceroyalty of Egypt",
        "ITA_axis_south_tyrol_accord": "Brenner Accord: Berlin-Rome Armaments",
        "JAP_axis_gozen_kaigi_category": "Gozen Kaigi: Imperial War Council",
        "JAP_gozen_kaigi_dm": "Imperial War Council Directive",
        "JAP_axis_convene_gozen_kaigi": "Convene Gozen Kaigi (Switch Strategy)",
        "JAP_axis_establish_far_east_protectorate": "Far East Protectorate Kyokutō & North Sakhalin",
        "FER_JAP_KYOKUTO": "Kyokutō Protectorate",
        "FER_JAP_KYOKUTO_fascism": "Kyokutō Protectorate",
        "JAP_axis_proclaim_azad_hind": "Proclaim Provisional Government Azad Hind",
        "JAP_azad_hind_offensive": "Azad Hind Liberation Offensive",
        "JAP_axis_southern_resource_extraction": "Palembang & Balikpapan Oil Exploitation",
        "AXIS_tripartite_council_category": "Tripartite Pact War Council",
        "AXIS_unlock_special_templates_human": "Unlock Special & Militia Templates",
        "AXIS_yanagi_submarine_exchange": "Operation Yanagi: Submarine Tech Exchange",
        "GER_yanagi_rubber_shipments": "Yanagi Rubber Shipments",
        "JAP_yanagi_german_blueprints": "Yanagi German Blueprints",
        "AXIS_berlin_rome_armaments_commission": "Steel Pact Armaments Commission",
        "AXIS_steel_pact_staff_idea": "Steel Pact Armaments Commission",
        "AXIS_seventieth_meridian_treaty": "70th Meridian Eurasian Partition Treaty",
        "AXIS_triumphant_new_order": "Tripartite New Order",
        "axis_overhaul.1.t": "Arbitration in the New Reich Chancellery",
        "axis_overhaul.1.desc": "The leaders of the Wehrmacht, SS, NSDAP, SA, and Armaments Council convene to settle jurisdictional rivalries.",
        "axis_overhaul.1.a": "Reconcile all pillars of the Reich (+12 Loyalty each)",
        "axis_overhaul.1.b": "Back the Wehrmacht and Speer's Technocrats",
        "axis_overhaul.1.c": "Back the SS and Party Chancellery",
        "axis_overhaul.2.t": "Speer's Armaments Miracle",
        "axis_overhaul.2.desc": "Standardized production lines under the Armaments Ministry yield a fresh industrial surplus.",
        "axis_overhaul.2.a": "Commission 2 Military Factories immediately",
        "axis_overhaul.2.b": "Accelerate Armor & Industry research",
        "axis_overhaul.3.t": "Order State of Burgundy Proclaimed",
        "axis_overhaul.3.desc": "Beneath fortified medieval towers in Dijon, an autonomous SS frontier buffer state is established across eastern France.",
        "axis_overhaul.3.a": "The western marches are secured.",
        "axis_overhaul.4.t": "Decima MAS Manned Torpedo Raid",
        "axis_overhaul.4.desc": "Italian naval commandos penetrate British harbor defenses under cover of night, crippling capital ships at anchor.",
        "axis_overhaul.4.a": "Mare Nostrum belongs to Rome!",
        "axis_overhaul.5.t": "Imperial Conference (Gozen Kaigi)",
        "axis_overhaul.5.desc": "The Imperial General Headquarters and Zaibatsu present three grand strategic doctrines before the Throne.",
        "axis_overhaul.5.a": "Nanshin-ron: Southern Naval & Pacific Offensive",
        "axis_overhaul.5.b": "Hokushin-ron: Siberian Continental Offensive",
        "axis_overhaul.5.c": "Zaibatsu Total Mobilization: Maximum War Output",
        "axis_overhaul.6.t": "Operation Yanagi Rendezvous",
        "axis_overhaul.6.desc": "German and Japanese long-range submarines rendezvous at sea, exchanging jet/armor blueprints for strategic rubber and torpedoes.",
        "axis_overhaul.6.a": "The Tripartite Pact spans the oceans.",
    }

    for lang, d in (("german", v2_de), ("english", v2_en)):
        out = mod_dir / "localisation" / lang / f"zz_axis_v2_l_{lang}.yml"
        out.parent.mkdir(parents=True, exist_ok=True)
        lines = [f"l_{lang}:"] + [f' {k}:0 "{v}"' for k, v in d.items()]
        out.write_bytes(b"\xef\xbb\xbf" + ("\n".join(lines) + "\n").encode("utf-8"))

    # Clean-room Historical Party / Country / Faction names across 36+ nations (DE + EN)
    hist_de = {
        "GER_fascism_party": "NSDAP",
        "GER_fascism_party_long": "Nationalsozialistische Deutsche Arbeiterpartei",
        "GER_neutrality_party": "DNVP",
        "GER_neutrality_party_long": "Deutschnationale Volkspartei",
        "GER_democratic_party": "Zentrum",
        "GER_democratic_party_long": "Deutsche Zentrumspartei",
        "GER_communism_party": "KPD",
        "GER_communism_party_long": "Kommunistische Partei Deutschlands",
        "GER_fascism": "Deutsches Reich",
        "GER_fascism_DEF": "das Deutsche Reich",
        "GER_greater_german_reich_fascism": "Großdeutsches Reich",
        "GER_greater_german_reich_fascism_DEF": "das Großdeutsche Reich",
        "ITA_fascism_party": "PNF",
        "ITA_fascism_party_long": "Partito Nazionale Fascista",
        "ITA_democratic_party": "PPI",
        "ITA_democratic_party_long": "Partito Popolare Italiano",
        "ITA_communism_party": "PCI",
        "ITA_communism_party_long": "Partito Comunista Italiano",
        "ITA_neutrality_party": "Haus Savoyen",
        "ITA_fascism": "Regno d'Italia",
        "ITA_fascism_DEF": "das Königreich Italien",
        "JAP_fascism_party": "Taisei Yokusankai",
        "JAP_fascism_party_long": "Taisei Yokusankai (Gesellschaft zur Unterstützung der Kaiserlichen Herrschaft)",
        "JAP_democratic_party": "Rikken Minseitō",
        "JAP_neutrality_party": "Kōdōha / Hofregierung",
        "JAP_communism_party": "Nihon Kyōsantō",
        "JAP_fascism": "Dai-Nippon Teikoku",
        "JAP_fascism_DEF": "das Großjapanische Kaiserreich",
        "SOV_communism_party": "WKP(B)",
        "SOV_communism_party_long": "Allunions-Kommunistische Partei (Bolschewiki)",
        "SOV_neutrality_party": "Weiße Bewegung / Allrussische Union",
        "ENG_democratic_party": "Conservative Party",
        "ENG_fascism_party": "BUF",
        "ENG_fascism_party_long": "British Union of Fascists",
        "ENG_communism_party": "CPGB",
        "ENG_neutrality_party": "Haus Windsor",
        "USA_democratic_party": "Democratic Party",
        "USA_fascism_party": "Silver Legion",
        "USA_communism_party": "CPUSA",
        "USA_neutrality_party": "America First Committee",
        "FRA_democratic_party": "Front Populaire",
        "FRA_fascism_party": "PPF",
        "FRA_fascism_party_long": "Parti Populaire Français",
        "FRA_communism_party": "PCF",
        "FRA_neutrality_party": "Action Française",
        "HUN_fascism_party": "Pfeilkreuzler",
        "HUN_fascism_party_long": "Nyilaskeresztes Párt",
        "HUN_neutrality_party": "Regentschaftsrat Horthy",
        "HUN_democratic_party": "FKGP",
        "HUN_communism_party": "KMP",
        "ROM_fascism_party": "Eiserne Garde",
        "ROM_fascism_party_long": "Mișcarea Legionară (Garda de Fier)",
        "ROM_democratic_party": "PNȚ",
        "ROM_neutrality_party": "Königliches Haus Hohenzollern-Sigmaringen",
        "ROM_communism_party": "PCR",
        "BUL_fascism_party": "Zveno / NSM",
        "BUL_neutrality_party": "Haus Sachsen-Coburg-Gotha",
        "BUL_communism_party": "BKP",
        "FIN_neutrality_party": "Kokoomus / Verteidigungsrat",
        "FIN_fascism_party": "IKL",
        "FIN_democratic_party": "SDP / Maalaisliitto",
        "FIN_communism_party": "SKP",
        "SPR_fascism_party": "FET y de las JONS",
        "SPR_democratic_party": "Frente Popular",
        "SPR_neutrality_party": "CEDA / Monarchisten",
        "SPR_communism_party": "PCE",
        "SPA_fascism_party": "FET y de las JONS",
        "POR_neutrality_party": "União Nacional (Estado Novo)",
        "POR_fascism_party": "MNS",
        "POL_neutrality_party": "Sanacja (BBWR / OZON)",
        "POL_fascism_party": "ONR-Falanga",
        "POL_democratic_party": "PSL / PPS",
        "POL_communism_party": "KPP",
        "YUG_neutrality_party": "Jugoslawische Radikale Union (JRZ)",
        "YUG_fascism_party": "ZBOR",
        "YUG_communism_party": "KPJ",
        "GRE_neutrality_party": "Regime des 4. August (Metaxas)",
        "GRE_fascism_party": "EEE",
        "GRE_communism_party": "KKE",
        "TUR_neutrality_party": "CHP (Kemalisten)",
        "TUR_fascism_party": "Bozkurtlar / Pan-Turkisten",
        "TUR_communism_party": "TKP",
        "CHI_neutrality_party": "Kuomintang (KMT)",
        "PRC_communism_party": "KP Chinas (KPCh)",
        "MAN_fascism_party": "Kyōwakai (Mandschukuo)",
        "CAN_democratic_party": "Liberal Party of Canada",
        "AST_democratic_party": "Australian Labor / UAP",
        "SAF_democratic_party": "United Party",
        "NZL_democratic_party": "New Zealand Labour Party",
        "RAJ_democratic_party": "Indian National Congress",
        "HOL_democratic_party": "RKSP / ARP",
        "HOL_fascism_party": "NSB",
        "BEL_democratic_party": "Katholische Union",
        "BEL_fascism_party": "Rex / VNV",
        "SWE_democratic_party": "SAP",
        "NOR_democratic_party": "Arbeiderpartiet",
        "NOR_fascism_party": "Nasjonal Samling",
        "DEN_democratic_party": "Socialdemokratiet",
        "DEN_fascism_party": "DNSAP",
        "AUS_neutrality_party": "Vaterländische Front",
        "AUS_fascism_party": "NSDAP-Österreich",
        "CZE_democratic_party": "Agrarpartei / ČSNS",
        "CZE_fascism_party": "Vlajka",
        "SWI_democratic_party": "FDP / Bundesrat",
        "BRA_neutrality_party": "Aliança Liberal / Estado Novo",
        "BRA_fascism_party": "Ação Integralista Brasileira",
        "ARG_neutrality_party": "Concordancia",
        "MEX_neutrality_party": "PNR / PRM",
        "Axis": "Dreimächtepakt (Achse)",
        "FACTION_NAME_GER_fascism": "Dreimächtepakt (Achse)",
        "FACTION_NAME_GER_none": "Dreimächtepakt (Achse)",
        "Allies": "Alliierte Mächte",
        "Comintern": "Komintern",
        "daitoa_kyoeiken": "Großostasiatische Wohlstandssphäre",
        "italy_empire_faction": "Novus Imperium Romanum",
    }
    hist_en = {
        "GER_fascism_party": "NSDAP",
        "GER_fascism_party_long": "Nationalsozialistische Deutsche Arbeiterpartei",
        "GER_neutrality_party": "DNVP",
        "GER_neutrality_party_long": "Deutschnationale Volkspartei",
        "GER_democratic_party": "Zentrum",
        "GER_democratic_party_long": "Deutsche Zentrumspartei",
        "GER_communism_party": "KPD",
        "GER_communism_party_long": "Kommunistische Partei Deutschlands",
        "GER_fascism": "Deutsches Reich",
        "GER_fascism_DEF": "the German Reich",
        "GER_greater_german_reich_fascism": "Großdeutsches Reich",
        "GER_greater_german_reich_fascism_DEF": "the Greater German Reich",
        "ITA_fascism_party": "PNF",
        "ITA_fascism_party_long": "Partito Nazionale Fascista",
        "ITA_democratic_party": "PPI",
        "ITA_democratic_party_long": "Partito Popolare Italiano",
        "ITA_communism_party": "PCI",
        "ITA_communism_party_long": "Partito Comunista Italiano",
        "ITA_neutrality_party": "House of Savoy",
        "ITA_fascism": "Regno d'Italia",
        "ITA_fascism_DEF": "the Kingdom of Italy",
        "JAP_fascism_party": "Taisei Yokusankai",
        "JAP_fascism_party_long": "Imperial Rule Assistance Association",
        "JAP_democratic_party": "Rikken Minseitō",
        "JAP_neutrality_party": "Kōdōha / Imperial Court",
        "JAP_communism_party": "Japanese Communist Party",
        "JAP_fascism": "Empire of Japan",
        "JAP_fascism_DEF": "the Empire of Japan",
        "SOV_communism_party": "VKP(b)",
        "SOV_communism_party_long": "All-Union Communist Party (Bolsheviks)",
        "SOV_neutrality_party": "White Movement",
        "ENG_democratic_party": "Conservative Party",
        "ENG_fascism_party": "BUF",
        "ENG_fascism_party_long": "British Union of Fascists",
        "ENG_communism_party": "CPGB",
        "ENG_neutrality_party": "House of Windsor",
        "USA_democratic_party": "Democratic Party",
        "USA_fascism_party": "Silver Legion",
        "USA_communism_party": "CPUSA",
        "USA_neutrality_party": "America First Committee",
        "FRA_democratic_party": "Front Populaire",
        "FRA_fascism_party": "PPF",
        "FRA_fascism_party_long": "Parti Populaire Français",
        "FRA_communism_party": "PCF",
        "FRA_neutrality_party": "Action Française",
        "HUN_fascism_party": "Arrow Cross",
        "HUN_fascism_party_long": "Nyilaskeresztes Párt",
        "HUN_neutrality_party": "Horthy Regency",
        "HUN_democratic_party": "FKGP",
        "HUN_communism_party": "KMP",
        "ROM_fascism_party": "Iron Guard",
        "ROM_fascism_party_long": "Garda de Fier",
        "ROM_democratic_party": "PNȚ",
        "ROM_neutrality_party": "House of Hohenzollern-Sigmaringen",
        "ROM_communism_party": "PCR",
        "BUL_fascism_party": "Zveno / NSM",
        "BUL_neutrality_party": "House of Saxe-Coburg-Gotha",
        "BUL_communism_party": "BKP",
        "FIN_neutrality_party": "Kokoomus / Defense Council",
        "FIN_fascism_party": "IKL",
        "FIN_democratic_party": "SDP / Agrarian League",
        "FIN_communism_party": "SKP",
        "SPR_fascism_party": "FET y de las JONS",
        "SPR_democratic_party": "Frente Popular",
        "SPR_neutrality_party": "CEDA / Monarchists",
        "SPR_communism_party": "PCE",
        "SPA_fascism_party": "FET y de las JONS",
        "POR_neutrality_party": "União Nacional (Estado Novo)",
        "POR_fascism_party": "MNS",
        "POL_neutrality_party": "Sanacja (BBWR / OZON)",
        "POL_fascism_party": "ONR-Falanga",
        "POL_democratic_party": "PSL / PPS",
        "POL_communism_party": "KPP",
        "YUG_neutrality_party": "Yugoslav Radical Union (JRZ)",
        "YUG_fascism_party": "ZBOR",
        "YUG_communism_party": "KPJ",
        "GRE_neutrality_party": "4th of August Regime (Metaxas)",
        "GRE_fascism_party": "EEE",
        "GRE_communism_party": "KKE",
        "TUR_neutrality_party": "CHP (Kemalists)",
        "TUR_fascism_party": "Pan-Turkists",
        "TUR_communism_party": "TKP",
        "CHI_neutrality_party": "Kuomintang (KMT)",
        "PRC_communism_party": "Chinese Communist Party",
        "MAN_fascism_party": "Concordia Association (Kyōwakai)",
        "CAN_democratic_party": "Liberal Party of Canada",
        "AST_democratic_party": "Australian Labor / UAP",
        "SAF_democratic_party": "United Party",
        "NZL_democratic_party": "New Zealand Labour Party",
        "RAJ_democratic_party": "Indian National Congress",
        "HOL_democratic_party": "RKSP / ARP",
        "HOL_fascism_party": "NSB",
        "BEL_democratic_party": "Catholic Union",
        "BEL_fascism_party": "Rex / VNV",
        "SWE_democratic_party": "SAP",
        "NOR_democratic_party": "Arbeiderpartiet",
        "NOR_fascism_party": "Nasjonal Samling",
        "DEN_democratic_party": "Socialdemokratiet",
        "DEN_fascism_party": "DNSAP",
        "AUS_neutrality_party": "Fatherland Front",
        "AUS_fascism_party": "NSDAP-Austria",
        "CZE_democratic_party": "Agrarian Party / ČSNS",
        "CZE_fascism_party": "Vlajka",
        "SWI_democratic_party": "FDP / Federal Council",
        "BRA_neutrality_party": "Aliança Liberal / Estado Novo",
        "BRA_fascism_party": "Ação Integralista Brasileira",
        "ARG_neutrality_party": "Concordancia",
        "MEX_neutrality_party": "PNR / PRM",
        "Axis": "Tripartite Pact (Axis)",
        "FACTION_NAME_GER_fascism": "Tripartite Pact (Axis)",
        "FACTION_NAME_GER_none": "Tripartite Pact (Axis)",
        "Allies": "Allied Powers",
        "Comintern": "Comintern",
        "daitoa_kyoeiken": "Greater East Asia Co-Prosperity Sphere",
        "italy_empire_faction": "Novus Imperium Romanum",
    }

    for lang, d in (("german", hist_de), ("english", hist_en)):
        rep = mod_dir / "localisation" / lang / "replace" / f"zz_axis_historical_names_l_{lang}.yml"
        rep.parent.mkdir(parents=True, exist_ok=True)
        lines = [f"l_{lang}:"] + [f' {k}:0 "{v}"' for k, v in d.items()]
        rep.write_bytes(b"\xef\xbb\xbf" + ("\n".join(lines) + "\n").encode("utf-8"))
