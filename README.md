# Warum kommt die Pizza zu spät?

Process-Mining-Fallstudie zum Bestellprozess einer Pizzeria, von der Bestellung bis zur Zahlung.

Eine Pizzeria bekommt schlechte Bewertungen und kennt den Grund nicht. Jeder Prozessschritt hinterlässt einen Zeitstempel. Daraus lässt sich ablesen, wie der Prozess wirklich läuft und wo er Zeit verliert.

![Prozesskarte mit den wichtigsten Übergängen](docs/prozesskarte.jpg)

[Interaktive Prozesskarte im Portfolio ansehen](https://lawandshevan.github.io/#celonis). Der Quelltext liegt in `docs/index.html`.

## Ergebnisse

Grundlage sind 1.826 Bestellungen mit 15.809 Ereignissen. Es gibt 207 verschiedene Abläufe, eine Bestellung dauert im Mittel 41 Minuten.

| Beobachtung | Zahlen | Ansatz |
|---|---|---|
| Fast jede dritte gelieferte Pizza wird zweimal gebacken. | 408 von 1.396 Lieferungen. Ankunft nach 42 statt 26 Minuten, Zufriedenheit 1,5 statt 2,1 von 5. | Ursachen der zweiten Zubereitung erfassen und dort zuerst ansetzen. |
| Nach einem Rückruf sind Kunden unzufriedener. | 258 von 1.117 Telefonbestellungen. Zufriedenheit 1,1 statt 2,5 von 5.* | Bestellung am Telefon wiederholen und bestätigen, bevor die Küche beginnt. |
| Die längste Wartezeit kommt nach der Lieferung. | 20 Minuten von der Ankunft bis zur Zahlung, Backen dauert 7 Minuten. | Zahlung schon bei der Bestellung anbieten. |

*Verglichen mit Telefonbestellungen ohne Rückruf und ohne zweites Backen.

Die Zahlen zeigen Zusammenhänge, keine bewiesenen Ursachen. Die Ansätze sind Vorschläge und wurden nicht getestet.

## Inhalt

| Pfad | Inhalt |
|---|---|
| `auswertung/analyse.py` | Berechnet Kennzahlen, Varianten und Übergänge aus den Tabellen |
| `ergebnisse/kennzahlen.json` | Alle Kennzahlen aus diesem Text |
| `ergebnisse/top10_varianten.csv` | Die zehn häufigsten Abläufe |
| `ergebnisse/uebergaenge.csv` | Die 25 häufigsten Übergänge mit mittlerer Dauer |
| `docs/index.html` | Interaktive Prozesskarte |
| `daten/README.md` | Welche Tabellen das Skript braucht |

## Selbst nachrechnen

Die Tabellen liegen nicht im Repository, siehe [daten/README.md](daten/README.md). Danach:

```bash
pip install -r requirements.txt
python auswertung/analyse.py --daten daten --ziel ergebnisse
```

## Einordnung

- Die Daten sind Übungsdaten aus der Case Study der Celonis Academy, kein echtes Unternehmen.
- Die Case Study gehört zum Track „Process Intelligence Fundamentals“, den ich in einem Kurs der TU Dortmund bearbeitet habe.
- Die Zahlen hier sind mit Python berechnet, nicht in Celonis. Die Prozesskarte ist eine eigene Darstellung, kein Celonis-Screenshot.
- Skript und Prozesskarte sind mit Unterstützung von Claude (KI) entstanden.

Nachweise: [Process Intelligence Fundamentals](https://www.credly.com/badges/c32adaa0-ba58-49ca-b188-315e1101c2ee), [Build Views](https://www.credly.com/badges/dcb41608-2613-4ea5-8b70-70dc93de065b)

Lawand Shevan, [Portfolio](https://lawandshevan.github.io/)
