import io
import urllib.error

import pytest

from abfahrtsmonitor import api


class Clock:
    def __init__(self):
        self.time = 1000.0
        self.slept = []

    def now(self):
        return self.time

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.time += seconds


@pytest.fixture
def call(tmp_path, monitor_body):
    clock, urls = Clock(), []

    def run(ids, body=monitor_body):
        def fetch(url):
            urls.append(url)
            return body

        return api.fetch_monitor(ids, tmp_path, fetch, clock.now, clock.sleep)

    run.clock, run.urls = clock, urls
    return run


def test_one_request_for_all_stops(call):
    assert call([189, 147, 147])["monitors"]
    assert call.urls == [f"{api.URL}?stopId=147&stopId=189"]


def test_same_stops_within_15_seconds_come_from_cache(call):
    first = call([147])
    call.clock.time += 14
    assert call([147]) == first
    assert len(call.urls) == 1 and call.clock.slept == []
    call.clock.time += 1
    call([147])
    assert len(call.urls) == 2 and call.clock.slept == []


def test_other_stops_wait_for_the_rest_of_the_interval(call):
    call([147])
    call.clock.time += 5
    call([189])
    assert call.clock.slept == [10]


def test_failed_request_also_counts(call):
    with pytest.raises(api.ApiError):
        call([147], b"<html>429</html>")
    call([147])
    assert call.clock.slept == [15]


@pytest.mark.parametrize(
    "body, message",
    [
        (b'{"message":{"messageCode":316,"value":"x"}}', "Abfragelimit"),
        (b'{"message":{"messageCode":320,"value":"invalid"}}', "320: invalid"),
        (b"<br /><b>Fatal error</b>", "keine gültige"),
        (b"[]", "keine gültige"),
    ],
)
def test_errors(body, message):
    with pytest.raises(api.ApiError, match=message):
        api.parse(body)


def test_http_429(monkeypatch):
    def urlopen(*args, **kwargs):
        raise urllib.error.HTTPError(api.URL, 429, "Too Many Requests", {}, io.BytesIO())

    monkeypatch.setattr(api.urllib.request, "urlopen", urlopen)
    with pytest.raises(api.ApiError, match="429"):
        api.download(api.URL)
