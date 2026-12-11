"""Write a spreadsheet of transactions for you to label by hand.

    uv run python -m scripts.make_labels
    uv run python -m scripts.make_labels --n 100 --seed 42

Reads your parsed statement and writes data/private/labels.csv with an empty
`expected` column. Fill it in a LOCAL spreadsheet (not Google Sheets) using the
category names from tally.categories, then save as CSV.

IDs are written with a "tx_" prefix so Excel never reads a hash like
"123e4567..." as a number. Strip it when you load the labels: id.removeprefix("tx_").
"""

import argparse
from pathlib import Path

import pandas as pd

from tally.llm import PRIVATE_DIR
from tally.parser import parse_statement, read_statement

COLUMNS = ["Completed Date", "Description", "total", "Type"]


def sample_for_labelling(
    df: pd.DataFrame, n: int = 100, min_per_type: int = 3, seed: int = 42
) -> pd.DataFrame:
    """Pick about n rows: up to `min_per_type` of every Type (so rare types are
    covered), then fill up randomly. Same seed gives the same rows."""
    shuffled = df.sample(frac=1, random_state=seed)
    guaranteed = shuffled.groupby("Type").head(min_per_type)
    rest = shuffled.drop(guaranteed.index)
    extra = rest.head(max(n - len(guaranteed), 0))
    picked = pd.concat([guaranteed, extra]).sort_values("Description", key=lambda s: s.str.lower())

    out = picked[COLUMNS].copy()
    out.insert(0, "hash_id", "tx_" + picked["hash_id"])
    out["expected"] = ""
    return out.reset_index(drop=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=PRIVATE_DIR / "statement.csv")
    ap.add_argument("--output", type=Path, default=PRIVATE_DIR / "labels.csv")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--force", action="store_true", help="overwrite an existing labels file")
    args = ap.parse_args()

    if args.output.exists() and not args.force:
        raise SystemExit(
            f"{args.output} exists. It may hold your labels; use --force to overwrite."
        )

    df = parse_statement(read_statement(args.input))
    labels = sample_for_labelling(df, n=args.n, seed=args.seed)
    labels.to_csv(args.output, index=False)
    print(f"wrote {len(labels)} rows to {args.output}")


if __name__ == "__main__":
    main()
