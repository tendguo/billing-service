from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.usage_record import UsageRecord
from app.models.wallet_transaction import WalletTransaction
from app.schemas.billing import (
    PrecheckRequest,
    PrecheckResponse,
    RechargeOrderCreateRequest,
    RechargeOrderResponse,
    RefundRequest,
    RefundResponse,
    SettleRequest,
    SettleResponse,
    UsageRecordResponse,
    UsageStatisticsResponse,
    WalletResponse,
    WalletTransactionResponse,
)
from app.services.recharge_service import RechargeService
from app.services.settlement_service import SettlementService
from app.services.statistics_service import StatisticsService
from app.services.wallet_service import WalletService

router = APIRouter(prefix="/billing", tags=["billing"])


@router.post("/precheck", response_model=PrecheckResponse)
def precheck(request: PrecheckRequest, db: Session = Depends(get_db)) -> PrecheckResponse:
    service = SettlementService(db)
    return service.precheck(
        user_id=request.user_id,
        model_name=request.model_name,
        estimated_input_tokens=request.estimated_input_tokens,
        estimated_output_tokens=request.estimated_output_tokens,
    )


@router.post("/settle", response_model=SettleResponse)
def settle(request: SettleRequest, db: Session = Depends(get_db)) -> SettleResponse:
    service = SettlementService(db)
    with db.begin():
        response = service.settle(request)
    return response


@router.post("/refund", response_model=RefundResponse)
def refund(request: RefundRequest, db: Session = Depends(get_db)) -> RefundResponse:
    service = SettlementService(db)
    with db.begin():
        response = service.refund(request)
    return response


@router.get("/wallet", response_model=WalletResponse)
def wallet(user_id: str = Query(...), db: Session = Depends(get_db)) -> WalletResponse:
    service = WalletService(db)
    return WalletResponse(user_id=user_id, balance=service.get_balance(user_id))


@router.get("/wallet/transactions", response_model=list[WalletTransactionResponse])
def wallet_transactions(
    user_id: str = Query(...),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> list[WalletTransactionResponse]:
    statement = (
        select(WalletTransaction)
        .where(WalletTransaction.user_id == user_id)
        .order_by(WalletTransaction.created_at.desc(), WalletTransaction.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


@router.get("/usage/records", response_model=list[UsageRecordResponse])
def usage_records(
    user_id: str = Query(...),
    feature_code: str | None = Query(None),
    model_name: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> list[UsageRecordResponse]:
    statement = select(UsageRecord).where(UsageRecord.user_id == user_id)
    if feature_code:
        statement = statement.where(UsageRecord.feature_code == feature_code)
    if model_name:
        statement = statement.where(UsageRecord.model_name == model_name)
    statement = statement.order_by(UsageRecord.created_at.desc(), UsageRecord.id.desc()).offset(offset).limit(limit)
    return list(db.scalars(statement).all())


@router.get("/usage/statistics", response_model=UsageStatisticsResponse)
def usage_statistics(user_id: str = Query(...), db: Session = Depends(get_db)) -> UsageStatisticsResponse:
    service = StatisticsService(db)
    return UsageStatisticsResponse(**service.usage_statistics(user_id))


@router.post("/recharge/orders", response_model=RechargeOrderResponse)
def create_recharge_order(
    request: RechargeOrderCreateRequest, db: Session = Depends(get_db)
) -> RechargeOrderResponse:
    service = RechargeService(db)
    with db.begin():
        order = service.create_order(request.user_id, request.amount_cny)
    return order


@router.post("/recharge/orders/{order_no}/mock-paid", response_model=RechargeOrderResponse)
def mark_recharge_order_paid(order_no: str, db: Session = Depends(get_db)) -> RechargeOrderResponse:
    service = RechargeService(db)
    with db.begin():
        order = service.mark_order_paid(order_no)
    return order


@router.get("/recharge/orders", response_model=list[RechargeOrderResponse])
def recharge_orders(
    user_id: str | None = Query(None),
    db: Session = Depends(get_db),
) -> list[RechargeOrderResponse]:
    service = RechargeService(db)
    return service.list_orders(user_id)
