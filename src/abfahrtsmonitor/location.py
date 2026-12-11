"""Aktuellen Standort über den macOS-Kurzbefehl ermitteln."""

import subprocess
from dataclasses import dataclass

SHORTCUT = "AktuellerStandort"
TIMEOUT = 30


class LocationError(Exception):
    pass


@dataclass(frozen=True)
class Location:
    lat: float
    lon: float
    address: str = ""


def parse_coords(text: str) -> tuple[float, float]:
    """Liest ``Breite;Länge``; ein Dezimalkomma ist erlaubt."""
    parts = text.strip().split(";")
    try:
        lat, lon = (float(p.strip().replace(",", ".")) for p in parts)
    except ValueError:
        raise LocationError(f"Koordinaten nicht im Format Breite;Länge: {text!r}") from None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise LocationError(f"Koordinaten außerhalb des gültigen Bereichs: {text!r}")
    return lat, lon


def parse_shortcut_output(output: str) -> Location:
    """Letzte Zeile: Koordinaten, alles davor: Adresse."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    if not lines:
        raise LocationError(f"Der Kurzbefehl {SHORTCUT} hat nichts ausgegeben.")
    lat, lon = parse_coords(lines[-1])
    return Location(lat, lon, ", ".join(lines[:-1]))


def from_shortcut() -> Location:
    try:
        result = subprocess.run(
            ["shortcuts", "run", SHORTCUT],
            capture_output=True,
            encoding="utf-8",
            timeout=TIMEOUT,
            check=True,
        )
    except FileNotFoundError:
        raise LocationError("Befehl 'shortcuts' nicht gefunden (nur unter macOS).") from None
    except subprocess.TimeoutExpired:
        raise LocationError(f"Kurzbefehl {SHORTCUT} antwortet nicht ({TIMEOUT} s).") from None
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or "").strip()
        raise LocationError(f"Kurzbefehl {SHORTCUT} fehlgeschlagen. {detail}".strip()) from None
    return parse_shortcut_output(result.stdout)
