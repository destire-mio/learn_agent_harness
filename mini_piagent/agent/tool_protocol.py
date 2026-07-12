import json
from mini_piagent.tools.base import ToolCall
#消息区分
def parse_tool_call(answer,registry=None):
    
    
    #正常回答
    if "<tool>" not in answer:
        return {"type": "text", "content": answer}
    start = answer.find("<tool>") + len("<tool>")
    end = answer.find("</tool>")
    #多个工具并行（这一版本不支持
    if answer.count("<tool>") > 1:
        return {
        "type": "protocol_error",
        "content": "暂不支持多个工具调用",
    }
    #返回工具格式出错
    if end == -1:
        return {
        "type": "protocol_error",
        "content": "缺少 </tool>",
    }

    content = answer[start:end].strip()
    #调用工具格式出错
    try:
        data = json.loads(content)
    
    except json.JSONDecodeError:
        return {
        "type": "protocol_error",
        "content": "工具 JSON 格式错误",
    }
    
    #检查返回是否是字典
    if not isinstance(data, dict):
        return {
        "type": "protocol_error",
        "content": "工具信息必须是 JSON 对象",
    }
    
    #检查有没有tool字段
    if "tool" not in data:
        return {
        "type": "protocol_error",
        "content": "缺少 tool 字段",
    }
    if "args" not in data:
        return {
        "type": "protocol_error",
        "content": "缺少 args 字段",
    }
    if not isinstance(data["args"], dict):
        return {
        "type": "protocol_error",
        "content": "args 必须是 JSON 对象",
    }
    tool_call = ToolCall(
    name=data["tool"],
    arguments=data["args"],
    id=data.get("id"),
    )
    #检查工具是否存在
    if registry is not None and registry.get(data["tool"]) is None:
        return {
        "type": "protocol_error",
        "content": f"未知工具: {data['tool']}",
    }
    return {
        "type": "tool_call",
        "tool_call":tool_call
        }