"""Dataset / dataloader interface. Register datasets by ``config.data.name``."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import torch
from omegaconf import DictConfig
from torch.utils.data import DataLoader, TensorDataset


class DataModule(Protocol):
    def train_dataloader(self) -> DataLoader: ...
    def val_dataloader(self) -> DataLoader: ...
    def test_dataloader(self) -> DataLoader: ...


@dataclass
class SimpleDataModule:
    """Holds three pre-built loaders. Handy for tiny/smoke datasets."""

    train: DataLoader
    val: DataLoader
    test: DataLoader

    def train_dataloader(self) -> DataLoader:
        return self.train

    def val_dataloader(self) -> DataLoader:
        return self.val

    def test_dataloader(self) -> DataLoader:
        return self.test


def _linearly_separable_loader(n: int, dim: int, batch_size: int) -> DataLoader:
    x = torch.randn(n, dim)
    y = (x[:, 0] > 0).long()  # learnable by a linear model — smoke loss decreases
    return DataLoader(TensorDataset(x, y), batch_size=batch_size, shuffle=True)


def build_datamodule(cfg: DictConfig) -> DataModule:
    """Build a DataModule from ``cfg.data``. Add your own branches here."""
    name = cfg.data.name
    if name == "smoke":
        dim = cfg.data.dim
        batch_size = cfg.data.batch_size
        return SimpleDataModule(
            train=_linearly_separable_loader(64, dim, batch_size),
            val=_linearly_separable_loader(16, dim, batch_size),
            test=_linearly_separable_loader(32, dim, batch_size),
        )
    raise NotImplementedError(
        f"No datamodule registered for data.name={name!r}. Implement it in build_datamodule()."
    )
