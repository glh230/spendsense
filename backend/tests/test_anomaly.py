"""Unit tests for anomaly detection."""
import pytest
from decimal import Decimal
from datetime import date
from backend.services.anomaly import detect_anomalies


def make_txns(amounts: list[float], category: str = "Dining") -> list[dict]:
    return [
        {
            "date": date(2026, 1, i + 1),
            "description": f"txn {i}",
            "amount": Decimal(str(-abs(a))),
            "type": "expense",
            "category": category,
            "subcategory": "Food & Drink",
            "source_file": "test.csv",
            "is_anomaly": False,
            "anomaly_reason": None,
        }
        for i, a in enumerate(amounts)
    ]


def test_no_anomaly_in_uniform_data():
    txns = make_txns([10.0, 11.0, 10.5, 9.8, 10.2, 10.0])
    result = detect_anomalies(txns)
    assert all(not t["is_anomaly"] for t in result)


def test_anomaly_detected_on_spike():
    # Many tight-cluster normals + 1 outlier — z-score clearly > 2.5
    # Use 20 tight normal values so mean ~10, std ~0.5, z for 5000 >> threshold
    normals = [10.0 + (i % 3) * 0.25 for i in range(20)]
    txns = make_txns(normals + [5000.0])
    result = detect_anomalies(txns)
    anomalies = [t for t in result if t["is_anomaly"]]
    assert len(anomalies) == 1
    assert abs(float(anomalies[0]["amount"])) == 5000.0


def test_no_anomaly_below_min_count():
    # Only 4 transactions — not enough for stats
    txns = make_txns([10.0, 11.0, 500.0, 9.0])
    result = detect_anomalies(txns)
    assert all(not t["is_anomaly"] for t in result)


def test_income_never_flagged():
    txns = [
        {
            "date": date(2026, 1, 1),
            "description": "payroll",
            "amount": Decimal("50000.0"),
            "type": "income",
            "category": "Income",
            "subcategory": "Income",
            "source_file": "test.csv",
            "is_anomaly": False,
            "anomaly_reason": None,
        }
    ]
    result = detect_anomalies(txns)
    assert not result[0]["is_anomaly"]
