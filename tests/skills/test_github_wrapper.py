import json

import pytest


def test_run_gh_returns_stdout(baked_project, mocker):
    from _common import github

    mock_run = mocker.patch("subprocess.run")
    mock_run.return_value.returncode = 0
    mock_run.return_value.stdout = "hello\n"
    mock_run.return_value.stderr = ""

    result = github.run_gh(["issue", "view", "12"])
    assert result == "hello\n"
    mock_run.assert_called_once()
    assert mock_run.call_args[0][0][0] == "gh"


def test_run_gh_raises_on_failure(baked_project, mocker):
    from _common import github

    mock_run = mocker.patch("subprocess.run")
    mock_run.return_value.returncode = 1
    mock_run.return_value.stdout = ""
    mock_run.return_value.stderr = "not found"

    with pytest.raises(github.GhError, match="not found"):
        github.run_gh(["issue", "view", "999"])


def test_run_gh_raises_clear_error_when_gh_not_on_path(baked_project, mocker):
    from _common import github

    mocker.patch("subprocess.run", side_effect=FileNotFoundError())

    with pytest.raises(github.GhError, match="gh CLI not found on PATH"):
        github.run_gh(["issue", "view", "12"])


def test_get_issue_parses_json(baked_project, mocker):
    from _common import github

    payload = {"number": 12, "title": "Baseline LR", "body": "Try a lower LR", "url": "https://x/12"}
    mocker.patch("_common.github.run_gh", return_value=json.dumps(payload))

    issue = github.get_issue(12)
    assert issue == payload


def test_create_pr_parses_json(baked_project, mocker):
    from _common import github

    mocker.patch(
        "_common.github.run_gh",
        return_value="https://github.com/org/repo/pull/34\n",
    )
    mocker.patch("_common.github._pr_view_by_url", return_value={"number": 34, "url": "https://github.com/org/repo/pull/34"})

    pr = github.create_pr(title="t", body="b", base="main", head="exp/12-x")
    assert pr["number"] == 34
