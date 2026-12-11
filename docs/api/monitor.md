# `/monitor` – Abfahrtsmonitor

> Live geprüft am 11.12.2026: Abweichungen vom PDF stehen in [hinweise.md](hinweise.md) und gehen den Angaben hier vor.

Quelle: Schnittstellendokumentation V1.6, Kapitel 3. Allgemeines: [README.md](README.md).

Liefert Echt- oder Planzeiten der **nächsten 70 Minuten** für Haltepunkte, inklusive Fahrzeugmerkmalen und optional Störungen.

```
GET http://www.wienerlinien.at/ogd_realtime/monitor?stopId=147&activateTrafficInfo=stoerungkurz&activateTrafficInfo=stoerunglang
```

## Request-Parameter

| Parameter | Typ | Pflicht | Beschreibung | Default |
|---|---|---|---|---|
| `stopId` | integer | ja | Haltepunkt-Nummer, 0..n-mal. `rbl` ist der veraltete Name | 0 |
| `diva` | integer | nein | Abfahrten aller Haltepunkte zu dieser DIVA-Nummer | 0 |
| `activateTrafficInfo` | string | nein | 0..n-mal: `stoerunglang`*, `stoerungkurz`*, `aufzugsinfo`*, `fahrtreppeninfo`, `information` (* = Default) | siehe * |
| `aArea` | integer | nein | `1` = alle Haltepunkte mit derselben DIVA-Nummer wie die übergebenen | 0 |
| `languageId` | string | nein | Störungstexte zusätzlich in `de`, `en` | – |

| `activateTrafficInfo` | Bedeutung |
|---|---|
| `stoerungkurz` | Linienspezialtext der Anzeigen |
| `stoerunglang` | Störungen der Leitstelle |
| `aufzugsinfo` | Aufzugsstörungen |
| `fahrtreppeninfo` | Fahrtreppenstörungen |
| `information` | allgemeine Informationen zum Haltepunkt |

## Response

Pflicht: ✔ = laut Doku immer vorhanden, – = optional. Pfade relativ zu `data`.

### `monitors[]`

| Feld | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `locationStop` | object | ✔ | GeoJSON-Objekt der Haltestelle |
| `locationStop.type` | string | ✔ | GeoJSON-Typ (`Feature`) |
| `locationStop.geometry.type` | string | ✔ | immer `Point` |
| `locationStop.geometry.coordinates` | [double, double] | ✔ | **[Länge, Breite]**, WGS84 |
| `locationStop.properties.name` | string | ✔ | DIVA-Nummer (nicht der Name!) |
| `locationStop.properties.title` | string | ✔ | Name der Haltestelle |
| `locationStop.properties.municipality` | string | ✔ | Gemeinde |
| `locationStop.properties.municipalityId` | string | ✔ | Gemeinde-ID (im Beispiel Zahl) |
| `locationStop.properties.type` | string | ✔ | immer `stop` |
| `locationStop.properties.coordName` | string | ✔ | immer `WGS84` |
| `locationStop.properties.gate` | string | – | Gleis oder Steig |
| `locationStop.properties.attributes.rbl` | string | ✔ | Haltepunkt-ID (im Beispiel Zahl) |
| `lines` | array | – | Linien |
| `attributes` | object | ✔ | derzeit nicht befüllt |
| `refTrafficInfoNames` | string[] | – | verknüpfte Störungen (→ `trafficInfos[].name`) |

### `monitors[].lines[]`

| Feld | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `name` | string | ✔ | Linie, z. B. `13A` |
| `towards` | string | ✔ | Ziel |
| `direction` | string | ✔ | `H` (hin) oder `R` (retour) |
| `richtungsId` | string | ✔ | ID der Richtung |
| `type` | string | ✔ | Fahrzeugtyp, z. B. `ptTram` |
| `lineId` | integer | – | Linien-ID |
| `platform` | string | – | Steig, z. B. `1`, `2` |
| `barrierFree` | boolean | – | barrierefreies Fahrzeug |
| `realtimeSupported` | boolean | – | Echtzeit für diese Linie grundsätzlich verfügbar |
| `trafficjam` | boolean | – | Stau in der Zufahrt |
| `departures` | object | ✔ | Wrapper |
| `departures.departure` | array | – | Abfahrten |

### `…departures.departure[]`

| Feld | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `departureTime.timePlanned` | datetime | ✔ | Abfahrt laut Fahrplan |
| `departureTime.timeReal` | datetime | – | prognostizierte Abfahrt (Echtzeit) |
| `departureTime.countdown` | integer | ✔ | Minuten bis zur Abfahrt |
| `vehicle` | object | – | nur wenn **abweichend von der Linie** |

### `…departure[].vehicle`

Die Pflicht-Angaben gelten, wenn `vehicle` vorhanden ist.

| Feld | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `name` | string | ✔ | Linienname |
| `towards` | string | ✔ | abweichendes Ziel |
| `direction` | string | ✔ | `H` / `R` |
| `richtungsId` | string | ✔ | ID der Richtung |
| `type` | string | ✔ | Fahrzeugtyp |
| `linienId` | integer | ✔ | Linien-ID (anders geschrieben als `lines[].lineId`) |
| `barrierFree` | boolean | ✔ | barrierefrei |
| `realtimeSupported` | boolean | ✔ | Echtzeit verfügbar |
| `trafficjam` | boolean | ✔ | Stau |
| `onStop` | boolean | ✔ | U-Bahnzug befindet sich in der Haltestelle |
| `foldingRamp` | boolean | – | Klapprampe |
| `cooling` | boolean | – | Klimatisierung |

### Störungen

| Feld | Beschreibung |
|---|---|
| `trafficInfos[]` | Störungen, Schema siehe [stoerungen.md](stoerungen.md) |
| `trafficInfoCategories[]` | `id`, `refTrafficInfoCategoryGroupId`, `name`, `title`, `trafficInfoNameList` (kommagetrennte Störungsnamen, z. B. `v41_2, v41_1`) |
| `trafficInfoCategoryGroups[]` | `id`, `name` (immer `pt`) |

Die Kategorie-Wrapper erscheinen nur, wenn es Störungen zur Abfrage gibt.

## Beispiel (gekürzt)

```json
{
  "data": {
    "monitors": [{
      "locationStop": {
        "type": "Feature",
        "geometry": { "type": "Point", "coordinates": [16.312048857547, 48.1990873871873] },
        "properties": {
          "name": "60201035", "title": "Hütteldorfer Straße",
          "municipality": "Wien", "municipalityId": 90000,
          "type": "stop", "coordName": "WGS84",
          "attributes": { "rbl": 1450 }
        }
      },
      "lines": [{
        "name": "49", "towards": "Hütteldorf, Bujattig.",
        "direction": "H", "richtungsId": "1", "type": "ptTram",
        "barrierFree": false, "realtimeSupported": true, "trafficjam": false,
        "departures": { "departure": [
          { "departureTime": { "timePlanned": "2013-08-07T05:00:00.000+0200", "countdown": 155 } },
          {
            "departureTime": { "timePlanned": "2013-08-07T05:03:00.000+0200", "countdown": 158 },
            "vehicle": {
              "name": "49", "towards": "Breitensee S", "direction": "H", "richtungsId": "1",
              "barrierFree": false, "foldingRamp": true, "cooling": true, "onStop": true,
              "realtimeSupported": true, "trafficjam": false, "type": "ptTram"
            }
          }
        ] }
      }],
      "refTrafficInfoNames": ["tk_-444190366", "I20260927-0001"]
    }],
    "trafficInfos": [],
    "trafficInfoCategories": [
      { "id": 2, "refTrafficInfoCategoryGroupId": 1, "name": "stoerunglang", "trafficInfoNameList": "", "title": "Störung Lang" }
    ],
    "trafficInfoCategoryGroups": [{ "id": 1, "name": "pt" }]
  },
  "message": { "value": "OK", "messageCode": 1, "serverTime": "2013-08-07T02:24:07.380+0200" }
}
```

## Implementierungshinweise (abgeleitet, nicht Teil der Doku)

- Anzuzeigende Zeit: `timeReal`, sonst `timePlanned` (dann als Planzeit kennzeichnen).
- Pro Abfahrt gelten `vehicle.*`-Werte vor den Werten der Linie (`vehicle.towards` = z. B. Kurzführung).
- Eine Haltestelle bzw. `rbl` kann in `monitors[]` mehrfach vorkommen → bei der Ausgabe gruppieren.
