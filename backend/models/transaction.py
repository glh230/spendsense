"""Transaction model — individual financial entries parsed from uploads."""
from datetime import date, datetime, timezone
from decimal import Decimal
from sqlalchemy import String, Date, Numeric, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    # Core fields from bank statement
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    description: Mapped[str] = mapped_column(String(512), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    # positive = income, negative = expense
    type: Mapped[str] = mapped_column(String(20), nullable=False, default="expense")  # expense | income | transfer

    # AI-assigned category
    category: Mapped[str] = mapped_column(String(100), nullable=True, index=True)
    subcategory: Mapped[str] = mapped_column(String(100), nullable=True)

    # Anomaly detection
    is_anomaly: Mapped[bool] = mapped_column(Boolean, default=False)
    anomaly_reason: Mapped[str] = mapped_column(Text, nullable=True)

    # Metadata
    source_file: Mapped[str] = mapped_column(String(255), nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship(back_populates="transactions")
