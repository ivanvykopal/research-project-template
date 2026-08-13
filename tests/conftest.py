import subprocess
from pathlib import Path

import pytest

TEMPLATE_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def bake_context():
    return {
        "project_name": "Test Project",
        "author_name": "Test Author",
        "wandb_entity": "test-entity",
    }
