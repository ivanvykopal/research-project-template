---
name: create-experiment-pr
description: Open a pull request for a finished (or in-progress) experiment branch, filling in the PR template's Hypothesis/What Changed/How to Run/Results/Journal Entry sections from the experiments registry and the branch's changes. Use when work on an exp/* branch is ready to be opened as a PR.
---

# create-experiment-pr

## When to use

You're on an `exp/*` branch, work is committed, and it's time to open a PR.

## What it does

Runs `create_experiment_pr.py`, which:
1. Loads `experiments/<slug>.yaml` for the Hypothesis and Journal Entry link.
2. Fills the PR body using `.github/PULL_REQUEST_TEMPLATE.md`'s sections (Hypothesis, What Changed,
   How to Run, Results — pending unless a wandb run URL is already in the registry, Journal Entry).
3. Opens the PR via `gh pr create` and stores its number back into the registry.

## How to use it

1. Before running the script, write two short pieces of text yourself (the script cannot infer these
   reliably):
   - **What Changed** — summarize the actual diff/commits on this branch, in your own words.
   - **How to Run** — the exact command(s) to reproduce this experiment. If it's genuinely unclear
     from the repo, ask the user rather than guessing.
2. Run:
   ```bash
   python .claude/skills/create-experiment-pr/create_experiment_pr.py \
     --slug <slug> --what-changed "<summary>" --how-to-run "<command(s)>"
   ```
3. Confirm the PR was opened (the script prints the PR number and URL) and that the registry's `pr`
   field was updated.

## Requirements

- `gh` CLI authenticated, OR — if `gh` isn't installed — `GITHUB_REPOSITORY` and `GITHUB_TOKEN` set
  (see `.env.example`); the script falls back to PyGithub automatically when `gh` is missing.
- The branch must already be pushed to the remote (`git push -u origin <branch>`) before running this,
  since PR creation needs the remote branch to exist.
