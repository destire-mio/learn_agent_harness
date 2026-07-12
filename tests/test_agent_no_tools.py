from mini_piagent.agent import run_once
from mini_piagent.session import create_session


def test_run_once_appends_user_and_assistant_message(monkeypatch):
    def fake_chat_once(client, messages):
        return "我是假的模型回复"

    monkeypatch.setattr("mini_piagent.agent.chat_once", fake_chat_once)

    messages = create_session("system prompt")
    answer = run_once(client=None, messages=messages, user_question="你好")

    assert answer == "我是假的模型回复"
    assert messages == [
        {"type": "system", "content": "system prompt"},
        {"type": "user", "content": "你好"},
        {"type": "assistant", "content": "我是假的模型回复"},
    ]
