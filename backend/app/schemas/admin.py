from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BillingModelCreateRequest(BaseModel):
    provider: str
    model_name: str
    enabled: bool = True


class BillingModelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider: str
    model_name: str
    enabled: bool
    created_at: datetime
    updated_at: datetime


class PriceCreateRequest(BaseModel):
    model_name: str
    input_cost_per_1k_tokens: Decimal = Field(ge=0)
    output_cost_per_1k_tokens: Decimal = Field(ge=0)
    input_credit_per_1k_tokens: Decimal = Field(ge=0)
    output_credit_per_1k_tokens: Decimal = Field(ge=0)


class PriceResponse(BaseModel):
    model_name: str
    input_cost_per_1k_tokens: Decimal
    output_cost_per_1k_tokens: Decimal
    input_credit_per_1k_tokens: Decimal
    output_credit_per_1k_tokens: Decimal
    effective_at: datetime


class ProfitStatisticsResponse(BaseModel):
    total_recharge_amount_cny: Decimal
    total_consumed_credits: Decimal
    total_actual_cost_cny: Decimal
    total_gross_profit_cny: Decimal
