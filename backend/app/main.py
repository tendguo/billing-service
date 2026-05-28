from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.exceptions import BillingError, to_http_exception
from app.routers.admin_billing import router as admin_billing_router
from app.routers.billing import router as billing_router
from app.routers.chat import router as chat_router

settings = get_settings()
app = FastAPI(title=settings.app_name)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(billing_router)
app.include_router(admin_billing_router)
app.include_router(chat_router)


@app.exception_handler(BillingError)
def handle_billing_error(_: Request, exc: BillingError) -> JSONResponse:
    http_error = to_http_exception(exc)
    return JSONResponse(status_code=http_error.status_code, content=http_error.detail)


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
