from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BillingModelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    provider: str
    model_name: str
    enabled: bool


class PrecheckRequest(BaseModel):
    user_id: str
    feature_code: str
    model_name: str
    estimated_input_tokens: int = Field(ge=0)
    estimated_output_tokens: int = Field(ge=0)


class PrecheckResponse(BaseModel):
    allowed: bool
    wallet_balance: Decimal
    estimated_charged_credits: Decimal
    estimated_actual_cost_cny: Decimal
    reason: str | None = None


class SettleRequest(BaseModel):
    user_id: str
    request_id: str
    feature_code: str
    provider: str
    model_name: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    provider_raw_usage: dict[str, Any] | None = None


class SettleResponse(BaseModel):
    request_id: str
    user_id: str
    charged_credits: Decimal
    actual_cost_cny: Decimal
    gross_profit_cny: Decimal
    wallet_balance_after: Decimal


class RefundRequest(BaseModel):
    user_id: str
    request_id: str
    original_request_id: str
    reason: str | None = None


class RefundResponse(BaseModel):
    request_id: str
    original_request_id: str
    refunded_credits: Decimal
    wallet_balance_after: Decimal


class WalletResponse(BaseModel):
    user_id: str
    balance: Decimal


class WalletTransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: str
    request_id: str | None
    transaction_type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    order_no: str | None
    note: str | None
    created_at: datetime
    updated_at: datetime


class UsageRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    request_id: str
    user_id: str
    feature_code: str
    provider: str
    model_name: str
    input_tokens: int
    output_tokens: int
    actual_cost_cny: Decimal
    charged_credits: Decimal
    gross_profit_cny: Decimal
    created_at: datetime
    updated_at: datetime


class UsageStatisticsResponse(BaseModel):
    user_id: str
    total_input_tokens: int
    total_output_tokens: int
    total_actual_cost_cny: Decimal
    total_charged_credits: Decimal
    total_gross_profit_cny: Decimal


class RechargeOrderCreateRequest(BaseModel):
    user_id: str
    amount_cny: Decimal = Field(gt=0)


class RechargeOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_no: str
    user_id: str
    amount_cny: Decimal
    credits: Decimal
    status: str
    created_at: datetime
    updated_at: datetime
