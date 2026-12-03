#!/usr/bin/env python3
"""Unified mod builder for 'Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen' (HOI4 v1.20.*)."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

from mod_parts.albania_focus import write_albania_focus_tree
from mod_parts.axis_overhaul_systems import (
    MICROSTATE_PASSIVE_TAGS,
    write_axis_div_limiter,
    write_axis_game_rules,
    write_axis_v2_localisation,
)
from mod_parts.consolidated_map_data import CONSOLIDATED_STATE_OWNERS
from mod_parts.endonyms_and_loc import write_endonym_scripted_effects, write_localisation
from mod_parts.eu_diplomacy import write_eu_diplomacy_system
from mod_parts.focuses_and_decisions import (
    write_all_decisions,
    write_cosmetic_tags_and_flags,
    write_country_leader_traits_and_alb_char,
    write_ger_events,
    write_ita_events,
    write_overlord_colored_autonomies,
    write_patched_ger_scripted_triggers,
    write_patched_ger_vanilla_decisions,
    write_patched_italy_focus_and_event,
    write_patched_wuw_germany_and_denmark,
)
from mod_parts.mio_queues import (
    MIO_META_QUEUES,
    validate_mio_queues,
    write_patched_mio_organizations,
    write_persisted_mio_queues,
)
from mod_parts.states_and_buildings import generate_buildings_txt, write_custom_states
from validate_repo import GENERATED_DIRS, validate_repo

TOOLS_DIR = Path(__file__).resolve().parent
MOD_DIR = TOOLS_DIR.parent
sys.path.insert(0, str(MOD_DIR / "bridge"))

ELIMINATED_TAGS = [
    "ARG", "BHU", "BOL", "BRM", "CHL", "COG", "COL", "COS", "CUB", "DOM",
    "ECU", "ELS", "GSM", "GUA", "HAI", "HON", "ICE", "JOR", "KHM", "KUW",
    "LEB", "LIB", "MAL", "NEP", "NIC", "NXM", "NZL", "OMA", "PAL", "PAN", "PAR",
    "PRU", "SAF", "SYR", "TAN", "URG", "VEN", "YEM",
    "SHX", "XSM", "YUN", "GXC", "GDC", "HBC", "SND", "SIC", "XIC", "MEN",
]
DISABLED_TAGS = [
    "LUX", "BRA", "IRE", "EST", "LAT", "LIT", "IRQ", "PER", "SAU", "AFG",
    "AFA", "MEX", "CAN", "AST", "PHI", "INS", "TIB", "SWI", "TUR", "MON", "SIK",
]
ALL_ARMY_UNIT_IDS = [
    "cavalry", "camelry", "motorized", "armored_car", "mechanized",
    "garrison", "suppression", "paratroopers", "mountaineers", "marines",
    "armor", "light_armor", "heavy_armor", "medium_armor", "modern_armor",
    "infantry",
]
CORE_COLLECTOR_TAGS = {"BRA", "MEX", "AST", "SAU", "TIB", "MON", "SIK", "XSM", "DEN", "CHI", "MAN"}
COLONIAL_COLLECTOR_TAGS = {"ENG", "FRA", "BEL", "RAJ"}


def _find_matching_brace(text: str, open_pos: int) -> int:
    assert text[open_pos] == "{"
    n = len(text)
    i = open_pos + 1
    depth = 1
    in_quote = False
    while i < n and depth > 0:
        ch = text[i]
        if in_quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_quote = False
        elif ch == "#":
            nl = text.find("\n", i)
            i = n if nl == -1 else nl + 1
            continue
        elif ch == '"':
            in_quote = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise RuntimeError(f"Unclosed brace starting at {open_pos}")


def discover_game_and_docs(explicit_game: Path | None, explicit_docs: Path | None) -> tuple[Path, Path | None]:
    """Locate vanilla HOI4 install and user Paradox documents directory cleanly across OSes."""
    from install_mod import discover_docs_dirs, discover_game_dir

    game_dir = explicit_game or (Path(os.environ["HOI4_GAME_DIR"]) if os.environ.get("HOI4_GAME_DIR") else discover_game_dir())
    if game_dir is None or not (game_dir / "history" / "states").exists():
        raise FileNotFoundError(
            "Vanilla Hearts of Iron IV folder not found. Pass --game-dir <path> or set HOI4_GAME_DIR."
        )
    docs_dir = explicit_docs
    if docs_dir is None:
        cands = discover_docs_dirs()
        docs_dir = cands[0] if cands else None
    return game_dir, docs_dir


def write_defines() -> None:
    """Smooth camera zoom/height defines + AI interval optimizations."""
    out = MOD_DIR / "common" / "defines" / "zz_pve_perf_defines.lua"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "NDefines.NCountry.EVENT_PROCESS_OFFSET = 30\n"
        "NDefines.NAI.AI_UPDATE_ROLES_FREQUENCY_HOURS = 96\n"
        "NDefines.NAI.UPDATE_SUPPLY_MOTORIZATION_FREQUENCY_HOURS = 104\n"
        "NDefines_Graphics.NFrontend.CAMERA_MIN_HEIGHT = 28.0\n"
        "NDefines_Graphics.NFrontend.CAMERA_MAX_HEIGHT = 3500.0\n"
        "NDefines_Graphics.NGraphics.CAMERA_ZOOM_SPEED = 50\n"
        "NDefines_Graphics.NGraphics.CAMERA_ZOOM_KEY_SCALE = 0.02\n"
        "NDefines_Graphics.NGraphics.CAMERA_ZOOM_SPEED_DISTANCE_MULT = 15.0\n",
        encoding="utf-8",
    )


def write_focus_tree() -> None:
    """Inert 1-node focus tree assigned safely at runtime (never has_game_rule at boot)."""
    out = MOD_DIR / "common" / "national_focus" / "zz_pve_disabled_focus.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        """focus_tree = {
\tid = pve_disabled_focus

\tcountry = {
\t\tfactor = 0
\t}

\tdefault = no
\treset_on_civilwar = no

\tfocus = {
\t\tid = pve_passive_state_focus
\t\ticon = GFX_goal_generic_neutrality_focus
\t\tx = 5
\t\ty = 1
\t\tcost = 10
\t\tavailable = { always = no }
\t\tcompletion_reward = {}
\t}
}
""",
        encoding="utf-8",
    )


def write_patched_germany_focus(game_dir: Path) -> None:
    src = game_dir / "common" / "national_focus" / "germany.txt"
    dst = MOD_DIR / "common" / "national_focus" / "germany.txt"
    dst.parent.mkdir(parents=True, exist_ok=True)
    raw = src.read_text(encoding="utf-8-sig", errors="ignore")

    danzig_id = raw.find("id = GER_danzig_or_war")
    assert danzig_id != -1
    danzig_focus_open = raw.rfind("{", 0, danzig_id)
    danzig_focus_close = _find_matching_brace(raw, danzig_focus_open)
    danzig_block = raw[danzig_focus_open : danzig_focus_close + 1]
    target_threat = "add_named_threat = { threat = 5 name = GER_danzig_or_war }"
    danzig_patched = danzig_block.replace(target_threat, target_threat + "\n\t\t\tadd_state_core = 86", 1)
    danzig_patched = danzig_patched.replace("remove_state_claim = 86", "add_state_core = 86", 1)
    raw = raw[:danzig_focus_open] + danzig_patched + raw[danzig_focus_close + 1 :]

    rom_id = raw.find("id = GER_subjugate_romanian_economy")
    assert rom_id != -1
    rom_focus_open = raw.rfind("{", 0, rom_id)
    rom_focus_close = _find_matching_brace(raw, rom_focus_open)
    rom_block = raw[rom_focus_open : rom_focus_close + 1]
    rom_avail_m = re.search(r"\bavailable\s*=\s*\{", rom_block)
    rom_av_close = _find_matching_brace(rom_block, rom_avail_m.end() - 1)
    new_rom_avail = """available = {
\t\t\tis_subject = no
\t\t\tROM = {
\t\t\t\texists = yes
\t\t\t\tis_subject = no
\t\t\t\thas_full_control_of_state = 46
\t\t\t\tNOT = { has_war_with = ROOT }
\t\t\t\tOR = { is_in_faction = no is_in_faction_with = ROOT }
\t\t\t}
\t\t}"""
    rom_block = rom_block[: rom_avail_m.start()] + new_rom_avail + rom_block[rom_av_close + 1 :]
    rom_cr_m = re.search(r"\bcompletion_reward\s*=\s*\{", rom_block)
    rom_cr_close = _find_matching_brace(rom_block, rom_cr_m.end() - 1)
    new_rom_cr = """completion_reward = {
\t\t\tif = {
\t\t\t\tlimit = { ROM = { exists = yes is_subject = no NOT = { has_war_with = ROOT } } }
\t\t\t\tpuppet = ROM
\t\t\t\tif = {
\t\t\t\t\tlimit = { is_faction_leader = yes ROM = { NOT = { is_in_faction_with = ROOT } } }
\t\t\t\t\tadd_to_faction = ROM
\t\t\t\t}
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { 46 = { is_owned_and_controlled_by = ROM } }
\t\t\t\tROM = { give_resource_rights = { receiver = ROOT state = 46 resources = { oil } } }
\t\t\t}
\t\t\tROM = {
\t\t\t\tif = { limit = { NOT = { has_idea = GER_align_romania } } add_ideas = GER_align_romania }
\t\t\t\tadd_offsite_building = { type = industrial_complex level = 2 }
\t\t\t}
\t\t}"""
    rom_block = rom_block[: rom_cr_m.start()] + new_rom_cr + rom_block[rom_cr_close + 1 :]
    raw = raw[:rom_focus_open] + rom_block + raw[rom_focus_close + 1 :]

    dst.write_text(raw, encoding="utf-8")


def write_ideas() -> None:
    out = MOD_DIR / "common" / "ideas" / "zz_pve_clean_map_ideas.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        """ideas = {
\tcountry = {
\t\tpve_disabled_country_spirit = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_neutrality_drift_bonus
\t\t\tmodifier = {
\t\t\t\tconscription_factor = -1.0
\t\t\t\ttraining_time_factor = 10.0
\t\t\t\tindustrial_capacity_factory = -2.0
\t\t\t\tindustrial_capacity_dockyard = -2.0
\t\t\t\tconsumer_goods_factor = 2.0
\t\t\t\tproduction_speed_buildings_factor = -2.0
\t\t\t\tresearch_speed_factor = -2.0
\t\t\t\tai_get_ally_desire_factor = -1000
\t\t\t\tai_join_ally_desire_factor = -1000
\t\t\t\tai_call_ally_desire_factor = -1000
\t\t\t\tsend_volunteer_size = -20
\t\t\t}
\t\t}

\t\tpve_usa_no_allies_spirit = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_democratic_drift_bonus
\t\t\tmodifier = {
\t\t\t\tai_join_ally_desire_factor = -1000
\t\t\t\tai_get_ally_desire_factor = -1000
\t\t\t}
\t\t}

\t\talb_pve_oil_boom_idea = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_exploit_mines
\t\t\tmodifier = {
\t\t\t\tconsumer_goods_factor = -0.05
\t\t\t\tfuel_gain_factor = 0.15
\t\t\t}
\t\t}

\t\talb_pve_academy_spirit = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_research_bonus
\t\t\tmodifier = {
\t\t\t\tresearch_speed_factor = 0.05
\t\t\t}
\t\t}

\t\talb_pve_skanderbeg_legacy = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_infantry_bonus
\t\t\tmodifier = {
\t\t\t\tarmy_core_defence_factor = 0.10
\t\t\t\tconscription = 0.015
\t\t\t}
\t\t}

\t\talb_pve_bashkimi_kombetar_idea = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_morale_bonus
\t\t\tmodifier = {
\t\t\t\tpolitical_power_factor = 0.15
\t\t\t\tindustrial_capacity_factory = 0.10
\t\t\t\tconscription = 0.02
\t\t\t}
\t\t}

\t\talb_pve_mountain_army_idea = {
\t\t\tallowed = { always = yes }
\t\t\tallowed_civil_war = { always = yes }
\t\t\tremoval_cost = -1
\t\t\tpicture = generic_army_war_college
\t\t\tmodifier = {
\t\t\t\tsupply_consumption_factor = -0.10
\t\t\t\tattrition = -0.10
\t\t\t\tarmy_org_factor = 0.05
\t\t\t}
\t\t}
\t}
}
""",
        encoding="utf-8",
    )


def write_on_actions(consolidated: list[tuple[int, str]]) -> None:
    out = MOD_DIR / "common" / "on_actions" / "zz_pve_clean_map_on_actions.txt"
    out.parent.mkdir(parents=True, exist_ok=True)

    startup_lines: list[str] = [
        "\t\t\tif = { limit = { has_game_rule = { rule = AXIS_RULE_AI_DIV_CAP option = STRICT_PERF } } set_global_flag = axis_cap_strict_perf }",
        "\t\t\tif = { limit = { has_game_rule = { rule = AXIS_RULE_AI_DIV_CAP option = VANILLA_UNLIMITED } } set_global_flag = axis_cap_vanilla_unlimited }",
        "\t\t\tif = { limit = { has_game_rule = { rule = AXIS_RULE_WORLD_MAP option = CONSOLIDATED_CLEAN_MAP } } set_global_flag = axis_map_clean_consolidated }",
        "\t\t\tif = { limit = { has_game_rule = { rule = AXIS_RULE_WORLD_MAP option = FULL_VANILLA_MAP } } set_global_flag = axis_map_full_vanilla }",
        "\t\t\tif = { limit = { has_game_rule = { rule = AXIS_RULE_USA_DIPLOMACY option = ISOLATED_USA } } set_global_flag = axis_usa_isolated }",
        "\t\t\tif = { limit = { has_game_rule = { rule = AXIS_RULE_EASTER_EGGS option = HISTORICAL_ONLY } } set_global_flag = axis_easter_eggs_off }",
        "\t\t\tif = { limit = { has_game_rule = { rule = COP_RULE_STANDALONE_DIPLO option = BRIDGE_ONLY } } set_global_flag = cop_bridge_only }",
        "\t\t\tGER = { set_variable = { eu_diplo_partner = ITA } eu_init_or_reset_deal = yes }",
        "\t\t\tITA = { set_variable = { eu_diplo_partner = GER } eu_init_or_reset_deal = yes }",
        "\t\t\tJAP = { set_variable = { eu_diplo_partner = GER } eu_init_or_reset_deal = yes }",
        "\t\t\tif = {",
        "\t\t\t\tlimit = { has_global_flag = axis_map_clean_consolidated }",
    ]
    for sid, new_owner in consolidated:
        startup_lines.append(
            f"\t\t\t\tif = {{ limit = {{ {sid} = {{ NOT = {{ is_owned_by = {new_owner} }} }} }} {new_owner} = {{ transfer_state = {sid} }} }}"
        )
        if new_owner in COLONIAL_COLLECTOR_TAGS:
            startup_lines.append(
                f"\t\t\t\t{sid} = {{ if = {{ limit = {{ NOT = {{ is_core_of = {new_owner} }} }} set_compliance = 85 set_resistance = 0 }} }}"
            )
        elif new_owner in CORE_COLLECTOR_TAGS:
            startup_lines.append(f"\t\t\t\t{sid} = {{ add_core_of = {new_owner} }}")

    for tag in ELIMINATED_TAGS:
        startup_lines.append(f"\t\t\t\t{tag} = {{ delete_unit = {{ disband = yes }} }}")
    for tag in DISABLED_TAGS:
        startup_lines.extend(
            [
                f"\t\t\t\t{tag} = {{",
                "\t\t\t\t\tif = {",
                "\t\t\t\t\t\tlimit = { is_ai = yes }",
                "\t\t\t\t\t\tset_country_flag = axis_clean_map_disabled_flag",
                "\t\t\t\t\t\tdelete_unit = { disband = yes }",
                "\t\t\t\t\t\tcountry_lock_all_division_template = yes",
                "\t\t\t\t\t\tadd_ideas = pve_disabled_country_spirit",
                "\t\t\t\t\t\tload_focus_tree = { tree = pve_disabled_focus keep_completed = no }",
                "\t\t\t\t\t}",
                "\t\t\t\t}",
            ]
        )

    startup_lines.extend(
        [
            "\t\t\t\tBRA = { set_cosmetic_tag = BRA_PVE_SUEDAMERIKA }",
            "\t\t\t\tMEX = { set_cosmetic_tag = MEX_PVE_MITTELAMERIKA }",
            "\t\t\t}",
            "\t\t\tif = {",
            "\t\t\t\tlimit = { has_global_flag = axis_usa_isolated }",
            "\t\t\t\tUSA = { if = { limit = { is_ai = yes } add_ideas = pve_usa_no_allies_spirit set_rule = { can_join_factions = no } } }",
            "\t\t\t}",
            "\t\t\tevery_country = {",
            "\t\t\t\taxis_update_country_div_cap = yes",
            "\t\t\t\tif = {",
            "\t\t\t\t\tlimit = { is_ai = no }",
            "\t\t\t\t\tif = {",
            "\t\t\t\t\t\tlimit = { NOT = { has_variable = eu_diplo_partner } }",
            "\t\t\t\t\t\trandom_other_country = { limit = { is_major = yes } PREV = { set_variable = { eu_diplo_partner = PREV } } }",
            "\t\t\t\t\t\teu_init_or_reset_deal = yes",
            "\t\t\t\t\t}",
            "\t\t\t\t\tset_variable = { cop_chancellery_btn_frame = 1 }",
            "\t\t\t\t\tset_variable = { cop_unread_count = 0 }",
            "\t\t\t\t\tcop_log_world_tick = yes",
            '\t\t\t\t\tlog = "<<COP_SESSION_START>>|player=[THIS.GetTag]|date=[GetDateText]"',
            "\t\t\t\t}",
            "\t\t\t}",
            "\t\t\tGER = { pve_refresh_all_endonyms = yes }",
        ]
    )

    content = (
        "on_actions = {\n"
        "\ton_startup = {\n"
        "\t\teffect = {\n"
        + "\n".join(startup_lines)
        + "\n\t\t}\n"
        "\t}\n"
        "\ton_weekly = {\n"
        "\t\teffect = {\n"
        "\t\t\tif = {\n"
        "\t\t\t\tlimit = { is_ai = no }\n"
        "\t\t\t\tcop_log_world_tick = yes\n"
        "\t\t\t}\n"
        "\t\t}\n"
        "\t}\n"
        "\ton_release_as_puppet = {\n"
        "\t\teffect = {\n"
        "\t\t\tevery_country = { limit = { is_ai = no } cop_log_world_tick = yes }\n"
        "\t\t}\n"
        "\t}\n"
        "\ton_puppet = {\n"
        "\t\teffect = {\n"
        "\t\t\tevery_country = { limit = { is_ai = no } cop_log_world_tick = yes }\n"
        "\t\t}\n"
        "\t}\n"
        "\ton_liberate = {\n"
        "\t\teffect = {\n"
        "\t\t\tevery_country = { limit = { is_ai = no } cop_log_world_tick = yes }\n"
        "\t\t}\n"
        "\t}\n"
        "\ton_annex = {\n"
        "\t\teffect = {\n"
        "\t\t\tevery_country = { limit = { is_ai = no } cop_log_world_tick = yes }\n"
        "\t\t}\n"
        "\t}\n"
        "\ton_monthly = {\n"
        "\t\teffect = {\n"
        "\t\t\taxis_update_country_div_cap = yes\n"
        "\t\t\tif = { limit = { is_ai = no } cop_monthly_standalone_ai_pulse = yes }\n"
        "\t\t\tif = { limit = { original_tag = GER } pve_refresh_all_endonyms = yes }\n"
        "\t\t}\n"
        "\t}\n"
        "\ton_declare_war = {\n"
        "\t\teffect = {\n"
        '\t\t\tlog = "<<COP_WORLD_EVENT>>|type=war_declared|actor=[ROOT.GetTag]|target=[FROM.GetTag]|date=[GetDateText]"\n'
        "\t\t}\n"
        "\t}\n"
        "\ton_capitulation_immediate = {\n"
        "\t\teffect = {\n"
        '\t\t\tlog = "<<COP_WORLD_EVENT>>|type=capitulation|loser=[ROOT.GetTag]|winner=[FROM.GetTag]|date=[GetDateText]"\n'
        "\t\t}\n"
        "\t}\n"
        "\ton_join_faction = {\n"
        "\t\teffect = {\n"
        '\t\t\tlog = "<<COP_WORLD_EVENT>>|type=join_faction|actor=[ROOT.GetTag]|leader=[FROM.GetTag]|date=[GetDateText]"\n'
        "\t\t\tif = {\n"
        "\t\t\t\tlimit = { has_global_flag = axis_usa_isolated original_tag = USA is_ai = yes is_in_faction_with = ENG }\n"
        "\t\t\t\tleave_faction = yes\n"
        "\t\t\t}\n"
        "\t\t}\n"
        "\t}\n"
        "\ton_state_control_changed = {\n"
        "\t\teffect = {\n"
        "\t\t\tFROM.FROM = { pve_apply_state_endonyms = yes }\n"
        "\t\t}\n"
        "\t}\n"
        "}\n"
    )
    out.write_text(content, encoding="utf-8")


def write_descriptor() -> None:
    desc = (
        'version="3.3.1"\n'
        'picture="thumbnail.png"\n'
        "tags={\n"
        '\t"Gameplay"\n'
        '\t"Historical"\n'
        '\t"Alternative History"\n'
        '\t"Map"\n'
        '\t"Utilities"\n'
        "}\n"
        'name="Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen"\n'
        'supported_version="1.20.*"\n'
    )
    (MOD_DIR / "descriptor.mod").write_text(desc, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build unified Konzert der Mächte (Concert of Powers) v3.3.1 HOI4 mod at repo root.")
    parser.add_argument("--game-dir", type=Path, default=None, help="Path to Vanilla Hearts of Iron IV directory.")
    parser.add_argument("--docs-dir", type=Path, default=None, help="Path to Paradox HOI4 user documents directory.")
    parser.add_argument("--install-local", action="store_true", help="Also write local HOI4 launcher .mod + MIO preset.")
    args = parser.parse_args()

    game_dir, docs_dir = discover_game_and_docs(args.game_dir, args.docs_dir)

    for gd in GENERATED_DIRS:
        p = MOD_DIR / gd
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True, exist_ok=True)
    for fn in ("descriptor.mod", "thumbnail.png"):
        fp = MOD_DIR / fn
        if fp.exists():
            fp.unlink()

    merged_mios = validate_mio_queues(game_dir)

    write_custom_states(game_dir, MOD_DIR)
    generate_buildings_txt(game_dir, MOD_DIR)
    write_defines()
    write_focus_tree()
    write_albania_focus_tree(MOD_DIR)
    write_patched_germany_focus(game_dir)
    write_patched_ger_scripted_triggers(game_dir, MOD_DIR)
    write_patched_ger_vanilla_decisions(game_dir, MOD_DIR)
    write_patched_wuw_germany_and_denmark(game_dir, MOD_DIR)
    write_patched_italy_focus_and_event(game_dir, MOD_DIR)
    write_overlord_colored_autonomies(game_dir, MOD_DIR)
    write_country_leader_traits_and_alb_char(game_dir, MOD_DIR)
    write_ideas()
    write_axis_game_rules(MOD_DIR)
    write_axis_div_limiter(MOD_DIR, ALL_ARMY_UNIT_IDS)
    write_all_decisions(MOD_DIR)
    write_ger_events(MOD_DIR)
    write_ita_events(MOD_DIR)
    write_cosmetic_tags_and_flags(game_dir, MOD_DIR)
    write_eu_diplomacy_system(MOD_DIR, game_dir=game_dir)
    write_endonym_scripted_effects(MOD_DIR)
    write_on_actions(CONSOLIDATED_STATE_OWNERS)
    mio_count = write_patched_mio_organizations(game_dir, MOD_DIR, merged_mios)
    write_localisation(MOD_DIR)
    write_axis_v2_localisation(MOD_DIR)
    write_descriptor()

    if args.install_local:
        from install_mod import install_mod_descriptor

        installed_mod = install_mod_descriptor(docs_dir=docs_dir)
        if docs_dir is not None:
            write_persisted_mio_queues(docs_dir)
        print(f"Installed local launcher descriptor -> {installed_mod}")

    validate_repo(MOD_DIR, game_dir=game_dir)
    mod_state_files = list((MOD_DIR / "history" / "states").glob("*.txt"))
    new_states = sum(1 for p in mod_state_files if int(p.name.split("-", 1)[0].strip()) > 1081)
    total_states = 1081 + new_states
    print(
        f"BUILD_OK v3.3.1 total_states={total_states} mod_state_files={len(mod_state_files)} "
        f"state_1085_provs=[6913, 9809] mios={mio_count}"
    )


if __name__ == "__main__":
    main()
