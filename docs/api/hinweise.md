# Abweichungen zwischen PDF und echter API

Geprüft am **11.12.2026** (ca. 06:35 Uhr) mit einzelnen Abfragen gegen `https://www.wienerlinien.at/ogd_realtime/`.
Es sind Stichproben: „beobachtet“ heißt nicht „garantiert“. **Wo PDF und Beobachtung abweichen, gilt für die Implementierung die Beobachtung, der Parser bleibt tolerant.**

## Transport und Fehler

| Befund | Konsequenz |
|---|---|
| `http://` leitet mit 302 auf `https://` um | direkt `https://` verwenden |
| API-Fehler kommen mit HTTP **200** (320, 321 geprüft) | immer `message.messageCode` prüfen |
| Fehlerantwort enthält nur `message`, kein `data` | `data` optional behandeln |
| Unbekannte `stopId` → Code 1 „OK“ mit `monitors: []` (nicht 312) | leeres Ergebnis selbst melden |
| Die erste Abfrage (über `http://`) endete mit **HTTP 429** und HTML-Seite, Ursache unklar | 429 und Nicht-JSON abfangen, [Fair Use](README.md#fair-use-verbindlich) einhalten |
| `trafficInfo?name=ftazS_566` → HTTP 200, `text/html` mit PHP „Fatal error“ | Content-Type bzw. JSON-Parsing absichern |

## Defekte bzw. unbrauchbare Einzelabfragen

- `trafficInfo?name=…` lieferte für Namen aus der aktuellen Liste `trafficInfos: []` (`I20261211-0003`, `R2373-126`) oder den PHP-Fehler (`ftazS_566`).
- `news?name=…` lieferte leere Arrays (`ftazW_352`, `N20260209-0049`).
- `newsInfo` existiert nicht (HTTP 404).

**Empfehlung:** `trafficInfoList` / `newsList` abrufen und im Client nach `name` filtern.

## Monitor

| PDF | Beobachtet |
|---|---|
| `vehicle` nur, wenn abweichend von der Linie | bei **jeder** Abfahrt vorhanden |
| – | zusätzlich `vehicle.platform` und `vehicle.attributes` (`{}`) |
| `vehicle.onStop` Pflicht | nur 1-mal vorhanden (U6, `true`) → fehlt = `false` |
| `timeReal` optional | bestätigt, auch bei der U-Bahn teils nicht vorhanden |
| `municipalityId` (Beispiel `90000`, CSV-Doku `90001`) | `49000001` (Zahl) |
| `rbl` string | Zahl |
| Zeitfenster 70 Minuten | bestätigt (`countdown` 0 bis 70) |
| – | bei `diva` mehrere `monitors[]`, dieselbe `rbl` mehrfach → gruppieren |

## Störungen und News

| PDF | Beobachtet |
|---|---|
| Kategoriegruppe immer `pt` | `betriebsinformationechtzeit`, zusätzlich mit `title` |
| `relatedLines` / `relatedStops` teils kommagetrennter String | Arrays |
| `time.lastupdate`, `time.validfrom` | `lastUpdate`, `validFrom` |
| `alterCause` (Historie) | `alertCause` |
| – | Platzhalter: `alertCauseId` 255 „undefined alert cause“, `reasonId` 0 „undefined“ |
| `pictures`: Struktur offen | `[{ "description", "order", "url" }]` |
| Fahrzeugtypen laut CSV-Doku | zusätzlich `ptBus` (Ersatzlinie 26E) |
| News-Kategorie `news` | Filter ist `name=news`, in der Antwort heißt sie `aktuelles` (id 13296, Gruppe 61 `hinweise`); `name=aktuelles` liefert nichts |
| – | `pois[]` hat zusätzlich `id` und `location` (GeoJSON); `poiCategories[]` hat `trafficInfoNameList` |

## `languageId` unzuverlässig

- `monitor?…&languageId=en&languageId=de`: `languages` enthielt nur `de`.
- `trafficInfoList` und `newsList` mit `languageId=en`: kein Feld `languages`.
- `newsList?name=news` **ohne** `languageId`: 24 von 49 Einträgen mit `languages` (`de`).
- Englische Texte wurden nie geliefert. → `title` / `description` verwenden, `languages` nicht voraussetzen.

## CSV-Dateien

- Download-Adressen und Format (`;`, UTF-8) geprüft, Details in [stammdaten-csv.md](stammdaten-csv.md).
- Abweichend vom PDF: Gemeinde nicht immer `Wien`, viele Haltepunkte ohne `DIVA`, zusätzliche Verkehrsmittel.
- **HEAD-Anfragen sind wertlos:** auch nicht existierende Dateien liefern 200 `text/html`.

## Weiterhin offen

- Ab welcher Schwelle Fehler 316, HTTP 429 oder eine IP-Sperre greifen (Regel: [Fair Use](README.md#fair-use-verbindlich), mindestens 15 s Intervall).
- Werte von `Direction` (`fahrwegverlaeufe.csv` nicht geprüft).
- Werteskala von `priority` (beobachtet: nur `"1"`) und weitere `status`-Werte (beobachtet: nur `active`).
- Nicht getestet: `aArea`, `relatedLine`, `relatedStop`, Fehler 311 / 322, englische Texte bei anderer Meldungslage.

## Redaktionelle Fehler im PDF

- 5.3.3 verweist auf sich selbst (gemeint wohl 5.2.4).
- `[version].version` ist als „Datum der Release“ beschrieben.
- `pois` ist als „string“ typisiert, ist aber ein Array.
