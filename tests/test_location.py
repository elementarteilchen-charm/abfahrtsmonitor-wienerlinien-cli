import subprocess

import pytest

from abfahrtsmonitor import location


def test_shortcut_output_with_address_and_coords():
    here = location.parse_shortcut_output("Musterstraße 1, 1090\n48.2252;16.3493")
    assert here == location.Location(48.2252, 16.3493, "Musterstraße 1, 1090")


def test_decimal_comma():
    assert location.parse_coords("48,2252; 16,3493") == (48.2252, 16.3493)


@pytest.mark.parametrize("output", ["", "Musterstraße 1, 1090", "48.2;16.3;1", "99;16", "nan;16"])
def test_invalid_output(output):
    with pytest.raises(location.LocationError):
        location.parse_shortcut_output(output)


def test_shortcut_timeout(monkeypatch):
    def run(*args, **kwargs):
        raise subprocess.TimeoutExpired("shortcuts", 30)

    monkeypatch.setattr(location.subprocess, "run", run)
    with pytest.raises(location.LocationError, match="antwortet nicht"):
        location.from_shortcut()
