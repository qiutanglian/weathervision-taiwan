"""命令列進入點：python -m weathervision"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import config
from .cleaner import clean_forecast
from .exporter import build_payload, build_standalone, write_json_atomic
from .fetcher import FetchError, fetch_forecast
from .parser import ParseError, parse_forecast


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="weathervision",
        description="抓取中央氣象署 36 小時天氣預報，輸出台灣互動地圖所需資料。",
    )
    p.add_argument(
        "--time-index", type=int, choices=(0, 1, 2), default=0,
        help="使用第幾個 12 小時時段（0 = 最近，預設 0）",
    )
    p.add_argument(
        "--from-file", type=Path, metavar="JSON",
        help="改讀本機的 API 回應檔（離線開發或測試用），不呼叫 API",
    )
    p.add_argument(
        "--standalone", action="store_true",
        help=f"另外輸出單一 HTML 到 {config.STANDALONE_HTML.relative_to(config.PROJECT_ROOT)}",
    )
    p.add_argument(
        "--set-key", nargs="?", const="", metavar="KEY",
        help="設定或更換 CWA 授權碼並存到 .env（不帶值時會提示輸入）",
    )
    return p


def prompt_and_save_key() -> str | None:
    """互動式輸入授權碼並存檔；非互動環境（如排程）或使用者取消時回傳 None。"""
    if not sys.stdin.isatty():
        return None
    print("請貼上中央氣象署授權碼（https://opendata.cwa.gov.tw/ → 會員資訊）")
    print("格式：CWA-XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX，直接按 Enter 取消")
    for _ in range(3):
        try:
            key = input("授權碼> ").strip().strip('"').strip("'")
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if not key:
            return None
        if config.looks_like_api_key(key):
            path = config.save_api_key(key)
            print(f"[config] 已存到 {path}（此檔已列入 .gitignore，不會上傳到 GitHub）")
            return key
        print("格式看起來不對，應該以 CWA- 開頭，請再試一次。")
    return None


def resolve_api_key() -> str:
    try:
        return config.get_api_key()
    except config.ConfigError:
        print("[config] 尚未設定授權碼。")
        key = prompt_and_save_key()
        if key:
            return key
        raise


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    if args.set_key is not None:
        if args.set_key:
            if not config.looks_like_api_key(args.set_key):
                print("[error]  授權碼格式不對，應該以 CWA- 開頭", file=sys.stderr)
                return 1
            print(f"[config] 已存到 {config.save_api_key(args.set_key)}")
            return 0
        return 0 if prompt_and_save_key() else 1

    try:
        if args.from_file:
            raw = json.loads(args.from_file.read_text(encoding="utf-8"))
            print(f"[fetch]  讀取本機檔案 {args.from_file}")
        else:
            raw = fetch_forecast(resolve_api_key())
            print(f"[fetch]  {config.DATASET_ID} ... OK")

        parsed, period = parse_forecast(raw, time_index=args.time_index)
        print(f"[parse]  {len(parsed)} 個縣市，要素 {' / '.join(config.TARGET_ELEMENTS)}")

        cleaned = clean_forecast(parsed)
        print("[clean]  縣市名稱正規化（臺 → 台）、單位格式化")

        payload = build_payload(cleaned, period)
        out = write_json_atomic(payload, config.WEATHER_JSON)
        print(f"[export] {out.relative_to(config.PROJECT_ROOT)}")
        if period:
            print(f"         預報時段 {period['startTime']} ~ {period['endTime']}")

        if args.standalone:
            if not config.TOPO_JSON.exists():
                print(f"[error]  找不到地圖檔 {config.TOPO_JSON}", file=sys.stderr)
                return 1
            topo = json.loads(config.TOPO_JSON.read_text(encoding="utf-8"))
            html = build_standalone(payload, topo)
            print(f"[export] {html.relative_to(config.PROJECT_ROOT)}")

    except (config.ConfigError, FetchError, ParseError) as exc:
        # 失敗時不覆寫既有的 weather_data.json，地圖仍顯示上一版資料
        print(f"[error]  {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
