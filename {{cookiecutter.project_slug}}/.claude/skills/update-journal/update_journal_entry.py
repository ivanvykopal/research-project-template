#!/usr/bin/env python3
"""Append a dated note to a journal entry, optionally updating its status.

Usage:
    python update_journal_entry.py --slug exp-12-baseline-lr --note "..." [--status running]
"""

import argparse
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _common import journal, registry


def main(repo_root: Path, slug: str, note: str, status: str = None) -> None:
    repo_root = Path(repo_root)
    today = datetime.date.today().isoformat()
    journal.append_note(repo_root, slug, note=note, dated=today)

    if status:
        journal.set_status_line(repo_root, slug, status=status)
        entry = registry.load(repo_root, slug)
        entry["status"] = status
        entry["updated"] = today
        registry.save(repo_root, slug, entry)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    parser.add_argument("--note", required=True)
    parser.add_argument("--status", default=None, choices=["planned", "running", "completed", "abandoned"])
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    main(Path(args.repo_root), args.slug, args.note, args.status)
