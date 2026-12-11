import io
from datetime import timedelta

from rich.console import Console

from abfahrtsmonitor import departures, render
from abfahrtsmonitor.departures import Departure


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
