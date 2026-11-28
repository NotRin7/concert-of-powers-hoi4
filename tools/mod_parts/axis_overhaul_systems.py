"""Concert of Powers v3.0.1 systems: Game Rules, Factory AI Limiter, Template Unlocker & Historical Names."""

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


def write_axis_v2_localisation(mod_dir: Path) -> None:
    """Write German & English localisation for Game Rules plus clean historical country/party/faction names."""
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
        "AXIS_RULE_EASTER_ON": "Aktiviert (inkl. König Arian I.)",
        "AXIS_RULE_EASTER_ON_DESC": "Aktiviert alle besonderen Alt-History-Entscheidungen und Easter-Eggs.",
        "AXIS_RULE_EASTER_OFF": "Nur historisch-immersiv (Standard)",
        "AXIS_RULE_EASTER_OFF_DESC": "Blendet Easter-Egg-Entscheidungen (wie König Arian I. von Albanien) standardmäßig aus.",
        "COP_RULE_STANDALONE_DIPLO_NAME": "In-Game KI-Depeschen (Ohne Python-Bridge)",
        "COP_RULE_STANDALONE_ON": "Aktiviert (Empfohlen)",
        "COP_RULE_STANDALONE_ON_DESC": "Auch ohne gestartete KI-API-Bridge senden KI-Nationen proaktive diplomatische Angebote direkt im Spiel (schaltet automatisch stumm, sobald die Live-Bridge aktiv ist).",
        "COP_RULE_STANDALONE_BRIDGE": "Nur über Live KI-API Bridge",
        "COP_RULE_STANDALONE_BRIDGE_DESC": "Deaktiviert die eingebauten Clausewitz-Depeschen, falls du ausschließlich über das externe In-Game-Staatskanzlei-Overlay spielst.",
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
        "AXIS_RULE_EASTER_ON": "Enabled (incl. King Arian I)",
        "AXIS_RULE_EASTER_ON_DESC": "Enables all custom bonus alt-history decisions and easter eggs.",
        "AXIS_RULE_EASTER_OFF": "Historical Immersion Only (Default)",
        "AXIS_RULE_EASTER_OFF_DESC": "Hides easter-egg decisions such as King Arian I of Albania by default.",
        "COP_RULE_STANDALONE_DIPLO_NAME": "In-Game AI Dispatches (Without Python Bridge)",
        "COP_RULE_STANDALONE_ON": "Enabled (Recommended)",
        "COP_RULE_STANDALONE_ON_DESC": "AI nations send proactive diplomatic offers inside pure HOI4 even without running the external LLM API bridge (auto-silenced once Live Bridge connects).",
        "COP_RULE_STANDALONE_BRIDGE": "Live KI-API Bridge Only",
        "COP_RULE_STANDALONE_BRIDGE_DESC": "Disables built-in Clausewitz dispatches when playing exclusively with the external AI Chancellery overlay.",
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
