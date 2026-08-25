"""Model construction interface.

Two model sources, dispatched by ``cfg.model.source``:

- ``scratch`` (default) — build a model from code, registered by ``model.name``.
- ``hf`` — load a pre-trained model from HuggingFace Hub (requires the ``[hf]``
  extra: ``pip install -e ".[hf]"``). Task type selected by ``model.task``.

``extract_logits()`` normalises model outputs so the training/eval loops work
with both raw ``nn.Module`` (returns a tensor) and HF models (returns an object
with ``.logits``).
"""

from __future__ import annotations

import torch
from omegaconf import DictConfig


def extract_logits(output: torch.Tensor | object) -> torch.Tensor:
    """Extract logits from a model output.

    Raw ``nn.Module`` returns a tensor; HF models return objects with ``.logits``.
    """
    return output.logits if hasattr(output, "logits") else output


def build_model(cfg: DictConfig) -> torch.nn.Module:
    """Construct a model from ``cfg.model``.

    For ``source: scratch``: dispatch on ``model.name`` — add your own branches.
    For ``source: hf``: load from HuggingFace Hub by ``model.name`` (model ID)
    and ``model.task`` (classification | causal-lm | base).
    """
    source = cfg.model.get("source", "scratch")
    if source == "scratch":
        return _build_from_scratch(cfg.model)
    if source == "hf":
        return _load_hf_model(cfg.model)
    raise NotImplementedError(f"Unknown model.source={source!r}.")


def _build_from_scratch(model_cfg: DictConfig) -> torch.nn.Module:
    name = model_cfg.name
    if name == "smoke":
        return torch.nn.Linear(model_cfg.input_dim, model_cfg.output_dim)
    raise NotImplementedError(
        f"No model registered for model.name={name!r}. "
        f"Implement it in _build_from_scratch()."
    )


def _load_hf_model(model_cfg: DictConfig) -> torch.nn.Module:
    """Load a pre-trained model from HuggingFace Hub."""
    from transformers import (
        AutoModel,
        AutoModelForCausalLM,
        AutoModelForSequenceClassification,
    )

    task = model_cfg.get("task", "base")
    name = model_cfg.name  # HF model ID, e.g. "bert-base-uncased"
    if task == "classification":
        return AutoModelForSequenceClassification.from_pretrained(
            name, num_labels=model_cfg.get("num_labels", 2)
        )
    if task == "causal-lm":
        return AutoModelForCausalLM.from_pretrained(name)
    if task == "base":
        return AutoModel.from_pretrained(name)
    raise NotImplementedError(
        f"Unknown HF model.task={task!r}. Use: classification | causal-lm | base."
    )
