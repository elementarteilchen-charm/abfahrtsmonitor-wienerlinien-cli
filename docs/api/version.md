# `/version` – API-Version

> Live geprüft am 11.12.2026: Abweichungen vom PDF stehen in [hinweise.md](hinweise.md) und gehen den Angaben hier vor.

Quelle: Schnittstellendokumentation V1.6, Kapitel 6. Allgemeines: [README.md](README.md).

```
GET http://www.wienerlinien.at/ogd_realtime/version
GET http://www.wienerlinien.at/ogd_realtime/version?history=1
```

| Parameter | Typ | Pflicht | Beschreibung |
|---|---|---|---|
| `history` | integer | nein | auch Vorgänger-Versionen ausgeben |

## Response

`data.versions` ist ein **Array von Objekten**, die jeweils einen dieser Schlüssel enthalten:

| Schlüssel | Anzahl | Inhalt |
|---|---|---|
| `comingSoon` | 0..1 | nächste geplante Version (Objekt) |
| `current` | 0..1 | aktuelle Version (Objekt) |
| `history` | 0..n | frühere Versionen (Array) |

Je Versionsobjekt: `version` (string), `releaseDate` (date, `yyyy-MM-dd`), `info` (string, kann `\r\n` enthalten).

## Stand der echten API (11.12.2026)

`current`: `V1.6.0` (2026-10-19), passend zur PDF-Version 1.6. `comingSoon`: `V1.7.0` mit Platzhaltertext. `history`: `V1.5.0` bis `V1.0.0`. Versionsstrings haben das Format `Vx.y.z`.

## Beispiel

Die Versionsnummern sind Beispielwerte und passen nicht zur Dokumentversion 1.6.

```json
{
  "data": {
    "versions": [
      { "comingSoon": { "version": "1.2", "releaseDate": "2026-11-01", "info": "Neue Abfrage /version\r\n\r\nNeue Felder:\r\n" } },
      { "current": { "version": "1.1", "releaseDate": "2026-09-23", "info": "Aktuelle Version" } },
      { "history": [
        { "version": "1.0", "releaseDate": "2022-01-01", "info": "Zweite Version" },
        { "version": "0.9", "releaseDate": "2020-01-01", "info": "Beginn" }
      ] }
    ]
  },
  "message": { "value": "OK", "messageCode": 1, "serverTime": "2026-10-01T00:10:20.000+0200" }
}
```

Fehlercodes: 311, 316, 320, 321, 322 (siehe [README.md](README.md)).
