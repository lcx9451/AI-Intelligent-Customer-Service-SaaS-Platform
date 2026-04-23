"""FastAPI 应用入口。

这是 AI 客服系统的主应用入口，负责：
- 应用生命周期管理（启动/关闭事件）
- 中间件注册（CORS、审计、限流、请求ID）
- 路由注册（API v1）
- WebSocket 连接管理
- 全局异常处理
"""

import uuid
import asyncio
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.websockets import WebSocket

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.middleware.audit import AuditMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.db.redis import get_redis
from app.schemas.common import error_response
from app.core.errors import ErrorCode
from app.websocket.manager import connection_manager

# 初始化日志系统（仅调用一次）
setup_logging()
from app.core.logging import get_logger
logger = get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理器。

    处理应用启动和关闭事件：
    - 启动时：初始化 Redis、Kafka、向量存储、数据库表
    - 关闭时：清理 Kafka 连接等资源
    """
    settings = get_settings()
    mode_name = "生产环境" if settings.is_production else "本地开发"
    logger.info(
        "🚀 启动 %s (模式=%s, 环境=%s, 版本=%s)",
        settings.app_name,
        mode_name,
        settings.app_env,
        settings.app_version,
    )

    # 初始化 Redis（自动检测真实连接或降级到内存模拟）
    try:
        from app.db.redis import get_redis, is_redis_available
        r = await get_redis()
        if is_redis_available():
            logger.info("✅ Redis 已连接: %s", settings.redis_url)
        else:
            logger.info("📦 Redis 使用内存模拟模式 (本地开发)")
    except Exception as e:
        logger.warning("⚠️  Redis 不可用，部分功能将受限: %s", e)

    # 初始化 Kafka（自动检测真实连接或降级到内存队列）
    try:
        from app.workers.kafka_worker import kafka_service
        await kafka_service.start()
        if kafka_service.is_using_fallback:
            logger.info("📦 Kafka 使用内存队列模式 (本地开发)")
        else:
            logger.info("✅ Kafka 已连接: %s", settings.kafka_bootstrap_servers)
    except Exception as e:
        logger.warning("⚠️  Kafka 不可用，事件将使用内存队列: %s", e)

    # 初始化知识服务（环境感知配置）
    try:
        from app.services.knowledge_service import knowledge_service
        await knowledge_service.initialize({
            "vector_store": settings.vector_store,
            "milvus_host": settings.milvus_host if settings.milvus_host else "localhost",
            "milvus_port": settings.milvus_port if settings.milvus_port else 19530,
        })
        mode = "Milvus" if settings.vector_store == "milvus" else "内存"
        logger.info("📦 向量存储: %s 模式", mode)
    except Exception as e:
        logger.warning("⚠️  知识服务初始化失败: %s", e)

    # 本地开发环境自动创建数据库表（SQLite）
    if settings.is_local:
        try:
            from app.db.session import engine, Base, async_session_factory
            # 导入所有模型以确保表被注册到 Base.metadata
            from app.models import user, session, message, ticket, customer, template, prompt, audit_log, api_key, marketing, knowledge, notification  # noqa: F401
            from app.models.user import UserRole
            from app.core.security import hash_password
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("✅ 本地数据库表已创建/验证 (SQLite)")

            # 如果不存在默认管理员账户，则创建
            async with async_session_factory() as db:
                from sqlalchemy import select
                stmt = select(user.User).where(
                    user.User.email == "admin@example.com",
                    user.User.is_deleted == False
                )
                result = await db.execute(stmt)
                existing_user = result.scalar_one_or_none()
                if not existing_user:
                    admin = user.User(
                        email="admin@example.com",
                        hashed_password=hash_password("admin123"),
                        full_name="系统管理员",
                        role="super_admin",
                        is_active=True,
                        tenant_id="00000000-0000-0000-0000-000000000000",
                    )
                    db.add(admin)
                    await db.commit()
                    logger.info("✅ 默认管理员已创建: admin@example.com / admin123")
        except Exception as e:
            logger.warning("⚠️  数据库初始化失败: %s", e)

    yield  # 应用运行期间

    # 关闭阶段：清理资源
    logger.info("🛑 关闭 %s", settings.app_name)

    # 关闭 Kafka 连接
    try:
        from app.workers.kafka_worker import kafka_service
        await kafka_service.stop()
    except Exception:
        pass


def create_app() -> FastAPI:
    """应用工厂函数。

    创建并配置 FastAPI 应用实例，包括：
    - CORS 中间件
    - 请求 ID 追踪中间件
    - 审计日志中间件
    - 限流中间件
    - 全局异常处理
    - API 路由注册
    - 健康检查端点
    - WebSocket 端点

    Returns:
        配置完成的 FastAPI 应用实例
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    # 配置 CORS（跨域资源共享）
    if settings.cors_enabled:
        origins = [o.strip() for o in settings.allowed_origins.split(",") if o.strip()]
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,  # 允许携带 Cookie
            allow_methods=["*"],     # 允许所有 HTTP 方法
            allow_headers=["*"],     # 允许所有请求头
        )

    # 请求 ID 中间件：为每个请求生成唯一标识，便于日志追踪
    class RequestIDMiddleware(BaseHTTPMiddleware):
        async def dispatch(self, request: Request, call_next):
            # 优先使用客户端提供的 X-Request-ID，否则生成新的 UUID
            request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
            request.state.request_id = request_id
            response = await call_next(request)
            # 将请求 ID 写入响应头，方便客户端追踪
            response.headers["X-Request-ID"] = request_id
            return response

    # 注册中间件（按顺序执行）
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(AuditMiddleware)        # 审计日志：记录关键操作
    app.add_middleware(RateLimitMiddleware)    # 限流：防止接口被滥用

    # 全局异常处理器：捕获未处理的异常并返回标准错误格式
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error("未处理的异常: %s", exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content=error_response(
                code=ErrorCode.INTERNAL_SERVER_ERROR,
                message="服务器内部错误",
                request_id=getattr(request.state, "request_id", ""),
            ),
        )

    # 注册 API v1 路由
    app.include_router(api_router, prefix="/api/v1")

    # API 版本信息端点
    @app.get("/api/v1")
    async def api_info():
        """返回 API 版本和元信息。"""
        return {
            "version": settings.app_version,
            "deprecated": False,
            "sunset_date": None,
            "documentation": "/docs",  # Swagger UI 文档地址
        }

    # 健康检查端点
    @app.get("/health")
    async def health_check():
        """系统健康状态检查，返回各组件连接状态。"""
        from app.db.redis import is_redis_available
        from app.workers.kafka_worker import kafka_service

        return {
            "status": "healthy",
            "app_name": settings.app_name,
            "version": settings.app_version,
            "deploy_mode": settings.deploy_mode.value,  # 部署模式：local/production
            "is_local": settings.is_local,
            "database": "sqlite" if settings.is_local else "postgresql",
            "redis": "connected" if is_redis_available() else "mock",
            "kafka": "mock" if kafka_service.is_using_fallback else "connected",
            "vector_store": settings.vector_store,
        }

    # WebSocket 端点：用于实时会话通信
    @app.websocket("/ws/sessions/{session_id}")
    async def websocket_session(websocket: WebSocket, session_id: str):
        """WebSocket 连接处理器。

        用于客服工作台的实时会话通信，支持：
        - 消息转发（广播给同一会话的其他连接）
        - 心跳保活（30 秒超时检测）
        - 连接管理（自动清理断开的连接）
        """
        await connection_manager.connect(websocket, session_id)
        try:
            while True:
                try:
                    # 等待客户端消息，30 秒超时则发送心跳
                    data = await asyncio.wait_for(websocket.receive_text(), timeout=30)
                    # 解析消息（支持 JSON 和纯文本两种格式）
                    message = json.loads(data) if data.strip().startswith("{") else {"type": "message", "content": data}

                    # 广播给同一会话的其他连接（排除发送者自己）
                    await connection_manager.broadcast_to_session(
                        session_id,
                        {
                            "type": "message_received",
                            "session_id": session_id,
                            "message": message,
                            "timestamp": uuid.uuid4().hex[:12],
                        },
                        exclude=websocket,
                    )

                    # 向发送者回传确认消息
                    await connection_manager.send_personal_message(
                        websocket,
                        {
                            "type": "pong",
                            "session_id": session_id,
                            "message_id": uuid.uuid4().hex[:12],
                        },
                    )
                except asyncio.TimeoutError:
                    # 超时发送心跳，保持连接活跃
                    await connection_manager.send_personal_message(
                        websocket,
                        {"type": "heartbeat", "timestamp": uuid.uuid4().hex[:12]},
                    )
                except Exception:
                    # 接收异常，断开连接
                    break
        except Exception:
            pass
        finally:
            # 确保连接被正确清理
            connection_manager.disconnect(websocket)

    return app


# 创建应用实例
app = create_app()
