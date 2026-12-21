import pytest

from market_data_mcp.settings import api_key


def test_key_is_read_and_never_shown(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "not-a-real-key")
    key = api_key()
    assert key.reveal() == "not-a-real-key"
    assert "not-a-real-key" not in f"{key} {key!r}"


def test_env_file_is_used(monkeypatch, tmp_path):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text("LLM_API_KEY='from-file'\n")
    assert api_key(env_file=str(env)).reveal() == "from-file"


def test_missing_key_fails_clearly(monkeypatch, tmp_path):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="LLM_API_KEY is not set"):
        api_key(env_file=str(tmp_path / "none"))
