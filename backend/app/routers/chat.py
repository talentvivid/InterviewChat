from __future__ import annotations

import json
from typing import Optional

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from ..schemas import ChatRequest, ChatResponse, Profile
from ..logic import pipeline, classifier
from .profile import load_profile

router = APIRouter(prefix="/api", tags=["chat"])


def _resolve_profile(req_profile: Optional[Profile]) -> Profile:
    return req_profile or load_profile()


@router.get("/intents")
def list_intents():
    return [
        {"key": i.key, "label": i.label, "pattern": i.pattern}
        for i in classifier.INTENTS
    ]


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    profile = _resolve_profile(req.profile)
    reply, classification, pattern_key, mode_used, provider_used, model_used = pipeline.answer(
        req.message, profile, req.mode, req.style, req.provider, req.model
    )
    return ChatResponse(
        reply=reply,
        session_id=req.session_id or "",
        intent=classification.intent,
        intent_label=classification.label,
        confidence=classification.confidence,
        pattern=pattern_key,
        mode_used=mode_used,
        provider_used=provider_used,
        model_used=model_used,
    )


@router.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    profile = _resolve_profile(req.profile)

    def event_source():
        for event in pipeline.stream(
            req.message, profile, req.mode, req.style, req.provider, req.model
        ):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(
        event_source(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/classify")
def classify_only(message: str = Query(..., min_length=1)):
    c = classifier.classify(message)
    return c.model_dump()
