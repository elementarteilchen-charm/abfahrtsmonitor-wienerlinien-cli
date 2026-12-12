import pytest

from abfahrtsmonitor import api, cli


@pytest.fixture
def offline(monkeypatch, tmp_path, stop_csv, monitor_body):
    monkeypatch.setattr(cli, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(cli.stops, "load", lambda cache_dir: cli.stops.parse(stop_csv))
    monkeypatch.setattr(cli.api, "fetch_monitor", lambda *a, **k: api.parse(monitor_body))


def test_run_with_coords(offline, capsys):
    assert cli.main(["--coords", "48.2252706;16.3493292"]) == 0
    assert "Umkreis 250 m" in capsys.readouterr().out


def test_nothing_in_radius(offline, capsys):
    assert cli.main(["--coords", "48.30;16.50"]) == 0
    assert "nächstgelegene" in capsys.readouterr().out


def test_bad_coords(offline, capsys):
    assert cli.main(["--coords", "hier"]) == 1
    assert "Fehler" in capsys.readouterr().err


@pytest.mark.parametrize("radius", ["0", "5000"])
def test_radius_limits(radius):
    with pytest.raises(SystemExit):
        cli.parse_args(["--radius", radius])


def test_search_by_name(offline, capsys):
    assert cli.main(["--name", "Volksoper"]) == 0
    output = capsys.readouterr().out
    assert "Suche: Volksoper" in output and "Standort" not in output
    assert "m\n" not in output.splitlines()[2]  # keine Entfernung in der Kopfzeile


def test_search_without_result(offline, capsys):
    assert cli.main(["--name", "zzz"]) == 1
    assert "Keine Haltestelle" in capsys.readouterr().err


def test_search_with_too_many_results(offline, monkeypatch, capsys):
    monkeypatch.setattr(cli, "MAX_MATCHES", 1)
    assert cli.main(["--name", "alterlaa"]) == 1
    assert "genauer suchen" in capsys.readouterr().err


@pytest.mark.parametrize("extra", [["--coords", "48;16"], ["--radius", "100"]])
def test_name_excludes_location_options(extra):
    with pytest.raises(SystemExit):
        cli.parse_args(["--name", "x", *extra])
