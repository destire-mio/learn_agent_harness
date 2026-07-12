import pytest

from mini_piagent.llm import create_client


def test_create_client_requires_deepseek_api_key(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    with pytest.raises(ValueError):
        create_client()
