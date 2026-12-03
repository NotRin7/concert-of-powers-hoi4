"""Bilateral & Multilateral State Treaty system + Live AI Diplomacy bridge for HOI4 v1.20.*."""

from __future__ import annotations

from collections import deque
import re
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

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


def _tint_gold_frame1(icon: Image.Image) -> Image.Image:
    """Shift an antique-bronze icon into Vanilla HOI4's illuminated hover/active warm gold (Frame 1)."""
    rgba = icon.convert("RGBA")
    r, g, b, a = rgba.split()
    r = r.point(lambda v: min(255, int(v * 1.28 + 14)))
    g = g.point(lambda v: min(255, int(v * 1.20 + 10)))
    b = b.point(lambda v: min(255, int(v * 0.86 + 2)))
    return Image.merge("RGBA", (r, g, b, a))


def _make_vanilla_toolbar_button(icon_src: Path) -> Image.Image:
    """Create a 110x41 (2 frames of 55x41) Vanilla-matched HOI4 topbar button from an antique-bronze PNG."""
    assert icon_src.exists(), f"Missing toolbar source icon {icon_src}"
    fw, fh = 55, 41
    strip = Image.new("RGBA", (fw * 2, fh), (0, 0, 0, 0))
    raw_icon = Image.open(icon_src).convert("RGBA")
    bbox = raw_icon.getbbox()
    if bbox is not None:
        raw_icon = raw_icon.crop(bbox)
    base_icon = ImageOps.contain(raw_icon, (44, 34), method=Image.Resampling.LANCZOS)
    hi_icon = _tint_gold_frame1(base_icon)

    for frame_idx, icon_layer in enumerate((base_icon, hi_icon)):
        hi = frame_idx == 1
        slot = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        px = slot.load()
        assert px is not None

        # Interior mask matching rounded rect (1, 1)-(53, 39) r=3 so background steel shines through top
        mask = Image.new("L", (fw, fh), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle((1, 1, fw - 2, fh - 2), radius=3, fill=255)
        mpx = mask.load()
        assert mpx is not None

        for y in range(2, fh - 2):
            if hi:
                alpha_val = int(round(58 + (y - 2) * 50.0 / 36.0))
                col = (20, 29, 25)
            else:
                alpha_val = int(round(4 + (y - 2) * 96.0 / 36.0))
                col = (0, 0, 0)
            for x in range(2, fw - 2):
                m_a = mpx[x, y]
                if m_a > 0:
                    px[x, y] = (col[0], col[1], col[2], int(round(alpha_val * (m_a / 255.0))))

        # 1px outer slot rim matching Vanilla diplomacy_button.dds / production_button.dds
        border_layer = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        bd = ImageDraw.Draw(border_layer)
        border_col = (1, 1, 1, 168) if hi else (0, 0, 0, 168)
        bd.rounded_rectangle((1, 1, fw - 2, fh - 2), radius=3, outline=border_col, width=1)
        if hi:
            # Signature illuminated bottom bevel lip matching Vanilla staff_office_button.dds
            bd.line([(3, fh - 2), (fw - 4, fh - 2)], fill=(175, 178, 130, 155), width=1)
            bd.point((2, fh - 2), fill=(160, 164, 120, 135))
            bd.point((fw - 3, fh - 2), fill=(160, 164, 120, 135))
        slot = Image.alpha_composite(slot, border_layer)

        # Center icon with subtle 1px blurred cast shadow (crisp Vanilla active frame, no blurred backdrop)
        ox = (fw - icon_layer.width) // 2
        oy = (fh - icon_layer.height) // 2
        shadow_mask = icon_layer.getchannel("A").point(lambda v: int(v * 175 / 255)).filter(
            ImageFilter.GaussianBlur(0.6)
        )
        shadow = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        shadow.paste(Image.new("RGBA", icon_layer.size, (0, 0, 0, 255)), (ox + 1, oy + 1), shadow_mask)
        slot = Image.alpha_composite(slot, shadow)

        fg = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        fg.paste(icon_layer, (ox, oy), icon_layer)
        slot = Image.alpha_composite(slot, fg)
        strip.paste(slot, (frame_idx * fw, 0))

    return strip


def _write_extended_topbar_bg(mod_dir: Path, game_dir: Path | None) -> None:
    """Extend Vanilla topbar background_extended.dds by +55px to seamlessly seat the single Chancellery button."""
    if game_dir is None:
        return
    src = game_dir / "gfx" / "interface" / "topbar" / "background_extended.dds"
    if not src.exists():
        return
    orig = Image.open(src).convert("RGBA")
    extended = orig.copy()
    # Original lower toolbar steel spans x=0..680, diagonal bracket x=680..736; extend steel +55px and shift bracket
    steel_strip = orig.crop((625, 35, 680, orig.height))
    end_bracket = orig.crop((680, 35, 736, orig.height))
    extended.paste(steel_strip, (680, 35))
    extended.paste(end_bracket, (735, 35))
    _write_bgra_dds(
        mod_dir / "gfx" / "interface" / "topbar" / "background_extended.dds",
        extended,
        extended.width,
        extended.height,
    )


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


def _write_eu_gfx(mod_dir: Path, game_dir: Path | None = None) -> None:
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

    # 4. Extended Vanilla Topbar background_extended.dds + single 110x41 Chancellery Toolbar Button
    _write_extended_topbar_bg(mod_dir, game_dir)
    _write_bgra_dds(
        mod_dir / "gfx" / "interface" / "cop_topbar_chancellery.dds",
        _make_vanilla_toolbar_button(ASSETS_SRC / "btn_chancellery.png"),
        110,
        41,
    )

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
\t\teffectFile = "gfx/FX/buttonstate.lua"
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
    """Shift topbar alert icon start positions right to 722/778 to clear the single Chancellery button."""
    if game_dir is None:
        return
    src = game_dir / "interface" / "alerts.gui"
    if not src.exists():
        return
    txt = src.read_text(encoding="utf-8-sig", errors="ignore")
    txt, n1 = re.subn(
        r'(name\s*=\s*"alerticon_startposition"\s*\n\s*position\s*=\s*\{\s*x\s*=\s*)662(\s+y\s*=\s*38\s*\})',
        r"\g<1>722\g<2>",
        txt,
        count=1,
    )
    txt, n2 = re.subn(
        r'(name\s*=\s*"alerticon_startposition_extended"\s*\n\s*position\s*=\s*\{\s*x\s*=\s*)718(\s+y\s*=\s*38\s*\})',
        r"\g<1>778\g<2>",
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
\t}

\toption = {
\t\tname = eu_diplo_events.2.a
\t}
}

country_event = {
\tid = eu_diplo_events.5
\ttitle = eu_diplo_events.2.t
\tdesc = eu_diplo_events.2.desc
\tpicture = GFX_report_event_generic_factory
\tis_triggered_only = yes
\thidden = yes

\timmediate = {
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
\t\t\t\tcountry_event = { id = eu_diplo_events.5 days = 365 }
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
\t\tcountry_event = { id = eu_diplo_events.5 days = 365 }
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
\tset_variable = { eu_partner_factories = 0 }
\tset_variable = { eu_partner_divs = 0 }
\tset_variable = { eu_at_war = 0 }

\tif = {
\t\tlimit = { var:eu_diplo_partner = { exists = yes } }
\t\tvar:eu_diplo_partner = {
\t\t\tset_temp_variable = { tmp_op = opinion@ROOT }
\t\t\tset_variable = { ROOT.eu_partner_opinion = tmp_op }
\t\t\tset_variable = { ROOT.eu_partner_factories = num_of_factories }
\t\t\tset_variable = { ROOT.eu_partner_divs = num_divisions }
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
\tlog = "<<COP_WORLD_TICK>>|date=[GetDateText]|player=[THIS.GetTag]|pname=[THIS.GetName]|leader=[THIS.GetLeader]|gov=[?t_p_gov|0]|threat=[?global.threat]|war=[?t_player_war|0]|ic=[?THIS.num_of_factories|0]|mil=[?THIS.num_of_military_factories|0]|civ=[?THIS.num_of_civilian_factories|0]|divs=[?THIS.num_divisions|0]|pp=[?THIS.political_power|0]|stab=[?THIS.stability]|ws=[?THIS.has_war_support]|surr=[?THIS.surrender_progress]"
\tevery_other_country = {
\t\tlimit = {
\t\t\texists = yes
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
\t\tlog = "<<COP_COUNTRY_STATUS>>|player=[PREV.GetTag]|tag=[THIS.GetTag]|name=[THIS.GetName]|leader=[THIS.GetLeader]|op=[?t_op|0]|war=[?t_war|0]|ally=[?t_ally|0]|subj=[?t_subj|0]|major=[?t_major|0]|ic=[?THIS.num_of_factories|0]|mil=[?THIS.num_of_military_factories|0]|civ=[?THIS.num_of_civilian_factories|0]|divs=[?THIS.num_divisions|0]|gov=[?t_gov|0]|surr=[?THIS.surrender_progress]"
\t}
\tlog = "<<COP_WORLD_SYNC_DONE>>|player=[THIS.GetTag]"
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
\t\t\tcountry_event = { id = eu_diplo_events.5 days = 365 }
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
\t\tcountry_event = { id = eu_diplo_events.5 days = 365 }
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
\t\tvar:eu_diplo_partner = {
\t\t\tROOT = { annex_country = { target = PREV transfer_troops = no } }
\t\t}
\t}

\tpve_refresh_all_endonyms = yes
\tcountry_event = { id = eu_diplo_events.1 hours = 0 }
\teu_init_or_reset_deal = yes
}

cop_close_all_topbar_windows = {
\tclr_country_flag = cop_chancellery_window_open
\tclr_country_flag = cop_groups_window_open
\tclr_country_flag = eu_diplo_window_open
\tclr_country_flag = cop_settings_window_open
\tset_variable = { cop_chancellery_btn_frame = 1 }
\tset_variable = { cop_groups_btn_frame = 1 }
\tset_variable = { eu_treaty_btn_frame = 1 }
\tset_variable = { cop_settings_btn_frame = 1 }
}
""",
        encoding="utf-8",
    )


def _write_eu_gui_and_scripted_gui(mod_dir: Path) -> None:
    ui_dir = mod_dir / "interface"
    ui_dir.mkdir(parents=True, exist_ok=True)
    (ui_dir / "zz_eu_diplomacy.gui").write_text(
        """guiTypes = {

\t# 0. Persistent Topbar Concert of Powers Chancellery Button (55x41 directly right of officer_corp_button)
\tcontainerWindowType = {
\t\tname = "eu_diplo_topbar_window"
\t\tposition = { x = 680 y = 36 }
\t\tsize = { width = 55 height = 41 }

\t\tbuttonType = {
\t\t\tname = "cop_topbar_chancellery_btn"
\t\t\tposition = { x = 0 y = 0 }
\t\t\tquadTextureSprite = "GFX_cop_topbar_chancellery"
\t\t\tpdx_tooltip = "COP_TOPBAR_CHANCELLERY_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}
\t}

\t# 1. Button embedded inside foreign diplomacy panel (left of National Spirits strip)
\tcontainerWindowType = {
\t\tname = "eu_diplo_country_btn_window"
\t\tposition = { x = 16 y = 314 }
\t\tsize = { width = 148 height = 36 }

\t\tbuttonType = {
\t\t\tname = "eu_open_from_country_btn"
\t\t\tposition = { x = 0 y = 0 }
\t\t\tquadTextureSprite = "GFX_button_148x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_DIPLO_OPEN_BTN"
\t\t\tpdx_tooltip = "EU_DIPLO_OPEN_BTN_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}
\t}

\t# 2. State-Picker bar above selected_state_view for one-click territory/claim selection
\tcontainerWindowType = {
\t\tname = "cop_state_picker_bar"
\t\tposition = { x = 14 y = -36 }
\t\tsize = { width = 385 height = 36 }

\t\tbuttonType = {
\t\t\tname = "cop_state_offer_btn"
\t\t\tposition = { x = 0 y = 0 }
\t\t\tquadTextureSprite = "GFX_button_123x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_STATE_ADD_OFFER"
\t\t\tpdx_tooltip = "EU_STATE_TOGGLE_OFFER_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}
\t\tbuttonType = {
\t\t\tname = "cop_state_demand_btn"
\t\t\tposition = { x = 127 y = 0 }
\t\t\tquadTextureSprite = "GFX_button_123x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "EU_STATE_ADD_DEMAND"
\t\t\tpdx_tooltip = "EU_STATE_TOGGLE_DEMAND_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
\t\t}
\t\tbuttonType = {
\t\t\tname = "cop_state_claim_btn"
\t\t\tposition = { x = 254 y = 0 }
\t\t\tquadTextureSprite = "GFX_button_123x34"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "COP_STATE_ADD_CLAIM"
\t\t\tpdx_tooltip = "COP_STATE_ADD_CLAIM_TT"
\t\t\tclicksound = click_ok
\t\t\toversound = ui_menu_over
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
\t\t\t\t\teu_init_or_reset_deal = yes
\t\t\t\t\tcop_log_world_tick = yes
\t\t\t\t\teu_log_ai_snapshot = yes
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tcop_state_picker_gui = {
\t\tcontext_type = selected_state_context
\t\tparent_window_token = selected_state_view
\t\twindow_name = "cop_state_picker_bar"

\t\tvisible = {
\t\t\tROOT = { is_ai = no }
\t\t}

\t\tai_enabled = { always = no }

\t\teffects = {
\t\t\tcop_state_offer_btn_click = {
\t\t\t\tlog = "<<COP_MAP_STATE>>|side=offer|mode=toggle|id=[THIS.GetID]"
\t\t\t}
\t\t\tcop_state_demand_btn_click = {
\t\t\t\tlog = "<<COP_MAP_STATE>>|side=demand|mode=toggle|id=[THIS.GetID]"
\t\t\t}
\t\t\tcop_state_claim_btn_click = {
\t\t\t\tlog = "<<COP_MAP_STATE>>|side=claim|mode=toggle|id=[THIS.GetID]"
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

defined_text = {
\tname = GetEuMapPickerStatus
\ttext = { trigger = { has_country_flag = cop_map_picker_open } localization_key = EU_TXT_ACTIVE }
\ttext = { localization_key = EU_TXT_INACTIVE }
}

defined_text = {
\tname = GetCopStandaloneStatus
\ttext = { trigger = { has_global_flag = cop_bridge_only } localization_key = EU_TXT_INACTIVE }
\ttext = { localization_key = EU_TXT_ACTIVE }
}
""",
        encoding="utf-8",
    )

    loc_de = {
        "COP_TOPBAR_CHANCELLERY_TT": "§YKonzert der Mächte: Diplomatie§!\\nLinksklick: Öffnet bzw. schließt die Diplomatie als linkes Seitenmenü (Chat, Gruppen, Direktiven, Verträge & KI-Setup).\\nRechtsklick: Öffnet direkt das Gespräch mit dem zuletzt gewählten Partner.",
        "COP_TOPBAR_GROUPS_TT": "§YDiplomatische Gruppen & Konferenzen§!\\nLinksklick: Öffnet den Gruppen- & Konferenzen-Tab direkt im Overlay.\\nRechtsklick: Öffnet die native In-Game-Konferenzübersicht.",
        "COP_TOPBAR_TREATY_TT": "§YBilaterales Vertragsfenster§!\\nLinksklick: Öffnet das native In-Game-Vertragsfenster für Gebiete, Annexion, Marionetten, Pakte und Lieferungen.\\nRechtsklick: Empfängt sofort eine In-Game-Sondierung aus dem Ausland (15 Tage Abklingzeit).",
        "COP_TOPBAR_SETTINGS_TT": "§YKI-Verbindung & Einstellungen§!\\nLinksklick: Öffnet den Einstellungs-Tab im Overlay (API-Schlüssel, Modelle, $0-Schutz, Pfade).\\nRechtsklick: Öffnet die nativen In-Game-Schalter (Sondierungen & Gebietsleiste).",
        "EU_DIPLO_OPEN_BTN": "KI-Diplomatie",
        "EU_DIPLO_OPEN_BTN_TT": "Linksklick: Öffnet direkt im Spiel den diplomatischen Chat mit diesem Staatsoberhaupt.\\nRechtsklick: Öffnet das native Staatsvertragsfenster.",
        "EU_STATE_TOGGLE_OFFER": "[GetEuStateOfferLabel]",
        "EU_STATE_TOGGLE_DEMAND": "[GetEuStateDemandLabel]",
        "EU_STATE_TOGGLE_OFFER_TT": "Fügt diesen Bundesstaat bzw. dieses Gebiet unserem Vertragsangebot hinzu oder entfernt es daraus.",
        "EU_STATE_TOGGLE_DEMAND_TT": "Fügt dieses Gebiet unserer Vertragsforderung hinzu oder entfernt es daraus.",
        "EU_STATE_ADD_OFFER": "+ Angebot",
        "EU_STATE_IN_OFFER": "✓ Angebot",
        "EU_STATE_ADD_DEMAND": "+ Forderung",
        "EU_STATE_IN_DEMAND": "✓ Gefordert",
        "COP_STATE_ADD_CLAIM": "+ Anspruch",
        "COP_STATE_ADD_CLAIM_TT": "Markiert diesen Bundesstaat als territorialen Anspruch (Claim) für deinen Vertragsentwurf.",
        "EU_STATE_BAR_STATUS": "Angebot: §Y[?ROOT.eu_offer_states^num|0]§! | Ford.: §Y[?ROOT.eu_demand_states^num|0]§!",
        "EU_DIPLO_WIN_TITLE": "Staatsvertrag: [ROOT.GetName] — [?eu_diplo_partner.GetName]",
        "EU_DIPLO_PARTNER_SUBTITLE": "Staatsoberhaupt: §Y[?eu_diplo_partner.GetLeader]§!  |  Meinung: §Y[?eu_partner_opinion|0]§!\\nFabriken: §Y[?eu_partner_factories|0]§!  |  Divisionen: §Y[?eu_partner_divs|0]§!",
        "EU_MAP_PICKER_BTN": "Gebietsleiste [GetEuMapPickerStatus]",
        "EU_MAP_PICKER_BTN_TT": "Blendet die Gebietsauswahl-Leiste über der Provinzkarte auch außerhalb dieses Vertragsfensters ein oder aus.",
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
        "EU_TXT_ACTIVE": "§G(AN)§!",
        "EU_TXT_INACTIVE": "§R(AUS)§!",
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
        "COP_CHANCELLERY_WIN_TITLE": "Staatskanzlei: [ROOT.GetName]",
        "COP_CHANCELLERY_PARTNER_INFO": "Staatsoberhaupt ([?eu_diplo_partner.GetName]): §Y[?eu_diplo_partner.GetLeader]§!\\nMeinung: §Y[?eu_partner_opinion|0]§!  |  Fabriken: §Y[?eu_partner_factories|0]§!  |  Div.: §Y[?eu_partner_divs|0]§!",
        "COP_CHANCELLERY_BODY": "§YDiplomatische KI-Staatskanzlei (Staatsoberhaupt zu Staatsoberhaupt)§!\\n\\nUnser Staatsoberhaupt §Y[ROOT.GetLeader]§! führt bilaterale Depeschen und Rollenspiel-Verhandlungen direkt über die externe KI-Brücke. Für das Live-Chat-Fenster muss Start_Concert_Linux_Mac.sh (mit installiertem PySide6) gestartet sein.\\n\\nDirekt im Spiel kannst du hier sofort das native Staatsvertragsfenster öffnen oder eine diplomatische Sondierung auslösen.",
        "COP_CHANCELLERY_OPEN_TREATY": "Staatsvertrag öffnen",
        "COP_CHANCELLERY_OPEN_TREATY_TT": "Wechselt direkt zum nativen In-Game-Staatsvertragsfenster für Gebietsabtretungen, Annexion, Marionetten und Pakte.",
        "COP_CHANCELLERY_DISPATCH": "Sondierung anfordern",
        "COP_CHANCELLERY_DISPATCH_TT": "Empfängt sofort eine In-Game-Depesche aus dem Ausland (15 Tage Abklingzeit; erfordert aktive In-Game-Sondierungen).",
        "COP_CHANCELLERY_SIGNAL_BTN": "Live-KI-Overlay anfunken",
        "COP_CHANCELLERY_SIGNAL_TT": "Sendet das Signal zum Einblenden des externen KI-Staatskanzlei-Overlays an Concert Bridge.",
        "COP_GROUPS_WIN_TITLE": "Diplomatische Gruppen & Konferenzen",
        "COP_GROUPS_BODY": "§YMultilaterale Konferenzen & Geheimbündnisse§!\\n\\nIn der externen KI-Staatskanzlei (Start_Concert_Linux_Mac.sh + PySide6) lassen sich beliebige Ländergruppen mit mehreren Staatsoberhäuptern gleichzeitig anlegen — inkl. Tipp-Anzeige, Weltpolitik-Briefing und gemeinsam ratifizierter Gipfelverträge.\\n\\nBis dahin kannst du hier direkt die Gebietsauswahl auf der Karte oder den bilateralen Staatsvertrag aufrufen.",
        "COP_GROUPS_SIGNAL_BTN": "Gruppen-Overlay öffnen",
        "COP_GROUPS_SIGNAL_TT": "Sendet das Signal zum Öffnen des Gruppen-Tabs im externen KI-Overlay.",
        "COP_SETTINGS_WIN_TITLE": "Konzert der Mächte — Einstellungen",
        "COP_SETTINGS_BODY": "§YSystemstatus & Schnittstelle§!\\n\\n• API-Schlüssel, Modellauswahl ($0-Schutz), Spielpfade und Toast-Benachrichtigungen werden im Einstellungen-Tab der Desktop-Brücke verwaltet (Start_Concert_Linux_Mac.sh, benötigt PySide6).\\n• Unten kannst du die nativen In-Game-Funktionen direkt umschalten:",
        "COP_SETTINGS_STANDALONE_BTN": "In-Game-Depeschen [GetCopStandaloneStatus]",
        "COP_SETTINGS_STANDALONE_TT": "Schaltet automatische und manuelle In-Game-Depeschen aus dem Ausland ein oder aus.",
        "COP_SETTINGS_SIGNAL_BTN": "Brücken-Einstellungen öffnen",
        "COP_SETTINGS_SIGNAL_TT": "Sendet das Signal zum Öffnen der KI-Einstellungen im externen Overlay.",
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
        "COP_TOPBAR_CHANCELLERY_TT": "§YConcert of Powers: Diplomacy§!\\nLeft-click: Toggle the integrated Diplomacy left side-drawer (Chat, Groups, Directives, Treaties & AI Setup).\\nRight-click: Open chat directly with the selected partner.",
        "COP_TOPBAR_GROUPS_TT": "§YDiplomatic Groups & Conferences§!\\nLeft-click: Open the Groups & Conferences tab directly inside the overlay.\\nRight-click: Open the native in-game Groups overview.",
        "COP_TOPBAR_TREATY_TT": "§YBilateral State Treaty Window§!\\nLeft-click: Toggle the native in-game treaty table (states, annexation, puppeting, pacts, leases).\\nRight-click: Receive an immediate in-game foreign diplomatic initiative (15-day cooldown).",
        "COP_TOPBAR_SETTINGS_TT": "§YAI Connection & Settings§!\\nLeft-click: Open the Settings tab in the overlay (API keys, models, $0 guard, paths).\\nRight-click: Open the native in-game option toggles.",
        "EU_DIPLO_OPEN_BTN": "AI Diplomacy",
        "EU_DIPLO_OPEN_BTN_TT": "Left-click: Open in-game diplomatic chat with this Head of State.\\nRight-click: Open native State Treaty table.",
        "EU_STATE_TOGGLE_OFFER": "[GetEuStateOfferLabel]",
        "EU_STATE_TOGGLE_DEMAND": "[GetEuStateDemandLabel]",
        "EU_STATE_TOGGLE_OFFER_TT": "Adds or removes this state from our territorial treaty offer.",
        "EU_STATE_TOGGLE_DEMAND_TT": "Adds or removes this state from our territorial treaty demand.",
        "EU_STATE_ADD_OFFER": "+ Offer",
        "EU_STATE_IN_OFFER": "✓ Offered",
        "EU_STATE_ADD_DEMAND": "+ Demand",
        "EU_STATE_IN_DEMAND": "✓ Demanded",
        "COP_STATE_ADD_CLAIM": "+ Claim",
        "COP_STATE_ADD_CLAIM_TT": "Adds or removes this state as a territorial claim in your treaty draft.",
        "EU_STATE_BAR_STATUS": "Offer: §Y[?ROOT.eu_offer_states^num|0]§! | Demand: §Y[?ROOT.eu_demand_states^num|0]§!",
        "EU_DIPLO_WIN_TITLE": "State Treaty: [ROOT.GetName] — [?eu_diplo_partner.GetName]",
        "EU_DIPLO_PARTNER_SUBTITLE": "Head of State: §Y[?eu_diplo_partner.GetLeader]§!  |  Opinion: §Y[?eu_partner_opinion|0]§!\\nFactories: §Y[?eu_partner_factories|0]§!  |  Divisions: §Y[?eu_partner_divs|0]§!",
        "EU_MAP_PICKER_BTN": "State Picker [GetEuMapPickerStatus]",
        "EU_MAP_PICKER_BTN_TT": "Toggles the docked state-selection bar above the Vanilla state view even when this treaty dialog is closed.",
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
        "EU_TXT_ACTIVE": "§G(ON)§!",
        "EU_TXT_INACTIVE": "§R(OFF)§!",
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
        "COP_CHANCELLERY_WIN_TITLE": "Chancellery: [ROOT.GetName]",
        "COP_CHANCELLERY_PARTNER_INFO": "Head of State ([?eu_diplo_partner.GetName]): §Y[?eu_diplo_partner.GetLeader]§!\\nOpinion: §Y[?eu_partner_opinion|0]§!  |  Fac.: §Y[?eu_partner_factories|0]§!  |  Div.: §Y[?eu_partner_divs|0]§!",
        "COP_CHANCELLERY_BODY": "§YDiplomatic AI Chancellery (Head-of-State to Head-of-State)§!\\n\\nOur leader §Y[ROOT.GetLeader]§! conducts live role-play dispatches via the external AI bridge. Run Start_Concert_Linux_Mac.sh (with PySide6 installed) for the live chat overlay.\\n\\nDirectly in-game you can open the native State Treaty window or request a foreign dispatch below.",
        "COP_CHANCELLERY_OPEN_TREATY": "Open State Treaty",
        "COP_CHANCELLERY_OPEN_TREATY_TT": "Switches to the native in-game bilateral State Treaty window (territory, annexation, puppeting, pacts).",
        "COP_CHANCELLERY_DISPATCH": "Request Dispatch",
        "COP_CHANCELLERY_DISPATCH_TT": "Receives an immediate in-game foreign diplomatic initiative (15-day cooldown when enabled).",
        "COP_CHANCELLERY_SIGNAL_BTN": "Signal AI Bridge Overlay",
        "COP_CHANCELLERY_SIGNAL_TT": "Sends the show-overlay signal to the running Concert Bridge desktop overlay.",
        "COP_GROUPS_WIN_TITLE": "Diplomatic Groups & Conferences",
        "COP_GROUPS_BODY": "§YMultilateral Conferences & Diplomatic Groups§!\\n\\nThe external AI Chancellery (Start_Concert_Linux_Mac.sh + PySide6) lets you create multi-nation groups with live typing indicators and multilateral summit accords.\\n\\nIn-game you can jump straight to the State Treaty table or toggle the map State Picker below.",
        "COP_GROUPS_SIGNAL_BTN": "Open Groups Overlay",
        "COP_GROUPS_SIGNAL_TT": "Signals the running Concert Bridge to focus the Groups & Conferences tab.",
        "COP_SETTINGS_WIN_TITLE": "Concert of Powers — Settings",
        "COP_SETTINGS_BODY": "§YSystem Status & Bridge Interface§!\\n\\n• API keys, AI model selection ($0 guard), paths, and toast preferences live in the desktop bridge Settings tab (Start_Concert_Linux_Mac.sh, requires PySide6).\\n• Toggle native in-game options directly below:",
        "COP_SETTINGS_STANDALONE_BTN": "In-Game Dispatches [GetCopStandaloneStatus]",
        "COP_SETTINGS_STANDALONE_TT": "Enables or disables automatic and manual standalone foreign dispatches in-game.",
        "COP_SETTINGS_SIGNAL_BTN": "Open Bridge Settings",
        "COP_SETTINGS_SIGNAL_TT": "Signals the running Concert Bridge to open its Settings tab.",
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
    _write_eu_gfx(mod_dir, game_dir)
    _write_patched_alerts_gui(mod_dir, game_dir)
    _write_patched_frontend_main_gui(mod_dir, game_dir)
    _write_eu_dynamic_modifiers_and_events(mod_dir)
    _write_eu_scripted_effects(mod_dir)
    _write_eu_gui_and_scripted_gui(mod_dir)
    _write_eu_decisions_and_loc(mod_dir)
