def test_create_stub_writes_file_and_index_row(baked_project):
    from _common import journal

    path = journal.create_stub(
        baked_project, "exp-001-baseline-lr", hypothesis="test hyp", issue=12
    )
    assert path.exists()
    content = path.read_text()
    assert "exp-001-baseline-lr" in content
    assert "test hyp" in content

    index = (baked_project / "docs/journal/README.md").read_text()
    assert "exp-001-baseline-lr" in index
    assert "_example.md" in index  # existing example row untouched


def test_append_note_and_set_status(baked_project):
    from _common import journal

    journal.create_stub(baked_project, "exp-002", hypothesis="h", issue=13)
    journal.append_note(baked_project, "exp-002", note="First observation", dated="2026-02-01")
    journal.set_status_line(baked_project, "exp-002", status="running")

    content = journal.stub_path(baked_project, "exp-002").read_text()
    assert "First observation" in content
    assert "2026-02-01" in content
    assert "**Status:** running" in content


def test_create_stub_adds_new_row_even_when_slug_matches_example_placeholder(baked_project):
    """Regression test for bug #1: the pre-baked _example.md placeholder row uses
    the literal slug 'exp-12-baseline-lr' in its Experiment column, purely for
    illustration, but its Link column points at _example.md — not at
    exp-12-baseline-lr.md. Calling create_stub with that exact slug must still
    add a genuine new row (identified by link target), not silently no-op just
    because that slug string already appears somewhere in the file."""
    from _common import journal

    index_before = (baked_project / "docs/journal/README.md").read_text()
    assert "_example.md" in index_before
    assert "exp-12-baseline-lr" in index_before  # placeholder uses this slug text

    journal.create_stub(baked_project, "exp-12-baseline-lr", hypothesis="real hyp", issue=99)

    index_after = (baked_project / "docs/journal/README.md").read_text()
    # the placeholder row is untouched
    assert "_example.md" in index_after
    # a new, genuine row linking to exp-12-baseline-lr.md was added
    assert "(exp-12-baseline-lr.md)" in index_after
    # there are now two distinct rows referencing this slug: the old placeholder
    # (linking to _example.md) and the new real one (linking to <slug>.md)
    real_row_lines = [
        line
        for line in index_after.splitlines()
        if line.strip().startswith("|") and "(exp-12-baseline-lr.md)" in line
    ]
    assert len(real_row_lines) == 1
    example_row_lines = [
        line for line in index_after.splitlines() if "_example.md" in line
    ]
    assert len(example_row_lines) == 1


def test_add_index_row_escapes_pipe_in_description(baked_project):
    """Regression test for bug #2: a '|' in the hypothesis/description must be
    escaped so it doesn't get interpreted as an extra table column separator."""
    from _common import journal

    journal.create_stub(
        baked_project, "exp-pipe", hypothesis="A | B causes issues", issue=50
    )

    index = (baked_project / "docs/journal/README.md").read_text()
    row_lines = [line for line in index.splitlines() if "exp-pipe" in line and line.strip().startswith("|")]
    assert len(row_lines) == 1
    row = row_lines[0]
    # the pipe from the description is escaped (backslash-pipe), not a raw
    # column separator
    assert "A \\| B causes issues" in row
    # the escaped pipe still leaves the row parseable as exactly 4 real columns
    match = journal._parse_row(row)
    assert match is not None
    assert match.group("target") == "exp-pipe.md"


def test_add_index_row_uses_only_first_line_of_multiline_description(baked_project):
    """A hypothesis with an embedded newline (e.g. from a YAML block scalar) must
    not inject a raw newline into the index table row — only the first line is
    used, keeping the row a single valid table line."""
    from _common import journal

    journal.create_stub(
        baked_project, "exp-multiline", hypothesis="Line one\nLine two", issue=51
    )

    index = (baked_project / "docs/journal/README.md").read_text()
    row_lines = [
        line for line in index.splitlines() if "exp-multiline" in line and line.strip().startswith("|")
    ]
    assert len(row_lines) == 1
    row = row_lines[0]
    assert "Line one" in row
    assert "Line two" not in row


def test_rebuild_index_uses_only_first_line_of_multiline_hypothesis(baked_project):
    """Regression test: rebuild_index must apply the same first-line-only
    sanitization as _add_index_row, so a multi-line hypothesis doesn't corrupt
    the markdown table."""
    from _common import journal, registry

    registry.save(
        baked_project,
        "exp-004",
        {
            "slug": "exp-004",
            "issue": 15,
            "branch": "exp/15-exp-004",
            "pr": None,
            "status": "planned",
            "hypothesis": "Line one\nLine two",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-004.md",
            "created": "2026-03-01",
            "updated": "2026-03-01",
        },
    )
    journal.create_stub(baked_project, "exp-004", hypothesis="Line one\nLine two", issue=15)

    journal.rebuild_index(baked_project)

    index = (baked_project / "docs/journal/README.md").read_text()
    row_lines = [
        line for line in index.splitlines() if "exp-004" in line and line.strip().startswith("|")
    ]
    assert len(row_lines) == 1
    assert "Line one" in row_lines[0]
    assert "Line two" not in row_lines[0]


def test_rebuild_index_lists_all_registry_entries(baked_project):
    from _common import journal, registry

    registry.save(
        baked_project,
        "exp-003",
        {
            "slug": "exp-003",
            "issue": 14,
            "branch": "exp/14-exp-003",
            "pr": None,
            "status": "planned",
            "hypothesis": "h3",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-003.md",
            "created": "2026-03-01",
            "updated": "2026-03-01",
        },
    )
    journal.create_stub(baked_project, "exp-003", hypothesis="h3", issue=14)

    journal.rebuild_index(baked_project)

    index = (baked_project / "docs/journal/README.md").read_text()
    assert "exp-003" in index
    assert "planned" in index
