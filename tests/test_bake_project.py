from cookiecutter.main import cookiecutter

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
