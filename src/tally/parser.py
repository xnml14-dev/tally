import hashlib
from decimal import Decimal
from pathlib import Path

import pandas as pd


def to_decimal(value: str) -> Decimal | None:
    if value.strip() == "":
        return None
    return Decimal(value)


def to_datetime(value: str) -> pd.Timestamp | None:
    if value.strip() == "":
        return None
    return pd.to_datetime(value, format="%Y-%m-%d %H:%M:%S")


READERS = {".csv": pd.read_csv, ".xlsx": pd.read_excel}


def read_statement(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix not in READERS:
        raise ValueError(f"Unsupported file type {path.suffix!r}: export as CSV or Excel")
    read = READERS[suffix]
    df = read(path, dtype=str, keep_default_na=False)
    return df


def generate_hash_id(row: pd.Series) -> str:
    parts = [
        f"{row['Completed Date']:%Y-%m-%d %H:%M:%S}",
        f"{row['total']:.2f}",
        row["Description"],
        f"{row['Balance']:.2f}",
    ]
    unique_string = "_".join(parts)
    return hashlib.md5(unique_string.encode()).hexdigest()


def parse_statement(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df[df["State"] == "COMPLETED"].reset_index(drop=True)
    df["Amount"] = df["Amount"].apply(to_decimal)
    df["Fee"] = df["Fee"].apply(to_decimal)
    df["total"] = df["Amount"] - df["Fee"]
    df["Balance"] = df["Balance"].apply(to_decimal)
    df["Completed Date"] = df["Completed Date"].apply(to_datetime)
    df["Started Date"] = df["Started Date"].apply(to_datetime)
    df["hash_id"] = df.apply(generate_hash_id, axis=1)

    return df
