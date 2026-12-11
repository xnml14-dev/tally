Synthetic data only. Format matches a real Revolut export (checked 2026-12-08 against a 306-row export): same headers, title-case `Type` values, newest row first, fees in the `Fee` column, CHF only.

Every `Type` seen in the real export appears at least once: Card Payment, Deposit, Transfer, ATM, Charge, Rev Payment, Card Refund, Charge Refund, Exchange. Plus one PENDING row (no Completed Date, no Balance) and one REVERTED row.

Balances reconcile: for each COMPLETED row, newer balance = older balance + Amount − Fee. The REVERTED row leaves the balance unchanged; the PENDING row has none.

Rows 0 (Charge) and 1 (PENDING) are referenced by position in tests/test_parse.py. Keep them first.

Guessed, not seen in the real data: the description text of Deposit, Rev Payment and Charge Refund rows, and how a Charge Refund splits between Amount and Fee.
