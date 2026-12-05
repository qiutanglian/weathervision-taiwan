import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_response() -> dict:
    """結構與 F-C0032-001 相同的 API 回應樣本（22 縣市、3 個時段，數值為測試用）。"""
    return json.loads((FIXTURES / "sample_response.json").read_text(encoding="utf-8"))
