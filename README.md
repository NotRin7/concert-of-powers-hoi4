# Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen (HOI4 v1.20.*)
### Concert of Powers — All-in-One Standalone Mod & Cross-Platform AI Diplomacy Overlay

> **All-in-One Standalone Mod (`v3.3.1`)** — du brauchst **nur diese eine Mod**.
> Neue Balkan-/Westeuropa-Grenzen, Albanien-Fokusbaum, entsperrte Divisionsvorlagen, Staatsverträge (inkl. Annexion & Vasallen) und ein **KI-Diplomatie-Overlay**, in dem du per Chat mit den Staatsoberhäuptern verhandelst. Ausgehandelte Verträge werden **direkt im laufenden Spiel** umgesetzt.
> 
> 🇬🇧 *All-in-one overhaul with new borders, an Albanian focus tree, treaties and an **AI diplomacy overlay**: chat with heads of state, and signed treaties are applied **live in your running game**.*

**Sprache / Language:** [🇩🇪 Deutsch](#-setup-anleitung-schritt-für-schritt) · [🇬🇧 English](#-setup-guide-step-by-step)

---

## 🇩🇪 Setup-Anleitung (Schritt für Schritt)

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

## 🇩🇪 Features (Deutsch)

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

## 🇬🇧 Setup Guide (Step by Step)

### Requirements
| | Windows | Linux (Steam/Proton) | macOS |
|---|---|---|---|
| Hearts of Iron IV | v1.20.* (Steam) | v1.20.* (Steam, Proton) | v1.20.* |
| Python | not needed (`ConcertBridge.exe` included) | Python 3.10+ | Python 3.10+ |
| Python packages | – | `PySide6`, `Pillow`, `requests` | `PySide6`, `Pillow`, `requests` |
| AI API key | free (see step 4) | free | free |

> [!IMPORTANT]
> **No Ironman campaigns!** Live treaty execution uses the HOI4 console, which is disabled in Ironman and multiplayer.

### Step 1 — Download the mod
Download `Concert_of_Powers_HOI4_Mod.zip` from **[Releases](https://github.com/NotRin7/concert-of-powers-hoi4/releases/latest)** and extract the `concert_of_powers` folder into your HOI4 mod folder:

* **Windows:** `%USERPROFILE%\Documents\Paradox Interactive\Hearts of Iron IV\mod\`
* **Linux (Proton):** `~/.local/share/Steam/steamapps/compatdata/394360/pfx/drive_c/users/steamuser/Documents/Paradox Interactive/Hearts of Iron IV/mod/`
* **macOS:** `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/`

Or via Git:
```bash
git clone https://github.com/NotRin7/concert-of-powers-hoi4.git concert_of_powers
```

### Step 2 — Register the mod & start the overlay
* **Windows:** double-click **`Start_Concert_Windows.bat`**. It creates the launcher `.mod` file and starts `ConcertBridge.exe`.
* **Linux / macOS:**
  ```bash
  pip install -r bridge/requirements.txt   # once
  ./Start_Concert_Linux_Mac.sh
  ```

### Step 3 — Launch HOI4 (with debug console)
1. Steam → right-click *Hearts of Iron IV* → **Properties → Launch Options** → add:
   ```
   -debug
   ```
   (On Linux with Proton, e.g. `%command% -debug`.)
2. In the Paradox Launcher, enable **only** the mod **`Konzert der Mächte: KI-Diplomatie, Staatsverträge & Neue Grenzen`**.
3. Start or load a **non-Ironman** campaign.

### Step 4 — Add a free AI key
1. In-game, click the **Diplomacy button** in the top bar → tab **KI-SETUP**.
2. Pick a provider and click **"Gratis-Key"** (opens the key page):
   | Provider | Default model | Note |
   |---|---|---|
   | **OpenRouter** (default) | `nvidia/nemotron-3-ultra-550b-a55b:free` | 50 free requests/day, `$0` guard enabled |
   | **Groq** | `llama-3.3-70b-versatile` | very fast, generous free tier |
   | **Google Gemini** | `gemini-2.5-flash` | free via Google AI Studio |
   | OpenAI / Claude / Ollama | your choice | Ollama only if you want a local model |
3. Paste the key → **Save** → **Test connection**.

> [!TIP]
> If OpenRouter reports *"Gratis-Tageslimit erreicht"* (daily free limit reached), just switch to **Groq** or **Google Gemini**.

### Step 5 — Negotiate
1. Tab **DIPLOMATIE** → pick a country from the list → write a message (e.g. *"I offer 2 civilian factories for Kosovo"*). You can write in English or German.
2. You can also mark states **directly on the map**: click a state → **+ Angebot** (offer) / **+ Forderung** (demand) / **+ Anspruch** (claim).
3. Once the AI accepts or makes a counter-offer, **"Vertrag unterzeichnen"** (sign treaty) becomes active. Click it and the treaty is executed in-game through the console in the background. The console closes automatically afterwards.
4. More tabs: **GRUPPEN** (conferences with 2–8 nations), **DIREKTIVEN** (free-form state directives), **VERTRÄGE** (build a treaty manually).

> [!NOTE]
> The overlay UI itself is currently in German; the in-game mod is localised in German and English.

### Troubleshooting
| Problem | Fix |
|---|---|
| Treaty is not executed | Launch HOI4 with `-debug`, no Ironman. As a fallback, open the console (`^`/`~` or `Alt+Shift+C`) and type `run d.txt`. |
| `KI-API Fehler … 429` / daily limit | Switch to Groq or Gemini in the **KI-SETUP** tab. |
| Overlay does not appear | Run the start script again; on Linux use `./Start_Concert_Linux_Mac.sh --restart`. |
| Mod missing in launcher | Make sure the `concert_of_powers` folder sits directly in the `mod` folder, then run the start script again. |

---

## 🇬🇧 Features (English)

### AI diplomacy & treaties
* **Head-of-state roleplay:** every nation answers as its current head of state, based on ideology, economy, military strength and war situation.
* **Treaties:** territory transfers, claims, civilian factories (1 year), equipment, fuel, political power, resource rights, non-aggression pact, military access, alliance, guarantee, embargo, joining wars, annexation and vassalage in both directions (**partner becomes vassal** / **we become vassal**).
* **Peace during war:** negotiated peace with ceded territory, claims or reparations; the AI judges it by surrender progress and troop strength.
* **Proactive dispatches:** other countries contact you on their own depending on the world situation.
* **Standalone mode without overlay:** events `eu_diplo_events.10`–`14` and the in-game treaty window work without Python or any API.

### All-in-one replacement for utility mods
* All locked division templates unlocked, smoother camera, puppets in overlord colour.
* Historical party, country and faction names (DE/EN) for 36+ nations.
* Dynamic AI division cap by factory count and optional *Clean Map* via game rules.

### Map & campaign
* New states incl. Basel, Corfu, Ioannina, Podgorica, Skopje, Maastricht, Eupen-Malmedy, Nancy plus additional Balkan states (`1091`–`1094`), with owner-based endonyms.
* **Albania:** dedicated focus tree (17 focuses), decisions and formable nations (*Shqipëria*, *Illyrian Empire*).
* Border and core decisions for `GER`, `ITA`, `BUL` and more.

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
