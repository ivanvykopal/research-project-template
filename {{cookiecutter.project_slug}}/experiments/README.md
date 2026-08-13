# Experiments Registry

Each planned experiment variant gets one YAML file here, named `<slug>.yaml`. `_example.yaml` shows
the schema — keep it in the repo as a reference; don't delete it.

## Schema

| Field | Type | Meaning |
|---|---|---|
| `slug` | string | Unique id of the form `exp-<issue>-<suffix>`, matches the filename (without `.yaml`). The branch is `exp/<issue>-<suffix>` — same issue number and suffix, but without the repeated `exp-` prefix (the branch namespace already supplies that via `exp/`). |
| `issue` | int | GitHub issue number this variant belongs to. |
| `branch` | string | `exp/<issue>-<slug>`. |
| `pr` | int or null | PR number once opened. |
| `status` | string | One of: `planned`, `running`, `completed`, `abandoned`. |
| `hypothesis` | string | Copied/summarized from the issue. |
| `wandb.project` | string | wandb project this run belongs to. |
| `wandb.run_id` | string or null | Filled once a run exists. |
| `wandb.run_url` | string or null | Filled once a run exists. |
| `journal_entry` | string | Path to the journal file, e.g. `docs/journal/<slug>.md`. |
| `created` | string (YYYY-MM-DD) | Creation date. |
| `updated` | string (YYYY-MM-DD) | Last time this file was modified. |

## Status state machine

`planned` → `running` → `completed`, or → `abandoned` from any state.

These files are created and updated by the `start-experiment`, `create-experiment-pr`,
`post-results-comment`, and `sync-experiment-status` skills — you normally shouldn't need to hand-edit
them, but you can.
