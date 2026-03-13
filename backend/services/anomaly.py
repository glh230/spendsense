"""
Anomaly detection for transactions.
Uses statistical z-score per category to flag unusual spend.
"""
from decimal import Decimal
from typing import Optional

import numpy as np


def detect_anomalies(
    transactions: list[dict],
    z_threshold: float = 2.5,
) -> list[dict]:
    """
    Flag transactions where the amount deviates significantly
    from the per-category mean (by z-score).

    Modifies transactions in-place and returns them.
    Minimum 5 transactions per category required for statistical validity.
    """
    # Group amounts by category
    cat_amounts: dict[str, list[float]] = {}
    for t in transactions:
        if t["type"] == "expense":
            key = t["category"] or "Other"
            cat_amounts.setdefault(key, []).append(abs(float(t["amount"])))

    # Compute per-category stats
    cat_stats: dict[str, tuple[float, float]] = {}
    for cat, amounts in cat_amounts.items():
        if len(amounts) >= 5:
            cat_stats[cat] = (float(np.mean(amounts)), float(np.std(amounts)))

    for t in transactions:
        if t["type"] != "expense":
            continue
        cat = t["category"] or "Other"
        if cat not in cat_stats:
            continue
        mean, std = cat_stats[cat]
        if std < 0.01:
            continue
        amt = abs(float(t["amount"]))
        z = (amt - mean) / std
        if z > z_threshold:
            t["is_anomaly"] = True
            t["anomaly_reason"] = (
                f"Amount ${amt:.2f} is {z:.1f}σ above the {cat} average of ${mean:.2f}"
            )

    return transactions
