"""Environment interface for RL experiments.

Register environments by ``cfg.env.name``. The smoke environment is a contextual
bandit (one-step episodes) that a REINFORCE policy can learn in <200 episodes.
"""

from __future__ import annotations

from typing import Protocol

import torch
from omegaconf import DictConfig


class Environment(Protocol):
    """Minimal gym-like interface. ``step()`` returns (obs, reward, done)."""

    def reset(self) -> torch.Tensor: ...
    def step(self, action: int) -> tuple[torch.Tensor, float, bool]: ...


class BanditEnv:
    """Contextual bandit with a known-best action.

    Action 0 receives a fixed bonus, making it the optimal choice regardless of
    context. A REINFORCE policy should converge to always picking action 0, and
    the average reward should increase toward the bonus value.

    Episodes are one step: ``reset()`` gives a new context, ``step(action)``
    returns the reward and ``done=True``.
    """

    def __init__(self, dim: int, n_actions: int) -> None:
        self.dim = dim
        self.n_actions = n_actions
        self._weights = torch.randn(n_actions, dim)
        # Bias makes action 0 consistently better — the policy can learn this.
        self._bias = torch.zeros(n_actions)
        self._bias[0] = 1.0
        self._obs = torch.randn(dim)

    def reset(self) -> torch.Tensor:
        self._obs = torch.randn(self.dim)
        return self._obs

    def step(self, action: int) -> tuple[torch.Tensor, float, bool]:
        reward = float((self._obs @ self._weights[action]).item() + self._bias[action].item())
        self._obs = torch.randn(self.dim)
        return self._obs, reward, True  # one-step episodes


def build_environment(cfg: DictConfig) -> Environment:
    """Build an environment from ``cfg.env``. Add your own branches here."""
    name = cfg.env.name
    if name == "bandit":
        return BanditEnv(dim=cfg.env.dim, n_actions=cfg.env.n_actions)
    raise NotImplementedError(
        f"No environment registered for env.name={name!r}. "
        f"Implement it in build_environment()."
    )
