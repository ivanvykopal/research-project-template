import json
import os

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

    with pytest.raises(github.GhNotFoundError, match="gh CLI not found on PATH"):
        github.run_gh(["issue", "view", "12"])


def test_pygithub_repo_raises_clear_error_without_env_vars(baked_project, mocker):
    from _common import github

    mocker.patch.dict(os.environ, {}, clear=True)

    with pytest.raises(github.GhError, match="GITHUB_REPOSITORY"):
        github._pygithub_repo()


def test_get_issue_falls_back_to_pygithub_when_gh_not_found(baked_project, mocker):
    from _common import github

    mocker.patch("subprocess.run", side_effect=FileNotFoundError())
    fake_issue = mocker.Mock(number=12, title="Baseline LR", body="Try a lower LR", html_url="https://x/12")
    fake_repo = mocker.Mock()
    fake_repo.get_issue.return_value = fake_issue
    mocker.patch("_common.github._pygithub_repo", return_value=fake_repo)

    issue = github.get_issue(12)
    assert issue == {
        "number": 12,
        "title": "Baseline LR",
        "body": "Try a lower LR",
        "url": "https://x/12",
    }
    fake_repo.get_issue.assert_called_once_with(12)


def test_comment_on_issue_falls_back_to_pygithub_when_gh_not_found(baked_project, mocker):
    from _common import github

    mocker.patch("subprocess.run", side_effect=FileNotFoundError())
    fake_issue = mocker.Mock()
    fake_repo = mocker.Mock()
    fake_repo.get_issue.return_value = fake_issue
    mocker.patch("_common.github._pygithub_repo", return_value=fake_repo)

    github.comment_on_issue(12, "hello")
    fake_issue.create_comment.assert_called_once_with("hello")


def test_create_pr_falls_back_to_pygithub_when_gh_not_found(baked_project, mocker):
    from _common import github

    mocker.patch("subprocess.run", side_effect=FileNotFoundError())
    fake_pr = mocker.Mock(number=34, html_url="https://github.com/org/repo/pull/34")
    fake_repo = mocker.Mock()
    fake_repo.create_pull.return_value = fake_pr
    mocker.patch("_common.github._pygithub_repo", return_value=fake_repo)

    pr = github.create_pr(title="t", body="b", base="main", head="exp/12-x")
    assert pr == {"number": 34, "url": "https://github.com/org/repo/pull/34"}
    fake_repo.create_pull.assert_called_once_with(title="t", body="b", base="main", head="exp/12-x")


def test_comment_on_pr_falls_back_to_pygithub_when_gh_not_found(baked_project, mocker):
    from _common import github

    mocker.patch("subprocess.run", side_effect=FileNotFoundError())
    fake_pr = mocker.Mock()
    fake_repo = mocker.Mock()
    fake_repo.get_pull.return_value = fake_pr
    mocker.patch("_common.github._pygithub_repo", return_value=fake_repo)

    github.comment_on_pr(34, "results here")
    fake_pr.create_issue_comment.assert_called_once_with("results here")


def test_get_pr_falls_back_to_pygithub_when_gh_not_found(baked_project, mocker):
    from _common import github

    mocker.patch("subprocess.run", side_effect=FileNotFoundError())
    fake_pr = mocker.Mock(
        number=34,
        html_url="https://github.com/org/repo/pull/34",
        merged=True,
        state="closed",
    )
    fake_pr.head.ref = "exp/12-baseline-lr"
    fake_repo = mocker.Mock()
    fake_repo.get_pull.return_value = fake_pr
    mocker.patch("_common.github._pygithub_repo", return_value=fake_repo)

    pr = github.get_pr(34)
    assert pr == {
        "number": 34,
        "url": "https://github.com/org/repo/pull/34",
        "state": "MERGED",
        "merged": True,
        "headRefName": "exp/12-baseline-lr",
    }


def test_get_pr_falls_back_to_pygithub_unmerged_state(baked_project, mocker):
    from _common import github

    mocker.patch("subprocess.run", side_effect=FileNotFoundError())
    fake_pr = mocker.Mock(
        number=35,
        html_url="https://github.com/org/repo/pull/35",
        merged=False,
        state="open",
    )
    fake_pr.head.ref = "exp/13-other"
    fake_repo = mocker.Mock()
    fake_repo.get_pull.return_value = fake_pr
    mocker.patch("_common.github._pygithub_repo", return_value=fake_repo)

    pr = github.get_pr(35)
    assert pr["state"] == "OPEN"
    assert pr["merged"] is False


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
