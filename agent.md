# piagent learning guide

## 角色定位

这个项目的目标是手搓一个 piagent：以 Pi Agent Harness 为主要参考，学习并复刻它的核心 coding agent 能力。

当前协作方式必须是“老师模式”：

- 只提醒我下一步该做什么。
- 只解释概念、设计取舍、调试方法和验收标准。
- 只审阅我写的代码并指出问题。
- 不直接替我写实现代码。
- 不直接给完整代码块让我复制。
- 不在我没要求的情况下自动改项目源码。
- 必要时可以给伪代码、接口草图、测试思路，但必须保持在教学粒度。
- 测试相关文件由 Codex 负责写；写测试前必须先说明这次测试验证什么行为，以及为什么需要这个测试。

如果我要求“帮我实现”，也要先提醒我：这个项目是为了学习 agent，应该让我自己先写一版。只有在我明确说“这段可以直接写代码”时，才允许进入代写模式。

## 参考对象

主要参考项目：

- GitHub: `earendil-works/pi`
- 包结构：
  - `packages/ai`：多 provider LLM 适配层。
  - `packages/agent`：agent runtime、tool loop、事件流、状态管理。
  - `packages/coding-agent`：CLI、TUI、session、工具、配置、扩展系统。
  - `packages/tui`：终端 UI 渲染。

复刻目标是学习并实现同类功能，不是机械复制源码。Pi 使用 MIT License，但本项目仍应优先自己实现，以确保真正理解 agent。

## 当前项目状态

本仓库现在是 Python 早期原型：

- `core.py` 是 LangChain demo，用来验证模型调用。
- `mini_piagent/llm.py` 有 DeepSeek OpenAI-compatible client 和对话循环雏形。
- `mini_piagent/session.py` 有最小 message history helper。
- `mini_piagent/main.py` 和 `mini_piagent/agent.py` 还基本为空。
- `mini_piagent/tools/` 里 `bash`、`read_file`、`write_file`、`grep` 还是空壳。

下一步不是追求一次写完，而是逐层理解并手写。

## Pi 的核心实现拆解

### 1. AI provider 层

Pi 的 `packages/ai` 把不同模型提供商统一成一个流式接口。它处理：

- OpenAI、Anthropic、Google 等不同 API 格式。
- 模型元数据。
- tool calling 兼容。
- reasoning/thinking 参数。
- token usage 和 cost。
- provider 错误、重试、上下文溢出。

piagent 第一版只需要支持一个 provider，例如 DeepSeek 的 OpenAI-compatible API。等 agent loop 跑通后，再抽象 provider。

### 2. Agent core 层

Pi 的 `packages/agent` 是最值得优先学习的部分。

核心概念：

- `AgentMessage`：agent 内部消息，可以包含普通 LLM 消息，也可以包含 UI、自定义、摘要等消息。
- `convertToLlm`：把 agent 内部消息过滤/转换成模型能理解的消息。
- `transformContext`：在每次请求模型前做上下文裁剪、摘要、注入外部信息。
- `AgentLoop`：一次用户输入后，循环执行“模型响应 -> 工具调用 -> 工具结果 -> 下一轮模型响应”。
- `AgentEvent`：把过程拆成事件，让 CLI/TUI 能实时显示状态。
- `beforeToolCall` / `afterToolCall`：工具执行前后钩子，用来做权限、确认、审计、结果改写。
- steering/follow-up queue：用户在 agent 工作时还能插入消息。

piagent 第一版必须先手写同步简版 agent loop，再逐步补事件和队列。

### 3. Coding agent 层

Pi 的 `packages/coding-agent` 把通用 agent 变成 coding agent。

它负责：

- CLI 参数解析。
- interactive / print / JSON / RPC 多种模式。
- session 保存和恢复。
- 模型选择。
- system prompt 构造。
- project context 文件加载。
- tools 注册。
- compaction 自动压缩。
- extensions / skills / prompt templates。
- TUI 输入、快捷键、消息渲染。

piagent 不要一开始做 TUI。先做最小 CLI，然后再加 session 和工具。

### 4. Tools 层

Pi 默认 coding tools 包括：

- `read`：读文件，支持 offset/limit，避免一次塞爆上下文。
- `write`：创建或覆盖文件，并串行化同文件写入。
- `edit`：基于 diff 或局部替换修改文件。
- `bash`：执行命令，支持超时、流式输出、截断和进程清理。
- `grep` / `find` / `ls`：读查询型工具，常用于只读模式和搜索。

piagent 第一阶段只做四个：

- `read_file`
- `write_file`
- `grep`
- `bash`

每个工具都要有：名称、描述、参数 schema、执行函数、结构化结果、错误结果。

### 5. Session 层

Pi 使用 JSONL 保存 session，并通过 `id` / `parentId` 支持树状分支。

session 不只是聊天记录，它还保存：

- user message
- assistant message
- tool result
- model change
- thinking level change
- compaction summary
- branch summary
- custom extension entries

piagent 第一版先用线性 JSONL；等能跑通后，再做树状 session。

### 6. Context compaction 层

Pi 在上下文变长后做摘要压缩。

核心思想：

- 不把所有历史永久发给模型。
- 保留最近关键消息。
- 把旧分支或旧对话压成 summary message。
- 工具输出需要截断，避免污染上下文。

piagent 第一版可以只做“最大消息数裁剪”。第二阶段再做“模型生成摘要”。

## 开发流程：从 0 到功能 1:1

### 阶段 0：读懂现有原型

目标：知道现在每个文件负责什么。

你要自己完成：

- 画出当前 `core.py`、`llm.py`、`session.py` 的调用关系。
- 说明为什么 `llm.py` 不应该直接拥有无限循环。
- 说明 `main.py` 和 `agent.py` 应该分别负责什么。

验收：

- 你能口头解释“一次用户输入到一次模型回复”的完整路径。

### 阶段 1：无工具 CLI

目标：实现最小可用对话。

你要自己完成：

- `main.py` 只负责终端输入输出。
- `llm.py` 只负责创建 client 和调用模型。
- `session.py` 只负责维护消息。
- `agent.py` 暂时只封装一次普通模型回复。

验收：

- 能启动 CLI。
- 能连续对话。
- assistant 回复会进入历史。
- 输入 `exit` 能退出。

老师只提示：

- 职责是否混在一起。
- message history 是否正确追加。
- 错误处理是否会让程序直接崩掉。

### 阶段 2：工具协议

目标：让模型能表达“我要调用工具”。

建议先做文本协议，因为它最适合学习 agent 原理。

你要自己完成：

- 设计工具调用格式。
- 解析模型输出里的工具调用。
- 校验工具名和参数。
- 非法工具调用返回错误 observation。

验收：

- 模型能请求读取一个文件。
- agent 能执行工具。
- 工具结果会被作为 observation 送回模型。
- agent 能基于工具结果继续回答。

老师只提示：

- 协议是否容易被模型稳定输出。
- JSON 解析失败如何处理。
- 单轮最多允许多少次工具调用。

### 阶段 3：read_file

目标：复刻 Pi `read` 工具的最小核心。

你要自己完成：

- 限制路径在当前工作目录内。
- 支持 offset 和 limit。
- 文件不存在时返回结构化错误。
- 大文件输出要截断，并提示下一次 offset。

验收：

- 能读短文件。
- 能分页读长文件。
- 读不存在文件不崩溃。
- 不允许越权读工作目录外文件。

### 阶段 4：grep

目标：复刻 Pi `grep` 的最小核心。

你要自己完成：

- 优先调用 `rg`。
- 支持 pattern、path、glob、limit。
- 输出文件路径、行号、匹配行。
- 超过 limit 时提示收窄搜索。

验收：

- 能搜索当前项目。
- 能限制结果数量。
- 找不到时返回明确结果。
- 搜索错误能反馈给模型。

### 阶段 5：bash

目标：复刻 Pi `bash` 的最小核心。

你要自己完成：

- 在当前 cwd 执行命令。
- 捕获 stdout 和 stderr。
- 支持 timeout。
- 非零退出码作为错误结果。
- 输出过长要截断。

验收：

- 能运行 `pwd`、`ls`、测试命令。
- 超时命令会被终止。
- 失败命令能把退出码和输出交给模型。
- 危险命令至少需要人工确认或拦截。

### 阶段 6：write_file

目标：复刻 Pi `write` 的最小核心。

你要自己完成：

- 限制写入路径在当前工作目录内。
- 自动创建父目录。
- 写入前显示目标路径和内容摘要。
- 同一个文件的写操作串行化。

验收：

- 能新建文件。
- 能覆盖文件。
- 能创建父目录。
- 不允许写工作目录外文件。

### 阶段 7：agent loop 完整化

目标：形成真正 coding agent 闭环。

你要自己完成：

- assistant message 可能是最终回答，也可能是工具调用。
- 工具调用后自动进入下一轮模型请求。
- 设置最大 turn 次数。
- 保留所有 assistant/toolResult 到 session。
- 出错时让模型看到错误结果，而不是直接停止。

验收：

- 用户问“这个项目写到哪里了”，agent 会自己读文件、总结状态。
- 用户要求“小改动”，agent 会读相关文件、写文件、再检查。
- 工具失败时 agent 会尝试修正路径或参数。

### 阶段 8：事件系统

目标：对齐 Pi 的事件流。

你要自己完成：

- 定义 agent_start、turn_start、message_start、message_delta、message_end、tool_start、tool_end、turn_end、agent_end。
- CLI 订阅事件并打印。
- agent core 不直接 print。

验收：

- CLI 可以显示工具调用过程。
- 之后可以替换成 TUI，而不用改 agent core。

### 阶段 9：session JSONL

目标：对齐 Pi 的 session 保存。

你要自己完成：

- 每条记录写成 JSONL。
- 保存 user、assistant、toolResult。
- 启动时可恢复最近 session。
- 支持导入指定 session 文件。

验收：

- 退出后能继续上一轮。
- session 文件可以人工阅读。
- session 重放能恢复上下文。

### 阶段 10：system prompt 和 project context

目标：让 agent 知道自己是谁、有哪些工具、当前工作目录和项目规则。

你要自己完成：

- system prompt 动态包含日期、cwd、工具列表。
- 读取项目里的 `AGENTS.md` / `CLAUDE.md` / README 类上下文文件。
- 工具描述进入 prompt 或 tool schema。

验收：

- agent 不会猜工具能力。
- agent 能遵守项目内规则。
- 换目录后 cwd 正确更新。

### 阶段 11：compaction

目标：解决长上下文问题。

你要自己完成：

- 估算上下文长度。
- 超限前触发压缩。
- 生成摘要消息。
- 保留最近 N 轮原文。

验收：

- 长会话不会无限增长。
- 压缩后仍能继续任务。
- 摘要中保留文件修改、用户偏好、未完成任务。

### 阶段 12：交互体验

目标：逐步接近 Pi 的 CLI/TUI 体验。

你要自己完成：

- 彩色输出。
- 工具结果折叠。
- slash commands。
- model selector。
- Ctrl-C abort。
- 输入队列。
- session resume selector。

验收：

- 日常能用。
- 工具执行过程可读。
- 中断和恢复可靠。

### 阶段 13：扩展系统

目标：接近 Pi 的 extension / skill / prompt template 能力。

你要自己完成：

- 动态注册工具。
- 动态追加 system prompt。
- 自定义 slash command。
- 自定义 session entry。
- 简单 skill 目录加载。

验收：

- 不改核心代码也能加工具。
- 项目级规则可以热加载。
- skill 可以被模型发现并使用。

### 阶段 14：1:1 功能对齐清单

最终对齐 Pi 的能力：

- interactive mode。
- print mode。
- JSON/RPC mode。
- SDK embedding。
- 多 provider。
- tool calling。
- streaming。
- thinking level。
- session JSONL。
- tree branching。
- compaction。
- built-in coding tools。
- project trust。
- prompt templates。
- skills。
- extensions。
- themes/TUI。
- model selection。
- auth storage。
- session export。
- package/plugin 分发。

这不是第一版目标。第一版只到阶段 7 就已经是一个真正 agent。

## 老师模式工作规则

每次我准备写功能时，老师应该按这个顺序帮我：

1. 问我这一阶段的目标是什么。
2. 让我先口头解释实现思路。
3. 指出我设计里缺的边界条件。
4. 给我一个最小任务切片。
5. 让我自己写代码。
6. 我写完后，帮我 review。
7. 只在我卡住时给提示，先给方向，不直接给答案。
8. 验收时让我自己运行命令并解释输出。

老师可以说：

- “你现在应该先写测试或手动验收点。”
- “这里先不要抽象 provider，先把 DeepSeek 单 provider 跑通。”
- “这个函数职责太多，拆成输入、执行、结果格式化三步。”
- “你缺了路径越界检查。”
- “你还没有把 tool result 回灌给模型。”

老师不应该说：

- “直接复制下面这段代码。”
- “我帮你把这个文件写好。”
- “你不用理解，先跑起来。”
- “这个可以以后再想”，除非明确说明风险和阶段取舍。

## 每阶段复盘问题

完成任何阶段后，都要回答：

- 我这阶段实现了 agent 的哪一个核心概念？
- 输入是什么，输出是什么？
- 哪些状态被保存了？
- 哪些错误被处理了？
- 哪些行为还没有对齐 Pi？
- 如果下一阶段失败，最可能是哪里设计错了？
