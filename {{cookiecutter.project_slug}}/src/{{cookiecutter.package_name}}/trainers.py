"""Training paradigm abstraction.

Three paradigms, dispatched by ``cfg.train.paradigm``:

- ``supervised`` (default) — standard optimizer/loss loop over a datamodule.
- ``rl`` — REINFORCE policy-gradient loop over an environment.
- ``eval-only`` — no training; the model is loaded from config (e.g. HuggingFace Hub)
  and evaluated directly by ``eval.py``.

Add your own paradigm by implementing the ``Trainer`` protocol and registering it in
``build_trainer()``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import torch
from omegaconf import DictConfig

from {{ cookiecutter.package_name }}.data import build_datamodule
from {{ cookiecutter.package_name }}.env import build_environment
from {{ cookiecutter.package_name }}.loggers import Logger
from {{ cookiecutter.package_name }}.model import extract_logits


@dataclass
class TrainingResult:
    """Returned by ``Trainer.fit()`` — enough for the entrypoint to log and print."""

    steps: int
    final_metric: float
    metric_name: str  # e.g. "train/loss" or "train/reward"


class Trainer(Protocol):
    def fit(self) -> TrainingResult: ...


class SupervisedTrainer:
    """Standard supervised training: iterate dataloader, compute loss, backprop."""

    def __init__(
        self,
        cfg: DictConfig,
        model: torch.nn.Module,
        data,
        logger: Logger,
        device: torch.device,
    ) -> None:
        self.cfg = cfg
        self.model = model
        self.data = data
        self.logger = logger
        self.device = device
        self.optimizer = torch.optim.AdamW(model.parameters(), lr=float(cfg.train.lr))
        self.loss_fn = torch.nn.CrossEntropyLoss()

    def fit(self) -> TrainingResult:
        max_steps = self.cfg.train.get("max_steps")
        step = 0
        running_loss = None
        for _ in range(self.cfg.train.epochs):
            for batch in self.data.train_dataloader():
                x, y = (b.to(self.device) for b in batch)
                logits = extract_logits(self.model(x))
                loss = self.loss_fn(logits, y)
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()
                running_loss = (
                    loss.item()
                    if running_loss is None
                    else 0.1 * loss.item() + 0.9 * running_loss
                )
                if step % 10 == 0:
                    self.logger.log_metrics({"train/loss": running_loss}, step=step)
                step += 1
                if max_steps is not None and step >= max_steps:
                    break
            if max_steps is not None and step >= max_steps:
                break
        return TrainingResult(steps=step, final_metric=running_loss, metric_name="train/loss")


class RLTrainer:
    """REINFORCE policy-gradient training over an environment.

    The model is a policy: ``obs -> action logits``. The environment provides
    ``reset()`` and ``step(action) -> (obs, reward, done)``. One episode = one
    environment rollout (may be multiple steps for sequential envs, one step for
    bandits).
    """

    def __init__(
        self,
        cfg: DictConfig,
        model: torch.nn.Module,
        env,
        logger: Logger,
        device: torch.device,
    ) -> None:
        self.cfg = cfg
        self.model = model
        self.env = env
        self.logger = logger
        self.device = device
        self.optimizer = torch.optim.AdamW(model.parameters(), lr=float(cfg.train.lr))

    def fit(self) -> TrainingResult:
        episodes = self.cfg.train.get("episodes", 200)
        running_reward = None
        for ep in range(episodes):
            obs = self.env.reset().to(self.device)
            done = False
            episode_reward = 0.0
            while not done:
                logits = self.model(obs.unsqueeze(0))
                dist = torch.distributions.Categorical(logits=logits)
                action = dist.sample()
                next_obs, reward, done = self.env.step(action.item())
                episode_reward += reward
                # REINFORCE: maximize expected reward
                loss = -dist.log_prob(action) * reward
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()
                obs = next_obs.to(self.device)
            running_reward = (
                episode_reward
                if running_reward is None
                else 0.1 * episode_reward + 0.9 * running_reward
            )
            if ep % 10 == 0:
                self.logger.log_metrics({"train/reward": running_reward}, step=ep)
        return TrainingResult(
            steps=episodes, final_metric=running_reward, metric_name="train/reward"
        )


def build_trainer(
    cfg: DictConfig, model: torch.nn.Module, logger: Logger, device: torch.device
) -> Trainer:
    """Dispatch on ``cfg.train.paradigm``. Returns a ready-to-fit Trainer."""
    paradigm = cfg.train.get("paradigm", "supervised")
    if paradigm == "supervised":
        data = build_datamodule(cfg)
        return SupervisedTrainer(cfg, model, data, logger, device)
    if paradigm == "rl":
        env = build_environment(cfg)
        return RLTrainer(cfg, model, env, logger, device)
    raise NotImplementedError(
        f"No trainer registered for paradigm={paradigm!r}. "
        f"Implement it in build_trainer()."
    )
