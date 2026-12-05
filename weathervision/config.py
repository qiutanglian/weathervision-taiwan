"""設定：API 端點、資料集代碼、輸出路徑與金鑰讀取。"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE)

API_BASE = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
DATASET_ID = "F-C0032-001"  # 一般天氣預報－今明 36 小時天氣預報

TARGET_ELEMENTS: tuple[str, ...] = ("Wx", "PoP", "MinT", "MaxT", "CI")

WEB_DIR = PROJECT_ROOT / "web"
DATA_DIR = WEB_DIR / "data"
WEATHER_JSON = DATA_DIR / "weather_data.json"
TOPO_JSON = DATA_DIR / "taiwan-country.topo.json"
DIST_DIR = PROJECT_ROOT / "dist"
STANDALONE_HTML = DIST_DIR / "weathervision.html"

REQUEST_TIMEOUT = 10  # 秒
MAX_RETRIES = 3


class ConfigError(RuntimeError):
    """設定缺漏時拋出。"""


def get_api_key() -> str:
    """從環境變數（或 .env）讀取 CWA 授權碼；不存在時給出明確的設定提示。"""
    key = os.getenv("CWA_API_KEY", "").strip()
    if not key:
        raise ConfigError(
            "找不到 CWA_API_KEY。請執行 python -m weathervision --set-key 設定授權碼，"
            "或手動編輯專案資料夾裡的 .env 檔。"
        )
    return key


def looks_like_api_key(key: str) -> bool:
    """粗略檢查格式：CWA 授權碼形如 CWA-XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX。"""
    return key.upper().startswith("CWA-") and len(key) >= 20 and " " not in key


def save_api_key(key: str, env_file: Path | None = None) -> Path:
    """把授權碼寫進 .env（保留檔案中其他設定），並立即套用到目前的程式。"""
    env_file = env_file or ENV_FILE
    key = key.strip()
    lines = []
    if env_file.exists():
        lines = [
            line for line in env_file.read_text(encoding="utf-8").splitlines()
            if not line.strip().startswith("CWA_API_KEY=")
        ]
    lines.append(f"CWA_API_KEY={key}")
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ["CWA_API_KEY"] = key
    return env_file
