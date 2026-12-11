from pathlib import Path

import pandas as pd
import pytest

from tally.categories import Category
from tally.parser import parse_statement, read_statement
from tally.rules import categorise, load_merchants, merchant_to_category, type_to_category

FIXTURE = Path(__file__).parent / "fixtures" / "revolut_synthetic.csv"


@pytest.mark.parametrize(
    "tx_type, expected",
    [
        ("Charge", Category.FEES),
        ("Charge Refund", Category.FEES),
        ("ATM", Category.CASH),
        ("Transfer", Category.TRANSFERS),
        ("Rev Payment", Category.TRANSFERS),
        ("Deposit", Category.TOP_UP),
    ],
)
def test_type_decides_category(tx_type, expected):
    df = parse_statement(read_statement(FIXTURE))
    row = df[df["Type"] == tx_type].iloc[0]
    assert type_to_category(row["Type"]) == expected


@pytest.mark.parametrize("tx_type", ["Card Payment", "Card Refund", "Exchange"])
def test_type_does_not_decide(tx_type):
    assert type_to_category(tx_type) is None


def test_load_merchants(tmp_path):
    table = tmp_path / "merchants.csv"
    table.write_text("Merchant,Category\nLidl,groceries\nCoop Pronto,fuel\n")
    assert load_merchants(table) == {
        "Lidl": Category.GROCERIES,
        "Coop Pronto": Category.FUEL,
    }


def test_load_merchants_keeps_commas_inside_quotes(tmp_path):
    table = tmp_path / "merchants.csv"
    table.write_text('Merchant,Category\n"Bar, Cafe",restaurant\n')
    assert load_merchants(table) == {"Bar, Cafe": Category.RESTAURANT}


def test_load_merchants_rejects_unknown_category(tmp_path):
    table = tmp_path / "merchants.csv"
    table.write_text("Merchant,Category\nLidl,grocery\n")
    with pytest.raises(ValueError):
        load_merchants(table)


MERCHANTS = {
    "Coop": Category.GROCERIES,  # listed before "Coop Pronto" on purpose
    "Coop Pronto": Category.FUEL,
    "Lidl": Category.GROCERIES,
}


@pytest.mark.parametrize(
    "description, expected",
    [
        ("Lidl", Category.GROCERIES),
        ("LIDL ZURICH", Category.GROCERIES),  # case and extra text
        ("Coop Pronto Zürich", Category.FUEL),  # longest name wins
        ("COOP-4021 ZÜRICH", Category.GROCERIES),
        ("Cafe Unknown", None),
    ],
)
def test_merchant_to_category(description, expected):
    assert merchant_to_category(description, MERCHANTS) == expected


@pytest.mark.parametrize(
    "tx_type, description, expected",
    [
        ("Charge", "Premium plan fee", Category.FEES),  # Type decides
        ("Charge", "Lidl", Category.FEES),  # Type wins over a merchant match
        ("Card Payment", "LIDL ZURICH", Category.GROCERIES),  # merchant decides
        ("Card Refund", "Lidl", Category.GROCERIES),  # refunds follow the merchant
        ("Card Payment", "Cafe Unknown", Category.OTHER),  # fallback
        ("Exchange", "Exchanged to EUR", Category.OTHER),  # no Type rule, no merchant
    ],
)
def test_categorise(tx_type, description, expected):
    row = pd.Series({"Type": tx_type, "Description": description})
    assert categorise(row, MERCHANTS) == expected
