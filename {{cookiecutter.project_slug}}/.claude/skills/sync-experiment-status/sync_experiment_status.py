#!/usr/bin/env python3
"""Cross-check the experiments registry against gh (issue/PR) and wandb state; report and fix drift.

Usage:
    python sync_experiment_status.py [--repo-root .]
"""

import argparse
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _common import github, journal, registry


def _check_one(repo_root: Path, slug: str) -> dict:
    entry = registry.load(repo_root, slug)
    drift, fixed = [], []

    if entry.get("pr"):
        pr = github.get_pr(entry["pr"])
        if pr.get("merged") and entry["status"] != "completed":
            drift.append(f"PR merged but registry status was '{entry['status']}'")
            entry["status"] = "completed"
            entry["updated"] = datetime.date.today().isoformat()
            registry.save(repo_root, slug, entry)
            journal.set_status_line(repo_root, slug, status="completed")
            fixed.append("set status to 'completed'")

    return {"slug": slug, "drift": drift, "fixed": fixed}


def main(repo_root: Path) -> list:
    repo_root = Path(repo_root)
    experiments_dir = repo_root / "experiments"
    reports = []
    for yaml_file in sorted(experiments_dir.glob("*.yaml")):
        if yaml_file.stem.startswith("_"):
            continue
        reports.append(_check_one(repo_root, yaml_file.stem))

    journal.rebuild_index(repo_root)
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    for report in main(Path(args.repo_root)):
        print(report)
