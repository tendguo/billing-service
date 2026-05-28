from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.chat import ChatCompletionRequest, ChatCompletionResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/completions", response_model=ChatCompletionResponse)
def create_chat_completion(
    request: ChatCompletionRequest, db: Session = Depends(get_db)
) -> ChatCompletionResponse:
    service = ChatService(db)
    return service.create_completion(request)
