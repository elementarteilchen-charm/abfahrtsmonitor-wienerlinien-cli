# abfahrt

Zeigt die nächste und übernächste Abfahrt der Wiener Linien an allen Haltestellen rund um den aktuellen Standort.

## Beispiel

![Beispielabfrage mit uv run abfahrt --name Alterlaa: Abfahrten an den Haltestellen Alterlaa und Schloss Alterlaa](docs/beispielabfrage.jpg)

## Voraussetzungen

- macOS, [uv](https://docs.astral.sh/uv/)
- Ein Kurzbefehl `AktuellerStandort`, der in der letzten Zeile `Breitengrad;Längengrad` ausgibt (davor optional die Adresse):

  ```bash
  shortcuts run AktuellerStandort | cat
  ```

### Kurzbefehl anlegen

In der App „Kurzbefehle“ einen Kurzbefehl mit dem Namen `AktuellerStandort` anlegen, der so aufgebaut ist:

![Aufbau des Kurzbefehls AktuellerStandort: Ort abrufen, Straße, PLZ, Breiten- und Längengrad auslesen und als Text ausgeben](docs/Kurzbefehl%20Aktueller%20Standort.jpg)

Die Ausgabe hat zwei Zeilen: `Straße, PLZ` und `Breitengrad;Längengrad`. Beim ersten Ausführen fragt macOS nach der Berechtigung für den Standort.

## Verwendung

```bash
uv run abfahrt
```

| Option | Bedeutung |
|---|---|
| `--name NAME` | Haltestelle nach Namen suchen, statt den Standort zu verwenden |
| `--radius METER` | Umkreis, Standard 250, maximal 1000 |
| `--coords 'BREITE;LÄNGE'` | Koordinaten statt Kurzbefehl |

`--name` lässt sich nicht mit `--radius` oder `--coords` kombinieren. Die Suche ignoriert Groß-/Kleinschreibung und Umlaute (`Währinger Strasse`); jedes Suchwort muss der Anfang eines Wortes im Namen sein. Gibt es dann keinen Treffer (z. B. `Alterlaa U6`), werden die Haltestellen mit den meisten passenden Wörtern gezeigt. Bei mehr als 5 Treffern werden nur die Namen aufgelistet.

```bash
abfahrt --name "Alterlaa U6"
```

`~` vor der Zeit heißt: laut Fahrplan, ohne Echtzeit. Ist keine Haltestelle im Umkreis, wird die nächstgelegene angezeigt.

Als Befehl `abfahrt` installieren:

```bash
uv tool install .
```

## Fair Use

Das Tool fragt die API höchstens alle 15 Sekunden ab, auch über Programmaufrufe hinweg. Siehe [docs/api/README.md](docs/api/README.md#fair-use-verbindlich).

Cache: `~/Library/Caches/abfahrtsmonitor/` (Stammdaten 7 Tage, letzte Antwort).

## Entwicklung

```bash
uv run pytest
```

Die Tests laufen ohne Netzwerk. API-Referenz: [docs/api](docs/api/README.md), Plan: [docs/plan.md](docs/plan.md).

## Lizenz und Haftung

[MIT-Lizenz](LICENSE). Die Nutzung erfolgt auf eigene Gefahr, ohne jede Gewährleistung oder Haftung.

Datenquelle: Wiener Linien / Stadt Wien – data.wien.gv.at (CC BY 4.0). Die Dokumentation unter `docs/api` ist aus den Unterlagen der Wiener Linien abgeleitet. Dieses Projekt ist nicht mit den Wiener Linien verbunden.
