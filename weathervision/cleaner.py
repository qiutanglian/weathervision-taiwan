"""清洗層：縣市名稱正規化、單位格式化、缺值處理。"""

from __future__ import annotations

from .config import TARGET_ELEMENTS


def normalize_county(name: str) -> str:
    """氣象署用「臺」、多數地圖檔用「台」，統一成「台」以利配對。"""
    return name.replace("臺", "台").strip()


def _to_int(value: str | None) -> int | None:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def clean_record(raw: dict[str, str]) -> dict[str, str | None]:
    """單一縣市的要素清洗。

    - PoP：轉成 "20%"；不是 0–100 的整數時設為 None
    - MinT / MaxT：只保留整數字串；無法解析時設為 None
    - Wx / CI：去除空白；空字串設為 None
    缺值一律是 None（輸出成 JSON 的 null），讓前端顯示「無資料」，而不是誤當成 0%。
    """
    out: dict[str, str | None] = {}

    pop = _to_int(raw.get("PoP"))
    out["PoP"] = f"{pop}%" if pop is not None and 0 <= pop <= 100 else None

    for key in ("MinT", "MaxT"):
        t = _to_int(raw.get(key))
        out[key] = str(t) if t is not None else None

    for key in ("Wx", "CI"):
        text = (raw.get(key) or "").strip()
        out[key] = text or None

    return {k: out[k] for k in TARGET_ELEMENTS}


def clean_forecast(parsed: dict[str, dict[str, str]]) -> dict[str, dict[str, str | None]]:
    """套用名稱正規化與欄位清洗，並依縣市名稱排序以利 diff。"""
    cleaned = {normalize_county(name): clean_record(raw) for name, raw in parsed.items()}
    return dict(sorted(cleaned.items()))
