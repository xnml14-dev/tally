from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest

from tally.parser import parse_statement, read_statement

FIXTURE = Path(__file__).parent / "fixtures" / "revolut_synthetic.csv"


def test_money_is_decimal():
    df = parse_statement(read_statement(FIXTURE))
    assert df["Amount"].iloc[0] == Decimal("0.00")
    assert df["Fee"].iloc[0] == Decimal("11.99")


def test_keeps_only_completed():
    df = parse_statement(read_statement(FIXTURE))
    assert (df["State"] == "COMPLETED").all()
    assert len(df) == 11  # 13 rows minus 1 pending, 1 reverted


def test_total_is_amount_minus_fee():
    df = parse_statement(read_statement(FIXTURE))
    assert df["total"].iloc[0] == Decimal("-11.99")  # Charge: fee only
    assert df["total"].iloc[3] == Decimal("-100.50")  # Exchange: amount + fee


def test_date_is_timestamp():
    df = parse_statement(read_statement(FIXTURE))
    assert isinstance(df["Completed Date"].iloc[0], pd.Timestamp)
    assert isinstance(df["Started Date"].iloc[0], pd.Timestamp)


def test_rejects_non_csv():
    with pytest.raises(ValueError):
        read_statement(Path("statement.pdf"))


def test_does_not_modify_input():
    raw = read_statement(FIXTURE)
    parse_statement(raw)
    assert raw["Amount"].iloc[0] == "0.00"


def test_excel_matches_csv(tmp_path):
    # Build an .xlsx the way Excel stores it: numbers as numbers, dates as dates.
    typed = pd.read_csv(FIXTURE)
    for col in ["Started Date", "Completed Date"]:
        typed[col] = pd.to_datetime(typed[col])
    xlsx = tmp_path / "statement.xlsx"
    typed.to_excel(xlsx, index=False)

    from_csv = parse_statement(read_statement(FIXTURE))
    from_xlsx = parse_statement(read_statement(xlsx))
    pd.testing.assert_frame_equal(from_csv, from_xlsx)


def test_ids_are_unique():
    df = parse_statement(read_statement(FIXTURE))
    assert df["hash_id"].is_unique


def test_ids_are_stable():
    a = parse_statement(read_statement(FIXTURE))["hash_id"]
    b = parse_statement(read_statement(FIXTURE))["hash_id"]
    assert a.equals(b)
