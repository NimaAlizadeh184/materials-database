import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.material import Material
from app.services.ai import load_materials, stream_recommendation
from app.services.limits import check_chat_limits

router = APIRouter(prefix="/ai", tags=["ai"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    reply: str
    suggested_material_ids: list[int] = []


def get_materials(db: Session = Depends(get_db)) -> list[Material]:
    return load_materials(db)


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(check_chat_limits)])
async def chat(request: ChatRequest, materials: list[Material] = Depends(get_materials)):
    """The whole reply in one response."""
    reply = ""
    async for event in stream_recommendation(request.message, materials):
        if event["type"] == "text":
            reply += event["text"]
        elif event["type"] == "done":
            return ChatResponse(reply=reply, suggested_material_ids=event["suggested_material_ids"])
    raise HTTPException(status_code=502, detail="AI request failed")


@router.post("/chat/stream", dependencies=[Depends(check_chat_limits)])
async def chat_stream(request: ChatRequest, materials: list[Material] = Depends(get_materials)):
    """The reply as it is written: one JSON event per line."""

    async def lines():
        async for event in stream_recommendation(request.message, materials):
            yield json.dumps(event) + "\n"

    return StreamingResponse(
        lines(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
