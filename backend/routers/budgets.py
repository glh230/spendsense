"""Budget endpoints: CRUD for monthly spending goals."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.database import get_db
from backend.models.budget import Budget
from backend.models.user import User
from backend.routers.auth import get_current_user

router = APIRouter(prefix="/budgets", tags=["budgets"])


class BudgetCreate(BaseModel):
    category: str
    monthly_limit: float
    month: int
    year: int


class BudgetRead(BaseModel):
    id: int
    category: str
    monthly_limit: float
    month: int
    year: int

    model_config = {"from_attributes": True}


@router.post("/", response_model=BudgetRead, status_code=201)
async def create_budget(
    payload: BudgetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Upsert: replace existing budget for same category+month+year
    result = await db.execute(
        select(Budget).where(
            and_(
                Budget.user_id == current_user.id,
                Budget.category == payload.category,
                Budget.month == payload.month,
                Budget.year == payload.year,
            )
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.monthly_limit = payload.monthly_limit
        await db.flush()
        return existing

    budget = Budget(
        user_id=current_user.id,
        category=payload.category,
        monthly_limit=payload.monthly_limit,
        month=payload.month,
        year=payload.year,
    )
    db.add(budget)
    await db.flush()
    await db.refresh(budget)
    return budget


@router.get("/", response_model=list[BudgetRead])
async def list_budgets(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Budget).where(Budget.user_id == current_user.id))
    return result.scalars().all()


@router.delete("/{budget_id}", status_code=204)
async def delete_budget(
    budget_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Budget).where(and_(Budget.id == budget_id, Budget.user_id == current_user.id))
    )
    b = result.scalar_one_or_none()
    if not b:
        raise HTTPException(status_code=404, detail="Budget not found")
    await db.delete(b)
