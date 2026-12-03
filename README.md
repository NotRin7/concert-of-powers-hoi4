# Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen (HOI4 v1.20.*)
### Concert of Powers — All-in-One Standalone Mod & Cross-Platform AI Chancellery

> **All-in-One Standalone Mod (`v3.2.0`)** — Du brauchst **nur noch diese eine Mod**!
> Combines custom Balkans/Western Europe borders & claims (`1082`–`1094`, `1085 Podgorica` incl. `6913`), Albania focus tree & Shqipëria/Illyria formables, 194+ unlocked division templates, smooth camera defines, bilateral & multilateral state treaty mechanics (incl. diplomatic annexation & puppeting), and a seamless **AI Diplomacy & Chancellery System** (100% in-game via Clausewitz events *plus* Live LLM API Overlay).

---

## 🇩🇪 Überblick & Alle Features in einer einzigen Mod

### 1. KI-Diplomatie & Staatsverträge direkt im Spiel (Topbar-Leiste)
* **Staatskanzlei-Knopf direkt in der Topbar (rechts neben Offizierskorps):**
  * Öffnet das links angedockte Vanilla-Drawer-Fenster (**Staatskanzlei**) mit allen **5 Tabs** (**Diplomatie**, **Gruppen**, **Direktiven**, **Verträge**, **KI-Setup**) — sauber in die Topbar integriert, ohne das Entscheidungsmenü zu überladen.
* **Standalone In-Game KI-Depeschen (funktioniert auch OHNE Python-Bridge!):**
  * Über die Events `eu_diplo_events.10`–`14` und das In-Game-Staatsvertragsfenster melden sich KI-Staaten regelmäßig selbstständig im Spiel (Wirtschafts-/Treibstoffabkommen, Nichtangriffspakte, Waffenlieferungen, Bündnisbeitritte, Waffenstillstand inkl. Übergabe beanspruchter Gebiete).
  * Über das **Staatsvertragsfenster** (Länderansicht / Staatskanzlei) lassen sich Gebiete per Kartenklick, 1-Jahres-Zivilfabriken, Infanteriewaffen, Treibstoff, Politische Macht, Rohstoffrechte, Durchmarsch, Bündnisbeitritt, Garantie, Marionetten und vollständige Annexion direkt im Spiel aushandeln.
* **Optionale Live KI-API Staatskanzlei (Full In-Game Chat Overlay):**
  * Unterstützt **OpenRouter ($0-Schutz), OpenAI, Google Gemini, Anthropic Claude, lokale/OpenAI-kompatible Server & Ollama** – oder den **Offline Smart Negotiator (ohne API-Key)**!
  * **Staatsoberhaupt-zu-Staatsoberhaupt Rollenspiel:** Jede Nation spricht konsequent als amtierendes Staatsoberhaupt passend zu historischer Lage, Ideologie, Wirtschaftskraft und Militärstärke — inkl. Live-Status *„denkt nach / tippt“* direkt im Chat.
  * **5 In-Game Tabs**: Einzel-Chat & Postfach mit echten Landesflaggen + **`Vorschläge des Außenamts`**, **Eigene Diplomatische Gruppen & Konferenzen (2–8 Nationen)**, **Staatsdirektiven**, **Vertragswerk** (inkl. Annexion, Marionettenstufen, Garantie, Embargo, Bündnisaustritt, Kriegserklärung) und **KI-Verbindung / Pfad-Einstellungen**.
  * **Proaktive KI-Depeschen**: Andere Nationen schreiben dich anhand von Weltspannung, Kriegen und Nachbarschaft aktiv an (`HOI4_COP_TOAST`). Sobald ein Vertrag über die Live-Bridge vollstreckt wird, pausieren die automatischen Standalone-Events automatisch.

### 2. All-in-One Playset-Ersatz (Keine weiteren Utility-Mods nötig)
* **Alle gesperrten Divisionstemplates entsperrt** (`194` Vanilla-Templates + Custom-Eliteverbände direkt freigeschaltet).
* **Smoothe Kamera** (`CAMERA_MIN_HEIGHT = 28`, `MAX = 3500`, schnelleres Zoomen).
* **Puppenstaaten in Overlord-Farbe** (alle `21` Autonomiestufen).
* **Historische Partei-, Länder- & Bündnisnamen** für **36+ Nationen** in Deutsch & Englisch (`NSDAP`, `PNF`, `Taisei Yokusankai`, `Dreimächtepakt (Achse)`, `Novus Imperium Romanum`, usw.).
* **Dynamisches KI-Truppenlimit nach Fabriken** + optionale *Clean Map*-Konsolidierung über **5 benutzerdefinierte Spielregeln** im Startmenü.

### 3. Karten-, Grenz- & Kampagnen-Features
* **Provinz `6913` gehört zu Staat `1085 Podgorica` (`[6913, 9809]`)**, sauber getrennt von `105 Montenegro` (`[937, 9821, 11858]`) mit neu generierter `map/buildings.txt`.
* **13 neue strategische Staaten (`1082`–`1094`)** inkl. Basel, Korfu, Ioannina, Podgorica, Skopje, Maastricht, Ostholland, Eupen-Malmedy, Nancy, Preševo/Medveđa, Sandžak, Arbëria & Timok/Pirot plus dynamische Endonyme (umbenennbare Regionen nach Besitzer).
* **Grenz-, Fokus- & Kerngebietsentscheidungen (`GER`, `ITA`, `ALB`, `BUL`)**: Danzig-Core-Fix, Katowice/Łódź/Płock/Białystok/Sūduva, Teschen/Böhmen-Mähren, Nord-Slowenien/Ljubljana/Triest, Schweiz-Aufteilung, Vichy-Übergaben, Franco-/Finnmark-/Leningrad-Entscheidungen, Edirne-Anspruch (`341`), SS-Ordensstaat Krim (`137`), Albanien-Fokusbaum (*Bashkimi Kombëtar*, *König Zog*, Formables *Shqipëria* & *Illyria*) & vorgeplante **72 MIO-Prioritäten** (ohne überladene Polykratie-Minispiele).

---

## 📦 Installation (GitHub & Steam)

### Option A: Direkt als ZIP aus Releases (Empfohlen für Windows & Linux)
1. Lade `Concert_of_Powers_HOI4_Mod.zip` unter **Releases** herunter und entpacke den Ordner `concert_of_powers` nach:
   * **Windows:** `%USERPROFILE%\Documents\Paradox Interactive\Hearts of Iron IV\mod\`
   * **Linux (Steam/Proton):** `~/.local/share/Steam/steamapps/compatdata/394360/pfx/drive_c/users/steamuser/Documents/Paradox Interactive/Hearts of Iron IV/mod/`
   * **macOS:** `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/`
2. Starte einmal **`Start_Concert_Windows.bat`** (bzw. **`Start_Concert_Linux_Mac.sh`**) – dadurch wird automatisch die `.mod`-Datei für den Paradox Launcher eingerichtet und optional die Live-KI-Staatskanzlei gestartet.
3. Aktiviere im HOI4-Launcher nur diese eine Mod: **`Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen`**.

### Option B: Per `git clone`
```bash
git clone https://github.com/NotRin7/concert-of-powers-hoi4.git concert_of_powers
cd concert_of_powers
python3 bridge/install_mod.py
```
Wenn du (optional) die **Live KI-API Staatskanzlei** nutzen möchtest:
* **Windows:** Doppelklick auf `Start_Concert_Windows.bat` (installiert bei Bedarf automatisch `PySide6`, `Pillow`, `requests`).
* **Linux / macOS:** `./Start_Concert_Linux_Mac.sh`

---

## 🇬🇧 English Summary (`Concert of Powers`)

**Concert of Powers (`v3.2.0`)** is an all-in-one *Hearts of Iron IV (v1.20.\*)* map/border expansion (`1082`–`1094`, incl. province `6913` in `1085 Podgorica`, plus Albania focus tree and Shqipëria/Illyria formables), bilateral & multilateral state treaty system (incl. diplomatic annexation & puppeting), and **AI Diplomacy Chancellery**:
* **Single-Mod Ready:** Unlocks 194+ vanilla & custom locked division templates, applies smooth camera defines, enables overlord-colored puppets, cleans up historical party/faction localization in German & English across 36+ countries, and caps AI division spam dynamically by factory count via Game Rules.
* **Standalone In-Game AI Dispatches:** Works out-of-the-box without external tools (`eu_diplo_events.10`–`14`).
* **Optional Cross-Platform Live LLM Bridge (`bridge/concert_bridge.py`):** Connect OpenRouter, OpenAI, Google Gemini, Anthropic Claude, Ollama, or use the built-in Offline Negotiator directly over your game on Windows, Linux, or macOS.

---

## 🛠️ Developer Build & CI Checks

To rebuild all generated Clausewitz files from the modular Python generators under `tools/mod_parts/` (requires a local Vanilla HOI4 installation):
```bash
python3 tools/build_mod.py --install-local
```
To run CI-safe syntax, BOM, brace, privacy, and logic checks (even without HOI4 installed):
```bash
python3 tools/validate_repo.py
HOI4_CI_NO_GAME=1 python3 bridge/concert_bridge.py --self-test
```

## License
Released under the [MIT License](LICENSE). Clean-room custom code & procedural assets only — no third-party workshop mods redistributed.
