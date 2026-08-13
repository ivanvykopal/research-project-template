---
name: post-results-comment
description: Fetch a finished wandb run's metrics for an experiment and post them as a structured PR comment, updating the experiments registry and journal. Use when a wandb run for an experiment has completed and results need to be shared.
---

# post-results-comment

## When to use

A wandb run tied to an `exp/*` branch/PR has finished (or has enough data to report on) and results
haven't been posted yet.

## What it does

1. `fetch_wandb_run.py --slug <slug>` resolves the run (by `wandb.run_id` in the registry, or the
   latest run matching the branch) and prints its metrics/config as JSON.
2. You read that JSON and write 1-3 sentences of **findings** — what the numbers mean, not just what
   they are.
3. `post_results_comment.py --slug <slug> --findings "<your findings>"` posts a PR comment with the
   metrics table + your findings + a wandb link, sets the registry `status` to `completed` and fills
   in `wandb.run_id`/`run_url`, and appends your findings to the journal entry (also marking its
   status line `completed`).

## How to use it

1. Inspect the run first:
   ```bash
   python .claude/skills/post-results-comment/fetch_wandb_run.py --slug <slug>
   ```
2. Write your findings based on the printed summary/config — be specific (which metric, what it
   implies about the hypothesis).
3. Post the comment and update everything else in one step:
   ```bash
   python .claude/skills/post-results-comment/post_results_comment.py --slug <slug> --findings "<findings>"
   ```

## Requirements

- `WANDB_API_KEY` and `WANDB_ENTITY` set in the environment (see `.env.example`).
- `gh` CLI authenticated, OR — if `gh` isn't installed — `GITHUB_REPOSITORY` and `GITHUB_TOKEN` set
  (falls back to PyGithub automatically); and the registry entry's `pr` field already set (run
  `create-experiment-pr` first if it isn't).
- The branch-based fallback lookup (used when a registry entry has no `wandb.run_id` yet) only works
  if your training script logs the git branch name into wandb config under the key `branch` (e.g.
  `wandb.config.update({'branch': ...})`). If you always set `run_id` in the registry manually or via
  another mechanism, this isn't required.
