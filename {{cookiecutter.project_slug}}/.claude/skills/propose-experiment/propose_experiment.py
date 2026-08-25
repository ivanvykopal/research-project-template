#!/usr/bin/env python3
"""Create a structured GitHub issue describing a research experiment proposal.

Usage:
    python propose_experiment.py \
        --title "Effect of learning rate on convergence" \
        --motivation "..." --question "..." --hypothesis "..." \
        --success "..." --variants "baseline-lr,baseline-lr-1e-4"
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _common import github


def build_body(
    motivation: str,
    question: str,
    hypothesis: str,
    success: str,
    variants: list[str],
) -> str:
    variant_items = "\n".join(f"- [ ] Variant {i}: {v}" for i, v in enumerate(variants, 1))
    return f"""## Motivation / Background

{motivation}

## Research Question

{question}

## Hypothesis

{hypothesis}

## Success Criteria

{success}

## Planned Variants / Ablations

<!-- Each checked item becomes its own branch + PR via the `start-experiment` skill. -->

{variant_items}

## Resources / Links

- Dataset(s):
- Related work:
- wandb project/group:
"""


def main(
    title: str,
    motivation: str,
    question: str,
    hypothesis: str,
    success: str,
    variants: list[str],
) -> dict:
    body = build_body(motivation, question, hypothesis, success, variants)
    issue = github.create_issue(title=title, body=body, labels=["experiment"])
    return issue


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create an experiment proposal issue.")
    parser.add_argument("--title", required=True, help="Issue title")
    parser.add_argument("--motivation", required=True, help="Background / motivation")
    parser.add_argument("--question", required=True, help="Research question")
    parser.add_argument("--hypothesis", required=True, help="What you expect to happen")
    parser.add_argument("--success", required=True, help="Success criteria (metric + threshold)")
    parser.add_argument(
        "--variants",
        required=True,
        help="Comma-separated variant slugs (e.g. baseline-lr,baseline-lr-1e-4)",
    )
    args = parser.parse_args()
    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    result = main(
        title=args.title,
        motivation=args.motivation,
        question=args.question,
        hypothesis=args.hypothesis,
        success=args.success,
        variants=variants,
    )
    print(f"Created issue #{result['number']}: {result['url']}")
