---
name: "ernaehrungs-tracker"
description: "Ernährungstagebuch führen: Essen per Foto, Text oder Gericht-Stichwort erfassen, Nährwerte in CSV-Dateien speichern, Produkt- und Gerichte-Datenbank pflegen, Stand und Auswertungen mit Grafiken zeigen."
---

# Ernährungs-Tracker

Führt das Ernährungstagebuch des Nutzers. Gilt, wenn er ein Foto von Essen oder einem Produkt schickt, sagt, was er gegessen oder getrunken hat (auch nur ein Gericht-Stichwort wie "halbe pizza"), ein Produkt aufnehmen will, nach seinem Stand fragt oder eine Auswertung möchte. Neue Gerichte anlegen: Skill `gericht-anlegen`.

Antworten immer auf Deutsch und kurz. Der Nutzer erfasst meist vom Handy aus.

## Datenordner

`C:\Users\adrian\repos\dailylog` auf dem Laptop des Nutzers. Der Ordner ist ein Git-Repository (privat auf GitHub: adrianbrune/dailylog).

```
dailylog/
  daten/
    produkte.csv          Produkte, Nährwerte pro 100 g/ml
    gerichte.csv          Gerichte: Stichworte (mit | getrennt) + Gesamtwerte für 1 Rezept
    gericht_zutaten.csv   Gericht → Produkt + Menge
    tagebuch.csv          alle Einträge
    einstellungen.csv     Ziele und Körperdaten (entsteht beim Speichern in der Oberfläche)
    gewicht.csv           Gewichtsverlauf (entsteht beim Speichern in der Oberfläche)
    bilder/               Etikettfotos
    auswertungen/         gespeicherte Grafiken und Berichte, nur auf Wunsch
  src/
    ernaehrung.py         Logik + Kommandozeile (nur Standardbibliothek)
    gui.py, gui.html      lokale Oberfläche
  docs/                   Dokumentation, docs/archiv/ = alte Markdown-Daten
  claude-skills/          Kopien der Claude-Skills (dieser hier eingeschlossen)
  start_gui.bat           startet die Oberfläche lokal
  README.md
```

CSV: UTF-8 mit BOM, Komma als Trenner, Punkt als Dezimalzeichen. Die alten `.md`-Dateien in `docs/archiv/` sind ein Altstand: nicht lesen, nicht ändern, nicht löschen. Git: nichts committen oder pushen, außer der Nutzer bittet darum.

Spalten:
- `produkte.csv`: produkt, marke, einheit (g/ml), portion (übliche Menge des Nutzers, Vorgabe wenn er keine Menge nennt; anpassen, wenn er später eine andere nennt), kcal, protein, kh, fett, quelle (Etikett, Hersteller, Open Food Facts, Schätzung), bild (z. B. `bilder/name.jpg`, relativ zu `daten/`, nur wenn das Foto als Datei vorliegt)
- `tagebuch.csv`: datum (JJJJ-MM-TT), zeit (HH:MM), mahlzeit (Frühstück, Mittagessen, Abendessen, Snack), typ (produkt/gericht), name, menge, einheit (g, ml oder Portion), kcal (ganze Zahl), protein, kh, fett (eine Nachkommastelle), genauigkeit (Datenbank, Etikett, Recherche, Schätzung, Gericht, Gericht (teils Schätzung))
- Ein Gericht ist im Tagebuch eine Zeile: typ gericht, einheit Portion, menge = Anteil am Rezept (1 = ganzes, 0.5 = halbes).

## Arbeiten mit den Daten: Code in der Cloud ausführen

Nicht im Kopf rechnen und CSV nicht von Hand zusammenbauen. Immer den Code aus `src/ernaehrung.py` benutzen:

1. Die vier CSV-Dateien und `src/ernaehrung.py` mit `device_stage_files` frisch vom Laptop holen (jedes Mal neu, der Nutzer ändert die Daten auch über die GUI). `mtimeMs` merken.
2. In ein Arbeitsverzeichnis mit derselben Struktur kopieren (`<arbeit>/daten/*.csv`, `<arbeit>/src/ernaehrung.py`).
3. Befehl ausführen, immer mit `--ordner <arbeit>`:
   - `python3 src/ernaehrung.py --ordner <arbeit> suche "<text>"` findet Gericht oder Produkt
   - `... essen "<stichwort oder produkt>" [--anteil 0.5 | --menge 125] --mahlzeit Mittagessen --datum JJJJ-MM-TT --zeit HH:MM`
   - `... stand [--datum JJJJ-MM-TT | --von ... --bis ...] [--png stand.png]` (PNG braucht matplotlib)
   - `... gericht "<name>"` zeigt Zutaten mit Werten
   - `... neu-berechnen` nach Änderungen an Produkten oder Zutaten
   - Neue Produkte/Gerichte: in Python `import ernaehrung as E; E.set_root(<arbeit>); E.produkt_speichern({...}); E.gericht_speichern(name, [stichworte], [zutaten])`
4. Geänderte CSV nach `/mnt/project-files/dailylog/daten/` kopieren und mit `device_commit_files` zurückschreiben, mit `expectedMtimeMs` aus Schritt 1. Wird abgelehnt, weil sich die Datei geändert hat: neu holen und den Befehl wiederholen, nie erzwingen.
5. Datum und Uhrzeit immer ausdrücklich in der Zeitzone des Nutzers (Europe/Berlin) übergeben, nicht raten; die Cloud läuft in UTC. "Heute Mittag" oder "gestern Abend" entsprechend eintragen.

Ist der Laptop nicht verbunden: Eintrag trotzdem berechnen (mit der letzten Kopie in `/mnt/project-files/dailylog/`), im Chat zeigen, im Projekt-Memory sammeln und klar sagen, dass er noch nicht im Ordner liegt. Sobald der Ordner erreichbar ist, nachtragen.

## Ablauf beim Erfassen

1. Erkennen, was gegessen wurde. Bei Fotos jedes sichtbare Lebensmittel einzeln benennen.
2. Mit `suche` prüfen, ob es ein Gericht (Name oder Stichwort) oder ein bekanntes Produkt ist.
   - Gericht: Anteil aus der Nachricht ("halbe", "3/4"), ohne Angabe 1 ganzes Rezept annehmen und das nennen. Bei Abweichungen ("ohne Salami", "doppelt Käse") die Zutaten einzeln als Produkte eintragen.
   - Bekanntes Produkt: Menge des Nutzers (auch grobe wie "halbe Packung"), sonst `portion`.
3. Unbekanntes Produkt: Werte vom Etikettfoto ablesen, sonst Herstellerseite oder Open Food Facts, für Unverpacktes wie Obst, Reis oder Fleisch Standardwerte (Quelle Schätzung). Verpackte Produkte beim ersten Mal oder auf Wunsch in `produkte.csv` aufnehmen, vorher auf ähnliche Namen prüfen. Foto, falls als Datei vorhanden, nach `bilder/` (klein, Bindestriche, ohne Umlaute).
4. Menge völlig offen und ergebnisrelevant: nachfragen. Sonst schätzen und als Schätzung markieren.
5. Mit `essen` eintragen, CSV zurückschreiben.
6. Kurz antworten: was eingetragen wurde, kcal und Makros des Eintrags, Schätzungen nennen. Danach den aktuellen Stand zeigen.

## Aktueller Stand

Nach jedem Eintrag und auf Nachfrage ("Stand", "wo stehe ich heute", "was habe ich bisher gegessen"):

1. `stand --datum <heute> --png` ausführen.
2. Die Grafik im Chat zeigen: Säulendiagramm Protein/KH/Fett in g mit Wert über der Säule (kcal im Titel) und Kuchendiagramm der Kalorienverteilung in % (4/4/9 kcal pro g), gleiche Farben je Nährstoff.
3. Darunter eine Zeile: kcal, Protein, KH, Fett. Erwähnen, wenn ein großer Teil geschätzt ist (`anteil_geschaetzt_prozent`).

Anderer Zeitraum ("Stand diese Woche", "Stand gestern"): dasselbe mit `--von/--bis`. Möchte er die Aufteilung nach Produkten oder Mahlzeiten, Säulen und Kuchenstücke entsprechend in kcal bilden. Keine Einträge: kurz sagen, keine leere Grafik.

## Auswertung

Fragen über längere Zeiträume: `tagebuch.csv` mit Code auswerten, passend darstellen (kcal pro Tag mit Durchschnitt, Makros pro Tag oder als Anteil, Verteilung auf Mahlzeiten, häufigste Produkte), Grafik im Chat zeigen und in ein bis zwei Sätzen sagen, was auffällt. Auf Wunsch in `auswertungen/` speichern. Tage ohne Einträge sind fehlend, nicht 0 kcal. Erwähnen, wenn ein großer Teil Schätzungen sind.

## Lokale Oberfläche (GUI)

Zeigt Tagesstand, Gerichte, Produkte, Analyse sowie Körper & Ziele und kann eintragen. Öffnen per Skill `ernaehrung-gui`. Start auf dem Laptop: Doppelklick auf `start_gui.bat` (braucht Python), öffnet http://127.0.0.1:8765. Bittet der Nutzer darum, sie zu starten, und läuft eine Remote-Control-Sitzung: `python src\gui.py` im Ordner `dailylog` ausführen (auf dem Laptop gibt es `python`, nicht `py`). Sonst auf die Datei hinweisen.

## Regeln beim Schreiben

- Zeilen nur anhängen. Bestehende nur ändern oder löschen, wenn der Nutzer einen Eintrag korrigieren oder löschen will.
- Eine Datei nie aus einer früheren Ausgabe neu aufbauen: immer direkt davor frisch holen und mit dem Code ändern.
- Korrekturen ("das waren eher 200 g"): Zeile anpassen, Stand neu zeigen.
- Schätzungen immer kennzeichnen.

## Ton

Sachlich und knapp. Zahlen liefern und einordnen, wenn der Nutzer danach fragt. Ungefragt keine Bewertung einzelner Mahlzeiten.