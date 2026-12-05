"""授權碼設定：.env 寫入與命令列 --set-key。"""

import pytest

from weathervision import __main__ as cli
from weathervision import config

VALID = "CWA-12345678-ABCD-EFGH-IJKL-1234567890AB"


@pytest.fixture
def env_file(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    monkeypatch.setattr(config, "ENV_FILE", path)
    monkeypatch.delenv("CWA_API_KEY", raising=False)
    return path


def test_save_key_keeps_other_settings(env_file):
    env_file.write_text("OTHER=1\nCWA_API_KEY=old\n", encoding="utf-8")
    config.save_api_key(VALID)
    lines = env_file.read_text(encoding="utf-8").splitlines()
    assert lines == ["OTHER=1", f"CWA_API_KEY={VALID}"]
    assert config.get_api_key() == VALID


@pytest.mark.parametrize("key, ok", [(VALID, True), ("cwa-abcdefgh-1234-5678", True), ("abc", False), ("CWA- 123", False)])
def test_key_format_check(key, ok):
    assert config.looks_like_api_key(key) is ok


def test_set_key_argument_writes_env(env_file):
    assert cli.main(["--set-key", VALID]) == 0
    assert VALID in env_file.read_text(encoding="utf-8")


def test_set_key_rejects_bad_format(env_file):
    assert cli.main(["--set-key", "hello"]) == 1
    assert not env_file.exists()


def test_missing_key_without_terminal_reports_error(env_file, monkeypatch, capsys):
    monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: False)
    assert cli.main([]) == 1
    assert "--set-key" in capsys.readouterr().err


def test_missing_key_prompts_and_saves(env_file, monkeypatch):
    monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda prompt="": f'"{VALID}"')  # 貼上時多了引號也能處理
    monkeypatch.setattr(cli, "fetch_forecast", lambda key: {"success": "false"})
    cli.main([])  # 之後會因假資料解析失敗，但金鑰應已存檔
    assert VALID in env_file.read_text(encoding="utf-8")
