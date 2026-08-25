# AGENTS.md — Working in {{ cookiecutter.project_name }}

This file is the single source of truth for how an AI agent (Claude Code, Codex, or similar) should
work in this repository. `CLAUDE.md` just points here so Claude Code auto-loads it.

## Project

{{ cookiecutter.description }}

## Workflow: propose → issue → branch → PR → results → journal

0. **Propose an experiment.** Use the `propose-experiment` skill to create a structured GitHub
   issue (Motivation, Research Question, Hypothesis, Success Criteria, Planned Variants). The issue
   is the single source of truth for what to try and why.
1. **Issue = research question.** A GitHub issue (using the "Experiment Proposal" template)
   describes a research question, hypothesis, and one or more planned variants/ablations.
2. **One variant = one branch = one PR.** Each planned variant gets its own branch named
   `exp/<issue-number>-<variant-slug>` and its own registry file at `experiments/<slug>.yaml`
   (see `experiments/README.md` for the schema) and journal file at `docs/journal/<slug>.md`.
3. **Results are posted once available.** If a wandb run exists when the PR is opened, the Results
   section is filled immediately. Otherwise it's left pending and filled in later via a PR comment,
   once the run completes.
4. **The journal is for humans.** Keep entries short — a few short paragraphs, not a report.

## Skills

Each workflow step has a corresponding skill under `.claude/skills/<name>/SKILL.md`. Skills bundle
their own Python scripts for anything API-shaped or error-prone to hand-write (calling `gh`, calling
the wandb API, mutating the YAML registry or journal index). Read the skill's `SKILL.md` before
performing the corresponding action — it tells you which script to run, with what arguments, and how
to use its output.

| Skill | When to use |
|---|---|
| `propose-experiment` | Create a structured GitHub issue describing a research question, hypothesis, and planned variants. |
| `start-experiment` | A new variant from an issue needs a branch + registry entry + journal stub. |
| `create-experiment-pr` | Work on an `exp/*` branch is ready to open as a PR. |
| `post-results-comment` | A wandb run for an experiment has finished and results should be posted. |
| `update-journal` | You have a mid-experiment note to record that isn't a full results post. |
| `sync-experiment-status` | Periodically, or when state looks stale — reconciles registry/journal/PR/wandb state. |

**If you are Codex** (or any agent without native `.claude/skills/` discovery): the skills above are
plain markdown + Python files — read `.claude/skills/<name>/SKILL.md` directly and run its script(s)
exactly as described.

## Conventions

- Branch naming: `exp/<issue-number>-<slug>` (e.g. `exp/12-baseline-lr`).
- Registry: one file per variant at `experiments/<slug>.yaml`; see `experiments/README.md`.
- Journal: one file per variant at `docs/journal/<slug>.md`, indexed in `docs/journal/README.md`.
- Experiment tracker: Weights & Biases. Auth via `WANDB_API_KEY` (see `.env.example`).
- GitHub operations use the `gh` CLI; ensure it is authenticated (`gh auth status`) before running
  any skill that opens PRs or comments on issues/PRs. If `gh` isn't installed on this machine, the
  skills fall back to [PyGithub](https://pygithub.readthedocs.io/) automatically — set
  `GITHUB_REPOSITORY` and `GITHUB_TOKEN` (see `.env.example`) for that fallback to work.
