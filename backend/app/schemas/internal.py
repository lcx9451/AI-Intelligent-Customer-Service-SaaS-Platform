"""Internal data types for service layer communication."""

from dataclasses import dataclass, field


@dataclass
class KnowledgeResult:
    """Result from knowledge base search."""
    context: str = ""
    sources: list[str] = field(default_factory=list)


@dataclass
class IntentResult:
    """Result from intent recognition."""
    intent: str = "consultation"
    confidence: int = 70
    entities: dict = field(default_factory=dict)
    language: str = "en"


@dataclass
class SentimentResult:
    """Result from sentiment analysis."""
    sentiment: str = "neutral"
    score: int = 50
    keywords: list[str] = field(default_factory=list)


@dataclass
class AIReplyResult:
    """Result from AI reply generation."""
    reply: str = ""
    confidence: int = 85
    model_used: str = "qwen-max"
    sources: list[str] = field(default_factory=list)


@dataclass
class ChatResponse:
    """Complete chat response returned to API layer."""
    session_id: str = ""
    message_id: str = ""
    reply: str = ""
    reply_id: str = ""
    intent: str = "consultation"
    confidence: int = 70
    sentiment: str = "neutral"
    needs_human: bool = False
    sources: list[str] = field(default_factory=list)
    model_used: str = "qwen-max"
