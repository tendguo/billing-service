from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, PricingNotConfiguredError
from app.core.money import quantize_amount
from app.models.billing_model import BillingModel
from app.models.model_price import ModelCostPrice, ModelSalePrice


@dataclass
class PricingQuote:
    input_cost_per_1k_tokens: Decimal
    output_cost_per_1k_tokens: Decimal
    input_credit_per_1k_tokens: Decimal
    output_credit_per_1k_tokens: Decimal
    actual_cost_cny: Decimal
    charged_credits: Decimal
    gross_profit_cny: Decimal


class PricingService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_model(self, model_name: str) -> BillingModel:
        model = self.db.scalar(select(BillingModel).where(BillingModel.model_name == model_name))
        if model is None:
            raise NotFoundError(f"billing model not found: {model_name}", code="model_not_found")
        if not model.enabled:
            raise PricingNotConfiguredError(f"billing model is disabled: {model_name}", code="model_disabled")
        return model

    def get_active_prices(self, model_name: str) -> tuple[ModelCostPrice, ModelSalePrice]:
        model = self.get_model(model_name)
        cost_price = self.db.scalar(
            select(ModelCostPrice)
            .where(ModelCostPrice.billing_model_id == model.id, ModelCostPrice.is_active.is_(True))
            .order_by(ModelCostPrice.effective_at.desc(), ModelCostPrice.id.desc())
            .limit(1)
        )
        sale_price = self.db.scalar(
            select(ModelSalePrice)
            .where(ModelSalePrice.billing_model_id == model.id, ModelSalePrice.is_active.is_(True))
            .order_by(ModelSalePrice.effective_at.desc(), ModelSalePrice.id.desc())
            .limit(1)
        )
        if cost_price is None or sale_price is None:
            raise PricingNotConfiguredError(
                f"active prices not configured for model: {model_name}", code="price_not_configured"
            )
        return cost_price, sale_price

    def create_price_version(
        self,
        model_name: str,
        input_cost_per_1k_tokens: Decimal,
        output_cost_per_1k_tokens: Decimal,
        input_credit_per_1k_tokens: Decimal,
        output_credit_per_1k_tokens: Decimal,
    ) -> None:
        model = self.get_model(model_name)
        now = datetime.now(timezone.utc)
        self.db.query(ModelCostPrice).filter(ModelCostPrice.billing_model_id == model.id).update({"is_active": False})
        self.db.query(ModelSalePrice).filter(ModelSalePrice.billing_model_id == model.id).update({"is_active": False})
        self.db.add(
            ModelCostPrice(
                billing_model_id=model.id,
                input_cost_per_1k_tokens=quantize_amount(input_cost_per_1k_tokens),
                output_cost_per_1k_tokens=quantize_amount(output_cost_per_1k_tokens),
                is_active=True,
                effective_at=now,
            )
        )
        self.db.add(
            ModelSalePrice(
                billing_model_id=model.id,
                input_credit_per_1k_tokens=quantize_amount(input_credit_per_1k_tokens),
                output_credit_per_1k_tokens=quantize_amount(output_credit_per_1k_tokens),
                is_active=True,
                effective_at=now,
            )
        )

    def calculate_quote(self, model_name: str, input_tokens: int, output_tokens: int) -> PricingQuote:
        cost_price, sale_price = self.get_active_prices(model_name)
        actual_cost_cny = quantize_amount(
            (Decimal(input_tokens) / Decimal("1000")) * cost_price.input_cost_per_1k_tokens
            + (Decimal(output_tokens) / Decimal("1000")) * cost_price.output_cost_per_1k_tokens
        )
        charged_credits = quantize_amount(
            (Decimal(input_tokens) / Decimal("1000")) * sale_price.input_credit_per_1k_tokens
            + (Decimal(output_tokens) / Decimal("1000")) * sale_price.output_credit_per_1k_tokens
        )
        gross_profit_cny = quantize_amount(charged_credits - actual_cost_cny)
        return PricingQuote(
            input_cost_per_1k_tokens=cost_price.input_cost_per_1k_tokens,
            output_cost_per_1k_tokens=cost_price.output_cost_per_1k_tokens,
            input_credit_per_1k_tokens=sale_price.input_credit_per_1k_tokens,
            output_credit_per_1k_tokens=sale_price.output_credit_per_1k_tokens,
            actual_cost_cny=actual_cost_cny,
            charged_credits=charged_credits,
            gross_profit_cny=gross_profit_cny,
        )
