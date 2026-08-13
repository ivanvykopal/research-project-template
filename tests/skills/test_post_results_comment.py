def test_post_results_comment_updates_pr_registry_and_journal(baked_project, mocker):
    from _common import registry
    from post_results_comment import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": 34,
            "status": "running",
            "hypothesis": "A lower LR improves validation accuracy.",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )
    from _common.journal import create_stub

    create_stub(baked_project, "exp-12-baseline-lr", hypothesis="h", issue=12)

    mocker.patch(
        "post_results_comment.fetch_wandb_run.main",
        return_value={
            "run_id": "abc123",
            "run_url": "https://wandb.ai/ent/p/runs/abc123",
            "state": "finished",
            "summary": {"val_accuracy": 0.91},
            "config": {"lr": 0.0001},
        },
    )
    mock_comment = mocker.patch("_common.github.comment_on_pr")

    result = main(baked_project, slug="exp-12-baseline-lr", findings="Lower LR helped a bit.")

    assert result["run_id"] == "abc123"

    mock_comment.assert_called_once()
    comment_body = mock_comment.call_args.args[1] if len(mock_comment.call_args.args) > 1 else mock_comment.call_args.kwargs["body"]
    assert "val_accuracy" in comment_body
    assert "0.91" in str(comment_body)
    assert "Lower LR helped a bit." in comment_body
    assert "https://wandb.ai/ent/p/runs/abc123" in comment_body

    updated = registry.load(baked_project, "exp-12-baseline-lr")
    assert updated["status"] == "completed"
    assert updated["wandb"]["run_id"] == "abc123"

    journal_content = (baked_project / "docs/journal/exp-12-baseline-lr.md").read_text()
    assert "Lower LR helped a bit." in journal_content
    assert "**Status:** completed" in journal_content


def test_post_results_comment_does_not_mark_completed_when_run_crashed(baked_project, mocker, capsys):
    from _common import registry
    from post_results_comment import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": 34,
            "status": "running",
            "hypothesis": "A lower LR improves validation accuracy.",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )
    from _common.journal import create_stub

    create_stub(baked_project, "exp-12-baseline-lr", hypothesis="h", issue=12)

    mocker.patch(
        "post_results_comment.fetch_wandb_run.main",
        return_value={
            "run_id": "abc123",
            "run_url": "https://wandb.ai/ent/p/runs/abc123",
            "state": "crashed",
            "summary": {"val_accuracy": 0.5},
            "config": {"lr": 0.0001},
        },
    )
    mocker.patch("_common.github.comment_on_pr")

    main(baked_project, slug="exp-12-baseline-lr", findings="Run crashed partway through.")

    updated = registry.load(baked_project, "exp-12-baseline-lr")
    assert updated["status"] != "completed"
    assert updated["status"] == "running"

    journal_content = (baked_project / "docs/journal/exp-12-baseline-lr.md").read_text()
    assert "**Status:** completed" not in journal_content


def test_post_results_comment_does_not_mark_completed_when_run_still_running(baked_project, mocker):
    from _common import registry
    from post_results_comment import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": 34,
            "status": "running",
            "hypothesis": "A lower LR improves validation accuracy.",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )
    from _common.journal import create_stub

    create_stub(baked_project, "exp-12-baseline-lr", hypothesis="h", issue=12)

    mocker.patch(
        "post_results_comment.fetch_wandb_run.main",
        return_value={
            "run_id": "abc123",
            "run_url": "https://wandb.ai/ent/p/runs/abc123",
            "state": "running",
            "summary": {"val_accuracy": 0.5},
            "config": {"lr": 0.0001},
        },
    )
    mocker.patch("_common.github.comment_on_pr")

    main(baked_project, slug="exp-12-baseline-lr", findings="Still training.")

    updated = registry.load(baked_project, "exp-12-baseline-lr")
    assert updated["status"] != "completed"


def test_post_results_comment_skips_pr_comment_when_no_pr_yet(baked_project, mocker, capsys):
    from _common import registry
    from post_results_comment import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": None,
            "status": "running",
            "hypothesis": "A lower LR improves validation accuracy.",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )
    from _common.journal import create_stub

    create_stub(baked_project, "exp-12-baseline-lr", hypothesis="h", issue=12)

    mocker.patch(
        "post_results_comment.fetch_wandb_run.main",
        return_value={
            "run_id": "abc123",
            "run_url": "https://wandb.ai/ent/p/runs/abc123",
            "state": "finished",
            "summary": {"val_accuracy": 0.91},
            "config": {"lr": 0.0001},
        },
    )
    mock_comment = mocker.patch("_common.github.comment_on_pr")

    result = main(baked_project, slug="exp-12-baseline-lr", findings="Lower LR helped a bit.")

    assert result["run_id"] == "abc123"
    mock_comment.assert_not_called()

    captured = capsys.readouterr()
    assert "No PR yet for 'exp-12-baseline-lr'" in captured.out

    updated = registry.load(baked_project, "exp-12-baseline-lr")
    assert updated["status"] == "completed"
    assert updated["wandb"]["run_id"] == "abc123"

    journal_content = (baked_project / "docs/journal/exp-12-baseline-lr.md").read_text()
    assert "Lower LR helped a bit." in journal_content
    assert "**Status:** completed" in journal_content
