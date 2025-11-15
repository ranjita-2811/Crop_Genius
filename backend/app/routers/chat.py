from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from ..config import get_settings
from ..dependencies import get_database
from ..schemas.chat import ChatRequest, ChatResponse
from ..services.assistant import generate_chat_response

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat_with_assistant(
    payload: ChatRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ChatResponse:
    settings = get_settings()
    ai_response = await generate_chat_response(payload.model_dump())
    response = ChatResponse(**ai_response)

    # Store in database (optional, won't fail if MongoDB unavailable)
    if db is not None:
        try:
            await db[settings.mongo_collection_chats].insert_one(
                {
                    "created_at": datetime.now(timezone.utc),
                    "request": payload.model_dump(),
                    "response": response.model_dump(),
                }
            )
        except Exception as db_err:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Failed to store chat in database: {db_err}")

    return response

