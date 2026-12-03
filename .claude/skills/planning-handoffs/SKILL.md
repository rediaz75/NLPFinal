---
name: planning-handoffs
description: "Break work into phases and tasks, write self-contained delegation briefs, track dependencies and integrate results across agents. Use when planning, delegating or merging work between agents."
---
# Planning and Hand-offs

Read first: `../../../knowledge/orchestrator/handoff-template.md`, `delegating-to-subagents.md`, `project-decisions.md`.

- Subagents do not see the conversation: every brief is self-contained (task, why, inputs, outputs, constraints, done-when, report format).
- Plan by phase (0 plan → 8 docs). Parallelize only independent work (NLTK ∥ spaCy after data is ready).
- Each task names exactly one owner and one acceptance check.
- After each hand-back: check the output exists, run its check, update the task board (`docs/task-board.md`), then route the next task.
- Escalate to the user only for decisions that change locked decisions or scope.
