"""AI Schema 定义。

定义：
- IntentRequest：意图识别请求
- IntentResponse：意图识别响应
- ReplyRequest：回复生成请求
- ReplyResponse：回复生成响应
"""

from typing import Optional
from pydantic import BaseModel, Field


class IntentRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    language: Optional[str] = None
    channel: Optional[str] = None
    session_history: Optional[list[str]] = Field(default_factory=list)


class IntentResponse(BaseModel):
    intent: str
    confidence: int = Field(..., ge=0, le=100)
    entities: dict = Field(default_factory=dict)
    language: str


class SuggestRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    session_id: str
    customer_id: Optional[str] = None
    template_id: Optional[str] = None


class SuggestResponse(BaseModel):
    reply: str
    confidence: int = Field(..., ge=0, le=100)
    template_used: Optional[str] = None


class SentimentRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    language: Optional[str] = None
    culture: Optional[str] = None


class SentimentResponse(BaseModel):
    sentiment: str = Field(..., description="satisfied/neutral/dissatisfied/angry")
    score: int = Field(..., ge=0, le=100)
    keywords: list[str] = Field(default_factory=list)


class VisionRequest(BaseModel):
    image_url: Optional[str] = None
    prompt: Optional[str] = None


class VisionResponse(BaseModel):
    description: str
    labels: list[str] = Field(default_factory=list)
    confidence: int = Field(..., ge=0, le=100)


class SpeechRequest(BaseModel):
    audio_url: str
    language: Optional[str] = None


class SpeechResponse(BaseModel):
    text: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    language: str


class DocumentRequest(BaseModel):
    file_url: str
    file_type: Optional[str] = None


class DocumentResponse(BaseModel):
    extracted_text: str
    summary: str


class PromptConfigRequest(BaseModel):
    type: str
    content: str
    model: Optional[str] = None


class PromptConfigResponse(BaseModel):
    id: str
    name: str
    type: str
    version: int
    is_active: bool


class OCRRequest(BaseModel):
    image_url: str = Field(..., description="URL of the image to extract text from")
    language: Optional[str] = "eng"


class OCRResponse(BaseModel):
    text: str
    confidence: float
    language: str
    model_used: str


class VideoAnalysisRequest(BaseModel):
    video_url: str = Field(..., description="URL of the video to analyze")
    analysis_type: str = Field(default="general", description="Type of analysis: general/product/document/safety/emotion")


class VideoAnalysisResponse(BaseModel):
    video_url: str
    analysis_type: str
    frames_analyzed: int
    summary: str
    model_used: str
