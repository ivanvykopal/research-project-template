#!/usr/bin/env python3
"""Resolve and fetch a wandb run's summary/config for an experiment.

Usage:
    python fetch_wandb_run.py --slug exp-12-baseline-lr [--repo-root .]

Prints a JSON object: {run_id, run_url, state, summary, config}
"""

import argparse
import json
import os
import sys
from pathlib import Path

import wandb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _common import registry


def resolve_run(entry: dict, entity: str):
    api = wandb.Api()
    project = entry["wandb"]["project"]
    run_id = entry["wandb"].get("run_id")
    if run_id:
        return api.run(f"{entity}/{project}/{run_id}")

    branch = entry.get("branch", "")
    runs = api.runs(f"{entity}/{project}", filters={"config.branch": branch})
    matches = list(runs)
    if not matches:
        raise LookupError(f"No wandb run found for branch '{branch}' in project '{project}'")
    return matches[0]


def summarize(run) -> dict:
    return {
        "run_id": run.id,
        "run_url": run.url,
        "state": run.state,
        "summary": dict(run.summary),
        "config": dict(run.config),
    }


def main(repo_root: Path, slug: str) -> dict:
    entry = registry.load(repo_root, slug)
    entity = os.environ.get("WANDB_ENTITY")
    if entity is None:
        raise RuntimeError(
            "WANDB_ENTITY environment variable is not set — see .env.example"
        )
    run = resolve_run(entry, entity=entity)
    return summarize(run)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    print(json.dumps(main(Path(args.repo_root), args.slug)))
