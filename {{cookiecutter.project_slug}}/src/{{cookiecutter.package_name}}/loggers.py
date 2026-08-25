"""Pluggable experiment logger. W&B is optional; NoopLogger is the default.

Enable W&B in a config (``wandb.enabled: true``) AND set ``WANDB_API_KEY`` to use
``WandbLogger``. The training/eval loop always writes ``metrics.json`` locally
regardless of the logger backend, so results can be collected without a W&B
round-trip (see README "Results contract").
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Protocol


class Logger(Protocol):
    def log_metrics(self, metrics: dict, step: int = 0) -> None: ...
    def log_config(self, config: dict) -> None: ...
    def log_artifact(self, path: str | Path, name: str | None = None) -> None: ...
    def finish(self) -> None: ...


class NoopLogger:
    """Default backend — drops everything. Used by smoke runs and tests."""

    def log_metrics(self, metrics: dict, step: int = 0) -> None: ...
    def log_config(self, config: dict) -> None: ...
    def log_artifact(self, path: str | Path, name: str | None = None) -> None: ...
    def finish(self) -> None: ...


class WandbLogger:
    def __init__(self, config: dict, run_name: str | None = None) -> None:
        import wandb

        self._wandb = wandb
        self.run = wandb.init(
            project=config.get("wandb", {}).get("project"),
            entity=config.get("wandb", {}).get("entity") or None,
            name=run_name,
            config=config,
        )

    def log_metrics(self, metrics: dict, step: int = 0) -> None:
        self.run.log(metrics, step=step)

    def log_config(self, config: dict) -> None:
        self.run.config.update(config, allow_val_change=True)

    def log_artifact(self, path: str | Path, name: str | None = None) -> None:
        artifact = self._wandb.Artifact(name or Path(path).stem, type="checkpoint")
        artifact.add_file(str(path))
        self.run.log_artifact(artifact)

    def finish(self) -> None:
        self.run.finish()


def get_logger(config, run_name: str | None = None) -> Logger:
    """Return a ``WandbLogger`` if ``wandb.enabled`` and ``WANDB_API_KEY`` are set, else ``NoopLogger``."""
    wandb_cfg = config.wandb
    enabled = bool(wandb_cfg.get("enabled")) and bool(os.environ.get("WANDB_API_KEY"))
    if not enabled:
        return NoopLogger()
    try:
        from omegaconf import OmegaConf

        return WandbLogger(OmegaConf.to_container(config, resolve=True), run_name=run_name)
    except Exception as exc:  # pragma: no cover - degraded path, never fatal
        print(f"[logger] W&B init failed ({exc}); falling back to NoopLogger")
        return NoopLogger()
