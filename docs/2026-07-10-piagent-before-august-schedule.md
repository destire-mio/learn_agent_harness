# PiAgent 8 月 1 日前冲刺时间表（周一休息版）

## 当前状态

日期：**2026-07-12**

当前已完成：

- 无工具 CLI 连续对话
- internal message
- OpenAI-compatible message conversion
- DeepSeek client
- `ToolSpec`
- `ToolCall`
- `ToolResult`
- `ToolRegistry`
- schema export
- duplicate tool 拒绝
- registry list
- registry export
- 工具基础测试

当前测试：

```text
33 passed
```

当前进度判断：

```text
Milestone 2 基本完成
下一步进入 Tool Protocol
```

## 工作日规则

每周一休息：

- 2026-07-13 休息
- 2026-07-20 休息
- 2026-07-27 休息

每天有效工作时间：

```text
5h / 天
```

每天固定节奏：

```text
0.25h  看昨日状态 + 明确今日验收
3.50h  用户写 agent 核心实现
0.75h  Codex 写测试/文档/胶水
0.50h  手动端到端验收 + 记录 blocker
```

分工：

- 用户写 agent 核心代码。
- Codex 写所有测试、文档、计划、parity matrix、非核心胶水。
- Codex 写测试前必须先说明测试验证什么、为什么需要。

## 总目标

在 **2026-08-01 前**完成：

```text
Pi-like Python agent harness v2.0-alpha
```

必须完成：

- text tool protocol
- agent loop
- read / list_dir / find / grep
- bash
- write / edit
- permission hook
- event stream
- CLI renderer
- JSONL session + resume + export
- context window / tool output truncation
- compaction V1
- provider layer V1
- interactive / print / JSON CLI
- RPC mini
- SDK mini
- project context
- config/auth mini
- skills / prompt templates mini
- parity matrix

8 月后再做：

- 完整 TUI
- 完整 extension hot reload
- 完整 session tree UI
- 多 provider 全覆盖
- OAuth / subscription login
- Pi 级 theme system

---

## 7.12（日）：Tool Protocol

目标：完成文本工具协议。

用户写：

- `mini_piagent/agent/tool_protocol.py`
- fenced JSON parser
- final answer classification
- tool call classification
- protocol error result
- invalid JSON
- missing field
- missing id 自动生成
- unknown tool 校验接口
- multiple tool calls 策略

Codex 写：

- `tests/test_tool_protocol.py`
- valid tool block 测试
- final answer 测试
- invalid JSON 测试
- missing tool 测试
- missing args 测试
- missing id 测试
- unknown tool 测试
- multiple tool call 测试

验收：

```text
LLM 文本可以稳定分类为 final / tool_call / protocol_error
```

---

## 7.13（一）：休息

不安排开发任务。

允许轻量复盘：

- 看一遍测试失败原因
- 不写核心代码

---

## 7.14（二）：Agent Loop V1 + Tool Feedback Loop

目标：一天内跑通真正 agent loop。

用户写：

- `mini_piagent/agent/loop.py`
- `AgentRunner`
- no-tool final answer path
- tool request path
- registry lookup
- tool execute
- tool result observation
- second LLM call
- `max_steps`
- unknown tool observation
- tool exception observation

Codex 写：

- fake provider
- no-tool loop 测试
- request tool -> observe -> final 测试
- unknown tool 测试
- tool exception 测试
- max_steps 测试
- session 写入测试

验收：

```text
fake model: request tool -> observe -> final answer 全链路通过
```

---

## 7.15（三）：Read-only Tools 全部完成

目标：agent 能探索项目。

用户写：

- workspace path resolver
- `read_file`
- offset / limit
- truncation metadata
- `list_dir`
- `find`
- `grep`
- `rg` first
- fallback search
- read-only tools 默认注册

Codex 写：

- path traversal 测试
- missing file 测试
- offset/limit 测试
- truncation 测试
- list/find/grep 测试
- read-only integration 测试

验收：

```text
agent 能自己 list/read/find/grep 一个项目并总结
```

---

## 7.16（四）：Bash + Write + Edit 第一版

目标：agent 能跑命令和改文件。

用户写：

- `bash`
- timeout
- stdout/stderr
- exit_code
- output truncation
- process cleanup
- `write_file`
- parent mkdir
- overwrite
- workspace bound
- `edit_file`
- exact replacement
- no match
- multiple match

Codex 写：

- bash success/nonzero/timeout/long output 测试
- write create/overwrite/path traversal 测试
- edit success/no match/multiple match 测试

验收：

```text
agent 能读、搜、写、编辑、跑 pytest
```

---

## 7.17（五）：Permission Hook + Tool Integration

目标：所有工具统一经过 registry 和权限系统。

用户写：

- `permissions.py`
- danger classifier
- `before_tool_call`
- `after_tool_call`
- read-only mode
- untrusted workspace 策略
- write/edit/bash 走 permission
- all tools registry

Codex 写：

- dangerous command 测试
- safe command 测试
- before hook block 测试
- after hook rewrite 测试
- read-only mode 测试
- untrusted workspace 测试

验收：

```text
危险命令和越界写入被拦截
所有工具从统一路径执行
```

---

## 7.18（六）：Event Stream + CLI Renderer

目标：agent core 和 CLI 解耦。

用户写：

- `agent/events.py`
- event contract
- loop emit events
- message events
- tool events
- error event
- turn events
- CLI renderer 消费 events

Codex 写：

- event order 测试
- tool event 测试
- error event 测试
- renderer 测试
- CLI smoke 测试

验收：

```text
agent core 不直接 print
CLI 只消费 event stream
```

---

## 7.19（日）：Streaming Event + Native Tool Calling 雏形

目标：补 Pi-like 关键能力雏形。

用户写：

- message_delta event
- streaming provider interface
- non-stream fallback
- ToolSpec -> OpenAI function schema
- native tool call parse
- `tool_protocol = text | native | auto`

Codex 写：

- fake streaming provider 测试
- delta event 测试
- schema export 测试
- native tool call parse 测试
- fallback 测试

验收：

```text
支持 streaming event 雏形和 native tool calling 雏形
```

---

## 7.20（一）：休息

不安排开发任务。

---

## 7.21（二）：Session JSONL + Resume + Export

目标：durable session 基础一天完成。

用户确认：

- session entry shape
- parentId 策略
- cwd/session id 规则

Codex 写：

- `session/store.py`
- header
- append entries
- read entries
- resume latest
- resume by path
- export JSONL
- export Markdown
- corrupt line handling
- parentId / leaf metadata 雏形

用户 review：

- 是否贴近 Pi session-format

验收：

```text
退出重启后能 resume，session 可导出
```

---

## 7.22（三）：Context Management + Compaction V1

目标：长会话不爆上下文。

用户写：

- context size 策略
- recent window 策略
- tool output 截断策略
- compaction 触发条件
- summary prompt
- 哪些消息保留

Codex 写：

- `agent/context.py`
- `agent/compaction.py`
- char/token estimate 测试
- window prune 测试
- fake LLM compaction 测试
- summary entry 测试

验收：

```text
长会话不会无限增长，旧上下文可压缩成 summary
```

---

## 7.23（四）：Provider Layer + Error Normalization

目标：DeepSeek 从 agent loop 隔离。

用户写：

- `llm/base.py`
- Provider interface
- ProviderRequest / ProviderResponse
- DeepSeekProvider
- FakeProvider
- provider registry

Codex 写：

- fake provider 测试
- DeepSeek provider 构造测试
- auth/rate-limit/network/context/model error 归一化测试

验收：

```text
agent loop 不知道 DeepSeek 细节
```

---

## 7.24（五）：CLI Surfaces + Slash Commands Mini

目标：交互和脚本模式可用。

用户写：

- interactive mode
- print mode
- JSON event mode
- slash command parser
- `/help`
- `/exit`
- `/tools`
- `/status`

Codex 写：

- argparse
- `--cwd`
- `--model`
- `--max-steps`
- `--resume`
- `--json`
- subprocess smoke tests
- slash command tests

验收：

```text
可交互、可脚本、可 JSON 输出、可执行基础 slash command
```

---

## 7.25（六）：RPC Mini + SDK Mini

目标：支持外部集成。

用户确认：

- SDK runner API
- RPC JSONL request/response contract

Codex 写：

- `sdk.py`
- SDK one-shot
- SDK event stream
- `cli/rpc.py`
- JSONL RPC request
- JSONL RPC event output
- SDK/RPC tests

验收：

```text
外部程序可嵌入或驱动 agent
```

---

## 7.26（日）：Project Context + Config/Auth

目标：项目感知和配置可用。

用户写：

- system prompt 组成策略
- tool list prompt
- AGENTS.md / CLAUDE.md / README 优先级
- context size limit
- config precedence
- model config shape
- auth lookup 顺序

Codex 写：

- `project/context.py`
- `agent/system_prompt.py`
- `config/settings.py`
- `config/auth.py`
- context loading 测试
- config merge 测试
- missing key 测试

验收：

```text
agent 启动能加载项目说明、工具说明和配置
```

---

## 7.27（一）：休息

不安排开发任务。

---

## 7.28（二）：Skills + Prompt Templates + Manual Compact

目标：customization surface 初版。

用户确认：

- skill 文件格式
- template 文件格式
- 注入方式
- manual compact 命令语义

Codex 写：

- `skills/loader.py`
- `agent/prompt_templates.py`
- skill discovery
- template expansion
- selected skill injection
- manual compact command
- tests
- docs

验收：

```text
可以从文件加载 skill 和 prompt template 影响 agent
```

---

## 7.29（三）：Parallel Tool Execution + Abort + Queue

目标：补 Pi loop 重要行为。

用户写：

- sequential / parallel execution mode
- per-tool execution_mode
- abort signal 雏形
- steering queue
- follow-up queue
- queue drain 策略

Codex 写：

- parallel execution 测试
- sequential tool 测试
- abort 测试
- steering queue 测试
- follow-up queue 测试

验收：

```text
loop 支持顺序/并行工具，并有 abort/queue 雏形
```

---

## 7.30（四）：E2E Hardening + Parity Matrix

目标：真实场景和 Pi 对齐审计。

用户跑真实场景：

- 问项目状态
- agent 自动 read/grep
- agent 修改小文件
- agent 跑 pytest
- agent 保存 session
- resume 后继续

Codex 写：

- e2e smoke tests
- demo script
- bug reproduction tests
- `docs/piagent-parity-matrix.md`
- README quickstart

验收：

```text
真实 DeepSeek demo 可跑
所有差异都有解释
```

---

## 7.31（五）：Release Freeze + Docs

目标：冻结 v2.0-alpha。

Codex 主做：

- README
- usage docs
- architecture docs
- troubleshooting docs
- schedule completion notes
- parity matrix 最终整理

用户主做：

- 最终真实 demo
- 全量 pytest
- 标记 v2.0-alpha 能力边界

验收：

```text
文档完整，测试全绿，demo 可复现
```

---

## 8.1（六）：发布验收日

上午验收：

- 全量 pytest
- interactive CLI demo
- print mode demo
- JSON mode demo
- RPC mini demo
- SDK mini demo
- read/list/find/grep demo
- bash demo
- write/edit demo
- permission demo
- session resume/export demo
- context/compaction demo
- provider fake/deepseek demo
- skills/template mini demo

下午：

- 修最后 bug
- 冻结 `v2.0-alpha`
- 写总结
- 写 8 月后严格对齐升级任务

最终交付：

```text
Pi-like Python agent harness v2.0-alpha
```

