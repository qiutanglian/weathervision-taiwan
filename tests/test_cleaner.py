import pytest

from weathervision.cleaner import clean_forecast, clean_record, normalize_county
from weathervision.parser import parse_forecast


@pytest.mark.parametrize(
    "raw, expected",
    [("臺中市", "台中市"), ("臺北市", "台北市"), ("新北市", "新北市"), (" 臺東縣 ", "台東縣")],
)
def test_normalize_county(raw, expected):
    assert normalize_county(raw) == expected


def test_clean_record_formats_units():
    raw = {"Wx": "多雲", "PoP": "20", "MinT": "21", "MaxT": "28", "CI": "舒適"}
    assert clean_record(raw) == {
        "Wx": "多雲", "PoP": "20%", "MinT": "21", "MaxT": "28", "CI": "舒適"
    }


def test_missing_values_become_none_not_zero():
    """缺值若被當成 0%，地圖會把「沒資料」畫成「不會下雨」。"""
    cleaned = clean_record({"Wx": "", "PoP": "-", "MinT": None})
    assert cleaned["PoP"] is None
    assert cleaned["MinT"] is None
    assert cleaned["MaxT"] is None
    assert cleaned["Wx"] is None


@pytest.mark.parametrize("pop", ["-1", "101", "abc"])
def test_out_of_range_pop_is_none(pop):
    assert clean_record({"PoP": pop})["PoP"] is None


def test_clean_forecast_end_to_end(sample_response):
    parsed, _ = parse_forecast(sample_response)
    cleaned = clean_forecast(parsed)
    assert len(cleaned) == 22
    assert not any("臺" in name for name in cleaned)
    assert {"台中市", "金門縣", "連江縣", "澎湖縣"} <= set(cleaned)
    assert all(v["PoP"] is None or v["PoP"].endswith("%") for v in cleaned.values())
