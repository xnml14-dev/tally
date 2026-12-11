"""Scoring for the categorisation eval."""

from collections import Counter

import pandas as pd


def score(run: pd.DataFrame) -> dict:
    """Compare `predicted` with `expected` for every labelled transaction.

    Returns plain numbers and strings only, so the dict can be saved as JSON.
    """
    expected = run["expected"].astype(str)
    predicted = run["predicted"].astype(str)
    correct = expected == predicted

    # Accuracy within each true category: of the rows I labelled X, how many were guessed X?
    per_category = {}
    for category in sorted(expected.unique()):
        rows = expected == category
        per_category[category] = {
            "n": int(rows.sum()),
            "correct": int(correct[rows].sum()),
            "accuracy": round(float(correct[rows].mean()), 3),
        }

    # The most common mistakes, as (true category -> guessed category).
    mistakes = Counter(zip(expected[~correct], predicted[~correct], strict=True))
    confusions = [
        {"expected": true, "predicted": guess, "count": count}
        for (true, guess), count in mistakes.most_common(10)
    ]

    return {
        "n": len(run),
        "correct": int(correct.sum()),
        "accuracy": round(float(correct.mean()), 3),
        "predicted_other": int((predicted == "other").sum()),
        "per_category": per_category,
        "top_confusions": confusions,
    }
