# `/newsList` und `/news` – Hinweise und Aufzugswartungen

> Live geprüft am 11.12.2026: Abweichungen vom PDF stehen in [hinweise.md](hinweise.md) und gehen den Angaben hier vor.

Quelle: Schnittstellendokumentation V1.6, Kapitel 5. Allgemeines: [README.md](README.md).

Kategoriegruppe `news` mit den Kategorien `news` (Aktuelles) und `aufzugsservice` (Aufzugswartungen).

## `GET /newsList`

| Parameter | Typ | Pflicht | Beschreibung | Default |
|---|---|---|---|---|
| `relatedLine` | string | nein | Linienname, 0..n-mal | alle |
| `relatedStop` | string | nein | Haltepunkt-ID, 0..n-mal | alle |
| `name` | string | nein | **Kategorie** (`news`, `aufzugsservice`), 0..n-mal | alle |
| `languageId` | string | nein | zusätzlich `de`, `en` | – |

```
http://www.wienerlinien.at/ogd_realtime/newsList
http://www.wienerlinien.at/ogd_realtime/newsList?relatedLine=U3&relatedStop=304&name=aufzugsservice
```

## `GET /news` (oder `/newsInfo`, siehe unten)

| Parameter | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `name` | string | ja | **Name eines Eintrags** (`pois[].name`), 1..n-mal |
| `languageId` | string | nein | zusätzlich `de`, `en` |

> Getestet: `/newsInfo` (Beispiel in 5.4) gibt 404, `/news` antwortet, lieferte aber nur leere Arrays. Stattdessen `newsList` verwenden.

## Response (`data`)

### `poiCategoryGroups[]` (✔)

`id` (integer, `-1` für Aufzugsservice), `name`

### `poiCategories[]` (✔)

`id` (integer; in der Tabelle fälschlich `newsCategories.id`), `refPoiCategoryGroupId`, `name`, `title`

### `pois[]`

| Feld | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `refPoiCategoryId` | integer | ✔ | → `poiCategories[].id` |
| `name` | string | ✔ | eindeutiger Name |
| `title` | string | ✔ | Titel |
| `subtitle` | string | – | Untertitel |
| `description` | string | ✔ | Beschreibung |
| `time.start` | datetime | ✔ | Beginn der **Anzeige** |
| `time.validfrom` | datetime | ✔ | Beginn der **Gültigkeit** |
| `time.end` | datetime | – | Ende der Gültigkeit |
| `elevatorId` | string | – | Aufzugskennung |
| `languages` | array | – | je Sprache `title`, `descriptionPlain`, `descriptionHtml` |
| `relatedLines` | string | – | kommagetrennt |
| `relatedStops` | string | – | Haltepunkte, kommagetrennt |
| `relatedLinesDetails[]` | array | – | `lineId`, `lineName`, `vehicleType`, `relatedStops` |
| `attributes` | object | – | Zusatzinfos, siehe unten |

Laut Änderungshistorie (V1.6) außerdem: `alertCauseId`, `alterCause` (vermutlich `alertCause`), `reasonId`, `reasonName`.

### `pois[].attributes` (Aufzugswartung)

| Feld | Beschreibung |
|---|---|
| `status` | z. B. `geplante Wartung` |
| `station` | Haltestelle |
| `location` | Ort des Aufzugs |
| `towards` | Richtungen der Linie |
| `relatedLines`, `relatedStops` | Linien / Haltepunkte |
| `rbls` | Haltepunkte |
| `ausVon`, `ausBis` | Wartungsbeginn/-ende, Format **`dd.MM.yyyy HH:mm`** |

Die Tabelle schreibt teils `news.attributes.*`; im Beispiel liegen alle Felder unter `pois[].attributes`.
Die Beispiele zeigen `relatedLines`, `relatedStops` und `rbls` als Arrays, obwohl die Tabelle Strings nennt.

## Beispiel (gekürzt)

```json
{
  "data": {
    "pois": [{
      "refPoiCategoryId": -1,
      "name": "eS_282",
      "title": "Währinger Straße",
      "description": "U6 Bahnsteig Ri. Siebenhirten - Ausgang Währingerstraße",
      "attributes": {
        "relatedLines": ["U6"], "relatedStops": [4604], "rbls": [4604],
        "location": "U6 Bahnsteig Ri. Siebenhirten - Ausgang Währingerstraße",
        "station": "Währinger Straße", "status": "geplante Wartung",
        "ausVon": "09.08.2013 01:00", "ausBis": "09.08.2013 05:00",
        "towards": "U6 Siebenhirten"
      }
    }],
    "poiCategories": [{ "id": -1, "refPoiCategoryGroupId": -1, "title": "Aufzugsservice", "name": "aufzugsservice" }],
    "poiCategoryGroups": [{ "id": -1, "name": "news" }]
  }
}
```

Fehlercodes: 311, 316, 320, 321, 322 (siehe [README.md](README.md)).
