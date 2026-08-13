"""Thin subprocess wrappers around the `gh` CLI."""

import json
import subprocess


class GhError(RuntimeError):
    pass


def run_gh(args: list) -> str:
    try:
        result = subprocess.run(["gh"] + args, capture_output=True, text=True)
    except FileNotFoundError:
        raise GhError(
            "gh CLI not found on PATH — install it from https://cli.github.com/ "
            "and run `gh auth login`"
        )
    if result.returncode != 0:
        raise GhError(result.stderr.strip() or f"gh {' '.join(args)} failed")
    return result.stdout


def get_issue(issue_number: int) -> dict:
    output = run_gh(
        ["issue", "view", str(issue_number), "--json", "number,title,body,url"]
    )
    return json.loads(output)


def comment_on_issue(issue_number: int, body: str) -> None:
    run_gh(["issue", "comment", str(issue_number), "--body", body])


def _pr_view_by_url(url: str) -> dict:
    output = run_gh(["pr", "view", url, "--json", "number,url"])
    return json.loads(output)


def create_pr(title: str, body: str, base: str, head: str) -> dict:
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


def comment_on_pr(pr_number: int, body: str) -> None:
    run_gh(["pr", "comment", str(pr_number), "--body", body])


def get_pr(pr_number: int) -> dict:
    output = run_gh(
        ["pr", "view", str(pr_number), "--json", "number,url,state,merged,headRefName"]
    )
    return json.loads(output)
