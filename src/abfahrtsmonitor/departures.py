"""Monitor-Antwort nach Haltestelle, Linie und Ziel gruppieren."""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta

from .stops import NearbyStop

PER_LINE = 2
GRACE = timedelta(seconds=30)
TYPE_ORDER = ("ptMetro", "ptTram", "ptTramWLB", "ptBusCity", "ptBus", "ptBusNight")


@dataclass(frozen=True)
class Departure:
    time: datetime
    planned_only: bool


@dataclass(frozen=True)
class Line:
    name: str
    towards: str
    type: str
    departures: tuple[Departure, ...]


@dataclass(frozen=True)
class Station:
    name: str
    distance: float | None
    lines: tuple[Line, ...]


def _clean(text: object) -> str:
    return " ".join(str(text or "").split())


def _departure(entry: dict) -> Departure | None:
    times = entry.get("departureTime") or {}
    for key, planned_only in (("timeReal", False), ("timePlanned", True)):
        try:
            return Departure(datetime.fromisoformat(times[key]), planned_only)
        except (KeyError, TypeError, ValueError):
            continue
    return None


def _line_key(line: Line) -> tuple:
    rank = TYPE_ORDER.index(line.type) if line.type in TYPE_ORDER else len(TYPE_ORDER)
    number = re.search(r"\d+", line.name)
    return rank, int(number.group()) if number else 0, line.name, line.towards


def group(data: dict, near: list[NearbyStop], now: datetime) -> list[Station]:
    """Haltestellen nach Entfernung; auch solche ohne Abfahrten bleiben enthalten."""
    station_of: dict[int, str] = {}
    names: dict[str, str] = {}
    distances: dict[str, float | None] = {}
    for stop in near:
        key = stop.point.diva or stop.point.name
        station_of[stop.point.stop_id] = key
        names.setdefault(key, stop.point.name)
        known = [d for d in (stop.distance, distances.get(key)) if d is not None]
        distances[key] = min(known) if known else None

    found: dict[str, dict[tuple[str, str], tuple[str, set]]] = {key: {} for key in distances}
    for monitor in data.get("monitors") or []:
        properties = (monitor.get("locationStop") or {}).get("properties") or {}
        try:
            rbl = int(properties["attributes"]["rbl"])
            key = station_of[rbl]
        except (KeyError, TypeError, ValueError):
            continue
        names[key] = _clean(properties.get("title")) or names[key]
        for line in monitor.get("lines") or []:
            for entry in (line.get("departures") or {}).get("departure") or []:
                departure = _departure(entry)
                if departure is None or departure.time < now - GRACE:
                    continue
                vehicle = entry.get("vehicle") or {}
                name = _clean(vehicle.get("name") or line.get("name"))
                towards = _clean(vehicle.get("towards") or line.get("towards"))
                kind = vehicle.get("type") or line.get("type") or ""
                _, times = found[key].setdefault((name, towards), (kind, set()))
                # Dieselbe Abfahrt kann in mehreren Monitoren stehen.
                times.add((departure.time, departure.planned_only, rbl))

    stations = []
    # Ohne Entfernung (Namenssuche) bleibt die Reihenfolge der Treffer erhalten.
    for key in sorted(distances, key=lambda k: (distances[k] is None, distances[k] or 0)):
        lines = [
            Line(name, towards, kind, tuple(Departure(t, p) for t, p, _ in sorted(times)[:PER_LINE]))
            for (name, towards), (kind, times) in found[key].items()
        ]
        stations.append(Station(names[key], distances[key], tuple(sorted(lines, key=_line_key))))
    return stations
