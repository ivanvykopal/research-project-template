#!/usr/bin/env python3
"""Fetch a wandb run's results and post them as a PR comment; update registry + journal.

Usage:
    python post_results_comment.py --slug exp-12-baseline-lr --findings "..."
"""

import argparse
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fetch_wandb_run
from _common import github, journal, registry


def render_comment(run_summary: dict, findings: str) -> str:
    metrics_lines = "\n".join(f"- **{k}**: {v}" for k, v in run_summary["summary"].items())
    header = f"## Results ({run_summary['state']})"
    if run_summary["state"] != "finished":
        header += "\n\n_Note: this run has not finished yet — results below are provisional._"
    return (
        f"{header}\n\n"
        f"{metrics_lines}\n\n"
        f"**Findings:** {findings}\n\n"
        f"[View run in wandb]({run_summary['run_url']})"
    )


def main(repo_root: Path, slug: str, findings: str) -> dict:
    repo_root = Path(repo_root)
    entry = registry.load(repo_root, slug)
    run_summary = fetch_wandb_run.main(repo_root, slug)

    comment_body = render_comment(run_summary, findings)
    if entry.get("pr"):
        github.comment_on_pr(entry["pr"], comment_body)
    else:
        print(
            f"No PR yet for '{slug}' — skipping PR comment; registry/journal still updated."
        )

    status = "completed" if run_summary["state"] == "finished" else "running"
    entry["status"] = status
    entry["wandb"]["run_id"] = run_summary["run_id"]
    entry["wandb"]["run_url"] = run_summary["run_url"]
    entry["updated"] = datetime.date.today().isoformat()
    registry.save(repo_root, slug, entry)

    journal.append_note(repo_root, slug, note=findings, dated=entry["updated"])
    journal.set_status_line(repo_root, slug, status=status)

    return run_summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    parser.add_argument("--findings", required=True)
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    print(main(Path(args.repo_root), args.slug, args.findings))
