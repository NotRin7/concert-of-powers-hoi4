#!/usr/bin/env python3
"""Standalone repository validator (works both locally with HOI4 and in CI without HOI4)."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

MOD_DIR = Path(__file__).resolve().parent.parent
GENERATED_DIRS = ("common", "events", "gfx", "history", "interface", "localisation", "map")

REQUIRED_STATE_BUILDINGS = {
    "arms_factory": 6,
    "industrial_complex": 6,
    "anti_air_building": 3,
    "air_base": 1,
    "synthetic_refinery": 1,
    "fuel_silo": 1,
    "radar_station": 1,
    "rocket_site_spawn": 1,
    "nuclear_reactor_spawn": 1,
    "stronghold_network": 1,
}
PARENT_AND_CHILD_STATES = {
    17, 18, 35, 36, 45, 105, 106, 108, 109, 185, 802, 803, 845, 849, 980,
    1082, 1083, 1084, 1085, 1086, 1087, 1088, 1089, 1090, 1091, 1092, 1093, 1094,
}

# Build forbidden personal-leak patterns dynamically so this file itself never triggers them.
_FORBIDDEN_PATTERNS = [
    re.compile("/" + "home/" + r"[A-Za-z0-9._-]+(?:/|\b)"),
    re.compile("/" + "Users/" + r"[A-Za-z0-9._-]+(?:/|\b)"),
    re.compile(r"[A-Za-z]:[\\/]" + "Users" + r"[\\/](?!Public\b|Default\b|steamuser\b)[A-Za-z0-9._-]+"),
    re.compile("192" + r"\." + "168" + r"\."),
    re.compile("neue_map" + r"\.hoi4"),
    re.compile("GER_1936_01_01_12" + r"\.hoi4"),
    re.compile("pax" + "_historia", re.I),
    re.compile("pax" + "historia", re.I),
    re.compile("pax" + r"\s*&\s*" + "macht", re.I),
    re.compile("sk-" + "or-v1-"),
    re.compile("sk-" + "proj-"),
    re.compile("gh" + "p_[A-Za-z0-9]{20,}"),
    re.compile("github" + "_pat_"),
    re.compile("BEGIN " + r"(?:RSA|OPENSSH|EC) " + "PRIVATE KEY"),
]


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


def _strip_comments_and_quotes(text: str) -> str:
    out: list[str] = []
    i, n = 0, len(text)
    in_quote = False
    while i < n:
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
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _check_no_personal_leaks(mod_dir: Path) -> None:
    text_exts = {".py", ".sh", ".bat", ".yml", ".txt", ".gui", ".gfx", ".lua", ".mod", ".md", ".service", ".json", ".toml"}
    for fp in sorted(mod_dir.rglob("*")):
        if not fp.is_file() or ".git" in fp.parts or "__pycache__" in fp.parts:
            continue
        if fp.suffix.lower() not in text_exts and not fp.name.startswith("Dockerfile"):
            continue
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        for pat in _FORBIDDEN_PATTERNS:
            m = pat.search(txt)
            assert m is None, f"Forbidden machine-specific string {m.group(0)!r} found in {fp}"


def validate_repo(mod_dir: Path = MOD_DIR, game_dir: Path | None = None) -> None:
    """Validate structure, privacy hygiene, provinces, buildings, syntax braces, BOMs, game_rule placement, and sprites."""
    _check_no_personal_leaks(mod_dir)

    assert (mod_dir / "descriptor.mod").exists(), "Missing root descriptor.mod"
    assert (mod_dir / "thumbnail.png").exists(), "Missing root thumbnail.png"

    mod_state_files: dict[int, Path] = {}
    for p in (mod_dir / "history" / "states").glob("*.txt"):
        idm = re.search(r"\bid\s*=\s*(\d+)", re.sub(r"#.*", "", p.read_text(encoding="utf-8-sig")))
        assert idm, f"Missing state id in {p}"
        mod_state_files[int(idm.group(1))] = p

    def _provs_of(fp: Path) -> set[int]:
        raw = re.sub(r"#.*", "", fp.read_text(encoding="utf-8-sig"))
        pm = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", raw)
        assert pm, f"Missing provinces block in {fp}"
        provs = [int(x) for x in pm.group(1).split()]
        assert len(provs) == len(set(provs)), f"Duplicate province inside {fp}"
        return set(provs)

    assert 1085 in mod_state_files and 105 in mod_state_files, "Missing state 1085 or 105"
    assert 1091 in mod_state_files and 1092 in mod_state_files, "Missing state 1091 or 1092"
    p1085 = _provs_of(mod_state_files[1085])
    p105 = _provs_of(mod_state_files[105])
    p1091 = _provs_of(mod_state_files[1091])
    p1092 = _provs_of(mod_state_files[1092])
    assert p1085 == {6913, 9809}, f"State 1085 provinces mismatch: {p1085}"
    assert p105 == {9821, 11858}, f"State 105 provinces mismatch: {p105}"
    assert p1091 == {9906, 11832}, f"State 1091 provinces mismatch: {p1091}"
    assert p1092 == {937, 3922}, f"State 1092 provinces mismatch: {p1092}"

    total_states_checked = len(mod_state_files)
    if game_dir is not None and (game_dir / "history" / "states").exists():
        van_state_files = {
            int(re.search(r"\bid\s*=\s*(\d+)", re.sub(r"#.*", "", p.read_text(encoding="utf-8-sig"))).group(1)): p
            for p in (game_dir / "history" / "states").glob("*.txt")
        }
        assert len(van_state_files) == 1081
        van_provs_all: set[int] = set()
        for p in van_state_files.values():
            van_provs_all.update(_provs_of(p))

        combined_provs: Counter[int] = Counter()
        state_prov_map: dict[int, set[int]] = {}
        for sid in range(1, 1095):
            sf = mod_state_files.get(sid) or van_state_files.get(sid)
            assert sf is not None, f"Missing state {sid}"
            pset = _provs_of(sf)
            state_prov_map[sid] = pset
            combined_provs.update(pset)
        assert not [p for p, c in combined_provs.items() if c > 1], "Duplicate provinces across states!"
        assert set(combined_provs.keys()) == van_provs_all, "Province mismatch vs vanilla!"

        land_provs: set[int] = set()
        with (game_dir / "map" / "definition.csv").open(encoding="utf-8", errors="ignore") as f:
            for line in f:
                parts = line.strip().split(";")
                if len(parts) >= 5 and parts[0].isdigit() and parts[4].lower() == "land":
                    land_provs.add(int(parts[0]))
        b_counts: dict[int, Counter[str]] = defaultdict(Counter)
        for line in (mod_dir / "map" / "buildings.txt").read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                parts = line.split(";")
                b_counts[int(parts[0])][parts[1]] += 1
        for sid in range(1, 1095):
            c = b_counts[sid]
            for btype, req in REQUIRED_STATE_BUILDINGS.items():
                assert c[btype] == req, f"State {sid} {btype}={c[btype]} != {req}"
            if sid in PARENT_AND_CHILD_STATES:
                n_land = len(state_prov_map[sid] & land_provs)
                assert c["bunker"] == n_land and c["supply_node"] == n_land
        total_states_checked = 1094

    to_check: list[Path] = [mod_dir / "descriptor.mod"]
    for gd in GENERATED_DIRS:
        p = mod_dir / gd
        if p.exists():
            to_check.extend(p.rglob("*.txt"))
            to_check.extend(p.rglob("*.gui"))
            to_check.extend(p.rglob("*.gfx"))
    for fp in to_check:
        cleaned = _strip_comments_and_quotes(fp.read_text(encoding="utf-8-sig", errors="ignore"))
        assert cleaned.count("{") == cleaned.count("}"), f"Brace mismatch in {fp}"

    for gd in GENERATED_DIRS:
        p = mod_dir / gd
        if not p.exists():
            continue
        for fp in sorted(p.rglob("*")):
            if not fp.is_file():
                continue
            has_bom = fp.read_bytes().startswith(b"\xef\xbb\xbf")
            if fp.suffix == ".yml":
                assert has_bom, f"Missing UTF-8 BOM in {fp}"
                for lno, line in enumerate(fp.read_bytes()[3:].decode("utf-8").splitlines()[1:], start=2):
                    if line.strip() and not line.strip().startswith("#"):
                        assert line.count('"') == 2, f"Bad quotes in {fp}:{lno}: {line}"
            elif fp.suffix in {".txt", ".lua", ".mod", ".gui", ".gfx"}:
                assert not has_bom, f"Unexpected UTF-8 BOM in {fp}"
    assert not (mod_dir / "descriptor.mod").read_bytes().startswith(b"\xef\xbb\xbf"), "BOM in descriptor.mod"

    on_actions_fp = mod_dir / "common" / "on_actions" / "zz_pve_clean_map_on_actions.txt"
    for zz_fp in (mod_dir / "common").rglob("zz_*.txt"):
        zz_txt = zz_fp.read_text(encoding="utf-8", errors="ignore")
        if zz_fp == on_actions_fp:
            assert zz_txt.count("has_game_rule") == 7, f"Expected 7 has_game_rule in on_actions, got {zz_txt.count('has_game_rule')}"
            assert zz_txt.rfind("has_game_rule") < zz_txt.index("\ton_weekly = {")
        else:
            assert "has_game_rule" not in zz_txt, f"Unexpected has_game_rule in {zz_fp}"

    mod_sprites: set[str] = set()
    for gfx_fp in (mod_dir / "interface").rglob("*.gfx"):
        for sm in re.finditer(r'\bname\s*=\s*"?([A-Za-z0-9_.-]+)"?', gfx_fp.read_text(encoding="utf-8", errors="ignore")):
            mod_sprites.add(sm.group(1))
    for req_sp in (
        "GFX_eu_diplo_icon",
        "GFX_dec_cat_ita_mare_nostrum",
        "GFX_cop_mainmenu_logo",
        "GFX_cop_topbar_chancellery",
    ):
        assert req_sp in mod_sprites, f"Missing required mod sprite {req_sp}"
    for old_sp in ("GFX_cop_topbar_groups", "GFX_cop_topbar_treaty", "GFX_cop_topbar_settings"):
        assert old_sp not in mod_sprites, f"Removed sprite {old_sp} must not be defined"
    for old_dds in ("cop_topbar_groups.dds", "cop_topbar_treaty.dds", "cop_topbar_settings.dds"):
        assert not (mod_dir / "gfx" / "interface" / old_dds).exists(), f"Removed sprite file {old_dds} must not exist"

    assert not (mod_dir / "interface" / "zz_axis_polycracy.gui").exists(), "Removed Polycracy GUI must not exist"
    assert not (mod_dir / "common" / "decisions" / "categories" / "zz_eu_diplo_cat.txt").exists(), (
        "Removed EU diplo decision category must not exist"
    )
    assert not (mod_dir / "common" / "decisions" / "zz_eu_diplo_decisions.txt").exists(), (
        "Removed EU diplo decisions must not exist"
    )
    assert (mod_dir / "interface" / "alerts.gui").exists(), "Missing shifted alerts.gui"
    alerts_txt = (mod_dir / "interface" / "alerts.gui").read_text(encoding="utf-8")
    assert re.search(r"x\s*=\s*722\s+y\s*=\s*38", alerts_txt), "alerts.gui alerticon_startposition not shifted to 722"
    assert re.search(r"x\s*=\s*778\s+y\s*=\s*38", alerts_txt), "alerts.gui alerticon_startposition_extended not shifted to 778"
    assert (mod_dir / "interface" / "frontendmainview.gui").exists(), "Missing patched frontendmainview.gui"
    sg_txt = (mod_dir / "common" / "scripted_guis" / "zz_eu_diplomacy_gui.txt").read_text(encoding="utf-8")
    assert "cop_topbar_chancellery_btn_click" in sg_txt, "zz_eu_diplomacy_gui.txt missing cop_topbar_chancellery_btn_click"
    ev_txt = (mod_dir / "events" / "zz_eu_diplo_events.txt").read_text(encoding="utf-8")
    assert "id = eu_diplo_events.5" in ev_txt, "zz_eu_diplo_events.txt missing incoming civ lease expiry event eu_diplo_events.5"
    eu_gfx_txt = (mod_dir / "interface" / "zz_eu_diplomacy.gfx").read_text(encoding="utf-8")
    assert 'effectFile = "gfx/FX/buttonstate.lua"' in eu_gfx_txt, "zz_eu_diplomacy.gfx missing buttonstate.lua shader"
    eu_gui_txt = (mod_dir / "interface" / "zz_eu_diplomacy.gui").read_text(encoding="utf-8")
    assert "cop_topbar_chancellery_btn" in eu_gui_txt, "zz_eu_diplomacy.gui missing cop_topbar_chancellery_btn"
    for removed_w in (
        "cop_topbar_groups_btn",
        "cop_topbar_treaty_btn",
        "cop_topbar_settings_btn",
        "eu_diplo_main_window",
        "cop_chancellery_window",
        "cop_groups_window",
        "cop_settings_window",
        "eu_diplo_state_bar_window",
    ):
        assert removed_w not in eu_gui_txt, f"Removed GUI element {removed_w} must not exist in zz_eu_diplomacy.gui"
    eff_txt = (mod_dir / "common" / "scripted_effects" / "zz_eu_diplomacy_effects.txt").read_text(encoding="utf-8")
    assert "target = var:eu_diplo_partner transfer_troops" not in eff_txt, (
        "Invalid annex_country target = var:eu_diplo_partner in zz_eu_diplomacy_effects.txt"
    )
    for oa_fp in (mod_dir / "common" / "on_actions").glob("*.txt"):
        assert "cop_map_picker_open" not in oa_fp.read_text(encoding="utf-8", errors="ignore"), (
            f"cop_map_picker_open must not be auto-enabled in {oa_fp.name}"
        )
    for yml_fp in (mod_dir / "localisation").rglob("*.yml"):
        yml_txt = yml_fp.read_text(encoding="utf-8-sig", errors="ignore")
        assert "EU4" not in yml_txt, f"Unexpected EU4 wording in {yml_fp}"
        for bad_tok in ("[AN]", "[AUS]", "[ON]", "[OFF]"):
            assert bad_tok not in yml_txt, f"Invalid Clausewitz bracket token {bad_tok} in {yml_fp}"
    for gd in ("common", "events"):
        sub_p = mod_dir / gd
        if sub_p.exists():
            for txt_fp in sub_p.rglob("*.txt"):
                txt_body = txt_fp.read_text(encoding="utf-8", errors="ignore")
                assert 'log = "[COP_' not in txt_body and 'log = "[AI_DIPLO_' not in txt_body, (
                    f"Bracketed Clausewitz log marker found in {txt_fp}"
                )
                assert "country = var:" not in txt_body, f"Invalid variable target syntax 'country = var:' in {txt_fp}"

    if game_dir is not None and (game_dir / "interface").exists():
        assert (mod_dir / "gfx" / "interface" / "topbar" / "background_extended.dds").exists(), (
            "Missing extended Vanilla topbar background_extended.dds"
        )
        all_sprites = set(mod_sprites)
        for gfx_fp in (game_dir / "interface").rglob("*.gfx"):
            for sm in re.finditer(r'\bname\s*=\s*"?([A-Za-z0-9_.-]+)"?', gfx_fp.read_text(encoding="utf-8", errors="ignore")):
                all_sprites.add(sm.group(1))
        for cat_fp in (mod_dir / "common" / "decisions" / "categories").glob("zz_*.txt"):
            ctxt = cat_fp.read_text(encoding="utf-8")
            for m in re.finditer(r"\bicon\s*=\s*([A-Za-z0-9_]+)", ctxt):
                ic = m.group(1)
                assert ic in all_sprites or f"GFX_decision_category_{ic}" in all_sprites, ic
            for m in re.finditer(r"\bpicture\s*=\s*([A-Za-z0-9_]+)", ctxt):
                pic = m.group(1)
                assert pic in all_sprites or f"GFX_decision_cat_{pic}" in all_sprites, pic

    for gui_fp in (mod_dir / "interface").rglob("*.gui"):
        gtxt = gui_fp.read_text(encoding="utf-8")
        for m in re.finditer(r"instantTextBoxType\s*=\s*\{", gtxt):
            blk = gtxt[m.end() - 1 : _find_matching_brace(gtxt, m.end() - 1) + 1]
            assert "font =" in blk, f"Missing font in instantTextBoxType in {gui_fp.name}: {blk[:60]}"

    print(
        f"REPO_VALID_OK v3.3.1 states_checked={total_states_checked} mod_states={len(mod_state_files)} "
        f"state_1085_provs={sorted(p1085)} mod_sprites={len(mod_sprites)} checked_files={len(to_check)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Konzert der Mächte (Concert of Powers) HOI4 repository.")
    parser.add_argument("--game-dir", type=Path, default=None, help="Optional Vanilla HOI4 install path for full vanilla checks.")
    args = parser.parse_args()
    validate_repo(MOD_DIR, args.game_dir)


if __name__ == "__main__":
    main()
