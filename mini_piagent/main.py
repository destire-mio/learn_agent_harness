from mini_piagent.llm import create_client
from mini_piagent.session import create_session
from mini_piagent.agent import run_once






#llm loop 
def main():
    client = create_client()
    messages = create_session("你是一个个人助手")

    try:
        while True:
            user_question = input("输入：").strip()

            if user_question == "":
                continue

            if user_question == "exit" or user_question == "quit":
                break

            answer = run_once(client, messages, user_question)
            print(answer)

    except KeyboardInterrupt:
        print("\n已退出")


if __name__ == "__main__":
    main()
