# OGD-Stammdaten (CSV)

Quelle: „Beschreibung der OGD-Dateien für die Datendrehscheibe der Wiener Linien“, V1.3 (06.09.2022).

## Download

Übersichtsseite: <https://www.wienerlinien.at/ogd_realtime/doku/> (Links dort am 11.12.2026 geprüft).

```
https://www.wienerlinien.at/ogd_realtime/doku/ogd/wienerlinien-ogd-<name>.csv
```

`<name>`: `haltestellen`, `haltepunkte`, `linien`, `steige`, `fahrwegverlaeufe`, `verbindungen`, `gps-punkte`, `version`.

Dieselbe Seite bietet auch GTFS-Daten an (`ogd/gtfs/`: `stops.txt`, `routes.txt`, `trips.txt`, `stop_times.txt`, …).

## Format und Inhalt (geprüft am 11.12.2026)

Geprüft wurden `haltestellen`, `haltepunkte` und `linien`; die übrigen Dateien nicht.

- Trennzeichen `;`, UTF-8 ohne BOM, Zeilenende CRLF, Kopfzeile, keine Anführungszeichen
- `DIVA`, `StopID`, `LineID` sind in der jeweiligen Stammdatei eindeutig

| Datei | Zeilen | Größe | Besonderheiten |
|---|---|---|---|
| `haltestellen` | 2008 | 127 KB | 197 ohne zugehörigen Haltepunkt; 22 Namen kommen mehrfach vor |
| `haltepunkte` | 5125 | 338 KB | 539 ohne `DIVA` und Gemeinde, Koordinaten dort teils `0000000000`; 32 ohne `StopText` |
| `linien` | 205 | 5 KB | 175 mit Echtzeit, 30 ohne |

**Für die Namenssuche im CLI:**

- Namen sind nicht eindeutig → alle Treffer behandeln (über `DIVA` unterscheiden).
- Schreibweisen weichen ab: CSV `Währinger Straße-Volksoper`, API `Währinger Straße, Volksoper U` (beide `DIVA` 60201510) → Trennzeichen beim Suchen normalisieren.
- Nicht alle Haltestellen liegen in Wien (z. B. Gerasdorf, Schwechat, Baden); Wien hat `MunicipalityID` 49000001, nicht 90001.
- Zusätzliche Verkehrsmittel in `linien`: `ptRufBus`, `ptTrainS`.

## Felder

Alle Dateinamen beginnen mit `wienerlinien-ogd-`. Koordinaten sind WGS-84 (Länge `16.xxxxxxx`, Breite `48.xxxxxxx`).

## Für das CLI am wichtigsten

### `wienerlinien-ogd-haltestellen.csv`

| Feld | Beschreibung |
|---|---|
| `DIVA` | DIVA-Nummer (fasst die Haltepunkte eines Haltestellenbereichs zusammen) |
| `PlatformText` | Name der Haltestelle |
| `Municipality` | Gemeinde (laut PDF immer `Wien`, trifft nicht zu) |
| `MunicipalityID` | laut PDF `90001`, tatsächlich z. B. `49000001` für Wien |
| `Longitude`, `Latitude` | Position |

### `wienerlinien-ogd-haltepunkte.csv`

| Feld | Beschreibung |
|---|---|
| `StopID` | Haltepunktnummer (= `stopId` der API) |
| `DIVA` | → `haltestellen.DIVA` |
| `StopText` | Name des Haltepunkts |
| `Municipality`, `MunicipalityID` | wie oben |
| `Longitude`, `Latitude` | Position |

### `wienerlinien-ogd-linien.csv`

| Feld | Beschreibung |
|---|---|
| `LineID` | Liniennummer, 3-stellig |
| `LineText` | Linienname (z. B. für `relatedLine`) |
| `SortingHelp` | Sortierhilfe innerhalb des Verkehrsmittels |
| `Realtime` | `0` = nur Plandaten, `1` = Echtzeit |
| `MeansOfTransport` | `ptTramVRT`, `ptTramWLB`, `ptMetro`, `ptTram`, `ptBusCity`, `ptBusNight`; in der Datei auch `ptRufBus`, `ptTrainS` |

## Weitere Dateien

### `wienerlinien-ogd-steige.csv`

| Feld | Beschreibung |
|---|---|
| `StopID` | Haltepunktnummer |
| `Platform` | Steigbezeichner zur Orientierung (Buchstabe) |

### `wienerlinien-ogd-fahrwegverlaeufe.csv`

| Feld | Beschreibung |
|---|---|
| `LineID` | Liniennummer |
| `PatternID` | Fahrwegnummer |
| `StopSeqCount` | Reihenfolge der Haltepunkte im Fahrweg |
| `StopID` | Haltepunktnummer |
| `Direction` | Fahrtrichtung (Werte nicht dokumentiert) |

### `wienerlinien-ogd-verbindungen.csv`

| Feld | Beschreibung |
|---|---|
| `FromStartStop`, `ToEndStop` | Start- und End-`StopID` |
| `TransportMode` | `0` Straßenbahn, `1` Bus, `3` U-Bahn, `6` U-Bahn U6 |
| `Length` | Entfernung in Metern |

### `wienerlinien-ogd-gps-punkte.csv`

| Feld | Beschreibung |
|---|---|
| `FromStartStop`, `ToEndStop` | Start- und End-`StopID` des Polygonzugs |
| `TransportMode` | derzeit immer `1` |
| `SeqCount` | Reihenfolge der Punkte |
| `Longitude`, `Latitude` | Position |
| `DistanceFromStartStop` | Entfernung vom Start in Metern |

### `wienerlinien-ogd-version.csv`

| Feld | Beschreibung |
|---|---|
| `DataValidFrom` | gültig ab |
| `VersionDate` | Datum des letzten Exports |

## Verknüpfungen

```
haltestellen.DIVA  1──n  haltepunkte.DIVA          → monitor?diva=
haltepunkte.StopID 1──n  steige.StopID             → monitor?stopId=
linien.LineID      1──n  fahrwegverlaeufe.LineID
fahrwegverlaeufe.StopID ─── haltepunkte.StopID
```
