import pytest

from mini_piagent.tools.base import ToolSpec
from mini_piagent.tools.registry import ToolRegistry


def make_read_file_spec():
    return ToolSpec(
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


def test_registry_returns_registered_tool_by_name():
    registry = ToolRegistry()
    spec = make_read_file_spec()

    registry.register(spec)

    assert registry.get("read_file") is spec


def test_registry_returns_none_for_unknown_tool():
    registry = ToolRegistry()

    assert registry.get("missing") is None


def test_registry_rejects_duplicate_tool_name():
    """重复注册同名工具应该报错，避免工具被意外覆盖。"""
    registry = ToolRegistry()
    spec = make_read_file_spec()

    registry.register(spec)

    with pytest.raises(ValueError):
        registry.register(spec)


def test_registry_lists_registered_names():
    """registry 要能列出所有已注册工具名，供 system prompt 和 slash command 使用。"""
    registry = ToolRegistry()
    registry.register(make_read_file_spec())
    registry.register(
        ToolSpec(
            name="grep",
            description="Search files",
            parameters={"type": "object", "properties": {}},
        )
    )

    assert sorted(registry.list_tools()) == ["grep", "read_file"]


def test_registry_exports_tool_schemas():
    """registry 要能批量导出工具 schema，供 prompt 或 native tool calling 使用。"""
    registry = ToolRegistry()
    registry.register(make_read_file_spec())

    schemas = registry.export_specs()

    assert len(schemas) == 1
    assert schemas[0]["function"]["name"] == "read_file"


def test_empty_registry_exports_empty_specs():
    registry = ToolRegistry()

    assert registry.list_tools() == []
    assert registry.export_specs() == []
