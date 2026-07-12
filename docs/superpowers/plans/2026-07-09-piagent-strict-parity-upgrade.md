# PiAgent 严格对齐升级计划

> **给 agentic workers：** 执行本计划时必须使用 `superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans`。步骤使用 checkbox（`- [ ]`）追踪。

**目标：** 在完成当前原始 roadmap 的基础能力后，把 `mini_piagent` 升级到尽可能接近 Pi 的 agent harness 行为；除非是 agent 无关内容、Python/TypeScript 语言生态限制、或明确记录的实现差异，否则不允许随意简化。

**架构：** 当前阶段继续按原 roadmap 学习和实现核心能力；本计划作为后续“严格对齐升级层”。升级时优先对齐 Pi 的运行时契约：provider 边界、消息模型、工具执行契约、事件流、JSONL session tree、harness 生命周期、权限/安全 hook、扩展系统、多 CLI surface、TUI、RPC 和 SDK。

**技术栈：** Python 3.14、DeepSeek OpenAI-compatible provider、pytest、JSON/JSONL、subprocess、ripgrep、argparse/Typer、后续可选 Rich/Textual。

---

## 执行时机

这个计划**不是现在马上执行**。

当前顺序是：

1. 先继续完成原始 roadmap 里的基础内容。
2. 做到原始 roadmap 的核心 agent 能力稳定后，再执行本计划。
3. 本计划用于把“能跑的学习版”升级成“尽可能贴近 Pi 的严格对齐版”。

也就是说：

```text
原 roadmap：先把 mini_piagent 做出来
本计划：再把 mini_piagent 往 Pi 的真实行为靠齐
```

## 对齐依据

本计划基于以下资料：

- 本项目规则：`agent.md`
- 当前路线图：`docs/superpowers/plans/2026-07-08-piagent-1to1-roadmap.md`
- Pi 文档：
  - `packages/coding-agent/README.md`
  - `packages/agent/docs/agent-harness.md`
  - `packages/coding-agent/docs/session-format.md`
  - `packages/coding-agent/docs/extensions.md`
- Pi 源码契约：
  - `packages/agent/src/types.ts`
  - `packages/agent/src/agent-loop.ts`
  - `packages/agent/src/agent.ts`
  - `packages/coding-agent/src/core/tools/index.ts`
  - `packages/coding-agent/src/core/session-manager.ts`

## 严格对齐原则

从执行本计划开始，“像 Pi” 的含义是：

1. **agent 相关行为尽量对齐 Pi。**
2. **概念命名尽量沿用 Pi。**
3. **Python 写法可以不同，但行为契约不能随便变。**
4. **所有最终差异必须写进 parity matrix。**
5. **不能因为复杂就跳过 Pi 的核心 agent 能力。**

允许不同的情况：

- TypeScript 特有机制，例如 `typebox`、declaration merging、`jiti`、npm package 分发。
- TUI 的底层实现可以不同，但展示的信息和交互目标要尽量一致。
- provider 数量可以先少，但 provider 抽象必须能扩展到 Pi 类似规模。
- 性能实现可以 Python-native，但用户可感知性能目标要接近。

最终不允许缺失的能力：

- agent loop
- tool call / tool result loop
- event stream
- session persistence
- workspace safety / trust
- context compaction
- print / JSON / RPC / SDK 模式
- 扩展工具、命令、上下文的 customization surface

## 当前差距

当前 `mini_piagent` 已经有：

- 无工具 CLI 对话
- internal message
- OpenAI-compatible message 转换
- `ToolSpec`
- `ToolCall`
- `ToolResult`
- session、message、conversion、LLM key、CLI、tool base 测试

和 Pi 相比仍缺：

- Pi-like content blocks
- assistant metadata：provider、model、usage、stopReason、timestamp
- tool call id
- executable tool object
- tool registry execution path
- event stream
- 真正的 tool loop
- JSONL session tree
- context compaction
- trust / permission hook
- provider abstraction
- streaming
- CLI print / JSON / RPC / SDK
- extensions / skills / prompt templates
- TUI / themes

## 阶段 A：消息模型严格对齐

目标：从当前轻量 dict，升级到更接近 Pi 的 message contract。

Pi 的消息包含：

- `user`
- `assistant`
- `toolResult`
- `bashExecution`
- `custom`
- `branchSummary`
- `compactionSummary`

升级要求：

- [ ] 增加 content block：`text`、`image`、`thinking`、`toolCall`
- [ ] 增加 timestamp
- [ ] assistant message 增加 provider、model、usage、stopReason
- [ ] tool result 增加 toolCallId、toolName、isError、details
- [ ] 保留 provider 转换边界：`to_provider_messages()`
- [ ] 更新 session，让 session 保存 Pi-like internal message

验收：

- session 能保存 user / assistant / toolResult
- llm provider 只接收转换后的 provider messages
- agent 内部不直接依赖 OpenAI 原始格式

## 阶段 B：工具模型严格对齐

目标：从 `ToolSpec` 升级到 Pi-like executable tool。

Pi 工具包含：

- name
- label
- description
- parameters
- prepareArguments
- execute
- executionMode
- onUpdate partial result

升级要求：

- [ ] 保留 `ToolSpec` 作为说明书
- [ ] 增加 `AgentTool`
- [ ] 增加 `execution_mode = "parallel" | "sequential"`
- [ ] 增加 `prepare_arguments`
- [ ] 增加 `execute(tool_call_id, params, signal, on_update)`
- [ ] `ToolResult` 增加 content、details、is_error、terminate
- [ ] registry 保存 executable tool，而不是只保存 spec
- [ ] registry 拒绝重复工具名

验收：

- agent 可以通过 registry 找到并执行工具
- tool result 能转成模型可见的 toolResult message

## 阶段 C：工具协议对齐

目标：先保留 text protocol 学习 agent 原理，再补 native tool calling。

升级要求：

- [ ] text tool protocol 作为 fallback
- [ ] 支持 tool call id
- [ ] 支持 malformed JSON 错误
- [ ] 支持 unknown tool 错误
- [ ] 支持 missing arguments 错误
- [ ] 后续支持 OpenAI-compatible native function calling
- [ ] 增加配置：`tool_protocol = text | native | auto`

验收：

- 模型输出可以被分类为 final answer 或 tool request
- 支持 provider native tool calling 时使用 native
- 不支持时回退 text protocol

## 阶段 D：Agent Loop 严格对齐

目标：实现真正 Pi-like loop。

Pi loop 核心行为：

```text
user prompt
-> assistant response
-> tool calls
-> execute tools
-> append tool results
-> next assistant response
-> stop
```

升级要求：

- [ ] 移到 `agent/loop.py`
- [ ] 支持 `max_steps`
- [ ] 支持 sequential / parallel 工具执行
- [ ] 支持 `before_tool_call`
- [ ] 支持 `after_tool_call`
- [ ] 工具错误作为 tool result 回喂模型
- [ ] assistant/tool result 全部进入 session
- [ ] 支持 abort
- [ ] 支持 steering / follow-up queue

验收：

- 用户问项目状态时，agent 能自己 read/grep，再总结
- 工具失败不会让程序崩溃，而是变成 observation

## 阶段 E：内置工具对齐

目标：尽量对齐 Pi 默认 coding tools。

Pi 默认工具：

- read
- write
- edit
- bash
- grep
- find
- ls

升级要求：

- [ ] `read_file` 支持 workspace path、offset、limit、truncation metadata
- [ ] `grep` 优先使用 `rg`
- [ ] `list_dir`
- [ ] `find`
- [ ] `bash` 支持 timeout、stdout/stderr、exit code、truncation、process cleanup
- [ ] `write_file` 支持 parent mkdir、overwrite、workspace 限制
- [ ] `edit_file` 支持 exact replacement，之后再考虑 diff edit
- [ ] 同文件写入需要序列化

验收：

- agent 可以读项目、搜代码、改小文件、跑测试
- 大输出不会直接污染上下文

## 阶段 F：事件流对齐

目标：agent core 不直接打印，所有 UI/RPC/SDK 都消费同一套事件。

必需事件：

- `agent_start`
- `turn_start`
- `message_start`
- `message_delta`
- `message_end`
- `tool_execution_start`
- `tool_execution_update`
- `tool_execution_end`
- `turn_end`
- `agent_end`
- `error`

升级要求：

- [ ] `agent/loop.py` emit events
- [ ] CLI renderer 订阅 events
- [ ] tool execution 也发 event
- [ ] 测试事件顺序

验收：

- 换 CLI/TUI/RPC 不需要改 agent loop

## 阶段 G：Session 严格对齐

目标：从内存 list 升级到 Pi-like JSONL session tree。

Pi session 特点：

- JSONL
- header
- version
- id / parentId
- tree structure
- resume
- branch / fork / clone
- export

升级要求：

- [ ] JSONL header
- [ ] message entry
- [ ] model change entry
- [ ] thinking level change entry
- [ ] compaction summary entry
- [ ] branch summary entry
- [ ] custom entry
- [ ] resume latest
- [ ] resume by path
- [ ] branch from entry
- [ ] export / replay

验收：

- 退出后能恢复
- 能从历史节点分支
- session 可检查、可导出

## 阶段 H：安全和权限对齐

目标：接近 Pi 的 project trust 和 workspace safety。

升级要求：

- [ ] 记录 trusted workspace
- [ ] 未信任 workspace 禁止 write/edit/bash
- [ ] 支持 read-only mode
- [ ] bash 危险命令拦截
- [ ] write/edit 需要 permission hook
- [ ] 扩展可以拦截 tool call

验收：

- agent 不会无确认执行明显危险命令
- `.env`、系统路径、项目外路径受到保护

## 阶段 I：上下文管理和压缩

目标：长会话不无限塞历史。

升级要求：

- [ ] token/字符估算
- [ ] tool output 进入上下文前截断
- [ ] max-message window
- [ ] model-generated summary
- [ ] compaction summary 存 session
- [ ] 防止重复 compaction loop

验收：

- 长对话不会无限增长 context
- 最近重要信息保留
- 旧信息以 summary 形式保留

## 阶段 J：Provider 和 Streaming 对齐

目标：把 DeepSeek-only 改成 provider layer。

升级要求：

- [ ] `llm/base.py`
- [ ] `llm/deepseek.py`
- [ ] `llm/openai_compatible.py`
- [ ] provider registry
- [ ] fake provider 测试
- [ ] normalize auth/rate-limit/context/network/model errors
- [ ] streaming delta 转成 event
- [ ] provider request 时动态解析 API key

验收：

- 切 provider 不影响 agent loop
- streaming 不阻塞事件消费

## 阶段 K：CLI / JSON / RPC / SDK 对齐

目标：对齐 Pi 的运行 surface。

升级要求：

- [ ] interactive CLI
- [ ] one-shot print mode
- [ ] JSON event output mode
- [ ] RPC line protocol
- [ ] SDK runner API
- [ ] `--resume`
- [ ] `--model`
- [ ] `--cwd`
- [ ] `--no-stream`
- [ ] `--max-steps`

验收：

- 日常交互、脚本调用、外部程序集成都能用

## 阶段 L：Extensions / Skills / Prompt Templates

目标：对齐 Pi 的 customization surface。

升级要求：

- [ ] extension manifest
- [ ] extension 注册 tool
- [ ] extension 注册 command
- [ ] extension 监听 events
- [ ] extension 增加 system prompt fragment
- [ ] skills discovery
- [ ] prompt templates discovery
- [ ] reload command

验收：

- 新工具和新指令可以不改 agent core 添加

## 阶段 M：TUI 和 Themes

目标：最后再做 TUI，不提前做。

升级要求：

- [ ] 选择 Rich 或 Textual
- [ ] message list
- [ ] streaming delta
- [ ] tool call 展示
- [ ] tool output 折叠/展开
- [ ] footer/status
- [ ] theme loading

验收：

- TUI 只消费 event stream
- 不污染 agent core

## 性能对齐要求

功能对齐之外，还要对齐性能行为：

- [ ] streaming 不能被慢 UI 渲染阻塞
- [ ] tool output 进入模型前必须截断
- [ ] bash 必须有 timeout 和进程清理
- [ ] 工具执行支持 sequential 和 parallel
- [ ] session 写入 append-only 且顺序确定
- [ ] 长会话在 context overflow 前 compaction
- [ ] provider request 时解析 key，支持未来短期 token

## 最终 Parity Matrix

执行严格对齐升级时必须创建：

```text
docs/piagent-parity-matrix.md
```

每一行包含：

```text
Pi capability
Pi behavior
mini_piagent behavior
status
test coverage
known difference
allowed reason
```

必须覆盖：

- interactive mode
- print mode
- JSON mode
- RPC mode
- SDK mode
- provider abstraction
- native tool calling
- text tool fallback
- streaming
- event stream
- read/write/edit/bash/grep/find/list_dir
- workspace trust
- slash commands
- JSONL sessions
- session tree
- resume/fork/export/replay
- compaction
- project context files
- skills
- prompt templates
- extensions
- TUI/themes
- auth/config/model selection
- packaging

任何差异都必须解释：

```text
agent 无关
Python/语言生态限制
刻意延迟
明确 non-goal
```

不能出现“没做但没解释”的项。

## 推荐执行顺序

1. 先完成当前原始 roadmap 的 Milestone 1-5。
2. 能跑真实 agent loop 后，再开始本严格对齐计划。
3. 先对齐 message / tool / loop / event / session。
4. 再对齐 safety / provider / streaming / compaction。
5. 最后做 extensions / skills / TUI / RPC / SDK。
6. 做最终 parity audit。

