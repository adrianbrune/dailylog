---
name: "ernaehrung-gui"
description: "Öffnet die lokale Ernährungs-Oberfläche (Tag, Gerichte, Produkte, Analyse, Ziele) auf Adrians Laptop. Nutzen bei /ernaehrung-gui oder \"öffne die Oberfläche/GUI/das Dashboard\"."
---

# Ernährungs-Oberfläche öffnen

Startet die lokale Oberfläche der Ernährungs-Datenbank auf dem Laptop des Nutzers und öffnet sie im Browser. Die Oberfläche gehört zum Skill `ernaehrungs-tracker` und liest dieselben CSV-Dateien.

- Ordner: `C:\Users\adrian\repos\dailylog` (Git-Repository)
- Programm: `src\gui.py` (Python, nur Standardbibliothek), Starter: `start_gui.bat`
- Adresse: http://127.0.0.1:8765 (läuft nur lokal auf dem Laptop, nicht in der Cloud)
- Reiter: Tag (Eintragen, Tagesstand), Gerichte, Produkte, Analyse (Verlauf, Ziel gegen Ist, Kalorienquellen, Mahlzeiten, Wochentage, Statistik, Energiebilanz, Gewichtstrend), Körper & Ziele (Bedarfsrechner, Gewicht, Protein-Rechner, "Was bleibt heute?")

Antworten auf Deutsch und kurz.

## Ablauf

1. Das Programm muss auf dem Laptop laufen, also eine Remote-Control-Sitzung starten: `start_remote_control` mit Ordner `C:\Users\adrian\repos\dailylog` und dieser Anweisung:

   > Prüfe, ob http://127.0.0.1:8765 schon antwortet. Wenn ja, öffne nur die Adresse im Standardbrowser (`start http://127.0.0.1:8765`). Wenn nein, starte im Ordner `src` die Oberfläche losgelöst im Hintergrund, sodass sie weiterläuft, wenn die Sitzung endet (PowerShell: `Start-Process python -ArgumentList 'gui.py' -WorkingDirectory 'C:\Users\adrian\repos\dailylog\src' -WindowStyle Minimized`; falls `python` fehlt, `py`). Das Programm öffnet den Browser selbst. Prüfe danach, dass die Adresse antwortet, und melde das Ergebnis. Ist kein Python installiert, nichts installieren, sondern das melden. Keine Dateien ändern, nichts committen.

2. Zeigt der Start eine Freigabe-Karte, den Zug beenden und auf die Bestätigung warten.
3. Ergebnis in einem Satz melden: läuft und ist offen, oder was fehlt.
4. Danach die Remote-Control-Sitzung mit `stop_remote_control` beenden, damit der Ordnerzugriff für das Tracking wieder funktioniert. Die Oberfläche läuft weiter.

## Wenn es nicht geht

- Kein Python: sagen, dass Python 3.9+ gebraucht wird (python.org oder Microsoft Store), nicht selbst installieren ohne Rückfrage.
- Laptop nicht verbunden oder Freigabe abgelehnt: auf den Doppelklick auf `start_gui.bat` im Ordner `dailylog` hinweisen.
- Port belegt: mit `gui.py --port 8766` starten und die neue Adresse nennen.

## Beenden

Auf Wunsch ("schließ die Oberfläche"): in einer Remote-Control-Sitzung nur den Prozess beenden, der `gui.py` ausführt, keine anderen Python-Prozesse.

## Hinweise

- Die Oberfläche zeigt nur Daten vom Laptop. Vom Handy aus ist sie nicht erreichbar; unterwegs den Stand über den `ernaehrungs-tracker` im Chat abfragen.
- Ziele und Bedarfsrechner sind Schätzungen und in der Oberfläche so gekennzeichnet.