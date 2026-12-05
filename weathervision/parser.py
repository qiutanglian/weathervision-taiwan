"""解析層：走訪 success → records → location → weatherElement。"""

from __future__ import annotations

from typing import Any

from .config import TARGET_ELEMENTS


class ParseError(ValueError):
    """API 回應結構不符預期時拋出。"""


def parse_forecast(
    payload: dict[str, Any], time_index: int = 0
) -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    """把 CWA 巢狀 JSON 轉成 {原始縣市名: {要素: 值}}。

    F-C0032-001 每個要素有 3 個 12 小時時段，time_index 選擇要取哪一段（0 = 最近）。

    回傳 (縣市資料, 時段資訊)；時段資訊包含 startTime / endTime。
    """
    if str(payload.get("success")).lower() != "true":
        raise ParseError("API 回傳 success 不為 true")

    try:
        locations = payload["records"]["location"]
    except (KeyError, TypeError) as exc:
        raise ParseError("找不到 records.location") from exc

    result: dict[str, dict[str, str]] = {}
    period: dict[str, str] = {}

    for loc in locations:
        name = loc.get("locationName")
        if not name:
            continue
        values: dict[str, str] = {}
        for element in loc.get("weatherElement", []):
            code = element.get("elementName")
            if code not in TARGET_ELEMENTS:
                continue
            slots = element.get("time", [])
            if time_index >= len(slots):
                continue
            slot = slots[time_index]
            values[code] = slot.get("parameter", {}).get("parameterName", "")
            if not period and "startTime" in slot:
                period = {"startTime": slot["startTime"], "endTime": slot.get("endTime", "")}
        result[name] = values

    if not result:
        raise ParseError("location 為空，沒有任何縣市資料")
    return result, period
