import io
from datetime import datetime, timedelta, timezone

from rich.console import Console

from abfahrtsmonitor import departures, render
from abfahrtsmonitor.departures import Departure, Line, Station


def test_next_two_per_line_and_direction(monitor_data, near, server_time):
    [station] = departures.group(monitor_data, near, server_time)
    keys = [(line.name, line.towards) for line in station.lines]
    assert len(keys) == len(set(keys))
    assert station.lines[0].name == "U6"
    for line in station.lines:
        times = [d.time for d in line.departures]
        assert 1 <= len(times) <= 2 and times == sorted(times)


def test_past_departures_are_dropped(monitor_data, near, server_time):
    [station] = departures.group(monitor_data, near, server_time + timedelta(hours=3))
    assert station.lines == ()


def test_station_without_departures_stays(near, server_time):
    [station] = departures.group({"monitors": []}, near, server_time)
    assert station.lines == ()


def test_vehicle_overrides_line_and_planned_time(near, server_time):
    time = (server_time + timedelta(minutes=4)).isoformat()
    data = {"monitors": [{
        "locationStop": {"properties": {"title": "Test", "attributes": {"rbl": 147}}},
        "lines": [{"name": "40", "towards": "Weit", "departures": {"departure": [
            {"departureTime": {"timePlanned": time}, "vehicle": {"towards": "Kurz  "}},
        ]}}],
    }]}
    [station] = departures.group(data, near, server_time)
    [line] = station.lines
    assert (line.name, line.towards) == ("40", "Kurz")
    assert line.departures[0].planned_only


def test_format(server_time):
    def at(seconds, planned=False):
        departure = Departure(server_time + timedelta(seconds=seconds), planned)
        return render.format_departure(departure, server_time)

    assert at(20) == "jetzt"
    assert at(179) == "2 min"
    assert at(480, True) == "~8 min"
    assert render.format_departure(None, server_time) == "–"


def test_render_table(monitor_data, near, server_time):
    console = Console(file=io.StringIO(), width=100)
    render.render(console, departures.group(monitor_data, near, server_time), server_time)
    output = console.file.getvalue()
    assert "Volksoper" in output and "U6" in output and "Danach" in output
    assert any(line.startswith("🚏 ") for line in output.splitlines())


def _station(name, *lines):
    deps = (Departure(datetime(2026, 1, 1, tzinfo=timezone.utc), False),)
    return Station(name, 100, tuple(Line(n, "Ziel", t, deps) for n, t in lines))


def test_lines_at_a_shared_station_get_different_colors():
    stations = [_station("A", ("62A", "ptBusCity"), ("64A", "ptBusCity"), ("U6", "ptMetro"), ("40", "ptTram"))]
    colors = render.line_colors(stations)
    assert "U6" not in colors
    assert len({colors["62A"], colors["64A"], colors["40"]}) == 3


def test_color_is_the_same_at_every_station():
    stations = [
        _station("A", ("62A", "ptBusCity"), ("64A", "ptBusCity")),
        _station("B", ("64A", "ptBusCity")),
    ]
    assert render.line_colors(stations).keys() == {"62A", "64A"}


def test_single_line_keeps_type_color():
    assert render.line_colors([_station("A", ("40", "ptTram"))]) == {}


def test_station_name_is_bold_and_location_yellow(near, monitor_data, server_time):
    console = Console(file=io.StringIO(), force_terminal=True, color_system="standard", width=100)
    render.render(console, departures.group(monitor_data, near, server_time), server_time)
    assert "\x1b[1m" in console.file.getvalue()
    assert render.location_line("Hier", 250).style == "yellow"
