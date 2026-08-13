---
name: start-experiment
description: Create a branch, experiments registry entry, and journal stub for a new experiment variant from a GitHub issue. Use when an issue's planned variant/ablation is ready to start.
---

# start-experiment

## When to use

The user (or an issue's "Planned Variants / Ablations" checklist) identifies a specific variant to
start working on.

## What it does

Runs `start_experiment.py`, which:
1. Reads the issue via `gh` (or PyGithub, if `gh` isn't installed — see Requirements) (title, body).
2. Creates branch `exp/<issue>-<slug>`.
3. Writes `experiments/exp-<issue>-<slug>.yaml` with `status: planned`.
4. Creates `docs/journal/exp-<issue>-<slug>.md` and adds it to `docs/journal/README.md`.
5. Comments on the issue linking the new branch and journal entry.

## How to use it

1. Pick a short kebab-case slug describing the variant (e.g. `baseline-lr`, `dropout-0.3`) — do not
   include the issue number, the script adds it.
2. Run:
   ```bash
   python .claude/skills/start-experiment/start_experiment.py --issue <issue-number> --slug <slug>
   ```
3. Confirm the branch, registry file, and journal stub were created as expected (the script prints
   the resulting registry entry as its final line).
4. If the issue's hypothesis needs refining beyond the first line the script captured, edit
   `experiments/<slug>.yaml`'s `hypothesis` field and the journal's Context section directly.

## Requirements

- `gh` CLI authenticated (`gh auth status`), OR — if `gh` isn't installed — `GITHUB_REPOSITORY` and
  `GITHUB_TOKEN` set (see `.env.example`); falls back to PyGithub automatically when `gh` is missing.
- Run from the repository root, on a clean working tree (the script creates and checks out a new
  branch).
