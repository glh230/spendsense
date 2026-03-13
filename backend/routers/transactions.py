"""
Transaction endpoints: upload CSV, list, stats, anomalies, forecasts.
"""
from datetime import date
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from pydantic import BaseModel
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.database import get_db
from backend.models.transaction import Transaction
from backend.models.user import User
from backend.routers.auth import get_current_user
from backend.services.csv_parser import parse_csv
from backend.services.anomaly import detect_anomalies

router = APIRouter(prefix="/transactions", tags=["transactions"])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


# --- Schemas ---
class TransactionRead(BaseModel):
    id: int
    date: date
    description: str
    amount: float
    type: str
    category: Optional[str]
    subcategory: Optional[str]
    is_anomaly: bool
    anomaly_reason: Optional[str]
    source_file: Optional[str]

    model_config = {"from_attributes": True}


class UploadResult(BaseModel):
    imported: int
    skipped: int
    anomalies_flagged: int
    message: str


class SpendSummary(BaseModel):
    total_transactions: int
    total_expenses: float
    total_income: float
    net: float
    date_range: str
    top_categories: dict[str, float]
    monthly_trend: list[dict]
    anomalies: list[dict]


# --- Routes ---
@router.post("/upload", response_model=UploadResult)
async def upload_csv(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a bank statement CSV and import transactions."""
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 10 MB)")

    try:
        raw_txns = parse_csv(content, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    # Run anomaly detection across the batch
    raw_txns = detect_anomalies(raw_txns)

    anomaly_count = 0
    skipped = 0
    for t in raw_txns:
        txn = Transaction(
            user_id=current_user.id,
            date=t["date"],
            description=t["description"],
            amount=t["amount"],
            type=t["type"],
            category=t["category"],
            subcategory=t["subcategory"],
            source_file=t["source_file"],
            is_anomaly=t["is_anomaly"],
            anomaly_reason=t["anomaly_reason"],
        )
        db.add(txn)
        if t["is_anomaly"]:
            anomaly_count += 1

    await db.flush()
    return UploadResult(
        imported=len(raw_txns),
        skipped=skipped,
        anomalies_flagged=anomaly_count,
        message=f"Successfully imported {len(raw_txns)} transactions ({anomaly_count} anomalies flagged).",
    )


@router.get("/", response_model=list[TransactionRead])
async def list_transactions(
    skip: int = 0,
    limit: int = Query(default=100, le=500),
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    anomalies_only: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List transactions with optional filters."""
    q = select(Transaction).where(Transaction.user_id == current_user.id)
    if category:
        q = q.where(Transaction.category == category)
    if start_date:
        q = q.where(Transaction.date >= start_date)
    if end_date:
        q = q.where(Transaction.date <= end_date)
    if anomalies_only:
        q = q.where(Transaction.is_anomaly == True)
    q = q.order_by(Transaction.date.desc()).offset(skip).limit(limit)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/summary", response_model=SpendSummary)
async def get_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Aggregate financial summary for the current user."""
    result = await db.execute(
        select(Transaction).where(Transaction.user_id == current_user.id)
    )
    transactions = result.scalars().all()

    if not transactions:
        return SpendSummary(
            total_transactions=0,
            total_expenses=0.0,
            total_income=0.0,
            net=0.0,
            date_range="No data",
            top_categories={},
            monthly_trend=[],
            anomalies=[],
        )

    dates = [t.date for t in transactions]
    expenses = sum(abs(float(t.amount)) for t in transactions if t.type == "expense")
    income = sum(float(t.amount) for t in transactions if t.type == "income")

    # Top categories by spend
    cat_spend: dict[str, float] = {}
    for t in transactions:
        if t.type == "expense":
            cat = t.category or "Other"
            cat_spend[cat] = cat_spend.get(cat, 0.0) + abs(float(t.amount))
    top_cats = dict(sorted(cat_spend.items(), key=lambda x: x[1], reverse=True)[:8])

    # Monthly trend
    monthly: dict[str, float] = {}
    for t in transactions:
        if t.type == "expense":
            key = t.date.strftime("%Y-%m")
            monthly[key] = monthly.get(key, 0.0) + abs(float(t.amount))
    monthly_trend = [{"month": k, "amount": v} for k, v in sorted(monthly.items())]

    anomalies = [
        {
            "id": t.id,
            "date": t.date.isoformat(),
            "description": t.description,
            "amount": float(t.amount),
            "category": t.category,
            "anomaly_reason": t.anomaly_reason,
        }
        for t in transactions if t.is_anomaly
    ]

    return SpendSummary(
        total_transactions=len(transactions),
        total_expenses=expenses,
        total_income=income,
        net=income - expenses,
        date_range=f"{min(dates)} to {max(dates)}",
        top_categories=top_cats,
        monthly_trend=monthly_trend,
        anomalies=anomalies,
    )


@router.delete("/{txn_id}", status_code=204)
async def delete_transaction(
    txn_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Transaction).where(
            and_(Transaction.id == txn_id, Transaction.user_id == current_user.id)
        )
    )
    txn = result.scalar_one_or_none()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    await db.delete(txn)
