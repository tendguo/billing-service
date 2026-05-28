from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.refund_record import RefundRecord
from app.models.usage_record import UsageRecord
from app.models.wallet_transaction import WalletTransaction, WalletTransactionType
from app.schemas.billing import PrecheckResponse, RefundRequest, RefundResponse, SettleRequest, SettleResponse
from app.services.pricing_service import PricingService
from app.services.wallet_service import WalletService


class SettlementService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.pricing_service = PricingService(db)
        self.wallet_service = WalletService(db)

    def precheck(
        self,
        *,
        user_id: str,
        model_name: str,
        estimated_input_tokens: int,
        estimated_output_tokens: int,
    ) -> PrecheckResponse:
        quote = self.pricing_service.calculate_quote(model_name, estimated_input_tokens, estimated_output_tokens)
        balance = self.wallet_service.get_balance(user_id)
        allowed = balance >= quote.charged_credits
        reason = None if allowed else "insufficient balance"
        return PrecheckResponse(
            allowed=allowed,
            wallet_balance=balance,
            estimated_charged_credits=quote.charged_credits,
            estimated_actual_cost_cny=quote.actual_cost_cny,
            reason=reason,
        )

    def settle(self, request: SettleRequest) -> SettleResponse:
        existing = self.db.scalar(select(UsageRecord).where(UsageRecord.request_id == request.request_id))
        if existing is not None:
            balance = self.wallet_service.get_balance(existing.user_id)
            return SettleResponse(
                request_id=existing.request_id,
                user_id=existing.user_id,
                charged_credits=existing.charged_credits,
                actual_cost_cny=existing.actual_cost_cny,
                gross_profit_cny=existing.gross_profit_cny,
                wallet_balance_after=balance,
            )
        duplicate_transaction = self.db.scalar(
            select(WalletTransaction).where(WalletTransaction.request_id == request.request_id)
        )
        if duplicate_transaction is not None:
            raise ConflictError("request_id has already been used", code="request_id_already_used")

        quote = self.pricing_service.calculate_quote(request.model_name, request.input_tokens, request.output_tokens)
        wallet = self.wallet_service.apply_transaction(
            user_id=request.user_id,
            amount=-quote.charged_credits,
            transaction_type=WalletTransactionType.settle_debit,
            request_id=request.request_id,
            note=f"settle {request.feature_code}",
        )
        usage = UsageRecord(
            request_id=request.request_id,
            user_id=request.user_id,
            feature_code=request.feature_code,
            provider=request.provider,
            model_name=request.model_name,
            input_tokens=request.input_tokens,
            output_tokens=request.output_tokens,
            input_cost_per_1k_tokens=quote.input_cost_per_1k_tokens,
            output_cost_per_1k_tokens=quote.output_cost_per_1k_tokens,
            input_credit_per_1k_tokens=quote.input_credit_per_1k_tokens,
            output_credit_per_1k_tokens=quote.output_credit_per_1k_tokens,
            actual_cost_cny=quote.actual_cost_cny,
            charged_credits=quote.charged_credits,
            gross_profit_cny=quote.gross_profit_cny,
            provider_raw_usage=request.provider_raw_usage,
        )
        self.db.add(usage)
        self.db.flush()
        return SettleResponse(
            request_id=usage.request_id,
            user_id=usage.user_id,
            charged_credits=usage.charged_credits,
            actual_cost_cny=usage.actual_cost_cny,
            gross_profit_cny=usage.gross_profit_cny,
            wallet_balance_after=wallet.balance,
        )

    def refund(self, request: RefundRequest) -> RefundResponse:
        existing = self.db.scalar(select(RefundRecord).where(RefundRecord.request_id == request.request_id))
        if existing is not None:
            balance = self.wallet_service.get_balance(existing.user_id)
            return RefundResponse(
                request_id=existing.request_id,
                original_request_id=existing.original_request_id,
                refunded_credits=existing.refunded_credits,
                wallet_balance_after=balance,
            )
        duplicate_transaction = self.db.scalar(
            select(WalletTransaction).where(WalletTransaction.request_id == request.request_id)
        )
        if duplicate_transaction is not None:
            raise ConflictError("request_id has already been used", code="request_id_already_used")

        usage = self.db.scalar(select(UsageRecord).where(UsageRecord.request_id == request.original_request_id))
        if usage is None:
            raise NotFoundError(
                f"usage record not found: {request.original_request_id}", code="usage_record_not_found"
            )
        if usage.user_id != request.user_id:
            raise ValidationError("refund user_id does not match original usage owner", code="refund_user_mismatch")
        duplicate_refund = self.db.scalar(
            select(RefundRecord).where(RefundRecord.original_request_id == request.original_request_id)
        )
        if duplicate_refund is not None:
            raise ConflictError("original request has already been refunded", code="already_refunded")
        wallet = self.wallet_service.apply_transaction(
            user_id=request.user_id,
            amount=usage.charged_credits,
            transaction_type=WalletTransactionType.refund_credit,
            request_id=request.request_id,
            note=request.reason or f"refund {request.original_request_id}",
        )
        refund_record = RefundRecord(
            request_id=request.request_id,
            original_request_id=request.original_request_id,
            user_id=request.user_id,
            refunded_credits=usage.charged_credits,
            reason=request.reason,
        )
        self.db.add(refund_record)
        self.db.flush()
        return RefundResponse(
            request_id=refund_record.request_id,
            original_request_id=refund_record.original_request_id,
            refunded_credits=refund_record.refunded_credits,
            wallet_balance_after=wallet.balance,
        )
