# dailylog

Persönliches Logbuch. Bisher enthalten: Ernährungstracking mit einer Produkt- und Gerichte-Datenbank, eine lokale Oberfläche zum Eintragen und Auswerten sowie die Claude-Skills, die damit arbeiten.

## Ordnerstruktur

```
dailylog/
├── README.md
├── .gitignore
├── start_gui.bat          Doppelklick startet die Oberfläche
├── daten/                 Datenbank (CSV) und Etikettfotos
│   ├── produkte.csv
│   ├── gerichte.csv
│   ├── gericht_zutaten.csv
│   ├── tagebuch.csv
│   ├── einstellungen.csv  (entsteht beim ersten Speichern der Ziele)
│   ├── gewicht.csv        (entsteht beim ersten Gewichtseintrag)
│   └── bilder/
├── src/                   Python-Code (nur Standardbibliothek)
│   ├── ernaehrung.py      Logik und Kommandozeile
│   ├── gui.py             lokaler Webserver der Oberfläche
│   └── gui.html           Oberfläche
├── docs/
│   ├── ernaehrung.md      Beschreibung der Daten und Funktionen
│   └── archiv/            alte Markdown-Dateien und Code-Sicherung
└── claude-skills/         Skills für Claude
```

## Oberfläche starten

Voraussetzung: Python 3.9 oder neuer.

- Doppelklick auf `start_gui.bat` (nutzt `python`, sonst `py`), oder
- `python src\gui.py`

Die Oberfläche läuft nur lokal unter http://127.0.0.1:8765. Optionen: `--port 9000`, `--kein-browser`, `--ordner <Repo-Ordner>`.

Reiter: Tag, Gerichte, Produkte, Zeitraum, Analyse, Körper & Ziele.

## Kommandozeile

```
python src\ernaehrung.py stand                                   # heute
python src\ernaehrung.py stand --von 2026-12-07 --bis 2026-12-13
python src\ernaehrung.py suche pizza
python src\ernaehrung.py essen "halbe pizza" --mahlzeit Mittagessen
python src\ernaehrung.py essen Mozzarella --menge 125 --mahlzeit Snack
python src\ernaehrung.py gericht pizza
python src\ernaehrung.py analyse --von 2026-12-01 --bis 2026-12-31
python src\ernaehrung.py neu-berechnen
```

Ausgabe als JSON. Standardmäßig wird der Elternordner von `src` als Wurzel verwendet; ein anderer Ordner geht mit `--ordner <Pfad>` oder der Umgebungsvariable `ERNAEHRUNG_ORDNER`. Der Ordner muss `daten/` enthalten.

## Datenformat

Alle Dateien: UTF-8, Komma als Trenner, Punkt als Dezimalzeichen.

| Datei | Spalten | Inhalt |
|---|---|---|
| `produkte.csv` | produkt, marke, einheit, portion, kcal, protein, kh, fett, quelle, bild | Nährwerte pro 100 g bzw. 100 ml; `bild` relativ zu `daten/`, z. B. `bilder/mozzarella.jpg` |
| `gerichte.csv` | gericht, stichworte, kcal, protein, kh, fett, genauigkeit, stand | Gesamtwerte für ein ganzes Rezept; Stichworte durch `\|` getrennt |
| `gericht_zutaten.csv` | gericht, produkt, menge, einheit, genauigkeit | Zutaten je Gericht |
| `tagebuch.csv` | datum, zeit, mahlzeit, typ, name, menge, einheit, kcal, protein, kh, fett, genauigkeit | ein Eintrag pro Zeile; Gerichte mit Anteil (0.5 = halbes Rezept) |
| `einstellungen.csv` | schluessel, wert | Körperdaten und Ziele |
| `gewicht.csv` | datum, gewicht, koerperfett, notiz | Gewichtsverlauf |

## Claude-Skills

Im Ordner `claude-skills/`:

- `ernaehrungs-tracker` – Essen per Foto, Text oder Stichwort erfassen, Datenbank pflegen, Tagesstand mit Grafiken zeigen.
- `gericht-anlegen` – neues Gericht mit Zutaten abfragen und anlegen.
- `ernaehrung-gui` – Oberfläche auf dem Laptop öffnen (aus einem Claude-Projekt heraus).
- `ernaehrung-oberflaeche` – Oberfläche lokal starten und öffnen (Claude Code). Kopie des Skills unter `%USERPROFILE%\.claude\skills\ernaehrung-oberflaeche`; beide Fassungen identisch halten.

## Hinweis

Ziele, Grund- und Gesamtumsatz, Energiebilanz und daraus abgeleitete Fettwerte sind Schätzungen nach Formeln (Mifflin-St Jeor bzw. Katch-McArdle) und ersetzen keine Messung oder Beratung. Nährwerte ohne Etikettangabe sind ebenfalls Schätzungen; die Spalte `genauigkeit` kennzeichnet das.
