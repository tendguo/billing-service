from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class ModelCostPrice(TimestampMixin, Base):
    __tablename__ = "model_cost_prices"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    billing_model_id: Mapped[int] = mapped_column(ForeignKey("billing_models.id"), nullable=False, index=True)
    input_cost_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    output_cost_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ModelSalePrice(TimestampMixin, Base):
    __tablename__ = "model_sale_prices"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    billing_model_id: Mapped[int] = mapped_column(ForeignKey("billing_models.id"), nullable=False, index=True)
    input_credit_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    output_credit_per_1k_tokens: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
