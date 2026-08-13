"""Create/update journal entries and rebuild the journal index table."""

import re
from pathlib import Path

from _common import registry

JOURNAL_DIR = "docs/journal"
INDEX_PATH = f"{JOURNAL_DIR}/README.md"
INDEX_HEADER = "| Experiment | Status | Description | Link |\n|---|---|---|---|\n"


def stub_path(repo_root: Path, slug: str) -> Path:
    return Path(repo_root) / JOURNAL_DIR / f"{slug}.md"


def create_stub(repo_root: Path, slug: str, hypothesis: str, issue: int) -> Path:
    path = stub_path(repo_root, slug)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"# {slug}\n\n"
        f"**Status:** planned\n"
        f"**Issue:** #{issue} · **PR:** _none yet_ · **wandb:** _no run yet_\n\n"
        f"## Context\n\n{hypothesis}\n\n"
        f"## What we tried\n\n_Pending._\n\n"
        f"## Key implementation notes\n\n_Pending._\n\n"
        f"## Result summary\n\n_Pending — filled in once the wandb run completes._\n\n"
        f"## Takeaway / next step\n\n_Pending._\n"
    )
    _add_index_row(repo_root, slug, status="planned", description=hypothesis)
    return path


def append_note(repo_root: Path, slug: str, note: str, dated: str) -> None:
    path = stub_path(repo_root, slug)
    with path.open("a") as f:
        f.write(f"\n_{dated}:_ {note}\n")


def set_status_line(repo_root: Path, slug: str, status: str) -> None:
    path = stub_path(repo_root, slug)
    content = path.read_text()
    content = re.sub(r"\*\*Status:\*\* \S+", f"**Status:** {status}", content, count=1)
    path.write_text(content)
    _update_index_status(repo_root, slug, status)


def _add_index_row(repo_root: Path, slug: str, status: str, description: str) -> None:
    index_path = Path(repo_root) / INDEX_PATH
    text = index_path.read_text()
    if f"| {slug} " in text:
        return
    short_description = description.strip().splitlines()[0][:80]
    row = f"| {slug} | {status} | {short_description} | [{JOURNAL_DIR.split('/')[-1]}/{slug}.md]({slug}.md) |\n"
    index_path.write_text(text.rstrip("\n") + "\n" + row)


def _update_index_status(repo_root: Path, slug: str, status: str) -> None:
    index_path = Path(repo_root) / INDEX_PATH
    lines = index_path.read_text().splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith(f"| {slug} "):
            cells = line.strip().split("|")
            cells[2] = f" {status} "
            lines[i] = "|".join(cells) + "\n"
    index_path.write_text("".join(lines))


def rebuild_index(repo_root: Path) -> None:
    experiments_dir = Path(repo_root) / "experiments"
    rows = []
    for yaml_file in sorted(experiments_dir.glob("*.yaml")):
        if yaml_file.stem.startswith("_"):
            continue
        entry = registry.load(repo_root, yaml_file.stem)
        rows.append(
            f"| {entry['slug']} | {entry['status']} | {entry['hypothesis'][:80]} | "
            f"[{entry['slug']}.md]({entry['slug']}.md) |\n"
        )
    index_path = Path(repo_root) / INDEX_PATH
    existing = index_path.read_text()
    header_end = existing.find(INDEX_HEADER) + len(INDEX_HEADER)
    preamble = existing[:header_end]
    example_rows = [
        line for line in existing[header_end:].splitlines(keepends=True) if "_example.md" in line
    ]
    index_path.write_text(preamble + "".join(example_rows) + "".join(rows))
