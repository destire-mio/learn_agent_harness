import pytest

from mini_piagent.agent.messages import (
    assistant_message,
    system_message,
    to_openai_messages,
    tool_result_message,
    user_message,
)


def test_to_openai_messages_converts_basic_chat_messages():
    internal_messages = [
        system_message("system prompt"),
        user_message("你好"),
        assistant_message("你好，我是助手"),
    ]

    assert to_openai_messages(internal_messages) == [
        {"role": "system", "content": "system prompt"},
        {"role": "user", "content": "你好"},
        {"role": "assistant", "content": "你好，我是助手"},
    ]


def test_to_openai_messages_rejects_tool_result_until_tool_call_ids_exist():
    internal_messages = [
        tool_result_message("read_file", "file content"),
    ]

    with pytest.raises(ValueError):
        to_openai_messages(internal_messages)
