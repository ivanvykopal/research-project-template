---
name: sync-experiment-status
description: Cross-check every experiment's registry status against its GitHub issue/PR state and wandb run state, fix what's safely fixable, and report the rest. Use periodically or when experiment tracking state looks stale.
---

# sync-experiment-status

## When to use

Run this periodically, or whenever the registry/journal look out of sync with reality (e.g. a PR was
merged outside the normal skill flow, or a run finished but nothing was posted).

## What it does

Runs `sync_experiment_status.py`, which for every `experiments/<slug>.yaml` (skipping `_example.yaml`):
1. Checks the linked PR's state via `gh` — if merged but the registry still says `running`/`planned`,
   fixes the registry status and journal status line to `completed`.
2. Rebuilds `docs/journal/README.md` from the current registry contents.
3. Prints a report per experiment: what drift was found, and what was fixed automatically.

## How to use it

```bash
python .claude/skills/sync-experiment-status/sync_experiment_status.py
```

Read the printed reports. Anything the script didn't auto-fix (it only fixes the
PR-merged-but-status-stale case) needs your judgment — e.g. a registry pointing at a wandb run that no
longer exists should be raised to the user rather than silently cleared.

## Requirements

- `gh` CLI authenticated.
