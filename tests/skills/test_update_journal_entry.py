def test_update_journal_entry_appends_note_and_optionally_updates_status(baked_project):
    from _common import journal, registry
    from update_journal_entry import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": None,
            "status": "planned",
            "hypothesis": "h",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )
    journal.create_stub(baked_project, "exp-12-baseline-lr", hypothesis="h", issue=12)

    main(baked_project, slug="exp-12-baseline-lr", note="Started the run, looks stable so far.", status="running")

    content = (baked_project / "docs/journal/exp-12-baseline-lr.md").read_text()
    assert "Started the run, looks stable so far." in content
    assert "**Status:** running" in content

    entry = registry.load(baked_project, "exp-12-baseline-lr")
    assert entry["status"] == "running"


def test_update_journal_entry_without_status_change(baked_project):
    from _common import journal, registry
    from update_journal_entry import main

    registry.save(
        baked_project,
        "exp-13",
        {
            "slug": "exp-13",
            "issue": 13,
            "branch": "exp/13-exp-13",
            "pr": None,
            "status": "planned",
            "hypothesis": "h",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-13.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )
    journal.create_stub(baked_project, "exp-13", hypothesis="h", issue=13)

    main(baked_project, slug="exp-13", note="Just a note.")

    entry = registry.load(baked_project, "exp-13")
    assert entry["status"] == "planned"
