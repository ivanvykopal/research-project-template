def test_sync_flags_and_fixes_status_drift(baked_project, mocker):
    from _common import registry, journal
    from sync_experiment_status import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": 34,
            "status": "running",
            "hypothesis": "h",
            "wandb": {"project": "p", "run_id": "abc123", "run_url": "u"},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )
    journal.create_stub(baked_project, "exp-12-baseline-lr", hypothesis="h", issue=12)

    mocker.patch(
        "_common.github.get_pr",
        return_value={"number": 34, "url": "u", "state": "MERGED", "merged": True, "headRefName": "exp/12-baseline-lr"},
    )

    reports = main(baked_project)

    assert len(reports) == 1
    report = reports[0]
    assert report["slug"] == "exp-12-baseline-lr"
    assert "PR merged but registry status was 'running'" in report["drift"]
    assert "set status to 'completed'" in " ".join(report["fixed"])

    updated = registry.load(baked_project, "exp-12-baseline-lr")
    assert updated["status"] == "completed"


def test_sync_reports_no_drift_for_healthy_experiment(baked_project, mocker):
    from _common import registry
    from sync_experiment_status import main

    registry.save(
        baked_project,
        "exp-13-healthy",
        {
            "slug": "exp-13-healthy",
            "issue": 13,
            "branch": "exp/13-healthy",
            "pr": None,
            "status": "planned",
            "hypothesis": "h",
            "wandb": None,
            "journal_entry": "docs/journal/exp-13-healthy.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )

    mock_get_pr = mocker.patch("_common.github.get_pr")

    reports = main(baked_project)

    assert reports == [{"slug": "exp-13-healthy", "drift": [], "fixed": []}]
    mock_get_pr.assert_not_called()


def test_sync_skips_example_file(baked_project, mocker):
    from sync_experiment_status import main

    mocker.patch("_common.github.get_pr")
    reports = main(baked_project)
    assert reports == []
