# nano piagent

一个手搓版 nano Claude Code / nano pi agent 原型。目标是先做一个能在本地终端里对话、读写文件、跑命令、搜索代码的小 agent，再逐步补上工具调用循环、权限控制、上下文压缩和任务记忆。

## 当前写到哪里了

现在仓库处在早期原型阶段：

- `core.py`：LangChain `create_agent` 的最小 demo，接了一个假的 `get_weather` 工具，用来验证 DeepSeek/LangChain agent 调用链。
- `mini_piagent/llm.py`：手写 LLM 对话循环雏形，已经有 DeepSeek OpenAI-compatible client、`.env` 读取、session message 维护。
- `mini_piagent/session.py`：最小 message history helper，支持 system/user/assistant 三类消息追加。
- `mini_piagent/tools/`：已经预留 `bash`、`read_file`、`write_file`、`grep` 四类工具文件，但目前还是空壳。
- `mini_piagent/main.py`、`mini_piagent/agent.py`：目前基本是空文件，后续适合分别放 CLI 入口和 agent 主循环。

当前还没有真正跑通 nano Claude Code 形态的工具调用循环。`mini_piagent/llm.py` 里已经请求了模型响应，但响应打印和写回历史还没接进 `while` 循环，`chat_once()` 也还没有完成封装。

## 项目结构

```text
.
├── core.py
├── mini_piagent
│   ├── agent.py
│   ├── llm.py
│   ├── main.py
│   ├── session.py
│   └── tools
│       ├── bash.py
│       ├── grep.py
│       ├── read_file.py
│       └── write_file.py
└── requirements.txt
```

## 环境

依赖见 `requirements.txt`：

```text
langchain
langchain-deepseek
langchain-openai
python-dotenv
```

本地需要提供 DeepSeek API key：

```bash
DEEPSEEK_API_KEY=your_key_here
```

## 运行

当前可优先跑 LangChain demo：

```bash
python core.py
```

手写版本还需要补完入口和工具循环。预计后续目标命令：

```bash
python -m mini_piagent.main
```

## 下一步

建议按这个顺序继续：

1. 把 `mini_piagent/llm.py` 里的对话逻辑整理成 `chat_once(client, messages, user_input)`。
2. 在 `mini_piagent/main.py` 放 CLI 入口，只负责读取用户输入和调用 agent。
3. 在 `mini_piagent/agent.py` 实现主循环：模型输出、解析工具调用、执行工具、把结果喂回模型。
4. 实现四个基础工具：`read_file`、`write_file`、`grep`、`bash`。
5. 加最小权限策略：限制工作目录、写文件前确认、危险 shell 命令拦截。
6. 加上下文管理：保留短期 message history，长会话时做摘要压缩。

## 待确认

- 模型先固定 DeepSeek，还是保留 OpenAI-compatible provider 抽象？
- 工具调用格式用模型原生 function calling，还是先用文本协议手写解析？
- `bash` 是否默认可执行，还是每次命令都需要确认？
- 项目名字最终叫 `nano piagent`、`mini_piagent`，还是另起一个 CLI 名字？
