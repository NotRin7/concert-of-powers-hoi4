"""Custom states (1082-1090), split parent states, and pixel-accurate map/buildings.txt."""

from __future__ import annotations

import math
import re
import struct
from collections import Counter, defaultdict
from pathlib import Path

REQUIRED_STATE_BUILDINGS: dict[str, int] = {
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

PER_PROVINCE_BUILDINGS: set[str] = {
    "bunker",
    "supply_node",
    "special_project_facility_spawn",
    "dam_spawn",
    "landmark_spawn",
    "locks_spawn",
    "naval_base_spawn",
    "coastal_bunker",
    "naval_supply_hub",
    "naval_headquarters",
}

PARENT_AND_CHILD_STATES: set[int] = {
    17, 18, 35, 36, 45, 105, 106, 108, 109, 185, 802, 803, 845, 849, 980,
    1082, 1083, 1084, 1085, 1086, 1087, 1088, 1089, 1090, 1091, 1092, 1093, 1094,
}

# Province -> new state ID for every moved province
MOVED_PROV_TO_STATE: dict[int, int] = {
    6683: 1082, 9638: 1082,
    11580: 45,
    10203: 1083,
    841: 1084, 3914: 1084, 9805: 1084, 9837: 1084, 9916: 1084,
    6953: 802,
    6913: 1085, 9809: 1085,
    974: 1086, 3865: 1086, 3882: 1086,
    9906: 1091, 11832: 1091,
    937: 1092, 3922: 1092,
    6979: 1093, 11998: 1093,
    630: 1094, 9756: 1094, 11868: 1094, 11887: 1094,
    11562: 1087,
    9309: 1088, 9363: 1088, 9403: 1088, 11318: 1088,
    3488: 1089,
    521: 1090, 3560: 1090, 5291: 1090, 11516: 1090,
}


def _render_state(
    sid: int,
    manpower: int,
    category: str,
    owner: str,
    cores: list[str],
    provinces: list[int],
    vps: list[tuple[int, int | float]] | None = None,
    buildings: list[str] | None = None,
    resources: dict[str, int | float] | None = None,
    claims: list[str] | None = None,
    local_supplies: float = 0.0,
    extra_history: list[str] | None = None,
) -> str:
    res_block = ""
    if resources:
        res_lines = "\n".join(f"\t\t{k} = {v}" for k, v in resources.items())
        res_block = f"\tresources = {{\n{res_lines}\n\t}}\n"

    hist_parts: list[str] = [f"\t\towner = {owner}"]
    for tag in cores:
        hist_parts.append(f"\t\tadd_core_of = {tag}")
    for tag in claims or []:
        hist_parts.append(f"\t\tadd_claim_by = {tag}")
    for pid, val in vps or []:
        hist_parts.append(f"\t\tvictory_points = {{ {pid} {val} }}")
    b_lines = "\n".join(f"\t\t\t{line}" for line in (buildings or ["infrastructure = 2"]))
    hist_parts.append(f"\t\tbuildings = {{\n{b_lines}\n\t\t}}")
    for line in extra_history or []:
        hist_parts.append(line)
    hist_str = "\n".join(hist_parts)
    prov_str = " ".join(str(p) for p in sorted(provinces))
    return (
        f"state = {{\n"
        f"\tid = {sid}\n"
        f'\tname = "STATE_{sid}"\n'
        f"\tmanpower = {manpower}\n"
        f"{res_block}"
        f"\tstate_category = {category}\n"
        f"\thistory = {{\n"
        f"{hist_str}\n"
        f"\t}}\n"
        f"\tprovinces = {{\n"
        f"\t\t{prov_str}\n"
        f"\t}}\n"
        f"\tlocal_supplies = {local_supplies:.1f}\n"
        f"}}\n"
    )


def custom_state_specs() -> list[tuple[str, str]]:
    """Return (filename, content) for all 12 modified parent states and 9 new states."""
    return [
        # 1. Switzerland: 845 -> 845 + 1082 (Basel)
        (
            "845-Jura Mountains.txt",
            _render_state(
                845,
                manpower=1200000,
                category="town",
                owner="SWI",
                cores=["SWI"],
                provinces=[6666, 9622, 13124],
                vps=[(6666, 5)],
                buildings=["infrastructure = 3", "arms_factory = 1", "industrial_complex = 1"],
                resources={"aluminium": 18, "coal": 1},
            ),
        ),
        (
            "1082-Basel.txt",
            _render_state(
                1082,
                manpower=867296,
                category="town",
                owner="SWI",
                cores=["SWI"],
                provinces=[6683, 9638],
                vps=[(9638, 5)],
                buildings=["infrastructure = 3", "industrial_complex = 1"],
            ),
        ),
        # 2. Greece: 185 -> 185 + 1083 (Corfu) + 1084 (Ioannina)
        (
            "185-Epirus.txt",
            _render_state(
                185,
                manpower=410900,
                category="rural",
                owner="GRE",
                cores=["GRE"],
                provinces=[1106, 1205, 3980, 11786, 11895, 12001],
                vps=[(1205, 1)],
                buildings=["infrastructure = 2", "industrial_complex = 1", "air_base = 3"],
                resources={"chromium": 14, "steel": 14},
                local_supplies=6.0,
            ),
        ),
        (
            "1083-Corfu.txt",
            _render_state(
                1083,
                manpower=110000,
                category="small_island",
                owner="GRE",
                cores=["GRE"],
                provinces=[10203],
                vps=[(10203, 1)],
                buildings=["infrastructure = 2", "10203 = { naval_base = 1 }"],
            ),
        ),
        (
            "1084-Ioannina.txt",
            _render_state(
                1084,
                manpower=240000,
                category="rural",
                owner="GRE",
                cores=["GRE"],
                provinces=[841, 3914, 9805, 9837, 9916],
                vps=[(3914, 3), (841, 1), (9805, 1), (9837, 1), (9916, 1)],
                buildings=["infrastructure = 2", "9805 = { naval_base = 1 }"],
                local_supplies=3.0,
            ),
        ),
        # 3. Serbia/Kosovo/Presevo/Sandzak/Timok-Pirot: 108 -> 108 (Nis), 802 (+6953), 1091, 1092, 1094 (Timok-Pirot)
        (
            "108-Eastern Serbia.txt",
            _render_state(
                108,
                manpower=382000,
                category="town",
                owner="YUG",
                cores=["YUG", "SER"],
                provinces=[3939, 6970, 6998, 9602],
                vps=[(9602, 3)],
                buildings=["infrastructure = 2"],
                resources={"steel": 3},
                local_supplies=5.0,
            ),
        ),
        (
            "802-Kosovo.txt",
            _render_state(
                802,
                manpower=681000,
                category="rural",
                owner="YUG",
                cores=["YUG", "KOS", "SER"],
                claims=["ALB"],
                provinces=[6940, 6953, 9849, 9874, 9890],
                vps=[(6940, 3), (9849, 2), (6953, 1), (9874, 1), (9890, 1)],
                buildings=["infrastructure = 1"],
                resources={"steel": 2},
            ),
        ),
        # 4. Montenegro & Sandzak: 105 -> 105 + 1085 (Podgorica + Ulcinj, incl. 6913) + 1092 (Sandzak)
        (
            "105-Montenegro.txt",
            _render_state(
                105,
                manpower=380000,
                category="rural",
                owner="YUG",
                cores=["YUG", "MNT"],
                provinces=[9821, 11858],
                vps=[(9821, 1)],
                buildings=["infrastructure = 2", "industrial_complex = 1", "9821 = { naval_base = 1 }"],
                resources={"chromium": 20, "aluminium": 70},
                local_supplies=2.0,
            ),
        ),
        (
            "1085-Podgorica.txt",
            _render_state(
                1085,
                manpower=415500,
                category="rural",
                owner="YUG",
                cores=["YUG", "MNT"],
                provinces=[6913, 9809],
                vps=[(9809, 3), (6913, 1)],
                buildings=["infrastructure = 2", "9809 = { naval_base = 1 }"],
                local_supplies=2.0,
            ),
        ),
        # 5. Macedonia / Southern Serbia / Presevo -> 106 + 803 + 1086 (Skopje) + 1091 + 1092
        (
            "106-Macedonia.txt",
            _render_state(
                106,
                manpower=600650,
                category="rural",
                owner="YUG",
                cores=["YUG", "MAC"],
                claims=["BUL"],
                provinces=[907, 3833, 6886],
                vps=[(3833, 2)],
                buildings=["infrastructure = 2", "industrial_complex = 1", "air_base = 2"],
                resources={"chromium": 40, "aluminium": 10},
            ),
        ),
        (
            "803-Southern Serbia.txt",
            _render_state(
                803,
                manpower=80000,
                category="pastoral",
                owner="YUG",
                cores=["YUG", "SER"],
                claims=["BUL"],
                provinces=[11857],
                vps=[(11857, 1)],
                buildings=["infrastructure = 2"],
            ),
        ),
        (
            "1094-Timok Pirot.txt",
            _render_state(
                1094,
                manpower=210000,
                category="pastoral",
                owner="YUG",
                cores=["YUG", "SER"],
                claims=["BUL"],
                provinces=[630, 9756, 11868, 11887],
                vps=[(11887, 2), (630, 1)],
                buildings=["infrastructure = 2"],
                local_supplies=2.0,
            ),
        ),
        # 5c. Backa (Vojvodina) + Eastern Croatia: move 11580 from 109 to 45
        (
            "45-Yugoslavia.txt",
            _render_state(
                45,
                manpower=920000,
                category="town",
                owner="YUG",
                cores=["YUG", "SER"],
                provinces=[619, 3617, 3623, 9608, 9621, 11580],
                vps=[(619, 3)],
                buildings=["infrastructure = 3"],
            ),
        ),
        (
            "109-Eastern Croatia.txt",
            _render_state(
                109,
                manpower=2140000,
                category="large_town",
                owner="YUG",
                cores=["YUG", "CRO"],
                provinces=[624, 3592, 3596, 3627, 6647, 9595, 9611, 11577, 11581, 11594],
                vps=[(11581, 3)],
                buildings=["infrastructure = 3", "industrial_complex = 3"],
                resources={"coal": 1},
            ),
        ),
        (
            "1086-Skopje.txt",
            _render_state(
                1086,
                manpower=430000,
                category="rural",
                owner="YUG",
                cores=["YUG", "MAC"],
                provinces=[974, 3865, 3882],
                vps=[(3882, 5), (3865, 1), (974, 1)],
                buildings=["infrastructure = 2"],
                resources={"chromium": 10},
            ),
        ),
        (
            "1091-Presevo Medveda.txt",
            _render_state(
                1091,
                manpower=120000,
                category="pastoral",
                owner="YUG",
                cores=["YUG", "SER"],
                provinces=[9906, 11832],
                vps=[(11832, 2), (9906, 1)],
                buildings=["infrastructure = 2"],
                local_supplies=1.0,
            ),
        ),
        (
            "1092-Sandzak.txt",
            _render_state(
                1092,
                manpower=180000,
                category="pastoral",
                owner="YUG",
                cores=["YUG", "MNT", "SER"],
                provinces=[937, 3922],
                vps=[(3922, 2), (937, 1)],
                buildings=["infrastructure = 2"],
                local_supplies=1.0,
            ),
        ),
        # Albania core states with full per-province victory points
        (
            "44-Albania.txt",
            _render_state(
                44,
                manpower=493867,
                category="town",
                owner="ALB",
                cores=["ALB"],
                claims=["ITA"],
                provinces=[3448, 3884, 6900, 9875, 9914, 11767, 13255],
                vps=[(9914, 5), (11767, 2), (13255, 2), (6900, 2), (9875, 1), (3884, 1), (3448, 1)],
                buildings=[
                    "infrastructure = 2",
                    "arms_factory = 1",
                    "industrial_complex = 1",
                    "air_base = 3",
                    "11767 = { naval_base = 4 }",
                    "13255 = { naval_base = 2 }",
                ],
                resources={"aluminium": 1, "chromium": 1, "oil": 4},
                local_supplies=5.0,
                extra_history=[
                    "\t\t1939.4.12 = {\n\t\t\towner = ITA\n\t\t\tcontroller = ITA\n\t\t\tremove_claim_by = ITA\n\t\t}"
                ],
            ),
        ),
        (
            "805-Northern Epirus.txt",
            _render_state(
                805,
                manpower=262200,
                category="pastoral",
                owner="ALB",
                cores=["ALB"],
                claims=["GRE", "ITA"],
                provinces=[914, 13234, 13235],
                vps=[(914, 1), (13234, 1), (13235, 1)],
                buildings=["infrastructure = 1"],
                extra_history=[
                    "\t\t1939.4.12 = {\n\t\t\towner = ITA\n\t\t\tcontroller = ITA\n\t\t\tremove_claim_by = ITA\n\t\t}"
                ],
            ),
        ),
        (
            "934-Shkoder.txt",
            _render_state(
                934,
                manpower=246933,
                category="rural",
                owner="ALB",
                cores=["ALB"],
                claims=["ITA"],
                provinces=[3896, 9780, 11762],
                vps=[(9780, 3), (11762, 1), (3896, 1)],
                buildings=["infrastructure = 2", "industrial_complex = 1"],
                resources={"aluminium": 1, "chromium": 1, "coal": 1},
                local_supplies=5.0,
                extra_history=[
                    "\t\t1939.4.12 = {\n\t\t\towner = ITA\n\t\t\tcontroller = ITA\n\t\t\tremove_claim_by = ITA\n\t\t}"
                ],
            ),
        ),
        (
            "970 - Western Macedonia.txt",
            _render_state(
                970,
                manpower=343550,
                category="pastoral",
                owner="YUG",
                cores=["YUG", "MAC"],
                claims=["ALB"],
                provinces=[833, 867, 11856],
                vps=[(833, 2), (867, 1), (11856, 1)],
                buildings=["infrastructure = 1", "industrial_complex = 1"],
                resources={"chromium": 20, "aluminium": 6},
            ),
        ),
        # 5b. Southern Italy (Apulia / Arberia): 849 (-6979, -11998) -> 1093 (Arberia / Salento)
        (
            "849-Puglia.txt",
            _render_state(
                849,
                manpower=1992000,
                category="city",
                owner="ITA",
                cores=["ITA", "TTS"],
                provinces=[883, 6843, 6939, 6980, 9784, 11837],
                vps=[(9784, 3), (11837, 15), (883, 3)],
                buildings=[
                    "infrastructure = 2",
                    "industrial_complex = 1",
                    "dockyard = 4",
                    "air_base = 5",
                    "11837 = { naval_base = 10 }",
                    "9784 = { naval_base = 3 }",
                ],
                extra_history=[
                    "\t\t1939.1.1 = {\n\t\t\tbuildings = {\n\t\t\t\tdockyard = 5\n\t\t\t}\n\t\t}"
                ],
            ),
        ),
        (
            "1093-Arberia.txt",
            _render_state(
                1093,
                manpower=650000,
                category="town",
                owner="ITA",
                cores=["ITA", "TTS"],
                provinces=[6979, 11998],
                vps=[(11998, 3), (6979, 2)],
                buildings=["infrastructure = 2"],
                local_supplies=2.0,
            ),
        ),
        # 6. Netherlands: 35 -> 35 + 1087 (Maastricht); 36 -> 36 + 1088 (Ostholland)
        (
            "35-Gelderland.txt",
            _render_state(
                35,
                manpower=1200000,
                category="city",
                owner="HOL",
                cores=["HOL"],
                provinces=[480, 3262, 6496, 6500, 9431, 11456],
                vps=[(3262, 5), (6496, 3)],
                buildings=["infrastructure = 3", "industrial_complex = 4"],
                resources={"coal": 8},
            ),
        ),
        (
            "1087-Maastricht.txt",
            _render_state(
                1087,
                manpower=249000,
                category="town",
                owner="HOL",
                cores=["HOL"],
                provinces=[11562],
                vps=[(11562, 1)],
                buildings=["infrastructure = 3", "industrial_complex = 1"],
                resources={"coal": 4},
            ),
        ),
        (
            "36-Friesland.txt",
            _render_state(
                36,
                manpower=1500000,
                category="city",
                owner="HOL",
                cores=["HOL"],
                provinces=[6241, 6286, 6336, 8622, 9335],
                vps=[(6241, 5), (9335, 3), (6336, 1)],
                buildings=["infrastructure = 2", "industrial_complex = 1", "6336 = { naval_base = 3 }"],
                local_supplies=10.0,
            ),
        ),
        (
            "1088-Ostholland.txt",
            _render_state(
                1088,
                manpower=864000,
                category="town",
                owner="HOL",
                cores=["HOL"],
                provinces=[9309, 9363, 9403, 11318],
                vps=[(9363, 1)],
                buildings=["infrastructure = 2", "industrial_complex = 1"],
                local_supplies=4.0,
            ),
        ),
        # 7. Belgium: 980 -> 980 + 1089 (Eupen-Malmedy, starting GER core!)
        (
            "980 - Ardennes.txt",
            _render_state(
                980,
                manpower=270000,
                category="rural",
                owner="BEL",
                cores=["BEL"],
                provinces=[6537, 9418, 9444, 11407],
                vps=[(9418, 1)],
                buildings=["infrastructure = 1"],
                resources={"steel": 9, "coal": 7},
                local_supplies=10.0,
            ),
        ),
        (
            "1089-Eupen-Malmedy.txt",
            _render_state(
                1089,
                manpower=68130,
                category="pastoral",
                owner="BEL",
                cores=["BEL", "GER"],
                provinces=[3488],
                vps=[(3488, 1)],
                buildings=["infrastructure = 2", "3488 = { dam = 1 }"],
                local_supplies=4.0,
            ),
        ),
        # 8. France: 17 + 18 -> 17 + 18 + 1090 (Nancy)
        (
            "17-Alcase Lorraine.txt",
            _render_state(
                17,
                manpower=1067500,
                category="city",
                owner="FRA",
                cores=["FRA"],
                provinces=[698, 3646, 3666, 6698, 9642, 9658, 11488, 11642],
                vps=[(9642, 5)],
                buildings=["infrastructure = 4", "industrial_complex = 1", "air_base = 5"],
                resources={"steel": 18},
            ),
        ),
        (
            "18-Champagne.txt",
            _render_state(
                18,
                manpower=1170800,
                category="city",
                owner="FRA",
                cores=["FRA"],
                provinces=[551, 3533, 3546, 6531, 6545, 9472, 9490, 9505, 11732, 13011],
                vps=[(9490, 5), (13011, 5)],
                buildings=["infrastructure = 4", "industrial_complex = 1", "air_base = 10"],
            ),
        ),
        (
            "1090-Nancy.txt",
            _render_state(
                1090,
                manpower=650000,
                category="city",
                owner="FRA",
                cores=["FRA"],
                provinces=[521, 3560, 5291, 11516],
                vps=[(11516, 5), (3560, 1)],
                buildings=["infrastructure = 4", "industrial_complex = 1"],
                resources={"steel": 10},
            ),
        ),
    ]


def write_custom_states(game_dir: Path, mod_dir: Path) -> None:
    """Write the 12 modified parent states, 9 new states, and Edirne (341) BUL claim."""
    states_out = mod_dir / "history" / "states"
    states_out.mkdir(parents=True, exist_ok=True)

    for fname, content in custom_state_specs():
        (states_out / fname).write_text(content, encoding="utf-8")

    # Add Krefeld (3512) victory point to 51-Moselland.txt
    src_51 = game_dir / "history" / "states" / "51-Moselland.txt"
    if src_51.exists():
        txt_51 = src_51.read_text(encoding="utf-8-sig", errors="ignore")
        if not re.search(r"victory_points\s*=\s*\{\s*3512\b", txt_51):
            txt_51 = txt_51.replace(
                "buildings = {",
                "victory_points = {\n\t\t\t3512 1\n\t\t}\n\t\tbuildings = {",
                1,
            )
        (states_out / "51-Moselland.txt").write_text(txt_51, encoding="utf-8")

    # Add BUL claim to 341-Edirne
    edirne_mod = states_out / "341-Edirne.txt"
    edirne_src = edirne_mod if edirne_mod.exists() else game_dir / "history" / "states" / "341-Edirne.txt"
    eraw = edirne_src.read_text(encoding="utf-8-sig", errors="ignore")
    if not re.search(r"\badd_claim_by\s*=\s*BUL\b", eraw):
        eraw = re.sub(
            r"(\badd_core_of\s*=\s*TUR\b)",
            r"\1\n\t\tadd_claim_by = BUL",
            eraw,
            count=1,
        )
    edirne_mod.write_text(eraw, encoding="utf-8")


def _load_affected_state_provinces(game_dir: Path, mod_dir: Path) -> tuple[dict[int, list[int]], dict[int, int]]:
    """Return (sid -> [provs], pid -> new_sid) for the 21 parent+child states."""
    state_provs: dict[int, list[int]] = {}
    pid_to_new_sid: dict[int, int] = {}
    for sid in sorted(PARENT_AND_CHILD_STATES):
        matches = list((mod_dir / "history" / "states").glob(f"{sid}[- ]*.txt"))
        assert len(matches) == 1, f"Expected 1 file for state {sid}, got {matches}"
        raw = re.sub(r"#.*", "", matches[0].read_text(encoding="utf-8-sig"))
        pm = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", raw)
        assert pm, f"Missing provinces block in {matches[0]}"
        provs = [int(x) for x in pm.group(1).split()]
        state_provs[sid] = provs
        for p in provs:
            pid_to_new_sid[p] = sid
    return state_provs, pid_to_new_sid


def _scan_provinces_bmp(
    game_dir: Path,
    target_provs: set[int],
    sea_provs_needed: set[int],
) -> tuple[dict[tuple[int, int, int], int], dict[int, str], dict[int, list[tuple[int, int]]], dict[int, list[tuple[int, int]]], memoryview, int, int, int, int]:
    """Load definition.csv & scan bounding region of provinces.bmp for target land & sea pixels."""
    rgb_to_prov: dict[tuple[int, int, int], int] = {}
    prov_type: dict[int, str] = {}
    with (game_dir / "map" / "definition.csv").open(encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split(";")
            if len(parts) >= 5 and parts[0].isdigit():
                pid = int(parts[0])
                rgb_to_prov[(int(parts[1]), int(parts[2]), int(parts[3]))] = pid
                prov_type[pid] = parts[4].lower()

    bmp = (game_dir / "map" / "provinces.bmp").read_bytes()
    pixel_offset = struct.unpack_from("<I", bmp, 10)[0]
    width, height = struct.unpack_from("<ii", bmp, 18)
    bpp = struct.unpack_from("<H", bmp, 28)[0]
    assert bpp == 24 and height > 0, f"Unexpected BMP format: {width}x{height} bpp={bpp}"
    stride = ((width * 3 + 3) // 4) * 4
    mv = memoryview(bmp)

    wanted_colors = {rgb: pid for rgb, pid in rgb_to_prov.items() if pid in target_provs or pid in sea_provs_needed}
    all_land_pts: dict[int, list[tuple[int, int]]] = defaultdict(list)
    sea_pts: dict[int, list[tuple[int, int]]] = defaultdict(list)

    # All 21 European affected states + adjacent seas lie comfortably in x=[2700..3300], z=[1200..1700]
    # Expand check if anything lies outside, but verify every target province gets hits!
    for z in range(1200, 1750):
        row_off = pixel_offset + z * stride
        for x in range(2750, 3300):
            pos = row_off + x * 3
            pid = wanted_colors.get((mv[pos + 2], mv[pos + 1], mv[pos]))
            if pid is not None:
                if pid in target_provs:
                    all_land_pts[pid].append((x, z))
                else:
                    sea_pts[pid].append((x, z))

    missing = target_provs - set(all_land_pts.keys())
    if missing:
        raise RuntimeError(f"Provinces missing from Europe BMP scan box: {sorted(missing)}")

    return rgb_to_prov, prov_type, all_land_pts, sea_pts, mv, pixel_offset, width, height, stride


def generate_buildings_txt(game_dir: Path, mod_dir: Path) -> None:
    """Regenerate map/buildings.txt reassigning moved provinces and ensuring valid slots for 1082-1090."""
    state_provs, pid_to_new_sid = _load_affected_state_provinces(game_dir, mod_dir)
    target_provs = set(pid_to_new_sid.keys())

    raw_lines = [
        line.strip()
        for line in (game_dir / "map" / "buildings.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    old_parents = {17, 18, 35, 36, 45, 105, 106, 108, 109, 185, 802, 803, 845, 849, 980}
    old_state_provs: dict[int, set[int]] = {}
    for osid in old_parents:
        matches = list((game_dir / "history" / "states").glob(f"{osid}[- ]*.txt"))
        assert len(matches) == 1
        oraw = re.sub(r"#.*", "", matches[0].read_text(encoding="utf-8-sig"))
        opm = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", oraw)
        assert opm
        old_state_provs[osid] = {int(x) for x in opm.group(1).split()}

    passthrough: list[str] = []
    parent_rows: list[list[str]] = []
    sea_needed: set[int] = set()

    for line in raw_lines:
        parts = line.split(";")
        sid = int(parts[0])
        if sid in old_parents:
            parent_rows.append(parts)
            if parts[1] == "naval_base_spawn" and parts[6].isdigit() and int(parts[6]) > 0:
                sea_needed.add(int(parts[6]))
        else:
            passthrough.append(line)

    rgb_to_prov, _prov_type, all_land_pts, sea_pts, mv, pixel_offset, width, height, stride = _scan_provinces_bmp(
        game_dir, target_provs, sea_needed
    )

    def prov_at(x: float, z: float) -> int:
        ix = min(max(int(round(x)), 0), width - 1)
        iz = min(max(int(round(z)), 0), height - 1)
        pos = pixel_offset + iz * stride + ix * 3
        return rgb_to_prov.get((mv[pos + 2], mv[pos + 1], mv[pos]), -1)

    def resolve_land_prov(x: float, z: float, old_sid: int) -> int:
        allowed = old_state_provs[old_sid]
        pid = prov_at(x, z)
        if pid in allowed:
            return pid
        for r in range(1, 16):
            for dx in range(-r, r + 1):
                for dz in (-r, r):
                    cand = prov_at(x + dx, z + dz)
                    if cand in allowed:
                        return cand
            for dz in range(-r + 1, r):
                for dx in (-r, r):
                    cand = prov_at(x + dx, z + dz)
                    if cand in allowed:
                        return cand
        # Nearest pixel fallback among original parent state's land provinces
        best_pid = -1
        best_d2 = 1e18
        for p in allowed:
            pts = all_land_pts.get(p, [])
            if not pts:
                continue
            px, pz = pts[len(pts) // 2]
            d2 = (px - x) ** 2 + (pz - z) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_pid = p
        return best_pid

    # Build interior sample points per province (prefer points whose +-2 neighbors match)
    interior_pts: dict[int, list[tuple[int, int]]] = {}
    for pid, pts in all_land_pts.items():
        pts_set = set(pts)
        strict = [
            (x, z)
            for (x, z) in pts
            if all((x + dx, z + dz) in pts_set for dx in (-2, 0, 2) for dz in (-2, 0, 2))
        ]
        if not strict:
            strict = [
                (x, z)
                for (x, z) in pts
                if all((x + dx, z + dz) in pts_set for dx in (-1, 0, 1) for dz in (-1, 0, 1))
            ]
        interior_pts[pid] = strict if strict else pts

    # Group rows by target state ID (12 parents + 9 children = 21 states)
    state_fixed_rows: dict[int, list[tuple[str, str, str, str, str, str]]] = defaultdict(list)
    state_pool_rows: dict[int, dict[str, list[tuple[str, str, str, str, str, str]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    state_y_heights: dict[int, list[str]] = defaultdict(list)
    state_naval_spawns: dict[int, list[tuple[int, float, float, int]]] = defaultdict(list)

    for parts in parent_rows:
        old_sid_s, btype, sx, sy, sz, rot, adj = parts
        old_sid = int(old_sid_s)
        fx, fz = float(sx), float(sz)

        # We regenerate floating_harbor cleanly per naval_base_spawn below so adj land provs never duplicate
        if btype == "floating_harbor":
            continue

        pid = resolve_land_prov(fx, fz, old_sid)
        new_sid = pid_to_new_sid[pid]
        row_tuple = (btype, sx, sy, sz, rot, adj)

        if btype in PER_PROVINCE_BUILDINGS:
            state_fixed_rows[new_sid].append(row_tuple)
            state_y_heights[new_sid].append(sy)
            if btype == "naval_base_spawn":
                state_naval_spawns[new_sid].append((pid, fx, fz, int(adj)))
        elif btype == "dockyard" or btype in REQUIRED_STATE_BUILDINGS:
            state_pool_rows[new_sid][btype].append(row_tuple)

    # Emit final rows for all 21 affected states
    regenerated: list[str] = []
    for sid in sorted(PARENT_AND_CHILD_STATES):
        prov_list = state_provs[sid]
        sample_candidates: list[tuple[int, int]] = []
        for p in prov_list:
            pts = interior_pts[p]
            # Pick up to 8 spread-out interior points per province
            step = max(1, len(pts) // 8)
            sample_candidates.extend(pts[::step][:8])
        assert sample_candidates, f"No pixel candidates for state {sid}"

        # Estimate typical terrain elevation y
        y_vals = [float(v) for v in state_y_heights.get(sid, [])]
        default_y = f"{sum(y_vals) / len(y_vals):.2f}" if y_vals else "10.00"

        # 1. Fixed per-province rows
        fixed = state_fixed_rows[sid]
        for btype, sx, sy, sz, rot, adj in fixed:
            regenerated.append(f"{sid};{btype};{sx};{sy};{sz};{rot};{adj}")

        # 2. Floating harbors: 1 per naval_base_spawn, located in sea province adj, col6 = land_pid
        for land_pid, nbx, nbz, sea_pid in state_naval_spawns.get(sid, []):
            s_candidates = sea_pts.get(sea_pid, [])
            if s_candidates:
                sx_sea, sz_sea = min(
                    s_candidates,
                    key=lambda p: (p[0] - nbx) ** 2 + (p[1] - nbz) ** 2,
                )
            else:
                sx_sea, sz_sea = int(round(nbx)), int(round(nbz))
            regenerated.append(
                f"{sid};floating_harbor;{sx_sea:.2f};9.50;{sz_sea:.2f};-1.57;{land_pid}"
            )

        # 3. Required per-state buildings
        cursor = 0
        for btype, needed in REQUIRED_STATE_BUILDINGS.items():
            existing = state_pool_rows[sid].get(btype, [])
            for row in existing[:needed]:
                regenerated.append(f"{sid};{';'.join(row)}")
            for idx in range(len(existing[:needed]), needed):
                px, pz = sample_candidates[cursor % len(sample_candidates)]
                cursor += 1
                rot = f"{(cursor * 1.13) % (2 * math.pi):.2f}"
                regenerated.append(f"{sid};{btype};{px:.2f};{default_y};{pz:.2f};{rot};0")

        # 4. Dockyard if coastal (has >= 1 naval_base_spawn)
        if state_naval_spawns.get(sid):
            existing_dy = state_pool_rows[sid].get("dockyard", [])
            if existing_dy:
                regenerated.append(f"{sid};{';'.join(existing_dy[0])}")
            else:
                _, nbx, nbz, _ = state_naval_spawns[sid][0]
                regenerated.append(f"{sid};dockyard;{nbx:.2f};9.50;{nbz:.2f};0.00;0")

    out_path = mod_dir / "map" / "buildings.txt"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(passthrough + regenerated), encoding="utf-8")
