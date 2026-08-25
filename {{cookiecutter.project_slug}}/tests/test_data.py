"""Smoke tests for the data interface."""

from {{ cookiecutter.package_name }}.data import build_datamodule


def test_smoke_datamodule_returns_three_loaders(make_smoke_config):
    cfg = make_smoke_config
    dm = build_datamodule(cfg)
    assert dm.train_dataloader() is not None
    assert dm.val_dataloader() is not None
    assert dm.test_dataloader() is not None


def test_smoke_batches_have_expected_shapes(make_smoke_config):
    cfg = make_smoke_config
    dm = build_datamodule(cfg)
    batch = next(iter(dm.train_dataloader()))
    x, y = batch
    assert x.shape[1] == cfg.data.dim
    assert x.shape[0] <= cfg.data.batch_size
    assert y.dim() == 1
