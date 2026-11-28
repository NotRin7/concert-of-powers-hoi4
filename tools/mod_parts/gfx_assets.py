"""Custom GFX assets compiler: 32-bit BGRA DDS writers, procedural medallions, flags, and .gfx registration."""

from __future__ import annotations

import shutil
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ASSETS_SRC = Path(__file__).resolve().parent.parent / "assets_src"

TGA_FLAG_SPECS: dict[str, tuple[int, int, int]] = {
    "": (82, 52, 8),
    "medium": (41, 26, 8),
    "small": (10, 7, 0),
}

EVENT_DDS_SPECS: list[tuple[str, str]] = [
    ("evt_reichskanzlei.png", "axis_evt_reichskanzlei.dds"),
    ("evt_speer_armaments.png", "axis_evt_speer_armaments.dds"),
    ("evt_burgundy_order.png", "axis_evt_burgundy_order.dds"),
    ("evt_decima_mas.png", "axis_evt_decima_mas.dds"),
    ("evt_tokyo_conference.png", "axis_evt_tokyo_conference.dds"),
    ("evt_yanagi_submarines.png", "axis_evt_yanagi_submarines.dds"),
]

DEC_CAT_DDS_SPECS: list[tuple[str, str]] = [
    ("evt_reichskanzlei.png", "dec_cat_ger_polycracy.dds"),
    ("evt_decima_mas.png", "dec_cat_ita_mare_nostrum.dds"),
    ("cover_tripartite.png", "dec_cat_tripartite_council.dds"),
]

FACTION_ICONS: list[str] = [
    "ger_fac_wehrmacht.dds",
    "ger_fac_ss.dds",
    "ger_fac_nsdap.dds",
    "ger_fac_sa.dds",
    "ger_fac_speer.dds",
]


def write_bgra_dds(dst_path: Path, img: Image.Image, width: int, height: int) -> None:
    """Write an uncompressed 32-bit A8R8G8B8 (BGRA byte order) DDS file matching Vanilla HOI4."""
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    resized = img.convert("RGBA").resize((width, height), Image.Resampling.LANCZOS)
    raw_rgba = resized.tobytes()
    # Swap R,G,B,A -> B,G,R,A cleanly
    bgra = bytearray(len(raw_rgba))
    bgra[0::4] = raw_rgba[2::4]
    bgra[1::4] = raw_rgba[1::4]
    bgra[2::4] = raw_rgba[0::4]
    bgra[3::4] = raw_rgba[3::4]

    header = struct.pack(
        "<32I",
        542327876,   # "DDS "
        124,         # dwSize
        4111,        # dwFlags: CAPS | HEIGHT | WIDTH | PITCH | PIXELFORMAT
        height,
        width,
        width * 4,   # dwPitchOrLinearSize
        0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
        32,          # ddspf.dwSize
        65,          # ddspf.dwFlags: DDPF_RGB | DDPF_ALPHAPIXELS
        0,           # FourCC
        32,          # RGBBitCount
        0x00FF0000,  # RBitMask
        0x0000FF00,  # GBitMask
        0x000000FF,  # BBitMask
        0xFF000000,  # ABitMask
        4096,        # dwCaps: DDSCAPS_TEXTURE
        0, 0, 0, 0,
    )
    dst_path.write_bytes(header + bytes(bgra))


def _style_newsreel_frame(src_png: Path, width: int, height: int) -> Image.Image:
    """Crop/fit source image to archival sepia-monochrome wartime newsreel tone with subtle border."""
    img = Image.open(src_png).convert("RGB")
    fitted = ImageOps.fit(img, (width, height), method=Image.Resampling.LANCZOS)
    gray = ImageOps.grayscale(fitted)
    gray = ImageEnhance.Contrast(gray).enhance(1.18)
    # Warm archival sepia tint
    sepia = ImageOps.colorize(gray, black=(14, 13, 12), white=(238, 229, 210)).convert("RGBA")
    draw = ImageDraw.Draw(sepia)
    draw.rectangle((0, 0, width - 1, height - 1), outline=(25, 22, 18, 255), width=2)
    draw.rectangle((2, 2, width - 3, height - 3), outline=(92, 82, 66, 200), width=1)
    return sepia


def _make_medallion_base(
    bg_color: tuple[int, int, int, int],
    rim_outer: tuple[int, int, int, int],
    rim_inner: tuple[int, int, int, int],
) -> Image.Image:
    """Render a crisp 152x152 supersampled metallic medallion later downscaled to 38x38."""
    s = 152
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((4, 4, s - 5, s - 5), fill=(12, 12, 14, 240))
    draw.ellipse((8, 8, s - 9, s - 9), fill=bg_color, outline=rim_outer, width=10)
    draw.ellipse((20, 20, s - 21, s - 21), outline=rim_inner, width=4)
    return img


def _render_faction_medallions(dec_dir: Path) -> None:
    s = 152
    c = s // 2

    # 1. Wehrmacht / OKW: Field-grey medallion + silver/black Balkenkreuz-Eisenkreuz
    img = _make_medallion_base((58, 66, 60, 255), (175, 182, 188, 255), (90, 98, 95, 255))
    d = ImageDraw.Draw(img)
    # Cross arms flared slightly
    d.polygon([(c - 18, 28), (c + 18, 28), (c + 11, c - 11), (c - 11, c - 11)], fill=(22, 24, 26, 255), outline=(228, 234, 238, 255))
    d.polygon([(c - 11, c + 11), (c + 11, c + 11), (c + 18, s - 28), (c - 18, s - 28)], fill=(22, 24, 26, 255), outline=(228, 234, 238, 255))
    d.polygon([(28, c - 18), (c - 11, c - 11), (c - 11, c + 11), (28, c + 18)], fill=(22, 24, 26, 255), outline=(228, 234, 238, 255))
    d.polygon([(c + 11, c - 11), (s - 28, c - 18), (s - 28, c + 18), (c + 11, c + 11)], fill=(22, 24, 26, 255), outline=(228, 234, 238, 255))
    d.rectangle((c - 12, c - 12, c + 12, c + 12), fill=(22, 24, 26, 255))
    write_bgra_dds(dec_dir / "ger_fac_wehrmacht.dds", img, 38, 38)

    # 2. SS / RSHA: Jet-black medallion + silver shield & double chevron/oakleaf
    img = _make_medallion_base((22, 22, 26, 255), (195, 200, 206, 255), (96, 98, 105, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(40, 34), (112, 34), (112, 86), (c, 124), (40, 86)], fill=(38, 40, 46, 255), outline=(225, 228, 232, 255), width=6)
    d.polygon([(52, 62), (c, 44), (100, 62), (100, 74), (c, 56), (52, 74)], fill=(225, 230, 236, 255))
    d.polygon([(52, 82), (c, 64), (100, 82), (100, 94), (c, 76), (52, 94)], fill=(225, 230, 236, 255))
    write_bgra_dds(dec_dir / "ger_fac_ss.dds", img, 38, 38)

    # 3. NSDAP & Gauleiter: Crimson medallion + golden stylized heraldic wings & wreath
    img = _make_medallion_base((132, 26, 26, 255), (218, 178, 72, 255), (242, 208, 110, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(26, 52), (126, 52), (112, 68), (c, 62), (40, 68)], fill=(242, 204, 88, 255))
    d.polygon([(34, 70), (118, 70), (102, 82), (c, 78), (50, 82)], fill=(224, 182, 68, 255))
    d.ellipse((c - 10, 34, c + 10, 52), fill=(242, 204, 88, 255))
    d.ellipse((c - 18, 84, c + 18, 120), outline=(242, 204, 88, 255), width=8)
    write_bgra_dds(dec_dir / "ger_fac_nsdap.dds", img, 38, 38)

    # 4. SA: Ochre-brown medallion + bronze spearhead & winged lightning-chevron
    img = _make_medallion_base((124, 84, 42, 255), (212, 166, 98, 255), (156, 114, 62, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(c, 28), (108, 84), (86, 84), (c, 124), (66, 84), (44, 84)], fill=(238, 200, 126, 255), outline=(42, 28, 14, 255), width=4)
    d.rectangle((c - 6, 44, c + 6, 108), fill=(58, 38, 18, 255))
    write_bgra_dds(dec_dir / "ger_fac_sa.dds", img, 38, 38)

    # 5. Speer / Rüstungsministerium: Steel-blue medallion + silver industrial gear & armor silhouette
    img = _make_medallion_base((40, 62, 86, 255), (196, 206, 218, 255), (110, 132, 156, 255))
    d = ImageDraw.Draw(img)
    import math
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        tx = int(c + 40 * math.cos(rad))
        ty = int(c + 40 * math.sin(rad))
        d.ellipse((tx - 9, ty - 9, tx + 9, ty + 9), fill=(215, 224, 232, 255))
    d.ellipse((c - 34, c - 34, c + 34, c + 34), fill=(215, 224, 232, 255))
    d.ellipse((c - 18, c - 18, c + 18, c + 18), fill=(40, 62, 86, 255))
    d.rectangle((c - 8, c - 26, c + 38, c - 14), fill=(240, 198, 86, 255))
    write_bgra_dds(dec_dir / "ger_fac_speer.dds", img, 38, 38)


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


def write_axis_v2_gfx_and_flags(game_dir: Path, mod_dir: Path) -> int:
    """Compile thumbnail.png, 14 custom .dds textures, extra cosmetic flags, and .gfx registry."""
    # Verify sources exist
    for src_name, _ in EVENT_DDS_SPECS:
        assert (ASSETS_SRC / src_name).exists(), f"Missing {ASSETS_SRC / src_name}"
    assert (ASSETS_SRC / "cover_tripartite.png").exists(), f"Missing {ASSETS_SRC / 'cover_tripartite.png'}"

    # 1. 512x512 thumbnail.png from cover_tripartite.png
    cover = Image.open(ASSETS_SRC / "cover_tripartite.png").convert("RGBA")
    thumb = ImageOps.fit(cover, (512, 512), method=Image.Resampling.LANCZOS)
    tdraw = ImageDraw.Draw(thumb)
    tdraw.rectangle((0, 0, 511, 511), outline=(185, 148, 68, 255), width=6)
    tdraw.rectangle((6, 6, 505, 505), outline=(28, 24, 20, 255), width=3)
    thumb.save(mod_dir / "thumbnail.png", format="PNG")

    # 2. Event Pictures (210x176 BGRA DDS)
    evt_dir = mod_dir / "gfx" / "event_pictures"
    dds_count = 0
    for src_name, dst_name in EVENT_DDS_SPECS:
        styled = _style_newsreel_frame(ASSETS_SRC / src_name, 210, 176)
        write_bgra_dds(evt_dir / dst_name, styled, 210, 176)
        dds_count += 1

    # 3. Decision Category Pictures (114x101 BGRA DDS)
    dec_dir = mod_dir / "gfx" / "interface" / "decisions"
    for src_name, dst_name in DEC_CAT_DDS_SPECS:
        img = Image.open(ASSETS_SRC / src_name).convert("RGBA")
        fitted = ImageOps.fit(img, (114, 101), method=Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(fitted)
        d.rectangle((0, 0, 113, 100), outline=(42, 36, 28, 255), width=2)
        write_bgra_dds(dec_dir / dst_name, fitted, 114, 101)
        dds_count += 1

    # 4. 5 German Polycracy Medallions (38x38 BGRA DDS)
    _render_faction_medallions(dec_dir)
    dds_count += len(FACTION_ICONS)

    # 5. Extra custom cosmetic flags for Burgundy, Far East Kyokuto, and Egypt Protectorate
    # (Clean custom flags derived heraldically without copying third-party mod packs)
    burg_img = Image.new("RGBA", (82, 52), (18, 18, 22, 255))
    bd = ImageDraw.Draw(burg_img)
    bd.rectangle((0, 18, 82, 34), fill=(116, 18, 28, 255))
    bd.rectangle((33, 0, 49, 52), fill=(116, 18, 28, 255))
    bd.polygon([(26, 26), (41, 11), (56, 26), (41, 41)], outline=(228, 200, 128, 255), width=2)

    kyokuto_img = Image.new("RGBA", (82, 52), (242, 238, 226, 255))
    kd = ImageDraw.Draw(kyokuto_img)
    kd.rectangle((0, 36, 82, 52), fill=(26, 62, 118, 255))
    kd.ellipse((29, 10, 53, 34), fill=(182, 26, 30, 255), outline=(218, 174, 62, 255), width=2)

    egypt_img = Image.new("RGBA", (82, 52), (14, 88, 44, 255))
    ed = ImageDraw.Draw(egypt_img)
    ed.rectangle((0, 0, 82, 52), outline=(188, 152, 68, 255), width=4)
    ed.ellipse((24, 13, 48, 39), fill=(242, 242, 242, 255))
    ed.ellipse((30, 16, 50, 36), fill=(14, 88, 44, 255))

    for subdir in ("", "medium", "small"):
        dst_fdir = mod_dir / "gfx" / "flags" / subdir if subdir else mod_dir / "gfx" / "flags"
        dst_fdir.mkdir(parents=True, exist_ok=True)

        for prefix, custom_img in (
            ("OCC_SS_ORDENSSTAAT_BURGUND", burg_img),
            ("FER_JAP_KYOKUTO", kyokuto_img),
            ("EGY_ITA_PROTECTORATE", egypt_img),
        ):
            for suf in ("", "_fascism", "_neutrality"):
                write_tga_flag(custom_img, dst_fdir / f"{prefix}{suf}.tga", subdir)

    # 6. Sprite registry (.gfx) — NO UTF-8 BOM
    sprite_lines = ["spriteTypes = {"]
    for _src, dst_name in EVENT_DDS_SPECS:
        stem = dst_name[:-4]
        sprite_lines.extend([
            "\tspriteType = {",
            f'\t\tname = "GFX_{stem}"',
            f'\t\ttexturefile = "gfx/event_pictures/{dst_name}"',
            "\t}",
        ])
    for _src, dst_name in DEC_CAT_DDS_SPECS:
        stem = dst_name[:-4]
        sprite_lines.extend([
            "\tspriteType = {",
            f'\t\tname = "GFX_{stem}"',
            f'\t\ttexturefile = "gfx/interface/decisions/{dst_name}"',
            "\t}",
        ])
    for dst_name in FACTION_ICONS:
        stem = dst_name[:-4]
        sprite_lines.extend([
            "\tspriteType = {",
            f'\t\tname = "GFX_{stem}"',
            f'\t\ttexturefile = "gfx/interface/decisions/{dst_name}"',
            "\t}",
        ])
    sprite_lines.append("}")

    gfx_out = mod_dir / "interface" / "zz_axis_overhaul_gfx.gfx"
    gfx_out.parent.mkdir(parents=True, exist_ok=True)
    gfx_out.write_text("\n".join(sprite_lines) + "\n", encoding="utf-8")

    return dds_count
