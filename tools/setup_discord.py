#!/usr/bin/env python3
"""Automated English Discord server setup for 'Concert of Powers' (HOI4 Mod).

Configures roles, permissions, categories, text/forum/voice channels, server settings,
and pinned/starter documentation embeds using the official Discord REST API v10.

Requires a Discord Bot Token with Administrator permission on the target guild.
Set DISCORD_BOT_TOKEN in your environment or pass --token-file <path>.
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests

API_BASE = "https://discord.com/api/v10"
DEFAULT_GUILD_ID = "1578106052644184296"
DEFAULT_INVITE_URL = "https://discord.gg/tbbrRgmKDM"
GITHUB_REPO_URL = "https://github.com/NotRin7/concert-of-powers-hoi4"
GITHUB_RELEASES_URL = f"{GITHUB_REPO_URL}/releases/latest"

# Permission bitflags (Discord API v10)
PERM_CREATE_INSTANT_INVITE = 1 << 0
PERM_KICK_MEMBERS = 1 << 1
PERM_BAN_MEMBERS = 1 << 2
PERM_ADMINISTRATOR = 1 << 3
PERM_MANAGE_CHANNELS = 1 << 4
PERM_MANAGE_GUILD = 1 << 5
PERM_ADD_REACTIONS = 1 << 6
PERM_VIEW_AUDIT_LOG = 1 << 7
PERM_VIEW_CHANNEL = 1 << 10
PERM_SEND_MESSAGES = 1 << 11
PERM_SEND_TTS = 1 << 12
PERM_MANAGE_MESSAGES = 1 << 13
PERM_EMBED_LINKS = 1 << 14
PERM_ATTACH_FILES = 1 << 15
PERM_READ_MESSAGE_HISTORY = 1 << 16
PERM_MENTION_EVERYONE = 1 << 17
PERM_USE_EXTERNAL_EMOJIS = 1 << 18
PERM_CONNECT = 1 << 20
PERM_SPEAK = 1 << 21
PERM_MUTE_MEMBERS = 1 << 22
PERM_DEAFEN_MEMBERS = 1 << 23
PERM_MOVE_MEMBERS = 1 << 24
PERM_USE_VAD = 1 << 25
PERM_CHANGE_NICKNAME = 1 << 26
PERM_MANAGE_ROLES = 1 << 28
PERM_MANAGE_THREADS = 1 << 34
PERM_CREATE_PUBLIC_THREADS = 1 << 35
PERM_SEND_MESSAGES_IN_THREADS = 1 << 38
PERM_MODERATE_MEMBERS = 1 << 40
PERM_STREAM = 1 << 9

EVERYONE_BASE_PERMS = (
    PERM_CREATE_INSTANT_INVITE
    | PERM_ADD_REACTIONS
    | PERM_STREAM
    | PERM_VIEW_CHANNEL
    | PERM_SEND_MESSAGES
    | PERM_EMBED_LINKS
    | PERM_ATTACH_FILES
    | PERM_READ_MESSAGE_HISTORY
    | PERM_USE_EXTERNAL_EMOJIS
    | PERM_CONNECT
    | PERM_SPEAK
    | PERM_USE_VAD
    | PERM_CHANGE_NICKNAME
    | PERM_CREATE_PUBLIC_THREADS
    | PERM_SEND_MESSAGES_IN_THREADS
)

READONLY_DENY_BITS = (
    PERM_SEND_MESSAGES
    | PERM_CREATE_PUBLIC_THREADS
    | PERM_SEND_MESSAGES_IN_THREADS
    | PERM_SEND_TTS
)

MOD_PERMS = (
    EVERYONE_BASE_PERMS
    | PERM_KICK_MEMBERS
    | PERM_BAN_MEMBERS
    | PERM_MANAGE_CHANNELS
    | PERM_MANAGE_MESSAGES
    | PERM_MANAGE_THREADS
    | PERM_MUTE_MEMBERS
    | PERM_DEAFEN_MEMBERS
    | PERM_MOVE_MEMBERS
    | PERM_VIEW_AUDIT_LOG
    | PERM_MODERATE_MEMBERS
)

ROLES_SPEC: list[dict[str, Any]] = [
    {
        "name": "Founder / Developer",
        "color": 0xE6C465,
        "hoist": True,
        "mentionable": False,
        "permissions": str(PERM_ADMINISTRATOR),
    },
    {
        "name": "Moderator",
        "color": 0x3A9D8F,
        "hoist": True,
        "mentionable": True,
        "permissions": str(MOD_PERMS),
    },
    {
        "name": "Contributor",
        "color": 0x5893D4,
        "hoist": True,
        "mentionable": True,
        "permissions": str(EVERYONE_BASE_PERMS | PERM_MANAGE_THREADS),
    },
    {
        "name": "Playtester",
        "color": 0x9B59B6,
        "hoist": True,
        "mentionable": True,
        "permissions": str(EVERYONE_BASE_PERMS),
    },
    {
        "name": "Multiplayer Host",
        "color": 0xE67E22,
        "hoist": False,
        "mentionable": True,
        "permissions": str(EVERYONE_BASE_PERMS),
    },
]


@dataclass
class ChannelSpec:
    name: str
    kind: str  # "text" | "announcement" | "forum" | "voice"
    topic: str = ""
    readonly: bool = False
    staff_only: bool = False
    voice_allowed_roles: tuple[str, ...] = ()
    slowmode: int = 0
    pin_first_message: bool = False
    starter_posts: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class CategorySpec:
    name: str
    channels: list[ChannelSpec]


def build_server_blueprint(invite_url: str) -> list[CategorySpec]:
    """Build the complete English server hierarchy and starter messages."""
    welcome_posts = [
        {
            "embeds": [
                {
                    "title": "Welcome to Concert of Powers (HOI4 v1.20.*)",
                    "description": (
                        "Official community hub for **Konzert der Mächte / Concert of Powers** — "
                        "the all-in-one *Hearts of Iron IV* overhaul featuring new Balkan & Western European "
                        "borders, an Albanian focus tree, bilateral & multilateral state treaties, and an "
                        "interactive **AI Diplomacy Overlay** where heads of state negotiate with you live.\n\n"
                        "**Start here:**\n"
                        "• Read the server rules in **#rules**\n"
                        "• Follow the 5-step setup in **#installation-guide**\n"
                        "• Check common fixes in **#faq-and-troubleshooting**\n"
                        "• Grab the newest release in **#releases-and-changelog**\n\n"
                        f"**Permanent Invite:** {invite_url}\n"
                        f"**GitHub & Downloads:** {GITHUB_RELEASES_URL}"
                    ),
                    "color": 0xE6C465,
                    "fields": [
                        {
                            "name": "Supported Platforms",
                            "value": "Windows (`ConcertBridge.exe`) · Linux / Steam Proton · macOS",
                            "inline": True,
                        },
                        {
                            "name": "AI Providers (Free Tiers)",
                            "value": "OpenRouter · Groq (Llama 3.3 70B) · Google Gemini · Ollama",
                            "inline": True,
                        },
                    ],
                    "footer": {"text": "Concert of Powers · Official Community Server"},
                }
            ]
        }
    ]

    rules_posts = [
        {
            "embeds": [
                {
                    "title": "Server Rules",
                    "description": (
                        "To keep this community welcoming, helpful, and focused on Hearts of Iron IV, "
                        "please follow these rules:\n\n"
                        "**1. English Primary Language**\n"
                        "Please use English in public channels so everyone can participate. "
                        "(Mod support questions in German are welcome in **#help-and-support** if needed.)\n\n"
                        "**2. Be Respectful**\n"
                        "No harassment, hate speech, personal attacks, slurs, or political extremism. "
                        "Keep historical and gameplay discussions civil.\n\n"
                        "**3. No Piracy or Cracked Game Support**\n"
                        "This server only supports legitimate Steam/Paradox copies of *Hearts of Iron IV*. "
                        "Do not share or ask for cracked executables or DLC unlockers.\n\n"
                        "**4. No Spam, Scams, or Unsolicited Self-Promo**\n"
                        "Do not spam pings, invite links, or unrelated advertisements.\n\n"
                        "**5. Keep Content SFW**\n"
                        "No NSFW, gore, or shocking imagery in messages, avatars, or streams.\n\n"
                        "**6. Use the Right Channels & Include Info**\n"
                        "Read **#installation-guide** and **#faq-and-troubleshooting** before asking for help. "
                        "Post bugs in **#bug-reports** with OS, mod version, and `logs/error.log` / `logs/game.log`.\n\n"
                        "**7. Follow Staff Decisions**\n"
                        "Moderators and Developers keep the server clean and fair."
                    ),
                    "color": 0x3A9D8F,
                    "footer": {"text": "Breaking these rules may lead to timeouts or bans."},
                }
            ]
        }
    ]

    announcement_posts = [
        {
            "embeds": [
                {
                    "title": "Concert of Powers v3.3.1 — Discord & Release Live!",
                    "description": (
                        "Welcome to the official Discord server for **Concert of Powers**!\n\n"
                        "**Recent Highlights (v3.3.x):**\n"
                        "• **Live Background Treaty Execution:** Signed treaties execute automatically via `eval_effect` and close the debug console cleanly.\n"
                        "• **Cloud AI Upgrades:** High-intelligence defaults with OpenRouter (`$0` guard) plus one-click free keys for **Groq (`llama-3.3-70b-versatile`)** and **Google Gemini (`gemini-2.5-flash`)**.\n"
                        "• **Map State Picker:** Click any province/state on the HOI4 map and mark it as Offer / Demand / Claim.\n"
                        "• **Bidirectional Vassalization & Wartime Peace:** Negotiate realistic peace deals or submit/subjugate cleanly.\n\n"
                        f"Download here: {GITHUB_RELEASES_URL}"
                    ),
                    "color": 0xE6C465,
                }
            ]
        }
    ]

    releases_posts = [
        {
            "embeds": [
                {
                    "title": "Latest Release & Changelog — v3.3.1",
                    "description": (
                        f"**Download Latest Release:** {GITHUB_RELEASES_URL}\n"
                        f"**Source Repository:** {GITHUB_REPO_URL}\n\n"
                        "**Included Assets:**\n"
                        "• `Concert_of_Powers_HOI4_Mod.zip` — Complete standalone mod + cross-platform bridge\n"
                        "• `ConcertBridge.exe` — Prebuilt standalone Windows overlay executable (also bundled inside the ZIP)\n\n"
                        "**Important:** Only enable this **one** mod in the Paradox Launcher — no extra utility mods needed!"
                    ),
                    "color": 0x5893D4,
                }
            ]
        }
    ]

    install_posts = [
        {
            "embeds": [
                {
                    "title": "Installation Guide (5 Steps)",
                    "description": (
                        "**1. Download & Extract**\n"
                        f"Download `Concert_of_Powers_HOI4_Mod.zip` from {GITHUB_RELEASES_URL} and extract the `concert_of_powers` folder into your HOI4 `mod` directory:\n"
                        "• **Windows:** `%USERPROFILE%\\Documents\\Paradox Interactive\\Hearts of Iron IV\\mod\\`\n"
                        "• **Linux (Proton):** `~/.local/share/Steam/steamapps/compatdata/394360/pfx/drive_c/users/steamuser/Documents/Paradox Interactive/Hearts of Iron IV/mod/`\n"
                        "• **macOS:** `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/`\n\n"
                        "**2. Register Mod & Start Overlay**\n"
                        "• **Windows:** Double-click `Start_Concert_Windows.bat` (automatically registers `.mod` and launches `ConcertBridge.exe`).\n"
                        "• **Linux / macOS:** Run `pip install -r bridge/requirements.txt` once, then `./Start_Concert_Linux_Mac.sh`.\n\n"
                        "**3. Configure Steam Launch Options (`-debug`)**\n"
                        "Steam → Right-click *Hearts of Iron IV* → Properties → Launch Options → add:\n"
                        "`-debug`  *(Linux/Proton: `%command% -debug`)*\n"
                        "Enable **only** `Konzert der Mächte` in the Paradox Launcher and load a **non-Ironman** campaign.\n\n"
                        "**4. Add a Free AI API Key**\n"
                        "Open the in-game Diplomacy button (top bar) → tab **KI-SETUP** → click **Gratis-Key**:\n"
                        "• **OpenRouter** (`nvidia/nemotron-3-ultra-550b-a55b:free` — 50 free req/day, `$0` guard on)\n"
                        "• **Groq** (`llama-3.3-70b-versatile` — very fast, generous free tier)\n"
                        "• **Google Gemini** (`gemini-2.5-flash` — free via Google AI Studio)\n"
                        "Click **Speichern** (Save) → **Verbindung testen** (Test connection).\n\n"
                        "**5. Negotiate & Sign Live**\n"
                        "Chat in German or English, mark states directly on the map (`+ Angebot / + Forderung / + Anspruch`), and click **Vertrag unterzeichnen**!"
                    ),
                    "color": 0x3A9D8F,
                }
            ]
        }
    ]

    faq_posts = [
        {
            "embeds": [
                {
                    "title": "FAQ & Troubleshooting",
                    "description": (
                        "**Q: Signed treaties don't apply in-game / console message appears**\n"
                        "• Make sure HOI4 was launched with `-debug` in Steam Launch Options.\n"
                        "• Make sure your save is **NOT Ironman** (console is blocked by Paradox in Ironman & MP).\n"
                        "• Manual fallback: open the console (`~` / `^` or `Alt+Shift+C`) and enter `run d.txt`.\n\n"
                        "**Q: `KI-API Fehler: 429 Too Many Requests` / OpenRouter daily limit reached**\n"
                        "• Free OpenRouter accounts without credits have a 50 requests/UTC-day limit across `:free` models.\n"
                        "• Switch provider in **KI-SETUP** to **Groq** or **Google Gemini** and click **Gratis-Key**.\n\n"
                        "**Q: Does this work in Multiplayer?**\n"
                        "• Yes for the **all-in-one mod features & standalone diplomacy events** (`eu_diplo_events.10`–`14`), as long as every player uses the same mod version. "
                        "Live AI console execution is singleplayer only because HOI4 disables the debug console in MP.\n\n"
                        "**Q: Where are my HOI4 logs for bug reports?**\n"
                        "Inside your HOI4 Documents folder under `logs/error.log` and `logs/game.log`."
                    ),
                    "color": 0xE67E22,
                }
            ]
        }
    ]

    help_pin = [
        {
            "embeds": [
                {
                    "title": "How to Ask for Help",
                    "description": (
                        "To get quick help in **#help-and-support**, please include:\n"
                        "1. **OS:** Windows / Linux (distro + Proton) / macOS\n"
                        "2. **Mod Version:** e.g. `v3.3.1`\n"
                        "3. **AI Provider & Model:** OpenRouter / Groq / Gemini / Ollama\n"
                        "4. **What happened:** screenshot + relevant lines from `logs/error.log` or `logs/game.log`"
                    ),
                    "color": 0x5893D4,
                }
            ]
        }
    ]

    bug_template = [
        {
            "embeds": [
                {
                    "title": "Bug Report Template",
                    "description": (
                        "Please create one thread/post per bug using this format:\n"
                        "```md\n"
                        "**Mod Version:** v3.3.1\n"
                        "**OS:** Windows 11 / Arch Linux / etc.\n"
                        "**Game Mode:** Singleplayer Non-Ironman (Launched with -debug: Yes/No)\n"
                        "**Summary:** Short description of the issue\n"
                        "**Steps to Reproduce:**\n"
                        "1. ...\n"
                        "2. ...\n"
                        "**Expected vs Actual:**\n"
                        "**Logs / Screenshots:** Attach error.log or screenshot if applicable\n"
                        "```"
                    ),
                    "color": 0xE74C3C,
                }
            ]
        }
    ]

    suggestion_template = [
        {
            "embeds": [
                {
                    "title": "Feature & Content Suggestion Template",
                    "description": (
                        "Share ideas for new states, focus trees, diplomatic clauses, or UI improvements!\n"
                        "```md\n"
                        "**Category:** (Diplomacy AI / Map & Borders / Focus Tree / UI & UX / Other)\n"
                        "**Idea:** Clear explanation of what you want added or changed\n"
                        "**Why it fits Concert of Powers:**\n"
                        "```"
                    ),
                    "color": 0x9B59B6,
                }
            ]
        }
    ]

    return [
        CategorySpec(
            name="📌 INFORMATION",
            channels=[
                ChannelSpec(
                    name="welcome",
                    kind="text",
                    topic="Welcome to Concert of Powers! Start here for links & channel overview.",
                    readonly=True,
                    starter_posts=welcome_posts,
                ),
                ChannelSpec(
                    name="rules",
                    kind="text",
                    topic="Community guidelines & server rules — please read before posting.",
                    readonly=True,
                    starter_posts=rules_posts,
                ),
                ChannelSpec(
                    name="announcements",
                    kind="announcement",
                    topic="Official Concert of Powers news, updates, and release announcements.",
                    readonly=True,
                    starter_posts=announcement_posts,
                ),
                ChannelSpec(
                    name="releases-and-changelog",
                    kind="text",
                    topic=f"Latest downloads & patch notes · {GITHUB_RELEASES_URL}",
                    readonly=True,
                    starter_posts=releases_posts,
                ),
            ],
        ),
        CategorySpec(
            name="🛠️ SETUP & SUPPORT",
            channels=[
                ChannelSpec(
                    name="installation-guide",
                    kind="text",
                    topic="Step-by-step Windows, Linux (Proton), and macOS installation guide.",
                    readonly=True,
                    starter_posts=install_posts,
                ),
                ChannelSpec(
                    name="faq-and-troubleshooting",
                    kind="text",
                    topic="Common fixes (-debug, Ironman, OpenRouter 429 -> Groq/Gemini, logs).",
                    readonly=True,
                    starter_posts=faq_posts,
                ),
                ChannelSpec(
                    name="help-and-support",
                    kind="text",
                    topic="Ask installation, AI key, or troubleshooting questions here.",
                    pin_first_message=True,
                    starter_posts=help_pin,
                ),
                ChannelSpec(
                    name="bug-reports",
                    kind="forum",
                    topic="Report mod, map, or AI bridge bugs with OS, version, and logs.",
                    pin_first_message=True,
                    starter_posts=bug_template,
                ),
                ChannelSpec(
                    name="suggestions",
                    kind="forum",
                    topic="Suggest new borders, focus trees, treaties, or UI features.",
                    pin_first_message=True,
                    starter_posts=suggestion_template,
                ),
            ],
        ),
        CategorySpec(
            name="💬 COMMUNITY",
            channels=[
                ChannelSpec(
                    name="general-chat",
                    kind="text",
                    topic="General English chat about Concert of Powers & Hearts of Iron IV.",
                ),
                ChannelSpec(
                    name="screenshots-and-aar",
                    kind="text",
                    topic="Share campaign borders, funny AI treaties, and After Action Reports!",
                ),
                ChannelSpec(
                    name="multiplayer-lfg",
                    kind="text",
                    topic="Find players for co-op or competitive HOI4 campaigns (uses standalone mod diplomacy).",
                ),
                ChannelSpec(
                    name="off-topic",
                    kind="text",
                    topic="Other strategy games, history, tech, and casual chat.",
                ),
            ],
        ),
        CategorySpec(
            name="🔊 VOICE",
            channels=[
                ChannelSpec(name="Lobby", kind="voice"),
                ChannelSpec(name="Campaign Co-op 1", kind="voice"),
                ChannelSpec(name="Campaign Co-op 2", kind="voice"),
                ChannelSpec(
                    name="Dev & Testing",
                    kind="voice",
                    staff_only=True,
                    voice_allowed_roles=("Founder / Developer", "Moderator", "Contributor", "Playtester"),
                ),
            ],
        ),
    ]


class DiscordClient:
    """Thin Discord REST API v10 wrapper with rate-limit handling."""

    def __init__(self, token: str) -> None:
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bot {token}",
                "Content-Type": "application/json",
                "User-Agent": "ConcertOfPowersSetup/3.3.1",
            }
        )

    def request(self, method: str, path: str, json_body: dict[str, Any] | None = None) -> Any:
        url = f"{API_BASE}{path}"
        for attempt in range(6):
            resp = self.session.request(method, url, json=json_body, timeout=25)
            if resp.status_code == 429:
                try:
                    delay = float(resp.json().get("retry_after", 1.5))
                except Exception:
                    delay = 2.0
                time.sleep(min(delay + 0.25, 15.0))
                continue
            if resp.status_code == 204:
                time.sleep(0.25)
                return None
            if resp.ok:
                time.sleep(0.25)
                return resp.json() if resp.text.strip() else None
            msg = resp.text[:400]
            raise RuntimeError(f"Discord API {method} {path} -> HTTP {resp.status_code}: {msg}")
        raise RuntimeError(f"Discord API rate-limit exhausted on {method} {path}")


def _overwrites_for_channel(
    spec: ChannelSpec,
    guild_id: str,
    role_ids: dict[str, str],
) -> list[dict[str, Any]]:
    overwrites: list[dict[str, Any]] = []
    if spec.staff_only:
        overwrites.append(
            {
                "id": guild_id,
                "type": 0,
                "allow": "0",
                "deny": str(PERM_VIEW_CHANNEL | PERM_CONNECT),
            }
        )
        for rname in spec.voice_allowed_roles or ("Founder / Developer", "Moderator"):
            rid = role_ids.get(rname)
            if rid:
                overwrites.append(
                    {
                        "id": rid,
                        "type": 0,
                        "allow": str(PERM_VIEW_CHANNEL | PERM_CONNECT | PERM_SPEAK | PERM_STREAM),
                        "deny": "0",
                    }
                )
        return overwrites

    if spec.readonly:
        overwrites.append(
            {
                "id": guild_id,
                "type": 0,
                "allow": str(PERM_VIEW_CHANNEL | PERM_READ_MESSAGE_HISTORY | PERM_ADD_REACTIONS),
                "deny": str(READONLY_DENY_BITS),
            }
        )
        for staff_role in ("Founder / Developer", "Moderator"):
            rid = role_ids.get(staff_role)
            if rid:
                overwrites.append(
                    {
                        "id": rid,
                        "type": 0,
                        "allow": str(PERM_VIEW_CHANNEL | PERM_SEND_MESSAGES | PERM_EMBED_LINKS | PERM_MANAGE_MESSAGES),
                        "deny": "0",
                    }
                )
    return overwrites


def _channel_type_code(kind: str, has_community: bool) -> int:
    if kind == "voice":
        return 2
    if kind == "announcement":
        return 5 if has_community else 0
    if kind == "forum":
        return 15 if has_community else 0
    return 0


def _ensure_role(api: DiscordClient, guild_id: str, existing_roles: list[dict[str, Any]], spec: dict[str, Any]) -> str:
    for r in existing_roles:
        if r.get("name", "").lower() == spec["name"].lower():
            api.request("PATCH", f"/guilds/{guild_id}/roles/{r['id']}", spec)
            return str(r["id"])
    created = api.request("POST", f"/guilds/{guild_id}/roles", spec)
    existing_roles.append(created)
    return str(created["id"])


def _seed_channel_posts(
    api: DiscordClient,
    channel_id: str,
    actual_type: int,
    spec: ChannelSpec,
    bot_id: str,
    refresh_messages: bool,
) -> None:
    if not spec.starter_posts:
        return
    if actual_type == 15:
        # Forum channel: create starter guideline thread if none exists with matching title.
        threads = api.request("GET", f"/channels/{channel_id}/threads/archived/public") or {}
        existing_names = {t.get("name", "").lower() for t in threads.get("threads", [])}
        # Also check active guild threads cannot hurt, or simply list active via guild endpoint.
        post = spec.starter_posts[0]
        title = post["embeds"][0]["title"]
        if title.lower() not in existing_names:
            desc = post["embeds"][0]["description"]
            try:
                api.request(
                    "POST",
                    f"/channels/{channel_id}/threads",
                    {"name": title[:100], "message": {"content": desc[:2000]}},
                )
            except Exception:
                pass
        return

    msgs = api.request("GET", f"/channels/{channel_id}/messages?limit=15") or []
    bot_msgs = [m for m in reversed(msgs) if str((m.get("author") or {}).get("id")) == bot_id]

    for idx, payload in enumerate(spec.starter_posts):
        if idx < len(bot_msgs):
            if refresh_messages:
                api.request("PATCH", f"/channels/{channel_id}/messages/{bot_msgs[idx]['id']}", payload)
        else:
            sent = api.request("POST", f"/channels/{channel_id}/messages", payload)
            if spec.pin_first_message and idx == 0 and sent and sent.get("id"):
                try:
                    api.request("PUT", f"/channels/{channel_id}/pins/{sent['id']}")
                except Exception:
                    pass


def run_setup(
    token: str | None,
    guild_id: str,
    invite_url: str,
    dry_run: bool = False,
    refresh_messages: bool = False,
) -> None:
    blueprint = build_server_blueprint(invite_url)

    if dry_run:
        print(f"DRY_RUN Guild={guild_id} Invite={invite_url}")
        print(f"Roles ({len(ROLES_SPEC)}): " + ", ".join(r["name"] for r in ROLES_SPEC))
        for cat in blueprint:
            print(f"\n[Category] {cat.name}")
            for ch in cat.channels:
                flags = []
                if ch.readonly:
                    flags.append("read-only")
                if ch.staff_only:
                    flags.append("staff-only")
                if ch.pin_first_message:
                    flags.append("pin")
                if ch.starter_posts:
                    flags.append(f"{len(ch.starter_posts)} starter post(s)")
                f_str = f" ({', '.join(flags)})" if flags else ""
                print(f"  - {ch.name} [{ch.kind}]{f_str}")
        return

    if not token:
        raise RuntimeError(
            "Missing Discord bot token. Set DISCORD_BOT_TOKEN or pass --token-file <path>."
        )

    api = DiscordClient(token.strip())
    me = api.request("GET", "/users/@me")
    bot_id = str(me["id"])
    bot_name = f"{me.get('username')}#{me.get('discriminator', '0')}"
    print(f"Authenticated as bot: {bot_name} (app/bot id={bot_id})")

    try:
        guild = api.request("GET", f"/guilds/{guild_id}?with_counts=true")
    except Exception as exc:
        invite_bot_url = f"https://discord.com/oauth2/authorize?client_id={bot_id}&permissions=8&scope=bot"
        raise RuntimeError(
            f"Cannot access guild {guild_id}. Make sure this bot is invited with Administrator permission:\n"
            f"  {invite_bot_url}\nDetails: {exc}"
        ) from exc

    features = set(guild.get("features") or [])
    has_community = "COMMUNITY" in features
    print(f"Connected to server: {guild.get('name')} (members~={guild.get('approximate_member_count')}, community={has_community})")

    # 1. Roles
    existing_roles: list[dict[str, Any]] = api.request("GET", f"/guilds/{guild_id}/roles") or []
    bot_has_admin = False
    for r in existing_roles:
        if r.get("managed") and (r.get("tags") or {}).get("bot_id") == bot_id:
            if int(r.get("permissions", 0)) & PERM_ADMINISTRATOR:
                bot_has_admin = True
    if not bot_has_admin and str(guild.get("owner_id")) != bot_id:
        print("Warning: managed bot role does not explicitly show Administrator flag; continuing...")

    # Tighten @everyone baseline (keep MENTION_EVERYONE disabled)
    api.request(
        "PATCH",
        f"/guilds/{guild_id}/roles/{guild_id}",
        {"permissions": str(EVERYONE_BASE_PERMS)},
    )

    role_ids: dict[str, str] = {}
    for rspec in ROLES_SPEC:
        role_ids[rspec["name"]] = _ensure_role(api, guild_id, existing_roles, rspec)
    print(f"Configured {len(role_ids)} roles.")

    # 2. Categories & Channels
    existing_channels: list[dict[str, Any]] = api.request("GET", f"/guilds/{guild_id}/channels") or []

    def _find_category(name: str) -> dict[str, Any] | None:
        for c in existing_channels:
            if c.get("type") == 4 and c.get("name", "").lower() == name.lower():
                return c
        return None

    def _find_channel(name: str, is_voice: bool) -> dict[str, Any] | None:
        wanted = {2} if is_voice else {0, 5, 15}
        for c in existing_channels:
            if c.get("type") in wanted and c.get("name", "").lower() == name.lower():
                return c
        # Reuse default #general into general-chat cleanly on fresh servers
        if name == "general-chat" and not is_voice:
            for c in existing_channels:
                if c.get("type") == 0 and c.get("name", "").lower() == "general":
                    return c
        return None

    pos_counter = 0
    welcome_channel_id: str | None = None

    for cat_idx, cat in enumerate(blueprint):
        cat_obj = _find_category(cat.name)
        if cat_obj is None:
            cat_obj = api.request(
                "POST",
                f"/guilds/{guild_id}/channels",
                {"name": cat.name, "type": 4, "position": cat_idx},
            )
            existing_channels.append(cat_obj)
        else:
            api.request("PATCH", f"/channels/{cat_obj['id']}", {"name": cat.name, "position": cat_idx})
        cat_id = str(cat_obj["id"])

        for ch_spec in cat.channels:
            want_type = _channel_type_code(ch_spec.kind, has_community)
            overwrites = _overwrites_for_channel(ch_spec, guild_id, role_ids)
            ch_obj = _find_channel(ch_spec.name, is_voice=(ch_spec.kind == "voice"))

            patch_payload: dict[str, Any] = {
                "name": ch_spec.name,
                "parent_id": cat_id,
                "position": pos_counter,
                "permission_overwrites": overwrites,
            }
            if ch_spec.kind != "voice":
                patch_payload["topic"] = ch_spec.topic
                if ch_spec.slowmode:
                    patch_payload["rate_limit_per_user"] = ch_spec.slowmode

            if ch_obj is None:
                create_payload = dict(patch_payload)
                create_payload["type"] = want_type
                ch_obj = api.request("POST", f"/guilds/{guild_id}/channels", create_payload)
                existing_channels.append(ch_obj)
                actual_type = int(ch_obj.get("type", want_type))
            else:
                if has_community and ch_obj.get("type") in (0, 5) and want_type in (0, 5):
                    patch_payload["type"] = want_type
                ch_obj = api.request("PATCH", f"/channels/{ch_obj['id']}", patch_payload)
                actual_type = int(ch_obj.get("type", want_type))

            ch_id = str(ch_obj["id"])
            pos_counter += 1
            if ch_spec.name == "welcome":
                welcome_channel_id = ch_id

            _seed_channel_posts(api, ch_id, actual_type, ch_spec, bot_id, refresh_messages=refresh_messages)
            print(f"  [OK] {cat.name} -> {ch_spec.name} (id={ch_id})")

    # 3. Clean up empty default wrapper categories ("Text Channels" / "Voice Channels") if unused
    existing_channels = api.request("GET", f"/guilds/{guild_id}/channels") or []
    parent_ids_used = {str(c.get("parent_id")) for c in existing_channels if c.get("parent_id")}
    for c in existing_channels:
        if c.get("type") == 4 and c.get("name") in ("Text Channels", "Voice Channels") and str(c["id"]) not in parent_ids_used:
            api.request("DELETE", f"/channels/{c['id']}")
            print(f"  [CLEAN] Removed empty default category: {c['name']}")

    # 4. Server-wide settings
    guild_patch: dict[str, Any] = {
        "name": "Concert of Powers",
        "default_message_notifications": 1,  # Only @mentions
        "verification_level": 1,  # Low (verified email)
        "explicit_content_filter": 2,  # Scan media from all members
        "preferred_locale": "en-US",
    }
    if welcome_channel_id:
        guild_patch["system_channel_id"] = welcome_channel_id
        guild_patch["system_channel_flags"] = 1 << 0  # Keep #welcome clean of raw join-message clutter
    api.request("PATCH", f"/guilds/{guild_id}", guild_patch)
    print("\nDISCORD_SETUP_OK Server 'Concert of Powers' fully configured in English!")


def main() -> None:
    parser = argparse.ArgumentParser(description="Configure the Concert of Powers Discord server in English.")
    parser.add_argument("--guild-id", default=DEFAULT_GUILD_ID, help=f"Discord Guild ID (default: {DEFAULT_GUILD_ID})")
    parser.add_argument("--invite", default=DEFAULT_INVITE_URL, help="Permanent invite URL shown in #welcome")
    parser.add_argument("--token-file", type=Path, help="Optional file containing the Discord bot token")
    parser.add_argument("--dry-run", action="store_true", help="Print planned roles/channels without calling Discord API")
    parser.add_argument(
        "--refresh-messages",
        action="store_true",
        help="Edit existing bot starter messages in-place with updated text",
    )
    args = parser.parse_args()

    token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    if not token and args.token_file and args.token_file.exists():
        token = args.token_file.read_text(encoding="utf-8").strip()
    if not token and not args.dry_run and sys.stdin.isatty():
        token = getpass.getpass("Discord Bot Token (input hidden): ").strip()

    try:
        run_setup(
            token=token or None,
            guild_id=args.guild_id,
            invite_url=args.invite,
            dry_run=args.dry_run,
            refresh_messages=args.refresh_messages,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
