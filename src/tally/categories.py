"""The fixed category list. Labels, rules, model output and eval all use this enum."""

from enum import StrEnum


class Category(StrEnum):
    # Spending, from your merchant table
    GROCERIES = "groceries"
    RESTAURANT = "restaurant"
    SHOPPING = "shopping"
    HOME = "home"
    FUEL = "fuel"
    TRANSPORT = "transport"
    TRAVEL = "travel"
    SUBSCRIPTION = "subscription"
    LEARNING = "learning"
    BARBERSHOP = "barbershop"

    # Fixed by Revolut Type, so rules can assign these without a model
    FEES = "fees"  # Charge, Charge Refund
    CASH = "cash"  # ATM
    TRANSFERS = "transfers"  # Transfer, Rev Payment
    TOP_UP = "top_up"  # Deposit

    OTHER = "other"
