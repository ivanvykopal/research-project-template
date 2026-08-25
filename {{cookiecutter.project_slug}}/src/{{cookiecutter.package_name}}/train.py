"""Training entrypoint.

Run::

    python -m {{ cookiecutter.package_name }}.train +experiment=<name>

Builds model + trainer from the Hydra config, runs ``trainer.fit()``, logs to
W&B (if enabled), and saves a checkpoint to ``run.output_dir/checkpoint.pt``.

For ``train.paradigm: eval-only`` the entrypoint skips training entirely — use
``python -m {{ cookiecutter.package_name }}.eval +experiment=<name>`` instead.
"""

from __future__ import annotations

import random
from pathlib import Path

import hydra
import torch
from hydra.core.hydra_config import HydraConfig
from omegaconf import DictConfig, OmegaConf

from {{ cookiecutter.package_name }}.loggers import get_logger
from {{ cookiecutter.package_name }}.model import build_model
from {{ cookiecutter.package_name }}.trainers import build_trainer


def seed_everything(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


@hydra.main(version_base=None, config_path="../../configs", config_name="config")
def main(cfg: DictConfig) -> None:
    paradigm = cfg.train.get("paradigm", "supervised")
    if paradigm == "eval-only":
        print("Eval-only experiment — skipping training. Run eval instead:")
        print(f"  python -m {{ cookiecutter.package_name }}.eval +experiment={cfg.run.name}")
        return

    seed_everything(cfg.run.seed)
    output_dir = Path(HydraConfig.get().runtime.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = build_model(cfg).to(device)
    logger = get_logger(cfg, run_name=cfg.run.name)

    trainer = build_trainer(cfg, model, logger, device)
    result = trainer.fit()

    ckpt_path = output_dir / "checkpoint.pt"
    torch.save(
        {"model_state": model.state_dict(), "config": OmegaConf.to_container(cfg)},
        ckpt_path,
    )
    logger.log_artifact(str(ckpt_path))
    logger.finish()
    print(
        f"Saved checkpoint to {ckpt_path} after {result.steps} steps "
        f"({result.metric_name} {result.final_metric:.4f})."
    )


if __name__ == "__main__":
    main()
