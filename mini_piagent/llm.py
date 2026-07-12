import os
from openai import OpenAI
from dotenv import load_dotenv
from mini_piagent.agent.messages import to_openai_messages
load_dotenv()
###只负责接收llm消息

#llm设置
DEFAULT_MODEL = "deepseek-v4-pro"
DEFAULT_REASONING_EFFORT = "high"
DEFAULT_EXTRA_BODY = {"thinking": {"type": "enabled"}}

#apikey 网址来源
def create_client():
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    
    if not api_key:
        raise ValueError("你未填写apikey  0.0")
    return OpenAI(
        api_key = api_key,
        base_url="https://api.deepseek.com",
)



# 返回这一论的答案
def chat_once(client, messages):
    messages = to_openai_messages(messages)
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages = messages,
        stream=False,
        reasoning_effort=DEFAULT_REASONING_EFFORT,
        extra_body=DEFAULT_EXTRA_BODY,
    )
    answer = response.choices[0].message.content
    
    return answer
