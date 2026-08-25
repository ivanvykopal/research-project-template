#!/usr/bin/env python3
"""Create a branch, registry entry, and journal stub for a new experiment variant.

Usage:
    python start_experiment.py --issue 12 --slug baseline-lr [--repo-root .]
"""

import argparse
import datetime
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _common import github, journal, registry


def _extract_hypothesis(body: str | None, title: str) -> str:
    """Extract the hypothesis from a structured issue body.

    Looks for a '## Hypothesis' section (written by the propose-experiment skill). Falls back to
    the first non-empty line of the body, then to the title, for backward compatibility with issues
    created manually.
    """
    if not body:
        return title
    lines = body.splitlines()
    for i, line in enumerate(lines):
        if line.strip().lower() == "## hypothesis":
            for next_line in lines[i + 1 :]:
                text = next_line.strip()
                if text and not text.startswith("<!--"):
                    return text
            break
    first_line = body.strip().splitlines()[0] if body.strip() else ""
    return first_line or title


def main(repo_root: Path, issue_number: int, slug: str) -> dict:
    repo_root = Path(repo_root)
    issue = github.get_issue(issue_number)
    full_slug = f"exp-{issue_number}-{slug}"
    branch = f"exp/{issue_number}-{slug}"

    result = subprocess.run(
        ["git", "checkout", "-b", branch], cwd=repo_root, capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"git checkout -b {branch} failed: {result.stderr.strip()}")

    today = datetime.date.today().isoformat()
    entry = {
        "slug": full_slug,
        "issue": issue_number,
        "branch": branch,
        "pr": None,
        "status": "planned",
        "hypothesis": _extract_hypothesis(issue["body"], issue["title"]),
        "wandb": {"project": os.environ.get("WANDB_PROJECT"), "run_id": None, "run_url": None},
        "journal_entry": f"docs/journal/{full_slug}.md",
        "created": today,
        "updated": today,
    }
    registry.save(repo_root, full_slug, entry)
    journal.create_stub(repo_root, full_slug, hypothesis=entry["hypothesis"], issue=issue_number)

    github.comment_on_issue(
        issue_number,
        f"Started experiment `{full_slug}` on branch `{branch}`. "
        f"Journal: `{entry['journal_entry']}`.",
    )
    return entry


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue", type=int, required=True)
    parser.add_argument("--slug", required=True, help="short kebab-case variant slug")
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    result = main(Path(args.repo_root), args.issue, args.slug)
    print(result)
