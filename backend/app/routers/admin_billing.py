from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.billing_model import BillingModel
from app.models.model_price import ModelCostPrice, ModelSalePrice
from app.schemas.admin import (
    BillingModelCreateRequest,
    BillingModelResponse,
    PriceCreateRequest,
    PriceResponse,
    ProfitStatisticsResponse,
)
from app.services.pricing_service import PricingService
from app.services.statistics_service import StatisticsService

router = APIRouter(prefix="/admin/billing", tags=["admin-billing"])


@router.get("/models", response_model=list[BillingModelResponse])
def list_models(db: Session = Depends(get_db)) -> list[BillingModelResponse]:
    statement = select(BillingModel).order_by(BillingModel.created_at.desc(), BillingModel.id.desc())
    return list(db.scalars(statement).all())


@router.post("/models", response_model=BillingModelResponse)
def create_model(request: BillingModelCreateRequest, db: Session = Depends(get_db)) -> BillingModelResponse:
    model = BillingModel(provider=request.provider, model_name=request.model_name, enabled=request.enabled)
    with db.begin():
        db.add(model)
        db.flush()
    return model


@router.get("/prices", response_model=list[PriceResponse])
def list_prices(db: Session = Depends(get_db)) -> list[PriceResponse]:
    models = list(db.scalars(select(BillingModel)).all())
    result: list[PriceResponse] = []
    for model in models:
        cost_price = db.scalar(
            select(ModelCostPrice)
            .where(ModelCostPrice.billing_model_id == model.id, ModelCostPrice.is_active.is_(True))
            .order_by(ModelCostPrice.effective_at.desc(), ModelCostPrice.id.desc())
            .limit(1)
        )
        sale_price = db.scalar(
            select(ModelSalePrice)
            .where(ModelSalePrice.billing_model_id == model.id, ModelSalePrice.is_active.is_(True))
            .order_by(ModelSalePrice.effective_at.desc(), ModelSalePrice.id.desc())
            .limit(1)
        )
        if cost_price is None or sale_price is None:
            continue
        result.append(
            PriceResponse(
                model_name=model.model_name,
                input_cost_per_1k_tokens=cost_price.input_cost_per_1k_tokens,
                output_cost_per_1k_tokens=cost_price.output_cost_per_1k_tokens,
                input_credit_per_1k_tokens=sale_price.input_credit_per_1k_tokens,
                output_credit_per_1k_tokens=sale_price.output_credit_per_1k_tokens,
                effective_at=max(cost_price.effective_at, sale_price.effective_at),
            )
        )
    return result


@router.post("/prices", response_model=list[PriceResponse])
def create_price(request: PriceCreateRequest, db: Session = Depends(get_db)) -> list[PriceResponse]:
    service = PricingService(db)
    with db.begin():
        service.create_price_version(
            model_name=request.model_name,
            input_cost_per_1k_tokens=request.input_cost_per_1k_tokens,
            output_cost_per_1k_tokens=request.output_cost_per_1k_tokens,
            input_credit_per_1k_tokens=request.input_credit_per_1k_tokens,
            output_credit_per_1k_tokens=request.output_credit_per_1k_tokens,
        )
    return list_prices(db)


@router.get("/profit/statistics", response_model=ProfitStatisticsResponse)
def profit_statistics(db: Session = Depends(get_db)) -> ProfitStatisticsResponse:
    service = StatisticsService(db)
    return ProfitStatisticsResponse(**service.profit_statistics())
