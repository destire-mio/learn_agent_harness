from mini_piagent.agent.messages import (
    assistant_message,
    system_message,
    tool_result_message,
    user_message,
)


def test_system_message_creates_internal_system_record():
    assert system_message("system prompt") == {
        "type": "system",
        "content": "system prompt",
    }


def test_user_message_creates_internal_user_record():
    assert user_message("你好") == {
        "type": "user",
        "content": "你好",
    }


def test_assistant_message_creates_internal_assistant_record():
    assert assistant_message("你好，我是助手") == {
        "type": "assistant",
        "content": "你好，我是助手",
    }


def test_tool_result_message_creates_internal_tool_result_record():
    assert tool_result_message("read_file", "file content") == {
        "type": "tool_result",
        "tool_name": "read_file",
        "content": "file content",
    }
