# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

## Workflow

This repository uses an issue → branch → PR workflow for tracking research experiments. See
[AGENTS.md](AGENTS.md) for the full workflow and how Claude Code / Codex should operate in this repo.

- Propose an experiment: open an issue using the "Experiment Proposal" template.
- Each planned variant becomes a branch (`exp/<issue>-<slug>`) and a PR.
- Track progress in [`experiments/`](experiments/) and [`docs/journal/`](docs/journal/README.md).
