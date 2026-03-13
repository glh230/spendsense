"""
AI finance advisor chat service.
Uses OpenAI chat completions (or mock mode for testing/no API key).
Injects a compact financial summary as system context.
"""
import json
from decimal import Decimal
from datetime import date

from backend.config import settings


SYSTEM_PROMPT = """You are SpendSense, an AI-powered personal finance advisor.
You have access to the user's transaction data summary below.
Be concise, specific, and actionable. Format currency as $X.XX.
If you don't have enough data to answer confidently, say so.
Never make up transaction data that isn't in the context.

{context}
"""


def _serialize(obj):
    """JSON serializer for Decimal and date types."""
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, date):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


def build_context(summary: dict) -> str:
    """Convert a financial summary dict into a readable string for the LLM."""
    lines = [
        f"Total transactions: {summary.get('total_transactions', 0)}",
        f"Date range: {summary.get('date_range', 'N/A')}",
        f"Total spending (expenses): ${summary.get('total_expenses', 0):.2f}",
        f"Total income: ${summary.get('total_income', 0):.2f}",
        f"Net: ${summary.get('net', 0):.2f}",
        "",
        "Top spending categories:",
    ]
    for cat, amt in (summary.get("top_categories") or {}).items():
        lines.append(f"  - {cat}: ${amt:.2f}")

    anomalies = summary.get("anomalies", [])
    if anomalies:
        lines.append(f"\nAnomaly transactions ({len(anomalies)}):")
        for a in anomalies[:5]:
            lines.append(f"  - {a['date']} | {a['description'][:50]} | ${abs(float(a['amount'])):.2f} ({a['anomaly_reason']})")

    return "\n".join(lines)


async def chat(messages: list[dict], financial_summary: dict) -> str:
    """
    Send messages to OpenAI and return assistant reply.
    Falls back to mock response if OPENAI_MOCK=true or no API key.
    """
    context = build_context(financial_summary)
    system = SYSTEM_PROMPT.format(context=context)

    if settings.OPENAI_MOCK or not settings.OPENAI_API_KEY:
        return _mock_response(messages, financial_summary)

    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        full_messages = [{"role": "system", "content": system}] + messages

        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=full_messages,
            max_tokens=512,
            temperature=0.4,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"AI service temporarily unavailable: {str(e)[:100]}. Please try again later."


def _mock_response(messages: list[dict], summary: dict) -> str:
    """Simple rule-based mock for demo/testing without OpenAI."""
    last_msg = messages[-1]["content"].lower() if messages else ""

    if "spend" in last_msg or "category" in last_msg:
        cats = summary.get("top_categories") or {}
        if cats:
            top = list(cats.items())[0]
            return (
                f"Your biggest spending category is **{top[0]}** at ${top[1]:.2f}. "
                f"Consider reviewing these transactions to find potential savings."
            )
        return "Upload some transactions first so I can analyze your spending patterns!"

    if "anomal" in last_msg or "unusual" in last_msg:
        anomalies = summary.get("anomalies", [])
        if anomalies:
            a = anomalies[0]
            return (
                f"I found {len(anomalies)} unusual transaction(s). "
                f"The most notable: **{a['description'][:40]}** on {a['date']} for ${abs(float(a['amount'])):.2f}. "
                f"{a.get('anomaly_reason', '')}"
            )
        return "Great news — no anomalies detected in your recent transactions!"

    if "income" in last_msg or "earn" in last_msg:
        income = summary.get("total_income", 0)
        return f"Your total income in this period is **${income:.2f}**."

    return (
        f"Based on your {summary.get('total_transactions', 0)} transactions, "
        f"you've spent **${summary.get('total_expenses', 0):.2f}** with "
        f"an income of **${summary.get('total_income', 0):.2f}**. "
        f"What would you like to know more about?"
    )
