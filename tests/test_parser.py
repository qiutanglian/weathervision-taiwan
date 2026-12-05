import pytest

from weathervision.parser import ParseError, parse_forecast


def test_parses_all_22_counties(sample_response):
    data, _ = parse_forecast(sample_response)
    assert len(data) == 22
    assert "臺中市" in data  # parser 保留原始名稱，正規化交給 cleaner


def test_extracts_five_target_elements(sample_response):
    data, _ = parse_forecast(sample_response)
    assert set(data["臺中市"]) == {"Wx", "PoP", "MinT", "MaxT", "CI"}


def test_returns_forecast_period(sample_response):
    _, period = parse_forecast(sample_response, time_index=0)
    assert period == {"startTime": "2026-12-05 12:00:00", "endTime": "2026-12-05 18:00:00"}


def test_time_index_selects_later_slot(sample_response):
    first, _ = parse_forecast(sample_response, time_index=0)
    _, period = parse_forecast(sample_response, time_index=2)
    assert period["startTime"] == "2026-12-06 06:00:00"
    assert first  # 不同時段都能解析


def test_ignores_non_target_elements(sample_response):
    loc = sample_response["records"]["location"][0]
    loc["weatherElement"].append(
        {"elementName": "UVI", "time": [{"parameter": {"parameterName": "5"}}]}
    )
    data, _ = parse_forecast(sample_response)
    assert "UVI" not in data[loc["locationName"]]


def test_rejects_unsuccessful_response():
    with pytest.raises(ParseError):
        parse_forecast({"success": "false"})


def test_rejects_missing_records():
    with pytest.raises(ParseError):
        parse_forecast({"success": "true"})


def test_rejects_empty_location_list():
    with pytest.raises(ParseError):
        parse_forecast({"success": "true", "records": {"location": []}})
