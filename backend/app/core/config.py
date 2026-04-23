"""Environment-aware configuration that auto-detects local vs production."""

import os
from enum import Enum
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings

from app.core.logging import get_logger
logger = get_logger()


class DeployMode(str, Enum):
    """Deployment mode auto-detected from environment."""
    LOCAL = "local"           # 本地开发，使用轻量组件
    PRODUCTION = "production" # 服务器部署，使用完整 Docker 组件


def _detect_deploy_mode() -> DeployMode:
    """
    Auto-detect deployment mode from environment.
    
    Priority:
    1. DEPLOY_MODE env var (explicit override)
    2. Check if running inside Docker container
    3. Check if production env files exist
    4. Default to local
    """
    # 1. Explicit override
    mode = os.getenv("DEPLOY_MODE", "").lower().strip()
    if mode in ("local", "production", "prod"):
        return DeployMode.LOCAL if mode == "local" else DeployMode.PRODUCTION
    
    # 2. Check if running inside Docker container
    if os.path.exists("/.dockerenv"):
        # Inside Docker container - check if we're in docker-compose network
        kafka_host = os.getenv("KAFKA_HOST", "")
        if kafka_host or "kafka" in os.getenv("KAFKA_BOOTSTRAP_SERVERS", ""):
            return DeployMode.PRODUCTION
        return DeployMode.LOCAL
    
    # 3. Check for production indicators
    # If .env.production exists and .env.local does not, likely production
    has_prod_env = Path(".env.production").exists()
    has_local_env = Path(".env.local").exists()
    
    if has_prod_env and not has_local_env:
        return DeployMode.PRODUCTION
    
    # 4. Default to local for development
    return DeployMode.LOCAL


class BaseConfig(BaseSettings):
    """Base configuration shared across all environments."""
    
    app_name: str = "ai-customer-service"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # JWT
    secret_key: str = "change-me-in-production"
    access_token_expire_seconds: int = 7200
    refresh_token_expire_seconds: int = 604800
    
    # CORS
    cors_enabled: bool = True
    allowed_origins: str = "http://localhost:3000,http://localhost:5173"
    
    # Cookies
    cookie_domain: str = ""
    cookie_secure: bool = False
    cookie_samesite: str = "lax"
    
    # AI
    qwen_api_key: str = ""
    qwen_model: str = "qwen-plus"
    qwen_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    
    ai_timeout_seconds: int = 30
    ai_max_retries: int = 3
    ai_fallback_model: str = "qwen-turbo"
    
    # RSA keys
    rsa_private_key_path: str | None = None
    rsa_public_key_path: str | None = None
    dev_rsa_key_path: Path = Path("keys/dev_private.pem")
    dev_rsa_pub_path: Path = Path("keys/dev_public.pem")
    
    model_config = {"extra": "ignore"}


class LocalConfig(BaseConfig):
    """Local development configuration - lightweight components."""
    
    deploy_mode: DeployMode = DeployMode.LOCAL
    app_env: str = "development"
    debug: bool = True
    
    # SQLite for local development (no external DB needed)
    database_url: str = "sqlite+aiosqlite:///./ai_customer_service.db"
    database_pool_size: int = 5
    database_max_overflow: int = 5
    
    # Redis optional - auto-disconnect fallback
    redis_url: str = "redis://localhost:6379/0"
    redis_enabled: bool = True  # Will try to connect, fall back gracefully
    redis_pool_size: int = 10
    
    # No Kafka - use in-memory queue
    kafka_enabled: bool = False
    kafka_bootstrap_servers: str = ""
    
    # In-memory vector store (no Milvus needed)
    vector_store: str = "inmemory"
    milvus_host: str = ""
    milvus_port: int = 0
    
    # No external monitoring
    prometheus_enabled: bool = False
    
    log_level: str = "DEBUG"
    
    model_config = {
        "env_file": [".env", ".env.local"],
        "env_file_encoding": "utf-8",
    }


class ProductionConfig(BaseConfig):
    """Production configuration - full Docker Compose stack."""
    
    deploy_mode: DeployMode = DeployMode.PRODUCTION
    app_env: str = "production"
    debug: bool = False
    
    # PostgreSQL
    database_url: str = "postgresql+asyncpg://postgres:postgres@postgres:5432/ai_customer_service"
    database_pool_size: int = 20
    database_max_overflow: int = 10
    
    # Redis
    redis_url: str = "redis://redis:6379/0"
    redis_enabled: bool = True
    redis_pool_size: int = 50
    
    # Kafka
    kafka_enabled: bool = True
    kafka_bootstrap_servers: str = "kafka:29092"
    
    # Milvus
    vector_store: str = "milvus"
    milvus_host: str = "milvus"
    milvus_port: int = 19530
    
    # Monitoring
    prometheus_enabled: bool = True
    
    # Security
    cookie_secure: bool = True
    cookie_samesite: str = "none"
    
    log_level: str = "INFO"
    
    model_config = {
        "env_file": [".env", ".env.production", ".env.local"],
        "env_file_encoding": "utf-8",
    }


class Settings:
    """
    Unified settings that auto-selects LocalConfig or ProductionConfig.
    
    Usage is identical to the old Settings class:
        settings = get_settings()
        settings.database_url  # Auto-selected based on environment
    """
    
    _instance: "Settings" = None
    _config: BaseConfig = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance
    
    def _init(self):
        """Detect environment and load appropriate config."""
        mode = _detect_deploy_mode()
        
        if mode == DeployMode.PRODUCTION:
            self._config = ProductionConfig()
            logger.info(f"🚀 Production mode detected: DeployMode={mode.value}")
        else:
            self._config = LocalConfig()
            logger.info(f"💻 Local development mode: DeployMode={mode.value}")
        
        logger.info(f"   Database: {self._config.database_url[:50]}...")
        logger.info(f"   Redis:    enabled={self._config.redis_enabled}")
        logger.info(f"   Kafka:    enabled={self._config.kafka_enabled}")
        logger.info(f"   Vector:   {self._config.vector_store}")
    
    def __getattr__(self, name):
        """Delegate all attribute access to the underlying config."""
        return getattr(self._config, name)
    
    @property
    def deploy_mode(self) -> DeployMode:
        return self._config.deploy_mode
    
    @property
    def is_local(self) -> bool:
        return self._config.deploy_mode == DeployMode.LOCAL
    
    @property
    def is_production(self) -> bool:
        return self._config.deploy_mode == DeployMode.PRODUCTION
    
    def get_dict(self) -> dict:
        """Get all settings as a dictionary."""
        return self._config.model_dump()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()


def reload_settings():
    """Reload settings (useful for testing or config changes)."""
    get_settings.cache_clear()
    Settings._instance = None
    Settings._config = None
    return get_settings()
