"""Read/write experiments/<slug>.yaml registry entries."""

from pathlib import Path

import yaml

REGISTRY_DIRNAME = "experiments"


def path_for(repo_root: Path, slug: str) -> Path:
    return Path(repo_root) / REGISTRY_DIRNAME / f"{slug}.yaml"


def load(repo_root: Path, slug: str) -> dict:
    path = path_for(repo_root, slug)
    if not path.exists():
        raise FileNotFoundError(f"No registry entry for slug '{slug}' at {path}")
    return yaml.safe_load(path.read_text())


def save(repo_root: Path, slug: str, data: dict) -> None:
    path = path_for(repo_root, slug)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False))
