"""AI chat advisor endpoint."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.database import get_db
from backend.models.chat_message import ChatMessage
from backend.models.transaction import Transaction
from backend.models.user import User
from backend.routers.auth import get_current_user
from backend.routers.transactions import get_summary
from backend.services.ai_chat import chat

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    history_length: int


@router.post("/", response_model=ChatResponse)
async def send_message(
    payload: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send a message to the AI finance advisor and receive a reply."""
    # Load recent chat history (last 10 turns = 20 messages)
    history_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.created_at.desc())
        .limit(20)
    )
    history = list(reversed(history_result.scalars().all()))
    messages = [{"role": m.role, "content": m.content} for m in history]

    # Add new user message
    messages.append({"role": "user", "content": payload.message})

    # Build financial context summary
    summary = await get_summary(db=db, current_user=current_user)
    summary_dict = summary.model_dump()

    # Get AI reply
    reply = await chat(messages, summary_dict)

    # Persist both turns
    db.add(ChatMessage(user_id=current_user.id, role="user", content=payload.message))
    db.add(ChatMessage(user_id=current_user.id, role="assistant", content=reply))
    await db.flush()

    return ChatResponse(reply=reply, history_length=len(messages) + 1)


@router.get("/history")
async def get_history(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(limit)
    )
    return [{"role": m.role, "content": m.content, "created_at": m.created_at} for m in result.scalars().all()]


@router.delete("/history", status_code=204)
async def clear_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ChatMessage).where(ChatMessage.user_id == current_user.id))
    for msg in result.scalars().all():
        await db.delete(msg)
