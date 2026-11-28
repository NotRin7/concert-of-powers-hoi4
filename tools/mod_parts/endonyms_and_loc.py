"""Dynamic German/Albanian/Italian/Finnish endonyms and German localisation."""

from __future__ import annotations

from pathlib import Path

# (state_id, default_ger_name_in_loc, {lang: state_name}, [(vp_id, {lang: vp_name})])
# Note: Only explicit language overrides listed per state; other controllers trigger reset_state_name/reset_province_name!
ENDONYM_SPECS: list[tuple[int, dict[str, str], list[tuple[int, dict[str, str]]]]] = [
    # Greater Albania & Italy / Balkans
    (44, {"ALB": "Shqipëria Qendrore", "ITA": "Albania Centrale"}, [
        (9914, {"ALB": "Tiranë", "ITA": "Tirana"}),
        (11767, {"ALB": "Vlorë", "ITA": "Valona"}),
        (13255, {"ALB": "Durrës", "ITA": "Durazzo"}),
        (6900, {"ALB": "Korçë", "ITA": "Corizza"}),
    ]),
    (805, {"ALB": "Epiri i Veriut", "ITA": "Epiro Settentrionale"}, [
        (914, {"ALB": "Gjirokastër", "ITA": "Argirocastro"}),
    ]),
    (934, {"ALB": "Shkodër", "ITA": "Scutari"}, [
        (9780, {"ALB": "Shkodër", "ITA": "Scutari"}),
    ]),
    (802, {"ALB": "Kosova", "ITA": "Cossovo"}, [
        (6940, {"ALB": "Prishtinë", "ITA": "Pristina"}),
        (9849, {"ALB": "Prizren", "ITA": "Prizren"}),
    ]),
    (970, {"ALB": "Dibra", "ITA": "Dibra"}, [
        (833, {"ALB": "Dibër", "ITA": "Dibra"}),
        (867, {"ALB": "Tetovë", "ITA": "Tetovo"}),
    ]),
    (1085, {"ALB": "Ulqini & Podgorica", "ITA": "Dulcigno-Podgorica"}, [
        (9809, {"ALB": "Podgoricë", "ITA": "Podgorizza"}),
    ]),
    (1086, {"ALB": "Shkupi", "ITA": "Scopie"}, [
        (3882, {"ALB": "Shkup", "ITA": "Scopie"}),
    ]),
    (1084, {"ALB": "Çamëria", "ITA": "Giannina"}, [
        (3914, {"ALB": "Janinë", "ITA": "Giannina"}),
    ]),
    (1083, {"ALB": "Korfuzi", "ITA": "Corfù"}, [
        (10203, {"ALB": "Korfuz", "ITA": "Corfù"}),
    ]),
    # Italy / Germany Alpine & Adriatic
    (39, {"GER": "Südtirol", "ITA": "Alto Adige"}, [
        (11598, {"GER": "Bozen", "ITA": "Bolzano"}),
    ]),
    (850, {"GER": "Trient", "ITA": "Trentino"}, [
        (9598, {"GER": "Trient", "ITA": "Trento"}),
    ]),
    (736, {"GER": "Adriatisches Küstenland", "ITA": "Venezia Giulia"}, [
        (6626, {"GER": "Triest", "ITA": "Trieste"}),
    ]),
    (852, {"GER": "Istrien", "ITA": "Istria"}, [
        (11564, {"GER": "Pflaum", "ITA": "Fiume"}),
    ]),
    (102, {"GER": "Untersteiermark", "ITA": "Stiria Inferiore"}, [
        (665, {"GER": "Marburg an der Drau", "ITA": "Marburgo"}),
    ]),
    (853, {"GER": "Oberkrain", "ITA": "Provincia di Lubiana"}, [
        (9627, {"GER": "Laibach", "ITA": "Lubiana"}),
    ]),
    (103, {"GER": "Dalmatien", "ITA": "Dalmazia"}, [
        (6889, {"GER": "Ragusa", "ITA": "Ragusa"}),
        (3924, {"GER": "Spalato", "ITA": "Spalato"}),
    ]),
    (163, {"GER": "Zara", "ITA": "Zara"}, [
        (3943, {"GER": "Zara", "ITA": "Zara"}),
    ]),
    (105, {"GER": "Montenegro", "ITA": "Cattaro-Montenegro"}, [
        (9821, {"GER": "Kotor", "ITA": "Cattaro"}),
    ]),
    (846, {"GER": "Tessin", "ITA": "Ticino"}, [
        (9600, {"GER": "Lauis", "ITA": "Lugano"}),
    ]),
    # Italian Western / Mediterranean
    (1, {"GER": "Korsika", "ITA": "Corsica"}, [
        (3838, {"GER": "Ajaccio", "ITA": "Aiaccio"}),
    ]),
    (735, {"GER": "Savoyen", "ITA": "Savoia-Nizza"}, [
        (778, {"GER": "Annecy", "ITA": "Annecy"}),
        (9909, {"GER": "Nizza", "ITA": "Nizza"}),
    ]),
    (851, {"GER": "Var", "ITA": "Tolone"}, [
        (911, {"GER": "Toulon", "ITA": "Tolone"}),
    ]),
    (21, {"GER": "Bouches-du-Rhône", "ITA": "Provenza"}, [
        (11834, {"GER": "Marseille", "ITA": "Marsiglia"}),
    ]),
    (32, {"GER": "Alpen", "ITA": "Alpi Occidentali"}, [
        (3768, {"GER": "Grenoble", "ITA": "Grenoble"}),
    ]),
    (458, {"ITA": "Tunisia"}, [
        (11969, {"ITA": "Tunisi"}),
        (9994, {"ITA": "Biserta"}),
        (11921, {"ITA": "Sfax"}),
    ]),
    (116, {"ITA": "Malta"}, [
        (12003, {"ITA": "La Valletta"}),
    ]),
    (177, {"ITA": "Isole Baleari"}, [
        (9793, {"ITA": "Palma di Maiorca"}),
    ]),
    # German East, Bohemia, West, North & Crimea
    (86, {"GER": "Wartheland"}, [(6558, {"GER": "Posen"})]),
    (762, {"GER": "Ostoberschlesien"}, [(6464, {"GER": "Kattowitz"})]),
    (87, {"GER": "Litzmannstadt"}, [(9508, {"GER": "Litzmannstadt"})]),
    (98, {"GER": "Zichenau-Schröttersburg"}, [(3230, {"GER": "Schröttersburg"})]),
    (97, {"GER": "Bezirk Bialystok"}, [
        (11301, {"GER": "Bialystok"}),
        (3254, {"GER": "Sudauen"}),
    ]),
    (814, {"GER": "Sudauen"}, [(11312, {"GER": "Mariampol"})]),
    (9, {"GER": "Böhmen"}, [
        (11542, {"GER": "Prag"}),
        (6418, {"GER": "Pilsen"}),
        (9569, {"GER": "Tabor"}),
    ]),
    (75, {"GER": "Mähren"}, [
        (3569, {"GER": "Brünn"}),
        (6562, {"GER": "Olmütz"}),
    ]),
    (72, {"GER": "Teschener Schlesien"}, []),
    (1090, {"GER": "Südlothringen"}, [
        (11516, {"GER": "Nanzig"}),
        (3560, {"GER": "Sedan"}),
    ]),
    (980, {"GER": "Westardennen"}, [(9418, {"GER": "Arel"})]),
    (1089, {"GER": "Eupen-Malmedy"}, [(3488, {"GER": "Eupen"})]),
    (1087, {"GER": "Südlimburg"}, [(11562, {"GER": "Maastricht"})]),
    (1088, {"GER": "Ostholland-Geldern"}, [(9363, {"GER": "Arnheim"})]),
    (6, {"GER": "Flandern"}, [
        (516, {"GER": "Brüssel"}),
        (6560, {"GER": "Gent"}),
        (3576, {"GER": "Kortrijk"}),
    ]),
    (977, {"GER": "Antwerpen"}, [
        (6598, {"GER": "Antwerpen"}),
        (13068, {"GER": "Löwen"}),
    ]),
    (34, {"GER": "Wallonien"}, [
        (11519, {"GER": "Lüttich"}),
        (3516, {"GER": "Namür"}),
        (9536, {"GER": "Charleroi"}),
    ]),
    (29, {"GER": "Südflandern-Artois"}, [
        (575, {"GER": "Dünkirchen"}),
        (11483, {"GER": "Ryssel"}),
        (11548, {"GER": "Kales"}),
    ]),
    (912, {"GER": "Nordschleswig"}, [(13258, {"GER": "Sonderburg"})]),
    (137, {"GER": "Gotenland"}, [
        (3686, {"GER": "Theoderichshafen"}),
        (705, {"GER": "Gotenburg"}),
        (9680, {"GER": "Kertsch"}),
        (6704, {"GER": "Jalta"}),
    ]),
    (195, {"GER": "Ingermanland", "FIN": "Inkeri"}, [
        (3151, {"GER": "Sankt Petersburg", "FIN": "Pietari"}),
    ]),
    (925, {"FIN": "Ruija"}, []),
]

GER_CTRL_TRIGGER = (
    "OR = { original_tag = GER tag = RKN tag = RKB tag = RKO tag = RKU tag = RKM tag = RKG tag = RKH "
    "AND = { tag = CRI has_cosmetic_tag = CRI_SS_ORDENSSTAAT } }"
)


def _lang_trigger(lang: str) -> str:
    if lang == "GER":
        return f"controller = {{ {GER_CTRL_TRIGGER} }}"
    if lang == "ALB":
        return "controller = { original_tag = ALB }"
    if lang == "ITA":
        return "controller = { original_tag = ITA }"
    if lang == "FIN":
        return "controller = { original_tag = FIN }"
    raise ValueError(lang)


def write_endonym_scripted_effects(mod_dir: Path) -> None:
    """Create common/scripted_effects/zz_pve_endonyms.txt."""
    out = mod_dir / "common" / "scripted_effects" / "zz_pve_endonyms.txt"
    out.parent.mkdir(parents=True, exist_ok=True)

    state_branches: list[str] = []
    refresh_lines: list[str] = []

    for sid, st_names, vps in ENDONYM_SPECS:
        refresh_lines.append(f"\t{sid} = {{ pve_apply_state_endonyms = yes }}")
        all_langs = list(st_names.keys())
        branch_parts: list[str] = []
        for idx, lang in enumerate(all_langs):
            kw = "if" if idx == 0 else "else_if"
            vp_sets = [
                f"\t\t\t\tset_province_name = {{ id = {pid} name = PVE_VP_{pid}_{lang} }}"
                for pid, vmap in vps
                if lang in vmap
            ]
            vp_block = (
                "\n\t\t\tcontroller = {\n" + "\n".join(vp_sets) + "\n\t\t\t}"
                if vp_sets
                else ""
            )
            branch_parts.append(
                f"\t\t{kw} = {{\n"
                f"\t\t\tlimit = {{ {_lang_trigger(lang)} }}\n"
                f"\t\t\tset_state_name = PVE_ST_{sid}_{lang}"
                f"{vp_block}\n"
                f"\t\t}}"
            )
        reset_vps = [f"\t\t\t\treset_province_name = {pid}" for pid, _ in vps]
        reset_vp_block = (
            "\n\t\t\tcontroller = {\n" + "\n".join(reset_vps) + "\n\t\t\t}"
            if reset_vps
            else ""
        )
        branch_parts.append(
            f"\t\telse = {{\n"
            f"\t\t\treset_state_name = yes"
            f"{reset_vp_block}\n"
            f"\t\t}}"
        )
        branches_joined = "\n".join(branch_parts)
        state_branches.append(
            f"\tIF = {{\n\t\tlimit = {{ state = {sid} }}\n{branches_joined}\n\t}}"
        )

    apply_fn = "pve_apply_state_endonyms = {\n" + "\n".join(state_branches) + "\n}\n"
    refresh_fn = "pve_refresh_all_endonyms = {\n" + "\n".join(refresh_lines) + "\n}\n"
    out.write_text(apply_fn + "\n" + refresh_fn, encoding="utf-8")


def write_localisation(mod_dir: Path) -> None:
    """Write German localisation and replace localisation with UTF-8 BOM."""
    entries: dict[str, str] = {
        # Base & passive
        "pve_disabled_country_spirit": "Passiver Performance-Staat",
        "pve_disabled_country_spirit_desc": "Dieser Staat ist für bessere Late-Game-Performance militärisch und politisch deaktiviert. Ressourcen bleiben für den Welthandel verfügbar.",
        "pve_usa_no_allies_spirit": "Isolationismus (Keine Alliierten)",
        "pve_usa_no_allies_spirit_desc": "Die Vereinigten Staaten treten dem alliierten Bündnis nicht bei.",
        "pve_passive_state_focus": "Passiver Status",
        "pve_passive_state_focus_desc": "Dieser Staat verfolgt keine aktiven Schwerpunkte, um die Spielgeschwindigkeit im Late-Game zu maximieren.",
        # New States 1082-1090 & VPs
        "STATE_1082": "Basel",
        "STATE_1083": "Korfu",
        "STATE_1084": "Ioannina",
        "STATE_1085": "Podgorica",
        "STATE_1086": "Skopje",
        "STATE_1087": "Maastricht",
        "STATE_1088": "Ostholland",
        "STATE_1089": "Eupen-Malmedy",
        "STATE_1090": "Nancy",
        "VICTORY_POINTS_3833": "Bitola",
        # GER decisions category & decisions (Historical / RP decrees & treaties)
        "GER_pve_reichsordnung_cat": "Führererlasse & Europäische Großraumordnung",
        "GER_pve_reichsordnung_cat_desc": "Historische Erlasse, Staatsverträge und Besatzungsordnungen zur Integration neuer Reichsgebiete, Verwaltung eroberter Ostgebiete sowie Neuordnung Europas mit den Achsenpartnern.",
        "GER_pve_core_katowice": "Führererlass über die Eingliederung Ostoberschlesiens",
        "GER_pve_core_katowice_desc": "Gliedert Kattowitz und das ostoberschlesische Industriegebiet vollständig als Kerngebiet in das Deutsche Reich ein.",
        "GER_pve_core_lodz_plock": "Ausbau des Reichsgaus Wartheland & Südostpreußens",
        "GER_pve_core_lodz_plock_desc": "Gliedert Litzmannstadt (Łódź) und Schröttersburg (Płock) als Kerngebiete in das Deutsche Reich ein.",
        "GER_pve_core_bialystok_suduva": "Eingliederung des Bezirks Bialystok & Sudauens",
        "GER_pve_core_bialystok_suduva_desc": "Gliedert den Bezirk Bialystok und Sūduva als Kerngebiete in Ostpreußen ein.",
        "GER_pve_give_zaolzie_to_protectorate": "Grenzregulierung an der Olsa: Übergabe Teschens an Prag",
        "GER_pve_give_zaolzie_to_protectorate_desc": "Übergibt das Olsagebiet (Teschen) vorübergehend an das Protektorat Böhmen und Mähren und schaltet die Germanisierung frei.",
        "GER_pve_germanize_bohemia_moravia": "Denkschrift zur Endgültigen Eingliederung Böhmen und Mährens",
        "GER_pve_germanize_bohemia_moravia_desc": "Integriert Böhmen, Mähren und Teschen innerhalb von 6 Monaten als direkte Reichsgaue (Kerngebiete) in das Deutsche Reich.",
        "GER_pve_core_slovenia": "CdZ-Gebiete Untersteiermark & Oberkrain heimholen",
        "GER_pve_core_slovenia_desc": "Gliedert Nordslowenien (Marburg) und Oberkrain (Laibach) als Kerngebiete in das Deutsche Reich ein.",
        "GER_pve_core_littoral_istria": "Operationszone Adriatisches Küstenland eingliedern",
        "GER_pve_core_littoral_istria_desc": "Gliedert Triest (Litorale) und Istrien als Kerngebiete direkt in das Deutsche Reich ein.",
        "GER_pve_core_south_tyrol": "Operationszone Alpenvorland heim ins Reich holen",
        "GER_pve_core_south_tyrol_desc": "Gliedert Südtirol (Bozen) und Trient als Kerngebiete in das Deutsche Reich ein.",
        "GER_pve_core_maastricht_ostholland": "Westgrenz-Erlass: Südlimburg & Geldern angliedern",
        "GER_pve_core_maastricht_ostholland_desc": "Gliedert Maastricht und Ostholland als deutsche Kerngebiete direkt in das Reich ein.",
        "GER_pve_core_ardennes": "Wiedervereinigung Altbelgiens und der Westardennen",
        "GER_pve_core_ardennes_desc": "Gliedert zusätzlich zu Eupen-Malmedy auch die restlichen Ardennen als Kerngebiet in das Deutsche Reich ein.",
        "GER_pve_core_nancy": "Rückgliederung Westlothringens und des Maas-Vorfelds",
        "GER_pve_core_nancy_desc": "Gliedert Nancy und Sedan (Maas-Vorfeld) als deutsche Kerngebiete direkt in das Reich ein.",
        "GER_pve_seize_nordschleswig_bornholm": "Revision der Apenrader Grenze & Ostseestützpunkt Bornholm",
        "GER_pve_seize_nordschleswig_bornholm_desc": "Übernimmt Nordschleswig und Bornholm von Dänemark als deutsche Kerngebiete – noch vor der Besetzung Jütlands.",
        "GER_pve_reward_italy_vichy": "Römisch-Deutsches Waffenstillstandsprotokoll von Turin",
        "GER_pve_reward_italy_vichy_desc": "Holt Vichy-Frankreich in die Achse und übergibt Alpen, Bouches-du-Rhône, Var, Savoyen, Korsika, Tunesien, Gabès und Französisch-Somaliland an Italien.",
        "GER_pve_return_occupied_france_to_vichy": "Staatsvertrag von Montoire: Rückgabe der Nordzone an Vichy",
        "GER_pve_return_occupied_france_to_vichy_desc": "Überträgt die besetzten französischen Gebiete (Nord-, West- und Ostfrankreich inkl. Paris, Normandie, Bretagne und Aquitanien) zurück an Vichy-Frankreich als dessen Kerngebiete.",
        "GER_pve_bribe_franco": "Protokoll von Hendaye: Spanischer Kriegseintritt",
        "GER_pve_bribe_franco_desc": "Überredet Francisco Franco zum sofortigen Kriegseintritt auf Seiten der Achse im Austausch für Midi-Pyrénées und Pyrénées-Atlantiques (als Kerngebiete), 2 Zivilfabriken für ein Jahr, 1.000 Infanterieausrüstung, 500 Zusatzausrüstung und 100 Politische Macht.",
        "GER_pve_bribe_finland_finnmark": "Geheimprotokoll von Rovaniemi: Finnischer Achsenbeitritt",
        "GER_pve_bribe_finland_finnmark_desc": "Überträgt die nordnorwegische Provinz Finnmark (Ruija) als finnisches Kerngebiet an Helsinki und besiegelt den sofortigen Beitritt Finnlands zur Achse.",
        "GER_pve_establish_ss_ordensstaat_krim": "Führererlass über die Errichtung des SS-Ordensstaates Gotenland",
        "GER_pve_establish_ss_ordensstaat_krim_desc": "Errichtet auf der Halbinsel Krim unter Reichsführer-SS Heinrich Himmler den eigenständigen SS-Ordensstaat Gotenland.",
        "GER_pve_fate_of_leningrad": "Weisung über die Zukunft von Sankt Petersburg & Ingermanland",
        "GER_pve_fate_of_leningrad_desc": "Entscheidet nach dem Sieg im Osten über die Zugehörigkeit Leningrads: Deutsches Reich, RK Moskowien oder Großfinnland.",
        "GER_pve_reward_bulgaria_balkans": "Wiener Balkan-Schiedsspruch: Großbulgarische Gebietsabtretung",
        "GER_pve_reward_bulgaria_balkans_desc": "Übergibt besetzte bulgarische Anspruchsgebiete (Mazedonien, Südserbien und Westthrakien) als Kerngebiete an Bulgarien.",
        "GER_pve_form_gross_nordgermanisches_reich": "Proklamation des Groß-Nordgermanischen Reiches",
        "GER_pve_form_gross_nordgermanisches_reich_desc": "Vereint alle nordischen Völker – Schweden, Finnland, Norwegen, Dänemark, die Niederlande sowie Flandern und Antwerpen – als Kerngebiete unter dem Groß-Nordgermanischen Reich.",
        "GER_pve_tannenbaum_partition_tt": "Deutschland, Italien und Vichy-Frankreich erklären der Schweiz den Krieg. Bei Kapitulation geht das §YJura-Gebirge§! als Kerngebiet an Vichy-Frankreich, §YTessin§! als Kerngebiet an Italien sowie §YBasel§! und die übrige Schweiz als Kerngebiete an das Deutsche Reich.",
        # Leningrad Event
        "pve_ger_events.1.t": "Die Zukunft von Leningrad",
        "pve_ger_events.1.desc": "Mit dem Fall der Sowjetunion muss über die Zukunft Leningrads und Ingermanlands entschieden werden. Soll die Stadt direkt als Sankt Petersburg in das Deutsche Reich eingegliedert, dem Reichskommissariat Moskowien unterstellt oder an Finnland abgetreten werden?",
        "pve_ger_events.1.a": "Direkt als Sankt Petersburg in das Deutsche Reich eingliedern",
        "pve_ger_events.1.b": "Dem Reichskommissariat Moskowien unterstellen",
        "pve_ger_events.1.c": "An unseren finnischen Verbündeten abtreten",
        # ITA / ALB / BUL decisions
        "ITA_pve_imperium_cat": "Imperium Romanum & Krone Albaniens",
        "ITA_pve_imperium_cat_desc": "Dekrete zur Integration italienischer Irredenta- und Mittelmeergebiete sowie zur Neuordnung der albanischen Krone.",
        "ITA_pve_reward_good_friend_arian": "Einen guten Freund belohnen",
        "ITA_pve_reward_good_friend_arian_desc": "Krönt Arian Hashani zum König von Albanien und verbannt König Zogu I. an den römischen Exilhof (schaltet Zogu I. entweder als politischen Berater oder als Feldherrn für Italien frei).",
        "ITA_pve_recruit_exiled_king_zog": "Exilhof König Zogus I. in römische Dienste stellen",
        "ITA_pve_recruit_exiled_king_zog_desc": "Entscheidet über die künftige Rolle des abgedankten Königs Zogu I. im Dienst Italiens: entweder als politischer Berater am Hof oder als Feldherr (Feldmarschall) an der Front.",
        "pve_ita_events.1.t": "Die Rolle König Zogus I. im Römischen Dienst",
        "pve_ita_events.1.desc": "Nach der Krönung Arian Hashanis zum König von Albanien weilt der abgedankte Monarch Zogu I. am Hof in Rom. In welcher Stellung soll er dem Italienischen Imperium dienen?",
        "pve_ita_events.1.a": "Als Politischen Berater an den Hof berufen",
        "pve_ita_events.1.b": "Als Feldherrn (Feldmarschall) ins Oberkommando einsetzen",
        "ITA_pve_release_greater_albania": "Statut von Tirana: Regentschaft Großalbaniens errichten",
        "ITA_pve_release_greater_albania_desc": "Entlässt Albanien als italienisches Protektorat mitsamt seinen albanischen Kerngebieten.",
        "ITA_pve_cede_kosovo_debar_ulcinj_to_alb": "Dekret von Prizren: Kosovo, Dibra & Ulcinj vereinen",
        "ITA_pve_cede_kosovo_debar_ulcinj_to_alb_desc": "Übergibt die befreiten albanischen Gebiete Kosovo, Debar und Ulcinj-Podgorica an Albanien.",
        "ITA_pve_cede_skopje_to_alb": "Vardar-Protokoll: Übergabe von Shkup an Albanien",
        "ITA_pve_cede_skopje_to_alb_desc": "Übergibt Skopje (Shkup) als Kerngebiet an Albanien.",
        "ITA_pve_cede_ioannina_to_alb": "Befreiung von Çamëria: Übergabe Janinas an Albanien",
        "ITA_pve_cede_ioannina_to_alb_desc": "Übergibt Ioannina (Çamëria) als Kerngebiet an Albanien.",
        "ITA_pve_cede_corfu_to_alb": "Ionische Charta: Übergabe Korfus an die Krone Albaniens",
        "ITA_pve_cede_corfu_to_alb_desc": "Übergibt die Insel Korfu als Kerngebiet an Albanien.",
        "ITA_pve_core_corsica": "Rivendicazione Corsa: Heimkehr Korsikas nach Italien",
        "ITA_pve_core_corsica_desc": "Gliedert Korsika vollständig als italienisches Kerngebiet ein.",
        "ITA_pve_core_ticino": "Irredentismo Ticinese: Vereinigung der Italienischen Schweiz",
        "ITA_pve_core_ticino_desc": "Gliedert das italienischsprachige Tessin als Kerngebiet in Italien ein.",
        "ITA_pve_core_french_riviera_alps": "Trattato di Nizza: Eingliederung Savoyens, Nizzas & der Provence",
        "ITA_pve_core_french_riviera_alps_desc": "Gliedert Savoyen, Var (Toulon), Bouches-du-Rhône (Marseille) und Alpen als Kerngebiete in Italien ein.",
        "ITA_pve_core_tunisia": "Quarta Sponda: Provinz Karthago-Tunesien integrieren",
        "ITA_pve_core_tunisia_desc": "Gliedert Tunesien als Kerngebiet in das Italienische Imperium ein.",
        "ITA_pve_core_malta": "Croce di Malta: Ewige Vereinigung Maltas mit Rom",
        "ITA_pve_core_malta_desc": "Gliedert die Insel Malta als italienisches Kerngebiet ein.",
        "ITA_pve_core_balearics": "Dominio delle Baleari: Eingliederung der Balearen ins Mare Nostrum",
        "ITA_pve_core_balearics_desc": "Gliedert die Balearischen Inseln als italienisches Kerngebiet ein.",
        "ITA_pve_core_dalmatia_montenegro": "Governatorato di Dalmazia & Bocche di Cattaro integrieren",
        "ITA_pve_core_dalmatia_montenegro_desc": "Gliedert Dalmatien, Zara und Kotor-Montenegro als italienische Kerngebiete ein.",
        "BUL_pve_unification_cat": "Vermächtnis von San Stefano",
        "BUL_pve_unification_cat_desc": "Historische Eingliederung bulgarischer Gebiete in Mazedonien, Südserbien, Ägäis-Thrakien und Ostthrakien.",
        "BUL_pve_core_macedonia_serbia_thrace": "Vertrag von San Stefano: Makedonien & Ägäis-Thrakien vereinen",
        "BUL_pve_core_macedonia_serbia_thrace_desc": "Macht besetzte Teile von Mazedonien, Südserbien und Westthrakien zu bulgarischen Kerngebieten.",
        "BUL_pve_core_edirne": "Triumph von Odrin: Eingliederung Ostthrakiens",
        "BUL_pve_core_edirne_desc": "Gliedert Edirne (Odrin / Adrianopel) als Kerngebiet in Bulgarien ein.",
        # Custom traits & Hashani/Zog/Cosmetic locs
        "PVE_king_arian_hashani_trait": "Souverän des Hauses Hashani",
        "PVE_exiled_king_zog_advisor_trait": "Exilmonarch der Albaner",
        "pve_ita_king_zog_advisor": "König Zogu I. (Exilratgeber)",
        "ALB_KING_ARIAN_HASHANI_DESC": "Als enger Vertrauter und Verbündeter Roms wurde Arian Hashani zum König von Albanien gekrönt, um ein loyales und stabiles Großalbanien unter dem Schutz Italiens zu führen.",
        "ALB_KINGDOM_HASHANI": "Königreich Albanien",
        "ALB_KINGDOM_HASHANI_neutrality": "Königreich Albanien",
        "ALB_KINGDOM_HASHANI_fascism": "Königreich Albanien",
        "ALB_KINGDOM_HASHANI_DEF": "das Königreich Albanien",
        "ALB_KINGDOM_HASHANI_ADJ": "albanisch",
        # Cosmetic tags
        "GER_gross_nordgermanisches_reich": "Groß-Nordgermanisches Reich",
        "GER_gross_nordgermanisches_reich_fascism": "Groß-Nordgermanisches Reich",
        "GER_gross_nordgermanisches_reich_fascism_DEF": "das Groß-Nordgermanische Reich",
        "GER_gross_nordgermanisches_reich_DEF": "das Groß-Nordgermanische Reich",
        "GER_gross_nordgermanisches_reich_ADJ": "groß-nordgermanisch",
        "CRI_SS_ORDENSSTAAT": "SS-Ordensstaat Gotenland",
        "CRI_SS_ORDENSSTAAT_fascism": "SS-Ordensstaat Gotenland",
        "CRI_SS_ORDENSSTAAT_fascism_DEF": "der SS-Ordensstaat Gotenland",
        "CRI_SS_ORDENSSTAAT_DEF": "der SS-Ordensstaat Gotenland",
        "CRI_SS_ORDENSSTAAT_ADJ": "gotenländisch",
        "CRI_SS_ORDENSSTAAT_HIMMLER_DESC": "Reichsführer-SS Heinrich Himmler regiert den auf der Halbinsel Krim errichteten SS-Ordensstaat Gotenland.",
    }

    for ctag, cname, cadj in (
        ("BRA_PVE_SUEDAMERIKA", "Südamerika", "südamerikanisch"),
        ("MEX_PVE_MITTELAMERIKA", "Mittelamerika", "mittelamerikanisch"),
    ):
        entries[ctag] = cname
        entries[f"{ctag}_DEF"] = cname
        entries[f"{ctag}_ADJ"] = cadj
        for ideo in ("neutrality", "fascism", "democratic", "communism"):
            entries[f"{ctag}_{ideo}"] = cname
            entries[f"{ctag}_{ideo}_DEF"] = cname
            entries[f"{ctag}_{ideo}_ADJ"] = cadj

    for sid, st_names, vps in ENDONYM_SPECS:
        for lang, name in st_names.items():
            entries[f"PVE_ST_{sid}_{lang}"] = name
        for pid, vmap in vps:
            for lang, name in vmap.items():
                entries[f"PVE_VP_{pid}_{lang}"] = name

    out = mod_dir / "localisation" / "german" / "zz_pve_clean_map_l_german.yml"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["l_german:"] + [f' {k}:0 "{v}"' for k, v in entries.items()]
    out.write_bytes(b"\xef\xbb\xbf" + ("\n".join(lines) + "\n").encode("utf-8"))

    rep = mod_dir / "localisation" / "german" / "replace" / "zz_pve_replace_l_german.yml"
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep_lines = [
        "l_german:",
        ' GER_operation_tannenbaum:0 "Die Schweiz aufteilen"',
        ' GER_operation_tannenbaum_desc:0 "Deutschland, Italien und Vichy-Frankreich marschieren gemeinsam in die Schweiz ein und teilen sie nach der Kapitulation als Kerngebiete untereinander auf (Jura-Gebirge an Vichy-Frankreich, Tessin an Italien, Basel und die übrige Schweiz an das Deutsche Reich)."',
    ]
    rep_body = "\n".join(rep_lines) + "\n"
    rep.write_bytes(b"\xef\xbb\xbf" + rep_body.encode("utf-8"))

    # Mirror base v1 keys in English so Workshop English players never see raw keys
    en_entries = dict(entries)
    en_overrides = {
        "pve_disabled_country_spirit": "Passive Performance Microstate",
        "pve_disabled_country_spirit_desc": "Military and focus activity are disabled for this minor state to maximize late-game simulation speed while keeping resources available.",
        "pve_usa_no_allies_spirit": "Strict Atlantic Isolationism",
        "pve_usa_no_allies_spirit_desc": "The United States will not join European allied factions under the selected Game Rule.",
        "pve_passive_state_focus": "Passive Administration",
        "pve_passive_state_focus_desc": "This state does not run national focuses to preserve game speed.",
        "STATE_1083": "Corfu",
        "STATE_1085": "Podgorica",
        "STATE_1088": "East Holland",
        "GER_pve_reichsordnung_cat": "Führer Decrees & European Großraum Order",
        "GER_pve_reichsordnung_cat_desc": "Historical decrees, state treaties, and occupation directives for integrating Reich territories, organizing conquered lands, and reshaping Europe with Axis partners.",
        "GER_pve_core_katowice": "Integrate Eastern Upper Silesia (Kattowitz)",
        "GER_pve_core_lodz_plock": "Incorporate Wartheland & South East Prussia",
        "GER_pve_core_bialystok_suduva": "Incorporate Bialystok & Suwalki District",
        "GER_pve_give_zaolzie_to_protectorate": "Transfer Teschen to Bohemia-Moravia",
        "GER_pve_germanize_bohemia_moravia": "Final Integration of Bohemia and Moravia",
        "GER_pve_core_slovenia": "Integrate Lower Styria & Upper Carniola",
        "GER_pve_core_littoral_istria": "Integrate Adriatic Littoral & Istria",
        "GER_pve_core_south_tyrol": "Integrate South Tyrol & Trentino",
        "GER_pve_core_maastricht_ostholland": "Incorporate Maastricht & East Holland",
        "GER_pve_core_ardennes": "Incorporate Belgian Ardennes",
        "GER_pve_core_nancy": "Reincorporate West Lorraine (Nancy & Sedan)",
        "GER_pve_seize_nordschleswig_bornholm": "Reclaim North Schleswig & Bornholm",
        "GER_pve_reward_italy_vichy": "Turin Armistice Protocol with Vichy France",
        "GER_pve_return_occupied_france_to_vichy": "Treaty of Montoire: Return Northern France to Vichy",
        "GER_pve_bribe_franco": "Hendaye Protocol: Bring Spain into the Axis",
        "GER_pve_bribe_finland_finnmark": "Rovaniemi Secret Protocol: Cedar Finnmark to Finland",
        "GER_pve_establish_ss_ordensstaat_krim": "Establish SS-Ordensstaat Gotenland (Crimea)",
        "GER_pve_fate_of_leningrad": "Directive on the Future of Leningrad / St. Petersburg",
        "GER_pve_reward_bulgaria_balkans": "Vienna Balkan Arbitration: Cede Bulgarian Claims",
        "GER_pve_form_gross_nordgermanisches_reich": "Proclaim the Greater North Germanic Reich",
        "GER_pve_tannenbaum_partition_tt": "Germany, Italy, and Vichy France declare war on Switzerland and partition it into cores after capitulation.",
        "pve_ger_events.1.t": "The Future of Leningrad",
        "pve_ger_events.1.desc": "Following victory in the East, decide whether Ingermanland and St. Petersburg should be directly annexed into Germany, assigned to Reichskommissariat Moskowien, or ceded to Finland.",
        "pve_ger_events.1.a": "Annex directly into the German Reich as St. Petersburg",
        "pve_ger_events.1.b": "Assign to Reichskommissariat Moskowien",
        "pve_ger_events.1.c": "Cede Ingermanland to our Finnish allies",
        "ITA_pve_imperium_cat": "Imperium Romanum & Crown of Albania",
        "ITA_pve_imperium_cat_desc": "Decrees for Italian irredentist integration, military reform, Mediterranean operations, and Albanian administration.",
        "ITA_pve_reward_good_friend_arian": "Reward a Good Friend (King Arian I)",
        "ITA_pve_recruit_exiled_king_zog": "Determine King Zog's Role at the Roman Court",
        "pve_ita_events.1.t": "King Zog in Roman Service",
        "pve_ita_events.1.a": "Appoint as Political Advisor at Court",
        "pve_ita_events.1.b": "Commission as Field Marshal in the High Command",
        "ITA_pve_release_greater_albania": "Statute of Tirana: Establish Greater Albania",
        "ITA_pve_cede_kosovo_debar_ulcinj_to_alb": "Decree of Prizren: Transfer Kosovo, Debar & Ulcinj",
        "ITA_pve_cede_skopje_to_alb": "Vardar Protocol: Transfer Skopje to Albania",
        "ITA_pve_cede_ioannina_to_alb": "Treaty of Chameria: Transfer Ioannina to Albania",
        "ITA_pve_cede_corfu_to_alb": "Ionian Charter: Transfer Corfu to Albania",
        "ITA_pve_core_corsica": "Integrate Corsica",
        "ITA_pve_core_ticino": "Integrate Ticino",
        "ITA_pve_core_french_riviera_alps": "Treaty of Nice: Integrate Savoy, Nice & Provence",
        "ITA_pve_core_tunisia": "Quarta Sponda: Integrate Tunisia",
        "ITA_pve_core_malta": "Integrate Malta",
        "ITA_pve_core_balearics": "Integrate the Balearic Islands",
        "ITA_pve_core_dalmatia_montenegro": "Integrate Dalmatia & Cattaro",
        "BUL_pve_unification_cat": "Legacy of San Stefano",
        "BUL_pve_core_macedonia_serbia_thrace": "Unite Macedonia & Aegean Thrace",
        "BUL_pve_core_edirne": "Triumph of Odrin: Integrate Edirne",
        "BRA_PVE_SUEDAMERIKA": "South America",
        "MEX_PVE_MITTELAMERIKA": "Central America",
        "GER_gross_nordgermanisches_reich": "Greater North Germanic Reich",
        "CRI_SS_ORDENSSTAAT": "SS-Ordensstaat Gotenland",
    }
    en_entries.update(en_overrides)
    out_en = mod_dir / "localisation" / "english" / "zz_pve_clean_map_l_english.yml"
    out_en.parent.mkdir(parents=True, exist_ok=True)
    lines_en = ["l_english:"] + [f' {k}:0 "{v}"' for k, v in en_entries.items()]
    out_en.write_bytes(b"\xef\xbb\xbf" + ("\n".join(lines_en) + "\n").encode("utf-8"))

    rep_en = mod_dir / "localisation" / "english" / "replace" / "zz_pve_replace_l_english.yml"
    rep_en.parent.mkdir(parents=True, exist_ok=True)
    rep_en_lines = [
        "l_english:",
        ' GER_operation_tannenbaum:0 "Partition Switzerland"',
        ' GER_operation_tannenbaum_desc:0 "Germany, Italy, and Vichy France invade Switzerland and partition it into core states after capitulation."',
    ]
    rep_en.write_bytes(b"\xef\xbb\xbf" + ("\n".join(rep_en_lines) + "\n").encode("utf-8"))
