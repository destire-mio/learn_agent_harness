# PiAgent 1:1 Roadmap Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Grow the current Python `mini_piagent` prototype into a coding-agent harness that matches Pi's user-visible and architectural capabilities as closely as practical.

**Architecture:** Build upward in layers: LLM provider, message/session model, tool registry, agent loop, CLI modes, event stream, context compaction, project context, extensions, and finally TUI/SDK compatibility. Each milestone must leave the agent runnable and manually verifiable before the next subsystem starts.

**Tech Stack:** Python 3.14, OpenAI-compatible DeepSeek client first, pytest, JSON/JSONL session files, subprocess tools, ripgrep, argparse/click or Typer later, optional textual/rich for TUI.

---

## Current Baseline

The repository currently has a minimal no-tool CLI path:

- `mini_piagent/main.py` initializes the client, creates an in-memory message list, loops on terminal input, and prints answers.
- `mini_piagent/agent.py` wraps one user turn through `run_once()`.
- `mini_piagent/llm.py` creates a DeepSeek OpenAI-compatible client and calls `chat_once()`.
- `mini_piagent/session.py` appends system/user/assistant messages.
- `mini_piagent/tools/` contains empty files for `bash`, `read_file`, `write_file`, and `grep`.
- `agent.md` defines the learning constraint: implement in teacher-mode stages, prefer self-written code, and do not jump straight to copying Pi.

The README is slightly behind the code: it says `main.py`, `agent.py`, and `chat_once()` are not complete, but they now support a minimal no-tool conversation loop.

## Target 1:1 Definition

"1:1" means feature parity at the harness level, not source-code parity. The final product should expose the same categories of behavior as Pi:

- Interactive coding-agent mode.
- Print mode and JSON output mode.
- RPC/server mode.
- SDK embedding API.
- Multi-provider LLM adapter layer.
- Tool calling with structured tool results.
- Streaming model output and streaming tool events.
- Thinking/reasoning configuration.
- JSONL sessions with resume, export, and branch-like metadata.
- Context compaction.
- Built-in coding tools.
- Project trust and workspace safety.
- Prompt templates.
- Skills.
- Extensions.
- Themes/TUI.
- Model selection.
- Auth/config storage.
- Package/plugin distribution story.

This roadmap intentionally delays 1:1 polish until the core loop is correct.

## File Structure Target

Keep files focused. Do not keep growing `agent.py` into the whole product.

```text
mini_piagent/
  __init__.py
  main.py                    # CLI entrypoint only
  cli/
    args.py                  # command parsing
    interactive.py           # interactive mode
    print_mode.py            # one-shot print/json modes
    rpc.py                   # RPC/server entrypoint
    render.py                # terminal rendering helpers
  llm/
    __init__.py
    base.py                  # provider protocol and data models
    deepseek.py              # first provider
    openai_provider.py       # later provider
    registry.py              # model/provider lookup
    streaming.py             # stream normalization
  agent/
    __init__.py
    loop.py                  # agent loop
    events.py                # event types
    messages.py              # internal message model
    context.py               # convert/transform/compact context
    system_prompt.py         # prompt construction
    permissions.py           # approval hooks
  tools/
    base.py                  # tool protocol, schema, result
    registry.py              # tool registration
    read_file.py
    write_file.py
    edit_file.py
    bash.py
    grep.py
    find.py
    list_dir.py
  session/
    store.py                 # JSONL persistence
    resume.py                # session discovery and restore
    branch.py                # branch metadata, parent ids
  project/
    context.py               # AGENTS.md/CLAUDE.md/README loading
    trust.py                 # trusted workspace state
  extension/
    loader.py                # extension discovery
    api.py                   # extension hooks
  skills/
    loader.py                # skill discovery and prompt injection
  config/
    settings.py              # config load/merge
    auth.py                  # API key storage lookup
  sdk.py                     # embeddable Python API
tests/
  ...
```

## Milestone 1: Stabilize The No-Tool CLI

Purpose: finish the current stage before adding tools.

- [ ] Update `readme.md` so the status matches the current code.
- [ ] Add `tests/test_session.py` for `create_session()`, `add_user_message()`, and `add_assistant_message()`.
- [ ] Add `tests/test_agent_no_tools.py` with a fake LLM callable so tests do not hit DeepSeek.
- [ ] Refactor `mini_piagent/llm.py` so model name and thinking options are configurable constants or settings.
- [ ] Make `mini_piagent/main.py` handle `exit`, `quit`, empty input, and `KeyboardInterrupt`.
- [ ] Acceptance: `python -m mini_piagent.main` supports continuous conversation and exits cleanly.

Do not add tools in this milestone.

## Milestone 2: Introduce Internal Message And Tool Models

Purpose: stop passing raw OpenAI messages everywhere.

- [ ] Create `mini_piagent/agent/messages.py` with internal message records for user, assistant, tool result, system, and summary.
- [ ] Create conversion logic from internal messages to provider messages.
- [ ] Create `mini_piagent/tools/base.py` with `ToolSpec`, `ToolCall`, and `ToolResult`.
- [ ] Create `mini_piagent/tools/registry.py` with explicit registration and lookup by tool name.
- [ ] Add tests for unknown tools, malformed arguments, and successful lookup.
- [ ] Acceptance: no real tool executes yet, but the agent can represent a requested tool and a structured result.

## Milestone 3: Text Tool Protocol

Purpose: learn the agent-loop mechanics before native function calling.

- [ ] Define one stable text protocol, for example a fenced JSON block with `tool`, `args`, and optional `id`.
- [ ] Implement parser in `mini_piagent/agent/tool_protocol.py`.
- [ ] Return structured parse errors instead of throwing.
- [ ] Add a max tool-call count per user turn.
- [ ] Add tests for valid JSON, invalid JSON, unknown tool name, missing arguments, and final-answer messages.
- [ ] Acceptance: a model response can be classified as either final answer or tool request.

## Milestone 4: Read-Only Tools

Purpose: make the agent useful while keeping risk low.

- [ ] Implement `read_file` with workspace-bound path resolution, `offset`, `limit`, and truncation metadata.
- [ ] Implement `grep` using `rg` first, with `pattern`, `path`, `glob`, and `limit`.
- [ ] Implement `list_dir` because coding agents constantly need directory inspection.
- [ ] Implement `find` for filename search if `grep` becomes too broad.
- [ ] Add tests for path traversal, missing files, long files, no matches, too many matches, and invalid regex.
- [ ] Acceptance: the agent can answer "what is in this project?" by reading and searching files through tools.

## Milestone 5: Agent Loop V1

Purpose: become a real coding agent.

- [ ] Move loop logic into `mini_piagent/agent/loop.py`.
- [ ] On each user turn: append user message, call model, parse final/tool response, execute tool if requested, append tool result, call model again.
- [ ] Add `max_steps` so the loop cannot run forever.
- [ ] Feed tool errors back to the model as observations.
- [ ] Preserve every assistant/tool-result message in session memory.
- [ ] Add tests with a fake model script: request `read_file`, receive observation, produce final answer.
- [ ] Acceptance: user asks "这个项目写到哪里了", agent reads files and summarizes without manual file reading outside the agent.

This is the first point where the project becomes a true agent.

## Milestone 6: Bash Tool With Safety

Purpose: add command execution without making the prototype reckless.

- [ ] Implement `bash` with cwd pinning, timeout, stdout/stderr capture, exit code, and output truncation.
- [ ] Add a danger classifier for obvious destructive commands: `rm -rf`, disk formatting, credential exfiltration patterns, recursive chmod/chown, fork bombs.
- [ ] Add approval hook interface in `mini_piagent/agent/permissions.py`.
- [ ] In the initial CLI, block dangerous commands outright or ask for confirmation.
- [ ] Add tests for success, nonzero exit, timeout, truncation, and blocked command.
- [ ] Acceptance: agent can run `pwd`, `ls`, and tests, but cannot blindly run destructive shell commands.

## Milestone 7: Write And Edit Tools

Purpose: support real code changes.

- [ ] Implement `write_file` with workspace-bound path, parent directory creation, overwrite behavior, and content summary.
- [ ] Add same-file write serialization using a simple per-path lock.
- [ ] Implement `edit_file` with exact-match replacement before attempting diff-based editing.
- [ ] Add approval checks for writes and edits.
- [ ] Add tests for creating files, overwriting files, creating parents, path traversal rejection, no-match edit, and repeated edit ambiguity.
- [ ] Acceptance: agent can make a small code change, then use `grep`/`read_file`/`bash` to verify it.

## Milestone 8: Event Stream

Purpose: separate agent core from UI.

- [ ] Define event types: `agent_start`, `turn_start`, `message_start`, `message_delta`, `message_end`, `tool_start`, `tool_end`, `turn_end`, `agent_end`, and `error`.
- [ ] Make `agent/loop.py` emit events instead of printing.
- [ ] Make `cli/render.py` subscribe to events and render them.
- [ ] Add tests that collect events and verify order for a read-file tool turn.
- [ ] Acceptance: replacing CLI rendering no longer requires changing the agent loop.

## Milestone 9: Streaming

Purpose: match real coding-agent responsiveness.

- [ ] Normalize provider streaming into text deltas and final metadata.
- [ ] Emit `message_delta` events during model output.
- [ ] Preserve final assistant content exactly once.
- [ ] Add non-stream fallback.
- [ ] Add tests using a fake streaming provider.
- [ ] Acceptance: interactive CLI shows assistant output as it arrives.

## Milestone 10: JSONL Session Persistence

Purpose: survive process exits.

- [ ] Create `mini_piagent/session/store.py`.
- [ ] Persist user, assistant, tool result, summary, model change, and config change entries as JSONL.
- [ ] Add session id, entry id, timestamp, parent id, and cwd metadata.
- [ ] Implement resume latest session and resume by path.
- [ ] Add tests for write, read, corrupt-line handling, and resume.
- [ ] Acceptance: exit the CLI, restart, resume, and continue with useful context.

## Milestone 11: Project Context And System Prompt

Purpose: make behavior project-aware.

- [ ] Create `project/context.py` to load `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, and `readme.md` with size limits.
- [ ] Create `agent/system_prompt.py` with cwd, date, tool list, provider/model, safety rules, and loaded project instructions.
- [ ] Rebuild system prompt at session start and when cwd changes.
- [ ] Add tests for file priority, truncation, and missing context files.
- [ ] Acceptance: agent can explain its available tools and obey project-level rules.

## Milestone 12: Context Management And Compaction

Purpose: support long sessions.

- [ ] Estimate token/context size with a conservative character-based fallback.
- [ ] Truncate large tool outputs before adding to model context.
- [ ] Implement max-message window as compaction V1.
- [ ] Implement model-generated summary as compaction V2.
- [ ] Store summary entries in JSONL.
- [ ] Add tests for preserving recent messages, retaining summaries, and avoiding repeated compaction loops.
- [ ] Acceptance: long sessions continue without sending unlimited history.

## Milestone 13: Provider Layer

Purpose: move from DeepSeek-only to Pi-like multi-provider.

- [ ] Create provider interface in `llm/base.py`.
- [ ] Move DeepSeek implementation to `llm/deepseek.py`.
- [ ] Add OpenAI-compatible generic provider.
- [ ] Add provider registry and model config.
- [ ] Normalize errors: auth failure, rate limit, context overflow, invalid model, network error.
- [ ] Add tests with fake providers.
- [ ] Acceptance: switching provider/model does not touch the agent loop.

## Milestone 14: Native Tool Calling

Purpose: support modern model APIs while keeping text protocol as fallback.

- [ ] Add tool schema export from `ToolSpec`.
- [ ] Implement native tool-call parsing for OpenAI-compatible responses.
- [ ] Add config flag: `tool_protocol = text | native | auto`.
- [ ] Keep text protocol available for models without tool support.
- [ ] Add tests for native calls, multiple tool calls, tool call ids, and fallback.
- [ ] Acceptance: supported providers can use native function calling.

## Milestone 15: CLI Modes

Purpose: match Pi's non-TUI surfaces.

- [ ] Add argument parser in `cli/args.py`.
- [ ] Implement interactive mode.
- [ ] Implement print mode for one-shot prompts.
- [ ] Implement JSON output mode with machine-readable event/result records.
- [ ] Implement `--resume`, `--model`, `--cwd`, `--no-stream`, and `--max-steps`.
- [ ] Add CLI smoke tests through subprocess with fake provider settings.
- [ ] Acceptance: CLI supports daily interactive use and scripted one-shot use.

## Milestone 16: Config, Auth, And Model Selection

Purpose: make the tool usable across projects.

- [ ] Create config files under a user config directory.
- [ ] Load project config and user config with clear precedence.
- [ ] Read API keys from environment first, then configured auth storage.
- [ ] Add model list and model selection command.
- [ ] Add tests for config merge and missing key errors.
- [ ] Acceptance: users can configure provider/model without editing source code.

## Milestone 17: Slash Commands

Purpose: expose common agent actions.

- [ ] Add slash command parser.
- [ ] Implement `/help`, `/model`, `/status`, `/resume`, `/compact`, `/clear`, `/tools`, and `/exit`.
- [ ] Make slash commands produce events or direct CLI responses without polluting model history unless intended.
- [ ] Add tests for each command.
- [ ] Acceptance: common control actions are available inside interactive mode.

## Milestone 18: Trust And Workspace Policy

Purpose: approach Pi's project-safety model.

- [ ] Store trusted workspace decisions.
- [ ] Require trust before write/edit/bash in an untrusted workspace.
- [ ] Add read-only mode.
- [ ] Add network-command policy if needed.
- [ ] Add tests for untrusted workspace behavior.
- [ ] Acceptance: risky capabilities are gated by explicit workspace policy.

## Milestone 19: Extensions

Purpose: make the harness customizable.

- [ ] Define extension manifest format.
- [ ] Allow extensions to register tools.
- [ ] Allow extensions to add system prompt fragments.
- [ ] Allow extensions to add slash commands.
- [ ] Add reload command.
- [ ] Add tests with a sample extension.
- [ ] Acceptance: a new tool can be added without modifying agent core.

## Milestone 20: Skills And Prompt Templates

Purpose: match Pi's customization surface.

- [ ] Define skill directory format.
- [ ] Load skill metadata and instructions.
- [ ] Add prompt-template directory format.
- [ ] Add command to list skills/templates.
- [ ] Inject selected skill/template content into context under size limits.
- [ ] Add tests for skill discovery, missing files, and prompt injection.
- [ ] Acceptance: project/user skills can influence agent behavior without source edits.

## Milestone 21: TUI And Themes

Purpose: approach Pi's interactive experience.

- [ ] Choose terminal UI library after CLI/event stream is stable.
- [ ] Render message list, streaming deltas, tool calls, folded tool output, status bar, and input area.
- [ ] Add theme file format.
- [ ] Implement theme loading and reload.
- [ ] Add snapshot-style or render-model tests where practical.
- [ ] Acceptance: TUI can replace the basic CLI while using the same event stream and agent core.

## Milestone 22: RPC And SDK

Purpose: support embedding and programmatic control.

- [ ] Create `mini_piagent/sdk.py` exposing an agent runner API.
- [ ] Implement RPC server mode around the same runner.
- [ ] Use JSON event records as the transport contract.
- [ ] Add tests for SDK one-shot, SDK streaming events, and RPC request/response.
- [ ] Acceptance: external programs can embed or drive the agent without shelling into the CLI.

## Milestone 23: Branching, Export, And Replay

Purpose: close the session parity gap.

- [ ] Add parent ids to session entries.
- [ ] Support creating a branch from a prior entry.
- [ ] Add export command for session JSON/Markdown.
- [ ] Add replay command that reconstructs visible conversation state.
- [ ] Add tests for branch metadata and replay.
- [ ] Acceptance: sessions are inspectable, resumable, branchable, and exportable.

## Milestone 24: Packaging And Distribution

Purpose: make installation realistic.

- [ ] Add `pyproject.toml`.
- [ ] Expose console script such as `mini-piagent`.
- [ ] Separate runtime dependencies from dev dependencies.
- [ ] Add installation docs.
- [ ] Add CI commands for lint and test.
- [ ] Acceptance: a fresh environment can install and run the CLI.

## Milestone 25: 1:1 Parity Audit

Purpose: prove the work is actually aligned.

- [ ] Build a parity matrix with every target capability and the local implementation status.
- [ ] Run manual scenarios: ask about project, edit a file, run tests, resume session, compact context, switch model, run print mode, run JSON mode, load a skill, load an extension.
- [ ] Compare outputs against Pi behavior at the behavior-contract level.
- [ ] Document known intentional differences.
- [ ] Acceptance: every target 1:1 capability is either implemented, tested, or explicitly documented as a deliberate non-goal.

## Recommended Execution Order

Work in this order:

1. Milestones 1-5: core correctness.
2. Milestones 6-8: safe coding-agent behavior.
3. Milestones 9-12: real session and long-running usability.
4. Milestones 13-18: provider, CLI, config, and safety parity.
5. Milestones 19-23: customization, TUI, SDK, and session parity.
6. Milestones 24-25: packaging and final audit.

Do not start TUI, extensions, skills, or provider abstractions before Milestone 5 passes. Those features depend on a correct loop and event model.

## Per-Milestone Working Rule

For each milestone:

- Expand that milestone into a separate detailed implementation plan before coding.
- Write tests first for the smallest behavior slice.
- Keep each commit limited to one behavior.
- Run the targeted tests after every slice.
- Run the full test suite before declaring the milestone complete.
- Update `readme.md` and `agent.md` only when the public status or learning path changes.

## Risk Register

- Tool protocol instability: reduce by starting with text protocol and adding native tool calls later.
- Unsafe file or shell access: reduce with workspace path resolution, permissions hooks, and trust state.
- Agent loop runaway: reduce with `max_steps`, structured errors, and tests with fake models.
- Context bloat: reduce with tool-output truncation before model-generated compaction.
- TUI coupling: reduce by finishing event stream before TUI.
- Provider churn: reduce by using fake providers in tests and keeping provider errors normalized.
- Over-abstracting too early: reduce by delaying multi-provider, extensions, and SDK until core loop works.

## Immediate Next Plan To Write

The next detailed plan should be Milestone 1 only:

`docs/superpowers/plans/2026-07-08-stabilize-no-tool-cli.md`

It should include exact tests and code edits for session helpers, fake-model agent tests, CLI exit handling, and README status correction.
