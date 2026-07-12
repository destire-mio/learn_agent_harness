###保留上下文


def create_session(system_prompt):
    return [
        {"type": "system", "content": system_prompt}
    ]




def add_user_message(messages, content):
    messages.append({"type":"user","content":content})

def add_assistant_message(messages, content):
    messages.append({"type": "assistant", "content": content})