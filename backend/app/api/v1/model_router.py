"""AI model router API for model management, routing and fallback."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.services.model_router import ai_model_layer
from app.schemas.common import success_response

router = APIRouter()


@router.get("/models", response_model=dict)
async def list_models(
    req: Request,
    user: CurrentUser = Depends(get_current_user),
):
    """List all registered AI models."""
    result = ai_model_layer.list_models()
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/models/stats", response_model=dict)
async def get_model_stats(
    req: Request,
    model_name: Optional[str] = Query(None),
    user: CurrentUser = Depends(get_current_user),
):
    """Get model usage statistics."""
    if model_name:
        result = ai_model_layer.get_model_stats(model_name)
    else:
        result = ai_model_layer.get_model_stats()
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/models/routing", response_model=dict)
async def get_routing_info(
    req: Request,
    user: CurrentUser = Depends(get_current_user),
):
    """Get current model routing configuration."""
    result = ai_model_layer.get_routing_info()
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/models/switch", response_model=dict)
async def switch_model(
    req: Request,
    capability: str = Query(...),
    model_name: str = Query(...),
    user: CurrentUser = Depends(get_current_user),
):
    """Switch active model for a capability."""
    result = ai_model_layer.switch_model(capability, model_name)
    return success_response(data={"switched": result, "capability": capability, "model": model_name}, request_id=req.state.request_id)


@router.post("/models/intent", response_model=dict)
async def recognize_intent(
    req: Request,
    text: str = Query(...),
    language: str = Query("en"),
    db: Optional[AsyncSession] = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Recognize user intent using AI model router."""
    result = await ai_model_layer.intent_recognition(text, language)
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/models/chat", response_model=dict)
async def chat(
    req: Request,
    prompt: str = Query(...),
    context: Optional[str] = Query(""),
    language: str = Query("en"),
    stream: bool = Query(False),
    db: Optional[AsyncSession] = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Generate conversational response using AI model router."""
    result = await ai_model_layer.generate_response(prompt, context, language, stream)
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/models/sentiment", response_model=dict)
async def analyze_sentiment(
    req: Request,
    text: str = Query(...),
    language: str = Query("en"),
    db: Optional[AsyncSession] = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Analyze sentiment using AI model router."""
    result = await ai_model_layer.analyze_sentiment(text, language)
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/models/translate", response_model=dict)
async def translate(
    req: Request,
    text: str = Query(...),
    source_lang: str = Query(...),
    target_lang: str = Query(...),
    db: Optional[AsyncSession] = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Translate text using AI model router."""
    result = await ai_model_layer.translate(text, source_lang, target_lang)
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/models/classify-ticket", response_model=dict)
async def classify_ticket(
    req: Request,
    title: str = Query(...),
    description: str = Query(""),
    db: Optional[AsyncSession] = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Classify ticket using AI model router."""
    result = await ai_model_layer.classify_ticket(title, description)
    return success_response(data=result, request_id=req.state.request_id)
