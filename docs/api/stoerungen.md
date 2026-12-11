# `/trafficInfoList` und `/trafficInfo` – Störungen und Aufzugsausfälle

> Live geprüft am 11.12.2026: Abweichungen vom PDF stehen in [hinweise.md](hinweise.md) und gehen den Angaben hier vor.

Quelle: Schnittstellendokumentation V1.6, Kapitel 4. Allgemeines: [README.md](README.md).

Störungen sind Kategorien zugeordnet, diese einer Kategoriegruppe (derzeit nur `pt`).

## `GET /trafficInfoList`

| Parameter | Typ | Pflicht | Beschreibung | Default |
|---|---|---|---|---|
| `relatedLine` | string | nein | Linienname, 0..n-mal (`U3`, `13A`) | alle |
| `relatedStop` | integer | nein | Haltepunkt-ID, 0..n-mal | alle |
| `name` | string | nein | **Kategorie**: `stoerunglang`, `stoerungkurz`, `aufzugsinfo`, `fahrtreppeninfo`; 0..n-mal | die ersten drei |
| `languageId` | string | nein | zusätzlich `de`, `en` | – |

```
http://www.wienerlinien.at/ogd_realtime/trafficInfoList
http://www.wienerlinien.at/ogd_realtime/trafficInfoList?relatedLine=U3&relatedLine=U4&relatedStop=4904
```

## `GET /trafficInfo`

| Parameter | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `name` | string | ja | **Name einer Störung** (`trafficInfos[].name`), 1..n-mal |
| `languageId` | string | nein | zusätzlich `de`, `en` |

```
http://www.wienerlinien.at/ogd_realtime/trafficInfo?name=eD_265&name=eD_37
```

**Getestet: liefert derzeit leere Antworten oder einen PHP-Fehler, stattdessen `trafficInfoList` verwenden.**

Antwort laut PDF wie bei `trafficInfoList`. Achtung: `name` bedeutet in den beiden Endpunkten Verschiedenes.

## Response (`data`)

| Feld | Pflicht | Beschreibung |
|---|---|---|
| `trafficInfoCategoryGroups[]` | – | `id` (integer), `name` (immer `pt`) |
| `trafficInfoCategories[]` | – | `id`, `refTrafficInfoCategoryGroupId`, `name`, `title` |
| `trafficInfos[]` | – | Störungen |

Die Kategorie-Wrapper erscheinen nur, wenn es Treffer gibt.

## Schema `trafficInfos[]`

Gilt auch für `/monitor`. ✔ = Pflicht.

| Feld | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `refTrafficInfoCategoryId` | integer | ✔ | → `trafficInfoCategories[].id` |
| `name` | string | ✔ | eindeutiger Name |
| `parentName` | string | ✔ | Name der Ursprungsmeldung (bei Folgemeldungen); sonst = `name` |
| `title` | string | ✔ | Titel |
| `description` | string | ✔ | Beschreibung, reiner Text |
| `descriptionHTML` | string | ✔ | Beschreibung, HTML |
| `status` | string | ✔ | `active` oder `resolved` |
| `priority` | string | – | Priorität (Werteskala nicht dokumentiert) |
| `owner` | string | – | Datenlieferant |
| `location` | string | – | Adressinformation |
| `elevatorId` | string | – | nur Aufzugsstörungen |
| `languages` | array | – | `[{ "de": { "title", "descriptionPlain", "descriptionHtml" } }]` |
| `time.start` | datetime | – | Beginn |
| `time.end` | datetime | – | Ende |
| `time.resume` | datetime | – | Wiederaufnahme des Fahrbetriebs |
| `time.created` | datetime | – | erstellt |
| `time.lastupdate` | datetime | – | letzte Änderung (im Beispiel `lastUpdate`) |
| `pictures` | array | – | Links zu Bildern |
| `infoChannels` | array | – | Ausgabekanäle, z. B. `[{"tts": false}]` |
| `relatedLines` | string[] ¹ | – | betroffene Linien |
| `relatedStops` | integer[] ¹ | – | betroffene Haltepunkte |
| `relatedLinesDetails[]` | array | – | je Linie, siehe unten |
| `attributes` | object | – | Zusatzinfos, vor allem bei Aufzugsstörungen |

¹ Die Tabelle zu `trafficInfoList` nennt „string, kommagetrennt“, die Tabelle zu `monitor` und alle Beispiele zeigen Arrays → beides parsen.

### `relatedLinesDetails[]`

| Feld | Typ | Pflicht |
|---|---|---|
| `lineId` | integer | ✔ |
| `lineName` | string | ✔ |
| `vehicleType` | string | ✔ |
| `relatedStops` | integer[] | – |
| `scenarioId` | integer | – (nur Änderungshistorie/Beispiel) |
| `scenarioName` | string | – (nur Änderungshistorie/Beispiel) |

### `attributes`

| Feld | Beschreibung |
|---|---|
| `status` | z. B. `außer Betrieb` |
| `station` | betroffene Haltestelle |
| `location` | Ort des Aufzugs |
| `reason` | Grund (Text) |
| `towards` | Richtung (wenn nur eine Linie betroffen) |
| `relatedLines`, `relatedStops` | wie oben ¹ |
| `relatedLineTypes` | Linie → Typ, z. B. `{"1": "ptTram"}` |

### Ursachenfelder (nur Änderungshistorie und Monitor-Beispiel, nicht in den Feldtabellen)

| Feld | Beispiel |
|---|---|
| `alertCauseId` | `45` |
| `alertCause` | `construction work` |
| `reasonId` | `21` |
| `reasonName` | `Bauarbeiten` |

## Kategorie-IDs in den Beispielen

`1` = `aufzugsinfo`, `2` = `stoerunglang`, `3` = `stoerungkurz`, `4` = `fahrtreppeninfo` (live beobachtet). Nicht hart codieren, sondern über `trafficInfoCategories[]` auflösen.

## Beispiel (gekürzt)

```json
{
  "data": {
    "trafficInfos": [{
      "refTrafficInfoCategoryId": 1,
      "name": "eD_23",
      "title": "Gumpendorfer Straße",
      "description": "U6 Bahnsteig Ri. Siebenhirten - Ausgang Sechshauserstraße",
      "attributes": {
        "relatedLines": ["U6"], "relatedStops": [4611], "reason": "",
        "location": "U6 Bahnsteig Ri. Siebenhirten - Ausgang Sechshauserstraße",
        "station": "Gumpendorfer Straße", "status": "außer Betrieb", "towards": "U6 Siebenhirten"
      },
      "relatedLines": ["U6"],
      "relatedStops": [4611]
    }],
    "trafficInfoCategories": [
      { "id": 1, "refTrafficInfoCategoryGroupId": 1, "name": "aufzugsinfo", "title": "Aufzugsstörungen" }
    ],
    "trafficInfoCategoryGroups": [{ "id": 1, "name": "pt" }]
  }
}
```

Fehlercodes: 311, 316, 320, 321, 322 (siehe [README.md](README.md)).
