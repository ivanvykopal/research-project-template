"""Smoke tests for the model + supervised training loop."""

import torch

from {{ cookiecutter.package_name }}.data import build_datamodule
from {{ cookiecutter.package_name }}.model import build_model, extract_logits


def test_smoke_model_forward_returns_expected_shape(make_smoke_config):
    cfg = make_smoke_config
    model = build_model(cfg)
    x = torch.randn(4, cfg.model.input_dim)
    out = model(x)
    logits = extract_logits(out)
    assert logits.shape == (4, cfg.model.output_dim)


def test_smoke_training_reduces_loss(make_smoke_config):
    """A few optimizer steps on linearly-separable data must decrease loss."""
    cfg = make_smoke_config
    model = build_model(cfg)
    data = build_datamodule(cfg)
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(cfg.train.lr))
    loss_fn = torch.nn.CrossEntropyLoss()

    loader = data.train_dataloader()
    first_loss = None
    last_loss = None
    for step, batch in enumerate(loader):
        x, y = batch
        logits = extract_logits(model(x))
        loss = loss_fn(logits, y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if step == 0:
            first_loss = loss.item()
        last_loss = loss.item()
        if step >= 9:
            break

    assert first_loss is not None and last_loss is not None
    assert last_loss < first_loss, f"loss did not decrease: {first_loss:.4f} -> {last_loss:.4f}"
