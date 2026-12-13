---
name: "gericht-anlegen"
description: "Neues Gericht für die Ernährungs-Datenbank abfragen und anlegen (/gericht-anlegen): Name, Zutaten mit Mengen, Etikettfotos, dann Produkte und Gericht in den CSV-Dateien speichern."
---

# Gericht anlegen

Legt ein wiederkehrendes Gericht an, damit der Nutzer es später nur per Stichwort ins Tagebuch übernehmen kann. Baut auf dem Skill `ernaehrungs-tracker` auf: gleicher Ordner (`C:\Users\adrian\repos\dailylog`, Daten in `daten/`), gleiche CSV-Dateien, gleicher Weg, den Code `src/ernaehrung.py` in der Cloud auszuführen (Dateien frisch holen, rechnen, zurückschreiben). Antworten auf Deutsch, kurz, eine Frage pro Nachricht (Nutzer schreibt vom Handy).

## Ablauf

1. **Name**: "Wie heißt das Gericht?" Danach Stichworte vorschlagen, unter denen er es aufrufen will (z. B. "pizza, proteinpizza").
2. **Zutaten**: "Welche Produkte sind drin, mit Menge?" Freitext oder Liste akzeptieren. Grobe Mengen ("halbe Packung", "1 Ei") in g/ml umrechnen und als Schätzung markieren.
3. **Abgleich**: Jede Zutat mit `suche` in `produkte.csv` prüfen, auch unter ähnlichem Namen. Kurz zeigen, welche schon bekannt sind.
4. **Fotos**: Nur für unbekannte verpackte Produkte nach einem Foto der Nährwerttabelle fragen (alle auf einmal, in einer Nachricht). Werte pro 100 g/ml ablesen, Foto nach `daten/bilder/` (Dateiname klein, Bindestriche, ohne Umlaute). Unverpacktes (Ei, Mehl, Obst, Fleisch) mit Standardwerten, Quelle "Schätzung". Ohne Foto: Herstellerseite oder Open Food Facts, Quelle "Recherche".
5. **Berechnen** mit dem Code, nicht im Kopf: Makros je Zutat und Summe für das ganze Rezept.
6. **Bestätigen lassen**: Zutatenliste mit Mengen und Gesamtwerten zeigen, Schätzungen markieren, "Passt so?" Erst danach speichern.
7. **Speichern** (in Python, Arbeitskopie wie im `ernaehrungs-tracker`):
   ```python
   import ernaehrung as E
   E.set_root(arbeit)
   E.produkt_speichern({"produkt": ..., "marke": ..., "einheit": "g", "portion": ..., "kcal": ..., "protein": ..., "kh": ..., "fett": ..., "quelle": "Etikett", "bild": "bilder/...jpg"})
   E.gericht_speichern("Name", ["stichwort1", "stichwort2"],
       [{"produkt": "...", "menge": 100, "einheit": "g", "genauigkeit": "Datenbank"}],
       genauigkeit="teils Schätzung")
   ```
   `produkt` in den Zutaten exakt wie in `produkte.csv`. Die Gesamtwerte (ganzes Rezept) und das Datum `stand` setzt der Code. Danach `produkte.csv`, `gerichte.csv`, `gericht_zutaten.csv` zurück auf den Laptop schreiben. Gibt es das Gericht schon, meldet der Code einen Fehler: dann fragen, ob ersetzt (`ersetzen=True`) oder als Variante (z. B. "Protein-Pizza 2") angelegt wird. Nichts überschreiben ohne Rückfrage.
8. Fragen, ob er es heute gegessen hat und welchen Anteil. Wenn ja, mit `essen` eintragen und Tagesstand zeigen.

## Ändern

Sagt der Nutzer "in der Pizza sind jetzt 150 g Mozzarella": Gericht mit geänderter Zutatenliste und `ersetzen=True` neu speichern. Alte Tagebuchzeilen bleiben unverändert.

## Laptop nicht verbunden

Abfrage trotzdem durchführen, Ergebnis im Chat zeigen, im Projekt-Memory festhalten und sagen, dass es nachgetragen wird, sobald der Ordner erreichbar ist.