---
name: update-journal
description: Append a dated note (and optionally update status) to an experiment's journal entry, independent of PR or results events. Use for mid-experiment notes worth recording for humans later.
---

# update-journal

## When to use

You've noticed something worth recording — a config change, an unexpected intermediate result, a
decision — that isn't a full results post and doesn't need a PR comment.

## What it does

Runs `update_journal_entry.py`, which appends a dated note to `docs/journal/<slug>.md` and, if
`--status` is passed, updates both the journal's status line and the registry's `status` field.

## How to use it

```bash
python .claude/skills/update-journal/update_journal_entry.py --slug <slug> --note "<short note>" [--status running]
```

Keep notes short — one or two sentences, human-readable, dated automatically.
