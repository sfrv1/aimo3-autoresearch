#!/usr/bin/env python3

import argparse
import csv
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Summarize evaluation results for a specific run tag stored under "
            "results/<run_tag>/result.csv."
        )
    )
    parser.add_argument(
        "run_tag",
        help="Run tag to summarize, for example: initial_run",
    )
    return parser.parse_args()


def parse_bool(value: str) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def load_rows(result_path: Path) -> list[dict[str, str]]:
    with result_path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        return list(reader)


def main() -> int:
    args = parse_args()
    result_path = Path("results") / args.run_tag / "result.csv"

    if not result_path.exists():
        print(
            f"Result file not found for run tag '{args.run_tag}': {result_path}",
            file=sys.stderr,
        )
        return 1

    rows = load_rows(result_path)
    if not rows:
        print(f"Run '{args.run_tag}' has no result rows in {result_path}.")
        return 0

    correct_rows = [row for row in rows if parse_bool(row.get("is_correct", ""))]
    incorrect_rows = [row for row in rows if not parse_bool(row.get("is_correct", ""))]

    total_count = len(rows)
    correct_count = len(correct_rows)

    print(f"Run tag: {args.run_tag}")
    print(f"Results file: {result_path}")
    print(f"Correct: {correct_count}/{total_count}")

    if not incorrect_rows:
        print("Incorrect tasks: none")
        return 0

    print("Incorrect tasks:")
    for row in incorrect_rows:
        task_id = row.get("id", "<missing id>")
        answer_pred = row.get("answer_pred", "<missing prediction>")
        answer_true = row.get("answer_true", "<missing ground truth>")
        problem = " ".join(row.get("problem", "").split())
        print(
            f"- id={task_id}, predicted={answer_pred}, expected={answer_true}, "
            f"problem={problem}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
