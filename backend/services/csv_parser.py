"""
CSV/bank statement parser.
Supports multiple common export formats; auto-detects column names.
"""
import io
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Optional

import pandas as pd

from backend.services.categorizer import categorize_transaction, detect_type

# Common column name variants for each field
DATE_COLS = ["date", "transaction date", "trans date", "posted date", "value date"]
DESC_COLS = ["description", "memo", "payee", "merchant", "transaction description", "narrative"]
AMOUNT_COLS = ["amount", "transaction amount", "debit/credit", "value"]
DEBIT_COLS = ["debit", "withdrawal", "charge", "out"]
CREDIT_COLS = ["credit", "deposit", "payment", "in"]


def _find_col(cols: list[str], candidates: list[str]) -> Optional[str]:
    cols_lower = {c.lower().strip(): c for c in cols}
    for candidate in candidates:
        if candidate in cols_lower:
            return cols_lower[candidate]
    return None


def _parse_amount(value: str | float) -> Decimal:
    """Parse monetary value, handling parentheses for negatives and commas."""
    if isinstance(value, (int, float)):
        return Decimal(str(value))
    s = str(value).strip()
    negative = s.startswith("(") and s.endswith(")")
    s = s.replace("(", "").replace(")", "").replace(",", "").replace("$", "").strip()
    try:
        d = Decimal(s)
        return -d if negative else d
    except InvalidOperation:
        return Decimal("0")


def _parse_date(value: str | date) -> Optional[date]:
    if isinstance(value, date):
        return value
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y", "%d-%m-%Y", "%d %b %Y", "%b %d, %Y"):
        try:
            return pd.to_datetime(str(value), format=fmt).date()
        except (ValueError, TypeError):
            continue
    # Fallback: let pandas guess
    try:
        return pd.to_datetime(str(value)).date()
    except Exception:
        return None


def parse_csv(file_content: bytes, filename: str) -> list[dict]:
    """
    Parse uploaded CSV bytes into a list of transaction dicts.
    Raises ValueError on unrecognisable format.
    """
    try:
        df = pd.read_csv(io.BytesIO(file_content), dtype=str)
    except Exception as e:
        raise ValueError(f"Could not read CSV: {e}")

    df.columns = [c.strip() for c in df.columns]
    cols = list(df.columns)

    date_col = _find_col(cols, DATE_COLS)
    desc_col = _find_col(cols, DESC_COLS)

    if not date_col or not desc_col:
        raise ValueError(
            f"Could not detect required columns (date, description) in: {cols}"
        )

    # Detect amount strategy
    amount_col = _find_col(cols, AMOUNT_COLS)
    debit_col = _find_col(cols, DEBIT_COLS)
    credit_col = _find_col(cols, CREDIT_COLS)

    transactions = []
    for _, row in df.iterrows():
        txn_date = _parse_date(row[date_col])
        if not txn_date:
            continue  # skip rows with unparseable dates

        description = str(row[desc_col]).strip()
        if not description or description.lower() == "nan":
            continue

        # Resolve amount
        if amount_col:
            raw = row.get(amount_col, "0")
            amount = _parse_amount(raw) if pd.notna(raw) else Decimal("0")
        elif debit_col and credit_col:
            debit = _parse_amount(row.get(debit_col, "0") or "0")
            credit = _parse_amount(row.get(credit_col, "0") or "0")
            amount = credit - debit  # positive = credit/income
        else:
            amount = Decimal("0")

        category, subcategory = categorize_transaction(description, float(amount))
        txn_type = detect_type(float(amount))

        transactions.append({
            "date": txn_date,
            "description": description[:512],
            "amount": amount,
            "type": txn_type,
            "category": category,
            "subcategory": subcategory,
            "source_file": filename,
            "is_anomaly": False,
            "anomaly_reason": None,
        })

    if not transactions:
        raise ValueError("No valid transactions found in the uploaded file.")

    return transactions
