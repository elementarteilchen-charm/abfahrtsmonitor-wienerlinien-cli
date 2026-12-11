"""Zugriff auf /monitor unter Einhaltung der Fair-Use-Regel (siehe docs/api/README.md)."""

import fcntl
import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path

URL = "https://www.wienerlinien.at/ogd_realtime/monitor"
MIN_INTERVAL = 15.0
STATE_FILE = "monitor.json"
LOCK_FILE = "monitor.lock"


class ApiError(Exception):
    pass


def download(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "abfahrtsmonitor",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        if error.code == 429:
            raise ApiError("Zu viele Anfragen (HTTP 429). Bitte später erneut versuchen.") from None
        raise ApiError(f"Die API antwortet mit HTTP {error.code}.") from None
    except (OSError, http.client.HTTPException) as error:
        raise ApiError(f"Die API ist nicht erreichbar: {error}") from None


def parse(body: bytes) -> dict:
    """Liefert ``data``; Fehler kommen bei dieser API mit HTTP 200."""
    try:
        payload = json.loads(body)
        code = payload["message"]["messageCode"]
        message = payload["message"].get("value", "")
    except (ValueError, KeyError, TypeError, AttributeError):
        raise ApiError("Die API hat keine gültige JSON-Antwort geliefert.") from None
    if code == 316:
        raise ApiError("Abfragelimit der API erreicht (316). Bitte später erneut versuchen.")
    if code != 1:
        raise ApiError(f"API-Fehler {code}: {message}")
    return payload.get("data") or {}


def _read_state(path: Path) -> dict:
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
        float(state["requested_at"])
        return state
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def fetch_monitor(
    stop_ids: list[int],
    cache_dir: Path,
    fetch: Callable[[str], bytes] = download,
    now: Callable[[], float] = time.time,
    sleep: Callable[[float], None] = time.sleep,
    on_wait: Callable[[float], None] = lambda seconds: None,
) -> dict:
    """Eine Anfrage für alle Haltepunkte, höchstens alle 15 s, auch programmübergreifend.

    Innerhalb der Sperrfrist wird für dieselben Haltepunkte die gespeicherte
    Antwort verwendet, sonst wird gewartet.
    """
    ids = sorted(set(stop_ids))
    cache_dir.mkdir(parents=True, exist_ok=True)
    state_path = cache_dir / STATE_FILE
    with open(cache_dir / LOCK_FILE, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = _read_state(state_path)
        if state:
            elapsed = max(0.0, now() - state["requested_at"])
            if elapsed < MIN_INTERVAL:
                if state.get("stop_ids") == ids and state.get("data") is not None:
                    return state["data"]
                on_wait(MIN_INTERVAL - elapsed)
                sleep(MIN_INTERVAL - elapsed)

        # Zeitpunkt schon vor der Anfrage speichern: auch Fehlversuche zählen.
        state = {"requested_at": now(), "stop_ids": ids, "data": None}
        state_path.write_text(json.dumps(state), encoding="utf-8")
        query = urllib.parse.urlencode([("stopId", i) for i in ids])
        state["data"] = parse(fetch(f"{URL}?{query}"))
        state_path.write_text(json.dumps(state), encoding="utf-8")
        return state["data"]
