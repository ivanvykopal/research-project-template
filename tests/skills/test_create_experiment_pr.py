from pathlib import Path


def test_create_experiment_pr_cli_default_base_reads_env_var(baked_project, mocker, monkeypatch):
    """DEFAULT_BRANCH env var should flow through to the CLI's --base default
    when the script is invoked without --base."""
    import runpy
    import sys

    sys.modules.pop("create_experiment_pr", None)
    monkeypatch.setenv("DEFAULT_BRANCH", "develop")

    from _common import registry

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": None,
            "status": "planned",
            "hypothesis": "A lower LR improves validation accuracy.",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )

    mock_create_pr = mocker.patch(
        "_common.github.create_pr",
        return_value={"number": 34, "url": "https://github.com/org/repo/pull/34"},
    )

    skill_dir = [p for p in sys.path if p.endswith("create-experiment-pr")][0]
    script_path = str(Path(skill_dir) / "create_experiment_pr.py")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "create_experiment_pr.py",
            "--slug",
            "exp-12-baseline-lr",
            "--what-changed",
            "x",
            "--how-to-run",
            "y",
            "--repo-root",
            str(baked_project),
        ],
    )
    runpy.run_path(script_path, run_name="__main__")

    assert mock_create_pr.call_args.kwargs["base"] == "develop"


def test_create_experiment_pr_fills_template_and_updates_registry(baked_project, mocker):
    from _common import registry
    from create_experiment_pr import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": None,
            "status": "planned",
            "hypothesis": "A lower LR improves validation accuracy.",
            "wandb": {"project": "p", "run_id": None, "run_url": None},
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )

    mocker.patch(
        "_common.github.create_pr",
        return_value={"number": 34, "url": "https://github.com/org/repo/pull/34"},
    )

    pr = main(
        baked_project,
        slug="exp-12-baseline-lr",
        what_changed="Lowered the learning rate from 1e-3 to 1e-4.",
        how_to_run="python train.py --lr 1e-4",
    )

    assert pr["number"] == 34

    from _common.github import create_pr as _  # noqa: F401
    import create_experiment_pr

    call_kwargs = create_experiment_pr.github.create_pr.call_args
    body = call_kwargs.kwargs.get("body") or call_kwargs.args[1]
    assert "A lower LR improves validation accuracy." in body
    assert "Lowered the learning rate" in body
    assert "python train.py --lr 1e-4" in body
    assert "Pending" in body  # Results still pending
    assert "docs/journal/exp-12-baseline-lr.md" in body
    assert "Relates to #12" in body

    updated = registry.load(baked_project, "exp-12-baseline-lr")
    assert updated["pr"] == 34


def test_create_experiment_pr_shows_run_url_when_already_set(baked_project, mocker):
    import sys

    # Avoid picking up a create_experiment_pr module cached from a previous test's
    # baked_project (which would hold a stale reference to an already torn-down
    # _common.github module, bypassing this test's mock).
    sys.modules.pop("create_experiment_pr", None)

    from _common import registry
    from create_experiment_pr import main

    registry.save(
        baked_project,
        "exp-12-baseline-lr",
        {
            "slug": "exp-12-baseline-lr",
            "issue": 12,
            "branch": "exp/12-baseline-lr",
            "pr": None,
            "status": "planned",
            "hypothesis": "A lower LR improves validation accuracy.",
            "wandb": {
                "project": "p",
                "run_id": "abc123",
                "run_url": "https://wandb.ai/ent/proj/runs/abc123",
            },
            "journal_entry": "docs/journal/exp-12-baseline-lr.md",
            "created": "2026-01-01",
            "updated": "2026-01-01",
        },
    )

    mocker.patch(
        "_common.github.create_pr",
        return_value={"number": 34, "url": "https://github.com/org/repo/pull/34"},
    )

    main(
        baked_project,
        slug="exp-12-baseline-lr",
        what_changed="Lowered the learning rate from 1e-3 to 1e-4.",
        how_to_run="python train.py --lr 1e-4",
    )

    import create_experiment_pr

    call_kwargs = create_experiment_pr.github.create_pr.call_args
    body = call_kwargs.kwargs.get("body") or call_kwargs.args[1]
    assert "Run: https://wandb.ai/ent/proj/runs/abc123" in body
    assert "Pending" not in body
