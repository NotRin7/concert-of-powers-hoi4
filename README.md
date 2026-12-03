# Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen (HOI4 v1.20.*)
### Concert of Powers — All-in-One Standalone Mod & Cross-Platform AI Diplomacy Overlay

> **All-in-One Standalone Mod (`v3.3.0`)** — du brauchst **nur diese eine Mod**.
> Neue Balkan-/Westeuropa-Grenzen, Albanien-Fokusbaum, entsperrte Divisionsvorlagen, Staatsverträge (inkl. Annexion & Vasallen) und ein **KI-Diplomatie-Overlay**, in dem du per Chat mit den Staatsoberhäuptern verhandelst. Ausgehandelte Verträge werden **direkt im laufenden Spiel** umgesetzt.

---

## 🚀 Setup-Anleitung (Schritt für Schritt)

### Voraussetzungen
| | Windows | Linux (Steam/Proton) | macOS |
|---|---|---|---|
| Hearts of Iron IV | v1.20.* (Steam) | v1.20.* (Steam, Proton) | v1.20.* |
| Python | nicht nötig (`ConcertBridge.exe` liegt bei) | Python 3.10+ | Python 3.10+ |
| Python-Pakete | – | `PySide6`, `Pillow`, `requests` | `PySide6`, `Pillow`, `requests` |
| KI-API-Key | kostenlos (siehe Schritt 4) | kostenlos | kostenlos |

> [!IMPORTANT]
> **Keine Ironman-Kampagne!** Die Live-Vertragsausführung nutzt die HOI4-Konsole, die im Ironman- und Mehrspielermodus gesperrt ist.

### Schritt 1 — Mod herunterladen
Lade unter **[Releases](https://github.com/NotRin7/concert-of-powers-hoi4/releases/latest)** die Datei `Concert_of_Powers_HOI4_Mod.zip` herunter und entpacke den Ordner `concert_of_powers` in deinen HOI4-Mod-Ordner:

* **Windows:** `%USERPROFILE%\Documents\Paradox Interactive\Hearts of Iron IV\mod\`
* **Linux (Proton):** `~/.local/share/Steam/steamapps/compatdata/394360/pfx/drive_c/users/steamuser/Documents/Paradox Interactive/Hearts of Iron IV/mod/`
* **macOS:** `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/`

Alternativ per Git:
```bash
git clone https://github.com/NotRin7/concert-of-powers-hoi4.git concert_of_powers
```

### Schritt 2 — Mod registrieren & Overlay starten
* **Windows:** Doppelklick auf **`Start_Concert_Windows.bat`**. Die Datei legt die `.mod`-Datei für den Launcher an und startet `ConcertBridge.exe`.
* **Linux / macOS:**
  ```bash
  pip install -r bridge/requirements.txt   # einmalig
  ./Start_Concert_Linux_Mac.sh
  ```

### Schritt 3 — HOI4 starten (mit Debug-Konsole)
1. Steam → Rechtsklick auf *Hearts of Iron IV* → **Eigenschaften → Startoptionen** → eintragen:
   ```
   -debug
   ```
   (Unter Linux mit Proton z. B. `%command% -debug`.)
2. Im Paradox-Launcher **nur** die Mod **`Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen`** aktivieren.
3. Eine **Nicht-Ironman**-Kampagne starten oder laden.

### Schritt 4 — Kostenlosen KI-Key eintragen
1. Im Spiel oben in der Topbar auf den **Diplomatie-Button** klicken → Tab **KI-SETUP**.
2. Anbieter wählen und auf **„Gratis-Key“** klicken (öffnet die Key-Seite):
   | Anbieter | Standardmodell | Hinweis |
   |---|---|---|
   | **OpenRouter** (Standard) | `nvidia/nemotron-3-ultra-550b-a55b:free` | 50 Gratis-Anfragen/Tag, `$0`-Schutz aktiv |
   | **Groq** | `llama-3.3-70b-versatile` | sehr schnell, großzügiges Gratis-Kontingent |
   | **Google Gemini** | `gemini-2.5-flash` | gratis über Google AI Studio |
   | OpenAI / Claude / Ollama | frei wählbar | Ollama nur, wenn du ein lokales Modell willst |
3. Key einfügen → **Speichern** → **Verbindung testen**.

> [!TIP]
> Meldet OpenRouter *„Gratis-Tageslimit erreicht“*, wechsle einfach zu **Groq** oder **Google Gemini**.

### Schritt 5 — Verhandeln
1. Tab **DIPLOMATIE** → Land in der Liste wählen → Nachricht schreiben (z. B. *„Ich biete 2 Zivilfabriken für Kosovo“*).
2. Gebiete kannst du auch **direkt auf der Karte** markieren: Staat anklicken → **+ Angebot / + Forderung / + Anspruch**.
3. Stimmt die KI zu oder macht ein Gegenangebot, wird **„Vertrag unterzeichnen“** aktiv. Klick darauf, und der Vertrag wird über die Konsole im Hintergrund im Spiel ausgeführt. Die Konsole schließt sich danach automatisch.
4. Weitere Tabs: **GRUPPEN** (Konferenzen mit 2–8 Nationen), **DIREKTIVEN** (freie Staatsanweisungen), **VERTRÄGE** (Vertrag manuell zusammenstellen).

### Fehlerbehebung
| Problem | Lösung |
|---|---|
| Vertrag wird nicht ausgeführt | HOI4 mit `-debug` starten, keine Ironman-Kampagne. Notfalls Konsole öffnen (`^` / `Alt+Shift+C`) und `run d.txt` eingeben. |
| `KI-API Fehler … 429` / Tageslimit | Im Tab **KI-SETUP** auf Groq oder Gemini wechseln. |
| Overlay erscheint nicht | Startskript erneut ausführen; unter Linux mit `./Start_Concert_Linux_Mac.sh --restart`. |
| Mod fehlt im Launcher | Prüfen, ob der Ordner `concert_of_powers` direkt im `mod`-Ordner liegt, dann Startskript erneut ausführen. |

---

## 🇩🇪 Features

### KI-Diplomatie & Staatsverträge
* **Staatsoberhaupt-Rollenspiel:** Jede Nation antwortet als ihr amtierendes Staatsoberhaupt, passend zu Ideologie, Wirtschaftskraft, Militärstärke und Kriegslage.
* **Verträge:** Gebietsabtretungen, Claims, Zivilfabriken (1 Jahr), Waffen, Treibstoff, Politische Macht, Rohstoffrechte, Nichtangriffspakt, Durchmarsch, Bündnis, Garantie, Embargo, Kriegseintritt, Annexion sowie Vasallentum in beide Richtungen (**Partner wird Vasall** / **Wir werden Vasall**).
* **Frieden im Krieg:** Verhandlungsfrieden mit Gebietsabtretungen, Claims oder Reparationen; die KI bewertet das anhand von Kapitulationsfortschritt und Truppenstärke.
* **Proaktive Depeschen:** Andere Staaten schreiben dich je nach Weltlage von sich aus an.
* **Standalone-Modus ohne Overlay:** Die Events `eu_diplo_events.10`–`14` und das Vertragsfenster im Spiel funktionieren auch ganz ohne Python oder API.

### All-in-One-Ersatz für Utility-Mods
* Alle gesperrten Divisionsvorlagen entsperrt, flüssigere Kamera, Vasallen in Overlord-Farbe.
* Historische Partei-, Länder- und Bündnisnamen (DE/EN) für 36+ Nationen.
* Dynamisches KI-Divisionslimit nach Fabriken und optionale *Clean Map* über Spielregeln.

### Karte & Kampagne
* Neue Staaten u. a. Basel, Korfu, Ioannina, Podgorica, Skopje, Maastricht, Eupen-Malmedy, Nancy sowie zusätzliche Balkanstaaten (`1091`–`1094`), mit Endonymen je nach Besitzer.
* **Albanien:** eigener Fokusbaum (17 Fokusse), Entscheidungen und formbare Nationen (*Shqipëria*, *Illyrisches Reich*).
* Grenz- und Kerngebietsentscheidungen für `GER`, `ITA`, `BUL` und weitere.

---

## 🇬🇧 English Summary

**Concert of Powers (`v3.3.0`)** is an all-in-one *Hearts of Iron IV (v1.20.\*)* overhaul: new Balkan/Western Europe states, an Albanian focus tree, unlocked division templates, and an **AI diplomacy overlay**. You chat with heads of state through OpenRouter, Groq, Google Gemini, OpenAI, Claude or Ollama, and signed treaties run live in your game via the debug console (`eval_effect`).

**Quick setup:** download the release ZIP → extract to your HOI4 `mod` folder → run `Start_Concert_Windows.bat` / `Start_Concert_Linux_Mac.sh` → launch HOI4 with `-debug` (non-Ironman) → enable the mod → add a free API key under **KI-SETUP**.

---

## 🛠️ Developer Build & CI Checks
Rebuild generated Clausewitz files from `tools/mod_parts/` (requires a local HOI4 install):
```bash
python3 tools/build_mod.py --install-local
```
CI-safe checks (work without HOI4 installed):
```bash
python3 tools/validate_repo.py
HOI4_CI_NO_GAME=1 python3 bridge/concert_bridge.py --self-test
```

## License
Released under the [MIT License](LICENSE). Clean-room custom code & procedural assets only; no third-party workshop mods are redistributed.
