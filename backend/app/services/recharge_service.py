from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.money import quantize_amount
from app.models.recharge_order import RechargeOrder
from app.models.wallet_transaction import WalletTransaction, WalletTransactionType
from app.services.wallet_service import WalletService


class RechargeService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.wallet_service = WalletService(db)

    def create_order(self, user_id: str, amount_cny: Decimal) -> RechargeOrder:
        amount = quantize_amount(amount_cny)
        order = RechargeOrder(
            order_no=f"ro_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}_{uuid4().hex[:8]}",
            user_id=user_id,
            amount_cny=amount,
            credits=amount,
            status="pending",
        )
        self.db.add(order)
        self.db.flush()
        return order

    def mark_order_paid(self, order_no: str) -> RechargeOrder:
        order = self.db.scalar(select(RechargeOrder).where(RechargeOrder.order_no == order_no))
        if order is None:
            raise NotFoundError(f"recharge order not found: {order_no}", code="recharge_order_not_found")
        if order.status == "paid":
            return order
        duplicate = self.db.scalar(select(WalletTransaction).where(WalletTransaction.order_no == order_no))
        if duplicate is not None:
            order.status = "paid"
            self.db.flush()
            return order
        self.wallet_service.apply_transaction(
            user_id=order.user_id,
            amount=order.credits,
            transaction_type=WalletTransactionType.recharge,
            order_no=order.order_no,
            note="mock paid recharge",
        )
        order.status = "paid"
        self.db.flush()
        return order

    def list_orders(self, user_id: str | None = None) -> list[RechargeOrder]:
        statement = select(RechargeOrder).order_by(RechargeOrder.created_at.desc())
        if user_id:
            statement = statement.where(RechargeOrder.user_id == user_id)
        return list(self.db.scalars(statement).all())
