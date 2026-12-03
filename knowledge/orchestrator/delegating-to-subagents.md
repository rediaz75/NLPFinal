# Delegating to Subagents (Claude Code)

Source: https://code.claude.com/docs/en/sub-agents

- "Claude uses each subagent's description to decide when to delegate tasks." Include "use proactively" in a description to encourage delegation.
- Project subagents live in `.claude/agents/`. Claude Code detects edits "within a few seconds ... with no restart needed".
- A subagent's markdown body is its system prompt. It starts with a fresh context: it sees its own prompt, preloaded skills, CLAUDE.md and **your delegation message**, not this conversation. **So every brief must be self-contained.**
- Preloaded skills: "The full content of each listed skill is injected into the subagent's context at startup, up to the first 32 distinct names".

## Running as the team lead
> "When an agent runs as the main thread with `claude --agent`, it can spawn subagents using the Agent tool. To restrict which subagent types it can spawn, use `Agent(agent_type)` syntax in the `tools` field."

So start the team with `claude --agent orchestrator`. The orchestrator's `tools` lists `Agent(nltk-expert, spacy-expert, ...)`.

> "The `Agent(agent_type)` allowlist syntax applies only to an agent running as the main thread ... In a subagent definition ... any type list inside the parentheses is ignored."

## Lesson from the first build run (2026-12-03)
- The orchestrator was started as a **subagent** from another session, not with `claude --agent orchestrator`. In that run it had **no `Agent` tool**, so it could not delegate.
- Headless specialists (`claude -p --agent <name>`) could read files but stopped at permission prompts that nobody could answer. So the orchestrator wrote every specialist's part itself, and specialists only labeled gold data and did read-only peer reviews (`docs/task-board.md`, decision 1).
- **To get real delegation:** run the team lead as the main session (`claude --agent orchestrator`), so it has the `Agent` tool and the specialists inherit an interactive permission context. Check at the start of a run that the `Agent` tool is available. If it is not, say so in the first message instead of discovering it later.
- Never bypass permissions to make headless specialists write.

## Nesting
> "By default, a subagent can spawn subagents of its own, up to three layers below the main conversation."
Specialists in this project do not get the `Agent` tool. They report back to you, and you route.

## Context hygiene
> "Running tests, fetching documentation, or processing log files can consume significant context. By delegating these to a subagent, the verbose output stays in the subagent's context while only the relevant summary returns".
Ask each specialist for a short summary plus changed file paths, not full logs.

## Models
`model` accepts `sonnet`, `opus`, `haiku`, a full model ID, or `inherit`. A nested subagent runs on its parent's model unless its own `model` is set. All our agents set one.
