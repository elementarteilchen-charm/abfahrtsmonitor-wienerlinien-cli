"""Haltepunkte aus den OGD-Stammdaten laden und im Umkreis suchen."""

import csv
import math
import re
import time
import unicodedata
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

URL = "https://www.wienerlinien.at/ogd_realtime/doku/ogd/wienerlinien-ogd-haltepunkte.csv"
FILENAME = "haltepunkte.csv"
MAX_AGE = 7 * 24 * 3600
EARTH_RADIUS_M = 6_371_000


class StopDataError(Exception):
    pass


class SearchError(Exception):
    pass


@dataclass(frozen=True)
class StopPoint:
    stop_id: int
    diva: str
    name: str
    lat: float
    lon: float


@dataclass(frozen=True)
class NearbyStop:
    point: StopPoint
    distance: float | None  # None bei der Suche nach Namen


@dataclass(frozen=True)
class Match:
    name: str
    points: tuple[StopPoint, ...]


def download() -> bytes:
    request = urllib.request.Request(URL, headers={"User-Agent": "abfahrtsmonitor"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def parse(data: bytes) -> list[StopPoint]:
    """Zeilen ohne Koordinaten werden übersprungen."""
    # Der Server liefert auch für Fehlerseiten HTTP 200, daher die Kopfzeile prüfen.
    if not data.startswith(b"StopID;"):
        raise StopDataError("Antwort ist keine Haltepunkte-CSV.")
    points = []
    for row in csv.DictReader(data.decode("utf-8").splitlines(), delimiter=";"):
        try:
            lat, lon = float(row["Latitude"]), float(row["Longitude"])
            stop_id = int(row["StopID"])
        except (KeyError, TypeError, ValueError):
            continue
        if lat and lon:
            points.append(StopPoint(stop_id, row["DIVA"], row["StopText"], lat, lon))
    if not points:
        raise StopDataError("Haltepunkte-CSV enthält keine verwendbaren Zeilen.")
    return points


def load(
    cache_dir: Path,
    fetch: Callable[[], bytes] = download,
    now: Callable[[], float] = time.time,
) -> list[StopPoint]:
    """Aus dem Cache laden; nach sieben Tagen erneuern, sonst den alten Stand behalten."""
    path = cache_dir / FILENAME
    cached = None
    if path.exists():
        try:
            cached = parse(path.read_bytes())
        except (StopDataError, UnicodeDecodeError):
            cached = None
        if cached and now() - path.stat().st_mtime < MAX_AGE:
            return cached
    try:
        data = fetch()
        points = parse(data)
    except (OSError, StopDataError, UnicodeDecodeError) as error:
        if cached:
            return cached
        raise StopDataError(f"Stammdaten konnten nicht geladen werden: {error}") from None
    cache_dir.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)
    return points


def distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Entfernung in Metern (ebene Näherung, auf Stadtdistanzen genau genug)."""
    x = math.radians(lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2))
    y = math.radians(lat2 - lat1)
    return EARTH_RADIUS_M * math.hypot(x, y)


def nearby(points: list[StopPoint], lat: float, lon: float, radius: float) -> list[NearbyStop]:
    found = (NearbyStop(p, distance(lat, lon, p.lat, p.lon)) for p in points)
    return sorted((s for s in found if s.distance <= radius), key=lambda s: s.distance)


def nearest(points: list[StopPoint], lat: float, lon: float) -> list[NearbyStop]:
    """Alle Haltepunkte der nächstgelegenen Haltestelle."""
    everything = nearby(points, lat, lon, math.inf)
    if not everything:
        return []
    first = everything[0].point
    if not first.diva:
        return everything[:1]
    return [s for s in everything if s.point.diva == first.diva]


def _tokens(text: str) -> list[str]:
    """Kleinbuchstaben, ohne Akzente (ß → ss), Satzzeichen als Trenner."""
    plain = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", plain)


def _display_name(points: list[StopPoint]) -> str:
    names = [p.name for p in points]
    return min(set(names), key=lambda n: (-names.count(n), len(n), n))


def search(points: list[StopPoint], query: str) -> tuple[list[Match], bool]:
    """Haltestellen nach Namen suchen.

    Jedes Suchwort muss der Anfang eines Wortes im Namen sein. Gibt es dann keinen
    Treffer (z. B. bei „Alterlaa U6“), zählen die Haltestellen mit den meisten
    passenden Suchwörtern; der zweite Rückgabewert ist dann ``True``. Punkte ohne
    DIVA-Nummer werden übergangen.
    """
    wanted = _tokens(query)
    if not wanted:
        raise SearchError("Suchbegriff ist leer.")
    stations: dict[str, list[StopPoint]] = {}
    for point in points:
        # Ohne DIVA sind es keine Haltestellen, sondern z. B. Abstellplätze der Fahrzeuge.
        if point.diva:
            stations.setdefault(point.diva, []).append(point)

    scored = []
    for station in stations.values():
        best = 0
        for name in {p.name for p in station}:
            words = _tokens(name)
            best = max(best, sum(any(w.startswith(q) for w in words) for q in wanted))
        if best:
            name = _display_name(station)
            exact = _tokens(name) == wanted
            first = _tokens(name)[: len(wanted)] == wanted
            starts = _tokens(name)[0].startswith(wanted[0])
            scored.append((-best, not exact, not first, not starts, name, Match(name, tuple(station))))
    if not scored:
        return [], False
    scored.sort(key=lambda s: s[:5])
    top = scored[0][0]
    return [s[5] for s in scored if s[0] == top], top != -len(wanted)
