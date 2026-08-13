from cookiecutter.main import cookiecutter
from pathlib import Path

from .conftest import TEMPLATE_ROOT


def test_bakes_expected_top_level_files(tmp_path, bake_context):
    output_dir = cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        extra_context=bake_context,
        output_dir=str(tmp_path),
    )
    project_dir = tmp_path / "test-project"
    assert str(project_dir) == output_dir
    assert (project_dir / "README.md").exists()
    content = (project_dir / "README.md").read_text()
    assert "Test Project" in content
    assert (project_dir / "AGENTS.md").exists()


def test_bakes_agents_and_env_files(tmp_path, bake_context):
    output_dir = cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        extra_context=bake_context,
        output_dir=str(tmp_path),
    )
    project_dir = Path(output_dir)
    for rel_path in ["AGENTS.md", "CLAUDE.md", ".env.example", ".gitignore", "requirements-skills.txt"]:
        assert (project_dir / rel_path).exists(), f"missing {rel_path}"
    agents_md = (project_dir / "AGENTS.md").read_text()
    for skill_name in [
        "start-experiment",
        "create-experiment-pr",
        "post-results-comment",
        "update-journal",
        "sync-experiment-status",
    ]:
        assert skill_name in agents_md


def test_bakes_templates_and_registry_docs(tmp_path, bake_context):
    output_dir = cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        extra_context=bake_context,
        output_dir=str(tmp_path),
    )
    project_dir = Path(output_dir)
    for rel_path in [
        ".github/ISSUE_TEMPLATE/experiment-proposal.md",
        ".github/PULL_REQUEST_TEMPLATE.md",
        "experiments/README.md",
        "experiments/_example.yaml",
        "docs/journal/README.md",
        "docs/journal/_example.md",
    ]:
        assert (project_dir / rel_path).exists(), f"missing {rel_path}"
    pr_template = (project_dir / ".github/PULL_REQUEST_TEMPLATE.md").read_text()
    for heading in ["## Hypothesis", "## What Changed", "## How to Run", "## Results", "## Journal Entry"]:
        assert heading in pr_template


def test_full_bake_has_all_skills_importable(tmp_path, bake_context):
    import sys

    output_dir = cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        extra_context=bake_context,
        output_dir=str(tmp_path),
    )
    project_dir = Path(output_dir)
    skills_dir = project_dir / ".claude" / "skills"
    expected_skills = {
        "start-experiment": "start_experiment",
        "create-experiment-pr": "create_experiment_pr",
        "post-results-comment": "post_results_comment",
        "update-journal": "update_journal_entry",
        "sync-experiment-status": "sync_experiment_status",
    }
    sys.path.insert(0, str(skills_dir))
    try:
        for skill_dir_name, module_name in expected_skills.items():
            skill_dir = skills_dir / skill_dir_name
            assert (skill_dir / "SKILL.md").exists()
            sys.path.insert(0, str(skill_dir))
            try:
                __import__(module_name)
            finally:
                sys.path.remove(str(skill_dir))
    finally:
        sys.path.remove(str(skills_dir))
        for name in list(sys.modules):
            if name in expected_skills.values() or name == "_common" or name.startswith("_common."):
                del sys.modules[name]
