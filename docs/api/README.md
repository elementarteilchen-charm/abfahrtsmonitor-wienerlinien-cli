# Wiener Linien Echtzeit-API – Referenz

Aufbereitung der offiziellen PDF-Dokumentation für die Entwicklung des Commandline-Tools.

| Quelle (PDF) | Version | Stand |
|---|---|---|
| `wienerlinien-echtzeitdaten-dokumentation.pdf` (35 S., TLP CLEAR) | 1.6 | 19.10.2026 |
| `wienerlinien_ogd_Beschreibung.pdf` (6 S.) | 1.3 | 06.09.2022 |

## Dateien

| Datei | Inhalt |
|---|---|
| [monitor.md](monitor.md) | `/monitor`: Abfahrten je Haltepunkt (Kernfunktion) |
| [stoerungen.md](stoerungen.md) | `/trafficInfoList`, `/trafficInfo`: Störungen, Aufzugsausfälle; gemeinsames `trafficInfos`-Schema |
| [news.md](news.md) | `/newsList`, `/news`: Hinweise, Aufzugswartungen |
| [version.md](version.md) | `/version`: API-Version |
| [stammdaten-csv.md](stammdaten-csv.md) | CSV-Dateien: Haltestellen, Haltepunkte, Linien (Namen → IDs) |
| [hinweise.md](hinweise.md) | **Vor dem Implementieren lesen:** Abweichungen der echten API vom PDF |

## Grundlagen

- Basis-URL: `https://www.wienerlinien.at/ogd_realtime/` (das PDF nennt `http://`, das auf `https://` umleitet)
- API-Fehler kommen mit HTTP 200 → `message.messageCode` prüfen
- Nur `GET`
- Request-Header: `Accept: application/json`, `Content-Type: application/json`
- Antwort ausschließlich JSON (XML wurde mit V1.6 entfernt)
- Mehrfachwerte durch Wiederholen des Parameters: `?stopId=123&stopId=124`
- Ein API-Key wird in der Doku nicht erwähnt
- Sprachen: `languageId` mit `de`, `en` (zusätzliche Störungs-/Newstexte)

## Fair Use (verbindlich)

Angabe der Wiener Linien (nicht in den beiden PDFs enthalten):

> „Die Abfrage der Echtzeitdaten der Wiener Linien unterliegt einem Fair Use-Prinzip nach den folgenden Regeln: Es sind möglichst nur jene Haltepunkte abzufragen, welche für eine persönliche Beauskunftung notwendig sind. Das Intervall der Abfragen sollte 15 Sekunden nicht unterschreiten. Die Wiener Linien behalten sich vor, bei Verstoß gegen diese Fair Use-Regeln die IP-Adresse zu blockieren“

Daraus abgeleitet für das CLI:

- Mindestens **15 s** zwischen zwei Abfragen, auch über mehrere Programmaufrufe hinweg (Zeitpunkt der letzten Abfrage bzw. Antwort zwischenspeichern).
- Ein Aktualisierungs- oder Watch-Modus lässt kein kürzeres Intervall zu.
- Nur die benötigten Haltepunkte abfragen, mehrere in **einer** Anfrage (`?stopId=…&stopId=…`). `diva` und `aArea` nur, wenn wirklich alle Steige gebraucht werden.
- Keine automatischen schnellen Wiederholungen bei Fehler 316 oder HTTP 429.
- Auch beim Entwickeln und Testen einhalten; für Tests gespeicherte Beispielantworten verwenden.

## Antwort-Hülle

```json
{
  "data": { },
  "message": {
    "value": "OK",
    "messageCode": 1,
    "serverTime": "2013-08-07T02:24:07.380+0200"
  }
}
```

Auf jeder Ebene kann optional ein Objekt `attributes` (`{"key": "value"}`) vorkommen.

Zeitstempel: `yyyy-MM-dd'T'HH:mm:ss.SSS+hhmm` (Offset **ohne** Doppelpunkt).

## Fehlercodes (`message.messageCode`)

| Code | Bedeutung |
|---|---|
| 1 | OK (aus den Beispielen, nicht in der Fehlertabelle) |
| 311 | DB nicht verfügbar |
| 312 | Haltepunkt existiert nicht (nur bei `monitor` gelistet) |
| 316 | Abfragelimit erreicht (siehe [Fair Use](#fair-use-verbindlich)) |
| 320 | GET-Parameter ungültig |
| 321 | GET-Parameter fehlt |
| 322 | Keine Daten in der DB vorhanden |

Fehlerantworten enthalten `message.value`, `message.messageCode`, `message.serverTime`.

## Verkehrsmittel-Typen

`ptMetro`, `ptTram`, `ptTramVRT`, `ptTramWLB`, `ptBusCity`, `ptBusNight` (Quelle: CSV-Beschreibung, Feld `MeansOfTransport`). In den echten Daten außerdem: `ptRufBus`, `ptTrainS` (CSV), `ptBus` (Ersatzlinien in der API).

## Typischer Ablauf für ein CLI

1. Haltestellenname in den CSV-Stammdaten suchen → `DIVA` bzw. `StopID`.
2. `GET monitor?stopId=…` (oder `?diva=…`) abfragen.
3. HTTP-Status, JSON-Parsing und `message.messageCode` prüfen; leeres `monitors[]` melden.
4. Abfahrten aus `data.monitors[].lines[].departures.departure[]` ausgeben.
5. Optional Störungen aus `data.trafficInfos[]` anzeigen.
