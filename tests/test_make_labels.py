from pathlib import Path

from scripts.make_labels import sample_for_labelling
from tally.parser import parse_statement, read_statement

FIXTURE = Path(__file__).parent / "fixtures" / "revolut_synthetic.csv"


def _parsed():
    return parse_statement(read_statement(FIXTURE))


def test_labels_have_empty_expected_and_prefixed_ids():
    labels = sample_for_labelling(_parsed(), n=20)
    assert (labels["expected"] == "").all()
    assert labels["hash_id"].str.startswith("tx_").all()
    assert labels["hash_id"].is_unique


def test_every_type_is_covered():
    df = _parsed()
    labels = sample_for_labelling(df, n=len(df), min_per_type=1)
    # the labels file has Type, so compare against the parsed types
    assert set(labels["Type"]) == set(df["Type"])


def test_same_seed_same_rows():
    a = sample_for_labelling(_parsed(), n=5, seed=1)
    b = sample_for_labelling(_parsed(), n=5, seed=1)
    assert a.equals(b)
