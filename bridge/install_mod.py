#!/usr/bin/env python3
"""Cross-platform Steam/Paradox HOI4 path discovery & launcher .mod installer."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

def resolve_mod_root() -> Path:
    """Resolve the mod root directory both from source and PyInstaller --onefile builds."""
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        if (exe_dir.parent / "descriptor.mod").exists():
            return exe_dir.parent
        if (exe_dir / "descriptor.mod").exists():
            return exe_dir
    return Path(__file__).resolve().parent.parent


MOD_ROOT = resolve_mod_root()


def _parse_libraryfolders_vdf(vdf_path: Path) -> list[Path]:
    libs: list[Path] = []
    if not vdf_path.exists():
        return libs
    try:
        txt = vdf_path.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r'"path"\s+"([^"]+)"', txt):
            raw = m.group(1).replace("\\\\", "\\")
            p = Path(raw)
            if p.exists() and p not in libs:
                libs.append(p)
    except Exception:
        pass
    return libs


def _candidate_steam_roots() -> list[Path]:
    roots: list[Path] = []

    def _add(p: Path) -> None:
        if p.exists() and p not in roots:
            roots.append(p)

    if sys.platform.startswith("win"):
        try:
            import winreg  # type: ignore[import-not-found]

            for subkey in (r"SOFTWARE\WOW6432Node\Valve\Steam", r"SOFTWARE\Valve\Steam"):
                try:
                    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, subkey) as k:
                        val, _ = winreg.QueryValueEx(k, "InstallPath")
                        _add(Path(val))
                except OSError:
                    pass
        except Exception:
            pass
        for env_k in ("PROGRAMFILES(X86)", "PROGRAMFILES"):
            base = os.environ.get(env_k)
            if base:
                _add(Path(base) / "Steam")
        for drv in "CDEFGHIJKLMNOPQRSTUVWXYZ":
            _add(Path(f"{drv}:/SteamLibrary"))
            _add(Path(f"{drv}:/Program Files (x86)/Steam"))
    elif sys.platform == "darwin":
        _add(Path.home() / "Library" / "Application Support" / "Steam")
    else:
        _add(Path.home() / ".local" / "share" / "Steam")
        _add(Path.home() / ".steam" / "steam")
        _add(Path.home() / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam")

    expanded = list(roots)
    for r in roots:
        for extra in _parse_libraryfolders_vdf(r / "steamapps" / "libraryfolders.vdf"):
            if extra not in expanded:
                expanded.append(extra)
    return expanded


def discover_game_dir() -> Path | None:
    """Locate Vanilla Hearts of Iron IV installation, or None if absent (e.g. CI)."""
    if os.environ.get("HOI4_CI_NO_GAME") == "1":
        return None
    env_dir = os.environ.get("HOI4_GAME_DIR", "").strip()
    if env_dir:
        p = Path(env_dir)
        if (p / "history" / "states").exists():
            return p

    for lib in _candidate_steam_roots():
        cand = lib / "steamapps" / "common" / "Hearts of Iron IV"
        if (cand / "history" / "states").exists():
            return cand
    return None


def discover_docs_dirs() -> list[Path]:
    """Locate Paradox HOI4 user documents folders ordered by most recent game activity."""
    if os.environ.get("HOI4_CI_NO_GAME") == "1":
        return []
    found: list[Path] = []

    def _add(p: Path) -> None:
        if p.exists() and p not in found:
            found.append(p)

    env_docs = os.environ.get("HOI4_DOCS_DIR", "").strip()
    if env_docs:
        _add(Path(env_docs))

    if sys.platform.startswith("win"):
        home = Path.home()
        for p in (
            home / "Documents" / "Paradox Interactive" / "Hearts of Iron IV",
            home / "OneDrive" / "Documents" / "Paradox Interactive" / "Hearts of Iron IV",
        ):
            _add(p)
    elif sys.platform == "darwin":
        _add(Path.home() / "Documents" / "Paradox Interactive" / "Hearts of Iron IV")
    else:
        for lib in _candidate_steam_roots():
            pfx_users = lib / "steamapps" / "compatdata" / "394360" / "pfx" / "drive_c" / "users"
            if pfx_users.exists():
                for udir in pfx_users.iterdir():
                    if udir.is_dir():
                        _add(udir / "Documents" / "Paradox Interactive" / "Hearts of Iron IV")
        _add(Path.home() / ".local" / "share" / "Paradox Interactive" / "Hearts of Iron IV")

    def _activity_score(p: Path) -> float:
        mtimes = [0.0]
        for sub in ("logs/game.log", "settings.txt"):
            fp = p / sub
            if fp.exists():
                mtimes.append(fp.stat().st_mtime)
        return max(mtimes)

    found.sort(key=_activity_score, reverse=True)
    return found


def install_mod_descriptor(docs_dir: Path | None = None, repo_root: Path = MOD_ROOT) -> Path:
    """Create or update <HOI4_DOCS>/mod/eu_ai_diplomacy.mod pointing cleanly to repo_root."""
    if docs_dir is None:
        cands = discover_docs_dirs()
        docs_dir = cands[0] if cands else (Path.home() / "Documents" / "Paradox Interactive" / "Hearts of Iron IV")

    mod_folder = docs_dir / "mod"
    mod_folder.mkdir(parents=True, exist_ok=True)
    base_desc = (repo_root / "descriptor.mod").read_text(encoding="utf-8")

    try:
        rel = repo_root.resolve().relative_to(mod_folder.resolve())
        path_line = f'path="mod/{rel.as_posix()}"\n'
        target_file = mod_folder / f"{rel.parts[0]}.mod"
    except ValueError:
        resolved = repo_root.resolve()
        if "drive_c" in docs_dir.parts and not sys.platform.startswith("win"):
            path_line = f'path="Z:{resolved.as_posix()}"\n'
        else:
            path_line = f'path="{resolved.as_posix()}"\n'
        target_file = mod_folder / "concert_of_powers.mod"

    target_file.write_text(base_desc + path_line, encoding="utf-8")
    return target_file


if __name__ == "__main__":
    dst = install_mod_descriptor()
    print(f"MOD_DESCRIPTOR_INSTALLED -> {dst}")
