import json

import pytest

from weathervision.exporter import _inline_json, build_payload, build_standalone, write_json_atomic


def test_payload_has_meta_and_data():
    payload = build_payload({"台中市": {"PoP": "20%"}}, {"startTime": "a", "endTime": "b"})
    assert payload["data"] == {"台中市": {"PoP": "20%"}}
    assert payload["meta"]["dataset"] == "F-C0032-001"
    assert payload["meta"]["startTime"] == "a"


def test_write_json_atomic_keeps_chinese_readable(tmp_path):
    out = write_json_atomic({"台中市": {"Wx": "多雲"}}, tmp_path / "w.json")
    text = out.read_text(encoding="utf-8")
    assert "台中市" in text  # ensure_ascii=False
    assert json.loads(text) == {"台中市": {"Wx": "多雲"}}
    assert not list(tmp_path.glob(".tmp-*"))  # 暫存檔已清除


def test_failed_write_keeps_previous_file(tmp_path):
    target = tmp_path / "w.json"
    target.write_text('{"old": true}', encoding="utf-8")
    with pytest.raises(TypeError):
        write_json_atomic({"bad": object()}, target)  # 無法序列化
    assert json.loads(target.read_text(encoding="utf-8")) == {"old": True}


def test_inline_json_escapes_script_close():
    assert "</script>" not in _inline_json({"x": "</script>"})


def test_build_standalone_inlines_assets(tmp_path):
    web = tmp_path / "web"
    (web / "css").mkdir(parents=True)
    (web / "js").mkdir()
    (web / "css" / "style.css").write_text("body{}", encoding="utf-8")
    (web / "js" / "main.js").write_text("console.log(1)", encoding="utf-8")
    (web / "index.html").write_text(
        '<link rel="stylesheet" href="css/style.css">\n'
        "<!-- standalone-data -->\n"
        '<script src="https://cdn.example/d3.js"></script>\n'
        '<script src="js/main.js"></script>',
        encoding="utf-8",
    )
    out = build_standalone({"data": {}}, {"objects": {}}, tmp_path / "out.html", web)
    html = out.read_text(encoding="utf-8")
    assert "<style>\nbody{}</style>" in html
    assert "console.log(1)" in html
    assert 'src="js/main.js"' not in html
    assert 'src="https://cdn.example/d3.js"' in html  # CDN 保持外部載入
    assert "window.__WV_WEATHER__" in html
