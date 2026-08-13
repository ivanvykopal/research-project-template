#!/usr/bin/env python3
"""Open a PR for an experiment branch, filling in PULL_REQUEST_TEMPLATE.md's sections.

Usage:
    python create_experiment_pr.py --slug exp-12-baseline-lr \
        --what-changed "..." --how-to-run "..." [--base main] [--repo-root .]
"""

import argparse
import datetime
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _common import github, registry


def render_body(entry: dict, what_changed: str, how_to_run: str) -> str:
    results = entry["wandb"].get("run_url")
    results_section = (
        f"Run: {results}" if results else "_Pending — results will be posted as a comment once the run completes._"
    )
    return (
        f"## Hypothesis\n\n{entry['hypothesis']}\n\n"
        f"## What Changed\n\n{what_changed}\n\n"
        f"## How to Run\n\n{how_to_run}\n\n"
        f"## Results\n\n{results_section}\n\n"
        f"## Journal Entry\n\n{entry['journal_entry']}\n\n"
        f"---\nRelates to #{entry['issue']}"
    )


def main(repo_root: Path, slug: str, what_changed: str, how_to_run: str, base: str = "main") -> dict:
    repo_root = Path(repo_root)
    entry = registry.load(repo_root, slug)
    body = render_body(entry, what_changed, how_to_run)
    title = f"[{slug}] {entry['hypothesis'][:60]}"
    pr = github.create_pr(title=title, body=body, base=base, head=entry["branch"])

    entry["pr"] = pr["number"]
    entry["updated"] = datetime.date.today().isoformat()
    registry.save(repo_root, slug, entry)
    return pr


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    parser.add_argument("--what-changed", required=True)
    parser.add_argument("--how-to-run", required=True)
    parser.add_argument("--base", default=os.environ.get("DEFAULT_BRANCH", "main"))
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    result = main(Path(args.repo_root), args.slug, args.what_changed, args.how_to_run, args.base)
    print(result)
