import os

import pytest

from abfahrtsmonitor import stops


def fail() -> bytes:
    raise OSError("offline")


def test_parse_skips_stops_without_coordinates(stop_csv):
    ids = {p.stop_id for p in stops.parse(stop_csv)}
    assert 147 in ids and 26 not in ids


def test_radius_and_order(near):
    assert [s.distance for s in near] == sorted(s.distance for s in near)
    assert all(s.distance <= 250 for s in near)
    assert 147 in {s.point.stop_id for s in near}
    assert 4103 not in {s.point.stop_id for s in near}


def test_nearest_returns_whole_station(stop_csv):
    found = stops.nearest(stops.parse(stop_csv), 48.17, 16.37)
    assert [s.point.name for s in found] == ["Keplerplatz"]


def test_cache_is_used_then_refreshed(tmp_path, stop_csv):
    calls = []

    def fetch():
        calls.append(1)
        return stop_csv

    stops.load(tmp_path, fetch)
    stops.load(tmp_path, fetch)
    assert len(calls) == 1
    os.utime(tmp_path / stops.FILENAME, (0, 0))
    stops.load(tmp_path, fetch)
    assert len(calls) == 2


def test_stale_cache_survives_failed_refresh(tmp_path, stop_csv):
    stops.load(tmp_path, lambda: stop_csv)
    os.utime(tmp_path / stops.FILENAME, (0, 0))
    assert stops.load(tmp_path, fail)
    assert stops.load(tmp_path, lambda: b"<html>nicht gefunden</html>")
    assert (tmp_path / stops.FILENAME).read_bytes() == stop_csv


def test_no_cache_and_no_network(tmp_path):
    with pytest.raises(stops.StopDataError):
        stops.load(tmp_path, fail)


def names(matches):
    return [m.name for m in matches]


def test_search_groups_by_station_and_ignores_case_and_umlauts(stop_csv):
    points = stops.parse(stop_csv)
    for query in ("volksoper", "Währinger Strasse", "WAHRINGER straße volksoper"):
        matches, partial = stops.search(points, query)
        assert len(matches) == 1 and not partial
        assert len({p.diva for p in matches[0].points}) == 1


def test_search_ranks_exact_start_first(stop_csv):
    matches, partial = stops.search(stops.parse(stop_csv), "alterlaa")
    assert names(matches) == ["Alterlaa U", "Schloss Alterlaa"] and not partial


def test_search_needs_all_words(stop_csv):
    matches, partial = stops.search(stops.parse(stop_csv), "Alterlaa U")
    assert names(matches) == ["Alterlaa U"] and not partial


def test_search_falls_back_to_partial_match(stop_csv):
    matches, partial = stops.search(stops.parse(stop_csv), "Alterlaa U6")
    assert partial and names(matches)[0] == "Alterlaa U"
    assert "Abstellplatz Alterlaa U" not in names(matches)


def test_search_words_match_word_beginnings_only(stop_csv):
    assert stops.search(stops.parse(stop_csv), "laa")[0] == []
    assert stops.search(stops.parse(stop_csv), "zzz")[0] == []


def test_empty_query(stop_csv):
    with pytest.raises(stops.SearchError):
        stops.search(stops.parse(stop_csv), " ,. ")
