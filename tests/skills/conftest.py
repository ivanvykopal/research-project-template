import sys
from pathlib import Path

import pytest
from cookiecutter.main import cookiecutter

TEMPLATE_ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.fixture
def baked_project(tmp_path):
    output_dir = cookiecutter(
        str(TEMPLATE_ROOT),
        no_input=True,
        extra_context={
            "project_name": "Test Project",
            "author_name": "Test Author",
            "wandb_entity": "test-entity",
        },
        output_dir=str(tmp_path),
    )
    project_dir = Path(output_dir)
    skills_dir = project_dir / ".claude" / "skills"
    sys.path.insert(0, str(skills_dir))
    for skill_dir in skills_dir.iterdir():
        if skill_dir.is_dir() and skill_dir.name != "_common":
            sys.path.insert(0, str(skill_dir))
    yield project_dir
    sys.path.remove(str(skills_dir))
    for skill_dir in skills_dir.iterdir():
        if skill_dir.is_dir() and skill_dir.name != "_common":
            sys.path.remove(str(skill_dir))
    # drop any modules loaded from this baked project so the next test's fixture is isolated
    for name in list(sys.modules):
        if name == "_common" or name.startswith("_common."):
            del sys.modules[name]
