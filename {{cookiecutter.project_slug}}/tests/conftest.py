"""Pytest configuration for the generated project's tests."""

import pytest
from omegaconf import OmegaConf


@pytest.fixture
def make_smoke_config():
    """Build a minimal DictConfig mirroring configs/experiment/smoke.yaml."""
    return OmegaConf.create(
        {
            "run": {"name": "smoke", "seed": 0, "output_dir": "runs/smoke"},
            "wandb": {"enabled": False, "project": "test", "entity": "test"},
            "model": {"source": "scratch", "name": "smoke", "input_dim": 8, "output_dim": 2},
            "data": {"name": "smoke", "dim": 8, "batch_size": 16},
            "train": {
                "paradigm": "supervised",
                "name": "smoke",
                "epochs": 1,
                "lr": 1e-2,
                "max_steps": 50,
            },
        }
    )


@pytest.fixture
def make_rl_smoke_config():
    """Build a minimal DictConfig mirroring configs/experiment/rl-smoke.yaml."""
    return OmegaConf.create(
        {
            "run": {"name": "rl-smoke", "seed": 0, "output_dir": "runs/rl-smoke"},
            "wandb": {"enabled": False, "project": "test", "entity": "test"},
            "model": {"source": "scratch", "name": "smoke", "input_dim": 8, "output_dim": 4},
            "env": {"name": "bandit", "dim": 8, "n_actions": 4},
            "train": {
                "paradigm": "rl",
                "name": "rl-smoke",
                "lr": 1e-2,
                "episodes": 200,
                "eval_episodes": 20,
            },
        }
    )
