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
