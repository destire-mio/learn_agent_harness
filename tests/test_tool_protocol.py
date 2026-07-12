from mini_piagent.agent.tool_protocol import parse_tool_call
from mini_piagent.tools.registry import ToolRegistry


def test_plain_text_is_classified_as_text():
    assert parse_tool_call("你好") == {
        "type": "text",
        "content": "你好",
    }


def test_valid_tool_block_is_parsed_into_structured_data():
    answer = '<tool>{"tool":"read_file","args":{"path":"README.md"}}</tool>'

    result = parse_tool_call(answer)

    assert result["type"] == "tool_call"
    assert result["tool_call"].name == "read_file"
    assert result["tool_call"].arguments == {"path": "README.md"}
    assert isinstance(result["tool_call"].id, str)
    assert result["tool_call"].id


def test_tool_call_preserves_model_supplied_id():
    answer = '<tool>{"tool":"read_file","args":{},"id":"call-123"}</tool>'

    result = parse_tool_call(answer)

    assert result["tool_call"].id == "call-123"


def test_unknown_tool_returns_protocol_error():
    registry = ToolRegistry()
    answer = '<tool>{"tool":"missing_tool","args":{}}</tool>'

    assert parse_tool_call(answer, registry=registry) == {
        "type": "protocol_error",
        "content": "未知工具: missing_tool",
    }


def test_multiple_tool_blocks_return_protocol_error():
    answer = (
        '<tool>{"tool":"read_file","args":{"path":"README.md"}}</tool>'
        '<tool>{"tool":"grep","args":{"pattern":"TODO"}}</tool>'
    )

    assert parse_tool_call(answer) == {
        "type": "protocol_error",
        "content": "暂不支持多个工具调用",
    }


def test_missing_closing_tag_returns_protocol_error():
    answer = '<tool>{"tool":"read_file","args":{}}'

    assert parse_tool_call(answer) == {
        "type": "protocol_error",
        "content": "缺少 </tool>",
    }


def test_invalid_json_returns_protocol_error():
    answer = "<tool>{tool:read_file}</tool>"

    assert parse_tool_call(answer) == {
        "type": "protocol_error",
        "content": "工具 JSON 格式错误",
    }


def test_non_object_json_returns_protocol_error():
    assert parse_tool_call("<tool>[]</tool>") == {
        "type": "protocol_error",
        "content": "工具信息必须是 JSON 对象",
    }


def test_missing_tool_field_returns_protocol_error():
    assert parse_tool_call('<tool>{"args":{}}</tool>') == {
        "type": "protocol_error",
        "content": "缺少 tool 字段",
    }


def test_missing_args_field_returns_protocol_error():
    assert parse_tool_call('<tool>{"tool":"read_file"}</tool>') == {
        "type": "protocol_error",
        "content": "缺少 args 字段",
    }


def test_non_object_args_returns_protocol_error():
    answer = '<tool>{"tool":"read_file","args":"README.md"}</tool>'

    assert parse_tool_call(answer) == {
        "type": "protocol_error",
        "content": "args 必须是 JSON 对象",
    }
