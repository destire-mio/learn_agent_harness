from mini_piagent.session import (
    add_assistant_message,
    add_user_message,
    create_session,
)


def test_create_session_starts_with_system_message():
    messages = create_session("你是一个个人助手")

    assert messages == [
        {"type": "system", "content": "你是一个个人助手"},
    ]


def test_add_user_message_appends_user_message():
    messages = create_session("system prompt")

    add_user_message(messages, "你好")

    assert messages == [
        {"type": "system", "content": "system prompt"},
        {"type": "user", "content": "你好"},
    ]


def test_add_assistant_message_appends_assistant_message():
    messages = create_session("system prompt")

    add_assistant_message(messages, "你好，我是助手")

    assert messages == [
        {"type": "system", "content": "system prompt"},
        {"type": "assistant", "content": "你好，我是助手"},
    ]


def test_messages_keep_conversation_order():
    messages = create_session("system prompt")

    add_user_message(messages, "你好")
    add_assistant_message(messages, "你好，我是助手")

    assert messages == [
        {"type": "system", "content": "system prompt"},
        {"type": "user", "content": "你好"},
        {"type": "assistant", "content": "你好，我是助手"},
    ]
