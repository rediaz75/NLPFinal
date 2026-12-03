# Skill File Format

Source: https://code.claude.com/docs/en/skills

- Location: `.claude/skills/<skill-name>/SKILL.md` (project). "The folder name becomes the command", so `/nltk-text-stats` works too.
- Frontmatter fields are all optional. Key ones:

| Field | Notes |
|-------|-------|
| `name` | Display/command name (lowercase, hyphens) |
| `description` | "What the skill does and when to use it ... Put the key use case first: the combined `description` and `when_to_use` text is truncated at 1,536 characters" |
| `when_to_use` | Extra trigger phrases, counts toward the cap |
| `disable-model-invocation` | `true` = manual only. **Also prevents preloading into subagents.** |
| `user-invocable` | `false` hides it from the `/` menu |
| `allowed-tools` | Pre-approves tools during the invoking turn |
| `context: fork` + `agent` | Run the skill in a subagent |
| `paths` | Glob patterns that limit auto-activation |

- "Keep `SKILL.md` under 500 lines. Move detailed reference material to separate files." Link supporting files from SKILL.md so Claude knows when to load them.
- After compaction Claude Code may keep only the start of an invoked skill, "so put the most important instructions near the top of `SKILL.md`".
- In a regular session only descriptions are in context until invoked. In a subagent with `skills:`, the **full** content loads at startup, so keep each skill tight.
