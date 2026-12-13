"""Ernährungs-Datenbank (CSV) – gemeinsamer Code für GUI, Kommandozeile und Claude.

Nur Python-Standardbibliothek. Daten liegen in <Ernaehrung>/daten/*.csv
(UTF-8 mit BOM, Komma als Trenner, Punkt als Dezimalzeichen).

Kommandozeile (Beispiele):
  python ernaehrung.py stand                    # heute
  python ernaehrung.py stand --datum 2026-12-12
  python ernaehrung.py stand --von 2026-12-07 --bis 2026-12-13
  python ernaehrung.py suche pizza
  python ernaehrung.py essen "halbe pizza" --mahlzeit Mittagessen
  python ernaehrung.py essen Mozzarella --menge 125 --mahlzeit Snack
  python ernaehrung.py neu-berechnen
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(os.environ.get("ERNAEHRUNG_ORDNER", Path(__file__).resolve().parent.parent))
DATEN = ROOT / "daten"

SCHEMA = {
    "produkte": ["produkt", "marke", "einheit", "portion", "kcal", "protein", "kh", "fett", "quelle", "bild"],
    "gerichte": ["gericht", "stichworte", "kcal", "protein", "kh", "fett", "genauigkeit", "stand"],
    "gericht_zutaten": ["gericht", "produkt", "menge", "einheit", "genauigkeit"],
    "tagebuch": ["datum", "zeit", "mahlzeit", "typ", "name", "menge", "einheit",
                 "kcal", "protein", "kh", "fett", "genauigkeit"],
}
MAKROS = ["kcal", "protein", "kh", "fett"]
MAHLZEITEN = ["Frühstück", "Mittagessen", "Abendessen", "Snack"]


def set_root(path: str | Path) -> None:
    global ROOT, DATEN
    ROOT = Path(path)
    DATEN = ROOT / "daten"


# ---------- Dateizugriff ----------

def _datei(name: str) -> Path:
    return DATEN / f"{name}.csv"


def lesen(name: str) -> list[dict]:
    p = _datei(name)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8-sig") as f:
        return [dict(r) for r in csv.DictReader(f)]


def schreiben(name: str, rows: list[dict]) -> None:
    """Schreibt atomar (erst Temp-Datei, dann ersetzen), damit nie eine halbe Datei entsteht."""
    DATEN.mkdir(parents=True, exist_ok=True)
    p = _datei(name)
    fd, tmp = tempfile.mkstemp(dir=DATEN, suffix=".tmp")
    with os.fdopen(fd, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=SCHEMA[name], extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in SCHEMA[name]})
    os.replace(tmp, p)


def anhaengen(name: str, row: dict) -> None:
    rows = lesen(name)
    rows.append(row)
    schreiben(name, rows)


def zahl(x, default=0.0) -> float:
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return default


def _fmt(werte: dict) -> dict:
    return {"kcal": round(werte["kcal"]), "protein": round(werte["protein"], 1),
            "kh": round(werte["kh"], 1), "fett": round(werte["fett"], 1)}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# ---------- Produkte & Gerichte ----------

def produkt_finden(name: str) -> dict | None:
    n = norm(name)
    prods = lesen("produkte")
    for p in prods:
        if norm(p["produkt"]) == n:
            return p
    for p in prods:
        if n and (n in norm(p["produkt"]) or norm(p["produkt"]) in n):
            return p
    return None


def produkt_werte(p: dict, menge: float) -> dict:
    return _fmt({m: zahl(p[m]) * menge / 100 for m in MAKROS})


def gericht_berechnen(gericht: str) -> tuple[dict, list[dict]]:
    """Summiert die Zutaten eines Gerichts. Gibt (summe, zutaten_mit_werten) zurück."""
    summe = {m: 0.0 for m in MAKROS}
    details = []
    for z in lesen("gericht_zutaten"):
        if z["gericht"] != gericht:
            continue
        p = produkt_finden(z["produkt"])
        if p is None:
            raise ValueError(f"Produkt '{z['produkt']}' aus Gericht '{gericht}' fehlt in produkte.csv")
        w = produkt_werte(p, zahl(z["menge"]))
        for m in MAKROS:
            summe[m] += w[m]
        details.append({**z, **w})
    return _fmt(summe), details


def gerichte_neu_berechnen() -> list[dict]:
    gerichte = lesen("gerichte")
    for g in gerichte:
        summe, _ = gericht_berechnen(g["gericht"])
        g.update(summe)
    schreiben("gerichte", gerichte)
    return gerichte


def gericht_finden(text: str) -> dict | None:
    n = norm(text)
    for g in lesen("gerichte"):
        namen = [norm(g["gericht"])] + [norm(s) for s in g["stichworte"].split("|") if s.strip()]
        if n in namen:
            return g
    # Stichwort als Teil des Textes ("halbe pizza")
    for g in lesen("gerichte"):
        namen = [norm(g["gericht"])] + [norm(s) for s in g["stichworte"].split("|") if s.strip()]
        if any(re.search(rf"\b{re.escape(k)}\b", n) for k in namen if k):
            return g
    return None


def gericht_speichern(gericht: str, stichworte: list[str], zutaten: list[dict],
                      genauigkeit: str = "", ersetzen: bool = False) -> dict:
    """zutaten: [{produkt, menge, einheit, genauigkeit}] – Produkte müssen existieren."""
    gerichte = lesen("gerichte")
    if any(g["gericht"] == gericht for g in gerichte) and not ersetzen:
        raise ValueError(f"Gericht '{gericht}' existiert schon (ersetzen=True zum Überschreiben)")
    for z in zutaten:
        if produkt_finden(z["produkt"]) is None:
            raise ValueError(f"Produkt '{z['produkt']}' fehlt in produkte.csv")
    alle = [z for z in lesen("gericht_zutaten") if z["gericht"] != gericht]
    alle += [{"gericht": gericht, "einheit": "g", "genauigkeit": "", **z} for z in zutaten]
    schreiben("gericht_zutaten", alle)
    gerichte = [g for g in gerichte if g["gericht"] != gericht]
    zeile = {"gericht": gericht, "stichworte": "|".join(stichworte), "genauigkeit": genauigkeit,
             "stand": dt.date.today().isoformat()}
    gerichte.append(zeile)
    schreiben("gerichte", gerichte)
    return gerichte_neu_berechnen()[-1] if gerichte else zeile


def produkt_speichern(p: dict, ersetzen: bool = False) -> None:
    prods = lesen("produkte")
    vorhanden = [x for x in prods if norm(x["produkt"]) == norm(p["produkt"])]
    if vorhanden and not ersetzen:
        raise ValueError(f"Produkt '{p['produkt']}' existiert schon")
    prods = [x for x in prods if norm(x["produkt"]) != norm(p["produkt"])] + [p]
    schreiben("produkte", prods)
    if vorhanden:
        gerichte_neu_berechnen()


# ---------- Tagebuch ----------

ANTEILE = {"viertel": 0.25, "drittel": 1 / 3, "halbe": 0.5, "halb": 0.5, "halbes": 0.5,
           "dreiviertel": 0.75, "ganze": 1, "ganz": 1, "doppelte": 2}


def anteil_aus_text(text: str) -> float | None:
    t = norm(text)
    m = re.search(r"(\d+)\s*/\s*(\d+)", text)
    if m:
        return int(m.group(1)) / int(m.group(2))
    m = re.search(r"\b(\d+(?:[.,]\d+)?)\b", text)
    if m and zahl(m.group(1)) <= 5:
        return zahl(m.group(1))
    for k, v in ANTEILE.items():
        if re.search(rf"\b{k}\b", t):
            return v
    return None


def essen(text: str, menge: float | None = None, anteil: float | None = None,
          mahlzeit: str = "Snack", datum: str | None = None, zeit: str | None = None) -> dict:
    """Trägt ein Gericht (per Stichwort) oder ein Produkt ins Tagebuch ein."""
    jetzt = dt.datetime.now()
    datum = datum or jetzt.date().isoformat()
    zeit = zeit if zeit is not None else jetzt.strftime("%H:%M")
    g = gericht_finden(text)
    if g:
        a = anteil if anteil is not None else (anteil_aus_text(text) or 1.0)
        werte = _fmt({m: zahl(g[m]) * a for m in MAKROS})
        ungenau = "Schätzung" in g.get("genauigkeit", "")
        row = {"datum": datum, "zeit": zeit, "mahlzeit": mahlzeit, "typ": "gericht",
               "name": g["gericht"], "menge": round(a, 3), "einheit": "Portion", **werte,
               "genauigkeit": "Gericht (teils Schätzung)" if ungenau else "Gericht"}
    else:
        p = produkt_finden(text)
        if p is None:
            raise ValueError(f"'{text}' weder als Gericht noch als Produkt gefunden")
        m = menge if menge is not None else zahl(p["portion"], 100)
        row = {"datum": datum, "zeit": zeit, "mahlzeit": mahlzeit, "typ": "produkt",
               "name": p["produkt"], "menge": m, "einheit": p["einheit"], **produkt_werte(p, m),
               "genauigkeit": "Datenbank" if menge is not None else "Datenbank (Standardportion)"}
    anhaengen("tagebuch", row)
    return row


def tagebuch_neu_berechnen() -> None:
    """Füllt kcal/Makros von Gericht-Zeilen ohne Werte (z. B. nach Import)."""
    rows = lesen("tagebuch")
    gerichte = {g["gericht"]: g for g in lesen("gerichte")}
    for r in rows:
        if r["typ"] == "gericht" and zahl(r["kcal"]) == 0 and r["name"] in gerichte:
            g = gerichte[r["name"]]
            r.update(_fmt({m: zahl(g[m]) * zahl(r["menge"], 1) for m in MAKROS}))
    schreiben("tagebuch", rows)


def stand(von: str | None = None, bis: str | None = None) -> dict:
    von = von or dt.date.today().isoformat()
    bis = bis or von
    rows = [r for r in lesen("tagebuch") if von <= r["datum"] <= bis]
    summe = {m: sum(zahl(r[m]) for r in rows) for m in MAKROS}
    kcal_makro = summe["protein"] * 4 + summe["kh"] * 4 + summe["fett"] * 9
    anteile = ({"protein": round(summe["protein"] * 4 / kcal_makro * 100, 1),
                "kh": round(summe["kh"] * 4 / kcal_makro * 100, 1),
                "fett": round(summe["fett"] * 9 / kcal_makro * 100, 1)} if kcal_makro else {})
    geschaetzt = sum(zahl(r["kcal"]) for r in rows if "Schätzung" in r["genauigkeit"])
    tage = sorted({r["datum"] for r in rows})
    return {"von": von, "bis": bis, "eintraege": rows, "summe": _fmt(summe), "anteile_prozent": anteile,
            "anteil_geschaetzt_prozent": round(geschaetzt / summe["kcal"] * 100) if summe["kcal"] else 0,
            "tage_mit_eintraegen": tage}


def diagramm(st: dict, datei: str | Path) -> Path:
    """Säulen (g) + Kuchen (% kcal) als PNG. Braucht matplotlib (nur für Claude/Cloud)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    farben = {"protein": "#2a78d6", "kh": "#e8a33d", "fett": "#cf4c5d"}
    namen = {"protein": "Protein", "kh": "Kohlenhydrate", "fett": "Fett"}
    s = st["summe"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
    keys = ["protein", "kh", "fett"]
    bars = a1.bar([namen[k] for k in keys], [s[k] for k in keys], color=[farben[k] for k in keys])
    a1.bar_label(bars, labels=[f"{s[k]:.0f} g" for k in keys])
    zeitraum = st["von"] if st["von"] == st["bis"] else f"{st['von']} – {st['bis']}"
    a1.set_title(f"Konsumiert {zeitraum}: {s['kcal']} kcal")
    a1.spines[["top", "right"]].set_visible(False)
    if st["anteile_prozent"]:
        a2.pie([st["anteile_prozent"][k] for k in keys], colors=[farben[k] for k in keys],
               labels=[f"{namen[k]}\n{st['anteile_prozent'][k]:.0f} %" for k in keys], startangle=90)
    a2.set_title("Verteilung der Kalorien")
    fig.tight_layout()
    p = Path(datei)
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


# ---------- Kommandozeile ----------

def main(argv=None):
    ap = argparse.ArgumentParser(description="Ernährungs-Datenbank")
    ap.add_argument("--ordner", help="Pfad zum Ordner Ernaehrung")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stand"); s.add_argument("--datum"); s.add_argument("--von"); s.add_argument("--bis")
    s.add_argument("--png")
    s = sub.add_parser("suche"); s.add_argument("text")
    s = sub.add_parser("essen"); s.add_argument("text"); s.add_argument("--menge", type=float)
    s.add_argument("--anteil", type=float); s.add_argument("--mahlzeit", default="Snack")
    s.add_argument("--datum"); s.add_argument("--zeit")
    s = sub.add_parser("gericht"); s.add_argument("name")
    sub.add_parser("neu-berechnen")
    a = ap.parse_args(argv)
    if a.ordner:
        set_root(a.ordner)
    out = None
    if a.cmd == "stand":
        st = stand(a.von or a.datum, a.bis or a.datum)
        if a.png:
            diagramm(st, a.png)
        out = st
    elif a.cmd == "suche":
        out = {"gericht": gericht_finden(a.text), "produkt": produkt_finden(a.text)}
    elif a.cmd == "essen":
        out = essen(a.text, a.menge, a.anteil, a.mahlzeit, a.datum, a.zeit)
    elif a.cmd == "gericht":
        g = gericht_finden(a.name)
        out = None if not g else {"gericht": g, "zutaten": gericht_berechnen(g["gericht"])[1]}
    elif a.cmd == "neu-berechnen":
        gerichte_neu_berechnen(); tagebuch_neu_berechnen()
        out = {"ok": True}
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
