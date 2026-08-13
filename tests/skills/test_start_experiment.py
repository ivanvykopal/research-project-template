import subprocess


def test_start_experiment_creates_branch_registry_and_journal(baked_project, mocker):
    from start_experiment import main

    mocker.patch(
        "_common.github.get_issue",
        return_value={"number": 12, "title": "Baseline LR", "body": "Try a lower LR", "url": "u"},
    )
    mock_comment = mocker.patch("_common.github.comment_on_issue")
    mock_run = mocker.patch("subprocess.run")
    mock_run.return_value.returncode = 0
    mock_run.return_value.stdout = ""
    mock_run.return_value.stderr = ""

    entry = main(baked_project, issue_number=12, slug="baseline-lr")

    assert entry["slug"] == "exp-12-baseline-lr"
    assert entry["issue"] == 12
    assert entry["branch"] == "exp/12-baseline-lr"
    assert entry["status"] == "planned"

    from _common import registry

    on_disk = registry.load(baked_project, "exp-12-baseline-lr")
    assert on_disk == entry

    journal_path = baked_project / "docs/journal/exp-12-baseline-lr.md"
    assert journal_path.exists()

    mock_comment.assert_called_once()
    git_calls = [c for c in mock_run.call_args_list if c[0][0][0] == "git"]
    assert any("checkout" in call[0][0] for call in git_calls)
