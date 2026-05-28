from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.money import ZERO
from app.models.recharge_order import RechargeOrder
from app.models.usage_record import UsageRecord


class StatisticsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def usage_statistics(self, user_id: str) -> dict[str, Decimal | int | str]:
        row = self.db.execute(
            select(
                func.coalesce(func.sum(UsageRecord.input_tokens), 0),
                func.coalesce(func.sum(UsageRecord.output_tokens), 0),
                func.coalesce(func.sum(UsageRecord.actual_cost_cny), ZERO),
                func.coalesce(func.sum(UsageRecord.charged_credits), ZERO),
                func.coalesce(func.sum(UsageRecord.gross_profit_cny), ZERO),
            ).where(UsageRecord.user_id == user_id)
        ).one()
        return {
            "user_id": user_id,
            "total_input_tokens": int(row[0] or 0),
            "total_output_tokens": int(row[1] or 0),
            "total_actual_cost_cny": row[2] or ZERO,
            "total_charged_credits": row[3] or ZERO,
            "total_gross_profit_cny": row[4] or ZERO,
        }

    def profit_statistics(self) -> dict[str, Decimal]:
        recharge_total = self.db.scalar(
            select(func.coalesce(func.sum(RechargeOrder.amount_cny), ZERO)).where(RechargeOrder.status == "paid")
        )
        usage_row = self.db.execute(
            select(
                func.coalesce(func.sum(UsageRecord.charged_credits), ZERO),
                func.coalesce(func.sum(UsageRecord.actual_cost_cny), ZERO),
                func.coalesce(func.sum(UsageRecord.gross_profit_cny), ZERO),
            )
        ).one()
        return {
            "total_recharge_amount_cny": recharge_total or ZERO,
            "total_consumed_credits": usage_row[0] or ZERO,
            "total_actual_cost_cny": usage_row[1] or ZERO,
            "total_gross_profit_cny": usage_row[2] or ZERO,
        }
