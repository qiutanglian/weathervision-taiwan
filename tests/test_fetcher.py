"""用假的 Session 測試重試與錯誤處理，不連網。"""

import pytest
import requests

from weathervision import fetcher
from weathervision.fetcher import FetchError, fetch_forecast


class FakeResponse:
    def __init__(self, status=200, body=None):
        self.status_code = status
        self._body = body if body is not None else {"success": "true"}

    def json(self):
        if isinstance(self._body, Exception):
            raise self._body
        return self._body


class FakeSession:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append((url, params))
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(fetcher.time, "sleep", lambda s: None)


def test_success_sends_key_as_param():
    s = FakeSession([FakeResponse()])
    assert fetch_forecast("KEY", session=s) == {"success": "true"}
    url, params = s.calls[0]
    assert url.endswith("/F-C0032-001")
    assert params["Authorization"] == "KEY"
    assert "KEY" not in url


def test_retries_then_succeeds():
    s = FakeSession([requests.Timeout(), FakeResponse(503), FakeResponse()])
    assert fetch_forecast("KEY", session=s, retries=3)["success"] == "true"
    assert len(s.calls) == 3


def test_client_error_fails_fast_without_leaking_key():
    s = FakeSession([FakeResponse(401)])
    with pytest.raises(FetchError) as exc:
        fetch_forecast("SECRET-KEY", session=s, retries=3)
    assert len(s.calls) == 1
    assert "SECRET-KEY" not in str(exc.value)


def test_gives_up_after_retries():
    s = FakeSession([requests.ConnectionError()] * 3)
    with pytest.raises(FetchError, match="重試 3 次"):
        fetch_forecast("KEY", session=s, retries=3)


def test_invalid_json():
    s = FakeResponse(200, ValueError("bad"))
    with pytest.raises(FetchError, match="JSON"):
        fetch_forecast("KEY", session=FakeSession([s]))
