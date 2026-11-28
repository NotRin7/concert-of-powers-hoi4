# Projektregeln: Konzert der Mächte (Concert of Powers)

## 1. Strikte Trennung von `concert-of-powers_ironclad-hoi4`
- Dieses Repository (`concert-of-powers-hoi4`) ist die **Kern-Mod** und muss **strikt getrennt** von der optionalen Expansion-Visuals-Mod `https://github.com/Geronimo1106/concert-of-powers_ironclad-hoi4` bleiben.
- Es dürfen **keine** Farben, eingefärbte Icons, grafische Overhauls, UI-Reskins oder sonstige Features aus `concert-of-powers_ironclad-hoi4` in dieses Repository übernommen oder vorausgesetzt werden.
- **Wichtig bei Screenshots:** Falls Gameplay-Screenshots bunte Topbar-/Menü-Icons oder besondere Farbgebungen zeigen, stammen diese aus der optionalen Visuals-Mod (`concert-of-powers_ironclad-hoi4`) und sind **nicht** als Design-Vorlage für diese Kern-Mod zu verwenden.
- Datei-Überschreibungen sind möglichst schlank und sauber zu halten, damit optionale Visuals-Mods wie `concert-of-powers_ironclad-hoi4` problemlos darüber geladen werden können.

## 2. Original Vanilla HOI4 als verbindliche Design- & Feature-Referenz
- Sämtliche neuen UI-Elemente, Topbar-Knöpfe, Icons, Sprites, Farbpaletten (dunkler Stahl, gealtertes Messing/Gold, Clausewitz-Typografie), Layouts und Spielmechaniken (z. B. diplomatische Annexion wie in Vanilla `annex_country`, Autonomiestufen, Staatsverträge) müssen sich **strikt am Original-Design und den Original-Features von Vanilla *Hearts of Iron IV*** orientieren.
- Ausschließlich reine **HOI4-Terminologie** verwenden (keine Fremdspiel-Begriffe wie „EU4“ in sichtbaren UI-Texten, Tooltips oder Lokalisierungsdateien).

## 3. Build- & Validierungs-Workflow
- Generierte Mod-Dateien (`common/`, `events/`, `gfx/`, `history/`, `interface/`, `localisation/`, `map/`) immer über die Python-Generatoren unter `tools/mod_parts/` und `tools/build_mod.py` erzeugen statt manuell auseinanderlaufen zu lassen.
- Änderungen nach jedem Build prüfen mit:
  - `python3 tools/validate_repo.py --game-dir "<HOI4_PATH>"`
  - `python3 bridge/concert_bridge.py --self-test`
