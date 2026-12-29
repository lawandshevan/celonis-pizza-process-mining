"""Auswertung der Fallstudie "Pizzeria" (Übungsdaten der Celonis Academy).

Liest die Event- und die Case-Tabelle und berechnet Kennzahlen, Varianten
und Übergänge. Die Tabellen selbst liegen nicht im Repository.

Aufruf:  python auswertung/analyse.py --daten daten --ziel ergebnisse
"""
import argparse
import json
from pathlib import Path

import pandas as pd

CASE, SORT, ZEIT, AKT = "_CASE_KEY", "SORTING", "EVENTTIME", "ACTIVITY_EN"
KANAL = {"telefon": "Order by phone", "website": "Start order website",
         "theke": "Order at the counter (shop)"}
# Für die Prozesskarte weggelassen: Zwischenschritte der Website und seltene Schritte am Ende
NICHT_IN_KARTE = ["Approve order website", "Receive order website",
                  "Payment via credit card", "Pizza received"]
VORBEREITEN, BACKEN = "Start preparing pizza", "Start baking pizza"
RUECKRUF, ANKUNFT, ZAHLUNG = "Call Customer", "Pizza arrives at customer", "Payment customer"


def finde(ordner: Path, muster: str) -> Path:
    treffer = sorted(ordner.glob(muster))
    if len(treffer) != 1:
        raise SystemExit(f"Erwarte genau eine Datei {muster} in {ordner}, gefunden: {len(treffer)}")
    return treffer[0]


def minuten(delta: pd.Series) -> pd.Series:
    return delta.dt.total_seconds() / 60


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--daten", type=Path, default=Path("daten"))
    p.add_argument("--ziel", type=Path, default=Path("ergebnisse"))
    a = p.parse_args()
    a.ziel.mkdir(parents=True, exist_ok=True)

    ev = pd.read_excel(finde(a.daten, "*Pizza_Event*.xlsx")).sort_values([CASE, SORT])
    cases = pd.read_excel(finde(a.daten, "*Pizza_Case*.xlsx")).set_index(CASE)

    # Eine Zeile je Bestellung
    g = ev.groupby(CASE)
    f = pd.DataFrame({
        "ablauf": g[AKT].agg(" > ".join),
        "dauer": minuten(g[ZEIT].max() - g[ZEIT].min()),
        "start": g[ZEIT].min(),
    })
    anzahl = pd.crosstab(ev[CASE], ev[AKT])
    # Der Kanal ergibt sich daraus, welcher Bestellschritt vorkommt. Der erste Schritt
    # reicht nicht: Manchmal steht die Vorbereitung vor der Bestellung.
    for kanal, schritt in KANAL.items():
        f.loc[anzahl[schritt] > 0, "kanal"] = kanal
    f["gebacken"] = anzahl[BACKEN]
    f["rueckruf"] = anzahl[RUECKRUF] > 0
    f["geliefert"] = anzahl[ANKUNFT] > 0
    ankunft = ev[ev[AKT] == ANKUNFT].groupby(CASE)[ZEIT].first()
    f["bis_ankunft"] = minuten(ankunft - f["start"])
    f["zufriedenheit"] = cases["Customer Satisfaction"]

    # Übergänge zwischen direkt aufeinanderfolgenden Schritten
    karte = ev[~ev[AKT].isin(NICHT_IN_KARTE)].copy()
    gk = karte.groupby(CASE)
    karte["nach"] = gk[AKT].shift(-1)
    karte["min"] = minuten(gk[ZEIT].shift(-1) - karte[ZEIT])
    ueb = (karte.dropna(subset=["nach"]).groupby([AKT, "nach"])["min"].agg(["size", "mean"]).reset_index())
    ueb.columns = ["von", "nach", "anzahl", "minuten_mittel"]
    ueb = ueb.sort_values(["anzahl", "von", "nach"], ascending=[False, True, True])

    var = f.groupby("ablauf").agg(
        bestellungen=("dauer", "size"), minuten_mittel=("dauer", "mean"),
        zufriedenheit_mittel=("zufriedenheit", "mean")).reset_index()
    var = var.sort_values(["bestellungen", "ablauf"], ascending=[False, True]).reset_index(drop=True)
    var.insert(0, "rang", var.index + 1)

    liefer = f[f["geliefert"]]
    einmal, mehrfach = liefer[liefer["gebacken"] <= 1], liefer[liefer["gebacken"] > 1]
    tel = f[f["kanal"] == "telefon"]
    tel_mit = tel[tel["rueckruf"]]
    tel_ohne = tel[~tel["rueckruf"] & (tel["gebacken"] <= 1)]
    schritt = ueb.set_index(["von", "nach"])["minuten_mittel"]

    def r(x, n=1):
        return round(float(x), n)

    kz = {
        "bestellungen": len(f), "ereignisse": len(ev), "varianten": len(var),
        "durchlaufzeit_min_mittel": r(f["dauer"].mean()),
        "durchlaufzeit_min_median": r(f["dauer"].median()),
        "zufriedenheit_mittel": r(f["zufriedenheit"].mean(), 2),
        "durchlaufzeit_min_je_kanal": {
            k: r(f.loc[f["kanal"] == k, "dauer"].mean()) for k in KANAL},
        "lieferungen": len(liefer),
        "mehrfach_gebacken": {
            "lieferungen": len(mehrfach), "anteil_prozent": r(100 * len(mehrfach) / len(liefer)),
            "bis_ankunft_min": r(mehrfach["bis_ankunft"].mean()),
            "bis_ankunft_min_sonst": r(einmal["bis_ankunft"].mean()),
            "zufriedenheit": r(mehrfach["zufriedenheit"].mean(), 2),
            "zufriedenheit_sonst": r(einmal["zufriedenheit"].mean(), 2)},
        "rueckruf_telefon": {
            "telefonbestellungen": len(tel), "mit_rueckruf": len(tel_mit),
            "zufriedenheit_mit": r(tel_mit["zufriedenheit"].mean(), 2),
            "zufriedenheit_ohne_rueckruf_und_einmal_gebacken": r(tel_ohne["zufriedenheit"].mean(), 2)},
        "schritte_min_mittel": {
            "backen_bis_fertig": r(schritt[(BACKEN, "Baking pizza ready")]),
            "ankunft_bis_zahlung": r(schritt[(ANKUNFT, ZAHLUNG)])},
    }

    (a.ziel / "kennzahlen.json").write_text(json.dumps(kz, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    var.head(10).round(1).to_csv(a.ziel / "top10_varianten.csv", index=False)
    ueb.head(25).round(1).to_csv(a.ziel / "uebergaenge.csv", index=False)
    print(json.dumps(kz, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
