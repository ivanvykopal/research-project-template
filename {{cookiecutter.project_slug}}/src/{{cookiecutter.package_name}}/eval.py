"""Evaluation entrypoint.

Run::

    python -m {{ cookiecutter.package_name }}.eval +experiment=<name>

Dispatches on ``cfg.train.paradigm``:

- ``supervised`` / ``eval-only``: evaluate on the test dataloader (loss + accuracy).
  For ``supervised``, loads the checkpoint from ``run.output_dir/checkpoint.pt``.
  For ``eval-only``, builds the model from config (e.g. HuggingFace Hub) — no
  checkpoint required.
- ``rl``: runs the policy in the environment for ``train.eval_episodes`` episodes
  and reports average reward.

Always writes ``metrics.json`` to ``run.output_dir`` — the convention consumed by
``hpc-scripts/collect-results.py`` (see README "Results contract").
"""

from __future__ import annotations

import json
from pathlib import Path

import hydra
import torch
from hydra.core.hydra_config import HydraConfig
from omegaconf import DictConfig

from {{ cookiecutter.package_name }}.data import build_datamodule
from {{ cookiecutter.package_name }}.env import build_environment
from {{ cookiecutter.package_name }}.model import build_model, extract_logits


def _load_model(cfg: DictConfig, output_dir: Path, device: torch.device) -> torch.nn.Module:
    """Load model from checkpoint (supervised/rl) or from config (eval-only)."""
    paradigm = cfg.train.get("paradigm", "supervised")
    model = build_model(cfg).to(device)

    if paradigm != "eval-only":
        ckpt_path = output_dir / "checkpoint.pt"
        if not ckpt_path.exists():
            raise FileNotFoundError(
                f"No checkpoint at {ckpt_path}. Run "
                f"`python -m {{ cookiecutter.package_name }}.train +experiment=<name>` first."
            )
        ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
        model.load_state_dict(ckpt["model_state"])
    model.eval()
    return model


def _eval_supervised(cfg: DictConfig, model: torch.nn.Module, device: torch.device) -> dict:
    data = build_datamodule(cfg)
    loss_fn = torch.nn.CrossEntropyLoss()
    total, correct, loss_sum = 0, 0, 0.0
    with torch.no_grad():
        for batch in data.test_dataloader():
            x, y = (b.to(device) for b in batch)
            logits = extract_logits(model(x))
            loss_sum += loss_fn(logits, y).item() * x.size(0)
            correct += (logits.argmax(-1) == y).sum().item()
            total += x.size(0)
    return {
        "eval/loss": loss_sum / max(total, 1),
        "eval/accuracy": correct / max(total, 1),
    }


def _eval_rl(cfg: DictConfig, model: torch.nn.Module, device: torch.device) -> dict:
    env = build_environment(cfg)
    n_episodes = cfg.train.get("eval_episodes", 20)
    rewards = []
    with torch.no_grad():
        for _ in range(n_episodes):
            obs = env.reset().to(device)
            done = False
            episode_reward = 0.0
            while not done:
                logits = model(obs.unsqueeze(0))
                action = logits.argmax(-1).item()
                obs, reward, done = env.step(action)
                episode_reward += reward
            rewards.append(episode_reward)
    avg = sum(rewards) / max(len(rewards), 1)
    return {"eval/avg_reward": avg}


@hydra.main(version_base=None, config_path="../../configs", config_name="config")
def main(cfg: DictConfig) -> None:
    output_dir = Path(HydraConfig.get().runtime.output_dir)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = _load_model(cfg, output_dir, device)

    paradigm = cfg.train.get("paradigm", "supervised")
    if paradigm == "rl":
        metrics = _eval_rl(cfg, model, device)
    else:
        metrics = _eval_supervised(cfg, model, device)

    metrics_path = output_dir / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2))
    print(f"Wrote {metrics_path}: {metrics}")


if __name__ == "__main__":
    main()
