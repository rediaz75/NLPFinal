# Subagent File Format

Source: https://code.claude.com/docs/en/sub-agents (Supported frontmatter fields)

A subagent is a Markdown file with YAML frontmatter. The body is the system prompt. Subagents do not get the full Claude Code system prompt.

| Field | Required | Notes |
|-------|----------|-------|
| `name` | Yes | Unique id, lowercase + hyphens |
| `description` | Yes | "When Claude should delegate to this subagent" |
| `tools` | No | Comma string or YAML list. "Inherits every tool available to subagents if omitted." "To preload Skills into context, use the `skills` field rather than listing `Skill` here" |
| `disallowedTools` | No | Denylist |
| `model` | No | `sonnet`, `opus`, `haiku`, full ID, or `inherit` |
| `permissionMode` | No | e.g. `default`, `acceptEdits`, `plan` |
| `maxTurns` | No | Cap on agentic turns |
| `skills` | No | "Skills to preload into the subagent's context at startup. The full skill content is injected, not only the description." First 32 names |
| `mcpServers`, `hooks` | No | Scoped to the subagent |
| `memory` | No | `user`, `project` or `local` persistent memory |
| `background` | No | Run in background by default |
| `effort` | No | Reasoning effort |
| `isolation` | No | `worktree` |
| `color` | No | red, blue, green, yellow, purple, orange, pink, cyan |
| `omitClaudeMd` | No | Skip CLAUDE.md at startup (we do **not** use this: CLAUDE.md carries the locked decisions) |

Scopes: `.claude/agents/` (project, check into git), `~/.claude/agents/` (user), plugin, managed. Project agents are found by walking up from the working directory.

Pitfall: "You can't preload skills that set `disable-model-invocation: true`". Our skills never set it.
