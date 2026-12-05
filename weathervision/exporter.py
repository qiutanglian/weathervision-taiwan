"""輸出層：寫出 weather_data.json，或打包成單一 HTML。"""

from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from . import config

TAIPEI = timezone(timedelta(hours=8))


def build_payload(
    data: dict[str, dict[str, Any]], period: dict[str, str], dataset_id: str = config.DATASET_ID
) -> dict[str, Any]:
    """組合輸出結構：meta 記錄資料來源與預報時段，data 為 {縣市: 要素}。"""
    return {
        "meta": {
            "source": "中央氣象署 Open Data",
            "dataset": dataset_id,
            "startTime": period.get("startTime", ""),
            "endTime": period.get("endTime", ""),
            "generatedAt": datetime.now(TAIPEI).isoformat(timespec="seconds"),
        },
        "data": data,
    }


def write_json_atomic(obj: Any, path: Path) -> Path:
    """先寫暫存檔再取代，寫入中途失敗也不會留下壞掉的 JSON（舊檔仍保留）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return path


def _inline_json(obj: Any) -> str:
    """嵌入 <script> 的 JSON：跳脫 </ 避免提早結束 script 標籤。"""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def build_standalone(
    payload: dict[str, Any],
    topo: dict[str, Any],
    out_path: Path = config.STANDALONE_HTML,
    web_dir: Path = config.WEB_DIR,
) -> Path:
    """把 index.html 的外部 CSS / JS 與兩份資料全部內嵌，產生單一 HTML。

    產物可直接雙擊開啟、寄送，或在 Colab / Jupyter 用 IPython.display.HTML 顯示。
    D3 與 topojson-client 仍由 CDN 載入。
    """
    html = (web_dir / "index.html").read_text(encoding="utf-8")

    def inline_css(m: re.Match[str]) -> str:
        css = (web_dir / m.group(1)).read_text(encoding="utf-8")
        return f"<style>\n{css}</style>"

    def inline_js(m: re.Match[str]) -> str:
        js = (web_dir / m.group(1)).read_text(encoding="utf-8")
        js = js.replace("</script", "<\\/script")  # f-string 內不能有反斜線（Python < 3.12）
        return f"<script>\n{js}</script>"

    html = re.sub(r'<link rel="stylesheet" href="(css/[^"]+)"\s*/?>', inline_css, html)
    html = re.sub(r'<script src="(js/[^"]+)"></script>', inline_js, html)

    data_tag = (
        "<script>\n"
        f"window.__WV_WEATHER__ = {_inline_json(payload)};\n"
        f"window.__WV_TOPO__ = {_inline_json(topo)};\n"
        "</script>\n"
    )
    marker = "<!-- standalone-data -->"
    if marker not in html:
        raise ValueError(f"index.html 缺少 {marker} 標記，無法內嵌資料")
    html = html.replace(marker, data_tag)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    return out_path
