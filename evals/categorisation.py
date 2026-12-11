"""Categorisation eval runner.

    uv run python -m evals.categorisation --predictor all_other
    uv run python -m evals.categorisation --predictor type_only
    uv run python -m evals.categorisation --predictor rules

Steps: parse the statement, load your labels, keep the labelled rows, run one
predictor over them, score the result, save the run under data/private/runs/.

Plumbing lives here. The scoring is yours: write evals/scoring.py with
    score(run: pd.DataFrame) -> dict
`run` has one row per labelled transaction, with the columns `expected` and
`predicted` (both Category values) plus hash_id, Type, Description and total.
Whatever dict you return is printed and saved with the run.
"""

import argparse
import json
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from tally.categories import Category
from tally.llm import PRIVATE_DIR
from tally.parser import parse_statement, read_statement
from tally.rules import categorise, load_merchants, type_to_category

RUNS_DIR = PRIVATE_DIR / "runs" / "categorisation"

Predictor = Callable[[pd.Series, dict[str, Category]], Category]


def all_other(row: pd.Series, merchants: dict[str, Category]) -> Category:
    """The floor: always answers OTHER."""
    return Category.OTHER


def type_only(row: pd.Series, merchants: dict[str, Category]) -> Category:
    """Type rules only, OTHER for everything the Type doesn't decide."""
    category = type_to_category(row["Type"])
    return category if category is not None else Category.OTHER


PREDICTORS: dict[str, Predictor] = {
    "all_other": all_other,
    "type_only": type_only,
    "rules": categorise,
}


def load_labels(path: Path) -> pd.DataFrame:
    """Read labels.csv into columns hash_id (without the tx_ prefix) and expected (Category).

    Raises ValueError for an empty or invalid label, or a repeated id."""
    labels = pd.read_csv(path, dtype=str, keep_default_na=False)
    labels = labels[["hash_id", "expected"]].copy()
    labels["hash_id"] = labels["hash_id"].str.removeprefix("tx_")
    labels["expected"] = labels["expected"].map(lambda text: Category(text.strip()))
    if not labels["hash_id"].is_unique:
        raise ValueError("labels file has a repeated hash_id")
    return labels


def labelled_transactions(statement: pd.DataFrame, labels: pd.DataFrame) -> pd.DataFrame:
    """The parsed rows that have a label, with the `expected` column added."""
    missing = set(labels["hash_id"]) - set(statement["hash_id"])
    if missing:
        raise ValueError(f"{len(missing)} labelled ids are not in the statement (stale labels?)")
    return statement.merge(labels, on="hash_id", how="inner")


def run_predictor(
    rows: pd.DataFrame, predictor: Predictor, merchants: dict[str, Category]
) -> pd.DataFrame:
    """Run `predictor` on every row. Returns one row per transaction with `predicted`."""
    run = rows[["hash_id", "Type", "Description", "total", "expected"]].copy()
    run["predicted"] = rows.apply(lambda row: predictor(row, merchants), axis=1)
    return run


def save_run(run_info: dict, directory: Path = RUNS_DIR) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{run_info['run_id']}.json"
    path.write_text(json.dumps(run_info, indent=2, default=str, ensure_ascii=False))
    return path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictor", choices=sorted(PREDICTORS), required=True)
    ap.add_argument("--statement", type=Path, default=PRIVATE_DIR / "statement.csv")
    ap.add_argument("--labels", type=Path, default=PRIVATE_DIR / "labels.csv")
    ap.add_argument("--merchants", type=Path, default=PRIVATE_DIR / "merchants.csv")
    ap.add_argument("--note", default="")
    args = ap.parse_args()

    try:
        from evals.scoring import score
    except ModuleNotFoundError as error:
        if error.name != "evals.scoring":
            raise
        raise SystemExit(
            "Write evals/scoring.py with score(run: DataFrame) -> dict first."
        ) from error

    statement = parse_statement(read_statement(args.statement))
    rows = labelled_transactions(statement, load_labels(args.labels))
    merchants = load_merchants(args.merchants)
    run = run_predictor(rows, PREDICTORS[args.predictor], merchants)
    metrics = score(run)

    run_id = f"{datetime.now(UTC):%Y%m%dT%H%M%S}-{args.predictor}"
    path = save_run(
        {
            "run_id": run_id,
            "predictor": args.predictor,
            "n": len(run),
            "note": args.note,
            "metrics": metrics,
            "rows": run.astype(str).to_dict(orient="records"),
        }
    )
    print(json.dumps({"run_id": run_id, "n": len(run), **metrics}, indent=2, default=str))
    print(f"saved {path}")


if __name__ == "__main__":
    main()
