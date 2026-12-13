# Ernährung

Pfade relativ zum Repo-Ordner (`C:\Users\adrian\repos\dailylog`).

- `daten/` – die Datenbank als CSV (UTF-8, Komma als Trenner, Punkt als Dezimalzeichen)
  - `produkte.csv` – Produkte, Nährwerte pro 100 g/ml
  - `gerichte.csv` – Gerichte mit Stichworten (durch `|` getrennt) und Gesamtwerten für ein ganzes Rezept
  - `gericht_zutaten.csv` – welches Gericht aus welchen Produkten in welcher Menge besteht
  - `tagebuch.csv` – alle Einträge; Gerichte als eine Zeile mit Anteil (0.5 = halbes Rezept)
  - `einstellungen.csv` – Ziele und Körperdaten (entsteht beim ersten Speichern im Reiter „Körper & Ziele“)
  - `gewicht.csv` – Gewichtsverlauf (datum, gewicht, koerperfett, notiz)
  - `bilder/` – Etikettfotos; die Spalte `bild` in `produkte.csv` enthält den Pfad relativ zu `daten/`, z. B. `bilder/mozzarella.jpg`
- `src/` – Python-Code (nur Standardbibliothek): `ernaehrung.py` (Logik + Kommandozeile), `gui.py` + `gui.html` (Oberfläche)
- Reiter **Analyse**: Grafiken und Statistik für einen Zeitraum (7-Tage-Schnitt, Makros pro Tag, Zielerreichung, Mahlzeiten, Wochentage, Kalender, Uhrzeiten, Pareto der Kalorienquellen, Proteindichte, Energiebilanz, Gewichtstrend). Reiter **Körper & Ziele**: Bedarfsrechner, Gewicht, Protein-Rechner. Auch per `python src/ernaehrung.py analyse --von … --bis …`.
- Claude-Skill `ernaehrung-oberflaeche` (`%USERPROFILE%\.claude\skills\ernaehrung-oberflaeche`, Kopie in `claude-skills/`) startet und öffnet die Oberfläche.
- `start_gui.bat` – Doppelklick startet die Oberfläche im Browser (http://127.0.0.1:8765). Braucht Python 3.9+.
- Anderer Datenordner: `--ordner <Repo-Ordner>` oder Umgebungsvariable `ERNAEHRUNG_ORDNER`; erwartet wird jeweils der Ordner, der `daten/` enthält.

Die alten Markdown-Dateien (`docs/archiv/produkte.md`, `docs/archiv/gerichte.md`, `docs/archiv/tagebuch/`) sind der Stand vor der CSV-Umstellung und werden nicht mehr gepflegt. `docs/archiv/_sicherung_2026-12-13/` ist eine Sicherung des Codes vom 13.12.2026.
