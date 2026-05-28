from decimal import Decimal

from sqlalchemy import ForeignKey, JSON, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class UsageRecord(TimestampMixin, Base):
    __tablename__ = "usage_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    request_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id"), nullable=False, index=True)
    feature_code: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    model_name: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    input_tokens: Mapped[int] = mapped_column(nullable=False)
    output_tokens: Mapped[int] = mapped_column(nullable=False)
    input_cost_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    output_cost_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    input_credit_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    output_credit_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    actual_cost_cny: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    charged_credits: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    gross_profit_cny: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    provider_raw_usage: Mapped[dict | None] = mapped_column(JSON)
