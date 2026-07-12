from mini_piagent.tools.base import ToolCall, ToolResult, ToolSpec


def test_tool_spec_describes_a_tool():
    spec = ToolSpec(
        name="read_file",
        description="Read a file from the workspace",
        parameters={
            "type": "object",
            "properties": {
                "path": {"type": "string"},
            },
            "required": ["path"],
        },
    )

    assert spec.name == "read_file"
    assert spec.description == "Read a file from the workspace"
    assert spec.parameters["required"] == ["path"]


def test_tool_call_records_requested_tool_and_arguments():
    call = ToolCall(
        name="read_file",
        arguments={"path": "README.md"},
    )

    assert call.name == "read_file"
    assert call.arguments == {"path": "README.md"}


def test_tool_result_can_represent_success():
    result = ToolResult.success(
        tool_name="read_file",
        content="file content",
    )

    assert result.tool_name == "read_file"
    assert result.ok is True
    assert result.content == "file content"
    assert result.error is None


def test_tool_result_can_represent_error():
    result = ToolResult.error(
        tool_name="read_file",
        error="file not found",
    )

    assert result.tool_name == "read_file"
    assert result.ok is False
    assert result.content == ""
    assert result.error == "file not found"


def test_tool_call_has_auto_generated_id():
    """ToolCall 必须有一个唯一 id，用于和 ToolResult 对应。"""
    call = ToolCall(name="read_file", arguments={"path": "README.md"})

    assert hasattr(call, "id")
    assert isinstance(call.id, str)
    assert len(call.id) > 0


def test_tool_call_accepts_custom_id():
    """模型返回的 tool call id 必须能被保留。"""
    call = ToolCall(
        name="read_file",
        arguments={"path": "README.md"},
        id="call-123",
    )

    assert call.id == "call-123"


def test_tool_call_auto_generated_ids_are_unique():
    """默认生成的 id 不能重复，否则多工具结果会乱套。"""
    call_a = ToolCall(name="read_file", arguments={})
    call_b = ToolCall(name="grep", arguments={})

    assert call_a.id != call_b.id


def test_tool_spec_exports_openai_function_schema():
    """工具 schema 要能导出成 OpenAI function calling 格式。"""
    spec = ToolSpec(
        name="read_file",
        description="Read a file from the workspace",
        parameters={
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    )

    schema = spec.to_schema()

    assert schema["type"] == "function"
    assert schema["function"]["name"] == "read_file"
    assert schema["function"]["description"] == "Read a file from the workspace"
    assert schema["function"]["parameters"]["required"] == ["path"]


def test_tool_result_success_carries_tool_call_id():
    """ToolResult 要能和触发它的 ToolCall 对应。"""
    result = ToolResult.success(
        tool_name="read_file",
        content="file content",
        tool_call_id="call-123",
    )

    assert result.tool_call_id == "call-123"


def test_tool_result_success_carries_details():
    """details 用来放结构化元数据，比如 offset、limit、exit_code。"""
    result = ToolResult.success(
        tool_name="read_file",
        content="file content",
        details={"offset": 1, "limit": 50},
    )

    assert result.details == {"offset": 1, "limit": 50}


def test_tool_result_error_has_is_error_flag():
    """is_error 明确标记这是错误结果，方便 event 和 renderer 区分。"""
    result = ToolResult.error(
        tool_name="read_file",
        error="file not found",
    )

    assert result.is_error is True


def test_tool_result_can_signal_terminate():
    """terminate 用于特殊工具（如 exit）让 agent 停止循环。"""
    result = ToolResult.success(
        tool_name="exit",
        content="goodbye",
        terminate=True,
    )

    assert result.terminate is True
