"""Smoke tests for the environment interface."""

from {{ cookiecutter.package_name }}.env import build_environment


def test_bandit_env_reset_returns_observation(make_rl_smoke_config):
    cfg = make_rl_smoke_config
    env = build_environment(cfg)
    obs = env.reset()
    assert obs.shape == (cfg.env.dim,)


def test_bandit_env_step_returns_triple(make_rl_smoke_config):
    cfg = make_rl_smoke_config
    env = build_environment(cfg)
    env.reset()
    obs, reward, done = env.step(0)
    assert obs.shape == (cfg.env.dim,)
    assert isinstance(reward, float)
    assert done is True  # one-step episodes
