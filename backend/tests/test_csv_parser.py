"""Unit tests for CSV parser and categorizer."""
import pytest
from decimal import Decimal
from backend.services.csv_parser import parse_csv, _parse_amount, _parse_date
from backend.services.categorizer import categorize_transaction


def make_csv(rows: list[str]) -> bytes:
    header = "Date,Description,Amount\n"
    return (header + "\n".join(rows)).encode()


def test_parse_basic_csv():
    content = make_csv([
        "2026-01-15,Starbucks,-5.75",
        "2026-01-16,Payroll Direct Deposit,2500.00",
        "2026-01-17,Amazon Shopping,-89.99",
    ])
    txns = parse_csv(content, "test.csv")
    assert len(txns) == 3
    assert txns[0]["description"] == "Starbucks"
    assert txns[1]["type"] == "income"
    assert txns[2]["category"] == "Shopping"


def test_parse_amount_formats():
    assert _parse_amount("$1,234.56") == Decimal("1234.56")
    assert _parse_amount("(99.99)") == Decimal("-99.99")
    assert _parse_amount("-50.00") == Decimal("-50.00")
    assert _parse_amount(25.0) == Decimal("25.0")


def test_parse_date_formats():
    from datetime import date
    assert _parse_date("01/15/2026") == date(2026, 1, 15)
    assert _parse_date("2026-01-15") == date(2026, 1, 15)
    assert _parse_date("15/01/2026") == date(2026, 1, 15)


def test_categorizer_groceries():
    cat, sub = categorize_transaction("WHOLE FOODS MARKET", -50.0)
    assert cat == "Groceries"


def test_categorizer_dining():
    cat, sub = categorize_transaction("McDonald's #1234", -9.99)
    assert cat == "Dining"


def test_categorizer_income():
    cat, sub = categorize_transaction("Employer Payroll", 3000.0)
    assert cat == "Income"


def test_categorizer_unknown():
    cat, sub = categorize_transaction("MISC CHARGE XYZ", -1.00)
    assert cat == "Other"


def test_csv_missing_columns():
    content = b"Foo,Bar,Baz\n1,2,3"
    with pytest.raises(ValueError, match="Could not detect"):
        parse_csv(content, "bad.csv")


def test_csv_empty_data():
    content = b"Date,Description,Amount\n"
    with pytest.raises(ValueError, match="No valid transactions"):
        parse_csv(content, "empty.csv")
