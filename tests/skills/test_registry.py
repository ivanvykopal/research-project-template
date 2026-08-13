import yaml


def test_save_and_load_round_trip(baked_project):
    from _common import registry

    data = {
        "slug": "exp-001-baseline-lr",
        "issue": 12,
        "branch": "exp/12-baseline-lr",
        "pr": None,
        "status": "planned",
        "hypothesis": "test hypothesis",
        "wandb": {"project": "proj", "run_id": None, "run_url": None},
        "journal_entry": "docs/journal/exp-001-baseline-lr.md",
        "created": "2026-01-01",
        "updated": "2026-01-01",
    }
    registry.save(baked_project, "exp-001-baseline-lr", data)

    path = registry.path_for(baked_project, "exp-001-baseline-lr")
    assert path.exists()
    on_disk = yaml.safe_load(path.read_text())
    assert on_disk["issue"] == 12

    loaded = registry.load(baked_project, "exp-001-baseline-lr")
    assert loaded == data


def test_load_missing_raises(baked_project):
    from _common import registry

    with __import__("pytest").raises(FileNotFoundError):
        registry.load(baked_project, "does-not-exist")
