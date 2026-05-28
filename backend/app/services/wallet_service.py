from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import InsufficientBalanceError
from app.core.money import ZERO, quantize_amount
from app.models.user import User
from app.models.wallet import CreditWallet
from app.models.wallet_transaction import WalletTransaction, WalletTransactionType


class WalletService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def ensure_user(self, user_id: str) -> User:
        user = self.db.get(User, user_id)
        if user is None:
            user = User(id=user_id)
            self.db.add(user)
            self.db.flush()
        return user

    def get_or_create_wallet(self, user_id: str, for_update: bool = False) -> CreditWallet:
        self.ensure_user(user_id)
        statement = select(CreditWallet).where(CreditWallet.user_id == user_id)
        if for_update:
            statement = statement.with_for_update()
        wallet = self.db.scalar(statement)
        if wallet is None:
            wallet = CreditWallet(user_id=user_id, balance=ZERO)
            self.db.add(wallet)
            self.db.flush()
            if for_update:
                wallet = self.db.scalar(select(CreditWallet).where(CreditWallet.user_id == user_id).with_for_update())
        return wallet

    def get_balance(self, user_id: str) -> Decimal:
        wallet = self.get_or_create_wallet(user_id)
        return wallet.balance

    def has_sufficient_balance(self, user_id: str, amount: Decimal) -> bool:
        return self.get_balance(user_id) >= quantize_amount(amount)

    def apply_transaction(
        self,
        *,
        user_id: str,
        amount: Decimal,
        transaction_type: WalletTransactionType,
        request_id: str | None = None,
        order_no: str | None = None,
        note: str | None = None,
    ) -> CreditWallet:
        wallet = self.get_or_create_wallet(user_id, for_update=True)
        quantized_amount = quantize_amount(amount)
        balance_before = wallet.balance
        balance_after = quantize_amount(balance_before + quantized_amount)
        if balance_after < ZERO:
            raise InsufficientBalanceError("insufficient wallet balance", code="insufficient_balance")
        wallet.balance = balance_after
        self.db.add(
            WalletTransaction(
                user_id=user_id,
                wallet_id=wallet.id,
                request_id=request_id,
                transaction_type=transaction_type.value,
                amount=quantized_amount,
                balance_before=balance_before,
                balance_after=balance_after,
                order_no=order_no,
                note=note,
            )
        )
        self.db.flush()
        return wallet
