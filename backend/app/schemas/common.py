from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class APIResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class BalanceResponse(APIResponse):
    user_id: str
    balance: Decimal


class PaginationResponse(BaseModel):
    total: int
    items: list


class TimestampedResponse(APIResponse):
    created_at: datetime
    updated_at: datetime
