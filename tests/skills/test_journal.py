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
