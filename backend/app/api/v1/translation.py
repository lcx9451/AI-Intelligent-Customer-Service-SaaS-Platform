"""翻译 API 路由。

端点：
- POST /translation/translate - 文本翻译
"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode
from app.services.translation_service import translation_service
from pydantic import BaseModel, Field
from typing import Optional

router = APIRouter()


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000)
    source_lang: str = Field(..., description="Source language code (e.g. en, zh, ja)")
    target_lang: str = Field(..., description="Target language code (e.g. en, zh, ja)")


class DetectLanguageRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class GlossaryRequest(BaseModel):
    action: str = Field(..., description="add/delete/list")
    term: Optional[str] = None
    translation: Optional[str] = None


class BatchTranslateRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=100)
    source_lang: str = Field(..., description="Source language code")
    target_lang: str = Field(..., description="Target language code")


class SpeechTranslateRequest(BaseModel):
    audio_url: str = Field(..., description="URL of the audio file to transcribe and translate")
    source_lang: Optional[str] = None
    target_lang: str = Field(..., description="Target language code for translation")


class TranslationEvaluationRequest(BaseModel):
    source_text: str = Field(..., description="Original source text")
    translated_text: str = Field(..., description="Translated text to evaluate")
    source_lang: str = Field(..., description="Source language code")
    target_lang: str = Field(..., description="Target language code")


@router.post("/batch-translate", response_model=dict)
async def batch_translate(
    req: BatchTranslateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Batch translate multiple texts."""
    results = await translation_service.batch_translate(
        texts=req.texts,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
    )
    return success_response(
        data={
            "results": results,
            "total": len(results),
            "successful": sum(1 for r in results if r["status"] == "success"),
            "failed": sum(1 for r in results if r["status"] == "failed"),
        },
        request_id=request.state.request_id,
    )


@router.post("/translate", response_model=dict)
async def translate_text(
    req: TranslateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Translate text between languages with caching."""
    result = await translation_service.translate(
        text=req.text,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
    )
    return success_response(
        data={
            "translated_text": result,
            "source_lang": req.source_lang,
            "target_lang": req.target_lang,
        },
        request_id=request.state.request_id,
    )


@router.post("/detect", response_model=dict)
async def detect_language(
    req: DetectLanguageRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Detect the language of given text."""
    detected_lang = await translation_service.detect_language(text=req.text)
    return success_response(
        data={
            "detected_language": detected_lang,
            "text": req.text[:100] + "..." if len(req.text) > 100 else req.text,
        },
        request_id=request.state.request_id,
    )


@router.post("/glossary", response_model=dict)
async def manage_glossary(
    req: GlossaryRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Manage translation glossary terms."""
    result = await translation_service.manage_glossary(
        action=req.action,
        tenant_id=str(user.tenant_id),
        term=req.term,
        translation=req.translation,
    )
    if result.get("status") == "error":
        return error_response(
            code=ErrorCode.INVALID_PARAMS,
            message=result.get("message", "Invalid operation"),
            request_id=request.state.request_id,
        )
    return success_response(data=result, request_id=request.state.request_id)


@router.post("/speech-translate", response_model=dict)
async def speech_translate(
    req: SpeechTranslateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Transcribe audio and translate to target language."""
    from app.services.ai_service import ai_service

    transcription = await ai_service.transcribe_audio(
        audio_url=req.audio_url,
        language=req.source_lang,
    )
    
    if not transcription.get("text"):
        return error_response(
            code=ErrorCode.AI_MODEL_CALL_FAILED,
            message="Audio transcription failed",
            request_id=request.state.request_id,
        )
    
    translated = await translation_service.translate(
        text=transcription["text"],
        source_lang=transcription.get("language", req.source_lang or "en"),
        target_lang=req.target_lang,
    )
    
    return success_response(
        data={
            "transcribed_text": transcription["text"],
            "transcribed_language": transcription.get("language", req.source_lang or "en"),
            "translated_text": translated,
            "target_language": req.target_lang,
            "transcription_confidence": transcription.get("confidence", 0),
        },
        request_id=request.state.request_id,
    )


@router.post("/evaluate", response_model=dict)
async def evaluate_translation(
    req: TranslationEvaluationRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Evaluate translation quality."""
    from app.services.ai_service import ai_service

    prompt = (
        f"Evaluate the quality of this translation from {req.source_lang} to {req.target_lang}.\n\n"
        f"Source text: {req.source_text}\n"
        f"Translated text: {req.translated_text}\n\n"
        f"Provide a quality score (0-100), fluency (0-100), accuracy (0-100), "
        f"and identify any issues.\n\n"
        f"Respond in JSON format:\n"
        f'{{"overall_score": <0-100>, "fluency": <0-100>, "accuracy": <0-100>, '
        f'"issues": ["issue1", "issue2"], "feedback": "<brief feedback>"}}'
    )
    
    result = await ai_service._call_model(prompt, model_type="translation_evaluation")
    
    try:
        import json
        evaluation = json.loads(result)
    except:
        evaluation = {
            "overall_score": 70,
            "fluency": 70,
            "accuracy": 70,
            "issues": ["Unable to parse detailed evaluation"],
            "feedback": "Translation appears reasonable but detailed evaluation unavailable",
        }
    
    return success_response(
        data=evaluation,
        request_id=request.state.request_id,
    )
