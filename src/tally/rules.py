import csv
from pathlib import Path

import pandas as pd

from tally.categories import Category

# Types where Revolut already tells us the category. Card Payment and Card Refund
# are left out on purpose: the merchant decides those.
TYPE_RULES = {
    "Charge": Category.FEES,
    "Charge Refund": Category.FEES,
    "ATM": Category.CASH,
    "Transfer": Category.TRANSFERS,
    "Rev Payment": Category.TRANSFERS,
    "Deposit": Category.TOP_UP,
}


def type_to_category(tx_type: str) -> Category | None:
    """Category decided by the Revolut Type alone, or None if the Type doesn't decide it."""
    return TYPE_RULES.get(tx_type)


def load_merchants(path: Path) -> dict[str, Category]:
    """Read a `Merchant,Category` CSV into {merchant name: Category}.

    Raises ValueError if a category isn't one of the allowed values.
    """
    merchants = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            merchant = row["Merchant"].strip()
            merchants[merchant] = Category(row["Category"].strip())
    return merchants


def merchant_to_category(description: str, merchants: dict[str, Category]) -> Category | None:
    """Given a transaction description, return the category if it matches a merchant, or None."""
    text = description.casefold()
    # Longest names first, so "Coop Pronto" is tried before "Coop".
    for merchant in sorted(merchants, key=len, reverse=True):
        if merchant.casefold() in text:
            return merchants[merchant]
    return None


def categorise(row: pd.Series, merchants: dict[str, Category]) -> Category:
    """Rules for one transaction: Type first, then merchant, otherwise OTHER."""
    category = type_to_category(row["Type"])
    if category is not None:
        return category
    category = merchant_to_category(row["Description"], merchants)
    if category is not None:
        return category
    return Category.OTHER
