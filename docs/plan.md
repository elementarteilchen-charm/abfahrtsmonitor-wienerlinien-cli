# Plan: `abfahrt` – Abfahrten in der Nähe

## Ziel

Ein Commandline-Tool, das den aktuellen Standort ermittelt, die Haltestellen im Umkreis von 250 m findet und je Linie und Richtung die nächste und übernächste Abfahrt anzeigt.

Stack: `uv`, Python, `rich`. API-Referenz: [api/README.md](api/README.md).

## Entscheidung: Standort → Koordinaten (Variante A, Shortcut wird erweitert)

`shortcuts run AktuellerStandort | cat` liefert `Straße Nr, PLZ`. Für die Umkreissuche braucht es Koordinaten.

| Variante | Bewertung |
|---|---|
| **A: Shortcut gibt zusätzlich Koordinaten aus** (Empfehlung) | genau, kein zusätzlicher Dienst, Adresse verlässt den Rechner nicht |
| B: Tool schickt die Adresse an einen Geocoding-Dienst (z. B. OpenStreetMap Nominatim) | Shortcut bleibt gleich, aber die Adresse geht an Dritte, eine Fehlerquelle mehr |

Der Plan geht von A aus. Gewünschte Ausgabe des Shortcuts, zwei Zeilen:

```
<Straße Nr, PLZ>
<Breitengrad>;<Längengrad>
```

`;` als Trenner, damit ein Dezimalkomma (deutsche Systemsprache) nicht stört.

## Ablauf

1. **Standort:** Shortcut per `subprocess` aufrufen (Timeout, verständliche Fehlermeldung). `--coords LAT;LON` überspringt den Shortcut.
2. **Haltepunkte:** `wienerlinien-ogd-haltepunkte.csv` laden, 7 Tage in `~/Library/Caches/abfahrtsmonitor/` cachen; schlägt das Neuladen fehl, den alten Stand verwenden. Zeilen mit Koordinaten `0` ignorieren.
3. **Umkreis:** Distanz lokal berechnen, alle `StopID` im Radius (Default 250 m) nehmen. Ist keine dabei, die nächstgelegene Haltestelle mit Entfernung anzeigen.
4. **Abfahrten:** **eine** `monitor`-Anfrage mit allen `stopId`.
5. **Aufbereiten:** nach Haltestelle → Linie + Ziel gruppieren, doppelte `monitors[]` zusammenführen, nach Zeit sortieren, die ersten zwei behalten.
6. **Ausgabe:** mit `rich`, Haltestellen nach Entfernung sortiert.

Zur Größenordnung: Rund um eine Haltestelle liegen im 250-m-Radius im Median 5 Haltepunkte, maximal 30. Das passt in eine Anfrage (getestet wurde bisher nur mit zwei `stopId`).

## Ausgabe (Entwurf, erfundene Werte)

```
Standort: Musterstraße 1, 1090   (Umkreis 250 m)

Währinger Straße, Volksoper U · 80 m
  Linie  Richtung          Nächste   Danach
  U6     Siebenhirten        2 min    7 min
  U6     Floridsdorf         4 min    9 min
  40     Schottentor U       1 min   ~8 min
```

`~` = nur Planzeit. Linienfarbe nach Verkehrsmittel. Fehlt eine zweite Abfahrt (Zeitfenster 70 min), steht `–`.

## Regeln aus API und Fair Use

- Mindestens 15 s zwischen Abfragen, auch über Programmaufrufe hinweg: Zeitpunkt und Antwort cachen. Gleiche Haltepunkte innerhalb von 15 s → aus dem Cache (Minuten aus den Zeitstempeln neu berechnen), andere → warten mit Hinweis.
- HTTP-Status, JSON-Parsing und `messageCode` prüfen; keine automatischen Wiederholungen.
- `vehicle.towards` / `vehicle.name` haben Vorrang vor den Werten der Linie; `timeReal`, sonst `timePlanned`.

## Struktur

```
pyproject.toml            # uv, Skript "abfahrt", Abhängigkeit rich; pytest für Dev
src/abfahrtsmonitor/
  cli.py                  # argparse: --radius, --coords
  location.py             # Shortcut aufrufen und parsen
  stops.py                # CSV-Cache, Umkreissuche
  api.py                  # monitor-Abfrage, Fair-Use-Cache, Fehler
  departures.py           # Gruppieren, nächste zwei
  render.py               # rich-Ausgabe
tests/
  fixtures/               # gespeicherte Antworten, keine Live-Abfragen im Test
```

HTTP über `urllib` aus der Standardbibliothek.

## Schritte

| # | Schritt | Fertig, wenn |
|---|---|---|
| 1 | Projekt mit `uv init` anlegen, `git init` | `uv run abfahrt --help` läuft |
| 2 | Standort | Koordinaten aus Shortcut und `--coords`; Tests für Parser |
| 3 | Stammdaten und Umkreis | `--coords` listet Haltepunkte mit Entfernung; Tests |
| 4 | API und Fair-Use-Cache | Tests mit Fixtures, inkl. Fehlercodes, 429, Nicht-JSON, 15-s-Regel |
| 5 | Gruppieren und Ausgabe | Tabelle wie im Entwurf; Tests |
| 6 | Abschluss | ein echter Lauf am eigenen Standort, README, `uv tool install .` |

## Nicht im ersten Wurf

Störungsmeldungen, Watch-Modus, Filter nach Linie. (Die Suche nach Haltestellenname wurde nachträglich als `--name` ergänzt.) ÖBB-S-Bahnen sind voraussichtlich nicht abgedeckt (ungeprüft).
