"""Ausgabe mit rich."""

from datetime import datetime

from rich import box
from rich.console import Console
from rich.table import Table
from rich.text import Text

from .departures import PER_LINE, Departure, Station

METRO_COLORS = {"U1": "red", "U2": "magenta", "U3": "dark_orange", "U4": "green", "U6": "orange4"}
TYPE_COLORS = {"ptTram": "red", "ptTramWLB": "blue", "ptBusCity": "cyan", "ptBus": "cyan", "ptBusNight": "yellow"}


def format_departure(departure: Departure | None, now: datetime) -> str:
    if departure is None:
        return "–"
    minutes = max(0, int((departure.time - now).total_seconds() // 60))
    text = f"{minutes} min" if minutes else "jetzt"
    return f"~{text}" if departure.planned_only else text


def render(console: Console, stations: list[Station], now: datetime) -> None:
    planned = False
    for station in stations:
        console.print()
        console.print(Text.assemble((station.name, "bold"), (f" · {station.distance:.0f} m", "dim")))
        if not station.lines:
            console.print("  keine Abfahrten gemeldet", style="dim")
            continue
        table = Table(box=box.SIMPLE_HEAD, pad_edge=False)
        table.add_column("Linie", no_wrap=True)
        table.add_column("Richtung", overflow="ellipsis")
        table.add_column("Nächste", justify="right", no_wrap=True)
        table.add_column("Danach", justify="right", no_wrap=True)
        for line in station.lines:
            color = METRO_COLORS.get(line.name) or TYPE_COLORS.get(line.type, "white")
            padded = list(line.departures) + [None] * (PER_LINE - len(line.departures))
            planned = planned or any(d.planned_only for d in line.departures)
            table.add_row(
                Text(line.name, style=f"bold {color}"),
                Text(line.towards),
                *(format_departure(d, now) for d in padded),
            )
        console.print(table)
    if planned:
        console.print("~ = laut Fahrplan, ohne Echtzeit", style="dim")
