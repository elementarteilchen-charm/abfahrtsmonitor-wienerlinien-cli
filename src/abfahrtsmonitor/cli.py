"""Kommandozeile: ``abfahrt``."""

import argparse
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.text import Text

from . import api, departures, location, render, stops

CACHE_DIR = Path.home() / "Library" / "Caches" / "abfahrtsmonitor"
DEFAULT_RADIUS = 250
# Fair Use: nur Haltepunkte abfragen, die für die persönliche Auskunft nötig sind.
MAX_RADIUS = 1000
MAX_MATCHES = 5


def _radius(value: str) -> int:
    number = int(value)
    if not 0 < number <= MAX_RADIUS:
        raise argparse.ArgumentTypeError(f"muss zwischen 1 und {MAX_RADIUS} liegen")
    return number


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="abfahrt", description="Nächste Abfahrten der Wiener Linien in der Nähe."
    )
    parser.add_argument(
        "--name", metavar="NAME",
        help="Haltestelle nach Namen suchen statt den Standort zu verwenden",
    )
    parser.add_argument(
        "--radius", type=_radius, metavar="METER",
        help=f"Umkreis in Metern (Standard: {DEFAULT_RADIUS}, maximal {MAX_RADIUS})",
    )
    parser.add_argument(
        "--coords", metavar="'BREITE;LÄNGE'",
        help="Koordinaten statt Kurzbefehl, in Anführungszeichen",
    )
    args = parser.parse_args(argv)
    if args.name and (args.coords or args.radius):
        parser.error("--name kann nicht mit --coords oder --radius kombiniert werden")
    if args.radius is None:
        args.radius = DEFAULT_RADIUS
    return args


def _find_by_name(points: list[stops.StopPoint], name: str, console: Console) -> list[stops.NearbyStop]:
    matches, partial = stops.search(points, name)
    if not matches:
        raise stops.SearchError(f"Keine Haltestelle gefunden für „{name}“.")
    if len(matches) > MAX_MATCHES:
        shown = "\n".join(f"  {m.name}" for m in matches[:15])
        more = "\n  …" if len(matches) > 15 else ""
        raise stops.SearchError(
            f"{len(matches)} Haltestellen gefunden, bitte genauer suchen:\n{shown}{more}"
        )
    console.print(render.search_line(name, partial))
    return [stops.NearbyStop(p, None) for m in matches for p in m.points]


def run(args: argparse.Namespace, console: Console) -> None:
    if args.name:
        with console.status("Haltestellen werden gesucht …"):
            points = stops.load(CACHE_DIR)
        near = _find_by_name(points, args.name, console)
    else:
        if args.coords:
            here = location.Location(*location.parse_coords(args.coords))
        else:
            with console.status("Standort wird ermittelt …"):
                here = location.from_shortcut()

        label = here.address or f"{here.lat:.5f}, {here.lon:.5f}"
        console.print(render.location_line(label, args.radius))

        with console.status("Haltestellen werden gesucht …"):
            points = stops.load(CACHE_DIR)
        near = stops.nearby(points, here.lat, here.lon, args.radius)
        if not near:
            near = stops.nearest(points, here.lat, here.lon)
            console.print("Keine Haltestelle im Umkreis, hier die nächstgelegene:", style="yellow")

    with console.status("Abfahrten werden abgefragt …") as status:
        data = api.fetch_monitor(
            [s.point.stop_id for s in near],
            CACHE_DIR,
            on_wait=lambda seconds: status.update(f"Fair Use: warte {seconds:.0f} s …"),
        )

    now = datetime.now().astimezone()
    render.render(console, departures.group(data, near, now), now)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    console = Console()
    try:
        run(args, console)
    except (
        location.LocationError, stops.StopDataError, stops.SearchError, api.ApiError, OSError
    ) as error:
        Console(stderr=True).print(Text(f"Fehler: {error}", style="red"))
        return 1
    except KeyboardInterrupt:
        return 130
    return 0
