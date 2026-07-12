#格式转换
def to_openai_messages(internal_messages):
    openai_messages = []

    for message in internal_messages:
        message_type = message["type"]

        if message_type == "tool_result":
            raise ValueError("tool_result 暂时不能转换成 OpenAI message")

        openai_messages.append({
            "role": message_type,
            "content": message["content"],
        })

    return openai_messages
    

    
#系统提示词
def system_message(content):
    return {
        "type": "system",
        "content": content,
    }

#用户发言
def user_message(content):
    return {
        "type": "user",
        "content": content,
    }

#llm输出
def assistant_message(content):
    return {
        "type": "assistant",
        "content": content,
    }

#用工具
def tool_result_message(tool_name, content):
    return {
        "type": "tool_result",
        "tool_name": tool_name,
        "content": content,
    }