# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

## Workflow

This repository uses an issue → branch → PR workflow for tracking research experiments. See
[AGENTS.md](AGENTS.md) for the full workflow and how Claude Code / Codex should operate in this repo.

- Propose an experiment: open an issue using the "Experiment Proposal" template.
- Each planned variant becomes a branch (`exp/<issue>-<slug>`) and a PR.
- Track progress in [`experiments/`](experiments/) and [`docs/journal/`](docs/journal/README.md).

## Experiment types

The template supports three training paradigms, selected by `train.paradigm` in your experiment config:

| Paradigm | Train? | Model source | Eval | Example |
|---|---|---|---|---|
| `supervised` | Yes | Built from code (`model.source: scratch`) | Test dataloader | `just reproduce` |
| `rl` | Yes | Policy (built from code) | Environment rollouts | `just reproduce-rl` |
| `eval-only` | No | HuggingFace Hub (`model.source: hf`) | Test dataloader | `just eval-only` |

## Quickstart

```bash
pip install -e ".[dev]"
just reproduce        # smoke train + eval (no W&B, tiny synthetic data)
```

Train a real experiment:

```bash
python -m {{ cookiecutter.package_name }}.train +experiment=<name>
python -m {{ cookiecutter.package_name }}.eval +experiment=<name>
```

## Results contract

Each run writes `metrics.json` to its output dir (`run.output_dir/metrics.json`) — the convention
consumed by downstream tools (`hpc-scripts/collect-results.py`, `results-to-latex`):

```json
{"eval/loss": 0.412, "eval/accuracy": 0.842}
```

W&B logging is optional (set `wandb.enabled: true` + `WANDB_API_KEY`); `metrics.json` is always
written locally regardless, so results can be collected without a W&B round-trip.
