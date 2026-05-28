from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.usage_record import UsageRecord
from app.schemas.billing import SettleRequest
from app.schemas.chat import ChatCompletionRequest, ChatCompletionResponse
from app.services.llm_client import LLMClient
from app.services.settlement_service import SettlementService


class ChatService:
    def __init__(self, db: Session, llm_client: LLMClient | None = None) -> None:
        self.db = db
        self.settings = get_settings()
        self.llm_client = llm_client or LLMClient()
        self.settlement_service = SettlementService(db)

    def create_completion(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        existing = self.db.scalar(select(UsageRecord).where(UsageRecord.request_id == request.request_id))
        if existing is not None:
            assistant_message = ""
            if isinstance(existing.provider_raw_usage, dict):
                stored_message = existing.provider_raw_usage.get("assistant_message")
                if isinstance(stored_message, str):
                    assistant_message = stored_message
            wallet_balance_after = self.settlement_service.wallet_service.get_balance(existing.user_id)
            self.db.rollback()
            return ChatCompletionResponse(
                request_id=existing.request_id,
                assistant_message=assistant_message,
                input_tokens=existing.input_tokens,
                output_tokens=existing.output_tokens,
                charged_credits=str(existing.charged_credits),
                actual_cost_cny=str(existing.actual_cost_cny),
                gross_profit_cny=str(existing.gross_profit_cny),
                wallet_balance_after=str(wallet_balance_after),
                provider_raw_usage=existing.provider_raw_usage,
            )

        self.db.rollback()
        model_name = request.model_name or self.settings.default_model_name
        llm_result = self.llm_client.create_chat_completion(
            model_name=model_name,
            messages=[message.model_dump() for message in request.messages],
        )
        provider_raw_usage = {
            **(llm_result.provider_raw_usage or {}),
            "assistant_message": llm_result.assistant_message,
        }
        settle_request = SettleRequest(
            user_id=request.user_id,
            request_id=request.request_id,
            feature_code=request.feature_code,
            provider=self.settings.default_provider,
            model_name=model_name,
            input_tokens=llm_result.input_tokens,
            output_tokens=llm_result.output_tokens,
            provider_raw_usage=provider_raw_usage,
        )
        with self.db.begin():
            settle_response = self.settlement_service.settle(settle_request)
        return ChatCompletionResponse(
            request_id=settle_response.request_id,
            assistant_message=llm_result.assistant_message,
            input_tokens=llm_result.input_tokens,
            output_tokens=llm_result.output_tokens,
            charged_credits=str(settle_response.charged_credits),
            actual_cost_cny=str(settle_response.actual_cost_cny),
            gross_profit_cny=str(settle_response.gross_profit_cny),
            wallet_balance_after=str(settle_response.wallet_balance_after),
            provider_raw_usage=provider_raw_usage,
        )
