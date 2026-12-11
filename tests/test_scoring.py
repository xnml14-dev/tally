import json

import pandas as pd

from evals.scoring import score
from tally.categories import Category


def _run():
    # 4 transactions: 3 right, 1 wrong (a fuel purchase guessed as groceries)
    return pd.DataFrame(
        {
            "expected": [Category.GROCERIES, Category.GROCERIES, Category.FUEL, Category.FEES],
            "predicted": [
                Category.GROCERIES,
                Category.GROCERIES,
                Category.GROCERIES,
                Category.FEES,
            ],
        }
    )


def test_accuracy():
    result = score(_run())
    assert result["n"] == 4
    assert result["correct"] == 3
    assert result["accuracy"] == 0.75


def test_per_category():
    result = score(_run())["per_category"]
    assert result["fuel"] == {"n": 1, "correct": 0, "accuracy": 0.0}
    assert result["groceries"] == {"n": 2, "correct": 2, "accuracy": 1.0}


def test_top_confusions():
    result = score(_run())["top_confusions"]
    assert result == [{"expected": "fuel", "predicted": "groceries", "count": 1}]


def test_counts_other_guesses():
    run = pd.DataFrame(
        {"expected": [Category.FUEL, Category.HOME], "predicted": [Category.OTHER, Category.OTHER]}
    )
    assert score(run)["predicted_other"] == 2


def test_result_is_json_serialisable():
    json.dumps(score(_run()))
