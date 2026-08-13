class _FakeRun:
    id = "abc123"
    url = "https://wandb.ai/entity/proj/runs/abc123"
    state = "finished"
    summary = {"val_accuracy": 0.91, "train_loss": 0.12}
    config = {"lr": 0.0001}


def test_resolve_run_by_run_id(baked_project, mocker):
    from fetch_wandb_run import resolve_run

    fake_api = mocker.patch("fetch_wandb_run.wandb.Api")
    fake_api.return_value.run.return_value = _FakeRun()

    entry = {"wandb": {"project": "proj", "run_id": "abc123"}}
    run = resolve_run(entry, entity="ent")
    assert run.id == "abc123"
    fake_api.return_value.run.assert_called_once_with("ent/proj/abc123")


def test_resolve_run_by_latest_matching_branch(baked_project, mocker):
    from fetch_wandb_run import resolve_run

    fake_api = mocker.patch("fetch_wandb_run.wandb.Api")
    fake_api.return_value.runs.return_value = [_FakeRun()]

    entry = {"wandb": {"project": "proj", "run_id": None}, "branch": "exp/12-baseline-lr"}
    run = resolve_run(entry, entity="ent")
    assert run.id == "abc123"
    fake_api.return_value.runs.assert_called_once_with(
        "ent/proj", filters={"config.branch": "exp/12-baseline-lr"}
    )


def test_summarize_extracts_expected_fields():
    from fetch_wandb_run import summarize

    result = summarize(_FakeRun())
    assert result == {
        "run_id": "abc123",
        "run_url": "https://wandb.ai/entity/proj/runs/abc123",
        "state": "finished",
        "summary": {"val_accuracy": 0.91, "train_loss": 0.12},
        "config": {"lr": 0.0001},
    }
