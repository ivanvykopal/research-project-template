"""Create/update journal entries and rebuild the journal index table."""

import re
from pathlib import Path
from typing import Optional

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
        f"**Status:** planned  \n"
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
    content = re.sub(r"\*\*Status:\*\* \S+( *)", lambda m: f"**Status:** {status}{m.group(1)}", content, count=1)
    path.write_text(content)
    _update_index_status(repo_root, slug, status)


_ROW_PATTERN = re.compile(
    r"^\|(?P<slug>[^|]*)\|(?P<status>[^|]*)\|(?P<desc>.*)\|\s*"
    r"\[(?P<link_text>[^\]]*)\]\((?P<target>[^)]+)\)\s*\|\s*$"
)


def _parse_row(line: str) -> Optional[re.Match]:
    """Parse a markdown table data row, returning the match object or None.

    Anchored on the link cell at the end of the line rather than a naive
    ``str.split("|")`` on the whole row, so an escaped ``\\|`` inside the
    description cell doesn't shift the slug/status columns.
    """
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    return _ROW_PATTERN.match(stripped)


def _row_link_target(line: str) -> Optional[str]:
    """Return the file the row's Link cell points to (e.g. 'exp-003.md'), or None.

    Identity for a given slug is determined by the *link target*, not the
    Experiment/slug cell text: the repo's `_example.md` placeholder row uses
    a real experiment slug in its slug column (e.g. ``exp-12-baseline-lr``)
    purely for illustration, while its link still points at `_example.md`.
    Treating that placeholder as "already registered" for the real slug
    would make `create_stub` silently skip adding a genuine index row.
    """
    match = _parse_row(line)
    if match is None:
        return None
    return match.group("target").strip()


def _escape_cell(text: str) -> str:
    return text.replace("|", "\\|")


def _build_row(slug: str, status: str, description: str) -> str:
    """Build a single journal index table row.

    Single source of truth for row formatting, used by both ``_add_index_row``
    and ``rebuild_index`` so they can never diverge. The description is
    reduced to its first line before truncation/escaping so an embedded
    newline (e.g. from a YAML block scalar hypothesis) can't corrupt the
    markdown table by injecting a raw line break into a table row.
    """
    target = f"{slug}.md"
    short_description = _escape_cell(description.strip().splitlines()[0][:80])
    return f"| {slug} | {status} | {short_description} | [{target}]({target}) |\n"


def _add_index_row(repo_root: Path, slug: str, status: str, description: str) -> None:
    index_path = Path(repo_root) / INDEX_PATH
    text = index_path.read_text()
    target = f"{slug}.md"
    for line in text.splitlines():
        if _row_link_target(line) == target:
            return
    row = _build_row(slug, status, description)
    index_path.write_text(text.rstrip("\n") + "\n" + row)


def _update_index_status(repo_root: Path, slug: str, status: str) -> None:
    index_path = Path(repo_root) / INDEX_PATH
    target = f"{slug}.md"
    lines = index_path.read_text().splitlines(keepends=True)
    for i, line in enumerate(lines):
        if _row_link_target(line) != target:
            continue
        match = _parse_row(line)
        rebuilt = (
            f"|{match.group('slug')}| {status} |{match.group('desc')}"
            f"|[{match.group('link_text')}]({match.group('target')})|\n"
        )
        lines[i] = rebuilt
    index_path.write_text("".join(lines))


def rebuild_index(repo_root: Path) -> None:
    experiments_dir = Path(repo_root) / "experiments"
    rows = []
    for yaml_file in sorted(experiments_dir.glob("*.yaml")):
        if yaml_file.stem.startswith("_"):
            continue
        entry = registry.load(repo_root, yaml_file.stem)
        rows.append(_build_row(entry["slug"], entry["status"], entry["hypothesis"]))
    index_path = Path(repo_root) / INDEX_PATH
    existing = index_path.read_text()
    header_start = existing.find(INDEX_HEADER)
    if header_start == -1:
        raise RuntimeError(
            "journal README.md header not found or drifted from expected format"
        )
    header_end = header_start + len(INDEX_HEADER)
    preamble = existing[:header_end]
    example_rows = [
        line for line in existing[header_end:].splitlines(keepends=True) if "_example.md" in line
    ]
    index_path.write_text(preamble + "".join(example_rows) + "".join(rows))
