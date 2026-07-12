

#消息区分
def parse_tool_call(answer):
    if "<tool>" not in answer:
        return {"type": "text", "content": answer}
    start = answer.find("<tool>") + len("<tool>")
    end = answer.find("</tool>")
    content = answer[start:end].strip()
    return {
        "type": "tool_call",
        "content":content   
        }