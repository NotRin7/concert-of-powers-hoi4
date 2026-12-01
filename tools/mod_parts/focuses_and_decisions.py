"""Patches for vanilla focuses/events/decisions plus custom GER/ITA/BUL decisions and events."""

from __future__ import annotations

import re
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

TGA_FLAG_SPECS: dict[str, tuple[int, int, int]] = {
    "": (82, 52, 8),
    "medium": (41, 26, 8),
    "small": (10, 7, 0),
}


def write_tga_flag(img: Image.Image, dst_path: Path, size_key: str) -> None:
    """Save uncompressed 32-bit BGRA TGA matching HOI4 large/medium/small flag specs."""
    width, height, desc = TGA_FLAG_SPECS[size_key]
    hdr = bytes([0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0]) + struct.pack("<HHBB", width, height, 32, desc)
    resized = img.convert("RGBA").resize((width, height), Image.Resampling.LANCZOS)
    if (desc & 0x20) == 0:
        resized = ImageOps.flip(resized)
    raw = resized.tobytes()
    out_px = bytearray(len(raw))
    out_px[0::4] = raw[2::4]
    out_px[1::4] = raw[1::4]
    out_px[2::4] = raw[0::4]
    out_px[3::4] = raw[3::4]
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(hdr + bytes(out_px))

SWISS_CORES_GER = [3, 151, 847, 1082]

GROSS_NORD_SWE = [38, 124, 138, 139, 140, 141, 666, 913, 915, 916, 917, 918, 919]
GROSS_NORD_FIN_REQ = [111, 145, 148, 149, 150, 926, 927, 928, 929, 930]
GROSS_NORD_FIN_ALL = [111, 145, 146, 147, 148, 149, 150, 722, 926, 927, 928, 929, 930]
GROSS_NORD_NOR_REQ = [110, 142, 143, 144, 920, 921, 922, 923, 924]
GROSS_NORD_NOR_ALL = GROSS_NORD_NOR_REQ + [914, 925]
GROSS_NORD_DEN_REQ = [37, 99, 910, 911, 912]
GROSS_NORD_DEN_ALL = GROSS_NORD_DEN_REQ + [100, 101, 337]
GROSS_NORD_HOL = [7, 35, 36, 1087, 1088]
GROSS_NORD_BEL = [6, 977, 1089]

GROSS_NORD_REQUIRED = (
    GROSS_NORD_SWE
    + GROSS_NORD_FIN_REQ
    + GROSS_NORD_NOR_REQ
    + GROSS_NORD_DEN_REQ
    + GROSS_NORD_HOL
    + GROSS_NORD_BEL
)
GROSS_NORD_ALL_STATES = (
    GROSS_NORD_SWE
    + GROSS_NORD_FIN_ALL
    + GROSS_NORD_NOR_ALL
    + GROSS_NORD_DEN_ALL
    + GROSS_NORD_HOL
    + GROSS_NORD_BEL
)


def find_matching_brace(text: str, open_pos: int) -> int:
    """Return index of '}' matching '{' at open_pos, ignoring comments and quotes."""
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


def _replace_named_block(text: str, name: str, new_body: str) -> str:
    m = re.search(rf"\b{re.escape(name)}\s*=\s*\{{", text)
    assert m, f"Block {name} not found"
    open_pos = m.end() - 1
    close_pos = find_matching_brace(text, open_pos)
    return text[: m.start()] + new_body + text[close_pos + 1 :]


def write_patched_ger_scripted_triggers(game_dir: Path, mod_dir: Path) -> None:
    """Patch GER_scripted_triggers.txt for RKB (excl 1089/1090/cored 980), RKU (all UKR minus 137), RKM (195)."""
    src = game_dir / "common" / "scripted_triggers" / "GER_scripted_triggers.txt"
    dst = mod_dir / "common" / "scripted_triggers" / "GER_scripted_triggers.txt"
    dst.parent.mkdir(parents=True, exist_ok=True)
    txt = src.read_text(encoding="utf-8-sig", errors="ignore")

    new_rku = """GER_is_RKU_state = {
\tis_core_of = UKR
\tNOT = { state = 137 }
\tNOT = {
\t\tAND = {
\t\t\tOR = {
\t\t\t\tstate = 73
\t\t\t\tstate = 80
\t\t\t\tstate = 766
\t\t\t}
\t\t\towner = {
\t\t\t\tNOT = { original_tag = GER }
\t\t\t\tNOT = { is_subject_of = GER }
\t\t\t\tis_in_faction_with = GER
\t\t\t}
\t\t}
\t}
}"""
    txt = _replace_named_block(txt, "GER_is_RKU_state", new_rku)

    new_rkb = """GER_is_RKB_state = {
\tOR = {
\t\tstate = 6
\t\tstate = 29
\t\tstate = 34
\t\tstate = 977
\t\tAND = {
\t\t\tstate = 980
\t\t\tNOT = { is_core_of = GER }
\t\t}
\t}
}"""
    txt = _replace_named_block(txt, "GER_is_RKB_state", new_rkb)

    rkm_match = re.search(r"\bGER_is_RKM_state\s*=\s*\{", txt)
    assert rkm_match, "GER_is_RKM_state not found"
    rkm_open = rkm_match.end() - 1
    rkm_close = find_matching_brace(txt, rkm_open)
    rkm_block = txt[rkm_match.start() : rkm_close + 1]
    assert "state = 195" in rkm_block, "state = 195 missing in GER_is_RKM_state"
    rkm_block = rkm_block.replace(
        "state = 195",
        "AND = { state = 195 NOT = { is_core_of = GER } NOT = { is_core_of = FIN } }",
        1,
    )
    txt = txt[: rkm_match.start()] + rkm_block + txt[rkm_close + 1 :]

    rkg_match = re.search(r"\bGER_is_RKG_state\s*=\s*\{", txt)
    assert rkg_match, "GER_is_RKG_state not found"
    rkg_open = rkg_match.end() - 1
    rkg_close = find_matching_brace(txt, rkg_open)
    rkg_block = txt[rkg_match.start() : rkg_close + 1]
    assert "state = 925" in rkg_block, "state = 925 missing in GER_is_RKG_state"
    rkg_block = rkg_block.replace(
        "state = 925",
        "AND = { state = 925 NOT = { is_core_of = FIN } }",
        1,
    )
    txt = txt[: rkg_match.start()] + rkg_block + txt[rkg_close + 1 :]
    dst.write_text(txt, encoding="utf-8")


def write_patched_ger_vanilla_decisions(game_dir: Path, mod_dir: Path) -> None:
    """Patch RKN/RKB/RKU/RKM decisions in common/decisions/GER.txt."""
    src = game_dir / "common" / "decisions" / "GER.txt"
    dst = mod_dir / "common" / "decisions" / "GER.txt"
    dst.parent.mkdir(parents=True, exist_ok=True)
    txt = src.read_text(encoding="utf-8-sig", errors="ignore")

    def _patch_dec(source: str, dec_name: str, fn) -> str:
        mm = re.search(rf"\b{dec_name}\s*=\s*\{{", source)
        assert mm, f"{dec_name} not found"
        cc = find_matching_brace(source, mm.end() - 1)
        return source[: mm.start()] + fn(source[mm.start() : cc + 1]) + source[cc + 1 :]

    def patch_rkn(b: str) -> str:
        b = b.replace("transfer_state_to = RKN", "transfer_state_to = RKN\n\t\t\t\t\tadd_core_of = RKN")
        return b.replace("add_claim_by = RKN", "add_core_of = RKN")

    def patch_rkb(b: str) -> str:
        b = re.sub(r"\s*980\s*=\s*\{\s*is_controlled_by_ROOT_or_subject\s*=\s*yes\s*\}", "", b, count=1)
        b = re.sub(r"\s*state\s*=\s*980\b", "", b, count=1)
        b = b.replace("transfer_state_to = RKB", "transfer_state_to = RKB\n\t\t\t\t\tadd_core_of = RKB", 1)
        return b.replace("add_claim_by = RKB", "add_core_of = RKB")

    def patch_rku(b: str) -> str:
        b = re.sub(r"\s*137\s*=\s*\{\s*is_controlled_by_ROOT_or_subject\s*=\s*yes\s*\}", "", b, count=1)
        b = b.replace("transfer_state_to = RKU", "transfer_state_to = RKU\n\t\t\t\t\tadd_core_of = RKU")
        b = b.replace("add_claim_by = RKU", "add_core_of = RKU")
        b = b.replace(
            "\t\t\t\t\t\tNOT = {\n\t\t\t\t\t\t\tOR = {\n\t\t\t\t\t\t\t\tis_owned_by = ROOT",
            "\t\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes\n\t\t\t\t\t\tNOT = {\n\t\t\t\t\t\t\tOR = {\n\t\t\t\t\t\t\t\tis_owned_by = ROOT",
            1,
        )
        target = "custom_effect_tooltip = generic_skip_one_line_tt\n\n\t\t\tcountry_event"
        assert target in b, "RKU end anchor not found"
        add_all_cores = (
            "every_state = {\n\t\t\t\tlimit = { is_core_of = UKR NOT = { state = 137 } }\n\t\t\t\tadd_core_of = RKU\n\t\t\t}\n\n\t\t\t"
        )
        return b.replace(target, add_all_cores + target, 1)

    def patch_rku_exp(b: str) -> str:
        b = b.replace("transfer_state_to = RKU", "transfer_state_to = RKU\n\t\t\t\t\tadd_core_of = RKU")
        return b.replace("add_claim_by = RKU", "add_core_of = RKU")

    def patch_rkg(b: str) -> str:
        b = re.sub(
            r"925\s*=\s*\{\s*is_controlled_by_ROOT_or_subject\s*=\s*yes\s*\}",
            "925 = { OR = { is_controlled_by_ROOT_or_subject = yes is_core_of = FIN } }",
            b,
            count=1,
        )
        b = b.replace("transfer_state_to = RKG", "transfer_state_to = RKG\n\t\t\t\t\tadd_core_of = RKG")
        b = b.replace("add_claim_by = RKG", "add_core_of = RKG")
        target = "custom_effect_tooltip = generic_skip_one_line_tt\n\n\t\t\tcountry_event"
        assert target in b, "RKG end anchor not found"
        add_all_cores = (
            "every_state = {\n\t\t\t\tlimit = { is_core_of = NOR NOT = { is_core_of = FIN } }\n\t\t\t\tadd_core_of = RKG\n\t\t\t}\n\n\t\t\t"
        )
        return b.replace(target, add_all_cores + target, 1)

    def patch_rna(b: str) -> str:
        target = "add_ideas = GER_german_controlled_reichskommissariat"
        assert target in b, "RNA end anchor not found"
        leader_block = (
            target
            + '\n\t\t\t\tcreate_country_leader = {\n'
            '\t\t\t\t\tname = "Theodor Seitz"\n'
            '\t\t\t\t\tpicture = GFX_portrait_GER_theodor_seitz\n'
            '\t\t\t\t\texpire = "1965.1.1"\n'
            '\t\t\t\t\tideology = nazism\n'
            '\t\t\t\t\ttraits = { GER_reichskommissar_trait }\n'
            '\t\t\t\t}'
        )
        return b.replace(target, leader_block, 1)

    def patch_rkm(b: str) -> str:
        return re.sub(
            r"195\s*=\s*\{\s*is_controlled_by_ROOT_or_subject\s*=\s*yes\s*\}",
            "195 = { OR = { is_controlled_by_ROOT_or_subject = yes is_core_of = FIN is_core_of = GER } }",
            b,
            count=1,
        )

    txt = _patch_dec(txt, "GER_reichskommissariat_norwegen", patch_rkg)
    txt = _patch_dec(txt, "GER_reichskommissariat_niederlande", patch_rkn)
    txt = _patch_dec(txt, "GER_reichskommissariat_belgien_nordfrankreich", patch_rkb)
    txt = _patch_dec(txt, "GER_reichskommissariat_ukraine", patch_rku)
    txt = _patch_dec(txt, "GER_expand_ukraine_adminsitrative_area", patch_rku_exp)
    txt = _patch_dec(txt, "GER_further_expand_ukraine_adminsitrative_area", patch_rku_exp)
    txt = _patch_dec(txt, "GER_reichskommissariat_moskowien", patch_rkm)
    txt = _patch_dec(txt, "GER_reichskommissariat_nordafrika", patch_rna)
    dst.write_text(txt, encoding="utf-8")


RK_HISTORICAL_LEADERS: dict[int, tuple[str, str, str, str]] = {
    1: ("RKB", "Josef Grohé", "GFX_portrait_GER_josef_grohe", "GER_reichskommissar_trait"),
    2: ("RKN", "Arthur Seyß-Inquart", "GFX_portrait_AUS_arthur_seyss_inquart", "GER_reichskommissar_trait"),
    3: ("RKG", "Josef Terboven", "GFX_portrait_NOR_josef_terboven", "GER_reichskommissar_trait"),
    4: ("RKU", "Erich Koch", "GFX_portrait_GER_erich_koch", "GER_reichskommissar_trait"),
    5: ("RKO", "Hinrich Lohse", "GFX_portrait_GER_hinrich_lohse", "GER_reichskommissar_trait"),
    6: ("RKK", "Arno Schickedanz", "GFX_portrait_GER_arno_schickedanz", "GER_reichskommissar_trait"),
    7: ("RKT", "Friedrich Schulz", "GFX_portrait_GER_friedrich_schulz", "GER_reichskommissar_trait"),
    8: ("RKM", "Siegfried Kasche", "GFX_portrait_GER_siegfried_kasche", "GER_reichskommissar_trait"),
    10: ("RKL", "Rüdiger von der Goltz", "GFX_portrait_POL_rudiger_von_der_goltz", "GER_reichskommissar_trait"),
    12: ("GEN", "Hans Frank", "GFX_portrait_GER_hans_frank", "GER_governor_general_trait"),
    13: ("RKH", "Konstantin von Neurath", "GFX_portrait_GER_konstantin_von_neurath", "GER_reichsprotektor_trait"),
    14: ("RKI", "Walter Warlimont", "GFX_portrait_GER_walter_warlimont", "GER_reichskommissar_trait"),
    15: ("RKC", "Edmund Glaise von Horstenau", "GFX_portrait_AUS_edmund_glaise_horstenau", "GER_reichskommissar_trait"),
    16: ("RGB", "Philipp von Hessen", "GFX_portrait_HES_philip_of_hesse", "GER_reichskommissar_trait"),
    18: ("RKA", "Heinrich Schnee", "GFX_portrait_GER_heinrich_schnee", "GER_reichskommissar_trait"),
    19: ("RKV", "Adolf Friedrich zu Mecklenburg", "GFX_portrait_GER_duke_adolf_friedrich_of_mecklenburg", "GER_reichskommissar_trait"),
    20: ("RAN", "Christian Ludwig zu Mecklenburg", "GFX_portrait_MEK_christian_louis", "GER_reichskommissar_trait"),
    21: ("RCO", "Georg von Sachsen", "GFX_portrait_SAX_george_of_saxony", "GER_reichskommissar_trait"),
    22: ("RUS", "Franz Anton Basch", "GFX_portrait_HUN_franz_anton_bach", "GER_reichskommissar_trait"),
    24: ("RAR", "Walter Model", "GFX_portrait_GER_walter_model", "GER_reichskommissar_trait"),
    25: ("RHD", "Philipp Albrecht von Württemberg", "GFX_portrait_WUR_philipp_albrecht", "GER_reichskommissar_trait"),
    26: ("ROA", "Franz Ritter von Epp", "GFX_portrait_GER_franz_ritter_von_epp", "GER_reichskommissar_trait"),
    27: ("RAA", "Werner von Fritsch", "GFX_portrait_GER_werner_von_fritsch", "GER_reichskommissar_trait"),
}


def _find_top_block_by_id(text: str, kind: str, block_id: str) -> tuple[int, int]:
    """Find outer (open_brace, close_brace) of a country_event/focus definition matching exact id."""
    pattern = re.compile(
        rf"(?:^|\n)[ \t]*{re.escape(kind)}\s*=\s*\{{(?:\s*#[^\n]*)?\s*\n[ \t]*id\s*=\s*{re.escape(block_id)}\b"
    )
    m = pattern.search(text)
    if m:
        open_pos = text.index("{", m.start())
        return open_pos, find_matching_brace(text, open_pos)
    raise AssertionError(f"{kind} id = {block_id} not found")


def write_patched_wuw_germany_and_denmark(game_dir: Path, mod_dir: Path) -> None:
    """Patch all RK leader events (real historical kommissars), Karelia/Leningrad, DEN Axis, DEN_seize_jylland."""
    # 1. WUW_Germany.txt -> all 23 wuw_GER_reichskommissariats.<n> leader events + Karelia event .11
    src_wuw = game_dir / "events" / "WUW_Germany.txt"
    dst_wuw = mod_dir / "events" / "WUW_Germany.txt"
    dst_wuw.parent.mkdir(parents=True, exist_ok=True)
    wuw = src_wuw.read_text(encoding="utf-8-sig", errors="ignore")

    for ev_num, (rk_tag, leader_name, sprite, trait) in RK_HISTORICAL_LEADERS.items():
        ev_open, ev_close = _find_top_block_by_id(wuw, "country_event", f"wuw_GER_reichskommissariats.{ev_num}")
        ev_blk = wuw[ev_open : ev_close + 1]

        opt_name = f"name = wuw_GER_reichskommissariats.{ev_num}.a"
        opt_idx = ev_blk.find(opt_name)
        assert opt_idx != -1, f"{opt_name} missing"
        opt_open = ev_blk.rfind("{", 0, opt_idx)
        opt_close = find_matching_brace(ev_blk, opt_open)
        opt_blk = ev_blk[opt_open : opt_close + 1]

        if ev_num == 3:
            opt_blk = re.sub(
                r"\n\s*trigger\s*=\s*\{\s*NOR\s*=\s*\{\s*NOT\s*=\s*\{[^}]*\{[^}]*\}[^}]*\}\s*\}\s*\}",
                "",
                opt_blk,
                count=1,
            )

        extra_idea = ""
        if ev_num == 7:
            extra_idea = (
                "\n\t\t\tif = { limit = { NOT = { has_idea = GER_german_controlled_reichskommissariat } } "
                "add_ideas = GER_german_controlled_reichskommissariat }"
            )

        inject_leader = (
            f"\n\t\t{rk_tag} = {{"
            f"{extra_idea}\n"
            f"\t\t\tif = {{\n"
            f'\t\t\t\tlimit = {{ NOT = {{ has_country_leader = {{ name = "{leader_name}" ruling_only = yes }} }} }}\n'
            f"\t\t\t\tcreate_country_leader = {{\n"
            f'\t\t\t\t\tname = "{leader_name}"\n'
            f"\t\t\t\t\tpicture = {sprite}\n"
            f'\t\t\t\t\texpire = "1965.1.1"\n'
            f"\t\t\t\t\tideology = nazism\n"
            f"\t\t\t\t\ttraits = {{ {trait} }}\n"
            f"\t\t\t\t}}\n"
            f"\t\t\t}}\n"
            f"\t\t}}\n\t"
        )
        opt_blk = opt_blk[:-1] + inject_leader + "}"
        ev_blk = ev_blk[:opt_open] + opt_blk + ev_blk[opt_close + 1 :]
        wuw = wuw[:ev_open] + ev_blk + wuw[ev_close + 1 :]

    ev_open, ev_close = _find_top_block_by_id(wuw, "country_event", "wuw_GER_reichskommissariats.11")
    ev_blk = wuw[ev_open : ev_close + 1].replace(
        "transfer_state_to = FIN",
        "add_core_of = FIN\n\t\t\t\ttransfer_state_to = FIN",
        1,
    )
    lenin_followup = (
        "\n\t\tIF = {\n"
        "\t\t\tlimit = {\n"
        "\t\t\t\tNOT = { has_country_flag = GER_pve_decided_leningrad }\n"
        "\t\t\t\t195 = { OR = { is_controlled_by_ROOT_or_subject = yes is_controlled_by = FIN } }\n"
        "\t\t\t}\n"
        "\t\t\tcountry_event = { id = pve_ger_events.1 hours = 6 }\n"
        "\t\t}"
    )
    anchor_a = "transfer_state_to = FIN\n\t\t\t}\n\t\t}"
    assert anchor_a in ev_blk, "anchor_a missing in Karelia event"
    ev_blk = ev_blk.replace(anchor_a, f"transfer_state_to = FIN\n\t\t\t}}\n\t\t}}{lenin_followup}", 1)
    anchor_b = "add_claim_by = RKM\n\t\t\t}\n\t\t}"
    assert anchor_b in ev_blk, "anchor_b missing in Karelia event"
    ev_blk = ev_blk.replace(
        anchor_b,
        f"add_core_of = RKM\n\t\t\t\ttransfer_state_to = RKM\n\t\t\t}}\n\t\t}}{lenin_followup}",
        1,
    )
    wuw = wuw[:ev_open] + ev_blk + wuw[ev_close + 1 :]
    dst_wuw.write_text(wuw, encoding="utf-8")

    # 2. DEN.txt -> allow Nordschleswig (912) pre-seize & allow DEN inside Axis (remove is_in_faction_with = DEN blockers)
    src_den = game_dir / "common" / "decisions" / "DEN.txt"
    dst_den = mod_dir / "common" / "decisions" / "DEN.txt"
    dst_den.parent.mkdir(parents=True, exist_ok=True)
    den = src_den.read_text(encoding="utf-8-sig", errors="ignore")
    m = re.search(r"\bDEN_seize_jylland\s*=\s*\{", den)
    assert m
    c = find_matching_brace(den, m.end() - 1)
    dblk = den[m.start() : c + 1]
    dblk = re.sub(r"\s*NOT\s*=\s*\{\s*912\s*=\s*\{\s*is_fully_controlled_by\s*=\s*ROOT\s*\}\s*\}", "", dblk, count=1)
    dblk = re.sub(r"\s*912\s*=\s*\{\s*is_fully_controlled_by\s*=\s*DEN\s*\}", "", dblk, count=1)
    dblk = dblk.replace("transfer_state = 912", "if = { limit = { NOT = { 912 = { is_owned_by = ROOT } } } transfer_state = 912 }")
    den = den[: m.start()] + dblk + den[c + 1 :]

    ov_idx = den.find("DEN_overlord_category = {")
    assert ov_idx != -1
    ov_open = den.index("{", ov_idx)
    ov_close = find_matching_brace(den, ov_open)
    ov_blk = den[ov_open : ov_close + 1]
    ov_blk = re.sub(r"\n?\s*NOT\s*=\s*\{\s*is_in_faction_with\s*=\s*DEN\s*\}", "", ov_blk)
    ov_blk = re.sub(r"\n?[ \t]*is_in_faction_with\s*=\s*DEN\b", "", ov_blk)
    den = den[:ov_open] + ov_blk + den[ov_close + 1 :]
    dst_den.write_text(den, encoding="utf-8")

    # 3. AAT_Denmark.txt -> denmark_overlord_events.45 safe 912 transfer & denmark_occupation_event.2 Axis entry
    src_aat = game_dir / "events" / "AAT_Denmark.txt"
    dst_aat = mod_dir / "events" / "AAT_Denmark.txt"
    aat = src_aat.read_text(encoding="utf-8-sig", errors="ignore")
    ev_open, ev_close = _find_top_block_by_id(aat, "country_event", "denmark_overlord_events.45")
    eblk = aat[ev_open : ev_close + 1]
    assert "transfer_state = 912" in eblk
    eblk = eblk.replace(
        "transfer_state = 912",
        "if = { limit = { NOT = { 912 = { is_owned_by = ROOT } } } transfer_state = 912 }",
        1,
    )
    aat = aat[:ev_open] + eblk + aat[ev_close + 1 :]

    ev2_open, ev2_close = _find_top_block_by_id(aat, "country_event", "denmark_occupation_event.2")
    eblk2 = aat[ev2_open : ev2_close + 1]
    opt2_idx = eblk2.find("name = denmark_occupation_event.2.a")
    assert opt2_idx != -1
    opt2_open = eblk2.rfind("{", 0, opt2_idx)
    opt2_close = find_matching_brace(eblk2, opt2_open)
    opt2_blk = eblk2[opt2_open : opt2_close + 1]
    join_axis_block = (
        "\n\t\tif = {\n"
        "\t\t\tlimit = {\n"
        "\t\t\t\tROOT = { original_tag = GER is_faction_leader = yes }\n"
        "\t\t\t}\n"
        "\t\t\tFROM = { set_rule = { can_join_factions = yes } }\n"
        "\t\t\tROOT = { add_to_faction = FROM }\n"
        "\t\t}\n\t"
    )
    opt2_blk = opt2_blk[:-1] + join_axis_block + "}"
    eblk2 = eblk2[:opt2_open] + opt2_blk + eblk2[opt2_close + 1 :]
    aat = aat[:ev2_open] + eblk2 + aat[ev2_close + 1 :]
    dst_aat.write_text(aat, encoding="utf-8")


def write_patched_italy_focus_and_event(game_dir: Path, mod_dir: Path) -> None:
    """Patch ITA_support_albanian_irredentism (ALB cores on 802,970,1085,1086,1084,1083) & BBA_Italy.29."""
    src_f = game_dir / "common" / "national_focus" / "italy.txt"
    dst_f = mod_dir / "common" / "national_focus" / "italy.txt"
    dst_f.parent.mkdir(parents=True, exist_ok=True)
    ita = src_f.read_text(encoding="utf-8-sig", errors="ignore")

    f_open, f_close = _find_top_block_by_id(ita, "focus", "ITA_support_albanian_irredentism")
    fblk = ita[f_open : f_close + 1]

    old_claims = (
        "\t\t\tadd_state_claim = 802 #KOSOVO\n"
        "\t\t\tadd_state_claim = 970 #DEBAR\n"
        "\t\t\tadd_state_claim = 185 #EPIRUS\n"
        "\t\t\tadd_state_claim = 105 #MONTENEGRO\n\n"
        "\t\t\thidden_effect = { #Representing the Albanian Irredentism recognized by ITA.\n"
        "\t\t\t\tALB = {\n"
        "\t\t\t\t\tadd_state_claim = 802 #KOSOVO\n"
        "\t\t\t\t\tadd_state_claim = 970 #DEBAR\n"
        "\t\t\t\t\tadd_state_claim = 185 #EPIRUS\n"
        "\t\t\t\t\tadd_state_claim = 105 #MONTENEGRO\n"
        "\t\t\t\t}\n"
        "\t\t\t}"
    )
    new_cores = (
        "\t\t\tadd_state_claim = 802 #KOSOVO\n"
        "\t\t\tadd_state_claim = 970 #DEBAR\n"
        "\t\t\tadd_state_claim = 1085 #ULCINJ-PODGORICA\n"
        "\t\t\tadd_state_claim = 1086 #SKOPJE\n"
        "\t\t\tadd_state_claim = 1084 #IOANNINA\n"
        "\t\t\tadd_state_claim = 1083 #KORFU\n"
        "\t\t\tadd_state_claim = 1091 #PRESEVO-MEDVEDA-BUJANOVAC\n"
        "\t\t\tadd_state_claim = 1092 #SANDZAK\n\n"
        "\t\t\tALB = {\n"
        "\t\t\t\tadd_state_core = 802\n"
        "\t\t\t\tadd_state_core = 970\n"
        "\t\t\t\tadd_state_core = 1085\n"
        "\t\t\t\tadd_state_core = 1086\n"
        "\t\t\t\tadd_state_core = 1084\n"
        "\t\t\t\tadd_state_core = 1083\n"
        "\t\t\t\tadd_state_core = 1091\n"
        "\t\t\t\tadd_state_core = 1092\n"
        "\t\t\t}"
    )
    assert old_claims in fblk, "Expected claim block not found in ITA_support_albanian_irredentism"
    fblk = fblk.replace(old_claims, new_cores, 1)
    ita = ita[:f_open] + fblk + ita[f_close + 1 :]
    dst_f.write_text(ita, encoding="utf-8")

    # BBA_Italy.txt -> Bashkimi Kombetar transfers & cores 802 (Kosovo), 970 (Debar), 1085 (Ulcinj/Podgorica)
    src_e = game_dir / "events" / "BBA_Italy.txt"
    dst_e = mod_dir / "events" / "BBA_Italy.txt"
    bba = src_e.read_text(encoding="utf-8-sig", errors="ignore")
    ev_idx = bba.find("id = BBA_italy_interaction_events.29")
    assert ev_idx != -1
    ev_open = bba.rfind("{", 0, ev_idx)
    ev_close = find_matching_brace(bba, ev_open)
    eblk = bba[ev_open : ev_close + 1]

    old_opt_a = (
        "\t\t802 = {\n"
        "\t\t\tremove_core_of = YUG\n"
        "\t\t}\n"
        "\t\tIF = {\n"
        "\t\t\tlimit = {\n"
        "\t\t\t\tNOT = {\n"
        "\t\t\t\t\t802 = {\n"
        "\t\t\t\t\t\tis_controlled_by = ALB\n"
        "\t\t\t\t\t}\n"
        "\t\t\t\t}\n"
        "\t\t\t}\n"
        "\t\t\tALB = {\n"
        "\t\t\t\ttransfer_state = 802\n"
        "\t\t\t}\n"
        "\t\t}\n"
        "\t\tIF = {\n"
        "\t\t\tlimit = {\n"
        "\t\t\t\tNOT = {\n"
        "\t\t\t\t\t802 = {\n"
        "\t\t\t\t\t\tis_core_of = ALB\n"
        "\t\t\t\t\t}\n"
        "\t\t\t\t}\n"
        "\t\t\t}\n"
        "\t\t\t802 = {\n"
        "\t\t\t\tadd_core_of = ALB\n"
        "\t\t\t}\n"
        "\t\t}"
    )
    new_opt_a = "\n".join(
        f"\t\t{sid} = {{\n"
        f"\t\t\tremove_core_of = YUG\n"
        f"\t\t\tadd_core_of = ALB\n"
        f"\t\t}}\n"
        f"\t\tIF = {{\n"
        f"\t\t\tlimit = {{ {sid} = {{ NOT = {{ is_owned_by = ALB }} }} }}\n"
        f"\t\t\tALB = {{ transfer_state = {sid} }}\n"
        f"\t\t}}"
        for sid in (802, 970, 1085, 1091, 1092)
    ) + "\n\t\tpve_refresh_all_endonyms = yes"
    assert old_opt_a in eblk, "Option A block not found in BBA_italy_interaction_events.29"
    eblk = eblk.replace(old_opt_a, new_opt_a, 1)
    bba = bba[:ev_open] + eblk + bba[ev_close + 1 :]
    dst_e.write_text(bba, encoding="utf-8")


def write_ger_events(mod_dir: Path) -> None:
    """Create events/zz_pve_ger_events.txt for Leningrad fate."""
    ev_out = mod_dir / "events" / "zz_pve_ger_events.txt"
    ev_out.parent.mkdir(parents=True, exist_ok=True)
    content = """add_namespace = pve_ger_events

country_event = {
\tid = pve_ger_events.1
\ttitle = pve_ger_events.1.t
\tdesc = pve_ger_events.1.desc
\tpicture = GFX_report_event_fascist_speech

\tis_triggered_only = yes

\timmediate = {
\t\tset_country_flag = GER_pve_decided_leningrad
\t}

\toption = {
\t\tname = pve_ger_events.1.a
\t\tai_chance = { base = 40 }
\t\t195 = {
\t\t\tremove_core_of = RKM
\t\t\tadd_core_of = GER
\t\t\ttransfer_state_to = GER
\t\t}
\t\thidden_effect = {
\t\t\t195 = { pve_apply_state_endonyms = yes }
\t\t}
\t}

\toption = {
\t\tname = pve_ger_events.1.b
\t\ttrigger = {
\t\t\tRKM = { exists = yes }
\t\t}
\t\tai_chance = { base = 40 }
\t\t195 = {
\t\t\tremove_core_of = GER
\t\t\tadd_core_of = RKM
\t\t\ttransfer_state_to = RKM
\t\t}
\t\thidden_effect = {
\t\t\t195 = { pve_apply_state_endonyms = yes }
\t\t}
\t}

\toption = {
\t\tname = pve_ger_events.1.c
\t\ttrigger = {
\t\t\tFIN = {
\t\t\t\texists = yes
\t\t\t\tNOT = { has_war_with = ROOT }
\t\t\t}
\t\t}
\t\tai_chance = { base = 20 }
\t\t195 = {
\t\t\tremove_core_of = RKM
\t\t\tremove_core_of = GER
\t\t\tadd_core_of = FIN
\t\t\ttransfer_state_to = FIN
\t\t}
\t\thidden_effect = {
\t\t\t195 = { pve_apply_state_endonyms = yes }
\t\t}
\t}
}
"""
    ev_out.write_text(content, encoding="utf-8")


def write_ita_events(mod_dir: Path) -> None:
    """Create events/zz_pve_ita_events.txt for exiled King Zog role choice (advisor OR field marshal)."""
    ev_out = mod_dir / "events" / "zz_pve_ita_events.txt"
    ev_out.parent.mkdir(parents=True, exist_ok=True)
    content = """add_namespace = pve_ita_events

country_event = {
\tid = pve_ita_events.1
\ttitle = pve_ita_events.1.t
\tdesc = pve_ita_events.1.desc
\tpicture = GFX_report_event_royal_parade

\tis_triggered_only = yes

\timmediate = {
\t\thidden_effect = {
\t\t\tevery_possible_country = {
\t\t\t\tlimit = {
\t\t\t\t\tNOT = { tag = ROOT }
\t\t\t\t\thas_character = ALB_king_zog
\t\t\t\t}
\t\t\t\tif = {
\t\t\t\t\tlimit = { has_country_leader = { character = ALB_king_zog ruling_only = no } }
\t\t\t\t\tremove_country_leader_role = {
\t\t\t\t\t\tcharacter = ALB_king_zog
\t\t\t\t\t\tideology = despotism
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tALB_king_zog = {
\t\t\t\t\tset_nationality = ROOT
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\toption = {
\t\tname = pve_ita_events.1.a
\t\tai_chance = { base = 50 }
\t\tadd_advisor_role = {
\t\t\tcharacter = ALB_king_zog
\t\t\tadvisor = {
\t\t\t\tslot = political_advisor
\t\t\t\tcost = 100
\t\t\t\tcan_be_fired = yes
\t\t\t\tidea_token = pve_ita_king_zog_advisor
\t\t\t\ttraits = { PVE_exiled_king_zog_advisor_trait }
\t\t\t}
\t\t\tactivate = no
\t\t}
\t}

\toption = {
\t\tname = pve_ita_events.1.b
\t\tai_chance = { base = 50 }
\t\tadd_field_marshal_role = {
\t\t\tcharacter = ALB_king_zog
\t\t\ttraits = { politically_connected trait_mountaineer trickster inspirational_leader }
\t\t\tskill = 3
\t\t\tattack_skill = 3
\t\t\tdefense_skill = 3
\t\t\tplanning_skill = 3
\t\t\tlogistics_skill = 3
\t\t}
\t}
}
"""
    ev_out.write_text(content, encoding="utf-8")


def _ai_or_subject_transfer_block(sid: int, indent: str = "\t\t\t") -> list[str]:
    return [
        f"{indent}if = {{",
        f"{indent}\tlimit = {{",
        f"{indent}\t\t{sid} = {{",
        f"{indent}\t\t\towner = {{",
        f"{indent}\t\t\t\tOR = {{",
        f"{indent}\t\t\t\t\tis_subject_of = ROOT",
        f"{indent}\t\t\t\t\tAND = {{ is_ai = yes is_in_faction_with = ROOT }}",
        f"{indent}\t\t\t\t}}",
        f"{indent}\t\t\t}}",
        f"{indent}\t\t}}",
        f"{indent}\t}}",
        f"{indent}\tROOT = {{ transfer_state = {sid} }}",
        f"{indent}}}",
    ]


def _root_or_subject_transfer_block(sid: int, indent: str = "\t\t\t") -> list[str]:
    return [
        f"{indent}if = {{",
        f"{indent}\tlimit = {{ {sid} = {{ owner = {{ is_subject_of = ROOT }} }} }}",
        f"{indent}\tROOT = {{ transfer_state = {sid} }}",
        f"{indent}}}",
    ]


def _ger_core_decision(
    dec_id: str,
    states: list[int],
    cost: int = 25,
    allow_faction_ai: bool = False,
    remove_core_tag: str | None = None,
) -> str:
    avail_lines: list[str] = []
    effect_lines: list[str] = []
    hl_lines = "\n".join(f"\t\t\t\tstate = {s}" for s in states)
    for s in states:
        if allow_faction_ai:
            avail_lines.append(
                f"\t\t\t{s} = {{\n"
                f"\t\t\t\tOR = {{\n"
                f"\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes\n"
                f"\t\t\t\t\tcontroller = {{ is_ai = yes is_in_faction_with = ROOT }}\n"
                f"\t\t\t\t}}\n"
                f"\t\t\t}}"
            )
            effect_lines.extend(_ai_or_subject_transfer_block(s))
        else:
            avail_lines.append(f"\t\t\t{s} = {{ is_controlled_by_ROOT_or_subject = yes }}")
            effect_lines.extend(_root_or_subject_transfer_block(s))
        if remove_core_tag:
            effect_lines.append(f"\t\t\t{s} = {{ remove_core_of = {remove_core_tag} }}")
        effect_lines.append(f"\t\t\tadd_state_core = {s}")
    effect_lines.append("\t\t\tpve_refresh_all_endonyms = yes")
    avail_str = "\n".join(avail_lines)
    eff_str = "\n".join(effect_lines)
    return f"""\t{dec_id} = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = {cost}

\t\tavailable = {{
{avail_str}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{
{hl_lines}
\t\t\t}}
\t\t}}

\t\tcomplete_effect = {{
{eff_str}
\t\t}}

\t\tai_will_do = {{
\t\t\tfactor = 50
\t\t}}
\t}}"""


def write_all_decisions(mod_dir: Path) -> None:
    """Write German, Italian, and Bulgarian decision categories and decisions."""
    cat_dir = mod_dir / "common" / "decisions" / "categories"
    cat_dir.mkdir(parents=True, exist_ok=True)
    (cat_dir / "zz_pve_ger_decisions_cat.txt").write_text(
        """GER_pve_reichsordnung_cat = {
\ticon = ger_reichskommissariats
\tpriority = 200

\tallowed = {
\t\toriginal_tag = GER
\t}

\tvisible = {
\t\tis_subject = no
\t}
}
""",
        encoding="utf-8",
    )
    (cat_dir / "zz_pve_ita_decisions_cat.txt").write_text(
        """ITA_pve_imperium_cat = {
\ticon = generic_formable_nations
\tpicture = GFX_dec_cat_ita_mare_nostrum
\tpriority = 190

\tallowed = {
\t\toriginal_tag = ITA
\t}

\tvisible = {
\t\tis_subject = no
\t}
}

BUL_pve_unification_cat = {
\ticon = generic_formable_nations
\tpriority = 180

\tallowed = {
\t\toriginal_tag = BUL
\t}

\tvisible = {
\t\texists = yes
\t}
}
""",
        encoding="utf-8",
    )

    gross_nord_avail = "\n".join(
        f"\t\t\t{s} = {{ is_controlled_by_ROOT_or_subject = yes }}" for s in GROSS_NORD_REQUIRED
    )
    gross_nord_annex = "\n".join(
        f"\t\t\tif = {{\n\t\t\t\tlimit = {{ {t} = {{ exists = yes is_subject_of = ROOT }} }}\n"
        f"\t\t\t\tannex_country = {{ target = {t} transfer_troops = yes }}\n\t\t\t}}"
        for t in ("RKN", "RKG", "DEN", "NOR", "SWE", "FIN", "HOL")
    )
    gross_nord_cores = "\n".join(
        f"\t\t\tadd_state_core = {s}\n"
        f"\t\t\tif = {{ limit = {{ {s} = {{ owner = {{ is_subject_of = ROOT }} }} }} ROOT = {{ transfer_state = {s} }} }}"
        for s in GROSS_NORD_ALL_STATES
    )

    ger_dec_content = f"""GER_pve_reichsordnung_cat = {{

{_ger_core_decision("GER_pve_core_katowice", [762])}

{_ger_core_decision("GER_pve_core_lodz_plock", [87, 98])}

{_ger_core_decision("GER_pve_core_bialystok_suduva", [97, 814])}

\tGER_pve_give_zaolzie_to_protectorate = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 0

\t\tavailable = {{
\t\t\t72 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\tOR = {{
\t\t\t\tRKH = {{ exists = yes is_subject_of = ROOT }}
\t\t\t\tCZE = {{ exists = yes is_subject_of = ROOT }}
\t\t\t\tAND = {{ 9 = {{ is_controlled_by = ROOT }} 75 = {{ is_controlled_by = ROOT }} }}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 72 state = 9 state = 75 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tset_country_flag = GER_pve_zaolzie_transferred
\t\t\tif = {{
\t\t\t\tlimit = {{ RKH = {{ exists = yes is_subject_of = ROOT }} }}
\t\t\t\tRKH = {{ add_state_core = 72 transfer_state = 72 }}
\t\t\t}}
\t\t\telse_if = {{
\t\t\t\tlimit = {{ CZE = {{ exists = yes is_subject_of = ROOT }} }}
\t\t\t\tCZE = {{ add_state_core = 72 transfer_state = 72 }}
\t\t\t}}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 50 }}
\t}}

\tGER_pve_germanize_bohemia_moravia = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 300
\t\tdays_remove = 180

\t\tvisible = {{ has_country_flag = GER_pve_zaolzie_transferred }}

\t\tavailable = {{
\t\t\thas_country_flag = GER_pve_zaolzie_transferred
\t\t\t9 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t75 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t72 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 9 state = 75 state = 72 }}
\t\t}}

\t\tremove_effect = {{
\t\t\tadd_state_core = 9
\t\t\tadd_state_core = 75
\t\t\tadd_state_core = 72
\t\t\tif = {{
\t\t\t\tlimit = {{ RKH = {{ exists = yes is_subject_of = ROOT }} }}
\t\t\t\tannex_country = {{ target = RKH transfer_troops = yes }}
\t\t\t}}
\t\t\tif = {{ limit = {{ 9 = {{ owner = {{ is_subject_of = ROOT }} }} }} ROOT = {{ transfer_state = 9 }} }}
\t\t\tif = {{ limit = {{ 75 = {{ owner = {{ is_subject_of = ROOT }} }} }} ROOT = {{ transfer_state = 75 }} }}
\t\t\tif = {{ limit = {{ 72 = {{ owner = {{ is_subject_of = ROOT }} }} }} ROOT = {{ transfer_state = 72 }} }}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 50 }}
\t}}

{_ger_core_decision("GER_pve_core_slovenia", [102, 853], allow_faction_ai=True)}

{_ger_core_decision("GER_pve_core_littoral_istria", [736, 852], allow_faction_ai=True)}

{_ger_core_decision("GER_pve_core_south_tyrol", [39, 850], allow_faction_ai=True)}

{_ger_core_decision("GER_pve_core_maastricht_ostholland", [1087, 1088], remove_core_tag="RKN")}

{_ger_core_decision("GER_pve_core_ardennes", [980], remove_core_tag="RKB")}

{_ger_core_decision("GER_pve_core_nancy", [1090], allow_faction_ai=True, remove_core_tag="RKB")}

\tGER_pve_seize_nordschleswig_bornholm = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 25

\t\tavailable = {{
\t\t\t912 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t910 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 912 state = 910 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tadd_state_core = 912
\t\t\tadd_state_core = 910
\t\t\tif = {{
\t\t\t\tlimit = {{ 912 = {{ owner = {{ OR = {{ is_subject_of = ROOT tag = DEN }} }} }} }}
\t\t\t\tROOT = {{ transfer_state = 912 }}
\t\t\t}}
\t\t\tif = {{
\t\t\t\tlimit = {{ 910 = {{ owner = {{ OR = {{ is_subject_of = ROOT tag = DEN }} }} }} }}
\t\t\t\tROOT = {{ transfer_state = 910 }}
\t\t\t}}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 80 }}
\t}}

\tGER_pve_reward_italy_vichy = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 0

\t\tavailable = {{
\t\t\tITA = {{ exists = yes NOT = {{ has_war_with = ROOT }} }}
\t\t\tany_country = {{
\t\t\t\toriginal_tag = FRA
\t\t\t\tOR = {{
\t\t\t\t\thas_country_flag = vichy_france
\t\t\t\t\thas_cosmetic_tag = FRA_VICHY
\t\t\t\t\thas_focus_tree = vichy_french_focus
\t\t\t\t}}
\t\t\t\texists = yes
\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{
\t\t\t\tstate = 32 state = 21 state = 851 state = 735 state = 1 state = 458 state = 665 state = 268
\t\t\t}}
\t\t}}

\t\tcomplete_effect = {{
\t\t\trandom_country = {{
\t\t\t\tlimit = {{
\t\t\t\t\toriginal_tag = FRA
\t\t\t\t\tOR = {{
\t\t\t\t\t\thas_country_flag = vichy_france
\t\t\t\t\t\thas_cosmetic_tag = FRA_VICHY
\t\t\t\t\t\thas_focus_tree = vichy_french_focus
\t\t\t\t\t}}
\t\t\t\t\texists = yes
\t\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t\t}}
\t\t\t\tset_rule = {{ can_join_factions = yes can_not_declare_war = no }}
\t\t\t\tif = {{
\t\t\t\t\tlimit = {{ ROOT = {{ is_faction_leader = yes }} NOT = {{ is_in_faction_with = ROOT }} }}
\t\t\t\t\tROOT = {{ add_to_faction = PREV }}
\t\t\t\t}}
\t\t\t}}
\t\t\tITA = {{
\t\t\t\ttransfer_state = 32
\t\t\t\ttransfer_state = 21
\t\t\t\ttransfer_state = 851
\t\t\t\ttransfer_state = 735
\t\t\t\ttransfer_state = 1
\t\t\t\ttransfer_state = 458
\t\t\t\ttransfer_state = 665
\t\t\t\ttransfer_state = 268
\t\t\t}}
\t\t\t32 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\t21 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\t851 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\t735 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\t1 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\t458 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\t665 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\t268 = {{ set_compliance = 80 set_resistance = 0 }}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 50 }}
\t}}

\tGER_pve_return_occupied_france_to_vichy = {{
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 0

\t\tvisible = {{
\t\t\tany_country = {{
\t\t\t\toriginal_tag = FRA
\t\t\t\tOR = {{
\t\t\t\t\thas_country_flag = vichy_france
\t\t\t\t\thas_cosmetic_tag = FRA_VICHY
\t\t\t\t\thas_focus_tree = vichy_french_focus
\t\t\t\t}}
\t\t\t\texists = yes
\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t}}
\t\t}}

\t\tavailable = {{
\t\t\tany_country = {{
\t\t\t\toriginal_tag = FRA
\t\t\t\tOR = {{
\t\t\t\t\thas_country_flag = vichy_france
\t\t\t\t\thas_cosmetic_tag = FRA_VICHY
\t\t\t\t\thas_focus_tree = vichy_french_focus
\t\t\t\t}}
\t\t\t\texists = yes
\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t}}
\t\t\tOR = {{
\t\t\t\t17 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t18 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t785 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t15 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t30 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t14 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t16 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t27 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t24 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t23 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t19 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t806 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{
\t\t\t\tstate = 17 state = 18 state = 785 state = 15 state = 30 state = 14
\t\t\t\tstate = 16 state = 27 state = 24 state = 23 state = 19 state = 806
\t\t\t}}
\t\t}}

\t\tcomplete_effect = {{
\t\t\trandom_country = {{
\t\t\t\tlimit = {{
\t\t\t\t\toriginal_tag = FRA
\t\t\t\t\tOR = {{
\t\t\t\t\t\thas_country_flag = vichy_france
\t\t\t\t\t\thas_cosmetic_tag = FRA_VICHY
\t\t\t\t\t\thas_focus_tree = vichy_french_focus
\t\t\t\t\t}}
\t\t\t\t\texists = yes
\t\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t\t}}
\t\t\t\tsave_event_target_as = pve_vichy_target
\t\t\t}}
\t\t\tevery_state = {{
\t\t\t\tlimit = {{
\t\t\t\t\tOR = {{
\t\t\t\t\t\tstate = 17 state = 18 state = 785 state = 15 state = 30 state = 14
\t\t\t\t\t\tstate = 16 state = 27 state = 24 state = 23 state = 19 state = 806
\t\t\t\t\t}}
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t\towner = {{
\t\t\t\t\t\tNOT = {{ original_tag = SPR }}
\t\t\t\t\t\tNOT = {{ original_tag = OCC }}
\t\t\t\t\t}}
\t\t\t\t}}
\t\t\t\tevent_target:pve_vichy_target = {{
\t\t\t\t\tadd_state_core = PREV
\t\t\t\t\ttransfer_state = PREV
\t\t\t\t}}
\t\t\t}}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 0 }}
\t}}

\tGER_pve_bribe_franco = {{
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 100
\t\tdays_remove = 365
\t\tmodifier = {{ civilian_factory_use = 2 }}

\t\tvisible = {{
\t\t\tis_faction_leader = yes
\t\t\tany_other_country = {{
\t\t\t\toriginal_tag = SPR
\t\t\t\tOR = {{ has_government = fascism has_government = neutrality }}
\t\t\t\thas_civil_war = no
\t\t\t\texists = yes
\t\t\t\tNOT = {{ is_in_faction_with = ROOT }}
\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t}}
\t\t}}

\t\tavailable = {{
\t\t\tany_other_country = {{
\t\t\t\toriginal_tag = SPR
\t\t\t\tOR = {{ has_government = fascism has_government = neutrality }}
\t\t\t\thas_civil_war = no
\t\t\t\texists = yes
\t\t\t\tis_subject = no
\t\t\t\tis_in_faction = no
\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t}}
\t\t\tnum_of_civilian_factories_available_for_projects > 1
\t\t\thas_equipment = {{ infantry_equipment > 999 }}
\t\t\thas_equipment = {{ support_equipment > 499 }}
\t\t\t31 = {{
\t\t\t\tOR = {{
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t\tcontroller = {{ original_tag = FRA NOT = {{ has_war_with = ROOT }} }}
\t\t\t\t}}
\t\t\t}}
\t\t\t806 = {{
\t\t\t\tOR = {{
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t\tcontroller = {{ original_tag = FRA NOT = {{ has_war_with = ROOT }} }}
\t\t\t\t}}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 31 state = 806 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tadd_equipment_to_stockpile = {{ type = infantry_equipment amount = -1000 }}
\t\t\tadd_equipment_to_stockpile = {{ type = support_equipment amount = -500 }}
\t\t\trandom_other_country = {{
\t\t\t\tlimit = {{
\t\t\t\t\toriginal_tag = SPR
\t\t\t\t\tOR = {{ has_government = fascism has_government = neutrality }}
\t\t\t\t\thas_civil_war = no
\t\t\t\t\texists = yes
\t\t\t\t\tis_subject = no
\t\t\t\t\tis_in_faction = no
\t\t\t\t}}
\t\t\t\tset_country_flag = pve_hendaye_spain_partner
\t\t\t\tif = {{ limit = {{ has_idea = SPA_recovering_from_civil_war }} remove_ideas = SPA_recovering_from_civil_war }}
\t\t\t\tset_rule = {{ can_join_factions = yes can_not_declare_war = no }}
\t\t\t\tadd_offsite_building = {{ type = industrial_complex level = 2 }}
\t\t\t\tadd_equipment_to_stockpile = {{ type = infantry_equipment amount = 1000 producer = GER }}
\t\t\t\tadd_equipment_to_stockpile = {{ type = support_equipment amount = 500 producer = GER }}
\t\t\t\tadd_state_core = 31
\t\t\t\tadd_state_core = 806
\t\t\t\ttransfer_state = 31
\t\t\t\ttransfer_state = 806
\t\t\t\t31 = {{ set_compliance = 85 set_resistance = 0 }}
\t\t\t\t806 = {{ set_compliance = 85 set_resistance = 0 }}
\t\t\t\tROOT = {{ add_to_faction = PREV }}
\t\t\t\tevery_country = {{
\t\t\t\t\tlimit = {{ has_war_with = ROOT }}
\t\t\t\t\tPREV = {{
\t\t\t\t\t\tadd_to_war = {{
\t\t\t\t\t\t\ttargeted_alliance = ROOT
\t\t\t\t\t\t\tenemy = PREV
\t\t\t\t\t\t}}
\t\t\t\t\t}}
\t\t\t\t}}
\t\t\t}}
\t\t}}

\t\tremove_effect = {{
\t\t\trandom_other_country = {{
\t\t\t\tlimit = {{ has_country_flag = pve_hendaye_spain_partner }}
\t\t\t\tadd_offsite_building = {{ type = industrial_complex level = -2 }}
\t\t\t\tclr_country_flag = pve_hendaye_spain_partner
\t\t\t}}
\t\t}}

\t\tai_will_do = {{ factor = 0 }}
\t}}

\tGER_pve_bribe_finland_finnmark = {{
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 50

\t\tvisible = {{
\t\t\tis_faction_leader = yes
\t\t\tFIN = {{
\t\t\t\texists = yes
\t\t\t\tis_subject = no
\t\t\t\tNOT = {{ is_in_faction_with = ROOT }}
\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t}}
\t\t}}

\t\tavailable = {{
\t\t\tFIN = {{
\t\t\t\texists = yes
\t\t\t\tis_subject = no
\t\t\t\tis_in_faction = no
\t\t\t\tNOT = {{ has_war_with = ROOT }}
\t\t\t}}
\t\t\t925 = {{
\t\t\t\tOR = {{
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t\tis_controlled_by = FIN
\t\t\t\t}}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 925 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\t925 = {{
\t\t\t\tremove_core_of = RKG
\t\t\t\tadd_core_of = FIN
\t\t\t\tif = {{
\t\t\t\t\tlimit = {{ NOT = {{ is_owned_by = FIN }} }}
\t\t\t\t\tFIN = {{ transfer_state = 925 }}
\t\t\t\t}}
\t\t\t\tset_compliance = 85
\t\t\t\tset_resistance = 0
\t\t\t}}
\t\t\tFIN = {{
\t\t\t\tif = {{ limit = {{ has_idea = FIN_the_lone_wolf }} remove_ideas = FIN_the_lone_wolf }}
\t\t\t\tset_rule = {{ can_join_factions = yes can_not_declare_war = no }}
\t\t\t\tROOT = {{ add_to_faction = PREV }}
\t\t\t\tif = {{
\t\t\t\t\tlimit = {{
\t\t\t\t\t\tROOT = {{ has_war_with = SOV }}
\t\t\t\t\t\tSOV = {{ exists = yes }}
\t\t\t\t\t\tNOT = {{ has_war_with = SOV }}
\t\t\t\t\t}}
\t\t\t\t\tadd_to_war = {{
\t\t\t\t\t\ttargeted_alliance = ROOT
\t\t\t\t\t\tenemy = SOV
\t\t\t\t\t}}
\t\t\t\t}}
\t\t\t}}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 0 }}
\t}}

\tGER_pve_establish_ss_ordensstaat_krim = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 25

\t\tvisible = {{
\t\t\thas_completed_focus = GER_uplift_the_rosenberg_office
\t\t\tNOT = {{ has_country_flag = GER_pve_ss_krim_created }}
\t\t}}

\t\tavailable = {{
\t\t\tis_subject = no
\t\t\tOR = {{
\t\t\t\thas_completed_focus = GER_heed_von_neuraths_concerns
\t\t\t\thas_completed_focus = GER_reorganize_the_wehrmacht
\t\t\t}}
\t\t\t137 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 137 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tset_country_flag = GER_pve_ss_krim_created
\t\t\t137 = {{
\t\t\t\tremove_core_of = RKU
\t\t\t\tadd_core_of = CRI
\t\t\t\ttransfer_state_to = CRI
\t\t\t\tadd_compliance = 35
\t\t\t}}
\t\t\tset_autonomy = {{
\t\t\t\ttarget = CRI
\t\t\t\tautonomy_state = autonomy_integrated_puppet
\t\t\t}}
\t\t\tCRI = {{
\t\t\t\tset_cosmetic_tag = CRI_SS_ORDENSSTAAT
\t\t\t\tset_politics = {{
\t\t\t\t\truling_party = fascism
\t\t\t\t\telections_allowed = no
\t\t\t\t}}
\t\t\t\tset_popularities = {{ fascism = 100 }}
\t\t\t\tcreate_country_leader = {{
\t\t\t\t\tname = "Heinrich Himmler"
\t\t\t\t\tdesc = "CRI_SS_ORDENSSTAAT_HIMMLER_DESC"
\t\t\t\t\tpicture = GFX_portrait_GER_heinrich_himmler
\t\t\t\t\texpire = "1965.1.1"
\t\t\t\t\tideology = nazism
\t\t\t\t\ttraits = {{ prince_of_terror }}
\t\t\t\t}}
\t\t\t\tinherit_technology = GER
\t\t\t\tadd_manpower = 40000
\t\t\t\tadd_equipment_to_stockpile = {{ type = infantry_equipment amount = 4000 producer = GER }}
\t\t\t\tadd_equipment_to_stockpile = {{ type = support_equipment amount = 400 producer = GER }}
\t\t\t\tadd_offsite_building = {{ type = arms_factory level = 2 }}
\t\t\t\tload_oob = "RK_OOB"
\t\t\t}}
\t\t\t137 = {{ pve_apply_state_endonyms = yes }}
\t\t}}

\t\tai_will_do = {{ factor = 40 }}
\t}}

\tGER_pve_fate_of_leningrad = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 0

\t\tvisible = {{
\t\t\tNOT = {{ has_country_flag = GER_pve_decided_leningrad }}
\t\t\tOR = {{
\t\t\t\thas_completed_focus = GER_uplift_the_rosenberg_office
\t\t\t\tSOV = {{ has_capitulated = yes }}
\t\t\t\tSOV = {{ exists = no }}
\t\t\t}}
\t\t}}

\t\tavailable = {{
\t\t\tOR = {{
\t\t\t\tSOV = {{ has_capitulated = yes }}
\t\t\t\tSOV = {{ exists = no }}
\t\t\t\thas_completed_focus = GER_the_triumphant_will
\t\t\t}}
\t\t\t195 = {{
\t\t\t\tOR = {{
\t\t\t\t\tis_controlled_by_ROOT_or_subject = yes
\t\t\t\t\tAND = {{
\t\t\t\t\t\tis_controlled_by = FIN
\t\t\t\t\t\tFIN = {{ is_ai = yes NOT = {{ has_war_with = ROOT }} }}
\t\t\t\t\t}}
\t\t\t\t}}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 195 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tset_country_flag = GER_pve_decided_leningrad
\t\t\tcountry_event = {{ id = pve_ger_events.1 hours = 0 }}
\t\t}}

\t\tai_will_do = {{ factor = 25 }}
\t}}

\tGER_pve_reward_bulgaria_balkans = {{
\t\ticon = ger_reichskommissariats
\t\tfire_only_once = yes
\t\tcost = 0

\t\tvisible = {{
\t\t\tBUL = {{
\t\t\t\texists = yes
\t\t\t\tOR = {{ is_in_faction_with = ROOT is_subject_of = ROOT }}
\t\t\t}}
\t\t}}

\t\tavailable = {{
\t\t\tOR = {{
\t\t\t\t106 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t803 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t184 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t\t1094 = {{ is_controlled_by_ROOT_or_subject = yes }}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 106 state = 803 state = 184 state = 1094 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\t106 = {{
\t\t\t\tif = {{ limit = {{ is_controlled_by_ROOT_or_subject = yes NOT = {{ is_controlled_by = BUL }} }} BUL = {{ add_state_core = 106 transfer_state = 106 }} }}
\t\t\t}}
\t\t\t803 = {{
\t\t\t\tif = {{ limit = {{ is_controlled_by_ROOT_or_subject = yes NOT = {{ is_controlled_by = BUL }} }} BUL = {{ add_state_core = 803 transfer_state = 803 }} }}
\t\t\t}}
\t\t\t184 = {{
\t\t\t\tif = {{ limit = {{ is_controlled_by_ROOT_or_subject = yes NOT = {{ is_controlled_by = BUL }} }} BUL = {{ add_state_core = 184 transfer_state = 184 }} }}
\t\t\t}}
\t\t\t1094 = {{
\t\t\t\tif = {{ limit = {{ is_controlled_by_ROOT_or_subject = yes NOT = {{ is_controlled_by = BUL }} }} BUL = {{ add_state_core = 1094 transfer_state = 1094 }} }}
\t\t\t}}
\t\t}}

\t\tai_will_do = {{ factor = 30 }}
\t}}

\tGER_pve_form_gross_nordgermanisches_reich = {{
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 100

\t\tavailable = {{
\t\t\tis_subject = no
{gross_nord_avail}
\t\t}}

\t\tcomplete_effect = {{
{gross_nord_annex}
{gross_nord_cores}
\t\t\tdrop_cosmetic_tag = yes
\t\t\tset_cosmetic_tag = GER_gross_nordgermanisches_reich
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 0 }}
\t}}
}}
"""
    (mod_dir / "common" / "decisions" / "zz_pve_ger_decisions.txt").write_text(
        ger_dec_content, encoding="utf-8"
    )

    def _ita_cede_dec(dec_id: str, states: list[int]) -> str:
        or_ctrl = "\n".join(
            f"\t\t\t\t{s} = {{ is_controlled_by_ROOT_or_subject = yes NOT = {{ is_owned_by = ALB }} }}"
            for s in states
        )
        hl = "\n".join(f"\t\t\t\tstate = {s}" for s in states)
        eff = "\n".join(
            f"\t\t\tALB = {{ add_state_core = {s} }}\n"
            f"\t\t\tif = {{ limit = {{ {s} = {{ is_controlled_by_ROOT_or_subject = yes NOT = {{ is_owned_by = ALB }} }} }} ALB = {{ transfer_state = {s} }} }}"
            for s in states
        )
        return f"""\t{dec_id} = {{
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 0

\t\tvisible = {{
\t\t\tALB = {{
\t\t\t\texists = yes
\t\t\t\tOR = {{ is_subject_of = ROOT is_in_faction_with = ROOT }}
\t\t\t}}
\t\t}}

\t\tavailable = {{
\t\t\tOR = {{
{or_ctrl}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{
{hl}
\t\t\t}}
\t\t}}

\t\tcomplete_effect = {{
{eff}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 50 }}
\t}}"""

    def _ita_core_dec(dec_id: str, states: list[int], cost: int = 25) -> str:
        avail = "\n".join(f"\t\t\t{s} = {{ is_controlled_by_ROOT_or_subject = yes }}" for s in states)
        vis_not = "\n".join(f"\t\t\tNOT = {{ {s} = {{ is_core_of = ROOT }} }}" for s in states)
        hl = "\n".join(f"\t\t\t\tstate = {s}" for s in states)
        eff = "\n".join(
            f"\t\t\tif = {{ limit = {{ {s} = {{ owner = {{ is_subject_of = ROOT }} }} }} ROOT = {{ transfer_state = {s} }} }}\n"
            f"\t\t\tadd_state_core = {s}"
            for s in states
        )
        return f"""\t{dec_id} = {{
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = {cost}

\t\tvisible = {{
\t\t\tOR = {{
{vis_not}
\t\t\t}}
\t\t}}

\t\tavailable = {{
{avail}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{
{hl}
\t\t\t}}
\t\t}}

\t\tcomplete_effect = {{
{eff}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 50 }}
\t}}"""

    ita_bul_content = f"""ITA_pve_imperium_cat = {{

\tITA_pve_release_greater_albania = {{
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 0

\t\tvisible = {{
\t\t\tALB = {{ exists = no }}
\t\t\t44 = {{ is_owned_and_controlled_by = ROOT }}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 44 state = 805 state = 934 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\t44 = {{ add_core_of = ALB transfer_state_to = ALB }}
\t\t\t805 = {{ if = {{ limit = {{ is_owned_and_controlled_by = ROOT }} add_core_of = ALB transfer_state_to = ALB }} }}
\t\t\t934 = {{ if = {{ limit = {{ is_owned_and_controlled_by = ROOT }} add_core_of = ALB transfer_state_to = ALB }} }}
\t\t\tset_autonomy = {{ target = ALB autonomy_state = autonomy_integrated_puppet }}
\t\t\tevery_state = {{
\t\t\t\tlimit = {{
\t\t\t\t\tOR = {{ state = 802 state = 970 state = 1085 state = 1086 state = 1084 state = 1083 state = 1091 state = 1092 }}
\t\t\t\t\tis_owned_and_controlled_by = ROOT
\t\t\t\t}}
\t\t\t\tadd_core_of = ALB
\t\t\t\ttransfer_state_to = ALB
\t\t\t}}
\t\t\tpve_refresh_all_endonyms = yes
\t\t}}

\t\tai_will_do = {{ factor = 0 }}
\t}}

{_ita_cede_dec("ITA_pve_cede_kosovo_debar_ulcinj_to_alb", [802, 970, 1085])}

{_ita_cede_dec("ITA_pve_cede_skopje_to_alb", [1086])}

{_ita_cede_dec("ITA_pve_cede_ioannina_to_alb", [1084])}

{_ita_cede_dec("ITA_pve_cede_corfu_to_alb", [1083])}

{_ita_cede_dec("ITA_pve_cede_presevo_sandzak_to_alb", [1091, 1092])}

{_ita_core_dec("ITA_pve_core_corsica", [1], cost=25)}

{_ita_core_dec("ITA_pve_core_ticino", [846], cost=25)}

{_ita_core_dec("ITA_pve_core_french_riviera_alps", [32, 21, 851, 735], cost=50)}

{_ita_core_dec("ITA_pve_core_tunisia", [458], cost=25)}

{_ita_core_dec("ITA_pve_core_malta", [116], cost=25)}

{_ita_core_dec("ITA_pve_core_balearics", [177], cost=25)}

{_ita_core_dec("ITA_pve_core_dalmatia_montenegro", [103, 105, 163], cost=50)}
}}

BUL_pve_unification_cat = {{

\tBUL_pve_core_macedonia_serbia_thrace = {{
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 25

\t\tavailable = {{
\t\t\tOR = {{
\t\t\t\t106 = {{ is_controlled_by = ROOT }}
\t\t\t\t803 = {{ is_controlled_by = ROOT }}
\t\t\t\t184 = {{ is_controlled_by = ROOT }}
\t\t\t\t1094 = {{ is_controlled_by = ROOT }}
\t\t\t}}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 106 state = 803 state = 184 state = 1094 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\t106 = {{ if = {{ limit = {{ is_controlled_by = ROOT }} add_core_of = BUL }} }}
\t\t\t803 = {{ if = {{ limit = {{ is_controlled_by = ROOT }} add_core_of = BUL }} }}
\t\t\t184 = {{ if = {{ limit = {{ is_controlled_by = ROOT }} add_core_of = BUL }} }}
\t\t\t1094 = {{ if = {{ limit = {{ is_controlled_by = ROOT }} add_core_of = BUL }} }}
\t\t}}

\t\tai_will_do = {{ factor = 100 }}
\t}}

\tBUL_pve_core_edirne = {{
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 25

\t\tavailable = {{
\t\t\t341 = {{ is_controlled_by = ROOT }}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = 341 }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tadd_state_core = 341
\t\t}}

\t\tai_will_do = {{ factor = 100 }}
\t}}
}}
"""
    (mod_dir / "common" / "decisions" / "zz_pve_ita_decisions.txt").write_text(
        ita_bul_content, encoding="utf-8"
    )

    alb_cat_content = """ALB_pve_decisions_cat = {
\ticon = GFX_decision_category_generic_formable_nations
\tallowed = { original_tag = ALB }
\tvisible = { original_tag = ALB }
\tpriority = 95
}
"""
    (mod_dir / "common" / "decisions" / "categories" / "zz_pve_alb_decisions_cat.txt").write_text(
        alb_cat_content, encoding="utf-8"
    )

    def _alb_integrate_dec(sid: int) -> str:
        return f"""\tALB_pve_integrate_state_{sid} = {{
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 50
\t\tdays_remove = 60

\t\tvisible = {{
\t\t\tNOT = {{ {sid} = {{ is_core_of = ROOT }} }}
\t\t\tOR = {{
\t\t\t\t{sid} = {{ is_controlled_by = ROOT }}
\t\t\t\t{sid} = {{ is_claimed_by = ROOT }}
\t\t\t}}
\t\t}}

\t\tavailable = {{
\t\t\t{sid} = {{ is_controlled_by = ROOT }}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = {sid} }}
\t\t}}

\t\tremove_effect = {{
\t\t\t{sid} = {{ add_core_of = ROOT }}
\t\t\thidden_effect = {{ pve_refresh_all_endonyms = yes }}
\t\t}}

\t\tai_will_do = {{ factor = 80 }}
\t}}"""

    alb_integ_blocks = "\n\n".join(
        _alb_integrate_dec(sid) for sid in (1085, 1092, 1086, 1084, 1083, 1093)
    )

    def _alb_resettle_dec(sid: int) -> str:
        return f"""\tALB_pve_integrate_state_{sid} = {{
\t\ticon = GFX_decision_generic_operation
\t\tfire_only_once = yes
\t\tcost = 100
\t\tdays_remove = 120

\t\tvisible = {{
\t\t\tOR = {{
\t\t\t\thas_cosmetic_tag = ALB_SHQIPERIA
\t\t\t\thas_cosmetic_tag = ALB_ILLYRIA
\t\t\t}}
\t\t\tNOT = {{ {sid} = {{ is_core_of = ROOT }} }}
\t\t}}

\t\tavailable = {{
\t\t\t{sid} = {{ is_controlled_by = ROOT }}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ state = {sid} }}
\t\t}}

\t\tremove_effect = {{
\t\t\t{sid} = {{ add_core_of = ROOT }}
\t\t\thidden_effect = {{ pve_refresh_all_endonyms = yes }}
\t\t}}

\t\tai_will_do = {{ factor = 60 }}
\t}}"""

    alb_resettle_blocks = "\n\n".join(_alb_resettle_dec(sid) for sid in (108, 803))
    shqiperia_states = (44, 805, 934, 802, 970, 1085, 1092, 1091, 1086, 1084, 1083)
    shqiperia_avail = "\n".join(
        f"\t\t\t{s} = {{ is_controlled_by = ROOT is_core_of = ROOT }}"
        for s in shqiperia_states
    )
    shqiperia_hl = " ".join(f"state = {s}" for s in shqiperia_states)

    illyria_core_states = (103, 104, 105, 109, 163, 804, 852, 853)
    illyria_req_states = (103, 104, 109, 804, 853)
    illyria_avail = "\n".join(
        f"\t\t\t{s} = {{ is_controlled_by = ROOT }}" for s in illyria_req_states
    )
    illyria_hl = " ".join(f"state = {s}" for s in illyria_core_states)
    illyria_eff = "\n".join(
        f"\t\t\t{s} = {{ add_core_of = ROOT }}" for s in illyria_core_states
    )

    alb_dec_content = f"""ALB_pve_decisions_cat = {{

{alb_integ_blocks}

{alb_resettle_blocks}

\tALB_pve_form_shqiperia = {{
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 25

\t\tvisible = {{
\t\t\tNOT = {{ has_cosmetic_tag = ALB_SHQIPERIA }}
\t\t\tNOT = {{ has_cosmetic_tag = ALB_ILLYRIA }}
\t\t}}

\t\tavailable = {{
{shqiperia_avail}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ {shqiperia_hl} }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tset_cosmetic_tag = ALB_SHQIPERIA
\t\t\tadd_stability = 0.10
\t\t\tadd_war_support = 0.10
\t\t\tadd_research_slot = 1
\t\t\tadd_ideas = alb_pve_bashkimi_kombetar_idea
\t\t\thidden_effect = {{ pve_refresh_all_endonyms = yes }}
\t\t}}

\t\tai_will_do = {{ factor = 100 }}
\t}}

\tALB_pve_form_illyria = {{
\t\ticon = generic_form_nation
\t\tfire_only_once = yes
\t\tcost = 50

\t\tvisible = {{
\t\t\tNOT = {{ has_cosmetic_tag = ALB_ILLYRIA }}
\t\t}}

\t\tavailable = {{
\t\t\t802 = {{ is_controlled_by = ROOT is_core_of = ROOT }}
\t\t\t1085 = {{ is_controlled_by = ROOT is_core_of = ROOT }}
{illyria_avail}
\t\t}}

\t\thighlight_states = {{
\t\t\thighlight_state_targets = {{ {illyria_hl} }}
\t\t}}

\t\tcomplete_effect = {{
\t\t\tset_cosmetic_tag = ALB_ILLYRIA
{illyria_eff}
\t\t\tadd_stability = 0.15
\t\t\tadd_war_support = 0.15
\t\t\thidden_effect = {{ pve_refresh_all_endonyms = yes }}
\t\t}}

\t\tai_will_do = {{ factor = 100 }}
\t}}
}}
"""
    (mod_dir / "common" / "decisions" / "zz_pve_alb_decisions.txt").write_text(
        alb_dec_content, encoding="utf-8"
    )


def write_overlord_colored_autonomies(game_dir: Path, mod_dir: Path) -> None:
    """Force every autonomy state (all puppets) to inherit its overlord's map color."""
    src_dir = game_dir / "common" / "autonomous_states"
    dst_dir = mod_dir / "common" / "autonomous_states"
    dst_dir.mkdir(parents=True, exist_ok=True)
    for fp in sorted(src_dir.glob("*.txt")):
        txt = fp.read_text(encoding="utf-8-sig", errors="ignore")
        txt = re.sub(r"\buse_overlord_color\s*=\s*no\b", "use_overlord_color = yes", txt)
        if "use_overlord_color = yes" not in txt:
            txt = re.sub(
                r"(\bid\s*=\s*\S+)",
                r"\1\n\tuse_overlord_color = yes",
                txt,
                count=1,
            )
        (dst_dir / fp.name).write_text(txt, encoding="utf-8")


def write_country_leader_traits_and_alb_char(game_dir: Path, mod_dir: Path) -> None:
    """Create custom PVE traits and patch ALB.txt so King Zog has small/army portraits for ITA."""
    traits_out = mod_dir / "common" / "country_leader" / "zz_pve_traits.txt"
    traits_out.parent.mkdir(parents=True, exist_ok=True)
    traits_out.write_text(
        """leader_traits = {
\tPVE_exiled_king_zog_advisor_trait = {
\t\trandom = no
\t\tsprite = 13
\t\tpolitical_power_factor = 0.10
\t\tstability_factor = 0.05
\t\tcompliance_gain = 0.05
\t\tresistance_target = -0.10
\t\tsubjects_autonomy_gain = -0.3
\t}
}
""",
        encoding="utf-8",
    )

    src_alb = game_dir / "common" / "characters" / "ALB.txt"
    dst_alb = mod_dir / "common" / "characters" / "ALB.txt"
    dst_alb.parent.mkdir(parents=True, exist_ok=True)
    alb = src_alb.read_text(encoding="utf-8-sig", errors="ignore")
    old_zog_portraits = (
        "\t\tportraits = {\n"
        "\t\t\tcivilian = {\n"
        "\t\t\t\tlarge = GFX_portrait_King_Zog\n"
        "\t\t\t}\n"
        "\t\t}"
    )
    new_zog_portraits = (
        "\t\tportraits = {\n"
        "\t\t\tcivilian = {\n"
        "\t\t\t\tlarge = GFX_portrait_King_Zog\n"
        "\t\t\t\tsmall = GFX_idea_ALB_king_zog\n"
        "\t\t\t}\n"
        "\t\t\tarmy = {\n"
        "\t\t\t\tlarge = GFX_portrait_King_Zog\n"
        "\t\t\t\tsmall = GFX_idea_ALB_king_zog\n"
        "\t\t\t}\n"
        "\t\t}"
    )
    assert old_zog_portraits in alb, "ALB_king_zog portraits block not found"
    alb = alb.replace(old_zog_portraits, new_zog_portraits, 1)
    dst_alb.write_text(alb, encoding="utf-8")


def write_cosmetic_tags_and_flags(game_dir: Path, mod_dir: Path) -> None:
    """Append cosmetic map colors and render clean procedural flags for all sizes (no copyrighted vanilla flags copied)."""
    src_cos = game_dir / "common" / "countries" / "cosmetic.txt"
    dst_cos = mod_dir / "common" / "countries" / "cosmetic.txt"
    dst_cos.parent.mkdir(parents=True, exist_ok=True)
    base_cos = src_cos.read_text(encoding="utf-8-sig", errors="ignore")
    # CRI_SS_ORDENSSTAAT intentionally omits color overrides so use_overlord_color applies!
    extra_cos = """
GER_gross_nordgermanisches_reich = {
\tcolor = rgb { 48 56 64 }
\tcolor_ui = rgb { 48 56 64 }
}

BRA_PVE_SUEDAMERIKA = {
\tcolor = rgb { 5 5 5 }
\tcolor_ui = rgb { 12 12 12 }
}

MEX_PVE_MITTELAMERIKA = {
\tcolor = rgb { 5 5 5 }
\tcolor_ui = rgb { 12 12 12 }
}

OCC_SS_ORDENSSTAAT_BURGUND = {
\tcolor = rgb { 36 30 34 }
\tcolor_ui = rgb { 48 38 44 }
}

FER_JAP_KYOKUTO = {
\tcolor = rgb { 214 175 112 }
\tcolor_ui = rgb { 214 175 112 }
}

EGY_ITA_PROTECTORATE = {
\tcolor = rgb { 46 116 64 }
\tcolor_ui = rgb { 46 116 64 }
}

ALB_SHQIPERIA = {
\tcolor = rgb { 145 25 32 }
\tcolor_ui = rgb { 145 25 32 }
}

ALB_ILLYRIA = {
\tcolor = rgb { 115 20 45 }
\tcolor_ui = rgb { 115 20 45 }
}
"""
    dst_cos.write_text(base_cos + extra_cos, encoding="utf-8")

    # 1. Nordic-Reich War Ensign (charcoal + white + iron-crimson Nordic cross)
    nord_img = Image.new("RGBA", (82, 52), (32, 36, 42, 255))
    nd = ImageDraw.Draw(nord_img)
    nd.rectangle((0, 20, 82, 32), fill=(230, 226, 214, 255))
    nd.rectangle((24, 0, 36, 52), fill=(230, 226, 214, 255))
    nd.rectangle((0, 22, 82, 30), fill=(156, 24, 28, 255))
    nd.rectangle((26, 0, 34, 52), fill=(156, 24, 28, 255))
    nd.ellipse((21, 17, 39, 35), fill=(24, 26, 30, 255), outline=(218, 182, 78, 255), width=2)

    def _render_double_eagle_flag(
        bg_rgb: tuple[int, int, int],
        border_rgb: tuple[int, int, int] | None = None,
        with_crown: bool = False,
        with_illyria_star: bool = False,
    ) -> Image.Image:
        """Render a crisp 4x-supersampled double-headed eagle banner (82x52)."""
        W, H = 328, 208
        cx, cy = W // 2, H // 2 + 6
        img = Image.new("RGBA", (W, H), (*bg_rgb, 255))
        d = ImageDraw.Draw(img)
        if border_rgb is not None:
            d.rectangle((4, 4, W - 5, H - 5), outline=(*border_rgb, 255), width=6)

        blk = (14, 14, 18, 255)
        gold = (226, 188, 74, 255)

        def _sym_poly(pts: list[tuple[int, int]], fill: tuple[int, int, int, int] = blk) -> None:
            d.polygon(pts, fill=fill)
            d.polygon([(W - x, y) for (x, y) in pts], fill=fill)

        # Torso & tail feathers
        d.polygon(
            [(cx - 16, cy - 26), (cx + 16, cy - 26), (cx + 12, cy + 28), (cx, cy + 36), (cx - 12, cy + 28)],
            fill=blk,
        )
        # Central + side tail plumes
        d.polygon([(cx - 6, cy + 30), (cx + 6, cy + 30), (cx + 10, cy + 62), (cx, cy + 70), (cx - 10, cy + 62)], fill=blk)
        _sym_poly([(cx - 10, cy + 28), (cx - 24, cy + 54), (cx - 14, cy + 58), (cx - 5, cy + 34)])
        _sym_poly([(cx - 14, cy + 22), (cx - 34, cy + 42), (cx - 26, cy + 47), (cx - 10, cy + 28)])

        # Spread wings (upper shoulder + 5 primary feathers)
        _sym_poly([
            (cx - 14, cy - 18), (cx - 46, cy - 42), (cx - 88, cy - 46),
            (cx - 82, cy - 28), (cx - 42, cy - 10), (cx - 12, cy + 4),
        ])
        for i in range(5):
            fy = cy - 40 + i * 13
            fx_tip = cx - 94 + i * 11
            _sym_poly([
                (cx - 30, cy - 16 + i * 6),
                (fx_tip, fy),
                (fx_tip + 10, fy + 8),
                (cx - 24, cy - 8 + i * 6),
            ])

        # Legs & talons
        _sym_poly([(cx - 12, cy + 20), (cx - 32, cy + 36), (cx - 26, cy + 42), (cx - 8, cy + 26)])
        _sym_poly([(cx - 32, cy + 36), (cx - 44, cy + 42), (cx - 34, cy + 48)])

        # Necks & eagle heads + beaks
        _sym_poly([
            (cx - 6, cy - 22), (cx - 16, cy - 48), (cx - 28, cy - 58),
            (cx - 42, cy - 56), (cx - 46, cy - 48), (cx - 32, cy - 44),
            (cx - 22, cy - 38), (cx - 12, cy - 18),
        ])
        # Open beak
        _sym_poly([(cx - 44, cy - 56), (cx - 56, cy - 52), (cx - 45, cy - 49)])

        if with_crown:
            # Skanderbeg / Royal golden crown above the two heads
            d.polygon(
                [(cx - 24, cy - 66), (cx + 24, cy - 66), (cx + 28, cy - 82), (cx + 12, cy - 72),
                 (cx, cy - 86), (cx - 12, cy - 72), (cx - 28, cy - 82)],
                fill=gold,
            )

        if with_illyria_star:
            # Illyrian golden crescent & 6-point star on chest
            d.ellipse((cx - 18, cy - 12, cx + 18, cy + 22), fill=gold)
            d.ellipse((cx - 14, cy - 18, cx + 14, cy + 12), fill=blk)
            d.polygon([(cx, cy - 14), (cx + 4, cy - 4), (cx + 13, cy - 4), (cx + 6, cy + 2),
                       (cx + 9, cy + 11), (cx, cy + 5), (cx - 9, cy + 11), (cx - 6, cy + 2),
                       (cx - 13, cy - 4), (cx - 4, cy - 4)], fill=gold)

        return img.resize((82, 52), Image.Resampling.LANCZOS)

    # 2. Albanian & Illyrian banners
    alb_img = _render_double_eagle_flag((180, 18, 22), border_rgb=None, with_crown=False)
    illyria_img = _render_double_eagle_flag((118, 16, 42), border_rgb=(224, 184, 72), with_crown=True, with_illyria_star=True)

    # 4. Pitch-black banners for South & Central America
    black_img = Image.new("RGBA", (82, 52), (5, 5, 5, 255))

    for subdir in ("", "medium", "small"):
        dst_dir = mod_dir / "gfx" / "flags" / subdir if subdir else mod_dir / "gfx" / "flags"
        dst_dir.mkdir(parents=True, exist_ok=True)
        for tag in ("GER_gross_nordgermanisches_reich", "CRI_SS_ORDENSSTAAT"):
            write_tga_flag(nord_img, dst_dir / f"{tag}_fascism.tga", subdir)
            write_tga_flag(nord_img, dst_dir / f"{tag}.tga", subdir)
        for suf in ("", "_neutrality", "_fascism", "_democratic", "_communism"):
            write_tga_flag(alb_img, dst_dir / f"ALB_SHQIPERIA{suf}.tga", subdir)
            write_tga_flag(illyria_img, dst_dir / f"ALB_ILLYRIA{suf}.tga", subdir)

        for ctag in ("BRA_PVE_SUEDAMERIKA", "MEX_PVE_MITTELAMERIKA"):
            for suffix in ("", "_neutrality", "_fascism", "_democratic", "_communism"):
                write_tga_flag(black_img, dst_dir / f"{ctag}{suffix}.tga", subdir)
