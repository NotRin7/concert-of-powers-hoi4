# Konzert der Mächte: Total Overhaul & KI-Diplomatie (HOI4 v1.20.*)
### Concert of Powers — All-in-One Standalone Mod & Cross-Platform AI Chancellery

> **All-in-One Standalone Mod** — Du brauchst ab Version **3.0.0** **nur noch diese eine Mod**!
> Combines a full Axis/Europe Total Overhaul, 194+ unlocked division templates, custom Balkans/Western Europe provinces (`1085 Podgorica` incl. `6913`), EU4 bilateral treaty mechanics, and an **AI Diplomacy & Chancellery System** (both 100% in-game via Clausewitz events *and* via an optional cross-platform LLM API Overlay).

---

## 🇩🇪 Überblick & Alle Features in einer einzigen Mod

### 1. KI-Diplomatie & EU4-Staatsverträge direkt im Spiel
* **Standalone In-Game KI-Depeschen (funktioniert auch OHNE Python-Bridge!):**
  * Über die Events `eu_diplo_events.10`–`14` und die Entscheidung **`Diplomatische Sondierung aus dem Ausland empfangen`** melden sich KI-Staaten regelmäßig selbstständig im Spiel (Wirtschafts-/Treibstoffabkommen, Nichtangriffspakte, Waffenlieferungen, Bündnisbeitritte, Waffenstillstand inkl. Übergabe beanspruchter Gebiete).
  * Über das **EU4-Vertragsfenster** (Rechtsklick auf **Staatskanzlei** in der Topbar oder Linksklick auf der Länderansicht) lassen sich Gebiete per Kartenklick, 1-Jahres-Zivilfabriken, Infanteriewaffen, Treibstoff, Politische Macht, Rohstoffrechte, Durchmarsch, Bündnisbeitritt und Protektorate direkt im Spiel aushandeln.
* **Optionale Live KI-API Staatskanzlei (Full In-Game Chat Overlay):**
  * Unterstützt **OpenRouter, OpenAI, Google Gemini, Anthropic Claude, lokale/OpenAI-kompatible Server & Ollama** – oder den **Offline Smart Negotiator (ohne API-Key)**!
  * **5 In-Game Tabs**: Einzel-Chat & Postfach mit echten Landesflaggen + **`💡 Brainstorm (3 Vorschläge)`**, **Gipfelkonferenz (Gruppenchat mit 2–5 Nationen)**, **Freie Staatsdirektive (KI-Spielleiter)**, **EU4-Deal-Baukasten** und **API-/Pfad-Einstellungen direkt im Overlay**.
  * **Proaktive KI-Depeschen**: Andere Nationen schreiben dich anhand von Weltspannung, Kriegen und Nachbarschaft aktiv an (`HOI4_COP_TOAST`). Sobald ein Vertrag über die Live-Bridge vollstreckt wird, pausieren die automatischen Standalone-Events automatisch.

### 2. All-in-One Playset-Ersatz (Keine weiteren Utility-Mods nötig)
* **Alle gesperrten Divisionstemplates entsperrt** (`194` Vanilla-Templates + Custom-Eliteverbände direkt freigeschaltet).
* **Smoothe Kamera** (`CAMERA_MIN_HEIGHT = 28`, `MAX = 3500`, schnelleres Zoomen).
* **Puppenstaaten in Overlord-Farbe** (alle `21` Autonomiestufen).
* **Historische Partei-, Länder- & Bündnisnamen** für **36+ Nationen** in Deutsch & Englisch (`NSDAP`, `PNF`, `Taisei Yokusankai`, `Dreimächtepakt (Achse)`, `Novus Imperium Romanum`, usw.).
* **Dynamisches KI-Truppenlimit nach Fabriken** + optionale *Clean Map*-Konsolidierung über **5 benutzerdefinierte Spielregeln** im Startmenü.

### 3. Karten-, Grenz- & Achsen-Overhaul
* **Provinz `6913` gehört zu Staat `1085 Podgorica` (`[6913, 9809]`)**, sauber getrennt von `105 Montenegro` (`[937, 9821, 11858]`) mit neu generierter `map/buildings.txt`.
* **9 neue strategische Staaten (`1082`–`1090`)** inkl. Basel, Korfu, Ioannina, Podgorica, Skopje, Maastricht, Ostholland, Eupen-Malmedy & Nancy plus dynamische Endonyme (umbenennbare Regionen nach Besitzer).
* **Deutsches Reich**: Polykratie-Machtsystem zwischen *OKW/Wehrmacht, SS & RSHA, NSDAP, SA & Speers Rüstungsrat*, *SS-Ordensstaat Burgund*, *Danzig-Core-Fix*, *Rumänische Wirtschaft als Marionette*, *Großnordgermanisches Reich*, Vichy-Übergaben & vorgeplante **72 MIO-Prioritäten**.
* **Italien, Balkan & Japan**: *Regia Riforma*, *Decima MAS*, *Vizekönigreich Ägypten*, *Bashkimi Kombëtar (802/970/1085)*, *Exil-König Zog*, *Gozen Kaigi*, *Protektorat Kyokutō*, *Azad Hind*, *Operation Yanagi* & *70. Längengrad*.

---

## 📦 Installation (GitHub & Steam)

### Option A: Direkt als ZIP aus Releases (Empfohlen für Windows & Linux)
1. Lade `Concert_of_Powers_HOI4_Mod.zip` unter **Releases** herunter und entpacke den Ordner `concert_of_powers` nach:
   * **Windows:** `%USERPROFILE%\Documents\Paradox Interactive\Hearts of Iron IV\mod\`
   * **Linux (Steam/Proton):** `~/.local/share/Steam/steamapps/compatdata/394360/pfx/drive_c/users/steamuser/Documents/Paradox Interactive/Hearts of Iron IV/mod/`
   * **macOS:** `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/`
2. Starte einmal **`Start_Concert_Windows.bat`** (bzw. **`Start_Concert_Linux_Mac.sh`**) – dadurch wird automatisch die `.mod`-Datei für den Paradox Launcher eingerichtet und optional die Live-KI-Staatskanzlei gestartet.
3. Aktiviere im HOI4-Launcher nur diese eine Mod: **`Konzert der Mächte: Total Overhaul & KI-Diplomatie`**.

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

**Concert of Powers (`v3.0.0`)** is an all-in-one *Hearts of Iron IV (v1.20.\*)* overhaul, map expansion (`1082`–`1090`, incl. province `6913` in `1085 Podgorica`), EU4-style bilateral treaty system, and **AI Diplomacy Chancellery**:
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
