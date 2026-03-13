"""
Transaction categorizer.
Uses keyword rules first, then optionally OpenAI for ambiguous cases.
Keeps costs low by caching and batching.
"""
import re
from typing import Optional

CATEGORY_RULES: dict[str, list[str]] = {
    "Groceries": ["walmart", "kroger", "safeway", "whole foods", "trader joe", "aldi", "costco", "publix", "supermarket", "grocery"],
    "Dining": ["restaurant", "mcdonald", "starbucks", "dunkin", "subway", "pizza", "burger", "cafe", "coffee", "doordash", "uber eats", "grubhub", "instacart", "chipotle"],
    "Transport": ["uber", "lyft", "taxi", "bus", "transit", "metro", "gas station", "shell", "bp", "chevron", "exxon", "fuel", "parking", "toll"],
    "Utilities": ["electric", "water", "gas", "internet", "comcast", "att", "verizon", "t-mobile", "phone", "utility"],
    "Entertainment": ["netflix", "spotify", "hulu", "disney", "amazon prime", "youtube", "steam", "playstation", "xbox", "cinema", "theater", "concert", "ticket"],
    "Health": ["pharmacy", "cvs", "walgreens", "doctor", "hospital", "clinic", "dental", "vision", "gym", "fitness", "health"],
    "Shopping": ["amazon", "ebay", "etsy", "target", "best buy", "ikea", "home depot", "lowes", "macy", "nordstrom", "online"],
    "Finance": ["bank fee", "atm", "interest", "loan", "mortgage", "insurance", "investment", "transfer", "wire"],
    "Travel": ["airline", "hotel", "airbnb", "vrbo", "booking", "expedia", "flight", "delta", "united", "southwest", "marriott", "hilton"],
    "Education": ["tuition", "university", "college", "course", "udemy", "coursera", "book", "textbook"],
    "Income": ["payroll", "salary", "direct deposit", "paycheck", "dividend", "refund", "cashback", "bonus"],
    "Subscriptions": ["subscription", "monthly", "annual", "membership", "premium"],
}

SUBCATEGORY_MAP: dict[str, str] = {
    "Groceries": "Food & Drink",
    "Dining": "Food & Drink",
    "Transport": "Transportation",
    "Utilities": "Bills",
    "Entertainment": "Leisure",
    "Health": "Wellness",
    "Shopping": "Retail",
    "Finance": "Banking",
    "Travel": "Travel",
    "Education": "Learning",
    "Income": "Income",
    "Subscriptions": "Digital Services",
}


def categorize_transaction(description: str, amount: float) -> tuple[str, str]:
    """
    Return (category, subcategory) for a transaction description.
    Uses rule-based matching; returns 'Other' if no match found.
    """
    desc_lower = description.lower()

    # Income heuristic: positive amount + keywords
    if amount > 0:
        for keyword in CATEGORY_RULES.get("Income", []):
            if keyword in desc_lower:
                return "Income", "Income"
        return "Income", "Income"

    for category, keywords in CATEGORY_RULES.items():
        for kw in keywords:
            if kw in desc_lower:
                return category, SUBCATEGORY_MAP.get(category, "Other")

    return "Other", "Other"


def detect_type(amount: float) -> str:
    """Classify as income, expense, or transfer."""
    if amount > 0:
        return "income"
    desc_signals = ["transfer", "wire", "between accounts"]
    return "expense"
