from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class ChatCompletionRequest(BaseModel):
    user_id: str
    request_id: str
    messages: list[ChatMessage] = Field(min_length=1)
    model_name: str | None = None
    feature_code: str = "chat"


class ChatCompletionResponse(BaseModel):
    request_id: str
    assistant_message: str
    input_tokens: int
    output_tokens: int
    charged_credits: str
    actual_cost_cny: str
    gross_profit_cny: str
    wallet_balance_after: str
    provider_raw_usage: dict | None = None
