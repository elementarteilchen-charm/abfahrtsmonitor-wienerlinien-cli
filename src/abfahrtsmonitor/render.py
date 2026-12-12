"""Ausgabe mit rich."""

from datetime import datetime

from rich import box
from rich.console import Console
from rich.table import Table
from rich.text import Text

from .departures import PER_LINE, Departure, Station

METRO_COLORS = {"U1": "red", "U2": "magenta", "U3": "dark_orange", "U4": "green", "U6": "orange4"}
TYPE_COLORS = {"ptTram": "red", "ptTramWLB": "blue", "ptBusCity": "cyan", "ptBus": "cyan", "ptBusNight": "yellow"}
# Für Haltestellen mit mehreren Linien: gut unterscheidbar, ohne Gelb (Standort) und ohne U-Bahn-Farben.
PALETTE = ("cyan", "magenta", "green", "dark_orange", "dodger_blue2", "red", "medium_purple", "spring_green3")


STOP_EMOJI = "🚏"


def location_line(label: str, radius: int) -> Text:
    return Text(f"Standort: {label}   (Umkreis {radius} m)", style="yellow")


def search_line(query: str, partial: bool) -> Text:
    text = f"Suche: {query}"
    if partial:
        text += "   (keine vollständige Übereinstimmung, Treffer für Teile des Suchbegriffs)"
    return Text(text, style="yellow")


def line_colors(stations: list[Station]) -> dict[str, str]:
    """Eigene Farbe je Linie, wenn irgendwo mehrere Linien halten.

    Die Farbe gilt für die ganze Ausgabe, damit eine Linie an jeder Haltestelle gleich aussieht.
    """
    colors: dict[str, str] = {}
    for station in stations:
        names = list(dict.fromkeys(line.name for line in station.lines))
        if len(names) < 2:
            continue
        for name in names:
            if name not in METRO_COLORS and name not in colors:
                colors[name] = PALETTE[len(colors) % len(PALETTE)]
    return colors


def format_departure(departure: Departure | None, now: datetime) -> str:
    if departure is None:
        return "–"
    minutes = max(0, int((departure.time - now).total_seconds() // 60))
    text = f"{minutes} min" if minutes else "jetzt"
    return f"~{text}" if departure.planned_only else text


def render(console: Console, stations: list[Station], now: datetime) -> None:
    planned = False
    colors = line_colors(stations)
    for station in stations:
        console.print()
        title = f"{STOP_EMOJI} {station.name}"
        if station.distance is not None:
            title += f" · {station.distance:.0f} m"
        console.print(Text(title, style="yellow bold"))
        if not station.lines:
            console.print("  keine Abfahrten gemeldet", style="dim")
            continue
        table = Table(box=box.SIMPLE_HEAD, pad_edge=False)
        table.add_column("Linie", no_wrap=True)
        table.add_column("Richtung", overflow="ellipsis")
        table.add_column("Nächste", justify="right", no_wrap=True)
        table.add_column("Danach", justify="right", no_wrap=True)
        for line in station.lines:
            color = METRO_COLORS.get(line.name) or colors.get(line.name) or TYPE_COLORS.get(line.type, "white")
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
