from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select

from app.core.config import get_settings
from app.core.db import SessionLocal
from app.models.billing_model import BillingModel
from app.models.model_price import ModelCostPrice, ModelSalePrice


def seed() -> None:
    settings = get_settings()
    with SessionLocal.begin() as db:
        model = db.scalar(select(BillingModel).where(BillingModel.model_name == settings.default_model_name))
        if model is None:
            model = BillingModel(
                provider=settings.default_provider,
                model_name=settings.default_model_name,
                enabled=True,
            )
            db.add(model)
            db.flush()
        cost_price = db.scalar(
            select(ModelCostPrice)
            .where(ModelCostPrice.billing_model_id == model.id, ModelCostPrice.is_active.is_(True))
            .limit(1)
        )
        sale_price = db.scalar(
            select(ModelSalePrice)
            .where(ModelSalePrice.billing_model_id == model.id, ModelSalePrice.is_active.is_(True))
            .limit(1)
        )
        now = datetime.now(timezone.utc)
        if cost_price is None:
            db.add(
                ModelCostPrice(
                    billing_model_id=model.id,
                    input_cost_per_1k_tokens=Decimal(settings.default_cost_input_per_1k_tokens),
                    output_cost_per_1k_tokens=Decimal(settings.default_cost_output_per_1k_tokens),
                    is_active=True,
                    effective_at=now,
                )
            )
        if sale_price is None:
            db.add(
                ModelSalePrice(
                    billing_model_id=model.id,
                    input_credit_per_1k_tokens=Decimal(settings.default_sale_input_per_1k_tokens),
                    output_credit_per_1k_tokens=Decimal(settings.default_sale_output_per_1k_tokens),
                    is_active=True,
                    effective_at=now,
                )
            )


if __name__ == "__main__":
    seed()
