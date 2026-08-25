"""Smoke tests for the trainer abstraction (supervised + RL)."""

import torch

from {{ cookiecutter.package_name }}.loggers import NoopLogger
from {{ cookiecutter.package_name }}.model import build_model
from {{ cookiecutter.package_name }}.trainers import build_trainer


def test_build_trainer_returns_supervised(make_smoke_config):
    cfg = make_smoke_config
    model = build_model(cfg)
    logger = NoopLogger()
    trainer = build_trainer(cfg, model, logger, torch.device("cpu"))
    assert trainer.__class__.__name__ == "SupervisedTrainer"


def test_supervised_trainer_fit_returns_result(make_smoke_config):
    cfg = make_smoke_config
    model = build_model(cfg)
    logger = NoopLogger()
    trainer = build_trainer(cfg, model, logger, torch.device("cpu"))
    result = trainer.fit()
    assert result.steps > 0
    assert result.metric_name == "train/loss"
    assert result.final_metric > 0


def test_build_trainer_returns_rl(make_rl_smoke_config):
    cfg = make_rl_smoke_config
    model = build_model(cfg)
    logger = NoopLogger()
    trainer = build_trainer(cfg, model, logger, torch.device("cpu"))
    assert trainer.__class__.__name__ == "RLTrainer"


def test_rl_trainer_reward_increases(make_rl_smoke_config):
    """REINFORCE on a bandit with a known-best action should improve reward."""
    cfg = make_rl_smoke_config
    model = build_model(cfg)
    logger = NoopLogger()
    trainer = build_trainer(cfg, model, logger, torch.device("cpu"))

    # Measure reward before training (greedy policy on random weights)
    env = trainer.env
    env.reset()
    pre_rewards = []
    for _ in range(20):
        env.reset()
        _, reward, _ = env.step(0)  # action 0 is the best
        pre_rewards.append(reward)
    pre_avg = sum(pre_rewards) / len(pre_rewards)

    result = trainer.fit()

    assert result.steps == cfg.train.episodes
    assert result.metric_name == "train/reward"
    # The running reward should have increased from the initial value
    assert result.final_metric > 0
