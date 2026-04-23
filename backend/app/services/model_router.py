"""AI model abstraction layer with multi-model routing, registry and fallback strategies."""

import time
from typing import Optional
from enum import Enum
from dataclasses import dataclass, field

from app.core.logging import get_logger
logger = get_logger()


class ModelCapability(str, Enum):
    INTENT_RECOGNITION = "intent_recognition"
    CONVERSATION = "conversation"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    ENTITY_EXTRACTION = "entity_extraction"
    TICKET_CLASSIFICATION = "ticket_classification"
    TRANSLATION = "translation"
    IMAGE_ANALYSIS = "image_analysis"
    SPEECH_RECOGNITION = "speech_recognition"


class ModelStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


class ModelProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    QWEN = "qwen"
    LOCAL = "local"


@dataclass
class ModelConfig:
    """Configuration for a single AI model."""
    name: str
    provider: ModelProvider
    capability: ModelCapability
    model_id: str  # Actual model identifier (e.g., "gpt-4o")
    max_tokens: int = 4096
    temperature: float = 0.7
    timeout_seconds: float = 30.0
    cost_per_1k_tokens: float = 0.01
    supports_streaming: bool = True
    context_window: int = 128000
    
    # Routing weights
    quality_score: float = 1.0  # 0-1, higher = better quality
    latency_score: float = 1.0  # 0-1, higher = faster
    cost_score: float = 1.0     # 0-1, higher = cheaper
    
    def __repr__(self):
        return f"<ModelConfig(name={self.name}, provider={self.provider.value}, capability={self.capability.value})>"


@dataclass
class ModelRegistry:
    """Central registry of all available AI models."""
    models: dict = field(default_factory=dict)  # capability -> [ModelConfig]
    active_models: dict = field(default_factory=dict)  # capability -> ModelConfig
    health_status: dict = field(default_factory=dict)  # model_name -> ModelStatus
    usage_stats: dict = field(default_factory=dict)  # model_name -> {calls, errors, avg_latency}
    
    def register(self, config: ModelConfig):
        """Register a model in the registry."""
        if config.capability not in self.models:
            self.models[config.capability] = []
        self.models[config.capability].append(config)
        self.active_models[config.capability] = config
        self.health_status[config.name] = ModelStatus.HEALTHY
        self.usage_stats[config.name] = {"calls": 0, "errors": 0, "total_latency": 0}
        logger.info(f"Registered model: {config.name} ({config.provider.value}/{config.model_id})")
    
    def get_models_for_capability(self, capability: ModelCapability) -> list:
        """Get all models for a capability, sorted by quality."""
        models = self.models.get(capability, [])
        return sorted(models, key=lambda m: m.quality_score, reverse=True)
    
    def get_active_model(self, capability: ModelCapability) -> Optional[ModelConfig]:
        """Get the currently active model for a capability."""
        return self.active_models.get(capability)
    
    def switch_model(self, capability: ModelCapability, model_name: str) -> bool:
        """Switch active model for a capability."""
        models = self.models.get(capability, [])
        for model in models:
            if model.name == model_name:
                self.active_models[capability] = model
                logger.info(f"Switched {capability.value} to {model_name}")
                return True
        return False
    
    def update_health(self, model_name: str, status: ModelStatus):
        """Update model health status."""
        self.health_status[model_name] = status
    
    def record_usage(self, model_name: str, latency: float, error: bool = False):
        """Record model usage for statistics."""
        if model_name not in self.usage_stats:
            self.usage_stats[model_name] = {"calls": 0, "errors": 0, "total_latency": 0}
        
        stats = self.usage_stats[model_name]
        stats["calls"] += 1
        stats["total_latency"] += latency
        if error:
            stats["errors"] += 1
    
    def get_model_stats(self, model_name: str) -> dict:
        """Get usage statistics for a model."""
        stats = self.usage_stats.get(model_name, {"calls": 0, "errors": 0, "total_latency": 0})
        return {
            "calls": stats["calls"],
            "errors": stats["errors"],
            "error_rate": round(stats["errors"] / max(stats["calls"], 1) * 100, 1),
            "avg_latency_ms": round(stats["total_latency"] / max(stats["calls"], 1) * 1000, 1),
            "health": self.health_status.get(model_name, ModelStatus.UNAVAILABLE).value,
        }
    
    def get_all_stats(self) -> dict:
        """Get statistics for all models."""
        return {name: self.get_model_stats(name) for name in self.usage_stats}


class ModelRouter:
    """Router that selects the best model for each request based on context."""
    
    def __init__(self, registry: ModelRegistry):
        self.registry = registry
        self.max_retries = 3
        self.circuit_breaker_threshold = 0.5  # 50% error rate triggers circuit breaker
        self.circuit_breaker_cooldown = 60  # seconds
    
    def select_model(
        self,
        capability: ModelCapability,
        priority: str = "quality",  # quality/cost/latency/balanced
        language: str = "en",
    ) -> Optional[ModelConfig]:
        """Select the best model for the given context."""
        models = self.registry.get_models_for_capability(capability)
        
        if not models:
            return None
        
        # Filter out unavailable models
        available = [m for m in models if self.registry.health_status.get(m.name) != ModelStatus.UNAVAILABLE]
        if not available:
            return None
        
        # Select based on priority
        if priority == "quality":
            return available[0]  # Already sorted by quality
        elif priority == "cost":
            return min(available, key=lambda m: m.cost_per_1k_tokens)
        elif priority == "latency":
            return max(available, key=lambda m: m.latency_score)
        else:  # balanced
            return max(available, key=lambda m: m.quality_score * 0.4 + m.cost_score * 0.3 + m.latency_score * 0.3)
    
    async def execute_with_fallback(
        self,
        capability: ModelCapability,
        execute_fn,
        priority: str = "quality",
        **kwargs,
    ) -> dict:
        """Execute model call with automatic fallback to backup models."""
        models = self.registry.get_models_for_capability(capability)
        available = [m for m in models if self.registry.health_status.get(m.name) != ModelStatus.UNAVAILABLE]
        
        last_error = None
        for i, model in enumerate(available[:self.max_retries]):
            try:
                start_time = time.time()
                result = await execute_fn(model, **kwargs)
                latency = time.time() - start_time
                
                self.registry.record_usage(model.name, latency)
                return {
                    "success": True,
                    "result": result,
                    "model": model.name,
                    "provider": model.provider.value,
                    "latency_ms": round(latency * 1000, 1),
                    "fallback_count": i,
                }
            except Exception as e:
                last_error = e
                latency = time.time() - start_time if 'start_time' in dir() else 0
                self.registry.record_usage(model.name, latency, error=True)
                
                logger.warning(f"Model {model.name} failed (attempt {i+1}): {e}")
                
                # Update health if too many errors
                stats = self.registry.usage_stats.get(model.name, {})
                error_rate = stats.get("errors", 0) / max(stats.get("calls", 1), 1)
                if error_rate > self.circuit_breaker_threshold:
                    self.registry.update_health(model.name, ModelStatus.UNAVAILABLE)
                    logger.warning(f"Circuit breaker triggered for {model.name}")
        
        return {
            "success": False,
            "error": str(last_error),
            "model": None,
            "fallback_count": len(available),
        }


class AIModelLayer:
    """Main AI model abstraction layer facade."""
    
    def __init__(self):
        self.registry = ModelRegistry()
        self.router = ModelRouter(self.registry)
        self._initialized = False
    
    def initialize(self, config: dict = None):
        """Initialize the model layer with available models."""
        if self._initialized:
            return
        
        config = config or {}
        
        # Register default models
        self._register_default_models(config)
        
        self._initialized = True
        logger.info(f"AI Model Layer initialized with {len(self.registry.models)} capabilities")
    
    def _register_default_models(self, config: dict):
        """Register all available AI models."""
        openai_key = config.get("openai_api_key", "")
        anthropic_key = config.get("anthropic_api_key", "")
        qwen_key = config.get("qwen_api_key", "")
        
        # Intent Recognition
        self.registry.register(ModelConfig(
            name="gpt-4o-intent",
            provider=ModelProvider.OPENAI,
            capability=ModelCapability.INTENT_RECOGNITION,
            model_id="gpt-4o",
            quality_score=0.95,
            cost_per_1k_tokens=0.025,
            context_window=128000,
        ))
        self.registry.register(ModelConfig(
            name="claude-intent",
            provider=ModelProvider.ANTHROPIC,
            capability=ModelCapability.INTENT_RECOGNITION,
            model_id="claude-3-5-sonnet-20241022",
            quality_score=0.92,
            cost_per_1k_tokens=0.015,
            context_window=200000,
        ))
        
        # Conversation
        self.registry.register(ModelConfig(
            name="gpt-4o-chat",
            provider=ModelProvider.OPENAI,
            capability=ModelCapability.CONVERSATION,
            model_id="gpt-4o",
            quality_score=0.95,
            cost_per_1k_tokens=0.025,
            supports_streaming=True,
            context_window=128000,
        ))
        self.registry.register(ModelConfig(
            name="claude-chat",
            provider=ModelProvider.ANTHROPIC,
            capability=ModelCapability.CONVERSATION,
            model_id="claude-3-5-sonnet-20241022",
            quality_score=0.93,
            cost_per_1k_tokens=0.015,
            supports_streaming=True,
            context_window=200000,
        ))
        
        # Sentiment Analysis (lightweight model for low latency)
        self.registry.register(ModelConfig(
            name="bert-sentiment",
            provider=ModelProvider.LOCAL,
            capability=ModelCapability.SENTIMENT_ANALYSIS,
            model_id="bert-base-multilingual-uncased",
            quality_score=0.85,
            cost_per_1k_tokens=0.001,
            latency_score=0.95,
            context_window=512,
        ))
        self.registry.register(ModelConfig(
            name="gpt-4o-mini-sentiment",
            provider=ModelProvider.OPENAI,
            capability=ModelCapability.SENTIMENT_ANALYSIS,
            model_id="gpt-4o-mini",
            quality_score=0.90,
            cost_per_1k_tokens=0.005,
            latency_score=0.80,
        ))
        
        # Translation
        self.registry.register(ModelConfig(
            name="gpt-4o-translate",
            provider=ModelProvider.OPENAI,
            capability=ModelCapability.TRANSLATION,
            model_id="gpt-4o",
            quality_score=0.95,
            cost_per_1k_tokens=0.025,
            context_window=128000,
        ))
        
        # Ticket Classification
        self.registry.register(ModelConfig(
            name="bert-classifier",
            provider=ModelProvider.LOCAL,
            capability=ModelCapability.TICKET_CLASSIFICATION,
            model_id="bert-base-multilingual-uncased",
            quality_score=0.88,
            cost_per_1k_tokens=0.001,
            latency_score=0.90,
        ))
        
        # Entity Extraction
        self.registry.register(ModelConfig(
            name="gpt-4o-entity",
            provider=ModelProvider.OPENAI,
            capability=ModelCapability.ENTITY_EXTRACTION,
            model_id="gpt-4o",
            quality_score=0.95,
            cost_per_1k_tokens=0.025,
        ))
        
        # Image Analysis
        self.registry.register(ModelConfig(
            name="gpt-4o-vision",
            provider=ModelProvider.OPENAI,
            capability=ModelCapability.IMAGE_ANALYSIS,
            model_id="gpt-4o",
            quality_score=0.95,
            cost_per_1k_tokens=0.025,
        ))
    
    # -- Public API -----------------------------------------------------------
    
    async def intent_recognition(self, text: str, language: str = "en", **kwargs) -> dict:
        """Recognize user intent from text."""
        model = self.router.select_model(ModelCapability.INTENT_RECOGNITION, priority="quality", language=language)
        if not model:
            return {"error": "No model available", "intent": "unknown", "confidence": 0}
        
        return await self.router.execute_with_fallback(
            ModelCapability.INTENT_RECOGNITION,
            self._call_intent,
            priority="quality",
            text=text,
            language=language,
        )
    
    async def _call_intent(self, model: ModelConfig, text: str, language: str, **kwargs) -> dict:
        """Call intent recognition model."""
        from app.integrations.openai_client import openai_client
        result = await openai_client.analyze_intent(text, language)
        return result
    
    async def generate_response(
        self,
        prompt: str,
        context: str = "",
        language: str = "en",
        stream: bool = False,
        **kwargs,
    ) -> dict:
        """Generate a conversational response."""
        return await self.router.execute_with_fallback(
            ModelCapability.CONVERSATION,
            self._call_conversation,
            priority="quality",
            prompt=prompt,
            context=context,
            language=language,
            stream=stream,
        )
    
    async def _call_conversation(self, model: ModelConfig, prompt: str, context: str, language: str, stream: bool, **kwargs) -> dict:
        """Call conversation model."""
        from app.integrations.openai_client import openai_client
        result = await openai_client.chat(
            messages=[{"role": "system", "content": context}, {"role": "user", "content": prompt}],
            model=model.model_id,
            language=language,
            stream=stream,
        )
        return result
    
    async def analyze_sentiment(self, text: str, language: str = "en") -> dict:
        """Analyze sentiment of text."""
        return await self.router.execute_with_fallback(
            ModelCapability.SENTIMENT_ANALYSIS,
            self._call_sentiment,
            priority="latency",
            text=text,
            language=language,
        )
    
    async def _call_sentiment(self, model: ModelConfig, text: str, language: str, **kwargs) -> dict:
        """Call sentiment analysis model."""
        from app.integrations.openai_client import openai_client
        result = await openai_client.analyze_sentiment(text)
        return result
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> dict:
        """Translate text between languages."""
        return await self.router.execute_with_fallback(
            ModelCapability.TRANSLATION,
            self._call_translation,
            priority="quality",
            text=text,
            source_lang=source_lang,
            target_lang=target_lang,
        )
    
    async def _call_translation(self, model: ModelConfig, text: str, source_lang: str, target_lang: str, **kwargs) -> dict:
        """Call translation model."""
        from app.integrations.openai_client import openai_client
        result = await openai_client.translate(text, source_lang, target_lang)
        return result
    
    async def classify_ticket(self, title: str, description: str) -> dict:
        """Classify a ticket into categories."""
        return await self.router.execute_with_fallback(
            ModelCapability.TICKET_CLASSIFICATION,
            self._call_classification,
            priority="latency",
            title=title,
            description=description,
        )
    
    async def _call_classification(self, model: ModelConfig, title: str, description: str, **kwargs) -> dict:
        """Call ticket classification model."""
        from app.integrations.openai_client import openai_client
        result = await openai_client.classify_ticket(title, description)
        return result
    
    # -- Model Management ------------------------------------------------------
    
    def list_models(self) -> dict:
        """List all registered models."""
        result = {}
        for capability, models in self.registry.models.items():
            result[capability.value] = [
                {
                    "name": m.name,
                    "provider": m.provider.value,
                    "model_id": m.model_id,
                    "quality_score": m.quality_score,
                    "cost_per_1k_tokens": m.cost_per_1k_tokens,
                    "is_active": self.registry.active_models.get(capability) == m,
                }
                for m in models
            ]
        return result
    
    def get_model_stats(self, model_name: str = None) -> dict:
        """Get model usage statistics."""
        if model_name:
            return self.registry.get_model_stats(model_name)
        return self.registry.get_all_stats()
    
    def switch_model(self, capability: str, model_name: str) -> bool:
        """Manually switch the active model for a capability."""
        try:
            cap = ModelCapability(capability)
            return self.registry.switch_model(cap, model_name)
        except ValueError:
            return False
    
    def get_routing_info(self) -> dict:
        """Get current routing configuration."""
        return {
            "active_models": {
                cap.value: model.name
                for cap, model in self.registry.active_models.items()
            },
            "health_status": dict(self.registry.health_status),
        }


ai_model_layer = AIModelLayer()
