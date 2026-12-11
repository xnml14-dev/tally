from pathlib import Path

import pandas as pd
import pytest

from evals.categorisation import (
    PREDICTORS,
    labelled_transactions,
    load_labels,
    run_predictor,
    save_run,
)
from tally.categories import Category
from tally.parser import parse_statement, read_statement

FIXTURE = Path(__file__).parent / "fixtures" / "revolut_synthetic.csv"
MERCHANTS = {"Spotify": Category.SUBSCRIPTION}


def _statement():
    return parse_statement(read_statement(FIXTURE))


def _write_labels(path, ids, labels):
    frame = pd.DataFrame({"hash_id": ["tx_" + i for i in ids], "expected": labels})
    frame.to_csv(path, index=False)


def test_load_labels_strips_prefix_and_returns_categories(tmp_path):
    path = tmp_path / "labels.csv"
    _write_labels(path, ["abc", "def"], ["groceries", "fees"])
    labels = load_labels(path)
    assert list(labels["hash_id"]) == ["abc", "def"]
    assert list(labels["expected"]) == [Category.GROCERIES, Category.FEES]


@pytest.mark.parametrize("bad", ["grocery", ""])
def test_load_labels_rejects_invalid_or_empty(tmp_path, bad):
    path = tmp_path / "labels.csv"
    _write_labels(path, ["abc"], [bad])
    with pytest.raises(ValueError):
        load_labels(path)


def test_labelled_transactions_keeps_only_labelled_rows(tmp_path):
    statement = _statement()
    ids = list(statement["hash_id"][:3])
    path = tmp_path / "labels.csv"
    _write_labels(path, ids, ["other", "other", "other"])
    rows = labelled_transactions(statement, load_labels(path))
    assert len(rows) == 3
    assert "expected" in rows.columns


def test_labelled_transactions_rejects_unknown_ids(tmp_path):
    path = tmp_path / "labels.csv"
    _write_labels(path, ["not-in-statement"], ["other"])
    with pytest.raises(ValueError):
        labelled_transactions(_statement(), load_labels(path))


def test_run_predictor_adds_predicted_column():
    statement = _statement()
    statement["expected"] = Category.OTHER
    run = run_predictor(statement, PREDICTORS["all_other"], MERCHANTS)
    assert len(run) == len(statement)
    assert (run["predicted"] == Category.OTHER).all()


def test_rules_predictor_uses_type_then_merchant():
    statement = _statement()
    statement["expected"] = Category.OTHER
    run = run_predictor(statement, PREDICTORS["rules"], MERCHANTS).set_index("Description")
    assert run.loc["Premium plan fee", "predicted"] == Category.FEES
    assert run.loc["Spotify", "predicted"] == Category.SUBSCRIPTION
    assert run.loc["Example Online Shop", "predicted"] == Category.OTHER


def test_save_run_writes_json(tmp_path):
    path = save_run({"run_id": "r1", "metrics": {"x": 1}}, directory=tmp_path)
    assert path.read_text().count("r1") == 1
