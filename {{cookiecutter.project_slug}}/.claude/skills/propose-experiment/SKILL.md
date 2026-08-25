---
name: propose-experiment
description: Create a structured GitHub issue describing a research question, hypothesis, and planned experiment variants. Use when you want to propose an experiment for someone (or yourself) to pick up and run.
---

# propose-experiment

## When to use

You have a research question — something worth experimenting on — and want to create a
tracked GitHub issue that describes it so that someone can pick it up, branch off, and
run the experiment.

## What it does

Runs `propose_experiment.py`, which:

1. Formats an issue body using the "Experiment Proposal" template structure (Motivation,
   Research Question, Hypothesis, Success Criteria, Planned Variants).
2. Creates the issue via `gh` (or PyGithub fallback) with the `experiment` label.
3. Prints the issue number and URL.

The resulting issue is the entry point for the `start-experiment` skill: each checked
variant in the "Planned Variants" list becomes a branch + registry entry + PR.

## How to use it

```bash
python .claude/skills/propose-experiment/propose_experiment.py \
  --title "Effect of learning rate on convergence" \
  --motivation "Previous runs showed instability at lr=1e-3" \
  --question "Does a lower learning rate improve validation accuracy?" \
  --hypothesis "lr=1e-4 will improve val accuracy by >2 points" \
  --success "val/accuracy > 0.85 with no divergence" \
  --variants "baseline-lr,baseline-lr-1e-4,baseline-lr-1e-5"
```

Each argument maps to a section of the issue body. `--variants` is a comma-separated list
of short kebab-case slugs — each becomes a checklist item that `start-experiment` can pick
up individually.

## Requirements

- `gh` CLI authenticated (`gh auth status`), OR — if `gh` isn't installed — `GITHUB_REPOSITORY` and
  `GITHUB_TOKEN` set (see `.env.example`); falls back to PyGithub automatically when `gh` is missing.
