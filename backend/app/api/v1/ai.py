"""AI Schema 定义。

定义：
- IntentRequest：意图识别请求
- IntentResponse：意图识别响应
- ReplyRequest：回复生成请求
- ReplyResponse：回复生成响应
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user
from app.schemas.ai import (
    IntentRequest,
    IntentResponse,
    SuggestRequest,
    SuggestResponse,
    SentimentRequest,
    SentimentResponse,
    VisionRequest,
    VisionResponse,
    SpeechRequest,
    SpeechResponse,
    DocumentRequest,
    DocumentResponse,
    OCRRequest,
    OCRResponse,
    VideoAnalysisRequest,
    VideoAnalysisResponse,
)
from app.services.ai_service import ai_service
from app.services.ocr_service import ocr_service
from app.services.video_analysis_service import video_analysis_service
from app.schemas.common import success_response

router = APIRouter()


@router.post("/intent", response_model=dict)
async def recognize_intent(
    req: IntentRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await ai_service.recognize_intent(
        message=req.message,
        language=req.language or "en",
        channel=req.channel,
        session_history=req.session_history,
    )
    return success_response(data=result)


@router.post("/suggest", response_model=dict)
async def generate_suggestion(
    req: SuggestRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await ai_service.generate_reply(
        message=req.message,
        intent="consultation",
    )
    return success_response(data=result)


@router.post("/sentiment", response_model=dict)
async def analyze_sentiment(
    req: SentimentRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await ai_service.analyze_sentiment(
        message=req.message,
        language=req.language or "en",
        culture=req.culture,
    )
    return success_response(data=result)


@router.post("/vision", response_model=dict)
async def recognize_vision(
    req: VisionRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    if not req.image_url:
        return {"code": 40001, "message": "image_url is required", "data": None}
    result = await ai_service.analyze_image(
        image_url=req.image_url,
        prompt=req.prompt,
    )
    return success_response(data=result)


@router.post("/speech", response_model=dict)
async def recognize_speech(
    req: SpeechRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await ai_service.transcribe_audio(
        audio_url=req.audio_url,
        language=req.language,
    )
    return success_response(data=result)


@router.post("/document", response_model=dict)
async def parse_document(
    req: DocumentRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await ai_service.parse_document(
        file_url=req.file_url,
        file_type=req.file_type,
    )
    return success_response(data=result)


@router.post("/ocr", response_model=dict)
async def extract_ocr(
    req: OCRRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await ocr_service.extract_text(
        image_url=req.image_url,
        language=req.language or "eng",
    )
    return success_response(data=result)


@router.post("/video-analysis", response_model=dict)
async def analyze_video(
    req: VideoAnalysisRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await video_analysis_service.analyze_video(
        video_url=req.video_url,
        analysis_type=req.analysis_type or "general",
    )
    return success_response(data=result)
