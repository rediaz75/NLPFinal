# Team Health Checks

Sources: [subagent-format.md](subagent-format.md), [skill-format.md](skill-format.md).

Run from the repo root:
```bash
# every agent has a knowledge folder with a README
for f in .claude/agents/*.md; do n=$(basename "$f" .md); test -f "knowledge/$n/README.md" || echo "missing knowledge for $n"; done
# every skill named in an agent exists
grep -h '^  - ' .claude/agents/*.md | sed 's/  - //' | sort -u | while read s; do test -f ".claude/skills/$s/SKILL.md" || echo "missing skill $s"; done
# no skill disables model invocation (would block preloading)
grep -l 'disable-model-invocation: true' .claude/skills/*/SKILL.md
# skill size
wc -l .claude/skills/*/SKILL.md | sort -n | tail -3
```
Checklist after each phase:
- Did an agent answer from memory where its knowledge note says otherwise? Fix the note or the prompt.
- Is any skill preloaded by an agent that never uses it? Remove it to save context.
- Do the roster matrix (`docs/expert-roster.md`) and the agent `skills:` lists still match?
