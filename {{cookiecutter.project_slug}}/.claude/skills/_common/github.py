"""Thin wrappers around the `gh` CLI, falling back to PyGithub when `gh` isn't installed.

All public functions try `gh` first (no token management needed — it uses the user's
existing `gh auth login` session). If `gh` itself isn't on PATH, they fall back to
PyGithub, which requires `GITHUB_REPOSITORY` (e.g. "owner/repo") and `GITHUB_TOKEN" to be
set (see .env.example). Any other `gh` failure (auth error, bad args, etc.) is NOT
treated as "gh missing" — it's raised as-is so real failures aren't silently masked by a
fallback that would behave differently.
"""

import json
import os
import subprocess


class GhError(RuntimeError):
    pass


class GhNotFoundError(GhError):
    """Raised specifically when the `gh` CLI binary itself is not on PATH."""

    pass


def run_gh(args: list) -> str:
    try:
        result = subprocess.run(["gh"] + args, capture_output=True, text=True)
    except FileNotFoundError:
        raise GhNotFoundError(
            "gh CLI not found on PATH — install it from https://cli.github.com/ "
            "and run `gh auth login`"
        )
    if result.returncode != 0:
        raise GhError(result.stderr.strip() or f"gh {' '.join(args)} failed")
    return result.stdout


def _pygithub_repo():
    """Build a PyGithub Repository from GITHUB_REPOSITORY + GITHUB_TOKEN env vars.

    Checks the env vars before importing PyGithub, so a setup that always has `gh`
    available never needs PyGithub installed at all.
    """
    repo_full_name = os.environ.get("GITHUB_REPOSITORY")
    token = os.environ.get("GITHUB_TOKEN")
    if not repo_full_name or not token:
        raise GhError(
            "gh CLI is not available and the PyGithub fallback requires both "
            "GITHUB_REPOSITORY (e.g. 'owner/repo') and GITHUB_TOKEN to be set — see .env.example"
        )
    from github import Github  # PyGithub; only imported when the fallback is actually used

    return Github(token).get_repo(repo_full_name)


def get_issue(issue_number: int) -> dict:
    try:
        output = run_gh(
            ["issue", "view", str(issue_number), "--json", "number,title,body,url"]
        )
        return json.loads(output)
    except GhNotFoundError:
        issue = _pygithub_repo().get_issue(issue_number)
        return {
            "number": issue.number,
            "title": issue.title,
            "body": issue.body or "",
            "url": issue.html_url,
        }


def comment_on_issue(issue_number: int, body: str) -> None:
    try:
        run_gh(["issue", "comment", str(issue_number), "--body", body])
    except GhNotFoundError:
        _pygithub_repo().get_issue(issue_number).create_comment(body)

def create_issue(title: str, body: str, labels: list[str] | None = None) -> dict:
    """Create a GitHub issue. Returns {"number", "url"}."""
    args = ["issue", "create", "--title", title, "--body", body]
    if labels:
        args += ["--label", ",".join(labels)]
    try:
        url = run_gh(args).strip().splitlines()[-1]
        output = run_gh(["issue", "view", url, "--json", "number,url"])
        return json.loads(output)
    except GhNotFoundError:
        issue = _pygithub_repo().create_issue(
            title=title, body=body, labels=labels or []
        )
        return {"number": issue.number, "url": issue.html_url}


def _pr_view_by_url(url: str) -> dict:
    output = run_gh(["pr", "view", url, "--json", "number,url"])
    return json.loads(output)


def create_pr(title: str, body: str, base: str, head: str) -> dict:
    try:
        output = run_gh(
            [
                "pr",
                "create",
                "--title",
                title,
                "--body",
                body,
                "--base",
                base,
                "--head",
                head,
            ]
        )
        url = output.strip().splitlines()[-1]
        return _pr_view_by_url(url)
    except GhNotFoundError:
        pr = _pygithub_repo().create_pull(title=title, body=body, base=base, head=head)
        return {"number": pr.number, "url": pr.html_url}


def comment_on_pr(pr_number: int, body: str) -> None:
    try:
        run_gh(["pr", "comment", str(pr_number), "--body", body])
    except GhNotFoundError:
        _pygithub_repo().get_pull(pr_number).create_issue_comment(body)


def get_pr(pr_number: int) -> dict:
    try:
        output = run_gh(
            ["pr", "view", str(pr_number), "--json", "number,url,state,merged,headRefName"]
        )
        return json.loads(output)
    except GhNotFoundError:
        pr = _pygithub_repo().get_pull(pr_number)
        return {
            "number": pr.number,
            "url": pr.html_url,
            "state": "MERGED" if pr.merged else pr.state.upper(),
            "merged": pr.merged,
            "headRefName": pr.head.ref,
        }
