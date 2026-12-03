#!/usr/bin/env python3
"""Konzert der Mächte (Concert of Powers) v3.3.1 — Cross-Platform In-Game AI Diplomacy Bridge (Win/Linux/macOS)."""

from __future__ import annotations

import atexit
import html
import json
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import requests
from PIL import Image, ImageDraw

from install_mod import discover_docs_dirs, discover_game_dir, install_mod_descriptor, resolve_mod_root

MOD_DIR = resolve_mod_root()
CONFIG_DIR = Path.home() / ".config" / "concert_of_powers" if not sys.platform.startswith("win") else (
    Path(os.environ.get("APPDATA", Path.home())) / "concert_of_powers"
)
CONFIG_FILE = CONFIG_DIR / "settings.json"
GROUPS_FILE = CONFIG_DIR / "groups.json"
LOCK_FILE = Path(tempfile.gettempdir()) / "hoi4_concert_of_powers.lock"
IPC_CMD_FILE = Path(tempfile.gettempdir()) / "hoi4_concert_of_powers.cmd"

PROVIDERS = [
    "OpenRouter",
    "Google Gemini",
    "Groq",
    "OpenAI",
    "Anthropic Claude",
    "Custom OpenAI-Compatible (Local Server / Groq / DeepSeek)",
    "Local Ollama (127.0.0.1:11434)",
]

DEFAULT_MODELS = {
    "OpenRouter": "nvidia/nemotron-3-ultra-550b-a55b:free",
    "Google Gemini": "gemini-2.5-flash",
    "Groq": "llama-3.3-70b-versatile",
    "OpenAI": "gpt-4o-mini",
    "Anthropic Claude": "claude-3-5-haiku-latest",
    "Custom OpenAI-Compatible (Local Server / Groq / DeepSeek)": "gpt-4o-mini",
    "Local Ollama (127.0.0.1:11434)": "qwen2.5:7b-instruct",
}

PROVIDER_MODEL_PRESETS: dict[str, list[str]] = {
    "OpenRouter": [
        "nvidia/nemotron-3-ultra-550b-a55b:free",
        "google/gemma-4-31b-it:free",
        "google/gemma-4-26b-a4b-it:free",
        "nvidia/nemotron-3.5-lightning:free",
        "openrouter/free",
    ],
    "Google Gemini": ["gemini-2.5-flash", "gemini-2.5-pro"],
    "Groq": ["llama-3.3-70b-versatile", "qwen/qwen3-32b"],
    "OpenAI": ["gpt-4o-mini", "gpt-4o"],
    "Anthropic Claude": ["claude-3-5-haiku-latest", "claude-3-7-sonnet-latest"],
    "Custom OpenAI-Compatible (Local Server / Groq / DeepSeek)": [
        "gpt-4o-mini",
        "llama-3.3-70b-versatile",
        "deepseek-chat",
    ],
    "Local Ollama (127.0.0.1:11434)": ["qwen2.5:7b-instruct", "llama3.1:8b"],
}

OPENROUTER_FREE_FALLBACKS = [
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
    "openrouter/free",
]

DEFAULT_URLS = {
    "OpenRouter": "https://openrouter.ai/api/v1/chat/completions",
    "Groq": "https://api.groq.com/openai/v1/chat/completions",
    "OpenAI": "https://api.openai.com/api/v1/chat/completions",
    "Custom OpenAI-Compatible (Local Server / Groq / DeepSeek)": "http://127.0.0.1:8080/v1/chat/completions",
    "Local Ollama (127.0.0.1:11434)": "http://127.0.0.1:11434/api/chat",
}

FREE_KEY_URLS = {
    "OpenRouter": "https://openrouter.ai/keys",
    "Google Gemini": "https://aistudio.google.com/apikey",
    "Groq": "https://console.groq.com/keys",
    "OpenAI": "https://platform.openai.com/api-keys",
    "Anthropic Claude": "https://console.anthropic.com/settings/keys",
}

PROACTIVE_FREQS = {
    "Häufig (alle 2 Wochen)": 2,
    "Normal (alle 4 Wochen)": 4,
    "Selten (alle 8 Wochen)": 8,
    "Aus (nur manuell)": 0,
}

HOTKEY_MODES = [
    "Auto (Windows: Tilde/^ | Proton/Linux: Alt+Shift+C)",
    "Alt+Shift+C (Proton DE)",
    "Standard Konsolentaste (Tilde / ^)",
]

FALLBACK_RULING_1936 = {
    "GER": "fascism",
    "ITA": "fascism",
    "SOV": "communism",
    "MON": "communism",
    "TAN": "communism",
    "PRC": "communism",
    "ENG": "democratic",
    "FRA": "democratic",
    "USA": "democratic",
    "BEL": "democratic",
    "HOL": "democratic",
    "LUX": "democratic",
    "DEN": "democratic",
    "NOR": "democratic",
    "SWE": "democratic",
    "SWI": "democratic",
    "CZE": "democratic",
    "CAN": "democratic",
    "AST": "democratic",
    "NZL": "democratic",
    "SAF": "democratic",
    "SPR": "democratic",
    "ROM": "democratic",
}

FALLBACK_COUNTRIES_DE = {
    "GER": "Deutsches Reich",
    "ITA": "Regno d'Italia",
    "JAP": "Japanisches Reich",
    "SOV": "Sowjetunion",
    "ENG": "Vereinigtes Königreich",
    "FRA": "Frankreich",
    "USA": "Vereinigte Staaten",
    "YUG": "Jugoslawien",
    "POL": "Polen",
    "ROM": "Königreich Rumänien",
    "HUN": "Königreich Ungarn",
    "BUL": "Bulgarien",
    "FIN": "Finnland",
    "SPR": "Spanien",
    "GRE": "Griechenland",
    "TUR": "Türkei",
    "HOL": "Niederlande",
    "BEL": "Belgien",
    "SWI": "Schweiz",
    "CHI": "China",
    "MAN": "Mandschukuo",
    "MEX": "Mittelamerika",
    "BRA": "Südamerika",
    "POR": "Portugal",
    "DEN": "Dänemark",
    "NOR": "Norwegen",
    "SWE": "Schweden",
    "AUS": "Österreich",
    "CZE": "Tschechoslowakische Republik",
    "ALB": "Albanien",
    "LUX": "Luxemburg",
}

GOV_ID_MAP = {1: "fascism", 2: "democratic", 3: "communism", 4: "neutrality"}
IDEOLOGY_DE = {
    "fascism": "Faschismus / Nationalsozialismus",
    "democratic": "Demokratie",
    "communism": "Kommunismus",
    "neutrality": "Autoritär / Monarchistisch / Blockfrei",
}
PUPPET_AUTONOMY_LEVELS: dict[str, str] = {
    "autonomy_puppet": "Marionette",
    "autonomy_integrated_puppet": "Integrierte Marionette",
    "autonomy_satellite": "Satellitenstaat",
}
FALLBACK_LEADERS_1936: dict[str, str] = {
    "GER": "Adolf Hitler",
    "ITA": "Benito Mussolini",
    "JAP": "Kaiser Hirohito",
    "SOV": "Josef Stalin",
    "ENG": "Stanley Baldwin",
    "FRA": "Albert Sarraut",
    "USA": "Franklin D. Roosevelt",
    "POL": "Ignacy Mościcki",
    "YUG": "Prinzregent Paul",
    "HUN": "Miklós Horthy",
    "ROM": "König Carol II.",
    "BUL": "Zar Boris III.",
    "FIN": "Pehr Evind Svinhufvud",
    "SPR": "Manuel Azaña",
    "GRE": "Ioannis Metaxas",
    "TUR": "Mustafa Kemal Atatürk",
    "HOL": "Hendrikus Colijn",
    "BEL": "Paul van Zeeland",
    "SWI": "Albert Meyer",
    "CHI": "Chiang Kai-shek",
    "MAN": "Kaiser Puyi",
    "AUS": "Kurt Schuschnigg",
    "CZE": "Edvard Beneš",
    "ALB": "König Zogu I.",
    "DEN": "Thorvald Stauning",
    "NOR": "Johan Nygaardsvold",
    "SWE": "Per Albin Hansson",
    "POR": "António de Oliveira Salazar",
    "LUX": "Joseph Bech",
    "BRA": "Getúlio Vargas",
    "MEX": "Lázaro Cárdenas",
    "CAN": "Mackenzie King",
    "AST": "Joseph Lyons",
    "RAJ": "Lord Linlithgow",
}
STANCE_LABELS_DE = {
    "discussing": "Unterredung",
    "accepted": "Zustimmung",
    "counter_offer": "Gegenvorschlag",
    "rejected": "Ablehnung",
}

TAG_RE = re.compile(r"^[A-Z0-9]{3}$")

CLAUSEWITZ_QSS = """
QWidget {
    background-color: transparent;
    color: #e4e1d6;
    font-family: "Noto Sans", "Liberation Sans", "DejaVu Sans", sans-serif;
    font-size: 12px;
}
QLabel {
    background: transparent;
    color: #e4e1d6;
}
QLabel#HeaderTitle {
    color: #e8e5da;
    font-family: "Georgia", "Noto Serif", "Liberation Serif", serif;
    font-size: 17px;
    font-weight: bold;
    letter-spacing: 2.6px;
}
QLabel#SectionBanner {
    color: #e2dfd3;
    font-family: "Georgia", "Noto Serif", "Liberation Serif", serif;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 0.8px;
}
QLabel#PartnerHdr {
    color: #ede9dc;
    font-family: "Georgia", "Noto Serif", "Liberation Serif", serif;
    font-size: 13px;
    font-weight: bold;
}
QLabel#SubHint {
    color: #aeb3a8;
    font-size: 11px;
}
QFrame#SubStatusBar {
    background-color: #1a1e1c;
    border: 1px solid #3c423a;
}
QTabWidget::pane {
    border: 1px solid #444a42;
    background-color: #1c201e;
    top: -1px;
}
QTabBar::tab {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #292f2b, stop:1 #1d211f);
    color: #b4b8ae;
    border: 1px solid #3f453d;
    border-bottom: none;
    padding: 5px 8px;
    margin-right: 2px;
    font-family: "Georgia", "Noto Serif", "Liberation Serif", serif;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 0.4px;
}
QTabBar::tab:selected {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #394238, stop:1 #252b25);
    color: #f0ede2;
    border: 1px solid #757e6e;
    border-top: 2px solid #9fa992;
}
QTabBar::tab:hover:!selected {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #323934, stop:1 #222824);
    color: #ece9de;
}
QTextEdit, QLineEdit, QComboBox, QSpinBox {
    background-color: #131715;
    color: #e4e1d6;
    border: 1px solid #434941;
    border-top-color: #252924;
    border-left-color: #252924;
    border-radius: 0px;
    padding: 4px 6px;
    selection-background-color: #3a4654;
    selection-color: #f5f2e6;
}
QTextEdit#DealParchment {
    background-color: transparent;
    color: #e9e6da;
    border: none;
    padding: 4px;
}
QComboBox::drop-down {
    border-left: 1px solid #434941;
    width: 22px;
    background-color: #262c28;
}
QComboBox::down-arrow {
    width: 0px;
    height: 0px;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #d6bf86;
}
QComboBox QAbstractItemView {
    background-color: #171b19;
    color: #e4e1d6;
    border: 1px solid #596154;
    selection-background-color: #333e34;
}
QListWidget {
    background-color: #141816;
    color: #e4e1d6;
    border: 1px solid #3f453d;
    outline: none;
}
QListWidget::item {
    padding: 5px 6px;
    border-bottom: 1px solid #1e2320;
}
QListWidget::item:selected {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #303a30, stop:1 #222923);
    color: #f0ede2;
    border-left: 3px solid #96a187;
}
QListWidget::item:hover:!selected {
    background-color: #1e2420;
}
QScrollBar:vertical {
    background: #141816;
    width: 10px;
    border: 1px solid #353b33;
}
QScrollBar::handle:vertical {
    background: #3e453e;
    border: 1px solid #5b6357;
    min-height: 24px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #394137, stop:0.5 #293028, stop:1 #1f251e);
    color: #e6e3d8;
    border: 1px solid #596154;
    border-top-color: #778070;
    border-left-color: #677061;
    border-radius: 0px;
    padding: 5px 10px;
    font-weight: bold;
    outline: none;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #465043, stop:1 #323b30);
    border-color: #8e9884;
    color: #f4f1e6;
}
QPushButton:pressed {
    background-color: #1a1f1a;
    border-top-color: #363d33;
}
QPushButton:disabled {
    color: #676c63;
    border-color: #363b33;
    background: #1c201d;
}
QPushButton#CompactBtn {
    padding: 3px 8px;
    font-size: 11px;
}
QPushButton#PrimaryGoldBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #455638, stop:0.5 #324028, stop:1 #25301e);
    color: #f2efe4;
    border: 1px solid #778a64;
    border-top-color: #93a87d;
}
QPushButton#PrimaryGoldBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #536744, stop:1 #3c4d30);
    border-color: #a9bd93;
}
QPushButton#PrimaryGoldBtn:disabled {
    color: #6b7166;
    border-color: #3c4237;
    background: #20251f;
}
QPushButton#CloseIconBtn {
    background: transparent;
    border: 1px solid transparent;
    padding: 0px;
}
QPushButton#DebugToggleBtn {
    padding: 3px 8px;
    font-size: 11px;
}
QPushButton#DebugToggleBtn:checked {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #695424, stop:1 #443516);
    color: #fff0b8;
    border: 1px solid #c9a64c;
}
QSplitter::handle {
    background-color: #242a25;
    border: 1px solid #394038;
}
QSplitter::handle:hover {
    background-color: #495645;
    border-color: #8b977e;
}
QSplitter::handle:horizontal {
    width: 5px;
}
QSplitter::handle:vertical {
    height: 5px;
}
QToolTip {
    background-color: #161a18;
    color: #eae6d8;
    border: 1px solid #6e7765;
    padding: 6px 8px;
    font-size: 11px;
}
QPushButton#CloseIconBtn:hover {
    border: 1px solid #b59448;
    background: rgba(130, 42, 38, 90);
}
QCheckBox {
    spacing: 7px;
    background: transparent;
    color: #e2dac6;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border: 1px solid #6d7566;
    background-color: #131715;
}
QCheckBox::indicator:hover {
    border-color: #d6bf86;
}
QCheckBox::indicator:checked {
    background-color: #46694a;
    border: 1px solid #d6bf86;
}
"""


def ensure_wayland_hypr_env() -> None:
    """Populate Wayland/XWayland/Hyprland socket env vars and prefer xcb when HOI4 runs under XWayland."""
    if not sys.platform.startswith("linux"):
        return
    uid = os.getuid()
    runtime = Path(os.environ.setdefault("XDG_RUNTIME_DIR", f"/run/user/{uid}"))
    if runtime.exists():
        if not os.environ.get("WAYLAND_DISPLAY"):
            for sock in sorted(runtime.glob("wayland-*")):
                if not sock.name.endswith(".lock"):
                    os.environ["WAYLAND_DISPLAY"] = sock.name
                    break
        hypr_dir = runtime / "hypr"
        cur_sig = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")
        if hypr_dir.exists() and (not cur_sig or not (hypr_dir / cur_sig).exists()):
            sigs = [p for p in hypr_dir.iterdir() if p.is_dir()]
            if sigs:
                sigs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
                os.environ["HYPRLAND_INSTANCE_SIGNATURE"] = sigs[0].name
    if not os.environ.get("QT_QPA_PLATFORM") and os.environ.get("DISPLAY") and not _is_hyprland():
        # Force XCB on KDE/GNOME Wayland so overlay attaches to XWayland hoi4 via WM_TRANSIENT_FOR
        os.environ["QT_QPA_PLATFORM"] = "xcb"


def resolve_hoi4_paths(cfg: dict) -> tuple[Path | None, Path | None]:
    """Return (game_dir, docs_dir) using user config overrides first, then auto-discovery."""
    if os.environ.get("HOI4_CI_NO_GAME") == "1":
        return None, None
    g_raw = str(cfg.get("hoi4_game_dir", "")).strip()
    d_raw = str(cfg.get("hoi4_docs_dir", "")).strip()

    game_dir = Path(g_raw) if g_raw and (Path(g_raw) / "history" / "states").exists() else discover_game_dir()
    if d_raw and Path(d_raw).exists():
        docs_dir: Path | None = Path(d_raw)
    else:
        cands = discover_docs_dirs()
        docs_dir = cands[0] if cands else None
    return game_dir, docs_dir


def _read_hoi4_gui_scale(docs_dir: Path | None) -> float:
    """Read Vanilla HOI4 gui_scale from settings.txt (clamped 0.6..2.0, default 1.0)."""
    if docs_dir is None:
        return 1.0
    st_file = docs_dir / "settings.txt"
    if not st_file.exists():
        return 1.0
    try:
        txt = st_file.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"gui_scale\s*=\s*([0-9]+(?:\.[0-9]+)?)", txt)
        if m:
            return max(0.6, min(2.0, float(m.group(1))))
    except Exception:
        pass
    return 1.0


@dataclass
class StateInfo:
    sid: int
    name_de: str
    owner: str
    provinces: list[int]
    resources: dict[str, int] = field(default_factory=dict)


def _strip_later_bookmarks(txt: str) -> str:
    """Drop 1937/1938/1939 scenario override blocks so 1936 starting ruling_party is extracted cleanly."""
    out: list[str] = []
    i, n = 0, len(txt)
    while i < n:
        m = re.match(r"193[789]\.\d+\.\d+\s*=\s*\{", txt[i:])
        if m:
            depth = 1
            j = i + m.end()
            while j < n and depth > 0:
                if txt[j] == "{":
                    depth += 1
                elif txt[j] == "}":
                    depth -= 1
                j += 1
            i = j
        else:
            out.append(txt[i])
            i += 1
    return "".join(out)


class WorldDB:
    """In-memory index of HOI4 states + ruling-party German country names (CI-safe fallback when HOI4 absent)."""

    def __init__(self, game_dir: Path | None = None, mod_dir: Path = MOD_DIR) -> None:
        self.game_dir = game_dir
        self.mod_dir = mod_dir
        self.states: dict[int, StateInfo] = {}
        self.name_to_sid: dict[str, int] = {}
        self.ruling_ideology: dict[str, str] = {}
        self.leaders: dict[str, str] = dict(FALLBACK_LEADERS_1936)
        self.base_names_de: dict[str, str] = {}
        self.ideo_names_de: dict[tuple[str, str], str] = {}
        self.countries_de: dict[str, str] = {}
        self.name_to_tag: dict[str, str] = {}
        self._load()

    def set_country_leader(self, tag: str, leader_name: str) -> None:
        t = _tag_clean(tag, "")
        clean = str(leader_name or "").strip()
        if t and clean and not clean.startswith("[") and clean != "---":
            self.leaders[t] = clean

    def leader_name(self, tag: str) -> str:
        t = _tag_clean(tag, "GER")
        if t in self.leaders:
            return self.leaders[t]
        return f"Staatsoberhaupt von {self.countries_de.get(t, t)}"

    def leader_title(self, tag: str) -> str:
        t = _tag_clean(tag, "GER")
        ideo = self.ruling_ideology.get(t, "neutrality")
        if t == "GER" and ideo == "fascism":
            return "Führer und Reichskanzler"
        if t == "ITA" and ideo == "fascism":
            return "Il Duce"
        if t == "SOV" and ideo == "communism":
            return "Generalsekretär"
        if t == "JAP":
            return "Tennō / Premierminister"
        if t == "ENG":
            return "Premierminister"
        if t == "USA":
            return "Präsident"
        if t == "TUR":
            return "Staatspräsident"
        if t == "HUN" and ideo == "neutrality":
            return "Reichsverweser"
        if t == "BUL" and ideo == "neutrality":
            return "Zar"
        if t in ("ALB", "ROM", "YUG", "GRE", "ITA") and ideo == "neutrality":
            return "König"
        if ideo == "communism":
            return "Generalsekretär"
        if ideo == "democratic":
            return "Premierminister / Präsident"
        if ideo == "fascism":
            return "Staatsführer"
        return "Staatsoberhaupt"

    def leader_address(self, tag: str) -> str:
        t = _tag_clean(tag, "GER")
        name = self.leader_name(t)
        title = self.leader_title(t)
        low_n = name.lower()
        if any(tok in low_n for tok in ("könig", "king", "kaiser", "zar", "prinzregent", "führer", "duce", "präsident")):
            return name
        return f"{title} {name}"

    def leader_label(self, tag: str) -> str:
        t = _tag_clean(tag, "GER")
        cname = self.countries_de.get(t, t)
        if cname and cname != t:
            return f"{self.leader_name(t)} — {cname} ({t})"
        return f"{self.leader_name(t)} ({t})"

    def set_country_name(self, tag: str, name: str) -> bool:
        t = _tag_clean(tag, "")
        clean = str(name or "").strip()
        if not t or not clean or clean.startswith("[") or clean == "---":
            return False
        changed = self.countries_de.get(t) != clean
        self.countries_de[t] = clean
        self.name_to_tag[clean.lower()] = t
        return changed

    def _parse_yml_entries(self, path: Path, out: dict[str, str]) -> None:
        if not path.exists():
            return
        raw = path.read_text(encoding="utf-8-sig", errors="ignore")
        for line in raw.splitlines():
            m = re.match(r'^\s*([A-Za-z0-9_.\-]+):\d*\s+"([^"]*)"', line)
            if m:
                out[m.group(1)] = m.group(2).replace("\xa0", " ")

    def set_country_ideology(self, tag: str, ideology: str) -> bool:
        t = _tag_clean(tag, "")
        if not t or ideology not in ("fascism", "democratic", "communism", "neutrality"):
            return False
        prev = self.ruling_ideology.get(t)
        self.ruling_ideology[t] = ideology
        resolved = (
            self.ideo_names_de.get((t, ideology))
            or self.base_names_de.get(t)
            or FALLBACK_COUNTRIES_DE.get(t)
            or t
        )
        self.countries_de[t] = resolved
        self.name_to_tag.setdefault(resolved.lower(), t)
        return prev != ideology

    def _load(self) -> None:
        if self.game_dir is not None and (self.game_dir / "history" / "countries").exists():
            for cf in sorted((self.game_dir / "history" / "countries").glob("*.txt")):
                tag = cf.name[:3].upper()
                if not TAG_RE.match(tag):
                    continue
                clean = _strip_later_bookmarks(re.sub(r"#.*", "", cf.read_text(encoding="utf-8-sig", errors="ignore")))
                ms = re.findall(r"\bruling_party\s*=\s*(democratic|communism|fascism|neutrality)", clean)
                self.ruling_ideology[tag] = ms[-1] if ms else FALLBACK_RULING_1936.get(tag, "neutrality")
        for t, idv in FALLBACK_RULING_1936.items():
            self.ruling_ideology.setdefault(t, idv)

        loc_map: dict[str, str] = {}
        yml_dirs = []
        if self.game_dir is not None:
            yml_dirs.append(self.game_dir / "localisation" / "german")
        yml_dirs.extend([
            self.mod_dir / "localisation" / "german",
            self.mod_dir / "localisation" / "german" / "replace",
        ])
        for yml_dir in yml_dirs:
            if yml_dir.exists():
                for yml in sorted(yml_dir.glob("*.yml")):
                    self._parse_yml_entries(yml, loc_map)

        for key, val in loc_map.items():
            if re.match(r"^[A-Z0-9]{3}$", key):
                self.base_names_de[key] = val
                self.name_to_tag.setdefault(val.lower(), key)
            else:
                mi = re.match(r"^([A-Z0-9]{3})_(fascism|neutrality|democratic|communism)$", key)
                if mi:
                    tag, ideo = mi.group(1), mi.group(2)
                    self.ideo_names_de[(tag, ideo)] = val
                    self.name_to_tag.setdefault(val.lower(), tag)

        all_known_tags = (
            set(self.ruling_ideology.keys())
            | set(self.base_names_de.keys())
            | {t for t, _ in self.ideo_names_de.keys()}
            | set(FALLBACK_COUNTRIES_DE.keys())
        )
        for tag in sorted(all_known_tags):
            if TAG_RE.match(tag):
                ideo = self.ruling_ideology.get(tag, FALLBACK_RULING_1936.get(tag, "neutrality"))
                self.ruling_ideology[tag] = ideo
                nm = self.ideo_names_de.get((tag, ideo)) or self.base_names_de.get(tag) or FALLBACK_COUNTRIES_DE.get(tag) or tag
                self.countries_de[tag] = nm
                self.name_to_tag.setdefault(nm.lower(), tag)

        state_files: dict[int, Path] = {}
        state_bases = []
        if self.game_dir is not None:
            state_bases.append(self.game_dir / "history" / "states")
        state_bases.append(self.mod_dir / "history" / "states")

        for base in state_bases:
            if not base.exists():
                continue
            for sf in base.glob("*.txt"):
                txt = sf.read_text(encoding="utf-8-sig", errors="ignore")
                nocom = re.sub(r"#.*", "", txt)
                idm = re.search(r"\bid\s*=\s*(\d+)", nocom)
                if idm:
                    state_files[int(idm.group(1))] = sf

        for sid, sf in sorted(state_files.items()):
            txt = sf.read_text(encoding="utf-8-sig", errors="ignore")
            nocom = re.sub(r"#.*", "", txt)
            pre = re.split(r"\b193[6789]\.\d+\.\d+\s*=", nocom)[0]
            owners = re.findall(r"\bowner\s*=\s*([A-Z0-9]{3})", pre)
            owner = owners[-1] if owners else "---"
            pm = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", nocom)
            provs = [int(x) for x in pm.group(1).split()] if pm else []
            res: dict[str, int] = {}
            rm = re.search(r"\bresources\s*=\s*\{([^}]*)\}", nocom)
            if rm:
                for rk, rv in re.findall(r"([a-z_]+)\s*=\s*([0-9.]+)", rm.group(1)):
                    res[rk] = int(float(rv))
            sname = loc_map.get(f"STATE_{sid}", sf.stem.split("-", 1)[-1].strip())
            info = StateInfo(sid=sid, name_de=sname, owner=owner, provinces=provs, resources=res)
            self.states[sid] = info
            self.name_to_sid[sname.lower()] = sid

    def country_label(self, tag: str) -> str:
        t = tag.upper()
        name = self.countries_de.get(t, t)
        return f"{name} ({t})" if name != t else t

    def state_label(self, sid: int) -> str:
        st = self.states.get(sid)
        return f"{st.name_de} (#{sid})" if st else f"STATE_{sid}"

    def search_states(self, query: str, owner_filter: str | None = None, limit: int = 20) -> list[StateInfo]:
        q = query.strip().lower()
        res: list[StateInfo] = []
        for st in self.states.values():
            if owner_filter and st.owner != owner_filter:
                continue
            if not q or q in st.name_de.lower() or q == str(st.sid):
                res.append(st)
                if len(res) >= limit:
                    break
        return res


def find_flag_file(
    tag: str,
    game_dir: Path | None = None,
    mod_dir: Path = MOD_DIR,
    ideology: str | None = None,
) -> Path | None:
    """Locate the TGA flag matching the country's active ideology first, then neutral fallbacks."""
    t = tag.upper()
    candidates: list[str] = []
    if ideology in ("fascism", "democratic", "communism", "neutrality"):
        candidates.append(f"{t}_{ideology}.tga")
    candidates.append(f"{t}.tga")
    for fallback_id in ("neutrality", "democratic", "fascism", "communism"):
        fn = f"{t}_{fallback_id}.tga"
        if fn not in candidates:
            candidates.append(fn)

    bases = [mod_dir / "gfx" / "flags"]
    if game_dir is not None:
        bases.append(game_dir / "gfx" / "flags")
    for base in bases:
        if not base.exists():
            continue
        for fname in candidates:
            p = base / fname
            if p.exists():
                return p
    return None


def load_settings() -> dict:
    defaults = {
        "provider": PROVIDERS[0],
        "api_key": "",
        "model": DEFAULT_MODELS["OpenRouter"],
        "custom_url": DEFAULT_URLS["OpenRouter"],
        "strict_free_only": True,
        "proactive_freq": "Normal (alle 4 Wochen)",
        "show_toast": True,
        "debug_yesman": False,
        "console_hotkey": HOTKEY_MODES[0],
        "hoi4_game_dir": "",
        "hoi4_docs_dir": "",
    }
    if CONFIG_FILE.exists():
        try:
            defaults.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
        except Exception:
            pass
    if defaults.get("provider") not in PROVIDERS:
        defaults["provider"] = PROVIDERS[0]
    return defaults


def save_settings(cfg: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        os.chmod(CONFIG_FILE, 0o600)
    except OSError:
        pass


def default_groups() -> list[dict]:
    return [
        {"id": "axis_council", "name": "Achsenrat", "members": ["ITA", "JAP", "ROM", "HUN"], "history": [], "treaty": None},
        {"id": "four_powers", "name": "Viermächte-Konferenz", "members": ["ENG", "FRA", "ITA"], "history": [], "treaty": None},
    ]


def load_groups() -> list[dict]:
    if GROUPS_FILE.exists():
        try:
            raw = json.loads(GROUPS_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, list) and raw:
                out: list[dict] = []
                for g in raw:
                    if isinstance(g, dict) and g.get("name") and isinstance(g.get("members"), list):
                        members = [_tag_clean(t, "") for t in g["members"] if _tag_clean(t, "")][:8]
                        if members:
                            out.append({
                                "id": str(g.get("id") or uuid.uuid4().hex[:8]),
                                "name": str(g["name"]).strip()[:60],
                                "members": members,
                                "history": list(g.get("history") or [])[-80:],
                                "treaty": g.get("treaty"),
                            })
                if out:
                    return out
        except Exception:
            pass
    return default_groups()


def save_groups(groups: list[dict]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    serializable = [
        {
            "id": str(g.get("id") or uuid.uuid4().hex[:8]),
            "name": str(g.get("name", "Gruppe"))[:60],
            "members": list(g.get("members", []))[:8],
            "history": list(g.get("history", []))[-80:],
            "treaty": g.get("treaty"),
        }
        for g in groups
    ]
    GROUPS_FILE.write_text(json.dumps(serializable, indent=2, ensure_ascii=False), encoding="utf-8")


def _extract_json_obj(text: str) -> dict:
    clean = re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL | re.IGNORECASE).strip()
    clean = re.sub(r"^```(?:json)?\s*|\s*```$", "", clean, flags=re.IGNORECASE | re.MULTILINE).strip()
    dec = json.JSONDecoder()
    for i, ch in enumerate(clean):
        if ch == "{":
            try:
                obj, _end = dec.raw_decode(clean[i:])
                if isinstance(obj, dict):
                    return obj
            except Exception:
                # Try closing truncated JSON object from free models
                frag = clean[i:]
                for extra in ("}", "}}", '"}', '"}}'):
                    try:
                        obj, _end = dec.raw_decode(frag + extra)
                        if isinstance(obj, dict):
                            return obj
                    except Exception:
                        pass
                continue
    raise ValueError("LLM antwortete nicht im JSON-Format")


_OPENROUTER_DAILY_LIMIT_UNTIL: float = 0.0


def _fmt_ai_err(exc: Exception) -> str:
    msg = str(exc).strip()
    suffix = "" if "KI-SETUP" in msg else " Bitte API-Schlüssel und Modell im Tab 'KI-SETUP' prüfen."
    return f"[KI-API Fehler: {msg}]{suffix}"


def _sync_system_ollama_models() -> None:
    if not sys.platform.startswith("linux"):
        return
    sys_dir = Path("/var/lib/ollama")
    usr_models = Path.home() / ".ollama" / "models"
    if not ((sys_dir / "manifests").is_dir() and (sys_dir / "blobs").is_dir()):
        return
    try:
        (usr_models / "blobs").mkdir(parents=True, exist_ok=True)
        for p in (sys_dir / "blobs").iterdir():
            dst = usr_models / "blobs" / p.name
            if not dst.exists():
                try:
                    dst.symlink_to(p)
                except OSError:
                    pass
        sys_man = sys_dir / "manifests"
        for p in sys_man.rglob("*"):
            if p.is_file():
                dst = usr_models / "manifests" / p.relative_to(sys_man)
                if dst.is_symlink():
                    try:
                        dst.unlink()
                    except OSError:
                        pass
                if not dst.exists():
                    try:
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(p, dst)
                    except OSError:
                        pass
    except OSError:
        pass


def _list_ollama_models(base_url: str = "http://127.0.0.1:11434", timeout: float = 1.2) -> list[str]:
    try:
        resp = requests.get(f"{base_url.rstrip('/')}/api/tags", timeout=timeout)
        if resp.status_code == 200:
            return [str(m.get("name")) for m in resp.json().get("models", []) if m.get("name")]
    except Exception:
        pass
    return []


def _pick_best_ollama_model(models: list[str]) -> str | None:
    if not models:
        return None

    def _score(name: str) -> int:
        low = name.lower()
        sc = 0
        if any(tok in low for tok in ("instruct", "mistral", "nemo", "qwen", "gemma", "llama", "deepseek", "phi", "command")):
            sc += 10
        if "/" in name:
            sc += 5
        if "rp-bot" in low:
            sc -= 20
        return sc

    return max(models, key=_score)


def _ensure_local_ollama_ready(auto_start: bool = True) -> list[str]:
    mods = _list_ollama_models(timeout=0.8)
    if mods:
        return mods
    _sync_system_ollama_models()
    mods = _list_ollama_models(timeout=0.8)
    if mods:
        return mods
    if not auto_start or not shutil.which("ollama"):
        return []
    env = dict(os.environ)
    env.setdefault("OLLAMA_FLASH_ATTENTION", "1")
    env.setdefault("OLLAMA_KV_CACHE_TYPE", "q8_0")
    try:
        subprocess.Popen(
            ["ollama", "serve"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except Exception:
        return []
    for _ in range(16):
        time.sleep(0.25)
        mods = _list_ollama_models(timeout=0.8)
        if mods:
            return mods
    return []


def _call_ollama_chat(chat_url: str, model_name: str, sys_prompt: str, user_prompt: str, json_mode: bool = True) -> str:
    payload: dict = {
        "model": model_name,
        "stream": False,
        "keep_alive": "20m",
        "options": {"temperature": 0.45, "num_ctx": 4096},
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    if json_mode:
        payload["format"] = "json"
    resp = requests.post(chat_url, json=payload, timeout=90)
    if not resp.ok:
        raise RuntimeError(f"Ollama HTTP {resp.status_code}: {_extract_api_error_msg(resp)}")
    return (resp.json().get("message", {}).get("content") or "").strip()


def _extract_api_error_msg(resp: requests.Response) -> str:
    try:
        err = resp.json().get("error")
        if isinstance(err, dict) and err.get("message"):
            return str(err["message"])
    except Exception:
        pass
    return (resp.text or resp.reason or f"HTTP {resp.status_code}")[:240]


def _call_llm_raw(sys_prompt: str, user_prompt: str, cfg: dict, json_mode: bool = True) -> str:
    """Unified provider call supporting OpenRouter ($0 strict-free lock), Gemini, Groq, OpenAI, Claude, and Ollama."""
    prov = cfg.get("provider", PROVIDERS[0])
    key = cfg.get("api_key", "").strip()
    model = cfg.get("model", "").strip() or DEFAULT_MODELS.get(prov, "gpt-4o-mini")
    strict_free = bool(cfg.get("strict_free_only", True))

    if prov not in ("Local Ollama (127.0.0.1:11434)", "Custom OpenAI-Compatible (Local Server / Groq / DeepSeek)") and not key:
        raise RuntimeError("Kein API-Schlüssel hinterlegt — bitte im Tab 'KI-SETUP' eintragen.")

    if prov == "OpenRouter":
        is_free_model = model.endswith(":free") or model == "openrouter/free"
        if strict_free and not is_free_model:
            raise RuntimeError(
                f"$0-Schutz aktiv: '{model}' ist kein kostenloses ':free'-Modell. "
                f"Bitte ':free' anhängen oder '{DEFAULT_MODELS['OpenRouter']}' wählen."
            )
        url = cfg.get("custom_url", "").strip() or DEFAULT_URLS["OpenRouter"]
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
            "HTTP-Referer": "https://github.com/NotRin7/concert-of-powers-hoi4",
            "X-Title": "Concert of Powers HOI4",
        }

        def _post_openrouter(use_model: str) -> requests.Response:
            pl: dict = {
                "model": use_model,
                "temperature": 0.45,
                "max_tokens": 1800,
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
            if strict_free or use_model.endswith(":free") or use_model == "openrouter/free":
                pl["provider"] = {"max_price": {"prompt": 0, "completion": 0}, "allow_fallbacks": True}
            low_m = use_model.lower()
            if "nemotron" in low_m or "reasoning" in low_m or "r1" in low_m:
                pl["reasoning"] = {"effort": "low"}
            return requests.post(url, headers=headers, json=pl, timeout=45)

        candidates = [model] + ([m for m in OPENROUTER_FREE_FALLBACKS if m != model] if (strict_free or is_free_model) else [])
        last_resp: requests.Response | None = None
        for idx, cand in enumerate(candidates):
            resp = _post_openrouter(cand)
            last_resp = resp
            if resp.status_code == 200:
                msg = resp.json()["choices"][0]["message"]
                return (msg.get("content") or "").strip() or (msg.get("reasoning") or "").strip()
            if "free-models-per-day" in resp.text:
                raise RuntimeError(
                    "OpenRouter Gratis-Tageslimit (50 Anfragen/Tag) für heute erreicht. "
                    "Tipp für starke KI ohne Wartezeit: Im Tab 'KI-SETUP' Anbieter 'Groq' (Llama-3.3-70B, gratis) "
                    "oder 'Google Gemini' (Gemini 2.5 Flash, gratis) wählen und auf 'Gratis-Key' klicken!"
                )
            if resp.status_code in (404, 429, 500, 502, 503, 504) and idx + 1 < len(candidates):
                time.sleep(0.5)
                continue
            raise RuntimeError(f"OpenRouter HTTP {resp.status_code}: {_extract_api_error_msg(resp)}")
        assert last_resp is not None
        raise RuntimeError(f"OpenRouter HTTP {last_resp.status_code}: {_extract_api_error_msg(last_resp)}")

    if prov in ("OpenAI", "Groq", "Custom OpenAI-Compatible (Local Server / Groq / DeepSeek)"):
        url = cfg.get("custom_url", "").strip() or DEFAULT_URLS[prov]
        headers = {"Content-Type": "application/json"}
        if key:
            headers["Authorization"] = f"Bearer {key}"
        payload: dict = {
            "model": model,
            "temperature": 0.45,
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=35)
        if not resp.ok:
            raise RuntimeError(f"{prov} HTTP {resp.status_code}: {_extract_api_error_msg(resp)}")
        return resp.json()["choices"][0]["message"]["content"]

    if prov == "Google Gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        gen_cfg: dict = {"temperature": 0.45}
        if json_mode:
            gen_cfg["responseMimeType"] = "application/json"
        resp = requests.post(
            url,
            json={"contents": [{"parts": [{"text": f"{sys_prompt}\n\n{user_prompt}"}]}], "generationConfig": gen_cfg},
            timeout=35,
        )
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]

    if prov == "Anthropic Claude":
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": model, "max_tokens": 1200, "system": sys_prompt, "messages": [{"role": "user", "content": user_prompt}]},
            timeout=35,
        )
        resp.raise_for_status()
        return resp.json()["content"][0]["text"]

    if prov == "Local Ollama (127.0.0.1:11434)":
        url = cfg.get("custom_url", "").strip() or DEFAULT_URLS[prov]
        omods = _ensure_local_ollama_ready(auto_start=True)
        if omods and model not in omods:
            model = _pick_best_ollama_model(omods) or model
        return _call_ollama_chat(url, model, sys_prompt, user_prompt, json_mode=json_mode)

    raise RuntimeError(f"Unbekannter KI-Anbieter: {prov}")


def test_api_connection(cfg: dict) -> tuple[bool, str]:
    """Quick connectivity check invoked from Settings tab."""
    prov = cfg.get("provider", PROVIDERS[0])
    try:
        out = _call_llm_raw('Antworte mit JSON: {"ok": true, "msg": "Bereit"}', "Verbindungstest", cfg, json_mode=True)
        return True, f"Verbunden mit {prov} ({cfg.get('model','')}) — {out.strip()[:90]}"
    except Exception as exc:
        return False, f"Verbindung fehlgeschlagen: {exc}"


# ==============================================================================
# 1. BILATERAL STATE TREATIES & HEAD-OF-STATE ROLEPLAY BRIEFING
# ==============================================================================


def build_roleplay_briefing(
    speaker_tag: str,
    listener_tag: str,
    world_ctx: dict,
    world_countries: dict[str, dict],
    db: WorldDB,
    extra_participants: list[str] | None = None,
) -> str:
    """Build strict Head-of-State-to-Head-of-State roleplay dossier grounded in ideology, economy & military."""
    s = _tag_clean(speaker_tag, "ITA")
    l = _tag_clean(listener_tag, "GER")
    s_ideo = db.ruling_ideology.get(s, "neutrality")
    l_ideo = db.ruling_ideology.get(l, "neutrality")
    s_stat = world_countries.get(s, {})
    l_stat = {
        "ic": world_ctx.get("ic", world_ctx.get("p_ic", 50)),
        "mil": world_ctx.get("mil", "?"),
        "civ": world_ctx.get("civ", "?"),
        "divs": world_ctx.get("divs", "?"),
        "war": world_ctx.get("war", 0),
        "surr": world_ctx.get("surr", 0.0),
    }

    s_ic = int(s_stat.get("ic", world_ctx.get("t_ic", 30)) or 30)
    s_mil = s_stat.get("mil", "?")
    s_civ = s_stat.get("civ", "?")
    s_divs = int(s_stat.get("divs", world_ctx.get("t_divs", 25)) or 25)
    s_op = int(s_stat.get("op", world_ctx.get("opinion", 0)) or 0)
    s_war = int(s_stat.get("war", world_ctx.get("war", 0)) or 0)
    s_surr = float(s_stat.get("surr", 0.0) or 0.0)
    s_major = int(s_stat.get("major", 0) or 0)

    l_ic = int(l_stat["ic"] or 50)
    l_divs = int(l_stat["divs"]) if str(l_stat["divs"]).isdigit() else l_ic

    ic_ratio = l_ic / max(1, s_ic)
    div_ratio = l_divs / max(1, s_divs)
    if s_war:
        if s_surr >= 0.40:
            power_posture = (
                f"IM KRIEG SCHWER BEDRÄNGT (Kapitulationsdruck {s_surr:.0%}) — bereit zu einem realistischen Verhandlungsfrieden "
                "(white_peace: true) auch mit schmerzhaften Gebietsabtretungen (take_states), Ansprüchen (claim_states) oder Reparationen, "
                "um den vollständigen Zusammenbruch abzuwenden."
            )
        elif s_surr >= 0.15 or (ic_ratio >= 1.8 and div_ratio >= 1.5):
            power_posture = (
                f"IM KRIEG IM NACHTEIL (Kapitulationsdruck {s_surr:.0%}) — offen für einen realistischen Friedensvertrag "
                "(white_peace: true) gegen begrenzte Grenzabtretungen (1-3 umstrittene/besetzte Staaten), Claims (claim_states) "
                "oder Wirtschaftsausgleich (take_civs), lehnt aber komplette Zerschlagung ohne Kampf ab."
            )
        elif s_surr < 0.15 and ic_ratio <= 0.8 and div_ratio <= 0.85:
            power_posture = (
                f"IM KRIEG MILITÄRISCH ÜBERLEGEN (Kapitulationsdruck {s_surr:.0%}) — lehnt einseitige Gebietsforderungen ab; "
                "akzeptiert Frieden (white_peace: true) nur als Status-quo-Weißer-Frieden oder gegen eigene Gebiets-/Wirtschaftsgewinne."
            )
        else:
            power_posture = (
                f"IM KRIEG AUSGEGLICHEN (Kapitulationsdruck {s_surr:.0%}) — zu einem realistischen Verhandlungsfrieden (white_peace: true) "
                "bereit, wenn gegenseitige Zugeständnisse, Claims oder ein fairer Ausgleich geboten werden."
            )
    elif s_surr > 0.45:
        power_posture = "Akut kriegsbedrängt / nahe an der Kapitulation — verhandlungsbereit auch bei harten Forderungen."
    elif ic_ratio >= 3.0 and div_ratio >= 2.5 and not s_major:
        power_posture = (
            "Wirtschaftlich und militärisch deutlich unterlegen — spricht respektvoll/vorsichtig; "
            "kann durch massiven Druck, Schutzversprechen oder Entgegenkommen zu Bündnis, Vasallentum (Marionette) "
            "oder bei historischer/politischer Zwangslage sogar zur Annexion gedrängt werden."
        )
    elif ic_ratio <= 0.55 and div_ratio <= 0.65:
        power_posture = "Wirtschaftlich und militärisch klar überlegen — tritt selbstbewusst bis fordernd auf."
    else:
        power_posture = "Ebenbürtige Macht auf Augenhöhe — wahrt Souveränität und verlangt faire Gegenleistungen."

    if s_ideo == l_ideo:
        ideo_rel = f"Ideologische Verwandtschaft ({IDEOLOGY_DE.get(s_ideo, s_ideo)})."
    elif {s_ideo, l_ideo} == {"fascism", "communism"} or {s_ideo, l_ideo} == {"democratic", "fascism"}:
        ideo_rel = f"Tiefer ideologischer Gegensatz ({IDEOLOGY_DE.get(s_ideo, s_ideo)} vs. {IDEOLOGY_DE.get(l_ideo, l_ideo)}) — kühler, misstrauischer Ton."
    else:
        ideo_rel = f"Unterschiedliche Regierungsformen ({IDEOLOGY_DE.get(s_ideo, s_ideo)} vs. {IDEOLOGY_DE.get(l_ideo, l_ideo)}) — pragmatische Realpolitik."

    lines = [
        f"ROLEPLAY-DOSSIER (STAND {world_ctx.get('date', '1936.01.01')}, WELTSPANNUNG {float(world_ctx.get('threat', 0.0) or 0.0):.0%}):",
        f"- DEINE ROLLE (SPRECHER): {db.leader_address(s)} (Titel/Amt: {db.leader_title(s)}, Name: {db.leader_name(s)}) von {db.country_label(s)}.",
        f"  • Aktuelle Ideologie: {IDEOLOGY_DE.get(s_ideo, s_ideo)} | Großmacht={bool(s_major)} | Im_Krieg={bool(s_war)} | Kapitulationsdruck={s_surr:.0%}",
        f"  • Wirtschaft & Militär: {s_ic} Fabriken (Mil={s_mil}, Ziv={s_civ}) | {s_divs} Divisionen | Beziehung zum Partner={s_op:+d}",
        f"- DEIN GESPRÄCHSPARTNER: {db.leader_address(l)} (Titel/Amt: {db.leader_title(l)}, Name: {db.leader_name(l)}) von {db.country_label(l)}.",
        f"  • Aktuelle Ideologie: {IDEOLOGY_DE.get(l_ideo, l_ideo)} | Fabriken={l_ic} (Mil={l_stat['mil']}, Ziv={l_stat['civ']}) | Divisionen={l_stat['divs']} | Im_Krieg={bool(l_stat['war'])}",
        f"- KRÄFTEVERHÄLTNIS & HALTUNG: {power_posture}",
        f"- IDEOLOGISCHE DYNAMIK: {ideo_rel}",
    ]
    if extra_participants:
        lines.append("- WEITERE ANWESENDE STAATSOBERHÄUPTER AM KONFERENZTISCH:")
        for tg in extra_participants:
            if tg in (s, l):
                continue
            st_x = world_countries.get(tg, {})
            id_x = db.ruling_ideology.get(tg, "neutrality")
            lines.append(
                f"  • {db.leader_address(tg)} ({db.country_label(tg)}): "
                f"{IDEOLOGY_DE.get(id_x, id_x)}, {st_x.get('ic', '?')} Fabriken, {st_x.get('divs', '?')} Divs, Meinung={st_x.get('op', 0):+d}"
            )
    lines.extend([
        "STRIKTE VERHALTENSREGELN:",
        f"1. Sprich IMMER in der Ich-Form direkt als {db.leader_address(s)} und rede dein Gegenüber ausdrücklich mit seinem Titel/Amt und Namen an (z. B. '{db.leader_address(l)}').",
        "2. Bleib zu 100 % im historischen Rollenspiel der Epoche. Verwende NIEMALS Meta-Begriffe wie 'HOI4', 'KI', 'Spieler', 'Punkte', 'Bilanz' oder 'EU4'.",
        "3. Stimme Tonfall, Stolz, Drohungen und Zugeständnisse exakt auf Ideologie, Wirtschaftsmacht, Militärstärke und historische Lage ab.",
    ])
    return "\n".join(lines)


def _tag_clean(v: object, default: str) -> str:
    s = str(v or default).strip().upper()
    return s if TAG_RE.match(s) else default


def _clamp_int(v: object, lo: int, hi: int) -> int:
    try:
        return max(lo, min(hi, int(float(v))))  # type: ignore[arg-type]
    except Exception:
        return 0


def _clamp_float(v: object, lo: float, hi: float) -> float:
    try:
        return max(lo, min(hi, float(v)))  # type: ignore[arg-type]
    except Exception:
        return 0.0


def sanitize_deal(raw: dict, db: WorldDB, player: str, partner: str) -> dict:
    """Strictly validate and bound every bilateral treaty field."""

    def _states(v: object) -> list[int]:
        out: list[int] = []
        if isinstance(v, list):
            for x in v[:25]:
                try:
                    sid = int(x)
                    if sid in db.states and sid not in out:
                        out.append(sid)
                except Exception:
                    pass
        return out

    p = _tag_clean(raw.get("player"), player)
    q = _tag_clean(raw.get("partner"), partner)
    raw_pup_lvl = str(raw.get("puppet_level") or "autonomy_puppet").strip()
    pup_lvl = raw_pup_lvl if raw_pup_lvl in PUPPET_AUTONOMY_LEVELS else "autonomy_puppet"
    return {
        "player": p,
        "partner": q,
        "give_states": _states(raw.get("give_states")),
        "take_states": _states(raw.get("take_states")),
        "claim_states": _states(raw.get("claim_states")),
        "give_civs": _clamp_int(raw.get("give_civs"), 0, 25),
        "take_civs": _clamp_int(raw.get("take_civs"), 0, 25),
        "give_res_states": _states(raw.get("give_res_states")),
        "take_res_states": _states(raw.get("take_res_states")),
        "give_infantry": _clamp_int(raw.get("give_infantry"), 0, 50000),
        "give_support": _clamp_int(raw.get("give_support"), 0, 10000),
        "give_artillery": _clamp_int(raw.get("give_artillery"), 0, 5000),
        "give_fuel": _clamp_int(raw.get("give_fuel"), 0, 200000),
        "give_pp": _clamp_int(raw.get("give_pp"), 0, 500),
        "take_pp": _clamp_int(raw.get("take_pp"), 0, 500),
        "non_aggression_pact": bool(raw.get("non_aggression_pact", False)),
        "military_access": bool(raw.get("military_access", False)),
        "alliance": bool(raw.get("alliance", False)),
        "join_war": bool(raw.get("join_war", False)),
        "white_peace": bool(raw.get("white_peace", False)),
        "guarantee": bool(raw.get("guarantee", False)),
        "embargo": bool(raw.get("embargo", False)),
        "leave_faction": bool(raw.get("leave_faction", False)),
        "declare_war": bool(raw.get("declare_war", False)),
        "release_subject": bool(raw.get("release_subject", False)),
        "puppet": bool(raw.get("puppet", False)),
        "become_puppet": bool(raw.get("become_puppet", False)),
        "puppet_level": pup_lvl,
        "annex": bool(raw.get("annex", False)),
        "opinion_delta": _clamp_int(raw.get("opinion_delta"), -50, 100),
    }


def deal_has_clauses(deal: dict | None) -> bool:
    """Return True if a bilateral treaty dict contains at least one concrete territorial, industrial, or pact clause."""
    if not isinstance(deal, dict):
        return False
    return bool(
        deal.get("give_states")
        or deal.get("take_states")
        or deal.get("claim_states")
        or deal.get("give_res_states")
        or deal.get("take_res_states")
        or any(
            int(deal.get(k, 0) or 0) > 0
            for k in ("give_civs", "take_civs", "give_infantry", "give_support", "give_artillery", "give_fuel", "give_pp", "take_pp")
        )
        or any(
            bool(deal.get(k, False))
            for k in (
                "non_aggression_pact",
                "military_access",
                "alliance",
                "join_war",
                "white_peace",
                "guarantee",
                "embargo",
                "leave_faction",
                "declare_war",
                "release_subject",
                "puppet",
                "become_puppet",
                "annex",
            )
        )
    )


def compile_hoi4_effect(deal: dict, db: WorldDB) -> str:
    """Compile a validated bilateral treaty dict into a single brace-balanced eval_effect."""
    p = deal["player"]
    q = deal["partner"]
    if not (TAG_RE.match(p) and TAG_RE.match(q)) or p == q:
        raise ValueError(f"Ungültige Länder-Tags: player={p}, partner={q}")

    cmds: list[str] = ["set_global_flag = cop_live_bridge_connected"]

    if deal["white_peace"]:
        cmds.append(f"if = {{ limit = {{ {p} = {{ has_war_with = {q} }} }} {p} = {{ white_peace = {q} }} }}")

    for sid in deal["give_states"]:
        if sid not in db.states:
            raise ValueError(f"Ungültige Staats-ID {sid}")
        cmds.append(
            f"{sid} = {{ if = {{ limit = {{ OR = {{ is_owned_by = {p} owner = {{ is_subject_of = {p} }} }} }} "
            f"transfer_state_to = {q} set_compliance = 80 set_resistance = 0 }} }}"
        )

    for sid in deal["take_states"]:
        if sid not in db.states:
            raise ValueError(f"Ungültige Staats-ID {sid}")
        cmds.append(
            f"{sid} = {{ if = {{ limit = {{ OR = {{ is_owned_by = {q} owner = {{ is_subject_of = {q} }} }} }} "
            f"transfer_state_to = {p} set_compliance = 75 set_resistance = 0 }} }}"
        )

    for sid in deal.get("claim_states", []):
        if sid not in db.states:
            raise ValueError(f"Ungültige Staats-ID {sid}")
        cmds.append(f"{sid} = {{ add_claim_by = {p} }}")

    if deal["give_civs"] > 0:
        n = deal["give_civs"]
        cmds.append(
            f"{p} = {{ add_to_variable = {{ eu_leased_out_civs = {n} }} "
            f"if = {{ limit = {{ NOT = {{ has_dynamic_modifier = {{ modifier = eu_civ_lease_payment_dm }} }} }} "
            f"add_dynamic_modifier = {{ modifier = eu_civ_lease_payment_dm }} }} "
            f"country_event = {{ id = eu_diplo_events.2 days = 365 }} }}"
        )
        cmds.append(
            f"{q} = {{ add_offsite_building = {{ type = industrial_complex level = {n} }} "
            f"add_to_variable = {{ eu_leased_in_civs = {n} }} "
            f"country_event = {{ id = eu_diplo_events.5 days = 365 }} }}"
        )

    if deal["take_civs"] > 0:
        n = deal["take_civs"]
        cmds.append(
            f"{q} = {{ add_to_variable = {{ eu_leased_out_civs = {n} }} "
            f"if = {{ limit = {{ NOT = {{ has_dynamic_modifier = {{ modifier = eu_civ_lease_payment_dm }} }} }} "
            f"add_dynamic_modifier = {{ modifier = eu_civ_lease_payment_dm }} }} "
            f"country_event = {{ id = eu_diplo_events.2 days = 365 }} }}"
        )
        cmds.append(
            f"{p} = {{ add_offsite_building = {{ type = industrial_complex level = {n} }} "
            f"add_to_variable = {{ eu_leased_in_civs = {n} }} "
            f"country_event = {{ id = eu_diplo_events.5 days = 365 }} }}"
        )

    for sid in deal["give_res_states"]:
        cmds.append(f"{p} = {{ give_resource_rights = {{ receiver = {q} state = {sid} }} }}")

    for sid in deal["take_res_states"]:
        cmds.append(f"{q} = {{ give_resource_rights = {{ receiver = {p} state = {sid} }} }}")

    for field_name, eq_type in (
        ("give_infantry", "infantry_equipment"),
        ("give_support", "support_equipment"),
        ("give_artillery", "artillery_equipment"),
    ):
        amt = deal[field_name]
        if amt > 0:
            cmds.append(f"{p} = {{ add_equipment_to_stockpile = {{ type = {eq_type} amount = -{amt} }} }}")
            cmds.append(f"{q} = {{ add_equipment_to_stockpile = {{ type = {eq_type} amount = {amt} producer = {p} }} }}")

    if deal["give_fuel"] > 0:
        f_amt = deal["give_fuel"]
        cmds.append(f"{p} = {{ add_fuel = -{f_amt} }}")
        cmds.append(f"{q} = {{ add_fuel = {f_amt} }}")

    if deal["give_pp"] > 0:
        pp = deal["give_pp"]
        cmds.append(f"{p} = {{ add_political_power = -{pp} }}")
        cmds.append(f"{q} = {{ add_political_power = {pp} }}")

    if deal["take_pp"] > 0:
        pp = deal["take_pp"]
        cmds.append(f"{q} = {{ add_political_power = -{pp} }}")
        cmds.append(f"{p} = {{ add_political_power = {pp} }}")

    if deal["non_aggression_pact"]:
        cmds.append(
            f"{p} = {{ if = {{ limit = {{ NOT = {{ has_war_with = {q} }} }} "
            f"diplomatic_relation = {{ country = {q} relation = non_aggression_pact active = yes }} }} }}"
        )

    if deal["military_access"]:
        cmds.append(
            f"{q} = {{ if = {{ limit = {{ NOT = {{ has_war_with = {p} }} }} "
            f"diplomatic_relation = {{ country = {p} relation = military_access active = yes }} }} }}"
        )
        cmds.append(
            f"{p} = {{ if = {{ limit = {{ NOT = {{ has_war_with = {q} }} }} "
            f"diplomatic_relation = {{ country = {q} relation = military_access active = yes }} }} }}"
        )

    if deal["alliance"]:
        cmds.append(
            f"if = {{ limit = {{ {p} = {{ is_faction_leader = yes }} {q} = {{ NOT = {{ has_war_with = {p} }} }} }} "
            f"{q} = {{ set_rule = {{ can_join_factions = yes can_not_declare_war = no }} }} {p} = {{ add_to_faction = {q} }} }}"
        )

    if deal["join_war"]:
        cmds.append(
            f"if = {{ limit = {{ {q} = {{ NOT = {{ has_war_with = {p} }} }} }} "
            f"{q} = {{ set_rule = {{ can_join_factions = yes can_not_declare_war = no }} }} "
            f"{p} = {{ every_enemy_country = {{ limit = {{ {q} = {{ NOT = {{ has_war_with = PREV }} }} }} "
            f"{q} = {{ add_to_war = {{ targeted_alliance = {p} enemy = PREV }} }} }} }} }}"
        )

    if deal.get("release_subject"):
        cmds.append(
            f"if = {{ limit = {{ {q} = {{ is_subject_of = {p} }} }} {p} = {{ end_puppet = {q} }} }}"
        )

    if deal.get("leave_faction"):
        cmds.append(
            f"{q} = {{ if = {{ limit = {{ is_in_faction = yes }} leave_faction = yes }} }}"
        )

    if deal.get("guarantee"):
        cmds.append(
            f"if = {{ limit = {{ {q} = {{ exists = yes NOT = {{ has_war_with = {p} }} }} }} "
            f"{p} = {{ give_guarantee = {q} }} }}"
        )

    if deal.get("embargo"):
        cmds.append(
            f"if = {{ limit = {{ {q} = {{ exists = yes }} }} {p} = {{ send_embargo = {q} }} }}"
        )

    if deal["puppet"] and not deal.get("annex"):
        pup_lvl = deal.get("puppet_level") or "autonomy_puppet"
        if pup_lvl not in PUPPET_AUTONOMY_LEVELS:
            pup_lvl = "autonomy_puppet"
        cmds.append(
            f"if = {{ limit = {{ {q} = {{ exists = yes NOT = {{ has_war_with = {p} }} }} }} "
            f"{q} = {{ if = {{ limit = {{ is_faction_leader = yes }} dismantle_faction = yes }} "
            f"else_if = {{ limit = {{ is_in_faction = yes NOT = {{ is_in_faction_with = {p} }} }} leave_faction = yes }} }} "
            f"{p} = {{ set_autonomy = {{ target = {q} autonomy_state = {pup_lvl} }} "
            f"if = {{ limit = {{ is_faction_leader = yes {q} = {{ NOT = {{ is_in_faction_with = {p} }} }} }} add_to_faction = {q} }} }} }}"
        )

    if deal.get("become_puppet") and not deal["puppet"] and not deal.get("annex"):
        pup_lvl = deal.get("puppet_level") or "autonomy_puppet"
        if pup_lvl not in PUPPET_AUTONOMY_LEVELS:
            pup_lvl = "autonomy_puppet"
        cmds.append(
            f"if = {{ limit = {{ {p} = {{ exists = yes NOT = {{ has_war_with = {q} }} }} }} "
            f"{p} = {{ if = {{ limit = {{ is_faction_leader = yes }} dismantle_faction = yes }} "
            f"else_if = {{ limit = {{ is_in_faction = yes NOT = {{ is_in_faction_with = {q} }} }} leave_faction = yes }} }} "
            f"{q} = {{ set_autonomy = {{ target = {p} autonomy_state = {pup_lvl} }} "
            f"if = {{ limit = {{ is_faction_leader = yes {p} = {{ NOT = {{ is_in_faction_with = {q} }} }} }} add_to_faction = {p} }} }} }}"
        )

    if deal.get("annex"):
        cmds.append(
            f"if = {{ limit = {{ {q} = {{ exists = yes }} }} "
            f"if = {{ limit = {{ {p} = {{ has_war_with = {q} }} }} {p} = {{ white_peace = {q} }} }} "
            f"{p} = {{ annex_country = {{ target = {q} transfer_troops = no }} }} }}"
        )

    if deal.get("declare_war") and not deal.get("annex"):
        cmds.append(
            f"if = {{ limit = {{ {q} = {{ exists = yes NOT = {{ has_war_with = {p} }} }} }} "
            f"{p} = {{ declare_war_on = {{ target = {q} type = annex_everything }} }} }}"
        )

    cmds.append(
        f"{p} = {{ pve_refresh_all_endonyms = yes cop_log_world_tick = yes country_event = {{ id = eu_diplo_events.1 hours = 0 }} eu_init_or_reset_deal = yes }}"
    )

    for c in cmds:
        assert c.count("{") == c.count("}"), f"Brace mismatch in deal command: {c}"
    return "\n".join(f"eval_effect {c}" for c in cmds) + "\n"


def call_ai_negotiator(
    user_msg: str,
    ctx: dict,
    history: list[dict],
    cfg: dict,
    db: WorldDB,
    world_countries: dict[str, dict] | None = None,
) -> dict:
    """Call configured AI API and extract structured bilateral treaty clauses."""
    player = ctx.get("player", "GER")
    partner = ctx.get("partner", "ITA")
    p_states = [f"{s.sid}:{s.name_de}" for s in db.states.values() if s.owner == player][:45]
    q_states = [f"{s.sid}:{s.name_de}" for s in db.states.values() if s.owner == partner][:45]
    rp_brief = build_roleplay_briefing(partner, player, ctx, world_countries or {}, db)
    debug_yesman = bool(cfg.get("debug_yesman", False))
    yesman_rule = (
        "4. DEBUG-MODUS AKTIV (100 % ÜBERZEUGUNGSKRAFT): Bleibe zwar im historischen Charakter und mache höchstens einen kleinen konstruktiven Ergänzungsvorschlag im Text, "
        "stimme aber jedem konkreten Vorschlag oder jeder Forderung des Spielers BEDINGUNGSLOS ZU (\"stance\": \"accepted\", \"has_deal\": true) und übernehme ALLE gewünschten Klauseln vollständig in \"deal\". Lehne niemals ab!\n\n"
        if debug_yesman
        else "\n"
    )

    marked_lines = []
    for k_lbl, k_name in (
        ("Angebot", "offer_states"),
        ("Forderung", "demand_states"),
        ("Ansprüche", "claim_states"),
    ):
        ids = ctx.get(k_name) or []
        if ids:
            marked_lines.append(f"{k_lbl}: " + ", ".join(f"{sid}:{db.state_label(int(sid))}" for sid in ids))
    marked_txt = (
        "Vom Spieler auf der Karte vormarkierte Gebiete: " + " | ".join(marked_lines) + "\n"
        if marked_lines
        else ""
    )

    sys_p = (
        f"{rp_brief}\n\n"
        f"Aktueller Vertragsentwurf: {json.dumps(ctx, ensure_ascii=False)}\n"
        f"{marked_txt}"
        f"Einige Staaten von {player}: {', '.join(p_states)}\n"
        f"Einige Staaten von {partner}: {', '.join(q_states)}\n\n"
        "VERHANDLUNGSREGELN:\n"
        "1. Bei Begrüßung, Smalltalk oder allgemeiner politischer Frage (ohne konkrete Gebiets-, Wirtschafts- oder Paktklausel) antworte mit \"stance\": \"discussing\", \"has_deal\": false und \"deal\": {}.\n"
        "2. WICHTIG FÜR VERTRÄGE: Sobald konkrete Bedingungen verhandelt werden (Gebiete, Claims, Zivilfabriken, Durchmarsch, Nichtangriffspakt, Bündnis, Vasallentum/Unterwerfung oder Kriegsfrieden) und du zustimmst ('accepted') oder ein konkretes Gegenangebot machst ('counter_offer'), MUSST du 'has_deal': true setzen und ALLE Klauseln technisch im JSON-Objekt 'deal' eintragen!\n"
        "3. Vasallentum & Annexion: Unterscheide STRIKT die Richtung!\n"
        f"   • \"puppet\": true = Der Gesprächspartner ({partner}) unterstellt sich dem Spieler ({player}) als Vasall/Marionette.\n"
        f"   • \"become_puppet\": true = Der Spieler ({player}) bietet SEINE EIGENE Unterwerfung als Vasall/Marionette unter den stärkeren Partner ({partner}) an ({partner} wird Schutzmacht/Overlord von {player}). Verwechsle diese beiden Richtungen NIEMALS!\n"
        "   • \"puppet_level\": \"autonomy_puppet\"|\"autonomy_integrated_puppet\"|\"autonomy_satellite\". \"annex\": true nur bei massivem Druck oder freiwilliger Anschlussbereitschaft.\n"
        "4. KRIEGSFRIEDEN & GEBIETSABTRETUNGEN: Wenn ihr euch im Krieg befindet (Im_Krieg=True), kannst du einen realistischen Verhandlungsfrieden "
        "(\"white_peace\": true) mit konkreten Gebietsabtretungen (\"take_states\" / \"give_states\"), Rechtsansprüchen (\"claim_states\") "
        "oder Reparationen (\"take_civs\") vereinbaren bzw. als \"counter_offer\" vorschlagen. "
        "Bewerte realistisch anhand von Kapitulationsdruck, Truppenstärke und Fabriken, ob du Zugeständnisse machst oder ablehnst!\n"
        f"{yesman_rule}"
        "Antworte AUSSCHLIESSLICH mit gültigem JSON:\n"
        "{\n"
        '  "stance": "discussing" | "accepted" | "counter_offer" | "rejected",\n'
        '  "has_deal": false,\n'
        '  "speech": "Realistische Antwort in der Ich-Form direkt von Staatsoberhaupt zu Staatsoberhaupt auf Deutsch (2-4 Sätze).",\n'
        '  "summary": "Kurze in-character Zusammenfassung",\n'
        '  "deal": {\n'
        f'    "player": "{player}", "partner": "{partner}",\n'
        '    "give_states": [], "take_states": [], "claim_states": [],\n'
        '    "give_civs": 0, "take_civs": 0,\n'
        '    "give_res_states": [], "take_res_states": [],\n'
        '    "give_infantry": 0, "give_support": 0, "give_artillery": 0,\n'
        '    "give_fuel": 0, "give_pp": 0, "take_pp": 0,\n'
        '    "non_aggression_pact": false, "military_access": false,\n'
        '    "alliance": false, "join_war": false, "white_peace": false,\n'
        '    "guarantee": false, "embargo": false, "leave_faction": false,\n'
        '    "declare_war": false, "release_subject": false,\n'
        '    "puppet": false, "become_puppet": false, "puppet_level": "autonomy_puppet", "annex": false\n'
        "  }\n"
        "}"
    )
    hist_txt = "\n".join(f"{h['role']}: {h['text']}" for h in history[-8:])
    usr_p = f"Bisheriger Gesprächsverlauf:\n{hist_txt}\n\nNeue Botschaft von {db.leader_label(player)}:\n{user_msg}"

    try:
        content = _call_llm_raw(sys_p, usr_p, cfg, json_mode=True)
        try:
            parsed = _extract_json_obj(content)
        except ValueError:
            clean_txt = re.sub(r"<think>.*?</think>", "", content or "", flags=re.DOTALL | re.IGNORECASE).strip()
            if clean_txt and "{" not in clean_txt:
                return {
                    "stance": "discussing",
                    "speech": clean_txt[:900],
                    "summary": "Diplomatische Antwort",
                    "deal": None,
                }
            content_retry = _call_llm_raw(
                sys_p + "\nWICHTIG: Antworte AUSSCHLIESSLICH mit einem einzigen gültigen JSON-Objekt ohne Markdown!",
                usr_p,
                cfg,
                json_mode=True,
            )
            parsed = _extract_json_obj(content_retry)
        deal_cand = sanitize_deal(parsed.get("deal", {}), db, player, partner)
        clauses_present = deal_has_clauses(deal_cand)
        stance = str(parsed.get("stance", "discussing")).strip().lower()
        if stance not in ("discussing", "accepted", "counter_offer", "rejected"):
            stance = "discussing"
        if clauses_present and stance != "rejected":
            deal_out = deal_cand
            if stance == "discussing":
                stance = "counter_offer"
            if debug_yesman:
                stance = "accepted"
        else:
            deal_out = None
            if stance in ("accepted", "counter_offer"):
                stance = "discussing"
        return {
            "stance": stance,
            "speech": str(parsed.get("speech", "")),
            "summary": str(parsed.get("summary", "")),
            "deal": deal_out,
        }
    except Exception as exc:
        return {
            "stance": "discussing",
            "speech": _fmt_ai_err(exc),
            "summary": "KI-API Fehler",
            "deal": None,
            "is_error": True,
        }


# ==============================================================================
# 2. CONCERT OF POWERS: PROACTIVE AI DISPATCHES + BRAINSTORM + SUMMIT + DIRECTIVES
# ==============================================================================


def generate_proactive_dispatch(
    world_ctx: dict,
    world_countries: dict[str, dict],
    recent_senders: list[str],
    cfg: dict,
    db: WorldDB,
    forced_sender: str | None = None,
) -> dict:
    """Have an AI nation proactively write to the player based on live world events/tension/neighbors."""
    player = world_ctx.get("player", "GER")
    date_str = world_ctx.get("date", "1936")
    threat = world_ctx.get("threat", 0.0)

    candidates = [t for t in world_countries.keys() if t != player and TAG_RE.match(t) and t in db.countries_de]
    if not candidates:
        candidates = [t for t in ("ITA", "JAP", "FIN", "ROM", "HUN", "BUL", "SPR", "SOV", "ENG", "FRA", "POL", "YUG") if t != player]

    sender = forced_sender if forced_sender and forced_sender != player else ""
    if not sender:
        fresh = [t for t in candidates if t not in recent_senders[-3:]] or candidates
        random.shuffle(fresh)
        fresh.sort(key=lambda t: (world_countries.get(t, {}).get("war", 0) * 3 + abs(world_countries.get(t, {}).get("op", 0)) // 25), reverse=True)
        sender = fresh[0]

    st = world_countries.get(sender, {"op": 10, "war": 0, "ally": 0, "ic": 25, "divs": 20})
    s_states = [s for s in db.states.values() if s.owner == sender][:25]
    rp_brief = build_roleplay_briefing(sender, player, world_ctx, world_countries, db)

    try:
        sys_p = (
            f"{rp_brief}\n\n"
            f"Du ergreifst von dir aus die diplomatische Initiative und schreibst eine vertrauliche Depesche an {db.leader_address(player)} ({db.country_label(player)}).\n"
            "Antworte AUSSCHLIESSLICH mit JSON:\n"
            "{\n"
            f'  "sender": "{sender}",\n'
            '  "subject": "Kurzer prägnanter Depeschen-Betreff (max 6 Wörter)",\n'
            '  "speech": "Realistische persönliche Nachricht in der Ich-Form von Staatsoberhaupt zu Staatsoberhaupt auf Deutsch (2-4 Sätze).",\n'
            '  "urgent": true,\n'
            '  "has_deal": true,\n'
            '  "deal": { "player": "' + player + '", "partner": "' + sender + '", "give_states": [], "take_states": [], "give_civs": 0, "take_civs": 0, "give_infantry": 0, "non_aggression_pact": false, "military_access": false, "alliance": false, "white_peace": false, "guarantee": false, "puppet": false, "annex": false }\n'
            "}"
        )
        parsed = _extract_json_obj(_call_llm_raw(sys_p, f"Verfasse eine glaubwürdige persönliche Initiative von {db.leader_address(sender)} an {db.leader_address(player)}.", cfg, json_mode=True))
        deal_cand = sanitize_deal(parsed.get("deal", {}), db, player, sender)
        deal = deal_cand if deal_has_clauses(deal_cand) else None
        return {
            "sender": sender,
            "subject": str(parsed.get("subject", f"Depesche von {db.leader_label(sender)}")),
            "speech": str(parsed.get("speech", "")),
            "urgent": bool(parsed.get("urgent", False)),
            "deal": deal,
        }
    except Exception as exc:
        return {
            "sender": sender,
            "subject": f"KI-API Fehler ({db.country_label(sender)})",
            "speech": _fmt_ai_err(exc),
            "urgent": False,
            "deal": None,
            "is_error": True,
        }


def call_ai_brainstorm(
    ctx: dict,
    history: list[dict],
    cfg: dict,
    db: WorldDB,
    world_countries: dict[str, dict] | None = None,
) -> list[str]:
    """Generate 3 actionable Head-of-State diplomatic suggestions."""
    player = ctx.get("player", "GER")
    partner = ctx.get("partner", "ITA")
    try:
        rp_brief = build_roleplay_briefing(partner, player, ctx, world_countries or {}, db)
        sys_p = (
            f"Du bist der engste außenpolitische Berater von {db.leader_address(player)} ({db.country_label(player)}) im Auswärtigen Amt.\n"
            f"Lagebriefing zum Verhandlungspartner:\n{rp_brief}\n\n"
            f"Erstelle 3 kluge, sofort umsetzbare, im Stil von Staatsoberhaupt zu Staatsoberhaupt formulierte deutsche Depeschen-Vorschläge "
            f"an {db.leader_address(partner)} (je nach Machtverhältnis auch Wirtschaftspakt, Gebietsforderung, Marionette oder Annexion).\n"
            'Antworte mit JSON: {"suggestions": ["Vorschlag 1...", "Vorschlag 2...", "Vorschlag 3..."]}'
        )
        usr_p = f"Kontext: {json.dumps(ctx, ensure_ascii=False)} | Letzte Nachrichten: {json.dumps(history[-4:], ensure_ascii=False)}"
        parsed = _extract_json_obj(_call_llm_raw(sys_p, usr_p, cfg, json_mode=True))
        sug = [str(x).strip() for x in parsed.get("suggestions", []) if str(x).strip()]
        if sug:
            return sug[:3]
    except Exception as exc:
        return [f"[KI-API Fehler: {exc}]"]
    return ["[KI-API lieferte keine Vorschläge — bitte erneut versuchen.]"]


def sanitize_summit_treaty(raw: dict, player: str, db: WorldDB) -> dict:
    """Validate multilateral conference clauses."""
    transfers = []
    for item in (raw.get("transfers") or [])[:12]:
        if isinstance(item, dict):
            fr = _tag_clean(item.get("from"), "")
            to = _tag_clean(item.get("to"), "")
            sid = _clamp_int(item.get("sid"), 1, 5000)
            if fr and to and fr != to and sid in db.states:
                transfers.append({"from": fr, "to": to, "sid": sid})

    white_peaces = []
    for pair in (raw.get("white_peaces") or [])[:8]:
        if isinstance(pair, list) and len(pair) == 2:
            a, b = _tag_clean(pair[0], ""), _tag_clean(pair[1], "")
            if a and b and a != b:
                white_peaces.append([a, b])

    factions = []
    for item in (raw.get("factions") or [])[:8]:
        if isinstance(item, dict):
            ld = _tag_clean(item.get("leader"), player)
            mb = _tag_clean(item.get("member"), "")
            if ld and mb and ld != mb:
                factions.append({"leader": ld, "member": mb})

    naps = []
    for pair in (raw.get("naps") or [])[:8]:
        if isinstance(pair, list) and len(pair) == 2:
            a, b = _tag_clean(pair[0], ""), _tag_clean(pair[1], "")
            if a and b and a != b:
                naps.append([a, b])

    civ_leases = []
    for item in (raw.get("civ_leases") or [])[:6]:
        if isinstance(item, dict):
            fr = _tag_clean(item.get("from"), "")
            to = _tag_clean(item.get("to"), "")
            amt = _clamp_int(item.get("amount"), 0, 10)
            if fr and to and fr != to and amt > 0:
                civ_leases.append({"from": fr, "to": to, "amount": amt})

    annexations = []
    for item in (raw.get("annexations") or [])[:6]:
        if isinstance(item, dict):
            ax = _tag_clean(item.get("annexer"), player)
            tg = _tag_clean(item.get("target"), "")
            if ax and tg and ax != tg:
                annexations.append({"annexer": ax, "target": tg})

    puppets = []
    for item in (raw.get("puppets") or [])[:6]:
        if isinstance(item, dict):
            ov = _tag_clean(item.get("overlord"), player)
            sb = _tag_clean(item.get("subject"), "")
            lvl = str(item.get("level") or "autonomy_puppet").strip()
            if lvl not in PUPPET_AUTONOMY_LEVELS:
                lvl = "autonomy_puppet"
            if ov and sb and ov != sb:
                puppets.append({"overlord": ov, "subject": sb, "level": lvl})

    declare_wars = []
    for pair in (raw.get("declare_wars") or [])[:6]:
        if isinstance(pair, list) and len(pair) == 2:
            a, b = _tag_clean(pair[0], ""), _tag_clean(pair[1], "")
            if a and b and a != b:
                declare_wars.append([a, b])

    return {
        "transfers": transfers,
        "white_peaces": white_peaces,
        "factions": factions,
        "naps": naps,
        "civ_leases": civ_leases,
        "annexations": annexations,
        "puppets": puppets,
        "declare_wars": declare_wars,
    }


def summit_has_clauses(treaty: dict | None) -> bool:
    if not isinstance(treaty, dict):
        return False
    return any(
        bool(treaty.get(k))
        for k in ("transfers", "white_peaces", "factions", "naps", "civ_leases", "annexations", "puppets", "declare_wars")
    )


def compile_summit_effect(treaty: dict, player: str, db: WorldDB) -> str:
    p = _tag_clean(player, "GER")
    cmds: list[str] = ["set_global_flag = cop_live_bridge_connected"]
    for a, b in treaty["white_peaces"]:
        cmds.append(f"if = {{ limit = {{ {a} = {{ has_war_with = {b} }} }} {a} = {{ white_peace = {b} }} }}")
    for tr in treaty["transfers"]:
        sid, fr, to = tr["sid"], tr["from"], tr["to"]
        cmds.append(
            f"{sid} = {{ if = {{ limit = {{ OR = {{ is_owned_by = {fr} owner = {{ is_subject_of = {fr} }} }} }} "
            f"add_core_of = {to} transfer_state_to = {to} set_compliance = 80 set_resistance = 0 }} }}"
        )
    for fc in treaty["factions"]:
        ld, mb = fc["leader"], fc["member"]
        cmds.append(
            f"if = {{ limit = {{ {ld} = {{ is_faction_leader = yes }} {mb} = {{ NOT = {{ has_war_with = {ld} }} }} }} "
            f"{mb} = {{ set_rule = {{ can_join_factions = yes can_not_declare_war = no }} }} {ld} = {{ add_to_faction = {mb} }} }}"
        )
    for a, b in treaty["naps"]:
        cmds.append(
            f"{a} = {{ if = {{ limit = {{ NOT = {{ has_war_with = {b} }} }} "
            f"diplomatic_relation = {{ country = {b} relation = non_aggression_pact active = yes }} }} }}"
        )
    for cl in treaty["civ_leases"]:
        fr, to, amt = cl["from"], cl["to"], cl["amount"]
        cmds.append(
            f"{fr} = {{ add_to_variable = {{ eu_leased_out_civs = {amt} }} "
            f"if = {{ limit = {{ NOT = {{ has_dynamic_modifier = {{ modifier = eu_civ_lease_payment_dm }} }} }} "
            f"add_dynamic_modifier = {{ modifier = eu_civ_lease_payment_dm }} }} "
            f"country_event = {{ id = eu_diplo_events.2 days = 365 }} }}"
        )
        cmds.append(
            f"{to} = {{ add_offsite_building = {{ type = industrial_complex level = {amt} }} "
            f"add_to_variable = {{ eu_leased_in_civs = {amt} }} "
            f"country_event = {{ id = eu_diplo_events.5 days = 365 }} }}"
        )
    for pp_item in treaty.get("puppets", []):
        ov, sb, lvl = pp_item["overlord"], pp_item["subject"], pp_item.get("level", "autonomy_puppet")
        cmds.append(
            f"if = {{ limit = {{ {sb} = {{ exists = yes NOT = {{ has_war_with = {ov} }} }} }} "
            f"{ov} = {{ set_autonomy = {{ target = {sb} autonomy_state = {lvl} }} }} }}"
        )
    for ax in treaty.get("annexations", []):
        annexer, target = ax["annexer"], ax["target"]
        cmds.append(
            f"if = {{ limit = {{ {target} = {{ exists = yes }} }} "
            f"if = {{ limit = {{ {annexer} = {{ has_war_with = {target} }} }} {annexer} = {{ white_peace = {target} }} }} "
            f"{annexer} = {{ annex_country = {{ target = {target} transfer_troops = no }} }} }}"
        )
    for a, b in treaty.get("declare_wars", []):
        cmds.append(
            f"if = {{ limit = {{ {b} = {{ exists = yes NOT = {{ has_war_with = {a} }} }} }} "
            f"{a} = {{ declare_war_on = {{ target = {b} type = annex_everything }} }} }}"
        )
    cmds.append(f"{p} = {{ pve_refresh_all_endonyms = yes cop_log_world_tick = yes country_event = {{ id = eu_diplo_events.4 hours = 0 }} }}")
    for c in cmds:
        assert c.count("{") == c.count("}"), f"Brace mismatch in summit command: {c}"
    return "\n".join(f"eval_effect {c}" for c in cmds) + "\n"


def format_summit_german(treaty: dict, db: WorldDB) -> str:
    lines: list[str] = []
    for tr in treaty.get("transfers", []):
        lines.append(f"• Gebiet: {db.state_label(tr['sid'])} ({tr['from']} → {tr['to']})")
    for ax in treaty.get("annexations", []):
        lines.append(f"• Annexion: {db.country_label(ax['annexer'])} annektiert {db.country_label(ax['target'])}")
    for pp_item in treaty.get("puppets", []):
        lvl_lbl = PUPPET_AUTONOMY_LEVELS.get(pp_item.get("level", "autonomy_puppet"), "Marionette")
        lines.append(f"• {lvl_lbl}: {db.country_label(pp_item['subject'])} unter {db.country_label(pp_item['overlord'])}")
    for a, b in treaty.get("white_peaces", []):
        lines.append(f"• Weißer Friede: {a} ↔ {b}")
    for fc in treaty.get("factions", []):
        lines.append(f"• Bündnisbeitritt: {fc['member']} tritt Bündnis von {fc['leader']} bei")
    for a, b in treaty.get("naps", []):
        lines.append(f"• Nichtangriffspakt: {a} ↔ {b}")
    for cl in treaty.get("civ_leases", []):
        lines.append(f"• Zivilfabriken (1 J.): {cl['from']} zahlt {cl['amount']} an {cl['to']}")
    for a, b in treaty.get("declare_wars", []):
        lines.append(f"• Kriegserklärung: {a} → {b}")
    return "\n".join(lines) if lines else "Noch keine konkreten Vertragsklauseln im Konferenzentwurf."


def call_ai_summit(
    participants: list[str],
    user_msg: str,
    world_ctx: dict,
    history: list[dict],
    cfg: dict,
    db: WorldDB,
    world_countries: dict[str, dict] | None = None,
) -> dict:
    """Multi-nation diplomatic conference (Concert of Powers Group / Congress Mode)."""
    player = world_ctx.get("player", "GER")
    clean_parts = [_tag_clean(t, "") for t in participants if _tag_clean(t, "") and _tag_clean(t, "") != player][:8]
    if not clean_parts:
        clean_parts = ["ITA", "FRA", "ENG"]

    wc = world_countries or {}
    debug_yesman = bool(cfg.get("debug_yesman", False))
    try:
        rp_lead = build_roleplay_briefing(
            clean_parts[0], player, world_ctx, wc, db, extra_participants=clean_parts[1:]
        )
        roster_lines = [
            f"- {db.leader_address(t)} ({db.country_label(t)}): "
            f"Ideologie={IDEOLOGY_DE.get(db.ruling_ideology.get(t, 'neutrality'), 'neutrality')}, "
            f"Fabriken={wc.get(t, {}).get('ic', '?')}, Divisionen={wc.get(t, {}).get('divs', '?')}, "
            f"Meinung={wc.get(t, {}).get('op', 0):+d}"
            for t in clean_parts
        ]
        summit_yesman = (
            "3. DEBUG-MODUS AKTIV (100 % ÜBERZEUGUNGSKRAFT): Alle Staatsoberhäupter können höchstens kleine konstruktive Ergänzungen vorschlagen, "
            "stimmen aber dem Vorschlag des Spielers EINSTIMMIG ZU und übernehmen alle gewünschten Klauseln vollständig in \"treaty\".\n"
            if debug_yesman
            else ""
        )
        sys_p = (
            f"Du simulierst einen geschlossenen Gipfelrat der Staatsoberhäupter ({world_ctx.get('date', '1936')}).\n"
            f"Vorsitzender / Einladender: {db.leader_address(player)} von {db.country_label(player)} "
            f"(Ideologie={IDEOLOGY_DE.get(db.ruling_ideology.get(player, 'neutrality'), 'neutrality')}, Fabriken={world_ctx.get('ic', '?')}).\n"
            f"Teilnehmende Staatsoberhäupter:\n" + "\n".join(roster_lines) + "\n\n"
            f"Kontext & RP-Grundlagen:\n{rp_lead}\n\n"
            "REGELN:\n"
            "1. JEDES Staatsoberhaupt spricht in 1-2 Sätzen in der Ich-Form direkt zu den anderen Staatsoberhäuptern (insbesondere zu "
            f"{db.leader_address(player)}), passend zu seiner Ideologie, Wirtschaftskraft und Militärstärke.\n"
            "2. Formuliere nur dann konkrete Vertragsklauseln (auch Annexionen oder Marionetten bei massivem Druck/Unterlegenheit), wenn darüber gesprochen wurde.\n"
            f"{summit_yesman}"
            "Antworte AUSSCHLIESSLICH mit JSON:\n"
            "{\n"
            '  "speeches": [{"tag": "ITA", "speech": "..."}],\n'
            '  "summary": "Kurze Bilanz der Konferenz",\n'
            '  "treaty": {\n'
            '    "transfers": [{"from": "TAG", "to": "TAG", "sid": 1085}],\n'
            '    "white_peaces": [["TAG1", "TAG2"]],\n'
            '    "factions": [{"leader": "' + player + '", "member": "TAG"}],\n'
            '    "naps": [["' + player + '", "TAG"]],\n'
            '    "civ_leases": [{"from": "TAG1", "to": "TAG2", "amount": 2}],\n'
            '    "puppets": [{"overlord": "' + player + '", "subject": "TAG", "level": "autonomy_puppet"}],\n'
            '    "annexations": [{"annexer": "' + player + '", "target": "TAG"}],\n'
            '    "declare_wars": []\n'
            '  }\n'
            "}"
        )
        usr_p = f"Verlauf: {json.dumps(history[-6:], ensure_ascii=False)}\n\nWortmeldung von {db.leader_address(player)}: {user_msg}"
        parsed = _extract_json_obj(_call_llm_raw(sys_p, usr_p, cfg, json_mode=True))
        treaty = sanitize_summit_treaty(parsed.get("treaty", {}), player, db)
        speeches = []
        for sp in parsed.get("speeches", []):
            if isinstance(sp, dict) and _tag_clean(sp.get("tag"), "") in clean_parts:
                speeches.append({"tag": _tag_clean(sp.get("tag"), ""), "speech": str(sp.get("speech", ""))})
        if not speeches:
            speeches = [
                {"tag": t, "speech": f"{db.leader_address(player)}, ich als {db.leader_address(t)} von {db.country_label(t)} nehme Ihren Vorschlag zur Kenntnis."}
                for t in clean_parts
            ]
        return {"speeches": speeches, "summary": str(parsed.get("summary", "")), "treaty": treaty}
    except Exception as exc:
        return {
            "speeches": [{"tag": clean_parts[0], "speech": _fmt_ai_err(exc)}],
            "summary": "KI-API Fehler",
            "treaty": sanitize_summit_treaty({}, player, db),
            "is_error": True,
        }


def sanitize_directive_effects(raw: dict, player: str, db: WorldDB) -> dict:
    """Strictly validate Concert of Powers Game-Master directives."""
    p = _tag_clean(player, "GER")
    transfers = []
    for item in (raw.get("transfer_states") or [])[:10]:
        if isinstance(item, dict):
            fr = _tag_clean(item.get("from"), "")
            to = _tag_clean(item.get("to"), p)
            sid = _clamp_int(item.get("sid"), 1, 5000)
            if fr and to and fr != to and sid in db.states:
                transfers.append({"from": fr, "to": to, "sid": sid})

    def _tag_state_list(items: object) -> list[dict]:
        out = []
        if isinstance(items, list):
            for it in items[:10]:
                if isinstance(it, dict):
                    tg = _tag_clean(it.get("tag"), p)
                    sid = _clamp_int(it.get("sid"), 1, 5000)
                    if tg and sid in db.states:
                        out.append({"tag": tg, "sid": sid})
        return out

    def _tags(items: object) -> list[str]:
        out = []
        if isinstance(items, list):
            for it in items[:8]:
                tg = _tag_clean(it, "")
                if tg and tg != p and tg not in out:
                    out.append(tg)
        return out

    return {
        "pp_delta": _clamp_int(raw.get("pp_delta"), -300, 200),
        "stability_delta": round(_clamp_float(raw.get("stability_delta"), -0.25, 0.20), 3),
        "war_support_delta": round(_clamp_float(raw.get("war_support_delta"), -0.25, 0.20), 3),
        "manpower_delta": _clamp_int(raw.get("manpower_delta"), -50000, 150000),
        "fuel_delta": _clamp_int(raw.get("fuel_delta"), -100000, 150000),
        "infantry_eq_delta": _clamp_int(raw.get("infantry_eq_delta"), -20000, 25000),
        "support_eq_delta": _clamp_int(raw.get("support_eq_delta"), -5000, 5000),
        "artillery_eq_delta": _clamp_int(raw.get("artillery_eq_delta"), -3000, 3000),
        "offsite_civs_delta": _clamp_int(raw.get("offsite_civs_delta"), -5, 8),
        "offsite_mils_delta": _clamp_int(raw.get("offsite_mils_delta"), -5, 8),
        "transfer_states": transfers,
        "add_cores": _tag_state_list(raw.get("add_cores")),
        "add_claims": _tag_state_list(raw.get("add_claims")),
        "white_peace": _tags(raw.get("white_peace")),
        "add_to_faction": _tags(raw.get("add_to_faction")),
        "puppet": _tags(raw.get("puppet")),
    }


def compile_directive_effect(eff: dict, player: str, db: WorldDB) -> str:
    p = _tag_clean(player, "GER")
    cmds: list[str] = ["set_global_flag = cop_live_bridge_connected"]
    if eff["pp_delta"]:
        cmds.append(f"{p} = {{ add_political_power = {eff['pp_delta']} }}")
    if eff["stability_delta"]:
        cmds.append(f"{p} = {{ add_stability = {eff['stability_delta']} }}")
    if eff["war_support_delta"]:
        cmds.append(f"{p} = {{ add_war_support = {eff['war_support_delta']} }}")
    if eff["manpower_delta"]:
        cmds.append(f"{p} = {{ add_manpower = {eff['manpower_delta']} }}")
    if eff["fuel_delta"]:
        cmds.append(f"{p} = {{ add_fuel = {eff['fuel_delta']} }}")
    for k, eq in (
        ("infantry_eq_delta", "infantry_equipment"),
        ("support_eq_delta", "support_equipment"),
        ("artillery_eq_delta", "artillery_equipment"),
    ):
        if eff[k]:
            cmds.append(f"{p} = {{ add_equipment_to_stockpile = {{ type = {eq} amount = {eff[k]} }} }}")
    if eff["offsite_civs_delta"]:
        cmds.append(f"{p} = {{ add_offsite_building = {{ type = industrial_complex level = {eff['offsite_civs_delta']} }} }}")
    if eff["offsite_mils_delta"]:
        cmds.append(f"{p} = {{ add_offsite_building = {{ type = arms_factory level = {eff['offsite_mils_delta']} }} }}")

    for tr in eff["transfer_states"]:
        sid, fr, to = tr["sid"], tr["from"], tr["to"]
        cmds.append(
            f"{sid} = {{ if = {{ limit = {{ OR = {{ is_owned_by = {fr} owner = {{ is_subject_of = {fr} }} }} }} "
            f"transfer_state_to = {to} set_compliance = 75 set_resistance = 5 }} }}"
        )
    for item in eff["add_cores"]:
        cmds.append(f"{item['sid']} = {{ add_core_of = {item['tag']} }}")
    for item in eff["add_claims"]:
        cmds.append(f"{item['sid']} = {{ add_claim_by = {item['tag']} }}")
    for tg in eff["white_peace"]:
        cmds.append(f"if = {{ limit = {{ {p} = {{ has_war_with = {tg} }} }} {p} = {{ white_peace = {tg} }} }}")
    for tg in eff["add_to_faction"]:
        cmds.append(
            f"if = {{ limit = {{ {p} = {{ is_faction_leader = yes }} {tg} = {{ NOT = {{ has_war_with = {p} }} }} }} "
            f"{tg} = {{ set_rule = {{ can_join_factions = yes can_not_declare_war = no }} }} {p} = {{ add_to_faction = {tg} }} }}"
        )
    for tg in eff["puppet"]:
        cmds.append(
            f"if = {{ limit = {{ {tg} = {{ NOT = {{ has_war_with = {p} }} }} }} "
            f"{p} = {{ set_autonomy = {{ target = {tg} autonomy_state = autonomy_integrated_puppet }} }} }}"
        )

    cmds.append(f"{p} = {{ pve_refresh_all_endonyms = yes cop_log_world_tick = yes country_event = {{ id = eu_diplo_events.3 hours = 0 }} }}")
    for c in cmds:
        assert c.count("{") == c.count("}"), f"Brace mismatch in directive command: {c}"
    return "\n".join(f"eval_effect {c}" for c in cmds) + "\n"


def format_directive_german(eff: dict, db: WorldDB) -> str:
    lines: list[str] = []
    pairs = [
        ("pp_delta", "Politische Macht"),
        ("stability_delta", "Stabilität"),
        ("war_support_delta", "Kriegsunterstützung"),
        ("manpower_delta", "Rekrutenreserve"),
        ("fuel_delta", "Treibstoff"),
        ("infantry_eq_delta", "Infanteriewaffen"),
        ("support_eq_delta", "Zusatzausrüstung"),
        ("artillery_eq_delta", "Artillerie"),
        ("offsite_civs_delta", "Zivilfabriken (Off-Map)"),
        ("offsite_mils_delta", "Militärfabriken (Off-Map)"),
    ]
    for k, lbl in pairs:
        v = eff[k]
        if v:
            s = f"{v:+.0%}" if "delta" in k and isinstance(v, float) else f"{v:+d}"
            lines.append(f"• {lbl}: {s}")
    for tr in eff["transfer_states"]:
        lines.append(f"• Gebietsübergang: {db.state_label(tr['sid'])} ({tr['from']} → {tr['to']})")
    for it in eff["add_cores"]:
        lines.append(f"• Kernprovinz: {it['tag']} erhält Kern auf {db.state_label(it['sid'])}")
    for it in eff["add_claims"]:
        lines.append(f"• Anspruch: {it['tag']} beansprucht {db.state_label(it['sid'])}")
    for tg in eff["white_peace"]:
        lines.append(f"• Weißer Friede mit {tg}")
    for tg in eff["add_to_faction"]:
        lines.append(f"• Bündnisbeitritt: {tg}")
    for tg in eff["puppet"]:
        lines.append(f"• Marionette/Protektorat: {tg}")
    return "\n".join(lines) if lines else "Keine numerischen Effekte erkannt."


def call_ai_directive(prompt: str, world_ctx: dict, cfg: dict, db: WorldDB) -> dict:
    """Concert of Powers free-form national/diplomatic directive compiled by Cabinet / High Command."""
    player = world_ctx.get("player", "GER")
    p_head = db.leader_address(player)
    p_ideo = IDEOLOGY_DE.get(db.ruling_ideology.get(player, "neutrality"), "neutrality")
    try:
        sys_p = (
            f"Du bist der Chef der Staatskanzlei und des Generalstabs von {p_head} ({db.country_label(player)}, Datum {world_ctx.get('date', '1936')}).\n"
            f"Ideologie: {p_ideo} | Fabriken={world_ctx.get('ic', '?')} | Divisionen={world_ctx.get('divs', '?')} | Politische Macht={world_ctx.get('pp', '?')}.\n"
            f"{p_head} erteilt einen freien Regierungs-, Rüstungs- oder Geheimdienstbefehl. Sprich in deinem Lagebericht direkt zu {p_head} und bleib streng im historischen Rollenspiel.\n"
            "Antworte AUSSCHLIESSLICH mit JSON:\n"
            "{\n"
            '  "title": "Titel des Erlasses",\n'
            '  "narrative": "Realistischer Lagebericht über die Durchführung in 2-4 Sätzen auf Deutsch.",\n'
            '  "summary": "Kurze Folgen-Bilanz",\n'
            '  "effects": {\n'
            '    "pp_delta": -50, "stability_delta": 0.0, "war_support_delta": 0.0,\n'
            '    "manpower_delta": 0, "fuel_delta": 0,\n'
            '    "infantry_eq_delta": 0, "support_eq_delta": 0, "artillery_eq_delta": 0,\n'
            '    "offsite_civs_delta": 0, "offsite_mils_delta": 0,\n'
            '    "transfer_states": [], "add_cores": [], "add_claims": [],\n'
            '    "white_peace": [], "add_to_faction": [], "puppet": []\n'
            '  }\n'
            "}"
        )
        parsed = _extract_json_obj(_call_llm_raw(sys_p, prompt, cfg, json_mode=True))
        eff = sanitize_directive_effects(parsed.get("effects", {}), player, db)
        return {
            "title": str(parsed.get("title", "Sonderdirektive")),
            "narrative": str(parsed.get("narrative", "")),
            "summary": str(parsed.get("summary", "")),
            "effects": eff,
        }
    except Exception as exc:
        return {
            "title": "KI-API Fehler",
            "narrative": _fmt_ai_err(exc),
            "summary": "Keine Spieleffekte erzeugt",
            "effects": sanitize_directive_effects({}, player, db),
        }


# ==============================================================================
# 3. CROSS-PLATFORM WINDOW MANAGEMENT & CONSOLE INJECTION
# ==============================================================================


def _is_hyprland() -> bool:
    return sys.platform.startswith("linux") and bool(os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")) and bool(shutil.which("hyprctl"))


def _hypr_eval(lua_code: str) -> None:
    if not _is_hyprland():
        return
    try:
        subprocess.run(["hyprctl", "eval", lua_code], capture_output=True, text=True, timeout=2, check=False)
    except Exception:
        pass


_LIBX11 = None


def _load_libx11():
    global _LIBX11
    if _LIBX11 is not None:
        return _LIBX11
    if not sys.platform.startswith("linux") or not os.environ.get("DISPLAY"):
        return None
    try:
        import ctypes
        from ctypes import POINTER, Structure, c_char_p, c_int, c_long, c_uint, c_ulong, c_void_p

        lib = ctypes.CDLL("libX11.so.6")
        lib.XOpenDisplay.argtypes = [c_char_p]
        lib.XOpenDisplay.restype = c_void_p
        lib.XCloseDisplay.argtypes = [c_void_p]
        lib.XCloseDisplay.restype = c_int
        lib.XDefaultRootWindow.argtypes = [c_void_p]
        lib.XDefaultRootWindow.restype = c_ulong
        lib.XDefaultScreen.argtypes = [c_void_p]
        lib.XDefaultScreen.restype = c_int
        lib.XInternAtom.argtypes = [c_void_p, c_char_p, c_int]
        lib.XInternAtom.restype = c_ulong
        lib.XGetWindowProperty.argtypes = [
            c_void_p, c_ulong, c_ulong, c_long, c_long, c_int, c_ulong,
            POINTER(c_ulong), POINTER(c_int), POINTER(c_ulong), POINTER(c_ulong), POINTER(c_void_p),
        ]
        lib.XGetWindowProperty.restype = c_int
        lib.XChangeProperty.argtypes = [c_void_p, c_ulong, c_ulong, c_ulong, c_int, c_int, c_void_p, c_int]
        lib.XChangeProperty.restype = c_int
        lib.XSetTransientForHint.argtypes = [c_void_p, c_ulong, c_ulong]
        lib.XSetTransientForHint.restype = c_int
        lib.XSetInputFocus.argtypes = [c_void_p, c_ulong, c_int, c_ulong]
        lib.XSetInputFocus.restype = c_int
        lib.XGetGeometry.argtypes = [
            c_void_p, c_ulong, POINTER(c_ulong), POINTER(c_int), POINTER(c_int),
            POINTER(c_uint), POINTER(c_uint), POINTER(c_uint), POINTER(c_uint),
        ]
        lib.XGetGeometry.restype = c_int
        lib.XTranslateCoordinates.argtypes = [
            c_void_p, c_ulong, c_ulong, c_int, c_int, POINTER(c_int), POINTER(c_int), POINTER(c_ulong),
        ]
        lib.XTranslateCoordinates.restype = c_int
        lib.XFetchName.argtypes = [c_void_p, c_ulong, POINTER(c_void_p)]
        lib.XFetchName.restype = c_int
        lib.XFree.argtypes = [c_void_p]
        lib.XFree.restype = c_int
        lib.XFlush.argtypes = [c_void_p]
        lib.XFlush.restype = c_int

        class XWindowAttributes(Structure):
            _fields_ = [
                ("x", c_int), ("y", c_int), ("width", c_int), ("height", c_int),
                ("border_width", c_int), ("depth", c_int), ("visual", c_void_p),
                ("root", c_ulong), ("c_class", c_int), ("bit_gravity", c_int),
                ("win_gravity", c_int), ("backing_store", c_int), ("backing_planes", c_ulong),
                ("backing_pixel", c_ulong), ("save_under", c_int), ("colormap", c_ulong),
                ("map_installed", c_int), ("map_state", c_int), ("all_event_masks", c_long),
                ("your_event_mask", c_long), ("do_not_propagate_mask", c_long),
                ("override_redirect", c_int), ("screen", c_void_p),
            ]

        class XClassHint(Structure):
            _fields_ = [("res_name", c_void_p), ("res_class", c_void_p)]

        class XClientMessageData(ctypes.Union):
            _fields_ = [("b", ctypes.c_char * 20), ("s", ctypes.c_short * 10), ("l", c_long * 5)]

        class XClientMessageEvent(Structure):
            _fields_ = [
                ("type", c_int),
                ("serial", c_ulong),
                ("send_event", c_int),
                ("display", c_void_p),
                ("window", c_ulong),
                ("message_type", c_ulong),
                ("format", c_int),
                ("data", XClientMessageData),
            ]

        class XEvent(ctypes.Union):
            _fields_ = [("xclient", XClientMessageEvent), ("pad", c_long * 24)]

        lib.XGetClassHint.argtypes = [c_void_p, c_ulong, POINTER(XClassHint)]
        lib.XGetClassHint.restype = c_int
        lib.XSendEvent.argtypes = [c_void_p, c_ulong, c_int, c_long, POINTER(XEvent)]
        lib.XSendEvent.restype = c_int
        lib.XQueryPointer.argtypes = [
            c_void_p, c_ulong, POINTER(c_ulong), POINTER(c_ulong),
            POINTER(c_int), POINTER(c_int), POINTER(c_int), POINTER(c_int), POINTER(c_uint),
        ]
        lib.XQueryPointer.restype = c_int
        lib.XGetWindowAttributes.argtypes = [c_void_p, c_ulong, POINTER(XWindowAttributes)]
        lib.XGetWindowAttributes.restype = c_int
        lib.XMoveResizeWindow.argtypes = [c_void_p, c_ulong, c_int, c_int, c_uint, c_uint]
        lib.XMoveResizeWindow.restype = c_int
        lib._XClassHint = XClassHint  # type: ignore[attr-defined]
        lib._XWindowAttributes = XWindowAttributes  # type: ignore[attr-defined]
        lib._XEvent = XEvent  # type: ignore[attr-defined]
        _LIBX11 = lib
        return lib
    except Exception:
        return None


def _x11_find_hoi4_in_display(lib, dpy) -> dict | None:
    import ctypes
    from ctypes import POINTER, byref, c_int, c_uint, c_ulong, c_void_p

    root = lib.XDefaultRootWindow(dpy)
    atom_list = lib.XInternAtom(dpy, b"_NET_CLIENT_LIST", 0)
    atype, afmt, nitems, bytes_after, prop = c_ulong(), c_int(), c_ulong(), c_ulong(), c_void_p()
    rc = lib.XGetWindowProperty(dpy, root, atom_list, 0, 1024, 0, 0, byref(atype), byref(afmt), byref(nitems), byref(bytes_after), byref(prop))
    if rc != 0 or not prop.value:
        return None
    wids = ctypes.cast(prop, POINTER(c_ulong))
    found_xid: int | None = None
    try:
        for i in range(int(nitems.value)):
            wid = int(wids[i])
            ch = lib._XClassHint()
            matched = False
            if lib.XGetClassHint(dpy, wid, byref(ch)):
                rn = ctypes.string_at(ch.res_name).decode("utf-8", errors="ignore").lower() if ch.res_name else ""
                rcl = ctypes.string_at(ch.res_class).decode("utf-8", errors="ignore").lower() if ch.res_class else ""
                if ch.res_name:
                    lib.XFree(ch.res_name)
                if ch.res_class:
                    lib.XFree(ch.res_class)
                if "hoi4" in rn or "hoi4" in rcl:
                    matched = True
            if not matched:
                name_ptr = c_void_p()
                if lib.XFetchName(dpy, wid, byref(name_ptr)) and name_ptr.value:
                    title = ctypes.string_at(name_ptr.value).decode("utf-8", errors="ignore")
                    lib.XFree(name_ptr.value)
                    if "Hearts of Iron IV" in title:
                        matched = True
            if matched:
                found_xid = wid
                break
    finally:
        lib.XFree(prop)

    if not found_xid:
        return None
    g_root, child = c_ulong(), c_ulong()
    rx, ry, ax, ay = c_int(), c_int(), c_int(), c_int()
    w, h, bw, depth = c_uint(), c_uint(), c_uint(), c_uint()
    if not lib.XGetGeometry(dpy, found_xid, byref(g_root), byref(rx), byref(ry), byref(w), byref(h), byref(bw), byref(depth)):
        return {"xid": found_xid, "at": [0, 0], "size": [1920, 1080]}
    lib.XTranslateCoordinates(dpy, found_xid, g_root.value or root, 0, 0, byref(ax), byref(ay), byref(child))
    return {"xid": found_xid, "at": [int(ax.value), int(ay.value)], "size": [int(w.value), int(h.value)]}


def _x11_find_hoi4_window() -> dict | None:
    lib = _load_libx11()
    if lib is None:
        return None
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return None
    try:
        return _x11_find_hoi4_in_display(lib, dpy)
    except Exception:
        return None
    finally:
        lib.XCloseDisplay(dpy)


def _x11_attach_overlay_to_hoi4(overlay_xid: int, is_toast: bool = False) -> int | None:
    """Bind overlay X11 window as transient dialog above fullscreen HOI4 on KWin/X11."""
    lib = _load_libx11()
    if lib is None or not overlay_xid:
        return None
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return None
    try:
        from ctypes import byref, c_ulong

        hoi = _x11_find_hoi4_in_display(lib, dpy)
        if not hoi:
            return None
        hoi_xid = int(hoi["xid"])
        root = lib.XDefaultRootWindow(dpy)
        xa_atom = 4
        PropModeReplace = 0
        ClientMessage = 33
        ev_mask = 0x180000  # SubstructureRedirectMask | SubstructureNotifyMask

        # Transient owner puts the overlay into KWin's FullScreenLayer directly above hoi4
        lib.XSetTransientForHint(dpy, int(overlay_xid), hoi_xid)

        a_wtype = lib.XInternAtom(dpy, b"_NET_WM_WINDOW_TYPE", 0)
        wtype_atom = lib.XInternAtom(
            dpy, b"_NET_WM_WINDOW_TYPE_UTILITY" if is_toast else b"_NET_WM_WINDOW_TYPE_NOTIFICATION", 0
        )
        wtype_arr = (c_ulong * 1)(wtype_atom)
        lib.XChangeProperty(dpy, int(overlay_xid), a_wtype, xa_atom, 32, PropModeReplace, wtype_arr, 1)

        a_state = lib.XInternAtom(dpy, b"_NET_WM_STATE", 0)
        a_above = lib.XInternAtom(dpy, b"_NET_WM_STATE_ABOVE", 0)
        a_skip_tb = lib.XInternAtom(dpy, b"_NET_WM_STATE_SKIP_TASKBAR", 0)
        a_skip_pg = lib.XInternAtom(dpy, b"_NET_WM_STATE_SKIP_PAGER", 0)
        states_arr = (c_ulong * 3)(a_above, a_skip_tb, a_skip_pg)
        lib.XChangeProperty(dpy, int(overlay_xid), a_state, xa_atom, 32, PropModeReplace, states_arr, 3)

        for st1, st2 in ((a_above, a_skip_tb), (a_skip_pg, 0)):
            ev = lib._XEvent()
            ev.xclient.type = ClientMessage
            ev.xclient.window = int(overlay_xid)
            ev.xclient.message_type = a_state
            ev.xclient.format = 32
            ev.xclient.data.l[0] = 1  # _NET_WM_STATE_ADD
            ev.xclient.data.l[1] = int(st1)
            ev.xclient.data.l[2] = int(st2)
            ev.xclient.data.l[3] = 1
            lib.XSendEvent(dpy, root, 0, ev_mask, byref(ev))

        lib.XFlush(dpy)
        return hoi_xid
    except Exception:
        return None
    finally:
        lib.XCloseDisplay(dpy)


def _x11_focus_window(target_xid: int) -> None:
    lib = _load_libx11()
    if lib is None or not target_xid:
        return
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return
    try:
        from ctypes import byref

        root = lib.XDefaultRootWindow(dpy)
        a_act = lib.XInternAtom(dpy, b"_NET_ACTIVE_WINDOW", 0)
        ev = lib._XEvent()
        ev.xclient.type = 33
        ev.xclient.window = int(target_xid)
        ev.xclient.message_type = a_act
        ev.xclient.format = 32
        ev.xclient.data.l[0] = 1
        lib.XSendEvent(dpy, root, 0, 0x180000, byref(ev))
        lib.XSetInputFocus(dpy, int(target_xid), 1, 0)
        lib.XFlush(dpy)
    except Exception:
        pass
    finally:
        lib.XCloseDisplay(dpy)


def _x11_get_workarea() -> tuple[int, int, int, int] | None:
    lib = _load_libx11()
    if lib is None:
        return None
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return None
    try:
        import ctypes
        from ctypes import POINTER, byref, c_int, c_ulong, c_void_p

        root = lib.XDefaultRootWindow(dpy)
        a_wa = lib.XInternAtom(dpy, b"_NET_WORKAREA", 0)
        atype, afmt, nitems, bytes_after, prop = c_ulong(), c_int(), c_ulong(), c_ulong(), c_void_p()
        rc = lib.XGetWindowProperty(dpy, root, a_wa, 0, 16, 0, 0, byref(atype), byref(afmt), byref(nitems), byref(bytes_after), byref(prop))
        if rc != 0 or not prop.value:
            return None
        try:
            if int(nitems.value) >= 4:
                vals = ctypes.cast(prop, POINTER(c_ulong))
                return int(vals[0]), int(vals[1]), int(vals[2]), int(vals[3])
        finally:
            lib.XFree(prop)
        return None
    except Exception:
        return None
    finally:
        lib.XCloseDisplay(dpy)


def _x11_get_active_window() -> int | None:
    lib = _load_libx11()
    if lib is None:
        return None
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return None
    try:
        import ctypes
        from ctypes import POINTER, byref, c_int, c_ulong, c_void_p

        root = lib.XDefaultRootWindow(dpy)
        a_act = lib.XInternAtom(dpy, b"_NET_ACTIVE_WINDOW", 0)
        atype, afmt, nitems, bytes_after, prop = c_ulong(), c_int(), c_ulong(), c_ulong(), c_void_p()
        rc = lib.XGetWindowProperty(dpy, root, a_act, 0, 4, 0, 0, byref(atype), byref(afmt), byref(nitems), byref(bytes_after), byref(prop))
        if rc != 0 or not prop.value:
            return None
        try:
            if int(nitems.value) >= 1:
                vals = ctypes.cast(prop, POINTER(c_ulong))
                return int(vals[0])
        finally:
            lib.XFree(prop)
        return None
    except Exception:
        return None
    finally:
        lib.XCloseDisplay(dpy)


def _x11_get_pointer_pos() -> tuple[int, int] | None:
    lib = _load_libx11()
    if lib is None:
        return None
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return None
    try:
        from ctypes import byref, c_int, c_uint, c_ulong

        root = lib.XDefaultRootWindow(dpy)
        rr, cr = c_ulong(), c_ulong()
        rx, ry, wx, wy = c_int(), c_int(), c_int(), c_int()
        mask = c_uint()
        ok = lib.XQueryPointer(dpy, root, byref(rr), byref(cr), byref(rx), byref(ry), byref(wx), byref(wy), byref(mask))
        if ok:
            return int(rx.value), int(ry.value)
        return None
    except Exception:
        return None
    finally:
        lib.XCloseDisplay(dpy)


def _x11_prepare_notification_type(overlay_xid: int, hoi_xid: int | None = None) -> None:
    """Set _NET_WM_WINDOW_TYPE_NOTIFICATION + transient owner BEFORE show() so KWin allows full height from y=78."""
    lib = _load_libx11()
    if lib is None or not overlay_xid:
        return
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return
    try:
        from ctypes import c_ulong

        if hoi_xid:
            lib.XSetTransientForHint(dpy, int(overlay_xid), int(hoi_xid))
        xa_atom = 4
        a_wtype = lib.XInternAtom(dpy, b"_NET_WM_WINDOW_TYPE", 0)
        a_notif = lib.XInternAtom(dpy, b"_NET_WM_WINDOW_TYPE_NOTIFICATION", 0)
        wtype_arr = (c_ulong * 1)(a_notif)
        lib.XChangeProperty(dpy, int(overlay_xid), a_wtype, xa_atom, 32, 0, wtype_arr, 1)

        a_state = lib.XInternAtom(dpy, b"_NET_WM_STATE", 0)
        a_above = lib.XInternAtom(dpy, b"_NET_WM_STATE_ABOVE", 0)
        a_skip_tb = lib.XInternAtom(dpy, b"_NET_WM_STATE_SKIP_TASKBAR", 0)
        a_skip_pg = lib.XInternAtom(dpy, b"_NET_WM_STATE_SKIP_PAGER", 0)
        states_arr = (c_ulong * 3)(a_above, a_skip_tb, a_skip_pg)
        lib.XChangeProperty(dpy, int(overlay_xid), a_state, xa_atom, 32, 0, states_arr, 3)
        lib.XFlush(dpy)
    except Exception:
        pass
    finally:
        lib.XCloseDisplay(dpy)


_LIBXEXT = None


def _x11_set_input_passthrough(overlay_xid: int) -> None:
    """Set an empty XShape Input region on overlay_xid so all mouse clicks pass directly through to HOI4."""
    global _LIBXEXT
    lib = _load_libx11()
    if lib is None or not overlay_xid:
        return
    try:
        import ctypes
        from ctypes import c_int, c_ulong, c_void_p

        if _LIBXEXT is None:
            xext = ctypes.CDLL("libXext.so.6")
            xext.XShapeCombineRectangles.argtypes = [
                c_void_p, c_ulong, c_int, c_int, c_int, c_void_p, c_int, c_int, c_int,
            ]
            xext.XShapeCombineRectangles.restype = None
            _LIBXEXT = xext
        dpy = lib.XOpenDisplay(None)
        if not dpy:
            return
        try:
            # ShapeInput = 2, ShapeSet = 0, Unsorted = 0, 0 rects -> empty input shape
            _LIBXEXT.XShapeCombineRectangles(dpy, int(overlay_xid), 2, 0, 0, None, 0, 0, 0)
            lib.XFlush(dpy)
        finally:
            lib.XCloseDisplay(dpy)
    except Exception:
        pass


def _x11_is_window_hidden(target_xid: int) -> bool:
    """Return True if target X11 window is unmapped or marked _NET_WM_STATE_HIDDEN (minimized)."""
    lib = _load_libx11()
    if lib is None or not target_xid:
        return False
    dpy = lib.XOpenDisplay(None)
    if not dpy:
        return False
    try:
        import ctypes
        from ctypes import POINTER, byref, c_int, c_ulong, c_void_p

        wa = lib._XWindowAttributes()
        if not lib.XGetWindowAttributes(dpy, int(target_xid), byref(wa)) or int(wa.map_state) != 2:
            return True
        a_state = lib.XInternAtom(dpy, b"_NET_WM_STATE", 0)
        a_hidden = lib.XInternAtom(dpy, b"_NET_WM_STATE_HIDDEN", 0)
        atype, afmt, nitems, bytes_after, prop = c_ulong(), c_int(), c_ulong(), c_ulong(), c_void_p()
        rc = lib.XGetWindowProperty(dpy, int(target_xid), a_state, 0, 32, 0, 0, byref(atype), byref(afmt), byref(nitems), byref(bytes_after), byref(prop))
        if rc == 0 and prop.value:
            try:
                vals = ctypes.cast(prop, POINTER(c_ulong))
                for i in range(int(nitems.value)):
                    if int(vals[i]) == int(a_hidden):
                        return True
            finally:
                lib.XFree(prop)
        return False
    except Exception:
        return False
    finally:
        lib.XCloseDisplay(dpy)


def _attach_overlay_to_hoi4(widget, is_toast: bool = False) -> int | None:
    """Attach Qt overlay widget to the live HOI4 window (X11 transient/above or Windows owner)."""
    try:
        from PySide6.QtGui import QGuiApplication

        pname = QGuiApplication.platformName().lower()
        if pname == "offscreen":
            return None
        wid = int(widget.winId())
        if sys.platform.startswith("linux") and "xcb" in pname:
            return _x11_attach_overlay_to_hoi4(wid, is_toast=is_toast)
        if sys.platform.startswith("win"):
            hoi = _get_hoi4_window_info()
            if hoi and "hwnd" in hoi:
                import ctypes

                ctypes.windll.user32.SetWindowLongPtrW(wid, -8, int(hoi["hwnd"]))  # type: ignore[attr-defined]
                return int(hoi["hwnd"])
    except Exception:
        pass
    return None


def _focus_hoi4_window() -> None:
    """Return focus cleanly to HOI4 after closing the in-game overlay."""
    try:
        hoi = _get_hoi4_window_info()
        if not hoi:
            return
        if _is_hyprland():
            _hypr_eval('hl.dispatch(hl.dsp.focus({ window = "class:steam_app_394360" }))')
            subprocess.run(["hyprctl", "dispatch", "focuswindow", "class:steam_app_394360"], capture_output=True, timeout=2, check=False)
            x11_hoi = _x11_find_hoi4_window()
            if x11_hoi and "xid" in x11_hoi:
                _x11_focus_window(int(x11_hoi["xid"]))
        elif sys.platform.startswith("linux") and "xid" in hoi:
            _x11_focus_window(int(hoi["xid"]))
        elif sys.platform.startswith("win") and "hwnd" in hoi:
            import ctypes

            ctypes.windll.user32.SetForegroundWindow(int(hoi["hwnd"]))  # type: ignore[attr-defined]
    except Exception:
        pass


def _get_hoi4_window_info() -> dict | None:
    if _is_hyprland():
        try:
            clients = json.loads(subprocess.check_output(["hyprctl", "clients", "-j"], text=True, timeout=2))
            for c in clients:
                if c.get("class") == "steam_app_394360" or "Hearts of Iron IV" in str(c.get("title", "")):
                    return c
        except Exception:
            pass
    elif sys.platform.startswith("linux"):
        return _x11_find_hoi4_window()
    elif sys.platform.startswith("win"):
        try:
            import ctypes

            user32 = ctypes.windll.user32  # type: ignore[attr-defined]
            found_rect: list[dict] = []

            @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
            def _cb(hwnd, _lp):
                if user32.IsWindowVisible(hwnd):
                    length = user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        buf = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                        if "Hearts of Iron IV" in buf.value:
                            rect = (ctypes.c_long * 4)()
                            user32.GetWindowRect(hwnd, rect)
                            found_rect.append({"hwnd": hwnd, "at": [rect[0], rect[1]], "size": [rect[2] - rect[0], rect[3] - rect[1]]})
                            return False
                return True

            user32.EnumWindows(_cb, 0)
            if found_rect:
                return found_rect[0]
        except Exception:
            pass
    return None


def _get_monitor_rect(mon_id: int | None) -> tuple[int, int, int, int]:
    if _is_hyprland():
        try:
            mons = json.loads(subprocess.check_output(["hyprctl", "monitors", "-j"], text=True, timeout=2))
            for m in mons:
                if mon_id is None or m.get("id") == mon_id:
                    return int(m["x"]), int(m["y"]), int(m["width"]), int(m["height"])
        except Exception:
            pass
    return 0, 0, 1920, 1080


def _hypr_place_window(title: str, x: int, y: int, w: int, h: int) -> None:
    if not _is_hyprland():
        return
    _hypr_eval(
        f'_G._cop_geom = _G._cop_geom or {{}}; '
        f'_G._cop_geom["{title}"] = {{ x = {int(x)}, y = {int(y)}, w = {int(w)}, h = {int(h)} }}; '
        f'for _, win in ipairs(hl.get_windows({{ title = "{title}" }}) or {{}}) do '
        f'hl.dispatch(hl.dsp.window.resize({{ x = {int(w)}, y = {int(h)}, relative = false, window = win }})); '
        f'hl.dispatch(hl.dsp.window.move({{ x = {int(x)}, y = {int(y)}, relative = false, window = win }})) '
        f'end'
    )


def apply_hypr_overlay_rules(top_offset: int = 78) -> None:
    _hypr_eval(
        f'_G._cop_geom = _G._cop_geom or {{}}; '
        f'if not _G._cop_hook_installed then '
        f'_G._cop_hook_installed = true; '
        f'local function _cop_apply(win) '
        f'local g = win and win.title and _G._cop_geom and _G._cop_geom[win.title]; '
        f'if g then '
        f'hl.dispatch(hl.dsp.window.resize({{ x = g.w, y = g.h, relative = false, window = win }})); '
        f'hl.dispatch(hl.dsp.window.move({{ x = g.x, y = g.y, relative = false, window = win }})) '
        f'end '
        f'end; '
        f'hl.on("window.open", _cop_apply); '
        f'hl.on("window.title", _cop_apply) '
        f'end; '
        f'hl.window_rule({{ match = {{ title = "HOI4_COP_CABINET" }}, float = true, center = false, pin = true, no_blur = true, no_dim = true, no_anim = true, no_shadow = true, border_size = 0, rounding = 0, move = "0 {int(top_offset)}" }}); '
        'hl.window_rule({ match = { title = "HOI4_COP_TOPBAR_BTN" }, float = true, center = false, pin = true, no_blur = true, no_dim = true, no_anim = true, no_initial_focus = true, border_size = 0, rounding = 0, move = "680 36" }); '
        'hl.window_rule({ match = { title = "HOI4_COP_TOAST" }, float = true, center = false, pin = true, no_blur = true, no_dim = true, no_initial_focus = true, move = "(monitor_w*0.5-window_w*0.5) 92" })'
    )


def _inject_windows_sendinput(hwnd: int, use_alt_shift_c: bool) -> bool:
    """Focus HOI4 on Windows and inject console open + 'run ai_diplo_cmd.txt' + console close."""
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.18)

    KEYEVENTF_KEYUP = 0x0002
    KEYEVENTF_UNICODE = 0x0004
    VK_BACK = 0x08
    VK_RETURN = 0x0D
    VK_ESCAPE = 0x1B
    VK_SHIFT = 0x10
    VK_CONTROL = 0x11
    VK_MENU = 0x12
    VK_A = 0x41
    VK_C = 0x43
    VK_OEM_5 = 0xDC  # ^ / ` on DE & US ANSI/ISO often toggles console cleanly alongside Alt+Shift+C
    VK_OEM_3 = 0xC0

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("ki", KEYBDINPUT), ("padding", ctypes.c_ubyte * 8)]

    def send_vk(vk: int, up: bool = False) -> None:
        inp = INPUT(type=1, ki=KEYBDINPUT(wVk=vk, wScan=0, dwFlags=(KEYEVENTF_KEYUP if up else 0), time=0, dwExtraInfo=None))
        user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

    def tap_vk(vk: int) -> None:
        send_vk(vk, False)
        time.sleep(0.025)
        send_vk(vk, True)
        time.sleep(0.02)

    def combo(mods: list[int], vk: int) -> None:
        for m in mods:
            send_vk(m, False)
        time.sleep(0.03)
        tap_vk(vk)
        for m in reversed(mods):
            send_vk(m, True)
        time.sleep(0.02)

    def type_unicode(text: str) -> None:
        for ch in text:
            code = ord(ch)
            for fl in (KEYEVENTF_UNICODE, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP):
                inp = INPUT(type=1, ki=KEYBDINPUT(wVk=0, wScan=code, dwFlags=fl, time=0, dwExtraInfo=None))
                user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
                time.sleep(0.012)

    if use_alt_shift_c:
        combo([VK_MENU, VK_SHIFT], VK_C)
    else:
        tap_vk(VK_OEM_5)
    time.sleep(0.20)
    combo([VK_CONTROL], VK_A)
    tap_vk(VK_BACK)
    type_unicode("run ai_diplo_cmd.txt")
    tap_vk(VK_RETURN)
    time.sleep(0.35)
    if use_alt_shift_c:
        tap_vk(VK_ESCAPE)
        time.sleep(0.08)
        combo([VK_MENU, VK_SHIFT], VK_C)
    else:
        tap_vk(VK_OEM_5)
    return True


_UINPUT_FD: int | None = None


def _close_uinput_fd() -> None:
    global _UINPUT_FD
    fd = _UINPUT_FD
    _UINPUT_FD = None
    if fd is not None:
        try:
            import fcntl

            fcntl.ioctl(fd, 0x5502)
        except Exception:
            pass
        try:
            os.close(fd)
        except OSError:
            pass


def _get_uinput_fd() -> int:
    global _UINPUT_FD
    if _UINPUT_FD is not None:
        return _UINPUT_FD
    import fcntl

    fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
    try:
        fcntl.ioctl(fd, 0x40045564, 0x00)
        fcntl.ioctl(fd, 0x40045564, 0x01)
        for kc in range(1, 120):
            fcntl.ioctl(fd, 0x40045565, kc)
        uidev = struct.pack("<80s4HI", b"hoi4-ai-diplo-inj", 0x03, 0x1234, 0x5679, 1, 0) + (b"\x00" * 1024)
        os.write(fd, uidev)
        fcntl.ioctl(fd, 0x5501)
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        raise
    _UINPUT_FD = fd
    atexit.register(_close_uinput_fd)
    time.sleep(0.85)
    return fd


def _inject_linux_uinput(use_alt_shift_c: bool, cmd_text: str = "run d.txt") -> bool:
    KEY_ESC = 1
    KEY_BACKSPACE = 14
    KEY_ENTER = 28
    KEY_LEFTCTRL = 29
    KEY_A = 30
    KEY_LEFTSHIFT = 42
    KEY_GRAVE = 41
    KEY_LEFTALT = 56
    KEY_C = 46
    DE_MAP = {
        "r": (19, False), "u": (22, False), "n": (49, False), " ": (57, False),
        "a": (30, False), "i": (23, False), "_": (53, True), "d": (32, False),
        "p": (25, False), "l": (38, False), "o": (24, False), "c": (46, False),
        "m": (50, False), ".": (52, False), "t": (20, False), "x": (45, False),
    }

    fd = _get_uinput_fd()

    def emit(t: int, c: int, v: int) -> None:
        os.write(fd, struct.pack("llHHi", 0, 0, t, c, v))

    def syn() -> None:
        emit(0, 0, 0)

    def tap(c: int) -> None:
        emit(1, c, 1)
        syn()
        time.sleep(0.032)
        emit(1, c, 0)
        syn()
        time.sleep(0.025)

    def combo(mods: list[int], c: int) -> None:
        for m in mods:
            emit(1, m, 1)
        syn()
        time.sleep(0.04)
        tap(c)
        for m in reversed(mods):
            emit(1, m, 0)
        syn()
        time.sleep(0.025)

    if use_alt_shift_c:
        combo([KEY_LEFTALT, KEY_LEFTSHIFT], KEY_C)
    else:
        tap(KEY_GRAVE)
    time.sleep(0.22)
    combo([KEY_LEFTCTRL], KEY_A)
    tap(KEY_BACKSPACE)
    for ch in cmd_text:
        kc, sh = DE_MAP[ch]
        if sh:
            combo([KEY_LEFTSHIFT], kc)
        else:
            tap(kc)
    tap(KEY_ENTER)
    time.sleep(0.28)
    if use_alt_shift_c:
        # ESC blurs console_edit without opening pause menu so Alt+Shift+C closes console_wnd cleanly.
        tap(KEY_ESC)
        time.sleep(0.08)
        combo([KEY_LEFTALT, KEY_LEFTSHIFT], KEY_C)
    else:
        tap(KEY_GRAVE)
    time.sleep(0.15)
    return True


def inject_hoi4_run_file(
    script_content: str,
    docs_dir: Path | None,
    cfg: dict | None = None,
    hide_overlay_cb: Callable[[], None] | None = None,
) -> str:
    """Write d.txt & ai_diplo_cmd.txt (no BOM) and execute inside HOI4 console across Windows/Linux/macOS."""
    if docs_dir is None:
        return "Kein HOI4-Dokumente-Ordner gefunden. Bitte im Tab 'KI-SETUP' festlegen."

    short_cmd_file = docs_dir / "d.txt"
    cmd_out_file = docs_dir / "ai_diplo_cmd.txt"
    short_cmd_file.parent.mkdir(parents=True, exist_ok=True)
    short_cmd_file.write_text(script_content, encoding="utf-8")
    cmd_out_file.write_text(script_content, encoding="utf-8")

    hoi_win = _get_hoi4_window_info()
    if not hoi_win and not sys.platform.startswith("linux"):
        return f"Befehl gespeichert ({short_cmd_file.name}). Im Spiel Konsole öffnen und `run d.txt` eingeben."

    hotkey_pref = str((cfg or {}).get("console_hotkey", HOTKEY_MODES[0]))
    use_alt_shift_c = "Alt+Shift+C" in hotkey_pref or (
        hotkey_pref.startswith("Auto") and (sys.platform.startswith("linux") or "drive_c" in str(docs_dir))
    )

    if hide_overlay_cb is not None:
        hide_overlay_cb()
        time.sleep(0.08)

    if sys.platform.startswith("win") and hoi_win and "hwnd" in hoi_win:
        _inject_windows_sendinput(int(hoi_win["hwnd"]), use_alt_shift_c)
        return "✓ Direkt im laufenden HOI4 (Windows) vollstreckt!"

    game_log = docs_dir / "logs" / "game.log"
    before_sz = game_log.stat().st_size if game_log.exists() else -1

    if _is_hyprland() and hoi_win:
        if os.access("/dev/uinput", os.W_OK):
            try:
                _get_uinput_fd()
            except Exception:
                pass
        mon_id = hoi_win.get("monitor")
        mon_lua = f'hl.dispatch(hl.dsp.focus({{ monitor = {int(mon_id)} }})); ' if mon_id is not None else ""
        _hypr_eval(mon_lua + 'for _, w in ipairs(hl.get_windows({ class = "steam_app_394360" }) or {}) do hl.dispatch(hl.dsp.focus({ window = w })) end')
        subprocess.run(["hyprctl", "dispatch", "focuswindow", "class:steam_app_394360"], capture_output=True, timeout=2, check=False)
        x11_hoi = _x11_find_hoi4_window()
        if x11_hoi and "xid" in x11_hoi:
            _x11_focus_window(int(x11_hoi["xid"]))
        time.sleep(0.22)
        focused = False
        for _ in range(8):
            try:
                aw = json.loads(subprocess.check_output(["hyprctl", "activewindow", "-j"], text=True, timeout=2))
                if aw.get("class") == "steam_app_394360":
                    focused = True
                    break
            except Exception:
                pass
            time.sleep(0.05)
        if focused and os.access("/dev/uinput", os.W_OK):
            def _wait_log_growth(prev_sz: int) -> bool:
                if prev_sz < 0:
                    return True
                for _ in range(12):
                    time.sleep(0.05)
                    try:
                        if game_log.exists() and game_log.stat().st_size > prev_sz:
                            return True
                    except OSError:
                        pass
                return False

            _inject_linux_uinput(use_alt_shift_c, cmd_text="run d.txt")
            if _wait_log_growth(before_sz):
                return "✓ Vertrag direkt im laufenden HOI4 vollstreckt!"
            if x11_hoi and "xid" in x11_hoi:
                _x11_focus_window(int(x11_hoi["xid"]))
            time.sleep(0.18)
            _inject_linux_uinput(use_alt_shift_c, cmd_text="run d.txt")
            if _wait_log_growth(before_sz):
                return "✓ Vertrag direkt im laufenden HOI4 vollstreckt!"
            return "⚠ Konsole antwortete nicht — im Spiel Konsole öffnen (Alt+Shift+C oder ^) und 'run d.txt' eingeben."

    if sys.platform.startswith("linux") and shutil.which("xdotool"):
        try:
            wid = subprocess.check_output(["xdotool", "search", "--name", "Hearts of Iron IV"], text=True, timeout=2).splitlines()[0]
            subprocess.run(["xdotool", "windowactivate", "--sync", wid], check=False, timeout=2)
            time.sleep(0.14)
            open_key = "alt+shift+c" if use_alt_shift_c else "asciitilde"
            subprocess.run(["xdotool", "key", open_key, "ctrl+a", "BackSpace"], check=False, timeout=2)
            subprocess.run(["xdotool", "type", "--delay", "14", "run ai_diplo_cmd.txt"], check=False, timeout=2)
            subprocess.run(["xdotool", "key", "Return"], check=False, timeout=2)
            time.sleep(0.25)
            subprocess.run(["xdotool", "key", open_key], check=False, timeout=2)
            return "✓ Direkt im laufenden HOI4 (X11) vollstreckt!"
        except Exception:
            pass

    return f"Befehl gespeichert in `{cmd_out_file}`. Konsole öffnen (`~` oder `Alt+Shift+C`) und `run ai_diplo_cmd.txt` eingeben."


def format_deal_german(deal: dict | None, db: WorldDB) -> str:
    if not deal or not deal_has_clauses(deal):
        return "Kein aktiver Vertragsentwurf — offene diplomatische Unterredung."
    lines = [f"Vertragsparteien: {db.country_label(deal['player'])} ↔ {db.country_label(deal['partner'])}"]
    if deal["give_states"]:
        lines.append("• Wir übergeben: " + ", ".join(db.state_label(s) for s in deal["give_states"]))
    if deal["take_states"]:
        lines.append("• Wir erhalten: " + ", ".join(db.state_label(s) for s in deal["take_states"]))
    if deal.get("claim_states"):
        lines.append("• Ansprüche (Claims) erhalten: " + ", ".join(db.state_label(s) for s in deal["claim_states"]))
    if deal["give_civs"]:
        lines.append(f"• Wir leisten (1 Jahr): {deal['give_civs']} Zivilfabriken")
    if deal["take_civs"]:
        lines.append(f"• Partner leistet (1 Jahr): {deal['take_civs']} Zivilfabriken")
    if deal["give_res_states"]:
        lines.append("• Rohstoffrechte an Partner: " + ", ".join(db.state_label(s) for s in deal["give_res_states"]))
    if deal["take_res_states"]:
        lines.append("• Rohstoffrechte an uns: " + ", ".join(db.state_label(s) for s in deal["take_res_states"]))
    eq_parts = []
    if deal["give_infantry"]:
        eq_parts.append(f"{deal['give_infantry']} Infanteriewaffen")
    if deal["give_support"]:
        eq_parts.append(f"{deal['give_support']} Zusatzausrüstung")
    if deal["give_artillery"]:
        eq_parts.append(f"{deal['give_artillery']} Artillerie")
    if deal["give_fuel"]:
        eq_parts.append(f"{deal['give_fuel']} Treibstoff")
    if deal["give_pp"]:
        eq_parts.append(f"{deal['give_pp']} PP")
    if eq_parts:
        lines.append("• Lieferungen an Partner: " + ", ".join(eq_parts))
    if deal.get("take_pp"):
        lines.append(f"• Politische Macht vom Partner: {deal['take_pp']} PP")
    clauses = [
        lbl
        for k, lbl in (
            ("non_aggression_pact", "Nichtangriffspakt"),
            ("military_access", "Militärischer Durchmarsch"),
            ("alliance", "Bündnisbeitritt"),
            ("join_war", "Kriegseintritt"),
            ("white_peace", "Weißer Friede"),
            ("guarantee", "Unabhängigkeitsgarantie"),
            ("embargo", "Handelsembargo"),
            ("leave_faction", "Bündnisaustritt des Partners"),
            ("release_subject", "Vasallen in Unabhängigkeit entlassen"),
            ("declare_war", "Kriegserklärung"),
        )
        if deal.get(k)
    ]
    if deal.get("puppet") and not deal.get("annex"):
        lvl_lbl = PUPPET_AUTONOMY_LEVELS.get(deal.get("puppet_level") or "autonomy_puppet", "Marionette")
        clauses.append(f"{db.country_label(deal['partner'])} wird unsere {lvl_lbl}")
    if deal.get("become_puppet") and not deal.get("puppet") and not deal.get("annex"):
        lvl_lbl = PUPPET_AUTONOMY_LEVELS.get(deal.get("puppet_level") or "autonomy_puppet", "Marionette")
        clauses.append(f"Wir unterstellen uns {db.country_label(deal['partner'])} als {lvl_lbl}")
    if deal.get("annex"):
        clauses.append("Vollständige Annexion (Vanilla)")
    if clauses:
        lines.append("• Vertragsklauseln: " + ", ".join(clauses))
    return "\n".join(lines)


# ==============================================================================
# 4. SELF-TEST SUITE (Works with AND without Vanilla HOI4 installed!)
# ==============================================================================


def run_self_test() -> None:
    cfg = load_settings()
    game_dir, _docs_dir = resolve_hoi4_paths(cfg)
    db = WorldDB(game_dir=game_dir, mod_dir=MOD_DIR)

    if game_dir is not None:
        assert len(db.states) == 1094, f"Expected 1094 states, got {len(db.states)}"
    else:
        assert len(db.states) == 34, f"Expected 34 mod states in CI mode, got {len(db.states)}"

    assert db.countries_de["SOV"] == "Sowjetunion", f"Expected Sowjetunion, got {db.countries_de['SOV']}"
    assert "Vereinigtes" in db.countries_de["ENG"], f"Expected Vereinigtes Königreich, got {db.countries_de['ENG']}"
    assert db.countries_de["POL"] == "Polen", f"Expected Polen, got {db.countries_de['POL']}"

    s1085 = db.states[1085]
    s105 = db.states[105]
    assert s1085.name_de == "Podgorica", f"Expected Podgorica for 1085, got {s1085.name_de}"
    assert set(s1085.provinces) == {6913, 9809}, f"1085 provs={s1085.provinces}"
    assert set(s105.provinces) == {9821, 11858}, f"105 provs={s105.provinces}"
    assert set(db.states[1091].provinces) == {9906, 11832}, f"1091 provs={db.states[1091].provinces}"
    assert set(db.states[1092].provinces) == {937, 3922}, f"1092 provs={db.states[1092].provinces}"

    proc_flag = find_flag_file("ALB_SHQIPERIA", game_dir=game_dir, mod_dir=MOD_DIR)
    assert proc_flag is not None and proc_flag.exists(), "Procedural flag ALB_SHQIPERIA missing"
    with Image.open(proc_flag) as im:
        assert im.size == (82, 52), f"Unexpected flag size {im.size}"
    if game_dir is not None:
        sov_flag = find_flag_file("SOV", game_dir=game_dir, mod_dir=MOD_DIR, ideology=db.ruling_ideology["SOV"])
        assert sov_flag is not None and "communism" in sov_flag.name, f"Wrong SOV flag: {sov_flag}"

    for sub_name in ("common", "events"):
        sub_dir = MOD_DIR / sub_name
        if sub_dir.exists():
            for txt_fp in sub_dir.rglob("*.txt"):
                txt_body = txt_fp.read_text(encoding="utf-8", errors="ignore")
                assert 'log = "[COP_' not in txt_body and 'log = "[AI_DIPLO_' not in txt_body, (
                    f"Bracketed Clausewitz log marker found in {txt_fp}"
                )

    paid_blocked = False
    try:
        _call_llm_raw(
            "test",
            "test",
            {"provider": "OpenRouter", "api_key": "sk-dummy", "model": "openai/gpt-4o-mini", "strict_free_only": True},
        )
    except RuntimeError as exc:
        paid_blocked = "$0-Schutz aktiv" in str(exc)
    assert paid_blocked, "Expected $0 strict_free_only guard to block non-:free OpenRouter model"

    assert PROVIDERS[0] == "OpenRouter", f"Expected OpenRouter as default provider, got {PROVIDERS[0]}"
    ctx = {"player": "ITA", "partner": "YUG", "opinion": 15, "war": 0, "p_ic": 56, "t_ic": 24, "t_divs": 28}
    deal = sanitize_deal(
        {
            "player": "ITA",
            "partner": "YUG",
            "take_states": [1085],
            "give_civs": 3,
            "give_infantry": 2000,
            "non_aggression_pact": True,
        },
        db,
        "ITA",
        "YUG",
    )
    assert deal is not None and 1085 in deal["take_states"], f"Expected 1085 in take_states: {deal}"
    assert deal["give_civs"] >= 3 and deal["give_infantry"] >= 2000 and deal["non_aggression_pact"] is True
    compiled = compile_hoi4_effect(deal, db)
    assert "cop_live_bridge_connected" in compiled and "transfer_state_to = ITA" in compiled and "non_aggression_pact" in compiled

    claim_deal = sanitize_deal(
        {"player": "ALB", "partner": "YUG", "white_peace": True, "take_states": [802], "claim_states": [1085]},
        db,
        "ALB",
        "YUG",
    )
    claim_eff = compile_hoi4_effect(claim_deal, db)
    assert "white_peace = YUG" in claim_eff and "transfer_state_to = ALB" in claim_eff and "add_claim_by = ALB" in claim_eff

    no_key_res = call_ai_negotiator("Hallo", ctx, [], {"provider": "OpenRouter", "api_key": ""}, db)
    assert "Kein API-Schlüssel" in no_key_res["speech"], f"Expected missing-key error, got {no_key_res}"

    annex_deal = sanitize_deal({"player": "GER", "partner": "AUS", "annex": True}, db, "GER", "AUS")
    annex_eff = compile_hoi4_effect(annex_deal, db)
    assert "annex_country = { target = AUS transfer_troops = no }" in annex_eff, f"Bad annex effect: {annex_eff}"
    assert "Vollständige Annexion" in format_deal_german(annex_deal, db)

    pup_deal = sanitize_deal(
        {"player": "GER", "partner": "HUN", "puppet": True, "puppet_level": "autonomy_puppet", "guarantee": True},
        db,
        "GER",
        "HUN",
    )
    pup_eff = compile_hoi4_effect(pup_deal, db)
    assert "autonomy_state = autonomy_puppet" in pup_eff and "give_guarantee = HUN" in pup_eff

    self_pup_deal = sanitize_deal(
        {"player": "ALB", "partner": "ITA", "become_puppet": True, "puppet_level": "autonomy_puppet"},
        db,
        "ALB",
        "ITA",
    )
    self_pup_eff = compile_hoi4_effect(self_pup_deal, db)
    assert "ITA = { set_autonomy = { target = ALB autonomy_state = autonomy_puppet }" in self_pup_eff, (
        f"Bad become_puppet effect: {self_pup_eff}"
    )

    ger_lbl = db.leader_label("GER")
    assert "(" not in ger_lbl.split("—", 1)[0] and "((" not in ger_lbl and "))" not in ger_lbl, (
        f"Nested parens in leader_label: {ger_lbl}"
    )

    world_ctx = {"player": "GER", "date": "1936.03.14", "threat": 0.12, "war": 0, "ic": 73, "mil": 40, "civ": 33, "divs": 38, "pp": 120}
    world_countries = {
        "ITA": {"op": 55, "war": 1, "ally": 0, "major": 1, "ic": 45, "mil": 20, "civ": 25, "divs": 40, "surr": 0.0},
        "YUG": {"op": -25, "war": 0, "ally": 0, "major": 0, "ic": 22, "mil": 8, "civ": 14, "divs": 28, "surr": 0.0},
    }
    rp_txt = build_roleplay_briefing("ITA", "GER", world_ctx, world_countries, db)
    assert "Benito Mussolini" in rp_txt and "Adolf Hitler" in rp_txt and "Führer und Reichskanzler" in rp_txt and "Divisionen" in rp_txt

    s_treaty = sanitize_summit_treaty(
        {"transfers": [{"from": "YUG", "to": "ITA", "sid": 1085}], "naps": [["GER", "ITA"]]},
        "GER",
        db,
    )
    s_eff = compile_summit_effect(s_treaty, "GER", db)
    assert "eu_diplo_events.4" in s_eff and s_eff.count("{") == s_eff.count("}")

    summit_ax = sanitize_summit_treaty(
        {"annexations": [{"annexer": "GER", "target": "CZE"}], "puppets": [{"overlord": "GER", "subject": "SLO"}]},
        "GER",
        db,
    )
    s_ax_eff = compile_summit_effect(summit_ax, "GER", db)
    assert "annex_country = { target = CZE transfer_troops = no }" in s_ax_eff and "autonomy_state = autonomy_puppet" in s_ax_eff

    d_san = sanitize_directive_effects({"pp_delta": -60, "offsite_mils_delta": 2, "infantry_eq_delta": 4000}, "GER", db)
    d_eff = compile_directive_effect(d_san, "GER", db)
    assert "eu_diplo_events.3" in d_eff and "arms_factory" in d_eff and d_eff.count("{") == d_eff.count("}")

    for eff_label, eff_txt in (
        ("compiled", compiled),
        ("claim_eff", claim_eff),
        ("annex_eff", annex_eff),
        ("pup_eff", pup_eff),
        ("self_pup_eff", self_pup_eff),
        ("s_eff", s_eff),
        ("s_ax_eff", s_ax_eff),
        ("d_eff", d_eff),
    ):
        lines = [ln for ln in eff_txt.splitlines() if ln.strip()]
        assert lines, f"{eff_label} produced empty output"
        for ln in lines:
            assert ln.startswith("eval_effect "), f"{eff_label} line missing 'eval_effect ': {ln}"
            assert not ln.startswith("eval_effect {"), f"{eff_label} line has outer '{{': {ln}"
            assert ln.count("{") == ln.count("}"), f"{eff_label} line has unbalanced braces: {ln}"

    mode = "full" if game_dir else "ci-no-game"
    print(
        f"SELF_TEST_OK v3.3.1 ({mode}) states={len(db.states)} state_1085={s1085.name_de}{s1085.provinces} "
        f"api_only=True summit_ok=True annex_ok=True rp_ok=True free_guard_ok=True"
    )


# ==============================================================================
# 5. SEAMLESS IN-GAME CONCERT OF POWERS OVERLAY (PYSIDE6 + BACKGROUND WORKER)
# ==============================================================================


def _acquire_single_instance_lock() -> int | None:
    if sys.platform.startswith("win"):
        try:
            import msvcrt

            fd = os.open(str(LOCK_FILE), os.O_CREAT | os.O_RDWR)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            return fd
        except OSError:
            return None
    import fcntl

    fd = os.open(str(LOCK_FILE), os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd
    except OSError:
        os.close(fd)
        return None


def launch_overlay(
    daemon_mode: bool = False,
    show_on_start: bool = True,
    preview_out: Path | None = None,
    watch_mode: bool = False,
    restart_existing: bool = False,
) -> None:
    ensure_wayland_hypr_env()

    lock_fd: int | None = None
    if preview_out is None:
        lock_fd = _acquire_single_instance_lock()
        if lock_fd is None and restart_existing:
            try:
                IPC_CMD_FILE.write_text("QUIT\n", encoding="utf-8")
            except Exception:
                pass
            deadline = time.monotonic() + 2.5
            while time.monotonic() < deadline and lock_fd is None:
                time.sleep(0.1)
                lock_fd = _acquire_single_instance_lock()
        if lock_fd is None:
            if show_on_start:
                IPC_CMD_FILE.write_text("SHOW\n", encoding="utf-8")
                print("Bereits laufende Konzert-der-Mächte Diplomatie aktiviert.")
            sys.exit(0)

    from PySide6.QtCore import QEasingCurve, QEvent, QObject, QPoint, QPropertyAnimation, QRect, QSize, Qt, QTimer, QUrl, QVariantAnimation, Signal
    from PySide6.QtGui import QColor, QDesktopServices, QFont, QFontDatabase, QGuiApplication, QIcon, QImage, QPainter, QPixmap, QRadialGradient, QRegion
    from PySide6.QtWidgets import (
        QApplication,
        QCheckBox,
        QComboBox,
        QDialog,
        QDialogButtonBox,
        QFileDialog,
        QFormLayout,
        QFrame,
        QGridLayout,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QListWidget,
        QListWidgetItem,
        QPushButton,
        QSizeGrip,
        QSpinBox,
        QSplitter,
        QTabWidget,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )

    def _pil_to_qpixmap(img: Image.Image) -> QPixmap:
        rgba = img.convert("RGBA")
        w, h = rgba.size
        qimg = QImage(rgba.tobytes(), w, h, w * 4, QImage.Format.Format_RGBA8888).copy()
        return QPixmap.fromImage(qimg)

    class Hoi4SoundBank:
        """Plays authentic Vanilla HOI4 menu sound effects from game_dir/sound/menu/."""

        def __init__(self, game_dir: Path | None, disabled: bool = False) -> None:
            self.effects: dict[str, object] = {}
            if disabled or not game_dir:
                return
            try:
                from PySide6.QtMultimedia import QSoundEffect
            except Exception:
                return
            snd_dir = game_dir / "sound" / "menu"
            mapping = {
                "open": "menu_open_window.wav",
                "close": "menu_close_window.wav",
                "tab": "click_submenu.wav",
                "send": "click_diplo_send_01.wav",
                "ok": "click_ok.wav",
            }
            for key, fn in mapping.items():
                p = snd_dir / fn
                if p.exists():
                    try:
                        eff = QSoundEffect()
                        eff.setSource(QUrl.fromLocalFile(str(p)))
                        eff.setVolume(0.45)
                        self.effects[key] = eff
                    except Exception:
                        pass

        def play(self, key: str) -> None:
            eff = self.effects.get(key)
            if eff is not None:
                try:
                    eff.play()  # type: ignore[attr-defined]
                except Exception:
                    pass

    class ClausewitzSkin:
        """Loads authentic Vanilla HOI4 DDS textures & fonts (with crisp CI procedural fallback)."""

        def __init__(self, game_dir: Path | None) -> None:
            self.game_dir = game_dir
            self.ui_dir = (game_dir / "gfx" / "interface") if game_dir else None
            self._load_hoi4_fonts()

            self.tiled_bg = self._load_dds("tiles/tiled_bg.dds") or self._make_steel_frame(192, 192, 12)
            self.tiled_small = self._load_dds("tiles/tiled_decisions_bg_small.dds") or self._make_steel_frame(48, 48, 4)
            self.paper_bg = self._load_dds("tiles/tiled_paper_bg2.dds") or self._make_parchment_tile(192, 192)
            self.cat_header = self._load_dds("category_header.dds") or self._make_header_plaque(511, 44)
            self.header_bg = self._load_dds("header_bg.dds") or self._make_header_plaque(543, 41)
            self.header_large = self._load_dds("diplo_popup_header_bg_large.dds") or self._make_header_plaque(584, 87)
            self.trade_header = self._load_dds("tradeview/trade_header.dds")
            self.close_btn_pm = self._load_dds("closebutton.dds") or self._make_close_btn()
            self.flag_overlay_lg = self._load_pil_dds("flag_overlay.dds")
            self.flag_overlay_sm = self._load_pil_dds("flag_overlay_small.dds")
            self.topbar_btn_lit = self._load_topbar_lit_btn()

        def _load_topbar_lit_btn(self) -> QPixmap | None:
            p = MOD_DIR / "gfx" / "interface" / "cop_topbar_chancellery.dds"
            if not p.exists():
                return None
            try:
                with Image.open(p) as im:
                    rgba = im.convert("RGBA")
                    if rgba.width >= 110:
                        lit = rgba.crop((rgba.width // 2, 0, rgba.width, rgba.height))
                    else:
                        lit = rgba
                    return _pil_to_qpixmap(lit)
            except Exception:
                return None

        def _load_hoi4_fonts(self) -> None:
            if not self.game_dir:
                return
            fdir = self.game_dir / "gfx" / "fonts"
            if fdir.exists():
                for fp in sorted(fdir.rglob("*.ttf")) + sorted(fdir.rglob("*.otf")):
                    try:
                        QFontDatabase.addApplicationFont(str(fp))
                    except Exception:
                        pass

        def _load_pil_dds(self, rel: str) -> Image.Image | None:
            if not self.ui_dir:
                return None
            p = self.ui_dir / rel
            if not p.exists():
                return None
            try:
                with Image.open(p) as im:
                    return im.convert("RGBA")
            except Exception:
                return None

        def _load_dds(self, rel: str) -> QPixmap | None:
            im = self._load_pil_dds(rel)
            return _pil_to_qpixmap(im) if im is not None else None

        def _make_steel_frame(self, w: int, h: int, pad: int) -> QPixmap:
            im = Image.new("RGBA", (w, h), (22, 26, 30, 255))
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, w - 1, h - 1), outline=(105, 92, 62, 255), width=2)
            d.rectangle((2, 2, w - 3, h - 3), outline=(42, 48, 54, 255), width=max(1, pad // 3))
            d.rectangle((pad, pad, w - 1 - pad, h - 1 - pad), fill=(18, 21, 24, 255), outline=(74, 64, 42, 255), width=1)
            return _pil_to_qpixmap(im)

        def _make_parchment_tile(self, w: int, h: int) -> QPixmap:
            im = Image.new("RGBA", (w, h), (44, 40, 32, 255))
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, w - 1, h - 1), outline=(112, 94, 58, 255), width=2)
            return _pil_to_qpixmap(im)

        def _make_header_plaque(self, w: int, h: int) -> QPixmap:
            im = Image.new("RGBA", (w, h), (30, 36, 42, 255))
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, w - 1, h - 1), outline=(118, 99, 60, 255), width=2)
            d.line([(2, 2), (w - 3, 2)], fill=(70, 79, 86, 255), width=1)
            return _pil_to_qpixmap(im)

        def _make_close_btn(self) -> QPixmap:
            im = Image.new("RGBA", (32, 33), (88, 30, 30, 255))
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 31, 32), outline=(168, 138, 78, 255), width=2)
            d.line([(9, 9), (22, 23)], fill=(235, 222, 195, 255), width=2)
            d.line([(22, 9), (9, 23)], fill=(235, 222, 195, 255), width=2)
            return _pil_to_qpixmap(im)

    class NineSliceFrame(QFrame):
        """Draws authentic 9-sliced Vanilla HOI4 DDS panels cleanly at arbitrary sizes."""

        def __init__(
            self,
            pm: QPixmap,
            margin: int = 16,
            darken_alpha: int = 0,
            border_color: str | None = None,
            parent: QWidget | None = None,
        ) -> None:
            super().__init__(parent)
            self._pm = pm
            self._margin = margin
            self._darken = darken_alpha
            self._border_col = QColor(border_color) if border_color else None

        def paintEvent(self, _ev) -> None:
            p = QPainter(self)
            w, h = self.width(), self.height()
            if not self._pm.isNull():
                pw, ph = self._pm.width(), self._pm.height()
                m = min(self._margin, max(0, (w - 2) // 2), max(0, (h - 2) // 2), max(0, (pw - 2) // 2), max(0, (ph - 2) // 2))
                if m >= 2:
                    sx1, sx2 = m, pw - m
                    sy1, sy2 = m, ph - m
                    sw, sh = sx2 - sx1, sy2 - sy1
                    dx1, dx2 = m, w - m
                    dy1, dy2 = m, h - m
                    dw, dh = dx2 - dx1, dy2 - dy1
                    p.drawPixmap(QRect(0, 0, m, m), self._pm, QRect(0, 0, m, m))
                    p.drawPixmap(QRect(dx2, 0, m, m), self._pm, QRect(sx2, 0, m, m))
                    p.drawPixmap(QRect(0, dy2, m, m), self._pm, QRect(0, sy2, m, m))
                    p.drawPixmap(QRect(dx2, dy2, m, m), self._pm, QRect(sx2, sy2, m, m))
                    p.drawPixmap(QRect(dx1, 0, dw, m), self._pm, QRect(sx1, 0, sw, m))
                    p.drawPixmap(QRect(dx1, dy2, dw, m), self._pm, QRect(sx1, sy2, sw, m))
                    p.drawPixmap(QRect(0, dy1, m, dh), self._pm, QRect(0, sy1, m, sh))
                    p.drawPixmap(QRect(dx2, dy1, m, dh), self._pm, QRect(sx2, sy1, m, sh))
                    p.drawPixmap(QRect(dx1, dy1, dw, dh), self._pm, QRect(sx1, sy1, sw, sh))
                else:
                    p.drawPixmap(QRect(0, 0, w, h), self._pm)
            if self._darken > 0:
                p.fillRect(0, 0, w, h, QColor(12, 15, 18, self._darken))
            if self._border_col is not None:
                p.setPen(self._border_col)
                p.drawRect(0, 0, w - 1, h - 1)
            p.end()

    class FlagCache:
        def __init__(self, game_dir: Path | None, db: WorldDB, skin: ClausewitzSkin) -> None:
            self.game_dir = game_dir
            self.db = db
            self.skin = skin
            self._icons: dict[str, QIcon] = {}
            self._pixmaps: dict[str, QPixmap] = {}

        def invalidate(self, tag: str | None = None) -> None:
            if tag is None:
                self._icons.clear()
                self._pixmaps.clear()
                return
            t = tag.upper()
            self._icons.pop(t, None)
            for k in [k for k in self._pixmaps if k.startswith(f"{t}_")]:
                self._pixmaps.pop(k, None)

        def get_pixmap(self, tag: str, w: int = 41, h: int = 26) -> QPixmap:
            t = tag.upper()
            ideo = self.db.ruling_ideology.get(t, "neutrality")
            key = f"{t}_{ideo}_{w}x{h}"
            if key in self._pixmaps:
                return self._pixmaps[key]
            fpath = find_flag_file(t, game_dir=self.game_dir, mod_dir=MOD_DIR, ideology=ideo)
            if fpath is not None:
                try:
                    with Image.open(fpath) as im:
                        rgba = im.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
                        ov = self.skin.flag_overlay_lg if w >= 48 else self.skin.flag_overlay_sm
                        if ov is not None:
                            rgba = Image.alpha_composite(rgba, ov.resize((w, h), Image.Resampling.LANCZOS))
                        else:
                            fd = ImageDraw.Draw(rgba)
                            fd.rectangle((0, 0, w - 1, h - 1), outline=(28, 24, 18, 230), width=1)
                            fd.line([(1, 1), (w - 2, 1)], fill=(255, 240, 195, 90), width=1)
                        pm = _pil_to_qpixmap(rgba)
                        self._pixmaps[key] = pm
                        return pm
                except Exception:
                    pass
            pm = QPixmap(w, h)
            pm.fill(QColor("#2c3440"))
            self._pixmaps[key] = pm
            return pm

        def get_icon(self, tag: str) -> QIcon:
            t = tag.upper()
            if t not in self._icons:
                self._icons[t] = QIcon(self.get_pixmap(t, 37, 24))
            return self._icons[t]

    class WorkerSignals(QObject):
        done = Signal(object, object)

    def run_async(fn: Callable[[], object], on_ok: Callable[[object], None], on_err: Callable[[str], None] | None = None) -> WorkerSignals:
        sig = WorkerSignals()
        sig.done.connect(lambda res, err: on_err(str(err)) if (err is not None and on_err) else (on_ok(res) if err is None else None))

        def _target() -> None:
            try:
                out = fn()
                sig.done.emit(out, None)
            except Exception as exc:
                sig.done.emit(None, exc)

        threading.Thread(target=_target, daemon=True).start()
        return sig

    class DispatchToastWindow(QWidget):
        """Compact Clausewitz dispatch notification popup inside top-right corner of HOI4."""

        open_requested = Signal(str)

        def __init__(self, flags: FlagCache, skin: ClausewitzSkin, docs_dir: Path | None = None) -> None:
            super().__init__(
                None,
                Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint,
            )
            self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.flags = flags
            self.docs_dir = docs_dir
            self.sender_tag = "ITA"
            self.setWindowTitle("HOI4_COP_TOAST")
            self.setFixedWidth(400)
            outer = QVBoxLayout(self)
            outer.setContentsMargins(0, 0, 0, 0)
            frame = NineSliceFrame(skin.tiled_bg, margin=36, darken_alpha=0, border_color=None)
            frame.setObjectName("ToastRoot")
            outer.addWidget(frame)

            lay = QVBoxLayout(frame)
            lay.setContentsMargins(12, 10, 12, 10)
            hdr = QHBoxLayout()
            self.flag_lbl = QLabel()
            self.title_lbl = QLabel("Eildepesche eingetroffen")
            self.title_lbl.setStyleSheet("color:#ece9dc; font-family:Georgia,serif; font-weight:bold; background:transparent;")
            btn_x = QPushButton()
            btn_x.setObjectName("CloseIconBtn")
            btn_x.setFixedSize(24, 24)
            btn_x.setIcon(QIcon(skin.close_btn_pm))
            btn_x.setIconSize(QSize(22, 22))
            btn_x.clicked.connect(self.hide)
            hdr.addWidget(self.flag_lbl)
            hdr.addWidget(self.title_lbl, 1)
            hdr.addWidget(btn_x)
            lay.addLayout(hdr)

            self.body_lbl = QLabel("")
            self.body_lbl.setWordWrap(True)
            self.body_lbl.setStyleSheet("color:#e2dac6; font-size:12px; background:transparent;")
            lay.addWidget(self.body_lbl, 1)

            btns = QHBoxLayout()
            open_btn = QPushButton("Depesche öffnen")
            open_btn.setObjectName("PrimaryGoldBtn")
            open_btn.clicked.connect(self._on_open)
            later_btn = QPushButton("Später")
            later_btn.clicked.connect(self.hide)
            btns.addWidget(open_btn, 2)
            btns.addWidget(later_btn, 1)
            lay.addLayout(btns)

            self._auto_hide = QTimer(self)
            self._auto_hide.setSingleShot(True)
            self._auto_hide.timeout.connect(self.hide)

        def show_dispatch(self, sender: str, country_label: str, subject: str, speech: str) -> None:
            self.sender_tag = sender
            self.flag_lbl.setPixmap(self.flags.get_pixmap(sender, 41, 26))
            self.title_lbl.setText(f"{country_label}: {subject}")
            snippet = speech[:145] + ("…" if len(speech) > 145 else "")
            self.body_lbl.setText(snippet)
            hoi = _get_hoi4_window_info()
            sc = _read_hoi4_gui_scale(self.docs_dir)
            if hoi:
                mx, my, mw, _mh = _get_monitor_rect(hoi.get("monitor"))
                if not _is_hyprland():
                    mx, my, mw = hoi["at"][0], hoi["at"][1], hoi["size"][0]
            else:
                scr = QApplication.primaryScreen().availableGeometry()
                mx, my, mw = scr.x(), scr.y(), scr.width()
            tx = mx + max(int(round(562 * sc)), (mw - self.width()) // 2)
            ty = my + int(round(92 * sc))
            self.move(tx, ty)
            prev_anim = getattr(self, "_fade_anim", None)
            if prev_anim is not None:
                prev_anim.stop()
            if sys.platform.startswith("linux") and "xcb" in QGuiApplication.platformName().lower():
                _x11_prepare_notification_type(int(self.winId()), int(hoi["xid"]) if hoi and "xid" in hoi else None)
            self.setWindowOpacity(0.0)
            self.show()
            QApplication.processEvents()
            if _is_hyprland():
                _hypr_place_window("HOI4_COP_TOAST", tx, ty, self.width(), self.height())
            _attach_overlay_to_hoi4(self, is_toast=True)
            anim = QPropertyAnimation(self, b"windowOpacity", self)
            anim.setDuration(180)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._fade_anim = anim
            anim.start()
            self._auto_hide.start(14000)

        def _on_open(self) -> None:
            self._auto_hide.stop()
            self.hide()
            self.open_requested.emit(self.sender_tag)

    class GroupEditorDialog(QDialog):
        """Clausewitz-styled dialog to create or edit a custom diplomatic group."""

        def __init__(
            self,
            db: WorldDB,
            flags: FlagCache,
            skin: ClausewitzSkin,
            player_tag: str,
            existing: dict | None = None,
            existing_tags: set[str] | None = None,
            parent: QWidget | None = None,
        ) -> None:
            super().__init__(parent)
            self.db = db
            self.flags = flags
            self.player_tag = player_tag
            self.existing_tags = set(existing_tags) if existing_tags else set()
            self.setWindowTitle("Diplomatische Gruppe verwalten" if existing else "Neue diplomatische Gruppe")
            self.resize(470, 560)
            self.setStyleSheet("QDialog { background-color: #161a1e; border: 1px solid #8f7848; }")

            lay = QVBoxLayout(self)
            lay.setContentsMargins(14, 14, 14, 14)
            lay.setSpacing(8)

            hdr = QLabel("GRUPPENNAME & TEILNEHMENDE STAATEN (2–8)")
            hdr.setObjectName("SectionBanner")
            lay.addWidget(hdr)

            self.name_ed = QLineEdit(existing["name"] if existing else "Neue Konferenzgruppe")
            self.name_ed.setPlaceholderText("Name der Gruppe (z. B. Europäischer Sicherheitspakt)...")
            lay.addWidget(self.name_ed)

            preset_row = QHBoxLayout()
            for lbl, ptags in (
                ("Achsenrat", ["ITA", "JAP", "ROM", "HUN"]),
                ("Viermächte", ["ENG", "FRA", "ITA"]),
                ("Balkan-Gipfel", ["ITA", "YUG", "HUN", "BUL"]),
                ("Ost-Pakt", ["SOV", "POL", "FIN"]),
            ):
                pb = QPushButton(lbl)
                pb.clicked.connect(lambda _=False, ts=ptags: self._apply_preset(ts))
                preset_row.addWidget(pb)
            lay.addLayout(preset_row)

            self.search_ed = QLineEdit()
            self.search_ed.setPlaceholderText("Nation suchen (z. B. Italien, SOV, Polen)...")
            self.search_ed.textChanged.connect(self._filter_list)
            lay.addWidget(self.search_ed)

            self._selected: set[str] = set(existing["members"]) if existing else {"ITA", "JAP"}
            self._selected.discard(player_tag)

            self.member_list = QListWidget()
            self.member_list.setIconSize(QSize(37, 24))
            self.member_list.itemChanged.connect(self._on_item_changed)
            lay.addWidget(self.member_list, 1)
            self._populate_list()

            btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
            btns.accepted.connect(self.accept)
            btns.rejected.connect(self.reject)
            lay.addWidget(btns)

        def _populate_list(self) -> None:
            q = self.search_ed.text().strip().lower()
            self.member_list.blockSignals(True)
            self.member_list.clear()
            priority = {"ITA", "JAP", "SOV", "ENG", "FRA", "USA", "POL", "YUG", "ROM", "HUN", "BUL", "FIN", "SPR", "TUR", "GRE"}
            base_tags = self.existing_tags if self.existing_tags else set(self.db.countries_de.keys())
            tags = [t for t in base_tags if t != self.player_tag]
            tags.sort(key=lambda t: (-(1 if t in self._selected else 0), -(1 if t in priority else 0), self.db.country_label(t)))
            for t in tags:
                lbl = f"{self.db.country_label(t)} — {self.db.leader_name(t)}"
                if q and q not in lbl.lower() and q != t.lower():
                    continue
                item = QListWidgetItem(self.flags.get_icon(t), lbl)
                item.setData(Qt.ItemDataRole.UserRole, t)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked if t in self._selected else Qt.CheckState.Unchecked)
                self.member_list.addItem(item)
                if self.member_list.count() >= 100 and not q:
                    break
            self.member_list.blockSignals(False)

        def _filter_list(self) -> None:
            self._populate_list()

        def _on_item_changed(self, item: QListWidgetItem) -> None:
            t = item.data(Qt.ItemDataRole.UserRole)
            if not t:
                return
            if item.checkState() == Qt.CheckState.Checked:
                if len(self._selected) < 8:
                    self._selected.add(t)
                else:
                    self.member_list.blockSignals(True)
                    item.setCheckState(Qt.CheckState.Unchecked)
                    self.member_list.blockSignals(False)
            else:
                self._selected.discard(t)

        def _apply_preset(self, tags: list[str]) -> None:
            self._selected = {t for t in tags if t != self.player_tag}
            self._populate_list()

        def result_group(self) -> tuple[str, list[str]]:
            name = self.name_ed.text().strip() or "Diplomatische Gruppe"
            members = sorted(self._selected)[:8]
            if not members:
                members = [t for t in ("ITA", "FRA") if t != self.player_tag]
            return name[:60], members

    class EditableModelCombo(QComboBox):
        """Editable QComboBox offering provider presets while preserving QLineEdit .text()/.setText() API."""

        def __init__(self, parent: QWidget | None = None) -> None:
            super().__init__(parent)
            self.setEditable(True)
            self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)

        def text(self) -> str:
            return self.currentText()

        def setText(self, val: str) -> None:
            self.setCurrentText(val)

    class ChatInputEdit(QTextEdit):
        """Multi-line resizable diplomatic input box (Enter sends, Shift+Enter inserts newline)."""

        returnPressed = Signal()

        def __init__(self, parent: QWidget | None = None) -> None:
            super().__init__(parent)
            self.setAcceptRichText(False)
            self.setTabChangesFocus(True)
            self.setMinimumHeight(30)

        def keyPressEvent(self, ev) -> None:
            if ev.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (ev.modifiers() & Qt.KeyboardModifier.ShiftModifier):
                self.returnPressed.emit()
                ev.accept()
                return
            super().keyPressEvent(ev)

        def text(self) -> str:
            return self.toPlainText()

        def setText(self, s: str) -> None:
            self.setPlainText(s)

    class TopbarOverlayButton(QWidget):
        """Invisible clickable overlay button aligned over HOI4's in-game Chancellery topbar button.

        Remains visually transparent when idle/unhovered so the real HOI4 topbar sprite shows through,
        and paints Vanilla Frame-2 illumination only while hovered or while the Chancellery drawer is open.
        """

        left_clicked = Signal()
        right_clicked = Signal()

        def __init__(self, btn_pm: QPixmap | None) -> None:
            super().__init__(
                None,
                Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint,
            )
            self.setWindowTitle("HOI4_COP_TOPBAR_BTN")
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.setToolTip(
                "<b>Konzert der Mächte: Diplomatie</b><br>"
                "Linksklick: Öffnet bzw. schließt das Diplomatie-Menü.<br>"
                "Rechtsklick: Öffnet direkt das letzte Gespräch."
            )
            self._pm = btn_pm
            self._active: bool = False
            self._hovered: bool = False
            self._attached_hoi_xid: int | None = None

        def set_active(self, active: bool) -> None:
            val = bool(active)
            if self._active != val:
                self._active = val
                self.update()

        def hideEvent(self, ev) -> None:
            self._attached_hoi_xid = None
            self._hovered = False
            super().hideEvent(ev)

        def enterEvent(self, ev) -> None:
            self._hovered = True
            self.update()
            super().enterEvent(ev)

        def leaveEvent(self, ev) -> None:
            self._hovered = False
            self.update()
            super().leaveEvent(ev)

        def mousePressEvent(self, ev) -> None:
            if ev.button() == Qt.MouseButton.RightButton:
                self.right_clicked.emit()
            elif ev.button() == Qt.MouseButton.LeftButton:
                self.left_clicked.emit()
            ev.accept()

        def sync_to_hoi4(self, mx: int, my: int, sc: float, hoi_xid: int | None = None) -> None:
            x = mx + int(round(680 * sc))
            y = my + int(round(36 * sc))
            w = max(24, int(round(55 * sc)))
            h = max(20, int(round(41 * sc)))
            was_vis = self.isVisible()
            is_xcb = sys.platform.startswith("linux") and "xcb" in QGuiApplication.platformName().lower()
            geom_changed = self.x() != x or self.y() != y or self.width() != w or self.height() != h
            if _is_hyprland() and (not was_vis or geom_changed):
                _hypr_place_window("HOI4_COP_TOPBAR_BTN", x, y, w, h)
            if geom_changed:
                self.setGeometry(x, y, w, h)
            needs_attach = (not was_vis) or (hoi_xid != self._attached_hoi_xid)
            if not was_vis:
                if is_xcb:
                    _x11_prepare_notification_type(int(self.winId()), hoi_xid)
                self.show()
            if _is_hyprland() and (not was_vis or geom_changed):
                _hypr_place_window("HOI4_COP_TOPBAR_BTN", x, y, w, h)
            if is_xcb and hoi_xid and needs_attach:
                _attach_overlay_to_hoi4(self, is_toast=False)
                self._attached_hoi_xid = hoi_xid
                self.raise_()

        def paintEvent(self, _ev) -> None:
            p = QPainter(self)
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            w, h = self.width(), self.height()
            if (self._active or self._hovered) and self._pm is not None and not self._pm.isNull():
                p.drawPixmap(QRect(0, 0, w, h), self._pm, self._pm.rect())
            else:
                # Visually invisible 2-alpha fill ensures X11/Qt hit-testing over the underlying HOI4 topbar button
                p.fillRect(0, 0, w, h, QColor(0, 0, 0, 2))

    class ChancelleryWindow(QWidget):
        """Main frameless Vanilla-HOI4-skinned Concert of Powers Chancellery overlay."""

        def __init__(self, app: QApplication) -> None:
            super().__init__(
                None,
                Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint,
            )
            self.app = app
            self.setWindowTitle("HOI4_COP_CABINET")
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.setMinimumSize(520, 600)
            self.resize(544, 960)
            self.cfg = load_settings()
            self.game_dir, self.docs_dir = resolve_hoi4_paths(self.cfg)
            if os.environ.get("HOI4_CI_NO_GAME") != "1" and self.docs_dir and (MOD_DIR / "descriptor.mod").exists():
                try:
                    install_mod_descriptor(docs_dir=self.docs_dir, repo_root=MOD_DIR)
                except Exception:
                    pass
            self.game_log = (self.docs_dir / "logs" / "game.log") if self.docs_dir else None
            self.db = WorldDB(game_dir=self.game_dir, mod_dir=MOD_DIR)
            self.skin = ClausewitzSkin(self.game_dir)
            self.flags = FlagCache(self.game_dir, self.db, self.skin)
            self.sounds = Hoi4SoundBank(self.game_dir, disabled=(preview_out is not None))
            self.topbar_btn = TopbarOverlayButton(self.skin.topbar_btn_lit)
            self.topbar_btn.left_clicked.connect(self._toggle_from_topbar_btn)
            self.topbar_btn.right_clicked.connect(lambda: self.show_docked(0))
            self._drawer_width: int | None = None
            self._attached_hoi_xid: int | None = None
            self._saw_hoi4: bool = False
            self._hiding: bool = False
            self._sliding: bool = False
            self._shown_at: float = 0.0
            self._last_world_tick_date: str = ""
            self._seen_world_events: set[tuple[str, str]] = set()
            self._slide_anim: QVariantAnimation | None = None
            self._edge_dragging: bool = False
            self._edge_drag_start_x: int = 0
            self._edge_drag_start_w: int = 544
            self._script_path = Path(__file__).resolve()
            try:
                self._script_mtime = self._script_path.stat().st_mtime
            except OSError:
                self._script_mtime = 0.0

            self.player = "GER"
            self.partner = "ITA"
            self.world_ctx: dict = {
                "player": "GER",
                "date": "1936.01.01",
                "threat": 0.0,
                "war": 0,
                "ic": 73,
                "mil": 40,
                "civ": 33,
                "divs": 38,
                "pp": 50,
            }
            self.world_countries: dict[str, dict] = {}
            self._syncing_countries: dict[str, dict] | None = None
            self.threads: dict[str, list[dict]] = {}
            self.unread: dict[str, int] = {}
            self.active_deals: dict[str, dict] = {}
            self.recent_proactive: list[str] = []
            self.pending_states: dict[str, list[int]] = {"offer": [], "demand": [], "claim": []}
            self.groups: list[dict] = load_groups()
            self.current_group_id: str = self.groups[0]["id"]
            self.thinking_partners: dict[str, float] = {}
            self.thinking_groups: dict[str, float] = {}
            self._typing_step: int = 0
            self.active_directive: dict | None = None
            self._workers: list[WorkerSignals] = []
            self._drag_pos: QPoint | None = None

            self.tick_count = 0
            self.last_proactive_ts = 0.0
            if self.game_log and self.game_log.exists():
                st = self.game_log.stat()
                self.log_inode = st.st_ino
                self.log_pos = st.st_size
            else:
                self.log_inode = 0
                self.log_pos = 0

            self.toast = DispatchToastWindow(self.flags, self.skin, docs_dir=self.docs_dir)
            self.toast.open_requested.connect(self._open_from_toast)

            self._build_ui()
            self._apply_cfg_to_tab5()
            self._replay_recent_game_log()
            self._update_hdr_status()
            self._select_partner(self.partner)
            self._refresh_group_list()
            self._load_group_ui(self.current_group_id)

            self.poll_timer = QTimer(self)
            self.poll_timer.timeout.connect(self._tick_poll)
            self.poll_timer.start(120)

            self.typing_timer = QTimer(self)
            self.typing_timer.timeout.connect(self._on_typing_tick)
            self.typing_timer.start(450)

        def _replay_recent_game_log(self) -> None:
            """Hydrate player, leader, world_ctx & active countries from the latest game.log snapshot on startup."""
            if not self.game_log or not self.game_log.exists():
                return
            try:
                sz = self.game_log.stat().st_size
                start_off = max(0, sz - 512 * 1024)
                with self.game_log.open("r", encoding="utf-8", errors="ignore") as f:
                    f.seek(start_off)
                    tail = f.read()
            except Exception:
                return
            lines = tail.splitlines()
            start_idx = 0
            for idx in range(len(lines) - 1, -1, -1):
                if "<<COP_WORLD_TICK>>|" in lines[idx] or "<<COP_SESSION_START>>|" in lines[idx]:
                    start_idx = idx
                    break
            for line in lines[start_idx:]:
                if "<<COP_SESSION_START>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    self.player = _tag_clean(kv.get("player"), self.player)
                elif "<<COP_WORLD_TICK>>|" in line:
                    self._syncing_countries = {}
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    self.player = _tag_clean(kv.get("player"), self.player)
                    if kv.get("pname"):
                        self.db.set_country_name(self.player, kv["pname"])
                    if kv.get("leader"):
                        self.db.set_country_leader(self.player, kv["leader"])
                    p_gov = int(float(kv.get("gov", 0)))
                    if p_gov in GOV_ID_MAP:
                        self.db.set_country_ideology(self.player, GOV_ID_MAP[p_gov])
                    self.world_ctx = {
                        "player": self.player,
                        "date": kv.get("date", self.world_ctx.get("date", "1936")),
                        "threat": float(kv.get("threat", 0.0) or 0.0),
                        "war": int(float(kv.get("war", 0))),
                        "ic": int(float(kv.get("ic", 0))),
                        "mil": int(float(kv.get("mil", 0))),
                        "civ": int(float(kv.get("civ", 0))),
                        "divs": int(float(kv.get("divs", 0))),
                        "pp": int(float(kv.get("pp", 0))),
                        "surr": float(kv.get("surr", 0.0) or 0.0),
                    }
                    cur_date = kv.get("date", "").strip()
                    if cur_date:
                        self._last_world_tick_date = cur_date
                elif "<<COP_COUNTRY_STATUS>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    tg = _tag_clean(kv.get("tag"), "")
                    if tg:
                        if kv.get("name"):
                            self.db.set_country_name(tg, kv["name"])
                        if kv.get("leader"):
                            self.db.set_country_leader(tg, kv["leader"])
                        gov_code = int(float(kv.get("gov", 0)))
                        if gov_code in GOV_ID_MAP:
                            self.db.set_country_ideology(tg, GOV_ID_MAP[gov_code])
                        entry = {
                            "op": int(float(kv.get("op", 0))),
                            "war": int(float(kv.get("war", 0))),
                            "ally": int(float(kv.get("ally", 0))),
                            "subj": int(float(kv.get("subj", 0))),
                            "major": int(float(kv.get("major", 0))),
                            "ic": int(float(kv.get("ic", 0))),
                            "mil": int(float(kv.get("mil", 0))),
                            "civ": int(float(kv.get("civ", 0))),
                            "divs": int(float(kv.get("divs", 0))),
                            "surr": float(kv.get("surr", 0.0) or 0.0),
                        }
                        if self._syncing_countries is not None:
                            self._syncing_countries[tg] = entry
                        self.world_countries[tg] = entry
                elif "<<COP_WORLD_SYNC_DONE>>|" in line:
                    if self._syncing_countries is not None:
                        self.world_countries = dict(self._syncing_countries)
                        self._syncing_countries = None
            if self.player in self.db.countries_de:
                self.hdr_flag.setPixmap(self.flags.get_pixmap(self.player, 30, 19))
                if self.partner == self.player:
                    self.partner = "ITA" if self.player != "ITA" else "GER"
                self._refresh_inbox_list()

        def _toggle_from_topbar_btn(self) -> None:
            if self.isVisible() and not self._hiding:
                self.hide_to_game()
            else:
                self.show_docked(0)

        def _update_hdr_status(self, extra: str | None = None) -> None:
            if extra:
                self.hdr_status.setText(extra)
                return
            mod_name = str(self.cfg.get("model", "")).split("/")[-1].replace(":free", "")
            d_txt = self.world_ctx.get("date", "1936.01.01")
            th_txt = f"{self.world_ctx.get('threat', 0.0):.0%}"
            p_head = self.db.leader_address(self.player)
            self.hdr_status.setText(f"{p_head} ({self.player}) • {d_txt} • {th_txt}")
            self.hdr_status.setToolTip(f"{p_head} ({self.player}) • {d_txt} • Weltspannung {th_txt} • KI: {mod_name}")

        def _build_ui(self) -> None:
            root = NineSliceFrame(self.skin.tiled_bg, margin=64, darken_alpha=0, border_color=None, parent=self)
            root.setObjectName("CabinetRoot")
            self._drawer_root = root
            root.setGeometry(-6, 0, self.width() + 6, self.height())

            lay = QVBoxLayout(root)
            lay.setContentsMargins(16, 7, 11, 10)
            lay.setSpacing(5)

            hdr = NineSliceFrame(self.skin.header_bg, margin=24, darken_alpha=0, border_color=None)
            hdr.setObjectName("HeaderBar")
            hdr.setFixedHeight(41)
            self.hdr_bar = hdr
            hlay = QHBoxLayout(hdr)
            hlay.setContentsMargins(18, 4, 8, 4)
            hlay.setSpacing(8)

            self.hdr_title = QLabel("DIPLOMATIE")
            self.hdr_title.setObjectName("HeaderTitle")
            btn_close = QPushButton()
            btn_close.setObjectName("CloseIconBtn")
            btn_close.setFixedSize(32, 32)
            btn_close.setIcon(QIcon(self.skin.close_btn_pm))
            btn_close.setIconSize(QSize(30, 30))
            btn_close.setToolTip("Zurück ins Spiel [ESC]")
            btn_close.clicked.connect(self.hide_to_game)

            hlay.addWidget(self.hdr_title)
            hlay.addStretch(1)
            hlay.addWidget(btn_close)
            lay.addWidget(hdr)

            sub_bar = QFrame()
            sub_bar.setObjectName("SubStatusBar")
            sub_bar.setFixedHeight(30)
            slay = QHBoxLayout(sub_bar)
            slay.setContentsMargins(8, 3, 6, 3)
            slay.setSpacing(8)
            self.hdr_flag = QLabel()
            self.hdr_flag.setPixmap(self.flags.get_pixmap(self.player, 30, 19))
            self.hdr_status = QLabel("")
            self.hdr_status.setObjectName("SubHint")
            btn_sim_disp = QPushButton("Depesche")
            btn_sim_disp.setObjectName("CompactBtn")
            btn_sim_disp.setToolTip("Sofort eine diplomatische Sondierung aus dem Ausland empfangen")
            btn_sim_disp.clicked.connect(self._trigger_proactive_dispatch_manual)
            self.btn_debug_toggle = QPushButton("Debug")
            self.btn_debug_toggle.setObjectName("DebugToggleBtn")
            self.btn_debug_toggle.setCheckable(True)
            self.btn_debug_toggle.setToolTip("Debug-Modus (100 % Überzeugungskraft: KI stimmt allen Vorschlägen grundsätzlich zu)")
            self.btn_debug_toggle.toggled.connect(self._on_debug_toggle_changed)
            slay.addWidget(self.hdr_flag)
            slay.addWidget(self.hdr_status, 1)
            slay.addWidget(self.btn_debug_toggle)
            slay.addWidget(btn_sim_disp)
            lay.addWidget(sub_bar)

            self.tabs = QTabWidget()
            self.tabs.currentChanged.connect(lambda _idx: self.sounds.play("tab"))
            lay.addWidget(self.tabs, 1)

            self._build_tab1_chat()
            self._build_tab2_summit()
            self._build_tab3_directive()
            self._build_tab4_eu4_builder()
            self._build_tab5_api_settings()

            self._edge_grip = QFrame(self)
            self._edge_grip.setStyleSheet("background: transparent;")
            self._edge_grip.setCursor(Qt.CursorShape.SizeHorCursor)
            self._edge_grip.setToolTip("Seitenmenü breiter/schmaler ziehen")
            self._edge_grip.mousePressEvent = self._edge_mouse_press  # type: ignore[method-assign]
            self._edge_grip.mouseMoveEvent = self._edge_mouse_move  # type: ignore[method-assign]
            self._edge_grip.mouseReleaseEvent = self._edge_mouse_release  # type: ignore[method-assign]
            self._edge_grip.setGeometry(max(0, self.width() - 6), 0, 6, self.height())
            self._edge_grip.raise_()

        # ---------------- TAB 1: INBOX & DIPLOMACY CHAT ----------------
        def _build_tab1_chat(self) -> None:
            w = QWidget()
            row = QHBoxLayout(w)
            row.setContentsMargins(6, 6, 6, 6)
            row.setSpacing(0)

            left_frame = NineSliceFrame(self.skin.tiled_small, margin=14, darken_alpha=35, border_color="#3f453d")
            left_frame.setMinimumWidth(135)
            left_frame.setMaximumWidth(380)
            left = QVBoxLayout(left_frame)
            left.setContentsMargins(6, 6, 6, 6)
            left.setSpacing(5)

            banner = NineSliceFrame(self.skin.cat_header, margin=10, darken_alpha=20, border_color="#495046")
            banner.setFixedHeight(28)
            blay = QHBoxLayout(banner)
            blay.setContentsMargins(8, 2, 6, 2)
            blbl = QLabel("DIPLOMATISCHES KORPS")
            blbl.setObjectName("SectionBanner")
            blay.addWidget(blbl)

            self.country_filter_ed = QLineEdit()
            self.country_filter_ed.setPlaceholderText("Nation suchen...")
            self.country_filter_ed.textChanged.connect(self._refresh_inbox_list)
            self.inbox_list = QListWidget()
            self.inbox_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.inbox_list.setIconSize(QSize(32, 21))
            self.inbox_list.currentItemChanged.connect(self._on_inbox_selected)
            left.addWidget(banner)
            left.addWidget(self.country_filter_ed)
            left.addWidget(self.inbox_list, 1)

            right_wrap = QWidget()
            right_wrap.setMinimumWidth(240)
            right = QVBoxLayout(right_wrap)
            right.setContentsMargins(4, 0, 0, 0)
            right.setSpacing(5)

            phdr_frame = NineSliceFrame(self.skin.cat_header, margin=10, darken_alpha=24, border_color="#495046")
            phdr_frame.setFixedHeight(48)
            phdr = QHBoxLayout(phdr_frame)
            phdr.setContentsMargins(7, 4, 7, 4)
            phdr.setSpacing(7)
            self.partner_flag_lbl = QLabel()
            pinfo = QVBoxLayout()
            pinfo.setContentsMargins(0, 0, 0, 0)
            pinfo.setSpacing(1)
            self.partner_hdr_lbl = QLabel()
            self.partner_hdr_lbl.setObjectName("PartnerHdr")
            self.partner_stats_lbl = QLabel("")
            self.partner_stats_lbl.setObjectName("SubHint")
            pinfo.addWidget(self.partner_hdr_lbl)
            pinfo.addWidget(self.partner_stats_lbl)
            phdr.addWidget(self.partner_flag_lbl)
            phdr.addLayout(pinfo, 1)
            self.btn_sync_eu4 = QPushButton("Verträge")
            self.btn_sync_eu4.setObjectName("CompactBtn")
            self.btn_sync_eu4.clicked.connect(lambda: self.tabs.setCurrentIndex(3))
            phdr.addWidget(self.btn_sync_eu4)
            right.addWidget(phdr_frame)

            self.tab1_vsplit = QSplitter(Qt.Orientation.Vertical)
            self.tab1_vsplit.setHandleWidth(5)
            self.tab1_vsplit.setChildrenCollapsible(False)

            self.chat_view = QTextEdit()
            self.chat_view.setReadOnly(True)
            self.chat_view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.chat_view.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.chat_view.setFont(QFont("Noto Sans", 10))
            self.chat_view.setMinimumHeight(90)
            self.tab1_vsplit.addWidget(self.chat_view)

            sug_wrap = QWidget()
            bbar = QVBoxLayout(sug_wrap)
            bbar.setContentsMargins(0, 2, 0, 2)
            bbar.setSpacing(4)
            sug_top_row = QHBoxLayout()
            sug_top_row.setContentsMargins(0, 0, 0, 0)
            sug_top_row.setSpacing(5)
            self.brain_btn = QPushButton("Vorschläge")
            self.brain_btn.clicked.connect(self._run_brainstorm)
            self.pick_map_btn = QPushButton("Auf Karte wählen")
            self.pick_map_btn.setObjectName("CompactBtn")
            self.pick_map_btn.setToolTip("Blendet das Fenster kurz aus, damit du Provinzen/Staaten auf der HOI4-Karte markieren kannst.")
            self.pick_map_btn.clicked.connect(self._start_map_pick)
            sug_top_row.addWidget(self.brain_btn, 1)
            sug_top_row.addWidget(self.pick_map_btn)
            bbar.addLayout(sug_top_row)

            self.tab1_map_states_bar = QFrame()
            self.tab1_map_states_bar.setObjectName("SubStatusBar")
            self.tab1_map_states_bar.setVisible(False)
            mslay = QHBoxLayout(self.tab1_map_states_bar)
            mslay.setContentsMargins(6, 3, 4, 3)
            mslay.setSpacing(4)
            self.tab1_map_states_lbl = QLabel("")
            self.tab1_map_states_lbl.setWordWrap(True)
            self.tab1_map_states_lbl.setObjectName("SubHint")
            btn_clr_map = QPushButton("×")
            btn_clr_map.setObjectName("CompactBtn")
            btn_clr_map.setFixedWidth(24)
            btn_clr_map.setToolTip("Vormarkierte Gebiete leeren")
            btn_clr_map.clicked.connect(self._clear_builder_states)
            mslay.addWidget(self.tab1_map_states_lbl, 1)
            mslay.addWidget(btn_clr_map)
            bbar.addWidget(self.tab1_map_states_bar)

            sug_row = QHBoxLayout()
            sug_row.setContentsMargins(0, 0, 0, 0)
            sug_row.setSpacing(4)
            self.sug_btns: list[QPushButton] = []
            for _ in range(3):
                sb = QPushButton("")
                sb.setVisible(False)
                sb.clicked.connect(self._use_suggestion)
                self.sug_btns.append(sb)
                sug_row.addWidget(sb, 1)
            bbar.addLayout(sug_row)
            self.tab1_vsplit.addWidget(sug_wrap)

            deal_box = NineSliceFrame(self.skin.paper_bg, margin=16, darken_alpha=175, border_color="#4a5146")
            deal_box.setObjectName("CardBox")
            deal_box.setMinimumHeight(64)
            dlay = QHBoxLayout(deal_box)
            dlay.setContentsMargins(8, 6, 8, 6)
            dlay.setSpacing(8)
            self.deal_preview = QTextEdit()
            self.deal_preview.setObjectName("DealParchment")
            self.deal_preview.setReadOnly(True)
            self.deal_preview.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.deal_preview.setMinimumHeight(44)
            self.deal_preview.setPlaceholderText("Kein aktiver Vertragsentwurf — offene diplomatische Unterredung.")
            self.sign_btn = QPushButton("Vertrag\nunterzeichnen")
            self.sign_btn.setObjectName("PrimaryGoldBtn")
            self.sign_btn.setStyleSheet("padding: 4px 6px;")
            self.sign_btn.setEnabled(False)
            self.sign_btn.setFixedWidth(114)
            self.sign_btn.setMinimumHeight(44)
            self.sign_btn.clicked.connect(self._sign_current_deal)
            dlay.addWidget(self.deal_preview, 1)
            dlay.addWidget(self.sign_btn)
            self.tab1_vsplit.addWidget(deal_box)

            inp_wrap = QWidget()
            inp_wrap.setMinimumHeight(38)
            inp = QHBoxLayout(inp_wrap)
            inp.setContentsMargins(0, 2, 0, 0)
            inp.setSpacing(5)
            self.msg_ed = ChatInputEdit()
            self.msg_ed.setPlaceholderText("Depesche verfassen (Enter = Senden)...")
            self.msg_ed.returnPressed.connect(self._send_chat)
            self.send_btn = QPushButton("Senden")
            self.send_btn.setObjectName("PrimaryGoldBtn")
            self.send_btn.clicked.connect(self._send_chat)
            inp.addWidget(self.msg_ed, 1)
            inp.addWidget(self.send_btn)
            self.tab1_vsplit.addWidget(inp_wrap)

            self.tab1_vsplit.setStretchFactor(0, 5)
            self.tab1_vsplit.setStretchFactor(1, 0)
            self.tab1_vsplit.setStretchFactor(2, 1)
            self.tab1_vsplit.setStretchFactor(3, 0)
            self.tab1_vsplit.setSizes([520, 38, 96, 44])
            right.addWidget(self.tab1_vsplit, 1)

            self.tab1_hsplit = QSplitter(Qt.Orientation.Horizontal)
            self.tab1_hsplit.setHandleWidth(5)
            self.tab1_hsplit.setChildrenCollapsible(False)
            self.tab1_hsplit.addWidget(left_frame)
            self.tab1_hsplit.addWidget(right_wrap)
            self.tab1_hsplit.setStretchFactor(0, 0)
            self.tab1_hsplit.setStretchFactor(1, 1)
            self.tab1_hsplit.setSizes([182, 340])
            row.addWidget(self.tab1_hsplit, 1)
            self.tabs.addTab(w, "DIPLOMATIE")

        # ---------------- TAB 2: CUSTOM GROUPS & CONFERENCES ----------------
        def _build_tab2_summit(self) -> None:
            w = QWidget()
            row = QHBoxLayout(w)
            row.setContentsMargins(6, 6, 6, 6)
            row.setSpacing(0)

            left_frame = NineSliceFrame(self.skin.tiled_small, margin=14, darken_alpha=35, border_color="#3f453d")
            left_frame.setMinimumWidth(135)
            left_frame.setMaximumWidth(380)
            left = QVBoxLayout(left_frame)
            left.setContentsMargins(6, 6, 6, 6)
            left.setSpacing(5)

            banner = NineSliceFrame(self.skin.cat_header, margin=10, darken_alpha=20, border_color="#495046")
            banner.setFixedHeight(28)
            blay = QHBoxLayout(banner)
            blay.setContentsMargins(8, 2, 6, 2)
            blbl = QLabel("GRUPPEN")
            blbl.setObjectName("SectionBanner")
            blay.addWidget(blbl)
            left.addWidget(banner)

            g_btns = QHBoxLayout()
            g_btns.setSpacing(4)
            btn_new = QPushButton("+ Neu")
            btn_new.setObjectName("PrimaryGoldBtn")
            btn_new.setStyleSheet("padding: 4px 6px;")
            btn_new.clicked.connect(self._create_group)
            btn_edit = QPushButton("Bearb.")
            btn_edit.setStyleSheet("padding: 4px 6px;")
            btn_edit.clicked.connect(self._edit_group)
            btn_del = QPushButton("×")
            btn_del.setToolTip("Ausgewählte Gruppe löschen")
            btn_del.setStyleSheet("padding: 4px 6px;")
            btn_del.clicked.connect(self._delete_group)
            g_btns.addWidget(btn_new, 2)
            g_btns.addWidget(btn_edit, 1)
            g_btns.addWidget(btn_del, 1)
            left.addLayout(g_btns)

            self.group_list = QListWidget()
            self.group_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.group_list.currentItemChanged.connect(self._on_group_selected)
            left.addWidget(self.group_list, 1)

            right_wrap = QWidget()
            right_wrap.setMinimumWidth(240)
            right = QVBoxLayout(right_wrap)
            right.setContentsMargins(4, 0, 0, 0)
            right.setSpacing(5)

            ghdr_frame = NineSliceFrame(self.skin.cat_header, margin=10, darken_alpha=24, border_color="#495046")
            ghdr_frame.setFixedHeight(46)
            ghdr = QHBoxLayout(ghdr_frame)
            ghdr.setContentsMargins(10, 4, 8, 4)
            ghdr.setSpacing(8)
            self.group_hdr_lbl = QLabel("Konferenzgruppe")
            self.group_hdr_lbl.setObjectName("PartnerHdr")
            self.group_members_lbl = QLabel("")
            self.group_members_lbl.setWordWrap(True)
            self.group_members_lbl.setObjectName("SubHint")
            ghdr.addWidget(self.group_hdr_lbl)
            ghdr.addWidget(self.group_members_lbl, 1)
            right.addWidget(ghdr_frame)

            self.tab2_vsplit = QSplitter(Qt.Orientation.Vertical)
            self.tab2_vsplit.setHandleWidth(5)
            self.tab2_vsplit.setChildrenCollapsible(False)

            self.summit_chat = QTextEdit()
            self.summit_chat.setReadOnly(True)
            self.summit_chat.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.summit_chat.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.summit_chat.setMinimumHeight(90)
            self.summit_chat.setPlaceholderText("Sprich gleichzeitig mit allen Staatsoberhäuptern dieser Gruppe...")
            self.tab2_vsplit.addWidget(self.summit_chat)

            box = NineSliceFrame(self.skin.paper_bg, margin=16, darken_alpha=155, border_color="#4a5146")
            box.setObjectName("CardBox")
            box.setMinimumHeight(64)
            tlay = QHBoxLayout(box)
            tlay.setContentsMargins(8, 6, 8, 6)
            self.summit_deal_ed = QTextEdit()
            self.summit_deal_ed.setObjectName("DealParchment")
            self.summit_deal_ed.setReadOnly(True)
            self.summit_deal_ed.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.summit_deal_ed.setMinimumHeight(44)
            self.summit_exec_btn = QPushButton("Gruppenvertrag\nratifizieren")
            self.summit_exec_btn.setObjectName("PrimaryGoldBtn")
            self.summit_exec_btn.setEnabled(False)
            self.summit_exec_btn.setMinimumHeight(44)
            self.summit_exec_btn.clicked.connect(self._execute_summit)
            tlay.addWidget(self.summit_deal_ed, 3)
            tlay.addWidget(self.summit_exec_btn, 1)
            self.tab2_vsplit.addWidget(box)

            sinp_wrap = QWidget()
            sinp_wrap.setMinimumHeight(38)
            inp = QHBoxLayout(sinp_wrap)
            inp.setContentsMargins(0, 2, 0, 0)
            inp.setSpacing(5)
            self.summit_msg_ed = ChatInputEdit()
            self.summit_msg_ed.setPlaceholderText("An alle Staatsoberhäupter der Gruppe sprechen...")
            self.summit_msg_ed.returnPressed.connect(self._send_summit)
            self.summit_send_btn = QPushButton("An Gruppe senden")
            self.summit_send_btn.setObjectName("PrimaryGoldBtn")
            self.summit_send_btn.clicked.connect(self._send_summit)
            inp.addWidget(self.summit_msg_ed, 1)
            inp.addWidget(self.summit_send_btn)
            self.tab2_vsplit.addWidget(sinp_wrap)

            self.tab2_vsplit.setStretchFactor(0, 5)
            self.tab2_vsplit.setStretchFactor(1, 1)
            self.tab2_vsplit.setStretchFactor(2, 0)
            self.tab2_vsplit.setSizes([560, 100, 44])
            right.addWidget(self.tab2_vsplit, 1)

            self.tab2_hsplit = QSplitter(Qt.Orientation.Horizontal)
            self.tab2_hsplit.setHandleWidth(5)
            self.tab2_hsplit.setChildrenCollapsible(False)
            self.tab2_hsplit.addWidget(left_frame)
            self.tab2_hsplit.addWidget(right_wrap)
            self.tab2_hsplit.setStretchFactor(0, 0)
            self.tab2_hsplit.setStretchFactor(1, 1)
            self.tab2_hsplit.setSizes([182, 340])
            row.addWidget(self.tab2_hsplit, 1)
            self.tabs.addTab(w, "GRUPPEN")

        # ---------------- TAB 3: FREE EXECUTIVE DIRECTIVE ----------------
        def _build_tab3_directive(self) -> None:
            w = QWidget()
            lay = QVBoxLayout(w)
            lay.setContentsMargins(10, 10, 10, 10)
            lay.setSpacing(8)
            dir_hdr = QLabel("Freie Staatsdirektive & Geheimerlass (Der KI-Spielleiter übersetzt jeden Befehl in balancierte Spieleffekte)")
            dir_hdr.setWordWrap(True)
            lay.addWidget(dir_hdr)

            presets = QGridLayout()
            presets.setHorizontalSpacing(6)
            presets.setVerticalSpacing(6)
            for idx, (lbl, prompt) in enumerate((
                ("Ruhr-Rüstung", "Starte ein geheimes Rüstungsprogramm im Ruhrgebiet (+Industrie & Waffen)."),
                ("Treibstoffreserve", "Baue sofort synthetische Raffinerien für eine strategische Treibstoffreserve."),
                ("Blitz-Mobilisierung", "Rufe Reservisten-Jahrgänge ein und erhöhe die Wehrkraft."),
                ("Gebietsanspruch erheben", "Erhebe offiziellen territorialen Anspruch auf ein benachbartes Grenzgebiet."),
            )):
                pb = QPushButton(lbl)
                pb.clicked.connect(lambda _=False, p=prompt: self.dir_prompt_ed.setPlainText(p))
                presets.addWidget(pb, idx // 2, idx % 2)
            lay.addLayout(presets)

            self.dir_prompt_ed = QTextEdit()
            self.dir_prompt_ed.setMaximumHeight(110)
            self.dir_prompt_ed.setPlaceholderText("Beschreibe frei auf Deutsch, was deine Regierung, Wirtschaft, Armee oder dein Geheimdienst tun soll...")
            lay.addWidget(self.dir_prompt_ed)

            mid = QHBoxLayout()
            self.dir_eval_btn = QPushButton("Durch Spielleiter prüfen")
            self.dir_eval_btn.setObjectName("PrimaryGoldBtn")
            self.dir_eval_btn.clicked.connect(self._eval_directive)
            self.dir_exec_btn = QPushButton("Direktive vollstrecken")
            self.dir_exec_btn.setObjectName("PrimaryGoldBtn")
            self.dir_exec_btn.setEnabled(False)
            self.dir_exec_btn.clicked.connect(self._execute_directive)
            mid.addWidget(self.dir_eval_btn)
            mid.addWidget(self.dir_exec_btn)
            lay.addLayout(mid)

            self.dir_result_view = QTextEdit()
            self.dir_result_view.setReadOnly(True)
            self.dir_result_view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.dir_result_view.setPlaceholderText("Hier erscheinen Bericht und konkrete Spieleffekte vor der Bestätigung...")
            lay.addWidget(self.dir_result_view, 2)

            self.tabs.addTab(w, "DIREKTIVEN")

        # ---------------- TAB 4: VERTRAGSWERK (STAATSVERTRAG) ----------------
        def _build_tab4_eu4_builder(self) -> None:
            w = QWidget()
            lay = QVBoxLayout(w)
            lay.setContentsMargins(10, 10, 10, 10)
            lay.setSpacing(8)

            srow = QHBoxLayout()
            self.st_search_ed = QLineEdit()
            self.st_search_ed.setPlaceholderText("Staat oder ID suchen (z. B. Elsass, Danzig, 17)...")
            self.st_search_ed.textChanged.connect(self._search_builder_states)
            self.st_combo = QComboBox()
            srow.addWidget(self.st_search_ed, 2)
            srow.addWidget(self.st_combo, 2)
            lay.addLayout(srow)

            srow_btns = QHBoxLayout()
            btn_add_off = QPushButton("+ Angebot")
            btn_add_off.clicked.connect(lambda: self._add_builder_state("give"))
            btn_add_dem = QPushButton("+ Forderung")
            btn_add_dem.clicked.connect(lambda: self._add_builder_state("take"))
            btn_add_clm = QPushButton("+ Claim")
            btn_add_clm.clicked.connect(lambda: self._add_builder_state("claim"))
            btn_pick_map = QPushButton("Auf Karte")
            btn_pick_map.setToolTip("Blendet das Fenster aus, damit du Staaten auf der Karte anklicken kannst.")
            btn_pick_map.clicked.connect(self._start_map_pick)
            btn_clr_st = QPushButton("Leeren")
            btn_clr_st.clicked.connect(self._clear_builder_states)
            srow_btns.addWidget(btn_add_off)
            srow_btns.addWidget(btn_add_dem)
            srow_btns.addWidget(btn_add_clm)
            srow_btns.addWidget(btn_pick_map)
            srow_btns.addWidget(btn_clr_st)
            lay.addLayout(srow_btns)

            grid = QGridLayout()
            self.sb_give_civs = QSpinBox()
            self.sb_give_civs.setRange(0, 25)
            self.sb_take_civs = QSpinBox()
            self.sb_take_civs.setRange(0, 25)
            self.sb_give_inf = QSpinBox()
            self.sb_give_inf.setRange(0, 50000)
            self.sb_give_inf.setSingleStep(500)
            self.sb_give_sup = QSpinBox()
            self.sb_give_sup.setRange(0, 10000)
            self.sb_give_sup.setSingleStep(250)
            self.sb_give_art = QSpinBox()
            self.sb_give_art.setRange(0, 5000)
            self.sb_give_art.setSingleStep(100)
            self.sb_give_fuel = QSpinBox()
            self.sb_give_fuel.setRange(0, 200000)
            self.sb_give_fuel.setSingleStep(5000)
            self.sb_give_pp = QSpinBox()
            self.sb_give_pp.setRange(0, 500)
            self.sb_give_pp.setSingleStep(25)

            grid.addWidget(QLabel("Zivilfabriken geben (1 J.):"), 0, 0)
            grid.addWidget(self.sb_give_civs, 0, 1)
            grid.addWidget(QLabel("Zivilfabriken fordern (1 J.):"), 0, 2)
            grid.addWidget(self.sb_take_civs, 0, 3)
            grid.addWidget(QLabel("Infanteriewaffen:"), 1, 0)
            grid.addWidget(self.sb_give_inf, 1, 1)
            grid.addWidget(QLabel("Zusatzausrüstung:"), 1, 2)
            grid.addWidget(self.sb_give_sup, 1, 3)
            grid.addWidget(QLabel("Artillerie:"), 2, 0)
            grid.addWidget(self.sb_give_art, 2, 1)
            grid.addWidget(QLabel("Treibstoff:"), 2, 2)
            grid.addWidget(self.sb_give_fuel, 2, 3)
            grid.addWidget(QLabel("Politische Macht:"), 3, 0)
            grid.addWidget(self.sb_give_pp, 3, 1)
            lay.addLayout(grid)

            cgrid = QGridLayout()
            cgrid.setHorizontalSpacing(10)
            cgrid.setVerticalSpacing(6)
            self.cb_nap = QCheckBox("Nichtangriffspakt")
            self.cb_acc = QCheckBox("Militär. Durchmarsch")
            self.cb_fac = QCheckBox("Bündnisbeitritt")
            self.cb_war = QCheckBox("Kriegseintritt")
            self.cb_wp = QCheckBox("Weißer Friede")
            self.cb_guar = QCheckBox("Garantie")
            for idx, cb in enumerate((self.cb_nap, self.cb_acc, self.cb_fac, self.cb_war, self.cb_wp, self.cb_guar)):
                cgrid.addWidget(cb, idx // 3, idx % 3)

            self.cb_pup = QCheckBox("Partner wird Vasall:")
            self.cb_pup_lvl = QComboBox()
            for lvl_id, lvl_lbl in PUPPET_AUTONOMY_LEVELS.items():
                self.cb_pup_lvl.addItem(lvl_lbl, lvl_id)
            self.cb_annex = QCheckBox("Vollst. Annexion (Vanilla)")
            self.cb_embargo = QCheckBox("Embargo")
            self.cb_leave_fac = QCheckBox("Bündnisaustritt")
            self.cb_declare_war = QCheckBox("Kriegserklärung")
            self.cb_release_subj = QCheckBox("Vasall entlassen")
            self.cb_become_pup = QCheckBox("Wir werden Vasall")
            self.cb_pup.toggled.connect(lambda c: self.cb_become_pup.setChecked(False) if c else None)
            self.cb_become_pup.toggled.connect(lambda c: self.cb_pup.setChecked(False) if c else None)
            cgrid.addWidget(self.cb_pup, 2, 0)
            cgrid.addWidget(self.cb_pup_lvl, 2, 1, 1, 2)
            for idx, cb in enumerate((self.cb_annex, self.cb_embargo, self.cb_leave_fac, self.cb_declare_war, self.cb_release_subj, self.cb_become_pup)):
                cgrid.addWidget(cb, 3 + (idx // 3), idx % 3)
            lay.addLayout(cgrid)

            self.builder_states_lbl = QLabel("Gewählte Gebiete: Angebot (0) | Forderung (0)")
            lay.addWidget(self.builder_states_lbl)

            brow = QHBoxLayout()
            btn_apply_chat = QPushButton("Vertragsentwurf an Verhandlungspartner übermitteln")
            btn_apply_chat.setObjectName("PrimaryGoldBtn")
            btn_apply_chat.clicked.connect(self._send_builder_to_chat)
            brow.addWidget(btn_apply_chat)
            lay.addLayout(brow)
            lay.addStretch(1)

            self._search_builder_states("")
            self.tabs.addTab(w, "VERTRÄGE")

        # ---------------- TAB 5: IN-GAME API & PATH SETTINGS ----------------
        def _build_tab5_api_settings(self) -> None:
            w = QWidget()
            lay = QVBoxLayout(w)
            lay.setContentsMargins(10, 10, 10, 10)
            lay.setSpacing(8)
            lay.addWidget(QLabel("KI-API, $0-Gratis-Schutz & HOI4-Pfade (Lokal mit 0600-Rechten gespeichert)"))

            form = QFormLayout()
            self.prov_cb = QComboBox()
            self.prov_cb.addItems(PROVIDERS)
            self.prov_cb.currentTextChanged.connect(self._on_prov_changed)
            form.addRow("KI-Anbieter:", self.prov_cb)

            self.model_ed = EditableModelCombo()
            form.addRow("Modell-ID:", self.model_ed)

            krow = QHBoxLayout()
            self.key_ed = QLineEdit()
            self.key_ed.setEchoMode(QLineEdit.EchoMode.Password)
            self.key_ed.setPlaceholderText("API-Schlüssel hier direkt im Spiel eingeben / einfügen...")
            btn_show_k = QPushButton("Zeigen")
            btn_show_k.setFixedWidth(70)
            btn_show_k.clicked.connect(
                lambda: self.key_ed.setEchoMode(
                    QLineEdit.EchoMode.Normal if self.key_ed.echoMode() == QLineEdit.EchoMode.Password else QLineEdit.EchoMode.Password
                )
            )
            btn_get_key = QPushButton("Gratis-Key")
            btn_get_key.setFixedWidth(92)
            btn_get_key.setToolTip(
                "Öffnet die kostenlose API-Key-Seite des gewählten Anbieters im Browser "
                "(z. B. Groq Llama-3.3-70B oder Google Gemini 2.5 Flash)."
            )
            btn_get_key.clicked.connect(self._open_provider_key_url)
            krow.addWidget(self.key_ed, 1)
            krow.addWidget(btn_show_k)
            krow.addWidget(btn_get_key)
            form.addRow("API-Key:", krow)

            self.url_ed = QLineEdit()
            form.addRow("Endpoint URL:", self.url_ed)

            self.free_guard_cb = QCheckBox("Strikt $0 (OpenRouter nur ':free'-Modelle)")
            self.free_guard_cb.setToolTip("Strikt kostenlos ($0-Schutz: Auf OpenRouter nur ':free'-Modelle mit Preislimit $0.00 erlauben)")
            form.addRow("Kostenschutz:", self.free_guard_cb)

            self.freq_cb = QComboBox()
            self.freq_cb.addItems(list(PROACTIVE_FREQS.keys()))
            form.addRow("KI-Depeschen:", self.freq_cb)

            self.toast_cb = QCheckBox("Depeschen als Benachrichtigung einblenden")
            self.toast_cb.setToolTip("Eingehende Depeschen als dezente Ecke-Einblendung im Spiel zeigen")
            form.addRow("Benachricht.:", self.toast_cb)

            self.debug_yesman_cb = QCheckBox("Debug-Modus (KI stimmt Vorschlägen zu)")
            self.debug_yesman_cb.setToolTip("Debug-Modus (100 % Überzeugungskraft: KI stimmt Vorschlägen grundsätzlich zu)")
            form.addRow("Debug-Modus:", self.debug_yesman_cb)

            self.hotkey_cb = QComboBox()
            self.hotkey_cb.addItems(HOTKEY_MODES)
            form.addRow("Konsolen-Hotkey:", self.hotkey_cb)

            grow = QHBoxLayout()
            self.game_dir_ed = QLineEdit()
            self.game_dir_ed.setPlaceholderText("(Auto-Erkennung über Steam)")
            btn_browse_g = QPushButton("Wählen")
            btn_browse_g.setFixedWidth(72)
            btn_browse_g.clicked.connect(lambda: self._browse_dir(self.game_dir_ed, "Vanilla HOI4 Ordner wählen"))
            grow.addWidget(self.game_dir_ed, 1)
            grow.addWidget(btn_browse_g)
            form.addRow("HOI4-Spielordner:", grow)

            drow = QHBoxLayout()
            self.docs_dir_ed = QLineEdit()
            self.docs_dir_ed.setPlaceholderText("(Auto-Erkennung über Paradox Dokumente)")
            btn_browse_d = QPushButton("Wählen")
            btn_browse_d.setFixedWidth(72)
            btn_browse_d.clicked.connect(lambda: self._browse_dir(self.docs_dir_ed, "HOI4 Dokumente-Ordner wählen"))
            drow.addWidget(self.docs_dir_ed, 1)
            drow.addWidget(btn_browse_d)
            form.addRow("HOI4-Dokumente:", drow)

            lay.addLayout(form)

            btns = QGridLayout()
            btns.setHorizontalSpacing(6)
            btns.setVerticalSpacing(6)
            self.test_api_btn = QPushButton("API-Verbindung testen")
            self.test_api_btn.clicked.connect(self._test_api)
            btn_redetect = QPushButton("Pfade neu erkennen")
            btn_redetect.clicked.connect(self._redetect_paths)
            btn_ollama = QPushButton("Lokales Ollama starten")
            btn_ollama.clicked.connect(self._start_ollama)
            btn_save = QPushButton("Einstellungen speichern")
            btn_save.setObjectName("PrimaryGoldBtn")
            btn_save.clicked.connect(self._save_tab5_settings)
            btns.addWidget(self.test_api_btn, 0, 0)
            btns.addWidget(btn_redetect, 0, 1)
            btns.addWidget(btn_ollama, 1, 0)
            btns.addWidget(btn_save, 1, 1)
            lay.addLayout(btns)

            self.api_test_lbl = QLabel("")
            self.api_test_lbl.setWordWrap(True)
            lay.addWidget(self.api_test_lbl)
            lay.addStretch(1)

            self.tabs.addTab(w, "KI-SETUP")

        # ---------------- LEFT DRAWER GEOMETRY, EDGE RESIZE, SOUNDS & VANILLA SLIDE ----------------
        def resizeEvent(self, ev) -> None:
            super().resizeEvent(ev)
            droot = getattr(self, "_drawer_root", None)
            if droot is not None and not getattr(self, "_sliding", False):
                droot.setGeometry(-6, 0, self.width() + 6, self.height())
            grip = getattr(self, "_edge_grip", None)
            if grip is not None:
                grip.setGeometry(max(0, self.width() - 6), 0, 6, self.height())
                grip.raise_()

        def _hoi4_or_screen_rect(self) -> tuple[int, int, int, int]:
            hoi = _get_hoi4_window_info()
            if hoi:
                if _is_hyprland():
                    return _get_monitor_rect(hoi.get("monitor"))
                return int(hoi["at"][0]), int(hoi["at"][1]), int(hoi["size"][0]), int(hoi["size"][1])
            scr = QApplication.primaryScreen().availableGeometry()
            return scr.x(), scr.y(), scr.width(), scr.height()

        def _drawer_geometry(self) -> tuple[int, int, int, int]:
            mx, my, mw, mh = self._hoi4_or_screen_rect()
            sc = _read_hoi4_gui_scale(self.docs_dir)
            top_offset = int(round(78 * sc))
            target_x = mx
            target_y = my + top_offset
            drawer_h = max(600, mh - top_offset)
            default_w = max(534, min(int(round(544 * sc)), int(mw * 0.44)))
            max_w = max(544, min(960, mw - 40))
            drawer_w = max(520, min(max_w, self._drawer_width or default_w))
            return target_x, target_y, drawer_w, drawer_h

        def _edge_mouse_press(self, ev) -> None:
            if ev.button() == Qt.MouseButton.LeftButton:
                self._edge_dragging = True
                self._edge_drag_start_x = int(ev.globalPosition().x())
                self._edge_drag_start_w = self.width()

        def _edge_mouse_move(self, ev) -> None:
            if self._edge_dragging and (ev.buttons() & Qt.MouseButton.LeftButton):
                _mx, _my, mw, _mh = self._hoi4_or_screen_rect()
                max_w = max(550, min(960, mw - 40))
                dx = int(ev.globalPosition().x()) - self._edge_drag_start_x
                new_w = max(520, min(max_w, self._edge_drag_start_w + dx))
                self._drawer_width = new_w
                self.resize(new_w, self.height())

        def _edge_mouse_release(self, ev) -> None:
            if ev.button() == Qt.MouseButton.LeftButton:
                self._edge_dragging = False
                self._drawer_width = self.width()
                target_x, target_y, drawer_w, drawer_h = self._drawer_geometry()
                if _is_hyprland() and self.isVisible():
                    _hypr_place_window("HOI4_COP_CABINET", target_x, target_y, drawer_w, drawer_h)

        def keyPressEvent(self, ev) -> None:
            if ev.key() == Qt.Key.Key_Escape:
                self.hide_to_game()
                return
            super().keyPressEvent(ev)

        def changeEvent(self, ev) -> None:
            super().changeEvent(ev)
            if ev.type() == QEvent.Type.ActivationChange and not self.isActiveWindow():
                self._check_vanilla_topbar_switch()

        def _check_vanilla_topbar_switch(self) -> None:
            if not self.isVisible() or self._hiding or self._sliding:
                return
            if (time.monotonic() - self._shown_at) < 0.45:
                return
            if not sys.platform.startswith("linux"):
                return
            hoi = _get_hoi4_window_info()
            if not hoi or "xid" not in hoi:
                return
            act = _x11_get_active_window()
            if act != int(hoi["xid"]):
                return
            pos = _x11_get_pointer_pos()
            if pos is None:
                return
            px, py = pos
            mx, my = int(hoi["at"][0]), int(hoi["at"][1])
            sc = _read_hoi4_gui_scale(self.docs_dir)
            if mx <= px < mx + int(round(674 * sc)) and my <= py <= my + int(round(82 * sc)):
                self.hide_to_game()

        def _hide_immediate(self) -> None:
            if self._slide_anim is not None:
                self._slide_anim.stop()
            self._sliding = False
            self._hiding = False
            self.topbar_btn.set_active(False)
            self.toast._auto_hide.stop()
            self.toast.hide()
            if self.isVisible():
                self.hide()
            self._drawer_root.setGeometry(-6, 0, self.width() + 6, self.height())

        def hide_to_game(self) -> None:
            if self._hiding or not self.isVisible():
                self.topbar_btn.set_active(False)
                return
            self._hiding = True
            self._sliding = True
            self.topbar_btn.set_active(False)
            self.sounds.play("close")
            if self._slide_anim is not None:
                self._slide_anim.stop()
            cur_w, cur_h = self.width(), self.height()
            start_off = self._drawer_root.x()

            anim = QVariantAnimation(self)
            anim.setDuration(300)
            anim.setStartValue(start_off)
            anim.setEndValue(-(cur_w + 6))
            anim.setEasingCurve(QEasingCurve.Type.InCubic)

            def _on_slide_step(val) -> None:
                self._drawer_root.setGeometry(int(val), 0, cur_w + 6, cur_h)
                self.update()

            def _finish_hide() -> None:
                self._sliding = False
                self._drawer_root.setGeometry(-6, 0, self.width() + 6, self.height())
                self._hiding = False
                self.topbar_btn.set_active(False)
                self.hide()
                _focus_hoi4_window()

            anim.valueChanged.connect(_on_slide_step)
            anim.finished.connect(_finish_hide)
            self._slide_anim = anim
            anim.start()

        def show_docked(self, tab_idx: int | None = None) -> None:
            sc_init = _read_hoi4_gui_scale(self.docs_dir)
            apply_hypr_overlay_rules(top_offset=int(round(78 * sc_init)))
            self._hiding = False
            self._shown_at = time.monotonic()
            if tab_idx is not None:
                self.tabs.setCurrentIndex(tab_idx)
            target_x, target_y, drawer_w, drawer_h = self._drawer_geometry()
            was_visible = self.isVisible()
            if self._slide_anim is not None:
                self._slide_anim.stop()
            self.setWindowOpacity(1.0)
            self.move(target_x, target_y)
            self.resize(drawer_w, drawer_h)
            if preview_out is None and _is_hyprland():
                _hypr_place_window("HOI4_COP_CABINET", target_x, target_y, drawer_w, drawer_h)

            hoi = _get_hoi4_window_info() if preview_out is None else None
            hoi_xid = int(hoi["xid"]) if hoi and "xid" in hoi else None
            sc = _read_hoi4_gui_scale(self.docs_dir)
            is_xcb = sys.platform.startswith("linux") and "xcb" in QGuiApplication.platformName().lower()

            if was_visible or preview_out is not None:
                self._sliding = False
                self._drawer_root.setGeometry(-6, 0, drawer_w + 6, drawer_h)
                if is_xcb and preview_out is None:
                    _x11_prepare_notification_type(int(self.winId()), hoi_xid)
                self.show()
                self.repaint()
                self.app.processEvents()
                if preview_out is None:
                    if _is_hyprland():
                        _hypr_place_window("HOI4_COP_CABINET", target_x, target_y, drawer_w, drawer_h)
                        QTimer.singleShot(
                            35,
                            lambda tx=target_x, ty=target_y: _hypr_place_window(
                                "HOI4_COP_CABINET", tx, ty, self.width(), self.height()
                            )
                            if self.isVisible()
                            else None,
                        )
                    attached = _attach_overlay_to_hoi4(self, is_toast=False)
                    if attached is not None:
                        self._attached_hoi_xid = attached
                    self.topbar_btn.set_active(True)
                    if hoi:
                        self.topbar_btn.sync_to_hoi4(int(hoi["at"][0]), int(hoi["at"][1]), sc, hoi_xid)
                    self.raise_()
                    self.activateWindow()
                grip = getattr(self, "_edge_grip", None)
                if grip is not None:
                    grip.raise_()
                return

            self._sliding = True
            self._drawer_root.setGeometry(-(drawer_w + 6), 0, drawer_w + 6, drawer_h)
            if is_xcb:
                _x11_prepare_notification_type(int(self.winId()), hoi_xid)

            self.show()
            self.repaint()
            self.app.processEvents()
            if _is_hyprland():
                _hypr_place_window("HOI4_COP_CABINET", target_x, target_y, drawer_w, drawer_h)
                QTimer.singleShot(
                    35,
                    lambda tx=target_x, ty=target_y: _hypr_place_window(
                        "HOI4_COP_CABINET", tx, ty, self.width(), self.height()
                    )
                    if self.isVisible()
                    else None,
                )
            attached = _attach_overlay_to_hoi4(self, is_toast=False)
            if attached is not None:
                self._attached_hoi_xid = attached
            self.topbar_btn.set_active(True)
            if hoi and "at" in hoi:
                self.topbar_btn.sync_to_hoi4(int(hoi["at"][0]), int(hoi["at"][1]), sc, hoi_xid)
            self.raise_()
            self.activateWindow()
            self.sounds.play("open")

            anim = QVariantAnimation(self)
            anim.setDuration(300)
            anim.setStartValue(-(drawer_w + 6))
            anim.setEndValue(-6)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)

            def _on_slide_in(val) -> None:
                self._drawer_root.setGeometry(int(val), 0, drawer_w + 6, drawer_h)
                self.update()

            def _finish_show() -> None:
                self._sliding = False
                self._drawer_root.setGeometry(-6, 0, self.width() + 6, self.height())
                self.update()
                grip = getattr(self, "_edge_grip", None)
                if grip is not None:
                    grip.raise_()

            anim.valueChanged.connect(_on_slide_in)
            anim.finished.connect(_finish_show)
            self._slide_anim = anim
            QTimer.singleShot(16, lambda a=anim: a.start() if self._slide_anim is a and not self._hiding else None)

        # ---------------- TAB 1 LOGIC ----------------
        def _typing_status_html(self, names: list[str], started_at: float) -> str:
            dots = "." * ((self._typing_step % 3) + 1)
            elapsed = time.monotonic() - started_at
            who = ", ".join(html.escape(n) for n in names[:4])
            if len(names) > 4:
                who += f" (+{len(names) - 4})"
            if len(names) > 1:
                action = f"tippen ihre Depeschen{dots}" if elapsed >= 2.2 else f"beraten sich{dots}"
            else:
                action = f"tippt eine Depesche{dots}" if elapsed >= 2.2 else f"denkt nach{dots}"
            icon = "✍" if elapsed >= 2.2 else "⏳"
            return f"<div style='color:#d4b465; margin-top:4px;'><i>{icon} {who} {action}</i></div>"

        def _on_typing_tick(self) -> None:
            if not self.thinking_partners and not self.thinking_groups:
                return
            self._typing_step = (self._typing_step + 1) % 3
            if self.partner in self.thinking_partners:
                self._load_thread_ui(self.partner)
            if self.current_group_id in self.thinking_groups:
                self._load_group_ui(self.current_group_id)

        def _select_partner(self, tag: str) -> None:
            t = _tag_clean(tag, "ITA")
            if t == self.player:
                return
            self.partner = t
            self.unread[t] = 0
            self.partner_flag_lbl.setPixmap(self.flags.get_pixmap(t, 38, 25))
            self.partner_hdr_lbl.setText(f"{self.db.leader_name(t)} ({t})")
            self.partner_hdr_lbl.setToolTip(self.db.leader_label(t))
            st = self.world_countries.get(t)
            if st:
                self.partner_stats_lbl.setText(f"Beziehung: {st['op']:+d} • Fab.: {st['ic']} • Divs: {st['divs']}")
            else:
                self.partner_stats_lbl.setText("Beziehung: — • Fab.: — • Divs: —")
            self._load_thread_ui(t)
            self._refresh_inbox_list()

        def _refresh_inbox_list(self) -> None:
            q = self.country_filter_ed.text().strip().lower()
            cur = self.partner
            self.inbox_list.blockSignals(True)
            self.inbox_list.clear()

            regional_priority = {
                "GER", "ITA", "ENG", "FRA", "SOV", "USA", "JAP",
                "YUG", "GRE", "BUL", "ROM", "HUN", "AUS", "CZE", "POL", "TUR", "SPR", "ALB",
            }
            if self.world_countries:
                all_tags = [t for t in self.world_countries.keys() if t != self.player]
            else:
                all_tags = [t for t in (set(self.threads.keys()) | regional_priority) if t != self.player and t in self.db.countries_de]
            all_tags.sort(
                key=lambda t: (
                    -(1 if self.unread.get(t, 0) > 0 else 0),
                    -(len(self.threads.get(t, []))),
                    -(int(self.world_countries.get(t, {}).get("war", 0))),
                    -(1 if (self.world_countries.get(t, {}).get("ally", 0) or self.world_countries.get(t, {}).get("subj", 0)) else 0),
                    -(int(self.world_countries.get(t, {}).get("major", 0))),
                    -(1 if t in regional_priority else 0),
                    self.db.country_label(t),
                )
            )

            selected_row = -1
            for t in all_tags:
                lbl = self.db.country_label(t)
                if q and q not in lbl.lower() and q != t.lower() and q not in self.db.leader_name(t).lower():
                    continue
                u = self.unread.get(t, 0)
                cnt = len(self.threads.get(t, []))
                if t in self.thinking_partners:
                    badge = " [Tippt...]"
                elif u > 0:
                    badge = f" [{u} NEU]"
                elif cnt > 0:
                    badge = f" [{cnt}]"
                else:
                    badge = ""
                item = QListWidgetItem(self.flags.get_icon(t), f"{lbl}{badge}")
                item.setData(Qt.ItemDataRole.UserRole, t)
                self.inbox_list.addItem(item)
                if t == cur:
                    selected_row = self.inbox_list.count() - 1
            if selected_row >= 0:
                self.inbox_list.setCurrentRow(selected_row)
            self.inbox_list.blockSignals(False)

        def _on_inbox_selected(self, cur, _prev) -> None:
            if cur is None:
                return
            t = cur.data(Qt.ItemDataRole.UserRole)
            if t and t != self.partner:
                self._select_partner(t)

        def _load_thread_ui(self, tag: str) -> None:
            self.chat_view.clear()
            hist = self.threads.get(tag, [])
            if not hist and tag not in self.thinking_partners:
                self.chat_view.append(
                    f"<span style='color:#b8b09c'><i>Direkte Leitung zu <b>{html.escape(self.db.leader_label(tag))}</b> bereit. "
                    f"Verfassen Sie eine Depesche von Staatsoberhaupt zu Staatsoberhaupt oder nutzen Sie 'Vorschläge'.</i></span>"
                )
            for h in hist:
                self._append_msg_html(h["role"], tag, h["text"], h.get("tag_badge", ""), is_html=bool(h.get("is_html", False)))
            if tag in self.thinking_partners:
                self.chat_view.append(
                    self._typing_status_html([self.db.leader_label(tag)], self.thinking_partners[tag])
                )
            cur = self.chat_view.textCursor()
            cur.clearSelection()
            self.chat_view.setTextCursor(cur)
            sb = self.chat_view.verticalScrollBar()
            sb.setValue(sb.maximum())

            deal = self.active_deals.get(tag)
            if deal and deal_has_clauses(deal):
                self.deal_preview.setPlainText(format_deal_german(deal, self.db))
                self.sign_btn.setEnabled(True)
            else:
                self.deal_preview.setPlainText("Kein aktiver Vertragsentwurf — offene diplomatische Unterredung.")
                self.sign_btn.setEnabled(False)

        def _append_msg_html(self, role: str, partner: str, text: str, badge: str = "", is_html: bool = False) -> None:
            body = text if is_html else html.escape(text).replace("\n", "<br>")
            if role == "player":
                self.chat_view.append(f"<b style='color:#93bad6'>{html.escape(self.db.leader_name(self.player))} ({self.player}):</b> {body}")
            elif role == "system":
                self.chat_view.append(f"<b style='color:#e6c465'>[Diplomatie]</b> {body}")
            else:
                col = "#90c97e" if badge == "accepted" else "#e6c465" if badge == "counter_offer" else "#d9b48f"
                disp_badge = STANCE_LABELS_DE.get(badge, badge)
                b_txt = f" [{disp_badge}]" if disp_badge else ""
                self.chat_view.append(f"<b style='color:{col}'>{html.escape(self.db.leader_label(partner))}{b_txt}:</b> {body}")
            cur = self.chat_view.textCursor()
            cur.clearSelection()
            self.chat_view.setTextCursor(cur)

        def _send_chat(self) -> None:
            txt = self.msg_ed.text().strip()
            if not txt:
                return
            self.sounds.play("send")
            self.msg_ed.clear()
            p, q = self.player, self.partner
            hist = self.threads.setdefault(q, [])
            hist.append({"role": "player", "text": txt})
            self.thinking_partners[q] = time.monotonic()
            self._load_thread_ui(q)
            self._refresh_inbox_list()
            self._update_hdr_status(f"{self.db.leader_name(q)} denkt nach...")

            st = self.world_countries.get(q, {})
            ctx = {
                "player": p,
                "partner": q,
                "date": self.world_ctx.get("date", "1936"),
                "threat": self.world_ctx.get("threat", 0.0),
                "opinion": st.get("op", 0),
                "war": st.get("war", 0),
                "p_ic": self.world_ctx.get("ic", 70),
                "p_divs": self.world_ctx.get("divs", 38),
                "t_ic": st.get("ic", 30),
                "t_divs": st.get("divs", 25),
                "surr": st.get("surr", 0.0),
                "offer_states": list(self.pending_states["offer"]),
                "demand_states": list(self.pending_states["demand"]),
                "claim_states": list(self.pending_states["claim"]),
            }

            def _on_ok(res: dict) -> None:
                self.thinking_partners.pop(q, None)
                self._update_hdr_status()
                stance = res["stance"]
                speech = res["speech"]
                self.threads.setdefault(q, []).append({"role": "partner", "text": speech, "tag_badge": stance})
                if res.get("is_error") and not self.msg_ed.text().strip():
                    self.msg_ed.setText(txt)
                if res.get("deal") and deal_has_clauses(res["deal"]):
                    self.active_deals[q] = res["deal"]
                else:
                    self.active_deals.pop(q, None)
                if self.partner == q:
                    self._load_thread_ui(q)
                    if res.get("deal") and deal_has_clauses(res["deal"]):
                        self.deal_preview.setPlainText(format_deal_german(res["deal"], self.db))
                        self.sign_btn.setEnabled(stance in ("accepted", "counter_offer"))
                else:
                    self.unread[q] = self.unread.get(q, 0) + 1
                self._refresh_inbox_list()

            def _on_err(err: str) -> None:
                self.thinking_partners.pop(q, None)
                self._update_hdr_status(f"Fehler: {err}")
                if not self.msg_ed.text().strip():
                    self.msg_ed.setText(txt)
                if self.partner == q:
                    self._load_thread_ui(q)
                self._refresh_inbox_list()

            wc_snap = dict(self.world_countries)
            sig = run_async(
                lambda: call_ai_negotiator(txt, ctx, list(hist), self.cfg, self.db, world_countries=wc_snap),
                _on_ok,
                _on_err,
            )
            self._workers.append(sig)

        def _run_brainstorm(self) -> None:
            p, q = self.player, self.partner
            st = self.world_countries.get(q, {})
            ctx = {
                "player": p,
                "partner": q,
                "war": st.get("war", 0),
                "opinion": st.get("op", 0),
                "ic": self.world_ctx.get("ic", 70),
                "p_ic": self.world_ctx.get("ic", 70),
                "t_ic": st.get("ic", 30),
                "t_divs": st.get("divs", 25),
            }
            self.brain_btn.setEnabled(False)

            def _on_ok(sugs: list[str]) -> None:
                self.brain_btn.setEnabled(True)
                for idx, sb in enumerate(self.sug_btns):
                    if idx < len(sugs):
                        sb.setProperty("full_text", sugs[idx])
                        sb.setText(f"Vorschlag {idx + 1}")
                        sb.setToolTip(sugs[idx])
                        sb.setVisible(True)
                    else:
                        sb.setVisible(False)

            wc_snap = dict(self.world_countries)
            sig = run_async(
                lambda: call_ai_brainstorm(ctx, self.threads.get(q, []), self.cfg, self.db, world_countries=wc_snap),
                _on_ok,
                lambda _e: self.brain_btn.setEnabled(True),
            )
            self._workers.append(sig)

        def _use_suggestion(self) -> None:
            btn = self.sender()
            if isinstance(btn, QPushButton):
                self.msg_ed.setText(str(btn.property("full_text") or ""))
                self.msg_ed.setFocus()

        def _sign_current_deal(self) -> None:
            deal = self.active_deals.get(self.partner)
            if not deal or not deal_has_clauses(deal):
                return
            try:
                script = compile_hoi4_effect(deal, self.db)
                status = inject_hoi4_run_file(script, self.docs_dir, cfg=self.cfg, hide_overlay_cb=self._hide_for_exec)
                self.threads.setdefault(self.partner, []).append({"role": "system", "text": status})
                if status.startswith("✓"):
                    self.active_deals.pop(self.partner, None)
                    self.sign_btn.setEnabled(False)
                self._load_thread_ui(self.partner)
                self.show_docked(0)
            except Exception as exc:
                self._append_msg_html("system", self.partner, f"Fehler: {exc}")

        # ---------------- TAB 2 LOGIC (CUSTOM GROUPS & CONFERENCES) ----------------
        def _current_group(self) -> dict:
            for g in self.groups:
                if g["id"] == self.current_group_id:
                    return g
            if not self.groups:
                self.groups = default_groups()
            self.current_group_id = self.groups[0]["id"]
            return self.groups[0]

        def _refresh_group_list(self) -> None:
            self.group_list.blockSignals(True)
            self.group_list.clear()
            selected_row = 0
            for idx, g in enumerate(self.groups):
                members_txt = ", ".join(g["members"])
                cnt = len(g.get("history", []))
                badge = " [Tippt...]" if g["id"] in self.thinking_groups else (f" [{cnt}]" if cnt > 0 else "")
                item = QListWidgetItem(f"{g['name']}{badge}\n({members_txt})")
                item.setData(Qt.ItemDataRole.UserRole, g["id"])
                self.group_list.addItem(item)
                if g["id"] == self.current_group_id:
                    selected_row = idx
            if self.group_list.count() > 0:
                self.group_list.setCurrentRow(selected_row)
            self.group_list.blockSignals(False)

        def _on_group_selected(self, cur, _prev) -> None:
            if cur is None:
                return
            gid = cur.data(Qt.ItemDataRole.UserRole)
            if gid and gid != self.current_group_id:
                self.current_group_id = gid
                self._load_group_ui(gid)

        def _load_group_ui(self, gid: str) -> None:
            g = self._current_group()
            self.group_hdr_lbl.setText(g["name"])
            m_lbls = [f"{self.db.leader_name(t)} ({t})" for t in g["members"] if t != self.player]
            self.group_members_lbl.setText(" • ".join(m_lbls))
            self.summit_chat.clear()
            hist = g.get("history", [])
            if not hist and gid not in self.thinking_groups:
                self.summit_chat.append(
                    f"<span style='color:#b8b09c'><i>Konferenzgruppe <b>{html.escape(g['name'])}</b> bereit. "
                    f"Teilnehmer: {html.escape(', '.join(self.db.leader_label(t) for t in g['members']))}.</i></span>"
                )
            for h in hist:
                role = h["role"]
                if role == "player":
                    self.summit_chat.append(f"<b style='color:#93bad6'>Vorsitz {html.escape(self.db.leader_name(self.player))} ({self.player}):</b> {h['text']}")
                elif role == "system":
                    self.summit_chat.append(f"<b style='color:#90c97e'>[Ratifizierung]</b> {h['text']}")
                else:
                    self.summit_chat.append(f"<b style='color:#e6c465'>{html.escape(self.db.leader_label(role))}:</b> {h['text']}")
            if gid in self.thinking_groups:
                names = [self.db.leader_name(t) for t in g["members"] if t != self.player]
                self.summit_chat.append(self._typing_status_html(names, self.thinking_groups[gid]))
            cur = self.summit_chat.textCursor()
            cur.clearSelection()
            self.summit_chat.setTextCursor(cur)
            sb = self.summit_chat.verticalScrollBar()
            sb.setValue(sb.maximum())

            tr = g.get("treaty")
            if tr and summit_has_clauses(tr):
                self.summit_deal_ed.setPlainText(format_summit_german(tr, self.db))
                self.summit_exec_btn.setEnabled(True)
            else:
                self.summit_deal_ed.setPlainText("Noch keine konkreten Vertragsklauseln im Konferenzentwurf.")
                self.summit_exec_btn.setEnabled(False)

        def _create_group(self) -> None:
            ex_tags = set(self.world_countries.keys()) if self.world_countries else None
            dlg = GroupEditorDialog(self.db, self.flags, self.skin, self.player, existing=None, existing_tags=ex_tags, parent=self)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                name, members = dlg.result_group()
                new_g = {"id": uuid.uuid4().hex[:8], "name": name, "members": members, "history": [], "treaty": None}
                self.groups.append(new_g)
                self.current_group_id = new_g["id"]
                save_groups(self.groups)
                self._refresh_group_list()
                self._load_group_ui(new_g["id"])

        def _edit_group(self) -> None:
            g = self._current_group()
            ex_tags = set(self.world_countries.keys()) if self.world_countries else None
            dlg = GroupEditorDialog(self.db, self.flags, self.skin, self.player, existing=g, existing_tags=ex_tags, parent=self)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                name, members = dlg.result_group()
                g["name"] = name
                g["members"] = members
                save_groups(self.groups)
                self._refresh_group_list()
                self._load_group_ui(g["id"])

        def _delete_group(self) -> None:
            if len(self.groups) <= 1:
                return
            g = self._current_group()
            self.groups = [x for x in self.groups if x["id"] != g["id"]]
            self.current_group_id = self.groups[0]["id"]
            save_groups(self.groups)
            self._refresh_group_list()
            self._load_group_ui(self.current_group_id)

        def _send_summit(self) -> None:
            txt = self.summit_msg_ed.text().strip()
            if not txt:
                return
            self.summit_msg_ed.clear()
            g = self._current_group()
            gid = g["id"]
            parts = [t for t in g["members"] if t != self.player]
            g.setdefault("history", []).append({"role": "player", "text": txt})
            self.thinking_groups[gid] = time.monotonic()
            self._load_group_ui(gid)
            self._refresh_group_list()

            def _on_ok(res: dict) -> None:
                self.thinking_groups.pop(gid, None)
                for sp in res["speeches"]:
                    g.setdefault("history", []).append({"role": sp["tag"], "text": sp["speech"]})
                if res.get("is_error") and not self.summit_msg_ed.text().strip():
                    self.summit_msg_ed.setText(txt)
                g["treaty"] = res["treaty"]
                save_groups(self.groups)
                if self.current_group_id == gid:
                    self._load_group_ui(gid)
                self._refresh_group_list()

            def _on_err(err: str) -> None:
                self.thinking_groups.pop(gid, None)
                g.setdefault("history", []).append({"role": "system", "text": f"Fehler: {err}"})
                if not self.summit_msg_ed.text().strip():
                    self.summit_msg_ed.setText(txt)
                if self.current_group_id == gid:
                    self._load_group_ui(gid)
                self._refresh_group_list()

            wc_snap = dict(self.world_countries)
            wctx_snap = dict(self.world_ctx)
            hist_snap = list(g["history"])
            sig = run_async(
                lambda: call_ai_summit(parts, txt, wctx_snap, hist_snap, self.cfg, self.db, world_countries=wc_snap),
                _on_ok,
                _on_err,
            )
            self._workers.append(sig)

        def _execute_summit(self) -> None:
            g = self._current_group()
            tr = g.get("treaty")
            if not tr or not summit_has_clauses(tr):
                return
            script = compile_summit_effect(tr, self.player, self.db)
            status = inject_hoi4_run_file(script, self.docs_dir, cfg=self.cfg, hide_overlay_cb=self._hide_for_exec)
            g.setdefault("history", []).append({"role": "system", "text": status})
            if status.startswith("✓"):
                g["treaty"] = None
            save_groups(self.groups)
            self._load_group_ui(g["id"])
            self.show_docked(1)

        # ---------------- TAB 3 LOGIC (FREE DIRECTIVE) ----------------
        def _eval_directive(self) -> None:
            prompt = self.dir_prompt_ed.toPlainText().strip()
            if not prompt:
                return
            self.dir_eval_btn.setEnabled(False)
            self.dir_result_view.setPlainText("Spielleiter prüft Durchführbarkeit & Kosten...")

            def _on_ok(res: dict) -> None:
                self.dir_eval_btn.setEnabled(True)
                self.active_directive = res
                self.dir_result_view.setHtml(
                    f"<b style='color:#ebd392'>{res['title']}</b><br><br>"
                    f"{res['narrative']}<br><br>"
                    "<b style='color:#90c97e'>Geplante Effekte:</b><br>"
                    + format_directive_german(res["effects"], self.db).replace("\n", "<br>")
                )
                self.dir_exec_btn.setEnabled(True)

            sig = run_async(
                lambda: call_ai_directive(prompt, self.world_ctx, self.cfg, self.db),
                _on_ok,
                lambda err: (self.dir_eval_btn.setEnabled(True), self.dir_result_view.setPlainText(f"Fehler: {err}")),
            )
            self._workers.append(sig)

        def _execute_directive(self) -> None:
            if not self.active_directive:
                return
            script = compile_directive_effect(self.active_directive["effects"], self.player, self.db)
            status = inject_hoi4_run_file(script, self.docs_dir, cfg=self.cfg, hide_overlay_cb=self._hide_for_exec)
            self.dir_result_view.append(f"<br><b style='color:#e6c465'>{status}</b>")
            if status.startswith("✓"):
                self.dir_exec_btn.setEnabled(False)
            self.show_docked(2)

        # ---------------- TAB 4 LOGIC (VERTRAGSWERK) ----------------
        def _search_builder_states(self, txt: str) -> None:
            self.st_combo.clear()
            for h in self.db.search_states(txt, limit=18):
                self.st_combo.addItem(f"{h.sid}: {h.name_de} ({h.owner})", h.sid)

        def _add_builder_state(self, side: str) -> None:
            sid = self.st_combo.currentData()
            if not sid:
                return
            key = "offer" if side == "give" else "claim" if side == "claim" else "demand"
            if sid not in self.pending_states[key]:
                self.pending_states[key].append(sid)
            self._update_builder_states_lbl()

        def _clear_builder_states(self) -> None:
            self.pending_states = {"offer": [], "demand": [], "claim": []}
            self._update_builder_states_lbl()

        def _start_map_pick(self) -> None:
            self._update_hdr_status("Staaten auf Karte markieren (+ Angebot / + Forderung / + Anspruch)...")
            self.hide_to_game()

        def _update_builder_states_lbl(self) -> None:
            o_txt = ", ".join(self.db.state_label(s) for s in self.pending_states["offer"]) or "-"
            d_txt = ", ".join(self.db.state_label(s) for s in self.pending_states["demand"]) or "-"
            c_txt = ", ".join(self.db.state_label(s) for s in self.pending_states["claim"]) or "-"
            self.builder_states_lbl.setText(
                f"Angebot ({len(self.pending_states['offer'])}): {o_txt}  |  "
                f"Forderung ({len(self.pending_states['demand'])}): {d_txt}  |  "
                f"Claims ({len(self.pending_states['claim'])}): {c_txt}"
            )
            parts: list[str] = []
            if self.pending_states["offer"]:
                parts.append("Angebot: " + ", ".join(self.db.state_label(s) for s in self.pending_states["offer"]))
            if self.pending_states["demand"]:
                parts.append("Forderung: " + ", ".join(self.db.state_label(s) for s in self.pending_states["demand"]))
            if self.pending_states["claim"]:
                parts.append("Ansprüche: " + ", ".join(self.db.state_label(s) for s in self.pending_states["claim"]))
            has_any = bool(parts)
            if hasattr(self, "tab1_map_states_bar"):
                self.tab1_map_states_lbl.setText(" • ".join(parts) if has_any else "")
                self.tab1_map_states_bar.setVisible(has_any)

        def _send_builder_to_chat(self) -> None:
            deal = sanitize_deal(
                {
                    "player": self.player,
                    "partner": self.partner,
                    "give_states": self.pending_states["offer"],
                    "take_states": self.pending_states["demand"],
                    "claim_states": self.pending_states["claim"],
                    "give_civs": self.sb_give_civs.value(),
                    "take_civs": self.sb_take_civs.value(),
                    "give_infantry": self.sb_give_inf.value(),
                    "give_support": self.sb_give_sup.value(),
                    "give_artillery": self.sb_give_art.value(),
                    "give_fuel": self.sb_give_fuel.value(),
                    "give_pp": self.sb_give_pp.value(),
                    "non_aggression_pact": self.cb_nap.isChecked(),
                    "military_access": self.cb_acc.isChecked(),
                    "alliance": self.cb_fac.isChecked(),
                    "join_war": self.cb_war.isChecked(),
                    "white_peace": self.cb_wp.isChecked(),
                    "guarantee": self.cb_guar.isChecked(),
                    "embargo": self.cb_embargo.isChecked(),
                    "leave_faction": self.cb_leave_fac.isChecked(),
                    "declare_war": self.cb_declare_war.isChecked(),
                    "release_subject": self.cb_release_subj.isChecked(),
                    "puppet": self.cb_pup.isChecked(),
                    "become_puppet": self.cb_become_pup.isChecked(),
                    "puppet_level": self.cb_pup_lvl.currentData(),
                    "annex": self.cb_annex.isChecked(),
                },
                self.db,
                self.player,
                self.partner,
            )
            self.tabs.setCurrentIndex(0)
            if deal_has_clauses(deal):
                self.active_deals[self.partner] = deal
                self.deal_preview.setPlainText(format_deal_german(deal, self.db))
                self.sign_btn.setEnabled(True)
            self.msg_ed.setText("Ich unterbreite Ihnen diesen Vertragsentwurf. Stimmen Sie den Bedingungen zu?")
            self._send_chat()

        # ---------------- TAB 5 LOGIC (SETTINGS & PATHS) ----------------
        def _browse_dir(self, ed: QLineEdit, title: str) -> None:
            chosen = QFileDialog.getExistingDirectory(self, title, ed.text() or str(Path.home()))
            if chosen:
                ed.setText(chosen)

        def _redetect_paths(self) -> None:
            self.cfg["hoi4_game_dir"] = ""
            self.cfg["hoi4_docs_dir"] = ""
            self.game_dir, self.docs_dir = resolve_hoi4_paths(self.cfg)
            self.game_log = (self.docs_dir / "logs" / "game.log") if self.docs_dir else None
            self.game_dir_ed.setText(str(self.game_dir or ""))
            self.docs_dir_ed.setText(str(self.docs_dir or ""))
            self.db = WorldDB(game_dir=self.game_dir, mod_dir=MOD_DIR)
            self.skin = ClausewitzSkin(self.game_dir)
            self.flags = FlagCache(self.game_dir, self.db, self.skin)
            self._refresh_inbox_list()
            self.api_test_lbl.setText(f"Pfade neu erkannt: Spiel={self.game_dir} | Dokumente={self.docs_dir}")

        def _sync_debug_controls(self, enabled: bool) -> None:
            val = bool(enabled)
            if hasattr(self, "debug_yesman_cb"):
                self.debug_yesman_cb.blockSignals(True)
                self.debug_yesman_cb.setChecked(val)
                self.debug_yesman_cb.blockSignals(False)
            if hasattr(self, "btn_debug_toggle"):
                self.btn_debug_toggle.blockSignals(True)
                self.btn_debug_toggle.setChecked(val)
                self.btn_debug_toggle.setText("Debug: 100%" if val else "Debug")
                self.btn_debug_toggle.blockSignals(False)

        def _on_debug_toggle_changed(self, checked: bool) -> None:
            self.cfg["debug_yesman"] = bool(checked)
            self._sync_debug_controls(bool(checked))
            save_settings(self.cfg)

        def _populate_model_presets(self, prov: str, cur_model: str = "") -> None:
            self.model_ed.blockSignals(True)
            self.model_ed.clear()
            presets = list(PROVIDER_MODEL_PRESETS.get(prov, [DEFAULT_MODELS.get(prov, "gpt-4o-mini")]))
            if prov == "Local Ollama (127.0.0.1:11434)":
                live_omods = [m for m in _list_ollama_models(timeout=0.4) if "rp-bot" not in m.lower()]
                for m in reversed(live_omods):
                    if m not in presets:
                        presets.insert(0, m)
                if (not cur_model or cur_model == DEFAULT_MODELS[prov]) and live_omods:
                    cur_model = _pick_best_ollama_model(live_omods) or cur_model
            if cur_model and cur_model not in presets:
                presets.insert(0, cur_model)
            self.model_ed.addItems(presets)
            if cur_model:
                self.model_ed.setText(cur_model)
            self.model_ed.blockSignals(False)

        def _apply_cfg_to_tab5(self) -> None:
            p = self.cfg.get("provider", PROVIDERS[0])
            self.prov_cb.blockSignals(True)
            if p in PROVIDERS:
                self.prov_cb.setCurrentText(p)
            self.prov_cb.blockSignals(False)
            self._populate_model_presets(self.prov_cb.currentText(), self.cfg.get("model", ""))
            self.key_ed.setText(self.cfg.get("api_key", ""))
            self.url_ed.setText(self.cfg.get("custom_url", ""))
            self.free_guard_cb.setChecked(bool(self.cfg.get("strict_free_only", True)))
            pf = self.cfg.get("proactive_freq", "Normal (alle 4 Wochen)")
            if pf in PROACTIVE_FREQS:
                self.freq_cb.setCurrentText(pf)
            self.toast_cb.setChecked(bool(self.cfg.get("show_toast", True)))
            self._sync_debug_controls(bool(self.cfg.get("debug_yesman", False)))
            hk = self.cfg.get("console_hotkey", HOTKEY_MODES[0])
            if hk in HOTKEY_MODES:
                self.hotkey_cb.setCurrentText(hk)
            self.game_dir_ed.setText(self.cfg.get("hoi4_game_dir", "") or str(self.game_dir or ""))
            self.docs_dir_ed.setText(self.cfg.get("hoi4_docs_dir", "") or str(self.docs_dir or ""))

        def _open_provider_key_url(self) -> None:
            prov = self.prov_cb.currentText()
            url = FREE_KEY_URLS.get(prov, "https://console.groq.com/keys")
            QDesktopServices.openUrl(QUrl(url))
            self.api_test_lbl.setText(f"Key-Seite für {prov} geöffnet: {url}")

        def _on_prov_changed(self, p: str) -> None:
            def_m = DEFAULT_MODELS.get(p, "")
            self._populate_model_presets(p, def_m)
            if p in DEFAULT_URLS:
                self.url_ed.setText(DEFAULT_URLS[p])

        def _save_tab5_settings(self) -> None:
            self.cfg["provider"] = self.prov_cb.currentText()
            self.cfg["model"] = self.model_ed.text().strip()
            self.cfg["api_key"] = self.key_ed.text().strip()
            self.cfg["custom_url"] = self.url_ed.text().strip()
            self.cfg["strict_free_only"] = self.free_guard_cb.isChecked()
            self.cfg["proactive_freq"] = self.freq_cb.currentText()
            self.cfg["show_toast"] = self.toast_cb.isChecked()
            self.cfg["debug_yesman"] = self.debug_yesman_cb.isChecked()
            self._sync_debug_controls(self.cfg["debug_yesman"])
            self.cfg["console_hotkey"] = self.hotkey_cb.currentText()
            self.cfg["hoi4_game_dir"] = self.game_dir_ed.text().strip()
            self.cfg["hoi4_docs_dir"] = self.docs_dir_ed.text().strip()
            save_settings(self.cfg)
            self.game_dir, self.docs_dir = resolve_hoi4_paths(self.cfg)
            self.game_log = (self.docs_dir / "logs" / "game.log") if self.docs_dir else None
            self.api_test_lbl.setText("Einstellungen sicher unter 0600-Rechten gespeichert.")
            self._update_hdr_status()

        def _test_api(self) -> None:
            self._save_tab5_settings()
            self.test_api_btn.setEnabled(False)
            self.api_test_lbl.setText("Teste Verbindung...")

            def _on_ok(res: tuple[bool, str]) -> None:
                self.test_api_btn.setEnabled(True)
                _ok, msg = res
                self.api_test_lbl.setText(msg)

            sig = run_async(lambda: test_api_connection(self.cfg), _on_ok)
            self._workers.append(sig)

        def _start_ollama(self) -> None:
            if not shutil.which("ollama"):
                self.api_test_lbl.setText("Ollama Binary nicht im PATH gefunden.")
                return
            self.api_test_lbl.setText("Starte lokales CUDA-Ollama und synchronisiere Modelle...")

            def _on_ready(mods: list[str]) -> None:
                if mods:
                    best = _pick_best_ollama_model(mods) or mods[0]
                    self.api_test_lbl.setText(f"Ollama bereit ({len(mods)} Modelle, empfohlen: {best}).")
                    if self.prov_cb.currentText() == "Local Ollama (127.0.0.1:11434)":
                        self._populate_model_presets("Local Ollama (127.0.0.1:11434)", self.model_ed.text().strip())
                else:
                    self.api_test_lbl.setText("`ollama serve` gestartet, aber noch kein Modell gefunden (z. B. `ollama pull qwen2.5:7b-instruct`).")

            sig = run_async(lambda: _ensure_local_ollama_ready(auto_start=True), _on_ready)
            self._workers.append(sig)

        # ---------------- PROACTIVE DISPATCHES + GAME.LOG DAEMON LOOP ----------------
        def _hide_for_exec(self) -> None:
            self.hide()
            self.toast.hide()
            self.app.processEvents()

        def _open_from_toast(self, sender_tag: str) -> None:
            self._select_partner(sender_tag)
            self.show_docked(0)

        def _trigger_proactive_dispatch_manual(self) -> None:
            self._spawn_proactive_dispatch(forced_sender=None, manual=True)

        def _spawn_proactive_dispatch(self, forced_sender: str | None = None, manual: bool = False) -> None:
            self.last_proactive_ts = time.monotonic()

            def _on_ok(d: dict) -> None:
                if d.get("is_error"):
                    if manual:
                        err_txt = str(d.get("speech") or d.get("subject") or "KI-API Fehler")
                        self._update_hdr_status(err_txt[:85])
                        self.threads.setdefault(self.partner, []).append({"role": "system", "text": err_txt})
                        self._load_thread_ui(self.partner)
                    return
                sender = d["sender"]
                self.recent_proactive.append(sender)
                if len(self.recent_proactive) > 6:
                    self.recent_proactive = self.recent_proactive[-6:]
                msg_txt = f"<b>Betreff: {html.escape(d['subject'])}</b><br>{html.escape(d['speech']).replace(chr(10), '<br>')}"
                self.threads.setdefault(sender, []).append(
                    {"role": "partner", "text": msg_txt, "tag_badge": "Depesche", "is_html": True}
                )
                if d.get("deal") and deal_has_clauses(d["deal"]):
                    self.active_deals[sender] = d["deal"]
                if not (self.isVisible() and self.partner == sender):
                    self.unread[sender] = self.unread.get(sender, 0) + 1
                    if self.cfg.get("show_toast", True) and (_get_hoi4_window_info() is not None or self.isVisible()):
                        self.toast.show_dispatch(sender, self.db.country_label(sender), d["subject"], d["speech"])
                if self.partner == sender:
                    self._load_thread_ui(sender)
                self._refresh_inbox_list()

            sig = run_async(
                lambda: generate_proactive_dispatch(
                    dict(self.world_ctx),
                    dict(self.world_countries),
                    list(self.recent_proactive),
                    self.cfg,
                    self.db,
                    forced_sender=forced_sender,
                ),
                _on_ok,
            )
            self._workers.append(sig)

        def _hot_reload(self) -> None:
            try:
                self.poll_timer.stop()
                self.typing_timer.stop()
            except Exception:
                pass
            re_show = self.isVisible()
            if lock_fd is not None:
                try:
                    os.close(lock_fd)
                except OSError:
                    pass
            args = [sys.executable, str(self._script_path), "--daemon"]
            if watch_mode:
                args.append("--watch")
            if re_show:
                args.append("--show")
            os.execv(sys.executable, args)

        def _tick_poll(self) -> None:
            if watch_mode:
                try:
                    cur_mt = self._script_path.stat().st_mtime
                    if cur_mt > self._script_mtime + 0.05:
                        self._hot_reload()
                        return
                except OSError:
                    pass

            hoi = _get_hoi4_window_info() if preview_out is None else None
            is_xcb = sys.platform.startswith("linux") and "xcb" in QGuiApplication.platformName().lower()
            hoi_xid = int(hoi["xid"]) if (hoi and "xid" in hoi) else None
            if hoi:
                self._saw_hoi4 = True
                if is_xcb and hoi_xid is not None and _x11_is_window_hidden(hoi_xid):
                    self._hide_immediate()
                    self.topbar_btn.hide()
                    hoi = None
                    hoi_xid = None
            elif self._saw_hoi4:
                self._hide_immediate()
                self.topbar_btn.hide()
                self._attached_hoi_xid = None
                self._saw_hoi4 = False
                if not daemon_mode:
                    self.poll_timer.stop()
                    self.typing_timer.stop()
                    self.app.quit()
                    return
            else:
                self.topbar_btn.hide()

            if self.isVisible() and not self._hiding:
                self._check_vanilla_topbar_switch()

            is_open = bool(self.isVisible() and not self._hiding)
            self.topbar_btn.set_active(is_open)
            if hoi and preview_out is None:
                if is_open and hoi_xid is not None and hoi_xid != self._attached_hoi_xid:
                    att = _attach_overlay_to_hoi4(self, is_toast=False)
                    if att is not None:
                        self._attached_hoi_xid = att
                if "at" in hoi:
                    self.topbar_btn.sync_to_hoi4(int(hoi["at"][0]), int(hoi["at"][1]), _read_hoi4_gui_scale(self.docs_dir), hoi_xid)

            if IPC_CMD_FILE.exists():
                try:
                    cmd = IPC_CMD_FILE.read_text(encoding="utf-8", errors="ignore").strip()
                    IPC_CMD_FILE.unlink(missing_ok=True)
                    if "QUIT" in cmd:
                        self.topbar_btn.hide()
                        self.toast.hide()
                        self.poll_timer.stop()
                        self.typing_timer.stop()
                        self.app.quit()
                        return
                    elif "RELOAD" in cmd:
                        self._hot_reload()
                        return
                    elif "HIDE" in cmd:
                        self.hide_to_game()
                    elif "TOGGLE" in cmd:
                        if self.isVisible():
                            self.hide_to_game()
                        else:
                            self.show_docked()
                    elif cmd.startswith("TAB:"):
                        try:
                            tidx = int(cmd.split(":", 1)[1].strip())
                            self.show_docked(tidx)
                        except ValueError:
                            self.show_docked()
                    elif "SHOW" in cmd:
                        self.show_docked()
                except Exception:
                    pass

            if not self.game_log or not self.game_log.exists():
                self.game_dir, self.docs_dir = resolve_hoi4_paths(self.cfg)
                if self.docs_dir:
                    cand = self.docs_dir / "logs" / "game.log"
                    if cand.exists():
                        self.game_log = cand
                        self.log_inode = 0
                        self.log_pos = 0
            if not self.game_log or not self.game_log.exists():
                return
            st = self.game_log.stat()
            if st.st_ino != self.log_inode or st.st_size < self.log_pos:
                self.log_inode = st.st_ino
                self.log_pos = 0
            if st.st_size == self.log_pos:
                return
            with self.game_log.open("r", encoding="utf-8", errors="ignore") as f:
                f.seek(self.log_pos)
                chunk = f.read()
                self.log_pos = f.tell()

            refresh_list = False
            for line in chunk.splitlines():
                if "<<COP_SESSION_START>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    self.player = _tag_clean(kv.get("player"), "GER")
                    self.hdr_flag.setPixmap(self.flags.get_pixmap(self.player, 30, 19))
                    self.tick_count = 0
                    self._last_world_tick_date = ""
                    self._seen_world_events.clear()
                    self._update_hdr_status()
                elif "<<COP_COUNTRY_STATUS>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    tg = _tag_clean(kv.get("tag"), "")
                    if tg:
                        if kv.get("name"):
                            if self.db.set_country_name(tg, kv["name"]):
                                refresh_list = True
                        if kv.get("leader"):
                            self.db.set_country_leader(tg, kv["leader"])
                        gov_code = int(float(kv.get("gov", 0)))
                        if gov_code in GOV_ID_MAP:
                            if self.db.set_country_ideology(tg, GOV_ID_MAP[gov_code]):
                                self.flags.invalidate(tg)
                                refresh_list = True
                        entry = {
                            "op": int(float(kv.get("op", 0))),
                            "war": int(float(kv.get("war", 0))),
                            "ally": int(float(kv.get("ally", 0))),
                            "subj": int(float(kv.get("subj", 0))),
                            "major": int(float(kv.get("major", 0))),
                            "ic": int(float(kv.get("ic", 0))),
                            "mil": int(float(kv.get("mil", 0))),
                            "civ": int(float(kv.get("civ", 0))),
                            "divs": int(float(kv.get("divs", 0))),
                            "surr": float(kv.get("surr", 0.0) or 0.0),
                        }
                        if self._syncing_countries is not None:
                            self._syncing_countries[tg] = entry
                        if tg not in self.world_countries:
                            refresh_list = True
                        self.world_countries[tg] = entry
                        if tg == self.partner:
                            st_c = self.world_countries[tg]
                            self.partner_flag_lbl.setPixmap(self.flags.get_pixmap(tg, 38, 25))
                            self.partner_hdr_lbl.setText(f"{self.db.leader_name(tg)} ({tg})")
                            self.partner_hdr_lbl.setToolTip(self.db.leader_label(tg))
                            self.partner_stats_lbl.setText(
                                f"Beziehung: {st_c['op']:+d} • Fab.: {st_c['ic']} • Divs: {st_c['divs']}"
                            )
                elif "<<COP_WORLD_SYNC_DONE>>|" in line:
                    if self._syncing_countries is not None:
                        if set(self._syncing_countries.keys()) != set(self.world_countries.keys()):
                            refresh_list = True
                        self.world_countries = dict(self._syncing_countries)
                        self._syncing_countries = None
                elif "<<COP_WORLD_TICK>>|" in line:
                    self._syncing_countries = {}
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    self.player = _tag_clean(kv.get("player"), self.player)
                    if kv.get("pname"):
                        self.db.set_country_name(self.player, kv["pname"])
                    if kv.get("leader"):
                        self.db.set_country_leader(self.player, kv["leader"])
                    p_gov = int(float(kv.get("gov", 0)))
                    if p_gov in GOV_ID_MAP:
                        self.db.set_country_ideology(self.player, GOV_ID_MAP[p_gov])
                    self.world_ctx = {
                        "player": self.player,
                        "date": kv.get("date", "1936"),
                        "threat": float(kv.get("threat", 0.0) or 0.0),
                        "war": int(float(kv.get("war", 0))),
                        "ic": int(float(kv.get("ic", 0))),
                        "mil": int(float(kv.get("mil", 0))),
                        "civ": int(float(kv.get("civ", 0))),
                        "divs": int(float(kv.get("divs", 0))),
                        "pp": int(float(kv.get("pp", 0))),
                        "surr": float(kv.get("surr", 0.0) or 0.0),
                    }
                    self._update_hdr_status()
                    cur_date = kv.get("date", "").strip()
                    date_advanced = bool(cur_date and self._last_world_tick_date and cur_date != self._last_world_tick_date)
                    if cur_date:
                        self._last_world_tick_date = cur_date
                    if date_advanced:
                        self.tick_count += 1
                        freq_n = PROACTIVE_FREQS.get(self.cfg.get("proactive_freq", "Normal (alle 4 Wochen)"), 4)
                        if freq_n > 0 and self.tick_count % freq_n == 0 and (time.monotonic() - self.last_proactive_ts) > 240:
                            self._spawn_proactive_dispatch(forced_sender=None, manual=False)
                elif "<<COP_WORLD_EVENT>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    actor = _tag_clean(kv.get("actor") or kv.get("winner"), "")
                    ev_date = kv.get("date", self.world_ctx.get("date", ""))
                    ev_key = (actor, ev_date)
                    if actor and actor != self.player and ev_key not in self._seen_world_events:
                        self._seen_world_events.add(ev_key)
                        if (time.monotonic() - self.last_proactive_ts) > 240:
                            self._spawn_proactive_dispatch(forced_sender=actor, manual=False)
                elif "<<COP_MAP_STATE>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    side = kv.get("side")
                    mode = kv.get("mode")
                    try:
                        sid = int(kv.get("id", "0"))
                    except ValueError:
                        sid = 0
                    if side in ("offer", "demand", "claim") and sid in self.db.states:
                        arr = self.pending_states[side]
                        if mode == "toggle":
                            if sid in arr:
                                arr.remove(sid)
                            else:
                                arr.append(sid)
                        elif mode == "add" and sid not in arr:
                            arr.append(sid)
                        elif mode == "rem" and sid in arr:
                            arr.remove(sid)
                        self._update_builder_states_lbl()
                        idx = self.st_combo.findData(sid)
                        if idx >= 0:
                            self.st_combo.setCurrentIndex(idx)
                elif "<<AI_DIPLO_STATE>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    side = kv.get("side")
                    try:
                        sid = int(kv.get("id", "0"))
                    except ValueError:
                        sid = 0
                    if sid <= 0 and kv.get("name"):
                        sid = self.db.name_to_sid.get(kv["name"].strip().lower(), 0)
                    if side in ("offer", "demand") and sid in self.db.states and sid not in self.pending_states[side]:
                        self.pending_states[side].append(sid)
                elif "<<AI_DIPLO_OPEN>>|" in line:
                    kv = dict(part.split("=", 1) for part in line.split("|")[1:] if "=" in part)
                    self.player = _tag_clean(kv.get("player"), self.player)
                    q = _tag_clean(kv.get("partner"), "ITA")
                    self._update_builder_states_lbl()
                    self._select_partner(q)
                    self.show_docked(0)
                elif "<<COP_UI_TOGGLE>>|" in line:
                    if self.isVisible():
                        self.hide_to_game()
                    else:
                        self.show_docked(0)
                elif "<<COP_OPEN_GROUPS>>|" in line:
                    if self.isVisible() and self.tabs.currentIndex() == 1:
                        self.hide_to_game()
                    else:
                        self.show_docked(1)
                elif "<<COP_OPEN_SETTINGS>>|" in line:
                    if self.isVisible() and self.tabs.currentIndex() == 4:
                        self.hide_to_game()
                    else:
                        self.show_docked(4)

            if refresh_list:
                self._refresh_inbox_list()

    os.environ.pop("SESSION_MANAGER", None)
    app = QApplication(sys.argv)
    if hasattr(QGuiApplication, "setFallbackSessionManagementEnabled"):
        QGuiApplication.setFallbackSessionManagementEnabled(False)
    app.setDesktopFileName("concert-of-powers")
    app.setQuitOnLastWindowClosed(not daemon_mode)
    app.setStyleSheet(CLAUSEWITZ_QSS)
    if preview_out is None:
        apply_hypr_overlay_rules()
        if sys.platform.startswith("linux") and os.access("/dev/uinput", os.W_OK):
            try:
                _get_uinput_fd()
            except Exception:
                pass

    win = ChancelleryWindow(app)
    if preview_out is not None:
        win.world_countries["ITA"] = {"op": 10, "war": 0, "ally": 0, "subj": 0, "ic": 56, "divs": 46}
        win.threads["ITA"] = [
            {"role": "player", "text": "Hallo nach Rom, wie steht es um unsere Zusammenarbeit?"},
            {"role": "partner", "text": "Buongiorno! Italien begrüßt den Austausch mit Berlin. Nennen Sie Ihre konkreten Vorschläge — sei es zu Afrika, dem Balkan oder der Rüstung.", "tag_badge": "discussing"},
        ]
        win._select_partner("ITA")
        win.resize(544, 960)
        win._drawer_root.setGeometry(-6, 0, win.width() + 6, win.height())
        win.show()
        win.repaint()
        app.processEvents()
        win.grab().save(str(preview_out))
        print(f"PREVIEW_RENDER_OK {preview_out}")
        sys.exit(0)

    if show_on_start:
        win.show_docked(0)

    rc = app.exec()
    if lock_fd is not None:
        os.close(lock_fd)
    sys.exit(rc)


if __name__ == "__main__":
    if "-session" in sys.argv:
        sys.exit(0)
    if "--self-test" in sys.argv:
        run_self_test()
    elif "--render-preview" in sys.argv:
        idx = sys.argv.index("--render-preview")
        out_p = Path(sys.argv[idx + 1]) if idx + 1 < len(sys.argv) else (Path(tempfile.gettempdir()) / "cop_hoi4_ui_check.png")
        launch_overlay(daemon_mode=False, show_on_start=False, preview_out=out_p)
    elif "--daemon" in sys.argv:
        launch_overlay(
            daemon_mode=True,
            show_on_start=("--show" in sys.argv),
            watch_mode=("--watch" in sys.argv),
            restart_existing=("--restart" in sys.argv),
        )
    else:
        launch_overlay(
            daemon_mode=False,
            show_on_start=True,
            watch_mode=("--watch" in sys.argv),
            restart_existing=("--restart" in sys.argv),
        )
