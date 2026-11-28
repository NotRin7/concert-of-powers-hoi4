"""Bilateral & Multilateral State Treaty system + Live AI Diplomacy bridge for HOI4 v1.20.*."""

from __future__ import annotations

from collections import deque
import re
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ASSETS_SRC = Path(__file__).resolve().parent.parent / "assets_src"


def _write_bgra_dds(dst_path: Path, img: Image.Image, width: int, height: int) -> None:
    """Write uncompressed 32-bit BGRA DDS matching Vanilla HOI4 UI sprites."""
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    resized = img.convert("RGBA").resize((width, height), Image.Resampling.LANCZOS)
    raw = resized.tobytes()
    bgra = bytearray(len(raw))
    bgra[0::4] = raw[2::4]
    bgra[1::4] = raw[1::4]
    bgra[2::4] = raw[0::4]
    bgra[3::4] = raw[3::4]

    header = struct.pack(
        "<32I",
        542327876,
        124,
        4111,
        height,
        width,
        width * 4,
        0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
        32,
        65,
        0,
        32,
        0x00FF0000,
        0x0000FF00,
        0x000000FF,
        0xFF000000,
        4096,
        0, 0, 0, 0,
    )
    dst_path.write_bytes(header + bytes(bgra))


def _make_toolbar_button_strip(draw_icon_fn) -> Image.Image:
    """Create a 110x41 (2 frames of 55x41) HOI4 topbar toolbar DDS matching Vanilla's dark-steel/gold buttons."""
    fw, fh = 55, 41
    s = 4
    strip = Image.new("RGBA", (fw * 2, fh), (0, 0, 0, 0))
    for frame_idx in range(2):
        hi = frame_idx == 1
        canvas = Image.new("RGBA", (fw * s, fh * s), (0, 0, 0, 0))
        d = ImageDraw.Draw(canvas)
        # Beveled dark steel plate matching Vanilla toolbar buttons
        x0, y0, x1, y1 = 2 * s, 2 * s, (fw - 2) * s - 1, (fh - 2) * s - 1
        bg = (46, 52, 58, 245) if hi else (30, 35, 40, 242)
        border = (210, 174, 96, 255) if hi else (132, 109, 72, 255)
        inner_top = (82, 90, 96, 230) if hi else (54, 60, 66, 220)
        d.rectangle((x0, y0, x1, y1), fill=bg, outline=border, width=s)
        d.line([(x0 + s, y0 + s), (x1 - s, y0 + s)], fill=inner_top, width=s)
        d.line([(x0 + s, y1 - s), (x1 - s, y1 - s)], fill=(18, 20, 24, 240), width=s)
        gold = (242, 210, 128, 255) if hi else (196, 162, 94, 255)
        gold_dim = (176, 146, 84, 255) if hi else (130, 106, 62, 255)
        accent = (212, 64, 58, 255) if hi else (168, 42, 38, 255)
        draw_icon_fn(d, s, fw * s, fh * s, gold, gold_dim, accent)
        frame = canvas.resize((fw, fh), Image.Resampling.LANCZOS)
        strip.paste(frame, (frame_idx * fw, 0))
    return strip


def _load_transparent_logo(src_path: Path, width: int = 440, height: int = 124) -> Image.Image:
    """Key out outer pure-black margin via border flood-fill, crop tightly, and center inside width x height RGBA."""
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    px = im.load()
    assert px is not None

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()

    def _try_seed(x: int, y: int) -> None:
        idx = y * w + x
        if not visited[idx]:
            r, g, b, _ = px[x, y]
            if max(r, g, b) <= 24:
                visited[idx] = 1
                q.append((x, y))

    for x in range(w):
        _try_seed(x, 0)
        _try_seed(x, h - 1)
    for y in range(h):
        _try_seed(0, y)
        _try_seed(w - 1, y)

    while q:
        cx, cy = q.popleft()
        bg_mask[cy * w + cx] = 1
        px[cx, cy] = (0, 0, 0, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx]:
                    r, g, b, _ = px[nx, ny]
                    if max(r, g, b) <= 24:
                        visited[nidx] = 1
                        q.append((nx, ny))

    # Feather immediate dark fringe pixels touching the keyed-out border
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            idx = y * w + x
            if bg_mask[idx]:
                continue
            r, g, b, a = px[x, y]
            m = max(r, g, b)
            if m <= 55 and any(
                bg_mask[ny * w + nx] for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                new_a = max(0, min(255, int((m - 24) / 31.0 * a)))
                px[x, y] = (r, g, b, new_a)

    bbox = im.getbbox()
    if bbox is not None:
        x0, y0, x1, y1 = bbox
        im = im.crop((max(0, x0 - 4), max(0, y0 - 4), min(w, x1 + 4), min(h, y1 + 4)))

    fitted = ImageOps.contain(im, (width, height), method=Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ox = (width - fitted.width) // 2
    oy = (height - fitted.height) // 2
    out.paste(fitted, (ox, oy), fitted)
    return out


def _write_eu_gfx(mod_dir: Path) -> None:
    cover_src = ASSETS_SRC / "cover_tripartite.png"
    ita_src = ASSETS_SRC / "evt_decima_mas.png"
    assert cover_src.exists(), f"Missing artwork {cover_src}"
    assert ita_src.exists(), f"Missing artwork {ita_src}"
    cover = Image.open(cover_src).convert("RGBA")
    ita_art = Image.open(ita_src).convert("RGBA")

    # 1. Root thumbnail (512x512 PNG)
    thumb = ImageOps.fit(cover, (512, 512), method=Image.Resampling.LANCZOS)
    td = ImageDraw.Draw(thumb)
    td.rectangle((0, 0, 511, 511), outline=(185, 148, 68, 255), width=6)
    td.rectangle((6, 6, 505, 505), outline=(28, 24, 20, 255), width=3)
    thumb.save(mod_dir / "thumbnail.png", format="PNG")

    # 2. ITA Decision Category banner (114x101 DDS)
    dec_dir = mod_dir / "gfx" / "interface" / "decisions"
    ita_banner = ImageOps.fit(ita_art, (114, 101), method=Image.Resampling.LANCZOS)
    idraw = ImageDraw.Draw(ita_banner)
    idraw.rectangle((0, 0, 113, 100), outline=(42, 36, 28, 255), width=2)
    _write_bgra_dds(dec_dir / "dec_cat_ita_mare_nostrum.dds", ita_banner, 114, 101)

    # 3. 38x38 Diplomatic Seal Medallion (used inside country view & treaty window)
    s = 152
    seal = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    sd.ellipse((6, 6, s - 7, s - 7), fill=(26, 44, 78, 255), outline=(218, 182, 78, 255), width=10)
    sd.ellipse((20, 20, s - 21, s - 21), outline=(126, 152, 196, 255), width=4)
    sd.rectangle((42, 42, 110, 108), fill=(236, 224, 194, 255), outline=(146, 118, 68, 255), width=4)
    sd.line([(54, 58), (98, 58)], fill=(64, 54, 42, 255), width=5)
    sd.line([(54, 72), (98, 72)], fill=(64, 54, 42, 255), width=5)
    sd.line([(54, 86), (82, 86)], fill=(64, 54, 42, 255), width=5)
    sd.ellipse((80, 82, 116, 118), fill=(176, 32, 36, 255), outline=(238, 200, 96, 255), width=5)
    _write_bgra_dds(mod_dir / "gfx" / "interface" / "eu_diplo_icon.dds", seal, 38, 38)

    # 4. Four 110x41 (2-frame) Topbar Toolbar Buttons
    def _draw_chancellery(d: ImageDraw.ImageDraw, sc: int, w: int, h: int, gold, gold_dim, accent) -> None:
        d.rectangle((12 * sc, 11 * sc, 43 * sc, 30 * sc), fill=(48, 42, 32, 255), outline=gold, width=2 * sc)
        d.line([(12 * sc, 11 * sc), (27 * sc, 22 * sc), (43 * sc, 11 * sc)], fill=gold, width=2 * sc)
        d.ellipse((23 * sc, 18 * sc, 32 * sc, 27 * sc), fill=accent, outline=gold, width=sc)

    def _draw_groups(d: ImageDraw.ImageDraw, sc: int, w: int, h: int, gold, gold_dim, _accent) -> None:
        for cx, cy, col in ((16, 15, gold_dim), (39, 15, gold_dim), (27, 13, gold)):
            d.ellipse(((cx - 4) * sc, (cy - 4) * sc, (cx + 4) * sc, (cy + 4) * sc), fill=col)
            d.chord(((cx - 7) * sc, (cy + 4) * sc, (cx + 7) * sc, (cy + 16) * sc), 180, 360, fill=col)

    def _draw_treaty(d: ImageDraw.ImageDraw, sc: int, w: int, h: int, gold, gold_dim, accent) -> None:
        d.rectangle((15 * sc, 9 * sc, 37 * sc, 31 * sc), fill=(48, 42, 32, 255), outline=gold, width=2 * sc)
        for ry in (14, 19, 24):
            d.line([(19 * sc, ry * sc), (33 * sc, ry * sc)], fill=gold_dim, width=2 * sc)
        d.ellipse((30 * sc, 22 * sc, 41 * sc, 33 * sc), fill=accent, outline=gold, width=sc)

    def _draw_settings(d: ImageDraw.ImageDraw, sc: int, w: int, h: int, gold, gold_dim, _accent) -> None:
        import math

        cx, cy = 27 * sc, 20 * sc
        for i in range(8):
            ang = i * math.pi / 4
            tx = cx + math.cos(ang) * 10 * sc
            ty = cy + math.sin(ang) * 10 * sc
            d.ellipse((tx - 2.5 * sc, ty - 2.5 * sc, tx + 2.5 * sc, ty + 2.5 * sc), fill=gold)
        d.ellipse((cx - 8 * sc, cy - 8 * sc, cx + 8 * sc, cy + 8 * sc), fill=gold_dim, outline=gold, width=2 * sc)
        d.ellipse((cx - 4 * sc, cy - 4 * sc, cx + 4 * sc, cy + 4 * sc), fill=(30, 35, 40, 255), outline=gold, width=sc)

    _write_bgra_dds(mod_dir / "gfx" / "interface" / "cop_topbar_chancellery.dds", _make_toolbar_button_strip(_draw_chancellery), 110, 41)
    _write_bgra_dds(mod_dir / "gfx" / "interface" / "cop_topbar_groups.dds", _make_toolbar_button_strip(_draw_groups), 110, 41)
    _write_bgra_dds(mod_dir / "gfx" / "interface" / "cop_topbar_treaty.dds", _make_toolbar_button_strip(_draw_treaty), 110, 41)
    _write_bgra_dds(mod_dir / "gfx" / "interface" / "cop_topbar_settings.dds", _make_toolbar_button_strip(_draw_settings), 110, 41)

    logo_src = ASSETS_SRC / "mainmenu_logo.png"
    assert logo_src.exists(), f"Missing artwork {logo_src}"
    logo_img = _load_transparent_logo(logo_src, 440, 124)
    _write_bgra_dds(mod_dir / "gfx" / "interface" / "cop_mainmenu_logo.dds", logo_img, 440, 124)

    gfx_out = mod_dir / "interface" / "zz_eu_diplomacy.gfx"
    gfx_out.parent.mkdir(parents=True, exist_ok=True)
    gfx_out.write_text(
        """spriteTypes = {
\tspriteType = {
\t\tname = "GFX_dec_cat_ita_mare_nostrum"
\t\ttexturefile = "gfx/interface/decisions/dec_cat_ita_mare_nostrum.dds"
\t}
\tspriteType = {
\t\tname = "GFX_eu_diplo_icon"
\t\ttexturefile = "gfx/interface/eu_diplo_icon.dds"
\t}
\tspriteType = {
\t\tname = "GFX_cop_mainmenu_logo"
\t\ttexturefile = "gfx/interface/cop_mainmenu_logo.dds"
\t}
\tspriteType = {
\t\tname = "GFX_cop_topbar_chancellery"
\t\ttexturefile = "gfx/interface/cop_topbar_chancellery.dds"
\t\tnoOfFrames = 2
\t}
\tspriteType = {
\t\tname = "GFX_cop_topbar_groups"
\t\ttexturefile = "gfx/interface/cop_topbar_groups.dds"
\t\tnoOfFrames = 2
\t}
\tspriteType = {
\t\tname = "GFX_cop_topbar_treaty"
\t\ttexturefile = "gfx/interface/cop_topbar_treaty.dds"
\t\tnoOfFrames = 2
\t}
\tspriteType = {
\t\tname = "GFX_cop_topbar_settings"
\t\ttexturefile = "gfx/interface/cop_topbar_settings.dds"
\t\tnoOfFrames = 2
\t}
}
""",
        encoding="utf-8",
    )


def _write_patched_frontend_main_gui(mod_dir: Path, game_dir: Path | None) -> None:
    """Place the Concert of Powers logo directly beneath the Hearts of Iron IV main menu title."""
    if game_dir is None:
        return
    src = game_dir / "interface" / "frontendmainview.gui"
    if not src.exists():
        return
    txt = src.read_text(encoding="utf-8-sig", errors="ignore")
    anchor_re = re.compile(r'iconType\s*=\s*\n?\s*\{\s*\n\s*name\s*=\s*"frontend_game_logo"')
    m = anchor_re.search(txt)
    assert m is not None, "frontend_game_logo anchor not found in frontendmainview.gui"
    open_pos = txt.index("{", m.start())
    depth = 1
    i = open_pos + 1
    while i < len(txt) and depth > 0:
        if txt[i] == "{":
            depth += 1
        elif txt[i] == "}":
            depth -= 1
        i += 1
    assert depth == 0, "Unclosed frontend_game_logo iconType block"
    insert_block = (
        '\n\n\t\ticonType =\n'
        '\t\t{\n'
        '\t\t\tname = "cop_mod_logo"\n'
        '\t\t\tspriteType = "GFX_cop_mainmenu_logo"\n'
        '\t\t\tposition = { x = 24 y = 196 }\n'
        '\t\t\talwaystransparent = yes\n'
        '\t\t}'
    )
    txt = txt[:i] + insert_block + txt[i:]
    dst = mod_dir / "interface" / "frontendmainview.gui"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(txt, encoding="utf-8")


def _write_patched_alerts_gui(mod_dir: Path, game_dir: Path | None) -> None:
    """Shift topbar alert icon start positions right by 220px so they never overlap the 4 Concert of Powers buttons."""
    if game_dir is None:
        return
    src = game_dir / "interface" / "alerts.gui"
    if not src.exists():
        return
    txt = src.read_text(encoding="utf-8-sig", errors="ignore")
    txt, n1 = re.subn(
        r'(name\s*=\s*"alerticon_startposition"\s*\n\s*position\s*=\s*\{\s*x\s*=\s*)662(\s+y\s*=\s*38\s*\})',
        r"\g<1>882\g<2>",
        txt,
        count=1,
    )
    txt, n2 = re.subn(
        r'(name\s*=\s*"alerticon_startposition_extended"\s*\n\s*position\s*=\s*\{\s*x\s*=\s*)718(\s+y\s*=\s*38\s*\})',
        r"\g<1>938\g<2>",
        txt,
        count=1,
    )
    assert n1 == 1 and n2 == 1, f"Failed to patch alerts.gui alerticon positions (n1={n1}, n2={n2})"
    dst = mod_dir / "interface" / "alerts.gui"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(txt, encoding="utf-8")


def _write_eu_dynamic_modifiers_and_events(mod_dir: Path) -> None:
    dm_dir = mod_dir / "common" / "dynamic_modifiers"
    dm_dir.mkdir(parents=True, exist_ok=True)
    (dm_dir / "zz_eu_diplomacy_dm.txt").write_text(
        """eu_civ_lease_payment_dm = {
\ticon = GFX_eu_diplo_icon
\tenable = { check_variable = { eu_leased_out_civs > 0 } }
\tcivilian_factory_use = eu_leased_out_civs
}
""",
        encoding="utf-8",
    )

    ev_dir = mod_dir / "events"
    ev_dir.mkdir(parents=True, exist_ok=True)
    (ev_dir / "zz_eu_diplo_events.txt").write_text(
        """add_namespace = eu_diplo_events

country_event = {
\tid = eu_diplo_events.1
\ttitle = eu_diplo_events.1.t
\tdesc = eu_diplo_events.1.desc
\tpicture = GFX_report_event_generic_sign_treaty1
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.1.a
\t}
}

country_event = {
\tid = eu_diplo_events.2
\ttitle = eu_diplo_events.2.t
\tdesc = eu_diplo_events.2.desc
\tpicture = GFX_report_event_generic_factory
\tis_triggered_only = yes
\thidden = yes

\timmediate = {
\t\tset_variable = { eu_leased_out_civs = 0 }
\t\tif = {
\t\t\tlimit = { has_dynamic_modifier = { modifier = eu_civ_lease_payment_dm } }
\t\t\tremove_dynamic_modifier = { modifier = eu_civ_lease_payment_dm }
\t\t}
\t\twhile_loop_effect = {
\t\t\tlimit = { check_variable = { eu_leased_in_civs > 0 } }
\t\t\tadd_offsite_building = { type = industrial_complex level = -1 }
\t\t\tsubtract_from_variable = { eu_leased_in_civs = 1 }
\t\t}
\t}

\toption = {
\t\tname = eu_diplo_events.2.a
\t}
}

country_event = {
\tid = eu_diplo_events.3
\ttitle = eu_diplo_events.3.t
\tdesc = eu_diplo_events.3.desc
\tpicture = GFX_report_event_generic_read_write
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.3.a
\t}
}

country_event = {
\tid = eu_diplo_events.4
\ttitle = eu_diplo_events.4.t
\tdesc = eu_diplo_events.4.desc
\tpicture = GFX_report_event_generic_sign_treaty2
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.4.a
\t}
}

# === STANDALONE PURE-CLAUSEWITZ AI DISPATCHES (works with zero Python bridge!) ===
# Hidden bounce events .110-.114 run on the foreign AI sender so FROM in .10-.14 is always the AI nation.

country_event = {
\tid = eu_diplo_events.110
\thidden = yes
\tis_triggered_only = yes

\timmediate = {
\t\tif = {
\t\t\tlimit = { event_target:cop_human_target = { NOT = { tag = ROOT } } }
\t\t\tevent_target:cop_human_target = { country_event = { id = eu_diplo_events.10 hours = 2 } }
\t\t}
\t}
}

country_event = {
\tid = eu_diplo_events.111
\thidden = yes
\tis_triggered_only = yes

\timmediate = {
\t\tif = {
\t\t\tlimit = { event_target:cop_human_target = { NOT = { tag = ROOT } } }
\t\t\tevent_target:cop_human_target = { country_event = { id = eu_diplo_events.11 hours = 2 } }
\t\t}
\t}
}

country_event = {
\tid = eu_diplo_events.112
\thidden = yes
\tis_triggered_only = yes

\timmediate = {
\t\tif = {
\t\t\tlimit = { event_target:cop_human_target = { NOT = { tag = ROOT } } }
\t\t\tevent_target:cop_human_target = { country_event = { id = eu_diplo_events.12 hours = 2 } }
\t\t}
\t}
}

country_event = {
\tid = eu_diplo_events.113
\thidden = yes
\tis_triggered_only = yes

\timmediate = {
\t\tif = {
\t\t\tlimit = { event_target:cop_human_target = { NOT = { tag = ROOT } } }
\t\t\tevent_target:cop_human_target = { country_event = { id = eu_diplo_events.13 hours = 2 } }
\t\t}
\t}
}

country_event = {
\tid = eu_diplo_events.114
\thidden = yes
\tis_triggered_only = yes

\timmediate = {
\t\tif = {
\t\t\tlimit = { event_target:cop_human_target = { NOT = { tag = ROOT } } }
\t\t\tevent_target:cop_human_target = { country_event = { id = eu_diplo_events.14 hours = 2 } }
\t\t}
\t}
}

country_event = {
\tid = eu_diplo_events.10
\ttitle = eu_diplo_events.10.t
\tdesc = eu_diplo_events.10.desc
\tpicture = GFX_report_event_generic_sign_treaty1
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.10.a
\t\ttrigger = { has_political_power > 24 }
\t\tadd_political_power = -25
\t\tadd_fuel = 18000
\t\tFROM = {
\t\t\tif = {
\t\t\t\tlimit = { NOT = { tag = ROOT } }
\t\t\t\tdiplomatic_relation = { country = ROOT relation = military_access active = yes }
\t\t\t\tadd_offsite_building = { type = industrial_complex level = 1 }
\t\t\t\tadd_to_variable = { eu_leased_in_civs = 1 }
\t\t\t\tcountry_event = { id = eu_diplo_events.2 days = 365 }
\t\t\t}
\t\t}
\t}

\toption = {
\t\tname = eu_diplo_events.10.b
\t}
}

country_event = {
\tid = eu_diplo_events.11
\ttitle = eu_diplo_events.11.t
\tdesc = eu_diplo_events.11.desc
\tpicture = GFX_report_event_generic_sign_treaty1
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.11.a
\t\tFROM = {
\t\t\tif = {
\t\t\t\tlimit = { NOT = { tag = ROOT } NOT = { has_war_with = ROOT } }
\t\t\t\tdiplomatic_relation = { country = ROOT relation = non_aggression_pact active = yes }
\t\t\t}
\t\t}
\t\tadd_stability = 0.01
\t\tadd_political_power = 15
\t}

\toption = {
\t\tname = eu_diplo_events.11.b
\t}
}

country_event = {
\tid = eu_diplo_events.12
\ttitle = eu_diplo_events.12.t
\tdesc = eu_diplo_events.12.desc
\tpicture = GFX_report_event_generic_read_write
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.12.a
\t\ttrigger = { has_equipment = { infantry_equipment > 1499 } }
\t\tadd_equipment_to_stockpile = { type = infantry_equipment amount = -1500 }
\t\tFROM = {
\t\t\tadd_equipment_to_stockpile = { type = infantry_equipment amount = 1500 producer = ROOT }
\t\t}
\t\tadd_political_power = 40
\t\tadd_offsite_building = { type = industrial_complex level = 1 }
\t\tadd_to_variable = { eu_leased_in_civs = 1 }
\t\tcountry_event = { id = eu_diplo_events.2 days = 365 }
\t}

\toption = {
\t\tname = eu_diplo_events.12.b
\t}
}

country_event = {
\tid = eu_diplo_events.13
\ttitle = eu_diplo_events.13.t
\tdesc = eu_diplo_events.13.desc
\tpicture = GFX_report_event_generic_sign_treaty2
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.13.a
\t\ttrigger = {
\t\t\tis_faction_leader = yes
\t\t\thas_political_power > 24
\t\t\tFROM = { exists = yes is_subject = no NOT = { has_war_with = ROOT } }
\t\t}
\t\tadd_political_power = -25
\t\tFROM = { set_rule = { can_join_factions = yes can_not_declare_war = no } }
\t\tadd_to_faction = FROM
\t}

\toption = {
\t\tname = eu_diplo_events.13.b
\t}
}

country_event = {
\tid = eu_diplo_events.14
\ttitle = eu_diplo_events.14.t
\tdesc = eu_diplo_events.14.desc
\tpicture = GFX_report_event_generic_sign_treaty1
\tis_triggered_only = yes

\toption = {
\t\tname = eu_diplo_events.14.a
\t\tif = {
\t\t\tlimit = { has_war_with = FROM }
\t\t\twhite_peace = FROM
\t\t}
\t\tevery_state = {
\t\t\tlimit = {
\t\t\t\tOR = { is_owned_by = FROM owner = { is_subject_of = FROM } }
\t\t\t\tOR = { is_claimed_by = ROOT is_core_of = ROOT }
\t\t\t}
\t\t\ttransfer_state_to = ROOT
\t\t\tset_compliance = 80
\t\t\tset_resistance = 0
\t\t}
\t\tpve_refresh_all_endonyms = yes
\t}

\toption = {
\t\tname = eu_diplo_events.14.b
\t}
}
""",
        encoding="utf-8",
    )


def _write_eu_scripted_effects(mod_dir: Path) -> None:
    se_dir = mod_dir / "common" / "scripted_effects"
    se_dir.mkdir(parents=True, exist_ok=True)
    (se_dir / "zz_eu_diplomacy_effects.txt").write_text(
        """eu_init_or_reset_deal = {
\tclear_array = eu_offer_states
\tclear_array = eu_demand_states
\tset_variable = { eu_offer_civs = 0 }
\tset_variable = { eu_offer_res_flag = 0 }
\tset_variable = { eu_offer_inf_k = 0 }
\tset_variable = { eu_offer_sup_steps = 0 }
\tset_variable = { eu_offer_fuel_10k = 0 }
\tset_variable = { eu_offer_pp_25 = 0 }
\tset_variable = { eu_demand_civs = 0 }
\tset_variable = { eu_demand_res_flag = 0 }
\tset_variable = { eu_c_nap = 0 }
\tset_variable = { eu_c_acc = 0 }
\tset_variable = { eu_c_fac = 0 }
\tset_variable = { eu_c_war = 0 }
\tset_variable = { eu_c_wp = 0 }
\tset_variable = { eu_c_pup = 0 }
\tset_variable = { eu_c_guar = 0 }
\tset_variable = { eu_c_annex = 0 }
\teu_recalc_deal_score = yes
}

eu_recalc_deal_score = {
\tclamp_variable = { var = eu_offer_civs min = 0 max = 15 }
\tclamp_variable = { var = eu_offer_inf_k min = 0 max = 10 }
\tclamp_variable = { var = eu_offer_sup_steps min = 0 max = 8 }
\tclamp_variable = { var = eu_offer_fuel_10k min = 0 max = 10 }
\tclamp_variable = { var = eu_offer_pp_25 min = 0 max = 8 }
\tclamp_variable = { var = eu_demand_civs min = 0 max = 15 }

\tset_variable = { eu_offer_inf_amt = eu_offer_inf_k }
\tmultiply_variable = { eu_offer_inf_amt = 1000 }
\tset_variable = { eu_offer_sup_amt = eu_offer_sup_steps }
\tmultiply_variable = { eu_offer_sup_amt = 250 }
\tset_variable = { eu_offer_fuel_amt = eu_offer_fuel_10k }
\tmultiply_variable = { eu_offer_fuel_amt = 10 }
\tset_variable = { eu_offer_pp_amt = eu_offer_pp_25 }
\tmultiply_variable = { eu_offer_pp_amt = 25 }

\tset_variable = { eu_pos_score = 0 }
\tset_variable = { eu_neg_score = 10 }
\tset_variable = { eu_partner_opinion = 0 }
\tset_variable = { eu_at_war = 0 }

\tif = {
\t\tlimit = { var:eu_diplo_partner = { exists = yes } }
\t\tvar:eu_diplo_partner = {
\t\t\tset_temp_variable = { tmp_op = opinion@ROOT }
\t\t\tset_variable = { ROOT.eu_partner_opinion = tmp_op }
\t\t}
\t\tif = {
\t\t\tlimit = { has_war_with = var:eu_diplo_partner }
\t\t\tset_variable = { eu_at_war = 1 }
\t\t\tif = {
\t\t\t\tlimit = { check_variable = { eu_c_wp = 0 } }
\t\t\t\tadd_to_variable = { eu_neg_score = 45 }
\t\t\t}
\t\t}
\t\tif = {
\t\t\tlimit = { check_variable = { eu_partner_opinion > 0 } }
\t\t\tset_temp_variable = { op_bonus = eu_partner_opinion }
\t\t\tmultiply_temp_variable = { op_bonus = 0.25 }
\t\t\tadd_to_variable = { eu_pos_score = op_bonus }
\t\t}
\t\telse_if = {
\t\t\tlimit = { check_variable = { eu_partner_opinion < 0 } }
\t\t\tset_temp_variable = { op_pen = eu_partner_opinion }
\t\t\tmultiply_temp_variable = { op_pen = -0.35 }
\t\t\tadd_to_variable = { eu_neg_score = op_pen }
\t\t}
\t\tif = {
\t\t\tlimit = {
\t\t\t\tOR = {
\t\t\t\t\tAND = { has_government = fascism var:eu_diplo_partner = { has_government = fascism } }
\t\t\t\t\tAND = { has_government = democratic var:eu_diplo_partner = { has_government = democratic } }
\t\t\t\t\tAND = { has_government = communism var:eu_diplo_partner = { has_government = communism } }
\t\t\t\t}
\t\t\t}
\t\t\tadd_to_variable = { eu_pos_score = 18 }
\t\t}
\t\t# Strength ratio bonus for player
\t\tset_temp_variable = { p_fac = num_of_factories }
\t\tset_temp_variable = { t_fac = var:eu_diplo_partner.num_of_factories }
\t\tif = {
\t\t\tlimit = { check_variable = { p_fac > t_fac } }
\t\t\tadd_to_variable = { eu_pos_score = 12 }
\t\t}
\t}

\t# Positive value of player's offers
\tfor_each_scope_loop = {
\t\tarray = eu_offer_states
\t\tif = {
\t\t\tlimit = {
\t\t\t\tOR = {
\t\t\t\t\tis_core_of = var:ROOT.eu_diplo_partner
\t\t\t\t\tis_claimed_by = var:ROOT.eu_diplo_partner
\t\t\t\t}
\t\t\t}
\t\t\tadd_to_variable = { ROOT.eu_pos_score = 55 }
\t\t}
\t\telse = {
\t\t\tadd_to_variable = { ROOT.eu_pos_score = 35 }
\t\t}
\t}

\tset_temp_variable = { tmp_ociv = eu_offer_civs }
\tmultiply_temp_variable = { tmp_ociv = 10 }
\tadd_to_variable = { eu_pos_score = tmp_ociv }

\tif = {
\t\tlimit = { check_variable = { eu_offer_res_flag = 1 } }
\t\tadd_to_variable = { eu_pos_score = 20 }
\t}

\tset_temp_variable = { tmp_oinf = eu_offer_inf_k }
\tmultiply_temp_variable = { tmp_oinf = 4 }
\tadd_to_variable = { eu_pos_score = tmp_oinf }

\tset_temp_variable = { tmp_osup = eu_offer_sup_steps }
\tmultiply_temp_variable = { tmp_osup = 5 }
\tadd_to_variable = { eu_pos_score = tmp_osup }

\tset_temp_variable = { tmp_ofuel = eu_offer_fuel_10k }
\tmultiply_temp_variable = { tmp_ofuel = 5 }
\tadd_to_variable = { eu_pos_score = tmp_ofuel }

\tset_temp_variable = { tmp_opp = eu_offer_pp_25 }
\tmultiply_temp_variable = { tmp_opp = 4 }
\tadd_to_variable = { eu_pos_score = tmp_opp }

\t# Negative weight of player's demands
\tfor_each_scope_loop = {
\t\tarray = eu_demand_states
\t\tif = {
\t\t\tlimit = { is_capital = yes }
\t\t\tadd_to_variable = { ROOT.eu_neg_score = 220 }
\t\t}
\t\telse_if = {
\t\t\tlimit = { is_core_of = var:ROOT.eu_diplo_partner }
\t\t\tadd_to_variable = { ROOT.eu_neg_score = 90 }
\t\t}
\t\telse = {
\t\t\tadd_to_variable = { ROOT.eu_neg_score = 40 }
\t\t}
\t}

\tset_temp_variable = { tmp_dciv = eu_demand_civs }
\tmultiply_temp_variable = { tmp_dciv = 14 }
\tadd_to_variable = { eu_neg_score = tmp_dciv }

\tif = {
\t\tlimit = { check_variable = { eu_demand_res_flag = 1 } }
\t\tadd_to_variable = { eu_neg_score = 28 }
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_nap = 1 } }
\t\tadd_to_variable = { eu_neg_score = 12 }
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_acc = 1 } }
\t\tadd_to_variable = { eu_neg_score = 15 }
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_fac = 1 } }
\t\tif = {
\t\t\tlimit = { var:eu_diplo_partner = { is_major = yes } }
\t\t\tadd_to_variable = { eu_neg_score = 80 }
\t\t}
\t\telse = {
\t\t\tadd_to_variable = { eu_neg_score = 45 }
\t\t}
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_war = 1 } }
\t\tadd_to_variable = { eu_neg_score = 55 }
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_wp = 1 } }
\t\tif = {
\t\t\tlimit = { var:eu_diplo_partner = { surrender_progress > 0.35 } }
\t\t\tadd_to_variable = { eu_neg_score = 10 }
\t\t}
\t\telse = {
\t\t\tadd_to_variable = { eu_neg_score = 35 }
\t\t}
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_pup = 1 } }
\t\tif = {
\t\t\tlimit = { var:eu_diplo_partner = { is_major = yes } }
\t\t\tadd_to_variable = { eu_neg_score = 300 }
\t\t}
\t\telse = {
\t\t\tadd_to_variable = { eu_neg_score = 135 }
\t\t}
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_guar = 1 } }
\t\tadd_to_variable = { eu_pos_score = 15 }
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_annex = 1 } }
\t\tif = {
\t\t\tlimit = { var:eu_diplo_partner = { is_major = yes } }
\t\t\tadd_to_variable = { eu_neg_score = 580 }
\t\t}
\t\telse = {
\t\t\tadd_to_variable = { eu_neg_score = 340 }
\t\t}
\t\tif = {
\t\t\tlimit = {
\t\t\t\tOR = {
\t\t\t\t\tvar:eu_diplo_partner = { surrender_progress > 0.5 }
\t\t\t\t\tAND = {
\t\t\t\t\t\tset_temp_variable = { p4_fac = var:eu_diplo_partner.num_of_factories }
\t\t\t\t\t\tmultiply_temp_variable = { p4_fac = 4 }
\t\t\t\t\t\tcheck_variable = { num_of_factories > p4_fac }
\t\t\t\t\t\tset_temp_variable = { p4_div = var:eu_diplo_partner.num_divisions }
\t\t\t\t\t\tmultiply_temp_variable = { p4_div = 4 }
\t\t\t\t\t\tcheck_variable = { num_divisions > p4_div }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\tadd_to_variable = { eu_pos_score = 120 }
\t\t}
\t}

\tround_variable = eu_pos_score
\tround_variable = eu_neg_score
\tset_variable = { eu_net_score = eu_pos_score }
\tsubtract_from_variable = { eu_net_score = eu_neg_score }
\tround_variable = eu_net_score
}

eu_auto_select_claims = {
\tclear_array = eu_demand_states
\tvar:eu_diplo_partner = {
\t\tevery_owned_state = {
\t\t\tlimit = {
\t\t\t\tOR = {
\t\t\t\t\tis_core_of = ROOT
\t\t\t\t\tis_claimed_by = ROOT
\t\t\t\t}
\t\t\t}
\t\t\tadd_to_array = { ROOT.eu_demand_states = THIS }
\t\t}
\t}
\teu_recalc_deal_score = yes
}

eu_log_ai_snapshot = {
\teu_recalc_deal_score = yes
\tfor_each_scope_loop = {
\t\tarray = eu_offer_states
\t\tlog = "<<AI_DIPLO_STATE>>|side=offer|id=[THIS.GetID]|name=[THIS.GetName]"
\t}
\tfor_each_scope_loop = {
\t\tarray = eu_demand_states
\t\tlog = "<<AI_DIPLO_STATE>>|side=demand|id=[THIS.GetID]|name=[THIS.GetName]"
\t}
\tlog = "<<AI_DIPLO_OPEN>>|date=[GetDateText]|player=[ROOT.GetTag]|partner=[?eu_diplo_partner.GetTag]|opinion=[?eu_partner_opinion|0]|war=[?eu_at_war|0]|p_ic=[?ROOT.num_of_factories|0]|t_ic=[?eu_diplo_partner.num_of_factories|0]|t_divs=[?eu_diplo_partner.num_divisions|0]|score=[?eu_net_score|0]|o_civ=[?eu_offer_civs|0]|o_res=[?eu_offer_res_flag|0]|o_inf=[?eu_offer_inf_amt|0]|o_sup=[?eu_offer_sup_amt|0]|o_fuel=[?eu_offer_fuel_amt|0]|o_pp=[?eu_offer_pp_amt|0]|d_civ=[?eu_demand_civs|0]|d_res=[?eu_demand_res_flag|0]|nap=[?eu_c_nap|0]|acc=[?eu_c_acc|0]|fac=[?eu_c_fac|0]|w=[?eu_c_war|0]|wp=[?eu_c_wp|0]|pup=[?eu_c_pup|0]"
\tlog = "<<COP_OPEN_CHAT>>|player=[ROOT.GetTag]|partner=[?eu_diplo_partner.GetTag]|date=[GetDateText]"
}

cop_log_world_tick = {
\tset_temp_variable = { t_player_war = 0 }
\tif = {
\t\tlimit = { has_war = yes }
\t\tset_temp_variable = { t_player_war = 1 }
\t}
\tset_temp_variable = { t_p_gov = 4 }
\tif = {
\t\tlimit = { has_government = fascism }
\t\tset_temp_variable = { t_p_gov = 1 }
\t}
\telse_if = {
\t\tlimit = { has_government = democratic }
\t\tset_temp_variable = { t_p_gov = 2 }
\t}
\telse_if = {
\t\tlimit = { has_government = communism }
\t\tset_temp_variable = { t_p_gov = 3 }
\t}
\tlog = "<<COP_WORLD_TICK>>|date=[GetDateText]|player=[THIS.GetTag]|leader=[THIS.GetLeader]|gov=[?t_p_gov|0]|threat=[?global.threat]|war=[?t_player_war|0]|ic=[?THIS.num_of_factories|0]|mil=[?THIS.num_of_military_factories|0]|civ=[?THIS.num_of_civilian_factories|0]|divs=[?THIS.num_divisions|0]|pp=[?THIS.political_power|0]|stab=[?THIS.stability]|ws=[?THIS.has_war_support]|surr=[?THIS.surrender_progress]"
\tevery_other_country = {
\t\tlimit = {
\t\t\texists = yes
\t\t\tOR = {
\t\t\t\tis_neighbor_of = PREV
\t\t\t\tis_major = yes
\t\t\t\tis_in_faction_with = PREV
\t\t\t\thas_war_with = PREV
\t\t\t}
\t\t}
\t\tset_temp_variable = { t_op = opinion@PREV }
\t\tset_temp_variable = { t_war = 0 }
\t\tif = {
\t\t\tlimit = { has_war_with = PREV }
\t\t\tset_temp_variable = { t_war = 1 }
\t\t}
\t\tset_temp_variable = { t_ally = 0 }
\t\tif = {
\t\t\tlimit = { is_in_faction_with = PREV }
\t\t\tset_temp_variable = { t_ally = 1 }
\t\t}
\t\tset_temp_variable = { t_subj = 0 }
\t\tif = {
\t\t\tlimit = { is_subject_of = PREV }
\t\t\tset_temp_variable = { t_subj = 1 }
\t\t}
\t\tset_temp_variable = { t_major = 0 }
\t\tif = {
\t\t\tlimit = { is_major = yes }
\t\t\tset_temp_variable = { t_major = 1 }
\t\t}
\t\tset_temp_variable = { t_gov = 4 }
\t\tif = {
\t\t\tlimit = { has_government = fascism }
\t\t\tset_temp_variable = { t_gov = 1 }
\t\t}
\t\telse_if = {
\t\t\tlimit = { has_government = democratic }
\t\t\tset_temp_variable = { t_gov = 2 }
\t\t}
\t\telse_if = {
\t\t\tlimit = { has_government = communism }
\t\t\tset_temp_variable = { t_gov = 3 }
\t\t}
\t\tlog = "<<COP_COUNTRY_STATUS>>|player=[PREV.GetTag]|tag=[THIS.GetTag]|leader=[THIS.GetLeader]|op=[?t_op|0]|war=[?t_war|0]|ally=[?t_ally|0]|subj=[?t_subj|0]|major=[?t_major|0]|ic=[?THIS.num_of_factories|0]|mil=[?THIS.num_of_military_factories|0]|civ=[?THIS.num_of_civilian_factories|0]|divs=[?THIS.num_divisions|0]|gov=[?t_gov|0]|surr=[?THIS.surrender_progress]"
\t}
}

cop_trigger_standalone_offer = {
\tsave_global_event_target_as = cop_human_target
\tif = {
\t\tlimit = {
\t\t\tany_other_country = {
\t\t\t\texists = yes
\t\t\t\thas_war_with = ROOT
\t\t\t\tsurrender_progress > 0.35
\t\t\t\tis_major = no
\t\t\t}
\t\t}
\t\trandom_other_country = {
\t\t\tlimit = { exists = yes has_war_with = ROOT surrender_progress > 0.35 is_major = no }
\t\t\tcountry_event = { id = eu_diplo_events.114 }
\t\t}
\t}
\telse_if = {
\t\tlimit = {
\t\t\tis_faction_leader = yes
\t\t\tany_other_country = {
\t\t\t\texists = yes
\t\t\t\tis_subject = no
\t\t\t\tis_in_faction = no
\t\t\t\tis_major = no
\t\t\t\tNOT = { has_war_with = ROOT }
\t\t\t\thas_opinion = { target = ROOT value > 25 }
\t\t\t\tOR = {
\t\t\t\t\tAND = { has_government = fascism ROOT = { has_government = fascism } }
\t\t\t\t\tAND = { has_government = democratic ROOT = { has_government = democratic } }
\t\t\t\t\tAND = { has_government = communism ROOT = { has_government = communism } }
\t\t\t\t}
\t\t\t}
\t\t}
\t\trandom_other_country = {
\t\t\tlimit = {
\t\t\t\texists = yes
\t\t\t\tis_subject = no
\t\t\t\tis_in_faction = no
\t\t\t\tis_major = no
\t\t\t\tNOT = { has_war_with = ROOT }
\t\t\t\thas_opinion = { target = ROOT value > 25 }
\t\t\t\tOR = {
\t\t\t\t\tAND = { has_government = fascism ROOT = { has_government = fascism } }
\t\t\t\t\tAND = { has_government = democratic ROOT = { has_government = democratic } }
\t\t\t\t\tAND = { has_government = communism ROOT = { has_government = communism } }
\t\t\t\t}
\t\t\t}
\t\t\tcountry_event = { id = eu_diplo_events.113 }
\t\t}
\t}
\telse_if = {
\t\tlimit = {
\t\t\thas_equipment = { infantry_equipment > 1499 }
\t\t\tany_other_country = {
\t\t\t\texists = yes
\t\t\t\tNOT = { has_war_with = ROOT }
\t\t\t\thas_opinion = { target = ROOT value > 10 }
\t\t\t\tNOT = { has_idea = pve_disabled_country_spirit }
\t\t\t}
\t\t}
\t\trandom_other_country = {
\t\t\tlimit = { exists = yes NOT = { has_war_with = ROOT } has_opinion = { target = ROOT value > 10 } NOT = { has_idea = pve_disabled_country_spirit } }
\t\t\tcountry_event = { id = eu_diplo_events.112 }
\t\t}
\t}
\telse_if = {
\t\tlimit = {
\t\t\tany_other_country = {
\t\t\t\texists = yes
\t\t\t\tis_neighbor_of = ROOT
\t\t\t\tNOT = { has_war_with = ROOT }
\t\t\t\tNOT = { has_non_aggression_pact_with = ROOT }
\t\t\t\tNOT = { has_idea = pve_disabled_country_spirit }
\t\t\t}
\t\t}
\t\trandom_other_country = {
\t\t\tlimit = { exists = yes is_neighbor_of = ROOT NOT = { has_war_with = ROOT } NOT = { has_non_aggression_pact_with = ROOT } NOT = { has_idea = pve_disabled_country_spirit } }
\t\t\tcountry_event = { id = eu_diplo_events.111 }
\t\t}
\t}
\telse = {
\t\trandom_other_country = {
\t\t\tlimit = { exists = yes NOT = { has_war_with = ROOT } NOT = { has_idea = pve_disabled_country_spirit } }
\t\t\tcountry_event = { id = eu_diplo_events.110 }
\t\t}
\t}
}

cop_monthly_standalone_ai_pulse = {
\tif = {
\t\tlimit = {
\t\t\tis_ai = no
\t\t\tNOT = { has_global_flag = cop_bridge_only }
\t\t\tNOT = { has_global_flag = cop_live_bridge_connected }
\t\t\tNOT = { has_country_flag = cop_standalone_cd }
\t\t}
\t\tset_country_flag = { flag = cop_standalone_cd days = 75 value = 1 }
\t\tcop_trigger_standalone_offer = yes
\t}
}

eu_execute_current_deal = {
\t# 1. White peace first if requested and at war
\tif = {
\t\tlimit = { check_variable = { eu_c_wp = 1 } has_war_with = var:eu_diplo_partner }
\t\twhite_peace = var:eu_diplo_partner
\t}

\t# 2. Transfer offered states (ROOT -> partner)
\tfor_each_scope_loop = {
\t\tarray = eu_offer_states
\t\tif = {
\t\t\tlimit = {
\t\t\t\tOR = {
\t\t\t\t\tis_owned_by = ROOT
\t\t\t\t\towner = { is_subject_of = ROOT }
\t\t\t\t}
\t\t\t}
\t\t\ttransfer_state_to = var:ROOT.eu_diplo_partner
\t\t\tset_compliance = 75
\t\t\tset_resistance = 0
\t\t}
\t}

\t# 3. Transfer demanded states (partner -> ROOT)
\tfor_each_scope_loop = {
\t\tarray = eu_demand_states
\t\tif = {
\t\t\tlimit = {
\t\t\t\tOR = {
\t\t\t\t\tis_owned_by = var:ROOT.eu_diplo_partner
\t\t\t\t\towner = { is_subject_of = var:ROOT.eu_diplo_partner }
\t\t\t\t}
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { is_claimed_by = ROOT }
\t\t\t\tadd_core_of = ROOT
\t\t\t}
\t\t\ttransfer_state_to = ROOT
\t\t\tset_compliance = 75
\t\t\tset_resistance = 0
\t\t}
\t}

\t# 4. Civilian factories lease (365 days): offered by ROOT
\tif = {
\t\tlimit = { check_variable = { eu_offer_civs > 0 } }
\t\tadd_to_variable = { eu_leased_out_civs = eu_offer_civs }
\t\tif = {
\t\t\tlimit = { NOT = { has_dynamic_modifier = { modifier = eu_civ_lease_payment_dm } } }
\t\t\tadd_dynamic_modifier = { modifier = eu_civ_lease_payment_dm }
\t\t}
\t\tcountry_event = { id = eu_diplo_events.2 days = 365 }
\t\tset_temp_variable = { c_out = eu_offer_civs }
\t\tvar:eu_diplo_partner = {
\t\t\twhile_loop_effect = {
\t\t\t\tlimit = { check_variable = { c_out > 0 } }
\t\t\t\tadd_offsite_building = { type = industrial_complex level = 1 }
\t\t\t\tadd_to_variable = { eu_leased_in_civs = 1 }
\t\t\t\tsubtract_from_temp_variable = { c_out = 1 }
\t\t\t}
\t\t\tcountry_event = { id = eu_diplo_events.2 days = 365 }
\t\t}
\t}

\t# 5. Civilian factories lease (365 days): demanded from partner
\tif = {
\t\tlimit = { check_variable = { eu_demand_civs > 0 } }
\t\tset_temp_variable = { c_in = eu_demand_civs }
\t\twhile_loop_effect = {
\t\t\tlimit = { check_variable = { c_in > 0 } }
\t\t\tadd_offsite_building = { type = industrial_complex level = 1 }
\t\t\tadd_to_variable = { eu_leased_in_civs = 1 }
\t\t\tsubtract_from_temp_variable = { c_in = 1 }
\t\t}
\t\tcountry_event = { id = eu_diplo_events.2 days = 365 }
\t\tvar:eu_diplo_partner = {
\t\t\tadd_to_variable = { eu_leased_out_civs = ROOT.eu_demand_civs }
\t\t\tif = {
\t\t\t\tlimit = { NOT = { has_dynamic_modifier = { modifier = eu_civ_lease_payment_dm } } }
\t\t\t\tadd_dynamic_modifier = { modifier = eu_civ_lease_payment_dm }
\t\t\t}
\t\t\tcountry_event = { id = eu_diplo_events.2 days = 365 }
\t\t}
\t}

\t# 6. Resource rights concessions
\tif = {
\t\tlimit = { check_variable = { eu_offer_res_flag = 1 } }
\t\tevery_owned_state = {
\t\t\tlimit = {
\t\t\t\tis_controlled_by = ROOT
\t\t\t\tOR = {
\t\t\t\t\thas_resources_amount = { resource = oil amount > 0 }
\t\t\t\t\thas_resources_amount = { resource = rubber amount > 0 }
\t\t\t\t\thas_resources_amount = { resource = tungsten amount > 0 }
\t\t\t\t\thas_resources_amount = { resource = chromium amount > 0 }
\t\t\t\t\thas_resources_amount = { resource = steel amount > 0 }
\t\t\t\t\thas_resources_amount = { resource = aluminium amount > 0 }
\t\t\t\t}
\t\t\t}
\t\t\tROOT = {
\t\t\t\tgive_resource_rights = { receiver = var:ROOT.eu_diplo_partner state = PREV }
\t\t\t}
\t\t}
\t}
\tif = {
\t\tlimit = { check_variable = { eu_demand_res_flag = 1 } }
\t\tvar:eu_diplo_partner = {
\t\t\tevery_owned_state = {
\t\t\t\tlimit = {
\t\t\t\t\tis_controlled_by = var:ROOT.eu_diplo_partner
\t\t\t\t\tOR = {
\t\t\t\t\t\thas_resources_amount = { resource = oil amount > 0 }
\t\t\t\t\t\thas_resources_amount = { resource = rubber amount > 0 }
\t\t\t\t\t\thas_resources_amount = { resource = tungsten amount > 0 }
\t\t\t\t\t\thas_resources_amount = { resource = chromium amount > 0 }
\t\t\t\t\t\thas_resources_amount = { resource = steel amount > 0 }
\t\t\t\t\t\thas_resources_amount = { resource = aluminium amount > 0 }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tvar:ROOT.eu_diplo_partner = {
\t\t\t\t\tgive_resource_rights = { receiver = ROOT state = PREV }
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\t# 7. Equipment, Fuel, and Political Power transfers
\tset_temp_variable = { inf_lp = eu_offer_inf_k }
\twhile_loop_effect = {
\t\tlimit = { check_variable = { inf_lp > 0 } }
\t\tadd_equipment_to_stockpile = { type = infantry_equipment amount = -1000 }
\t\tvar:eu_diplo_partner = {
\t\t\tadd_equipment_to_stockpile = { type = infantry_equipment amount = 1000 producer = ROOT }
\t\t}
\t\tsubtract_from_temp_variable = { inf_lp = 1 }
\t}

\tset_temp_variable = { sup_lp = eu_offer_sup_steps }
\twhile_loop_effect = {
\t\tlimit = { check_variable = { sup_lp > 0 } }
\t\tadd_equipment_to_stockpile = { type = support_equipment amount = -250 }
\t\tvar:eu_diplo_partner = {
\t\t\tadd_equipment_to_stockpile = { type = support_equipment amount = 250 producer = ROOT }
\t\t}
\t\tsubtract_from_temp_variable = { sup_lp = 1 }
\t}

\tset_temp_variable = { fuel_lp = eu_offer_fuel_10k }
\twhile_loop_effect = {
\t\tlimit = { check_variable = { fuel_lp > 0 } }
\t\tadd_fuel = -10000
\t\tvar:eu_diplo_partner = { add_fuel = 10000 }
\t\tsubtract_from_temp_variable = { fuel_lp = 1 }
\t}

\tset_temp_variable = { pp_lp = eu_offer_pp_25 }
\twhile_loop_effect = {
\t\tlimit = { check_variable = { pp_lp > 0 } }
\t\tadd_political_power = -25
\t\tvar:eu_diplo_partner = { add_political_power = 25 }
\t\tsubtract_from_temp_variable = { pp_lp = 1 }
\t}

\t# 8. Treaty clauses (NAP, Military Access, Alliance, War Entry, Protectorate)
\tif = {
\t\tlimit = { check_variable = { eu_c_nap = 1 } NOT = { has_war_with = var:eu_diplo_partner } }
\t\tvar:eu_diplo_partner = { diplomatic_relation = { country = ROOT relation = non_aggression_pact active = yes } }
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_acc = 1 } NOT = { has_war_with = var:eu_diplo_partner } }
\t\tvar:eu_diplo_partner = {
\t\t\tdiplomatic_relation = { country = ROOT relation = military_access active = yes }
\t\t\tROOT = { diplomatic_relation = { country = PREV relation = military_access active = yes } }
\t\t}
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_fac = 1 } is_faction_leader = yes NOT = { has_war_with = var:eu_diplo_partner } }
\t\tvar:eu_diplo_partner = { set_rule = { can_join_factions = yes can_not_declare_war = no } }
\t\tadd_to_faction = var:eu_diplo_partner
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_war = 1 } NOT = { has_war_with = var:eu_diplo_partner } }
\t\tvar:eu_diplo_partner = { set_rule = { can_join_factions = yes can_not_declare_war = no } }
\t\tevery_enemy_country = {
\t\t\tlimit = { var:ROOT.eu_diplo_partner = { NOT = { has_war_with = PREV } } }
\t\t\tvar:ROOT.eu_diplo_partner = {
\t\t\t\tadd_to_war = { targeted_alliance = ROOT enemy = PREV }
\t\t\t}
\t\t}
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_guar = 1 } NOT = { has_war_with = var:eu_diplo_partner } }
\t\tgive_guarantee = var:eu_diplo_partner
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_pup = 1 } is_subject = no NOT = { has_war_with = var:eu_diplo_partner } check_variable = { eu_c_annex = 0 } }
\t\tset_autonomy = { target = var:eu_diplo_partner autonomy_state = autonomy_puppet }
\t\tif = {
\t\t\tlimit = { is_faction_leader = yes var:eu_diplo_partner = { NOT = { is_in_faction_with = ROOT } } }
\t\t\tadd_to_faction = var:eu_diplo_partner
\t\t}
\t}
\tif = {
\t\tlimit = { check_variable = { eu_c_annex = 1 } is_subject = no var:eu_diplo_partner = { exists = yes NOT = { tag = ROOT } } }
\t\tif = {
\t\t\tlimit = { has_war_with = var:eu_diplo_partner }
\t\t\twhite_peace = var:eu_diplo_partner
\t\t}
\t\tannex_country = { target = var:eu_diplo_partner transfer_troops = no }
\t}

\tpve_refresh_all_endonyms = yes
\tcountry_event = { id = eu_diplo_events.1 hours = 0 }
\teu_init_or_reset_deal = yes
}
""",
        encoding="utf-8",
    )


def _write_eu_gui_and_scripted_gui(mod_dir: Path) -> None:
    ui_dir = mod_dir / "interface"
    ui_dir.mkdir(parents=True, exist_ok=True)
    (ui_dir / "zz_eu_diplomacy.gui").write_text(
        """guiTypes = {

\t# 0. Persistent Topbar Concert of Powers Toolbar Buttons (4 x 55x41 directly right of officer_corp_button)
\tcontainerWindowType = {
\t\tname = "eu_diplo_topbar_window"
\t\tposition = { x = 680 y = 36 }
\t\tsize = { width = 220 height = 41 }

\t\tbuttonType = {
\t\t\tname = "cop_topbar_chancellery_btn"
\t\t\tposition = { x = 0 y = 0 }
\t\t\tquadTextureSprite = "GFX_cop_topbar_chancellery"
\t\t\tpdx_tooltip = "COP_TOPBAR_CHANCELLERY_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}

\t\tbuttonType = {
\t\t\tname = "cop_topbar_groups_btn"
\t\t\tposition = { x = 55 y = 0 }
\t\t\tquadTextureSprite = "GFX_cop_topbar_groups"
\t\t\tpdx_tooltip = "COP_TOPBAR_GROUPS_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}

\t\tbuttonType = {
\t\t\tname = "cop_topbar_treaty_btn"
\t\t\tposition = { x = 110 y = 0 }
\t\t\tquadTextureSprite = "GFX_cop_topbar_treaty"
\t\t\tpdx_tooltip = "COP_TOPBAR_TREATY_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}

\t\tbuttonType = {
\t\t\tname = "cop_topbar_settings_btn"
\t\t\tposition = { x = 165 y = 0 }
\t\t\tquadTextureSprite = "GFX_cop_topbar_settings"
\t\t\tpdx_tooltip = "COP_TOPBAR_SETTINGS_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}
\t}

\t# 1. Button embedded inside foreign diplomacy panel
\tcontainerWindowType = {
\t\tname = "eu_diplo_country_btn_window"
\t\tposition = { x = 274 y = 315 }
\t\tsize = { width = 262 height = 38 }

\t\tbuttonType = {
\t\t\tname = "eu_open_from_country_btn"
\t\t\tposition = { x = 0 y = 0 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_DIPLO_OPEN_BTN"
\t\t\tpdx_tooltip = "EU_DIPLO_OPEN_BTN_TT"
\t\t\tclicksound = click_ok
\t\t}
\t}

\t# 2. Floating state picker bar on selected map state
\tcontainerWindowType = {
\t\tname = "eu_diplo_state_bar_window"
\t\tposition = { x = 6 y = -700 }
\t\torientation = lower_left
\t\tsize = { width = 424 height = 44 }

\t\tbackground = {
\t\t\tname = "Background"
\t\t\tquadTextureSprite = "GFX_tiled_window_thin_border2"
\t\t}

\t\ticonType = {
\t\t\tname = "eu_state_bar_icon"
\t\t\tspriteType = "GFX_eu_diplo_icon"
\t\t\tposition = { x = 6 y = 3 }
\t\t}

\t\tbuttonType = {
\t\t\tname = "eu_toggle_offer_state_btn"
\t\t\tposition = { x = 52 y = 5 }
\t\t\tquadTextureSprite = "GFX_button_221x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_STATE_TOGGLE_OFFER"
\t\t\tclicksound = click_default
\t\t}

\t\tbuttonType = {
\t\t\tname = "eu_toggle_demand_state_btn"
\t\t\tposition = { x = 52 y = 5 }
\t\t\tquadTextureSprite = "GFX_button_221x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_STATE_TOGGLE_DEMAND"
\t\t\tclicksound = click_default
\t\t}

\t\tinstantTextBoxType = {
\t\t\tname = "eu_state_bar_status_text"
\t\t\tposition = { x = 280 y = 12 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_STATE_BAR_STATUS"
\t\t\tformat = left
\t\t\tmaxWidth = 136
\t\t\tmaxHeight = 22
\t\t}
\t}

\t# 3. Movable Bilateral State Treaty & KI-API Dialog Window
\tcontainerWindowType = {
\t\tname = "eu_diplo_main_window"
\t\tposition = { x = 560 y = 90 }
\t\tsize = { width = 640 height = 720 }
\t\tmoveable = yes
\t\tclipping = no

\t\tbackground = {
\t\t\tname = "Background"
\t\t\tquadTextureSprite = "GFX_tiled_window_1b_border"
\t\t}

\t\ticonType = {
\t\t\tname = "eu_header_seal"
\t\t\tspriteType = "GFX_eu_diplo_icon"
\t\t\tposition = { x = 14 y = 12 }
\t\t}

\t\tinstantTextBoxType = {
\t\t\tname = "eu_title_text"
\t\t\tposition = { x = 60 y = 18 }
\t\t\tfont = "hoi_20b"
\t\t\ttext = "EU_DIPLO_WIN_TITLE"
\t\t\tformat = left
\t\t\tmaxWidth = 520
\t\t\tmaxHeight = 28
\t\t}

\t\tbuttonType = {
\t\t\tname = "eu_close_btn"
\t\t\tposition = { x = 598 y = 12 }
\t\t\tquadTextureSprite = "GFX_closebutton"
\t\t\tclicksound = click_close
\t\t}

\t\tinstantTextBoxType = {
\t\t\tname = "eu_partner_info_text"
\t\t\tposition = { x = 20 y = 54 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_DIPLO_PARTNER_SUBTITLE"
\t\t\tformat = left
\t\t\tmaxWidth = 595
\t\t\tmaxHeight = 24
\t\t}

\t\t# === LEFT COLUMN: OFFER ===
\t\tinstantTextBoxType = {
\t\t\tname = "eu_offer_col_hdr"
\t\t\tposition = { x = 20 y = 86 }
\t\t\tfont = "hoi_18mbs"
\t\t\ttext = "EU_DIPLO_OFFER_HDR"
\t\t\tformat = left
\t\t\tmaxWidth = 285
\t\t\tmaxHeight = 24
\t\t}

\t\tinstantTextBoxType = {
\t\t\tname = "eu_offer_states_text"
\t\t\tposition = { x = 20 y = 116 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_DIPLO_OFFER_STATES_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 200
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clear_offer_states_btn"
\t\t\tposition = { x = 212 y = 110 }
\t\t\tquadTextureSprite = "GFX_button_94x31"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_BTN_CLEAR"
\t\t}

\t\t# Offer Civs (1y)
\t\tinstantTextBoxType = {
\t\t\tname = "eu_offer_civs_lbl"
\t\t\tposition = { x = 20 y = 152 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_OFFER_CIVS_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 210
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = { name = "eu_offer_civs_sub" position = { x = 232 y = 148 } quadTextureSprite = "GFX_subtract_one" }
\t\tbuttonType = { name = "eu_offer_civs_add" position = { x = 266 y = 148 } quadTextureSprite = "GFX_add_one" }

\t\t# Offer Inf Equipment (thousands)
\t\tinstantTextBoxType = {
\t\t\tname = "eu_offer_inf_lbl"
\t\t\tposition = { x = 20 y = 188 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_OFFER_INF_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 210
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = { name = "eu_offer_inf_sub" position = { x = 232 y = 184 } quadTextureSprite = "GFX_subtract_one" }
\t\tbuttonType = { name = "eu_offer_inf_add" position = { x = 266 y = 184 } quadTextureSprite = "GFX_add_one" }

\t\t# Offer Support Equipment
\t\tinstantTextBoxType = {
\t\t\tname = "eu_offer_sup_lbl"
\t\t\tposition = { x = 20 y = 224 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_OFFER_SUP_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 210
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = { name = "eu_offer_sup_sub" position = { x = 232 y = 220 } quadTextureSprite = "GFX_subtract_one" }
\t\tbuttonType = { name = "eu_offer_sup_add" position = { x = 266 y = 220 } quadTextureSprite = "GFX_add_one" }

\t\t# Offer Fuel (10k steps)
\t\tinstantTextBoxType = {
\t\t\tname = "eu_offer_fuel_lbl"
\t\t\tposition = { x = 20 y = 260 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_OFFER_FUEL_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 210
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = { name = "eu_offer_fuel_sub" position = { x = 232 y = 256 } quadTextureSprite = "GFX_subtract_one" }
\t\tbuttonType = { name = "eu_offer_fuel_add" position = { x = 266 y = 256 } quadTextureSprite = "GFX_add_one" }

\t\t# Offer Political Power
\t\tinstantTextBoxType = {
\t\t\tname = "eu_offer_pp_lbl"
\t\t\tposition = { x = 20 y = 296 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_OFFER_PP_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 210
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = { name = "eu_offer_pp_sub" position = { x = 232 y = 292 } quadTextureSprite = "GFX_subtract_one" }
\t\tbuttonType = { name = "eu_offer_pp_add" position = { x = 266 y = 292 } quadTextureSprite = "GFX_add_one" }

\t\t# Offer Resource Rights toggle
\t\tbuttonType = {
\t\t\tname = "eu_offer_res_btn"
\t\t\tposition = { x = 20 y = 334 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_OFFER_RES_BTN"
\t\t}

\t\t# Help tip for selecting states on map
\t\tinstantTextBoxType = {
\t\t\tname = "eu_map_pick_hint"
\t\t\tposition = { x = 20 y = 384 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_MAP_PICK_HINT"
\t\t\tformat = left
\t\t\tmaxWidth = 285
\t\t\tmaxHeight = 110
\t\t}

\t\t# === RIGHT COLUMN: DEMAND ===
\t\tinstantTextBoxType = {
\t\t\tname = "eu_demand_col_hdr"
\t\t\tposition = { x = 330 y = 86 }
\t\t\tfont = "hoi_18mbs"
\t\t\ttext = "EU_DIPLO_DEMAND_HDR"
\t\t\tformat = left
\t\t\tmaxWidth = 290
\t\t\tmaxHeight = 24
\t\t}

\t\tinstantTextBoxType = {
\t\t\tname = "eu_demand_states_text"
\t\t\tposition = { x = 330 y = 116 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_DIPLO_DEMAND_STATES_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 185
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clear_demand_states_btn"
\t\t\tposition = { x = 520 y = 110 }
\t\t\tquadTextureSprite = "GFX_button_94x31"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_BTN_CLEAR"
\t\t}

\t\tbuttonType = {
\t\t\tname = "eu_auto_claims_btn"
\t\t\tposition = { x = 330 y = 148 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_BTN_AUTO_CLAIMS"
\t\t}

\t\t# Demand Civs (1y)
\t\tinstantTextBoxType = {
\t\t\tname = "eu_demand_civs_lbl"
\t\t\tposition = { x = 330 y = 194 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_DEMAND_CIVS_LBL"
\t\t\tformat = left
\t\t\tmaxWidth = 210
\t\t\tmaxHeight = 24
\t\t}
\t\tbuttonType = { name = "eu_demand_civs_sub" position = { x = 542 y = 190 } quadTextureSprite = "GFX_subtract_one" }
\t\tbuttonType = { name = "eu_demand_civs_add" position = { x = 576 y = 190 } quadTextureSprite = "GFX_add_one" }

\t\t# Demand Resource Rights
\t\tbuttonType = {
\t\t\tname = "eu_demand_res_btn"
\t\t\tposition = { x = 330 y = 230 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_DEMAND_RES_BTN"
\t\t}

\t\t# Clauses
\t\tbuttonType = {
\t\t\tname = "eu_clause_nap_btn"
\t\t\tposition = { x = 330 y = 272 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_NAP_BTN"
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clause_acc_btn"
\t\t\tposition = { x = 330 y = 310 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_ACC_BTN"
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clause_fac_btn"
\t\t\tposition = { x = 330 y = 348 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_FAC_BTN"
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clause_war_btn"
\t\t\tposition = { x = 330 y = 386 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_WAR_BTN"
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clause_wp_btn"
\t\t\tposition = { x = 330 y = 424 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_WP_BTN"
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clause_pup_btn"
\t\t\tposition = { x = 330 y = 462 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_PUP_BTN"
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clause_guar_btn"
\t\t\tposition = { x = 330 y = 500 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_GUAR_BTN"
\t\t}
\t\tbuttonType = {
\t\t\tname = "eu_clause_annex_btn"
\t\t\tposition = { x = 330 y = 538 }
\t\t\tquadTextureSprite = "GFX_button_261x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_CLAUSE_ANNEX_BTN"
\t\t}

\t\t# === ACCEPTANCE & EXECUTION FOOTER ===
\t\tinstantTextBoxType = {
\t\t\tname = "eu_score_summary_text"
\t\t\tposition = { x = 20 y = 588 }
\t\t\tfont = "hoi_18mbs"
\t\t\ttext = "EU_SCORE_SUMMARY"
\t\t\tformat = center
\t\t\tmaxWidth = 600
\t\t\tmaxHeight = 32
\t\t}

\t\tbuttonType = {
\t\t\tname = "eu_reset_all_btn"
\t\t\tposition = { x = 20 y = 634 }
\t\t\tquadTextureSprite = "GFX_button_148x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_BTN_RESET"
\t\t}

\t\tbuttonType = {
\t\t\tname = "eu_sign_treaty_btn"
\t\t\tposition = { x = 178 y = 634 }
\t\t\tquadTextureSprite = "GFX_button_221x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_BTN_SIGN_TREATY"
\t\t\tpdx_tooltip = "EU_BTN_SIGN_TREATY_TT"
\t\t\tclicksound = click_ok
\t\t}

\t\tbuttonType = {
\t\t\tname = "eu_open_ai_chat_btn"
\t\t\tposition = { x = 408 y = 634 }
\t\t\tquadTextureSprite = "GFX_button_221x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_BTN_AI_CHAT"
\t\t\tpdx_tooltip = "EU_BTN_AI_CHAT_TT"
\t\t\tclicksound = click_ok
\t\t}

\t\tinstantTextBoxType = {
\t\t\tname = "eu_footer_note"
\t\t\tposition = { x = 20 y = 678 }
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "EU_FOOTER_NOTE"
\t\t\tformat = center
\t\t\tmaxWidth = 600
\t\t\tmaxHeight = 28
\t\t}
\t}
}
""",
        encoding="utf-8",
    )

    sg_dir = mod_dir / "common" / "scripted_guis"
    sg_dir.mkdir(parents=True, exist_ok=True)
    (sg_dir / "zz_eu_diplomacy_gui.txt").write_text(
        """scripted_gui = {

\teu_diplo_topbar_gui = {
\t\tcontext_type = player_context
\t\tparent_window_token = top_bar
\t\twindow_name = "eu_diplo_topbar_window"

\t\tvisible = {
\t\t\tis_ai = no
\t\t}

\t\tai_enabled = { always = no }

\t\teffects = {
\t\t\tcop_topbar_chancellery_btn_click = {
\t\t\t\tset_variable = { cop_unread_count = 0 }
\t\t\t\tcop_log_world_tick = yes
\t\t\t\tlog = "<<COP_UI_TOGGLE>>|player=[ROOT.GetTag]|date=[GetDateText]"
\t\t\t}
\t\t\tcop_topbar_chancellery_btn_right_click = {
\t\t\t\tset_variable = { cop_unread_count = 0 }
\t\t\t\tcop_log_world_tick = yes
\t\t\t\tif = {
\t\t\t\t\tlimit = { var:eu_diplo_partner = { exists = yes } }
\t\t\t\t\teu_log_ai_snapshot = yes
\t\t\t\t}
\t\t\t\telse = {
\t\t\t\t\tlog = "<<AI_DIPLO_OPEN>>|date=[GetDateText]|player=[ROOT.GetTag]|partner=ITA|opinion=0|war=0|p_ic=[?ROOT.num_of_factories|0]|t_ic=[?ITA.num_of_factories|0]|t_divs=[?ITA.num_divisions|0]|score=0"
\t\t\t\t\tlog = "<<COP_OPEN_CHAT>>|player=[ROOT.GetTag]|partner=ITA|date=[GetDateText]"
\t\t\t\t}
\t\t\t}
\t\t\tcop_topbar_groups_btn_click = {
\t\t\t\tset_variable = { cop_unread_count = 0 }
\t\t\t\tcop_log_world_tick = yes
\t\t\t\tlog = "<<COP_OPEN_GROUPS>>|player=[ROOT.GetTag]|date=[GetDateText]"
\t\t\t}
\t\t\tcop_topbar_treaty_btn_click = {
\t\t\t\tif = {
\t\t\t\t\tlimit = { NOT = { has_variable = eu_diplo_partner } }
\t\t\t\t\trandom_other_country = { limit = { is_major = yes } PREV = { set_variable = { eu_diplo_partner = PREV } } }
\t\t\t\t\teu_init_or_reset_deal = yes
\t\t\t\t}
\t\t\t\tif = {
\t\t\t\t\tlimit = { has_country_flag = eu_diplo_window_open }
\t\t\t\t\tclr_country_flag = eu_diplo_window_open
\t\t\t\t}
\t\t\t\telse = {
\t\t\t\t\tset_country_flag = eu_diplo_window_open
\t\t\t\t\teu_recalc_deal_score = yes
\t\t\t\t}
\t\t\t}
\t\t\tcop_topbar_treaty_btn_right_click = {
\t\t\t\tif = {
\t\t\t\t\tlimit = {
\t\t\t\t\t\tNOT = { has_global_flag = cop_bridge_only }
\t\t\t\t\t\tNOT = { has_country_flag = cop_manual_dispatch_cd }
\t\t\t\t\t}
\t\t\t\t\tset_country_flag = { flag = cop_manual_dispatch_cd days = 15 value = 1 }
\t\t\t\t\tcop_trigger_standalone_offer = yes
\t\t\t\t}
\t\t\t}
\t\t\tcop_topbar_settings_btn_click = {
\t\t\t\tcop_log_world_tick = yes
\t\t\t\tlog = "<<COP_OPEN_SETTINGS>>|player=[ROOT.GetTag]|date=[GetDateText]"
\t\t\t}
\t\t}
\t}

\teu_diplo_country_btn_gui = {
\t\tcontext_type = selected_country_context
\t\tparent_window_token = selected_country_view_diplomacy
\t\twindow_name = "eu_diplo_country_btn_window"

\t\tvisible = {
\t\t\tROOT = { is_ai = no }
\t\t\tNOT = { tag = ROOT }
\t\t}

\t\tai_enabled = { always = no }

\t\teffects = {
\t\t\teu_open_from_country_btn_click = {
\t\t\t\tROOT = {
\t\t\t\t\tset_variable = { eu_diplo_partner = PREV }
\t\t\t\t\teu_init_or_reset_deal = yes
\t\t\t\t\tcop_log_world_tick = yes
\t\t\t\t\teu_log_ai_snapshot = yes
\t\t\t\t}
\t\t\t}
\t\t\teu_open_from_country_btn_right_click = {
\t\t\t\tROOT = {
\t\t\t\t\tset_variable = { eu_diplo_partner = PREV }
\t\t\t\t\tset_country_flag = eu_diplo_window_open
\t\t\t\t\teu_init_or_reset_deal = yes
\t\t\t\t\teu_log_ai_snapshot = yes
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\teu_diplo_state_bar_gui = {
\t\tcontext_type = selected_state_context
\t\twindow_name = "eu_diplo_state_bar_window"

\t\tvisible = {
\t\t\tROOT = {
\t\t\t\tis_ai = no
\t\t\t\tOR = {
\t\t\t\t\thas_country_flag = eu_diplo_window_open
\t\t\t\t\thas_country_flag = cop_map_picker_open
\t\t\t\t}
\t\t\t}
\t\t}

\t\tai_enabled = { always = no }

\t\ttriggers = {
\t\t\teu_toggle_offer_state_btn_visible = {
\t\t\t\tOR = {
\t\t\t\t\tis_owned_by = ROOT
\t\t\t\t\towner = { is_subject_of = ROOT }
\t\t\t\t}
\t\t\t}
\t\t\teu_toggle_demand_state_btn_visible = {
\t\t\t\tNOT = { is_owned_by = ROOT }
\t\t\t\tNOT = { owner = { is_subject_of = ROOT } }
\t\t\t}
\t\t}

\t\teffects = {
\t\t\teu_toggle_offer_state_btn_click = {
\t\t\t\tset_temp_variable = { t_own = owner }
\t\t\t\tif = {
\t\t\t\t\tlimit = { is_in_array = { array = ROOT.eu_offer_states value = THIS } }
\t\t\t\t\tremove_from_array = { array = ROOT.eu_offer_states value = THIS }
\t\t\t\t\tlog = "<<COP_MAP_STATE>>|side=offer|mode=rem|id=[THIS.GetID]|name=[THIS.GetName]|owner=[?t_own.GetTag]"
\t\t\t\t}
\t\t\t\telse = {
\t\t\t\t\tadd_to_array = { ROOT.eu_offer_states = THIS }
\t\t\t\t\tlog = "<<COP_MAP_STATE>>|side=offer|mode=add|id=[THIS.GetID]|name=[THIS.GetName]|owner=[?t_own.GetTag]"
\t\t\t\t}
\t\t\t\tROOT = { eu_recalc_deal_score = yes }
\t\t\t}
\t\t\teu_toggle_demand_state_btn_click = {
\t\t\t\tset_temp_variable = { t_own = owner }
\t\t\t\tif = {
\t\t\t\t\tlimit = { is_in_array = { array = ROOT.eu_demand_states value = THIS } }
\t\t\t\t\tremove_from_array = { array = ROOT.eu_demand_states value = THIS }
\t\t\t\t\tlog = "<<COP_MAP_STATE>>|side=demand|mode=rem|id=[THIS.GetID]|name=[THIS.GetName]|owner=[?t_own.GetTag]"
\t\t\t\t}
\t\t\t\telse = {
\t\t\t\t\tadd_to_array = { ROOT.eu_demand_states = THIS }
\t\t\t\t\tlog = "<<COP_MAP_STATE>>|side=demand|mode=add|id=[THIS.GetID]|name=[THIS.GetName]|owner=[?t_own.GetTag]"
\t\t\t\t}
\t\t\t\tROOT = { eu_recalc_deal_score = yes }
\t\t\t}
\t\t}
\t}

\teu_diplo_main_gui = {
\t\tcontext_type = player_context
\t\twindow_name = "eu_diplo_main_window"

\t\tvisible = {
\t\t\tis_ai = no
\t\t\thas_country_flag = eu_diplo_window_open
\t\t}

\t\tai_enabled = { always = no }

\t\ttriggers = {
\t\t\teu_clause_fac_btn_visible = { is_faction_leader = yes }
\t\t\teu_clause_war_btn_visible = { has_war = yes }
\t\t\teu_clause_wp_btn_visible = { check_variable = { eu_at_war = 1 } }
\t\t\teu_sign_treaty_btn_click_enabled = {
\t\t\t\tcheck_variable = { eu_net_score > -0.01 }
\t\t\t\tOR = {
\t\t\t\t\tNOT = { check_variable = { eu_offer_pp_amt > 0 } }
\t\t\t\t\thas_political_power > eu_offer_pp_amt
\t\t\t\t}
\t\t\t\tOR = {
\t\t\t\t\tNOT = { check_variable = { eu_offer_fuel_10k > 0 } }
\t\t\t\t\thas_fuel > 0
\t\t\t\t}
\t\t\t\tOR = {
\t\t\t\t\tcheck_variable = { eu_offer_states^num > 0 }
\t\t\t\t\tcheck_variable = { eu_demand_states^num > 0 }
\t\t\t\t\tcheck_variable = { eu_offer_civs > 0 }
\t\t\t\t\tcheck_variable = { eu_demand_civs > 0 }
\t\t\t\t\tcheck_variable = { eu_offer_res_flag = 1 }
\t\t\t\t\tcheck_variable = { eu_demand_res_flag = 1 }
\t\t\t\t\tcheck_variable = { eu_c_nap = 1 }
\t\t\t\t\tcheck_variable = { eu_c_acc = 1 }
\t\t\t\t\tcheck_variable = { eu_c_fac = 1 }
\t\t\t\t\tcheck_variable = { eu_c_war = 1 }
\t\t\t\t\tcheck_variable = { eu_c_wp = 1 }
\t\t\t\t\tcheck_variable = { eu_c_pup = 1 }
\t\t\t\t\tcheck_variable = { eu_c_guar = 1 }
\t\t\t\t\tcheck_variable = { eu_c_annex = 1 }
\t\t\t\t}
\t\t\t}
\t\t}

\t\teffects = {
\t\t\teu_close_btn_click = { clr_country_flag = eu_diplo_window_open }
\t\t\teu_clear_offer_states_btn_click = { clear_array = eu_offer_states eu_recalc_deal_score = yes }
\t\t\teu_clear_demand_states_btn_click = { clear_array = eu_demand_states eu_recalc_deal_score = yes }
\t\t\teu_auto_claims_btn_click = { eu_auto_select_claims = yes }

\t\t\teu_offer_civs_sub_click = { subtract_from_variable = { eu_offer_civs = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_civs_add_click = { add_to_variable = { eu_offer_civs = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_inf_sub_click = { subtract_from_variable = { eu_offer_inf_k = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_inf_add_click = { add_to_variable = { eu_offer_inf_k = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_sup_sub_click = { subtract_from_variable = { eu_offer_sup_steps = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_sup_add_click = { add_to_variable = { eu_offer_sup_steps = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_fuel_sub_click = { subtract_from_variable = { eu_offer_fuel_10k = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_fuel_add_click = { add_to_variable = { eu_offer_fuel_10k = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_pp_sub_click = { subtract_from_variable = { eu_offer_pp_25 = 1 } eu_recalc_deal_score = yes }
\t\t\teu_offer_pp_add_click = { add_to_variable = { eu_offer_pp_25 = 1 } eu_recalc_deal_score = yes }

\t\t\teu_demand_civs_sub_click = { subtract_from_variable = { eu_demand_civs = 1 } eu_recalc_deal_score = yes }
\t\t\teu_demand_civs_add_click = { add_to_variable = { eu_demand_civs = 1 } eu_recalc_deal_score = yes }

\t\t\teu_offer_res_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_offer_res_flag = 1 } } set_variable = { eu_offer_res_flag = 0 } }
\t\t\t\telse = { set_variable = { eu_offer_res_flag = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_demand_res_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_demand_res_flag = 1 } } set_variable = { eu_demand_res_flag = 0 } }
\t\t\t\telse = { set_variable = { eu_demand_res_flag = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_nap_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_nap = 1 } } set_variable = { eu_c_nap = 0 } }
\t\t\t\telse = { set_variable = { eu_c_nap = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_acc_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_acc = 1 } } set_variable = { eu_c_acc = 0 } }
\t\t\t\telse = { set_variable = { eu_c_acc = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_fac_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_fac = 1 } } set_variable = { eu_c_fac = 0 } }
\t\t\t\telse = { set_variable = { eu_c_fac = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_war_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_war = 1 } } set_variable = { eu_c_war = 0 } }
\t\t\t\telse = { set_variable = { eu_c_war = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_wp_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_wp = 1 } } set_variable = { eu_c_wp = 0 } }
\t\t\t\telse = { set_variable = { eu_c_wp = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_pup_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_pup = 1 } } set_variable = { eu_c_pup = 0 } }
\t\t\t\telse = { set_variable = { eu_c_pup = 1 } set_variable = { eu_c_annex = 0 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_guar_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_guar = 1 } } set_variable = { eu_c_guar = 0 } }
\t\t\t\telse = { set_variable = { eu_c_guar = 1 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_clause_annex_btn_click = {
\t\t\t\tif = { limit = { check_variable = { eu_c_annex = 1 } } set_variable = { eu_c_annex = 0 } }
\t\t\t\telse = { set_variable = { eu_c_annex = 1 } set_variable = { eu_c_pup = 0 } }
\t\t\t\teu_recalc_deal_score = yes
\t\t\t}
\t\t\teu_reset_all_btn_click = { eu_init_or_reset_deal = yes }
\t\t\teu_sign_treaty_btn_click = { eu_execute_current_deal = yes }
\t\t\teu_open_ai_chat_btn_click = {
\t\t\t\tclr_country_flag = eu_diplo_window_open
\t\t\t\tcop_log_world_tick = yes
\t\t\t\teu_log_ai_snapshot = yes
\t\t\t}
\t\t}
\t}
}
""",
        encoding="utf-8",
    )


def _write_eu_decisions_and_loc(mod_dir: Path) -> None:
    sl_dir = mod_dir / "common" / "scripted_localisation"
    sl_dir.mkdir(parents=True, exist_ok=True)
    sl_dir.joinpath("zz_eu_diplomacy_sl.txt").write_text(
        """defined_text = {
\tname = GetEuOfferResStatus
\ttext = { trigger = { check_variable = { eu_offer_res_flag = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuDemandResStatus
\ttext = { trigger = { check_variable = { eu_demand_res_flag = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuNapStatus
\ttext = { trigger = { check_variable = { eu_c_nap = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuAccStatus
\ttext = { trigger = { check_variable = { eu_c_acc = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuFacStatus
\ttext = { trigger = { check_variable = { eu_c_fac = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuWarStatus
\ttext = { trigger = { check_variable = { eu_c_war = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuWpStatus
\ttext = { trigger = { check_variable = { eu_c_wp = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuPupStatus
\ttext = { trigger = { check_variable = { eu_c_pup = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuGuarStatus
\ttext = { trigger = { check_variable = { eu_c_guar = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuAnnexStatus
\ttext = { trigger = { check_variable = { eu_c_annex = 1 } } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetEuStateOfferLabel
\ttext = { trigger = { is_in_array = { array = ROOT.eu_offer_states value = THIS } } localization_key = EU_STATE_IN_OFFER }
\ttext = { localization_key = EU_STATE_ADD_OFFER }
}

defined_text = {
\tname = GetEuStateDemandLabel
\ttext = { trigger = { is_in_array = { array = ROOT.eu_demand_states value = THIS } } localization_key = EU_STATE_IN_DEMAND }
\ttext = { localization_key = EU_STATE_ADD_DEMAND }
}
""",
        encoding="utf-8",
    )

    loc_de = {
        "COP_TOPBAR_CHANCELLERY_TT": "§YKonzert der Mächte: Staatskanzlei§!\\nLinksklick: Öffnet die Live-KI-Staatskanzlei (1:1-Gespräche von Staatsoberhaupt zu Staatsoberhaupt).\\nRechtsklick: Öffnet direkt den Chat mit dem zuletzt ausgewählten Partner.",
        "COP_TOPBAR_GROUPS_TT": "§YDiplomatische Gruppen & Konferenzen§!\\nÖffnet eigene Konferenzgruppen, um mit mehreren Staatsoberhäuptern gleichzeitig zu verhandeln.",
        "COP_TOPBAR_TREATY_TT": "§YBilaterales Vertragsfenster§!\\nLinksklick: Öffnet das native In-Game-Vertragsfenster für Gebiete, Annexion, Marionetten, Pakte und Lieferungen.\\nRechtsklick: Empfängt sofort eine In-Game-Sondierung aus dem Ausland (15 Tage Abklingzeit).",
        "COP_TOPBAR_SETTINGS_TT": "§YKI-Verbindung & Einstellungen§!\\nÖffnet den Einstellungs-Tab für API-Schlüssel, Modelle ($0-Schutz), Pfade und Benachrichtigungen.",
        "EU_DIPLO_OPEN_BTN": "Staatskanzlei & KI-Chat",
        "EU_DIPLO_OPEN_BTN_TT": "Linksklick: Öffnet direkt im Spiel den diplomatischen Chat mit diesem Staatsoberhaupt. Rechtsklick: Öffnet das native Staatsvertragsfenster.",
        "EU_STATE_TOGGLE_OFFER": "[GetEuStateOfferLabel]",
        "EU_STATE_TOGGLE_DEMAND": "[GetEuStateDemandLabel]",
        "EU_STATE_ADD_OFFER": "+ Gebiet anbieten",
        "EU_STATE_IN_OFFER": "✓ Im Angebot",
        "EU_STATE_ADD_DEMAND": "+ Gebiet fordern",
        "EU_STATE_IN_DEMAND": "✓ Gefordert",
        "EU_STATE_BAR_STATUS": "Angebot: §Y[?ROOT.eu_offer_states^num|0]§! | Ford.: §Y[?ROOT.eu_demand_states^num|0]§!",
        "EU_DIPLO_WIN_TITLE": "Staatsvertrag: [ROOT.GetName] — [?eu_diplo_partner.GetName]",
        "EU_DIPLO_PARTNER_SUBTITLE": "Meinung: §Y[?eu_partner_opinion|0]§!  |  Fabriken: §Y[?eu_diplo_partner.num_of_factories|0]§!  |  Divisionen: §Y[?eu_diplo_partner.num_divisions|0]§!",
        "EU_DIPLO_OFFER_HDR": "§GUnser Angebot (Was wir geben)§!",
        "EU_DIPLO_DEMAND_HDR": "§YUnsere Forderung (Was wir verlangen)§!",
        "EU_DIPLO_OFFER_STATES_LBL": "Gebiete im Angebot: §Y[?eu_offer_states^num|0]§!",
        "EU_DIPLO_DEMAND_STATES_LBL": "Geforderte Gebiete: §Y[?eu_demand_states^num|0]§!",
        "EU_BTN_CLEAR": "Leeren",
        "EU_BTN_AUTO_CLAIMS": "Unsere Ansprüche markieren",
        "EU_OFFER_CIVS_LBL": "Zivilfabriken (1 Jahr): §Y[?eu_offer_civs|0]§!",
        "EU_DEMAND_CIVS_LBL": "Zivilfabriken fordern (1 J.): §Y[?eu_demand_civs|0]§!",
        "EU_OFFER_INF_LBL": "Infanteriewaffen: §Y[?eu_offer_inf_amt|0]§!",
        "EU_OFFER_SUP_LBL": "Zusatzausrüstung: §Y[?eu_offer_sup_amt|0]§!",
        "EU_OFFER_FUEL_LBL": "Treibstoff (Tsd.): §Y[?eu_offer_fuel_amt|0]k§!",
        "EU_OFFER_PP_LBL": "Politische Macht: §Y[?eu_offer_pp_amt|0]§!",
        "EU_TXT_ACTIVE": "§G[AN]§!",
        "EU_TXT_INACTIVE": "§R[AUS]§!",
        "EU_OFFER_RES_BTN": "Rohstoffrechte gewähren [GetEuOfferResStatus]",
        "EU_DEMAND_RES_BTN": "Rohstoffrechte fordern [GetEuDemandResStatus]",
        "EU_CLAUSE_NAP_BTN": "Nichtangriffspakt [GetEuNapStatus]",
        "EU_CLAUSE_ACC_BTN": "Militär. Durchmarsch [GetEuAccStatus]",
        "EU_CLAUSE_FAC_BTN": "Bündnisbeitritt [GetEuFacStatus]",
        "EU_CLAUSE_WAR_BTN": "Kriegseintritt [GetEuWarStatus]",
        "EU_CLAUSE_WP_BTN": "Weißer Friede [GetEuWpStatus]",
        "EU_CLAUSE_PUP_BTN": "Marionette fordern [GetEuPupStatus]",
        "EU_CLAUSE_GUAR_BTN": "Unabhängigkeit garantieren [GetEuGuarStatus]",
        "EU_CLAUSE_ANNEX_BTN": "Vollständig annektieren [GetEuAnnexStatus]",
        "EU_MAP_PICK_HINT": "Tipp: Klicke Provinzen auf der Karte an! Über der Staatsansicht erscheint automatisch '+ Gebiet anbieten' / '+ Gebiet fordern'.",
        "EU_SCORE_SUMMARY": "Verhandlungsbilanz: §Y[?eu_net_score|+0]§!  (Angebot: §G+[?eu_pos_score|0]§!  |  Hürde/Forderung: §R-[?eu_neg_score|0]§!)",
        "EU_BTN_RESET": "Zurücksetzen",
        "EU_BTN_SIGN_TREATY": "Vertrag unterzeichnen",
        "EU_BTN_SIGN_TREATY_TT": "Setzt alle gewählten Gebiets-, Fabrik-, Rohstoff-, Ausrüstungs- und Bündnispunkte sofort im Spiel um (Akzeptanz >= 0).",
        "EU_BTN_AI_CHAT": "In der KI-Staatskanzlei verhandeln",
        "EU_BTN_AI_CHAT_TT": "Öffnet direkt im Spiel die KI-Staatskanzlei mit diesem Vertragsentwurf, Postfach, Gruppen und API-Einstellungen.",
        "EU_FOOTER_NOTE": "Nutze die Knöpfe oben in der Leiste für Staatskanzlei, Gruppen, Staatsvertrag oder KI-Einstellungen.",
        "eu_civ_lease_payment_dm": "Vertragliche Zivilfabrik-Abtretung",
        "eu_diplo_events.1.t": "Staatsvertrag ratifiziert",
        "eu_diplo_events.1.desc": "Die Bevollmächtigten beider Mächte haben die ausgehandelte Vertragsurkunde unterzeichnet. Gebietsübergaben, Rüstungs- und Wirtschaftsklauseln treten mit sofortiger Wirkung in Kraft.",
        "eu_diplo_events.1.a": "Ein Meilenstein der Diplomatie.",
        "eu_diplo_events.2.t": "Vertragliche Fabrikpacht ausgelaufen",
        "eu_diplo_events.2.desc": "Die einjährige Frist für abgetretene Zivilfabriken ist abgelaufen.",
        "eu_diplo_events.2.a": "Zur Kenntnis genommen.",
        "eu_diplo_events.3.t": "Geheimerlass & Staatsdirektive vollstreckt",
        "eu_diplo_events.3.desc": "Die Staatsführung hat die beschlossene Direktive an alle Ministerien und Militärbezirke übermittelt. Die beschlossenen Maßnahmen werden augenblicklich umgesetzt.",
        "eu_diplo_events.3.a": "Die Befehle sind erteilt.",
        "eu_diplo_events.4.t": "Multilateraler Gipfelvertrag ratifiziert",
        "eu_diplo_events.4.desc": "Die teilnehmenden Groß- und Regionalmächte haben auf der internationalen Konferenz ein gemeinsames Schlussprotokoll unterzeichnet. Grenzen, Pakte und Ausgleichszahlungen treten sofort in Kraft.",
        "eu_diplo_events.4.a": "Ein neues Kapitel der Weltordnung.",
        "eu_diplo_events.10.t": "Handels- & Treibstoffdepesche aus [From.GetName]",
        "eu_diplo_events.10.desc": "Die Regierung von [From.GetNameDef] schlägt ein bilaterales Wirtschaftsabkommen vor: Gegen eine einjährige Entsendung deutscher bzw. heimischer Baukapazität (1 Zivilfabrik) erhalten wir 18.000 Treibstoff sowie militärisches Durchmarschrecht.",
        "eu_diplo_events.10.a": "Abkommen annehmen (-25 PP, +18k Treibstoff, Durchmarsch)",
        "eu_diplo_events.10.b": "Höflich ablehnen.",
        "eu_diplo_events.11.t": "Grenz- & Nichtangriffsnote aus [From.GetName]",
        "eu_diplo_events.11.desc": "Unser Nachbar [From.GetNameDef] sucht Entspannung entlang unserer gemeinsamen Grenze und schlägt einen formellen Nichtangriffspakt vor.",
        "eu_diplo_events.11.a": "Nichtangriffspakt besiegeln (+1% Stabilität, +15 PP)",
        "eu_diplo_events.11.b": "Wir halten uns alle Optionen offen.",
        "eu_diplo_events.12.t": "Rüstungsersuchen aus [From.GetName]",
        "eu_diplo_events.12.desc": "Das Kriegsministerium von [From.GetNameDef] ersucht dringend um die Lieferung von 1.500 Infanteriewaffen und bietet im Gegenzug politischen Einfluss sowie 1 Zivilfabrik für ein Jahr.",
        "eu_diplo_events.12.a": "1.500 Gewehre liefern (+40 PP & +1 Zivilfabrik für 1 Jahr)",
        "eu_diplo_events.12.b": "Unsere Bestände bleiben im Land.",
        "eu_diplo_events.13.t": "Bündnissondierung aus [From.GetName]",
        "eu_diplo_events.13.desc": "Angesichts der Weltlage bekundet [From.GetNameDef] Interesse an einem engen militärischen Schulterschluss und bittet um Aufnahme in unser Bündnis.",
        "eu_diplo_events.13.a": "Herzlich willkommen im Bündnis (-25 PP)",
        "eu_diplo_events.13.b": "Der Zeitpunkt ist verfrüht.",
        "eu_diplo_events.14.t": "Waffenstillstandsangebot aus [From.GetName]",
        "eu_diplo_events.14.desc": "Unter dem Druck unserer Offensiven bittet [From.GetNameDef] um einen sofortigen Waffenstillstand und bietet die Übergabe aller von uns beanspruchten Gebiete an.",
        "eu_diplo_events.14.a": "Frieden zu unseren Bedingungen schließen!",
        "eu_diplo_events.14.b": "Bedingungslose Kapitulation erzwingen!",
    }

    loc_en = {
        "COP_TOPBAR_CHANCELLERY_TT": "§YConcert of Powers: Chancellery§!\\nLeft-click: Toggle the live AI Chancellery overlay (Head-of-State diplomacy).\\nRight-click: Open chat directly with the selected partner.",
        "COP_TOPBAR_GROUPS_TT": "§YDiplomatic Groups & Conferences§!\\nOpen custom diplomatic groups to negotiate with multiple heads of state simultaneously.",
        "COP_TOPBAR_TREATY_TT": "§YBilateral State Treaty Window§!\\nLeft-click: Toggle the native in-game treaty table (states, annexation, puppeting, pacts, leases).\\nRight-click: Receive an immediate in-game foreign diplomatic initiative (15-day cooldown).",
        "COP_TOPBAR_SETTINGS_TT": "§YAI Connection & Settings§!\\nOpen API keys, models ($0 guard), paths, and notification preferences.",
        "EU_DIPLO_OPEN_BTN": "Chancellery & AI Chat",
        "EU_DIPLO_OPEN_BTN_TT": "Left-click: Open in-game diplomatic chat with this Head of State. Right-click: Open native State Treaty table.",
        "EU_STATE_TOGGLE_OFFER": "[GetEuStateOfferLabel]",
        "EU_STATE_TOGGLE_DEMAND": "[GetEuStateDemandLabel]",
        "EU_STATE_ADD_OFFER": "+ Offer State",
        "EU_STATE_IN_OFFER": "✓ Offered",
        "EU_STATE_ADD_DEMAND": "+ Demand State",
        "EU_STATE_IN_DEMAND": "✓ Demanded",
        "EU_STATE_BAR_STATUS": "Offer: §Y[?ROOT.eu_offer_states^num|0]§! | Demand: §Y[?ROOT.eu_demand_states^num|0]§!",
        "EU_DIPLO_WIN_TITLE": "State Treaty: [ROOT.GetName] — [?eu_diplo_partner.GetName]",
        "EU_DIPLO_PARTNER_SUBTITLE": "Opinion: §Y[?eu_partner_opinion|0]§!  |  Factories: §Y[?eu_diplo_partner.num_of_factories|0]§!  |  Divisions: §Y[?eu_diplo_partner.num_divisions|0]§!",
        "EU_DIPLO_OFFER_HDR": "§GOur Offer (What We Give)§!",
        "EU_DIPLO_DEMAND_HDR": "§YOur Demand (What We Ask)§!",
        "EU_DIPLO_OFFER_STATES_LBL": "Offered States: §Y[?eu_offer_states^num|0]§!",
        "EU_DIPLO_DEMAND_STATES_LBL": "Demanded States: §Y[?eu_demand_states^num|0]§!",
        "EU_BTN_CLEAR": "Clear",
        "EU_BTN_AUTO_CLAIMS": "Select Our Claims & Cores",
        "EU_OFFER_CIVS_LBL": "Civilian Factories (1 Yr): §Y[?eu_offer_civs|0]§!",
        "EU_DEMAND_CIVS_LBL": "Demand Civs (1 Yr): §Y[?eu_demand_civs|0]§!",
        "EU_OFFER_INF_LBL": "Infantry Equipment: §Y[?eu_offer_inf_amt|0]§!",
        "EU_OFFER_SUP_LBL": "Support Equipment: §Y[?eu_offer_sup_amt|0]§!",
        "EU_OFFER_FUEL_LBL": "Fuel (thousands): §Y[?eu_offer_fuel_amt|0]k§!",
        "EU_OFFER_PP_LBL": "Political Power: §Y[?eu_offer_pp_amt|0]§!",
        "EU_TXT_ACTIVE": "§G[ON]§!",
        "EU_TXT_INACTIVE": "§R[OFF]§!",
        "EU_OFFER_RES_BTN": "Grant Resource Rights [GetEuOfferResStatus]",
        "EU_DEMAND_RES_BTN": "Demand Resource Rights [GetEuDemandResStatus]",
        "EU_CLAUSE_NAP_BTN": "Non-Aggression Pact [GetEuNapStatus]",
        "EU_CLAUSE_ACC_BTN": "Military Access [GetEuAccStatus]",
        "EU_CLAUSE_FAC_BTN": "Join Faction [GetEuFacStatus]",
        "EU_CLAUSE_WAR_BTN": "Join Our War [GetEuWarStatus]",
        "EU_CLAUSE_WP_BTN": "White Peace [GetEuWpStatus]",
        "EU_CLAUSE_PUP_BTN": "Become Puppet [GetEuPupStatus]",
        "EU_CLAUSE_GUAR_BTN": "Guarantee Independence [GetEuGuarStatus]",
        "EU_CLAUSE_ANNEX_BTN": "Full Annexation [GetEuAnnexStatus]",
        "EU_MAP_PICK_HINT": "Tip: Click states directly on the map! The bar above the state view lets you add/remove states from Offer or Demand.",
        "EU_SCORE_SUMMARY": "Negotiation Balance: §Y[?eu_net_score|+0]§!  (Offer: §G+[?eu_pos_score|0]§!  |  Cost: §R-[?eu_neg_score|0]§!)",
        "EU_BTN_RESET": "Reset",
        "EU_BTN_SIGN_TREATY": "Sign Treaty",
        "EU_BTN_SIGN_TREATY_TT": "Enacts all selected territories, factories, resources, equipment, and pact clauses immediately.",
        "EU_BTN_AI_CHAT": "Negotiate in AI Chancellery",
        "EU_BTN_AI_CHAT_TT": "Opens the in-game Concert of Powers Chancellery with this treaty draft, inbox, groups, and API configuration.",
        "EU_FOOTER_NOTE": "Use the topbar toolbar buttons for Chancellery, Groups, State Treaty, or AI Settings.",
        "eu_civ_lease_payment_dm": "Treaty Civilian Factory Lease",
        "eu_diplo_events.1.t": "State Treaty Ratified",
        "eu_diplo_events.1.desc": "Plenipotentiaries of both powers have signed the negotiated treaty. Territorial transfers, industrial leases, and diplomatic pacts enter into force immediately.",
        "eu_diplo_events.1.a": "A landmark diplomatic accord.",
        "eu_diplo_events.2.t": "Factory Lease Expired",
        "eu_diplo_events.2.desc": "The one-year civilian factory treaty lease has expired.",
        "eu_diplo_events.2.a": "Understood.",
        "eu_diplo_events.3.t": "Executive Directive Enacted",
        "eu_diplo_events.3.desc": "The leadership has transmitted the Concert of Powers directive across all ministries and military commands. Its measures take effect immediately.",
        "eu_diplo_events.3.a": "Orders executed.",
        "eu_diplo_events.4.t": "Multilateral Summit Accord Ratified",
        "eu_diplo_events.4.desc": "The participating powers at the international conference have signed a joint final protocol. Border adjustments, pacts, and transfers enter into force immediately.",
        "eu_diplo_events.4.a": "A new chapter in world affairs.",
        "eu_diplo_events.10.t": "Trade & Fuel Dispatch from [From.GetName]",
        "eu_diplo_events.10.desc": "The government of [From.GetNameDef] proposes a bilateral economic accord: in exchange for one leased civilian factory (1 year), they grant military access and deliver 18,000 fuel.",
        "eu_diplo_events.10.a": "Sign accord (-25 PP, +18k Fuel, Military Access)",
        "eu_diplo_events.10.b": "Decline politely.",
        "eu_diplo_events.11.t": "Border & Non-Aggression Note from [From.GetName]",
        "eu_diplo_events.11.desc": "Our neighbor [From.GetNameDef] seeks stability along our shared frontier and proposes a formal Non-Aggression Pact.",
        "eu_diplo_events.11.a": "Ratify Non-Aggression Pact (+1% Stability, +15 PP)",
        "eu_diplo_events.11.b": "Keep all strategic options open.",
        "eu_diplo_events.12.t": "Armaments Request from [From.GetName]",
        "eu_diplo_events.12.desc": "The Ministry of War in [From.GetNameDef] urgently requests 1,500 Infantry Equipment, offering Political Power and a 1-year Civilian Factory lease in return.",
        "eu_diplo_events.12.a": "Deliver 1,500 Rifles (+40 PP & +1 Civ Factory for 1 Yr)",
        "eu_diplo_events.12.b": "Keep all stockpiles at home.",
        "eu_diplo_events.13.t": "Alliance Overturn from [From.GetName]",
        "eu_diplo_events.13.desc": "Given current world events, [From.GetNameDef] seeks closer military alignment and requests admission into our faction.",
        "eu_diplo_events.13.a": "Welcome them into the faction (-25 PP)",
        "eu_diplo_events.13.b": "Not at this time.",
        "eu_diplo_events.14.t": "Armistice & Peace Offer from [From.GetName]",
        "eu_diplo_events.14.desc": "Under military pressure, [From.GetNameDef] requests an immediate White Peace and offers to cede all states we claim or core.",
        "eu_diplo_events.14.a": "Accept Peace on Our Terms!",
        "eu_diplo_events.14.b": "Fight on for Total Victory!",
    }

    for lang, d in (("german", loc_de), ("english", loc_en)):
        out = mod_dir / "localisation" / lang / f"zz_eu_diplo_l_{lang}.yml"
        out.parent.mkdir(parents=True, exist_ok=True)
        lines = [f"l_{lang}:"] + [f' {k}:0 "{v}"' for k, v in d.items()]
        out.write_bytes(b"\xef\xbb\xbf" + ("\n".join(lines) + "\n").encode("utf-8"))


def write_eu_diplomacy_system(mod_dir: Path, game_dir: Path | None = None) -> None:
    """Write all GFX, alerts & frontendmainview patches, dynamic modifiers, events, scripted effects, GUIs, and loc."""
    _write_eu_gfx(mod_dir)
    _write_patched_alerts_gui(mod_dir, game_dir)
    _write_patched_frontend_main_gui(mod_dir, game_dir)
    _write_eu_dynamic_modifiers_and_events(mod_dir)
    _write_eu_scripted_effects(mod_dir)
    _write_eu_gui_and_scripted_gui(mod_dir)
    _write_eu_decisions_and_loc(mod_dir)
