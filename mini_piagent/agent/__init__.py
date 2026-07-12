from mini_piagent.llm import chat_once
from mini_piagent.session import add_user_message, add_assistant_message
import re
###核心路由

#处理输入 返回回复 
def run_once(client,messages,user_question):
    add_user_message(messages, user_question)
    answer = chat_once(client, messages)
    add_assistant_message(messages, answer)
    return answer

###1 文本上下文返回
###2 工具调用
###3 sth wrong
