---
name: agent-design
description: "Design, write and audit Claude Code subagents and skills (frontmatter, descriptions, tools, models, preloaded skills, knowledge folders). Use when adding or changing anything in .claude/agents, .claude/skills or knowledge/."
---
# Agent Design

Read first: `../../../knowledge/meta-agent/subagent-format.md`, `skill-format.md`, `team-health-checks.md`.

- Agent file: `.claude/agents/<name>.md`; `name`, `description` (with when to use), `tools` (least privilege), `model`, `color`, `skills:` (≤ 32, none with `disable-model-invocation: true`).
- Body: persona, first step "read `knowledge/<name>/README.md` and every file it lists", responsibilities, locked decisions, output format.
- Model choice: `opus` for open-ended integration/planning, `sonnet` for specialist build work, `haiku` for fast, well-specified writing.
- Skill file: `.claude/skills/<name>/SKILL.md`, key use case first in `description`, < 500 lines, links to knowledge notes.
- Keep `docs/expert-roster.md`, `docs/agent-brains.md` and agent frontmatter in sync; run the health checks after edits.
