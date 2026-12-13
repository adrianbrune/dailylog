"""Lokale Oberfläche für die Ernährungs-Datenbank.

Start:  python gui.py            (öffnet http://127.0.0.1:8765 im Browser)
        python gui.py --port 9000 --ordner "C:\\Users\\adrian\\repos\\dailylog"
Nur Python-Standardbibliothek, läuft nur lokal (127.0.0.1).
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import ernaehrung as E

HTML = (Path(__file__).parent / "gui.html")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # ruhig bleiben
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/":
                return self._send(200, HTML.read_bytes(), "text/html; charset=utf-8")
            if u.path.startswith("/bilder/"):
                p = (E.DATEN / u.path.lstrip("/")).resolve()
                if E.BILDER.resolve() not in p.parents or not p.is_file():
                    return self._send(404, {"fehler": "nicht gefunden"})
                return self._send(200, p.read_bytes(), mimetypes.guess_type(p.name)[0] or "application/octet-stream")
            if u.path == "/api/stand":
                return self._send(200, E.stand(q.get("von"), q.get("bis")))
            if u.path == "/api/analyse":
                return self._send(200, E.analyse(q.get("von"), q.get("bis")))
            if u.path == "/api/einstellungen":
                return self._send(200, {"einstellungen": E.einstellungen(),
                                        "bedarf": E.energiebedarf(E.einstellungen()),
                                        "gewicht": E.lesen("gewicht")})
            if u.path == "/api/produkte":
                return self._send(200, E.lesen("produkte"))
            if u.path == "/api/gerichte":
                out = []
                for g in E.lesen("gerichte"):
                    try:
                        zut = E.gericht_berechnen(g["gericht"])[1]
                    except ValueError as ex:
                        zut = [{"produkt": str(ex)}]
                    out.append({**g, "zutaten": zut})
                return self._send(200, out)
            if u.path == "/api/tagebuch":
                rows = E.lesen("tagebuch")
                out = [{**r, "index": i} for i, r in enumerate(rows)
                       if q.get("von", "") <= r["datum"] <= q.get("bis", "9999")]
                return self._send(200, out)
            return self._send(404, {"fehler": "unbekannt"})
        except Exception as ex:  # Fehler im Browser anzeigen statt abstürzen
            return self._send(400, {"fehler": str(ex)})

    def do_POST(self):
        u = urlparse(self.path)
        try:
            d = self._body()
            if u.path == "/api/essen":
                return self._send(200, E.essen(d["text"], d.get("menge"), d.get("anteil"),
                                               d.get("mahlzeit", "Snack"), d.get("datum") or None,
                                               d.get("zeit")))
            if u.path == "/api/produkt":
                ersetzen = bool(d.pop("ersetzen", False))
                E.produkt_speichern(d, ersetzen)
                return self._send(200, {"ok": True})
            if u.path == "/api/gericht":
                g = E.gericht_speichern(d["gericht"], d.get("stichworte", []), d["zutaten"],
                                        d.get("genauigkeit", ""), bool(d.get("ersetzen")))
                return self._send(200, g)
            if u.path == "/api/einstellungen":
                e = E.einstellungen_speichern(d)
                return self._send(200, {"einstellungen": e, "bedarf": E.energiebedarf(e)})
            if u.path == "/api/gewicht":
                return self._send(200, E.gewicht_speichern(d["datum"], d["gewicht"],
                                                           d.get("koerperfett", ""), d.get("notiz", "")))
            if u.path == "/api/tagebuch/loeschen":
                rows = E.lesen("tagebuch")
                i = int(d["index"])
                r = rows[i]
                if r["datum"] != d.get("datum") or r["name"] != d.get("name"):
                    raise ValueError("Zeile hat sich geändert, bitte neu laden")
                del rows[i]
                E.schreiben("tagebuch", rows)
                return self._send(200, {"ok": True})
            return self._send(404, {"fehler": "unbekannt"})
        except Exception as ex:
            return self._send(400, {"fehler": str(ex)})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--ordner")
    ap.add_argument("--kein-browser", action="store_true")
    a = ap.parse_args()
    if a.ordner:
        E.set_root(a.ordner)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://127.0.0.1:{a.port}"
    print(f"Ernährung läuft auf {url}  (Daten: {E.DATEN})  – Beenden mit Strg+C")
    if not a.kein_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
