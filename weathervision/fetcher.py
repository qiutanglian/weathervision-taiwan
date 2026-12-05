"""擷取層：呼叫 CWA Open Data API。"""

from __future__ import annotations

import time
from typing import Any

import requests

from . import config


class FetchError(RuntimeError):
    """API 請求失敗（重試後仍失敗，或請求本身被拒絕）時拋出。"""


def fetch_forecast(
    api_key: str,
    dataset_id: str = config.DATASET_ID,
    *,
    timeout: float = config.REQUEST_TIMEOUT,
    retries: int = config.MAX_RETRIES,
    session: requests.Session | None = None,
) -> dict[str, Any]:
    """取得指定資料集的 JSON。

    - 授權碼以 params 傳遞，錯誤訊息只寫狀態碼，不含網址，避免洩漏金鑰。
    - 連線錯誤、逾時與 5xx 以指數退避重試；4xx（如授權碼錯誤）重試無意義，直接失敗。
    """
    http = session or requests.Session()
    url = f"{config.API_BASE}/{dataset_id}"
    last_error = "未知錯誤"

    for attempt in range(1, retries + 1):
        try:
            resp = http.get(
                url,
                params={"Authorization": api_key, "format": "JSON"},
                timeout=timeout,
            )
        except requests.Timeout:
            last_error = f"逾時（>{timeout}s）"
        except requests.ConnectionError as exc:
            last_error = f"連線失敗：{type(exc).__name__}"
        else:
            if 400 <= resp.status_code < 500:
                raise FetchError(
                    f"請求被拒絕 HTTP {resp.status_code}，請確認授權碼與資料集代碼"
                )
            if resp.status_code >= 500:
                last_error = f"伺服器錯誤 HTTP {resp.status_code}"
            else:
                try:
                    return resp.json()
                except ValueError as exc:
                    raise FetchError("API 回應不是合法的 JSON") from exc

        if attempt < retries:
            time.sleep(2 ** (attempt - 1))  # 1s, 2s, 4s ...

    raise FetchError(f"重試 {retries} 次後仍失敗：{last_error}")
