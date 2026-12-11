import json
from datetime import datetime
from pathlib import Path

import pytest

from abfahrtsmonitor import stops

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def stop_csv() -> bytes:
    return (FIXTURES / "haltepunkte.csv").read_bytes()


@pytest.fixture
def monitor_body() -> bytes:
    return (FIXTURES / "monitor.json").read_bytes()


@pytest.fixture
def monitor_data(monitor_body) -> dict:
    return json.loads(monitor_body)["data"]


@pytest.fixture
def server_time(monitor_body) -> datetime:
    return datetime.fromisoformat(json.loads(monitor_body)["message"]["serverTime"])


@pytest.fixture
def near(stop_csv):
    return stops.nearby(stops.parse(stop_csv), 48.2252706, 16.3493292, 250)
