---
name: ernaehrung-oberflaeche
description: Öffnet die lokale Ernährungs-Oberfläche (Python-App im Repo C:\Users\adrian\repos\dailylog, http://127.0.0.1:8765) im Browser und startet sie vorher, falls sie nicht läuft. Verwenden, wenn Adrian die Oberfläche, die Ernährungs-App, die Analyse, Grafiken/Diagramme zur Ernährung, den Gewichtsverlauf oder die Rechner (Bedarf, Protein) sehen oder öffnen will, oder /ernaehrung-oberflaeche aufruft.
---

# Ernährungs-Oberfläche öffnen

Die Oberfläche ist eine lokale Python-App (nur Standardbibliothek) im Ordner `C:\Users\adrian\repos\dailylog\src` (`gui.py` + `gui.html`, Logik in `ernaehrung.py`). Daten: `C:\Users\adrian\repos\dailylog\daten\*.csv`, Etikettfotos: `C:\Users\adrian\repos\dailylog\daten\bilder\`.

## Ablauf

1. Startskript ausführen (PowerShell):
   ```
   powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\ernaehrung-oberflaeche\start.ps1"
   ```
   Optionen:
   - `-Reiter <name>` öffnet direkt einen Reiter: `tag`, `gerichte`, `produkte`, `zeitraum`, `analyse`, `koerper`.
     Passend wählen: „Analyse/Grafiken/Auswertung“ → `analyse`; „Gewicht/Ziele/Bedarf/Rechner“ → `koerper`.
   - `-Neustart` beendet eine laufende (evtl. alte) Version und startet neu – nötig nach Änderungen an den `.py`-Dateien.
   - `-KeinBrowser` nur starten/prüfen, ohne Browser.
   Das Skript prüft Python (`python`, sonst `py`), startet die App losgelöst (läuft weiter, wenn die Sitzung endet), prüft `/api/stand` und `/api/analyse` und öffnet den Standardbrowser.
2. Ausgabe kurz auf Deutsch melden: läuft/gestartet, Adresse, eventuelle FEHLER/WARNUNG im Wortlaut.
3. Bei „Python nicht gefunden“: melden und aufhören, nichts installieren.

Ist Adrian per Handy verbunden, sieht er den Browser auf dem Laptop nicht: dann sagen, dass die Oberfläche auf dem Laptop offen ist (http://127.0.0.1:8765, nur lokal erreichbar).

## Was die Oberfläche kann (für Rückfragen)

- **Tag**: Essen eintragen, Tagesstand mit Säulen (g) und Kuchen (% kcal).
- **Gerichte / Produkte**: Datenbank pflegen.
- **Zeitraum**: kcal pro Tag, Summe, Makroverteilung.
- **Analyse** (Zeitraum frei, Schnellwahl 7/30/90 Tage): kcal pro Tag mit gleitendem 7-Tage-Schnitt und Ziellinie; Kalorien aus P/KH/F pro Tag (gestapelt); Makroverteilung Ist vs. Soll; Zielerreichung (Ø und Tage im Ziel); Ø kcal nach Mahlzeit und Wochentag; Kalender-Heatmap; kcal nach Uhrzeit; Statistik (Mittel, Median, Std.-Abw., Min, Max, Variationskoeffizient); Lebensmittel-Ranking mit Pareto-Kurve und Protein pro 100 kcal; Proteindichte-Streudiagramm der Produkte; Energiebilanz gegen geschätzten Gesamtumsatz (≈ kg Fett, Schätzung); Gewichtsverlauf mit linearem Trend (kg/Woche) und Umsatz laut Waage.
- **Körper & Ziele**: Körperdaten speichern (`daten/einstellungen.csv`), Grundumsatz (Mifflin-St Jeor bzw. Katch-McArdle mit Körperfett), Gesamtumsatz, BMI, FFMI, kcal-/Makroziele; Gewicht eintragen (`daten/gewicht.csv`); Protein-Rechner („wie viel von Produkt X für Y g Protein“); „Was bleibt heute?“.

Alle Bedarfs-, Bilanz- und Fettwerte sind Schätzungen und so zu benennen.

## Kommandozeile (ohne Oberfläche)

`python C:\Users\adrian\repos\dailylog\src\ernaehrung.py analyse --von 2026-12-01 --bis 2026-12-31` liefert dieselbe Auswertung als JSON.
