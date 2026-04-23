"""会话管理服务。

处理会话生命周期管理：
- 创建会话
- 更新会话状态
- 关闭会话
- 分配人工客服
- 自动/手动模式切换
- SLA 计时器
"""

from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.models.session import Session, SessionStatus
from app.workers.kafka_worker import kafka_service

from app.core.logging import get_logger
logger = get_logger()


class SessionService:

    async def create_session(
        self,
        db: AsyncSession,
        customer_id: str,
        channel: str,
        language: Optional[str] = None,
        created_by: Optional[str] = None,
        tenant_id: Optional[str] = None,
    ) -> dict:
        """Create a new customer service session."""
        import uuid
        session = Session(
            customer_id=customer_id,
            status=SessionStatus.ACTIVE,
            channel=channel,
            language=language,
            created_by=created_by,
            tenant_id=tenant_id or uuid.UUID("00000000-0000-0000-0000-000000000000"),
        )

        db.add(session)
        await db.flush()
        await db.refresh(session)

        try:
            await kafka_service.publish_session_event(
                "session.created",
                session_id=str(session.id),
                customer_id=customer_id,
                channel=channel,
            )
        except Exception as exc:
            logger.error("Failed to publish session.created event: %s", exc)

        return {
            "id": str(session.id),
            "customer_id": session.customer_id,
            "status": session.status.value,
            "language": session.language,
            "channel": session.channel.value if session.channel else None,
            "created_at": session.created_at.isoformat() if session.created_at else None,
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
        }

    async def get_session(self, db: AsyncSession, session_id: str, tenant_id: Optional[str] = None) -> Optional[dict]:
        """Fetch a session by ID with optional tenant filtering."""
        stmt = select(Session).where(Session.id == session_id, Session.is_deleted == False)
        if tenant_id:
            stmt = stmt.where(Session.tenant_id == tenant_id)

        result = await db.execute(stmt)
        session = result.scalar_one_or_none()
        if not session:
            return None

        return {
            "id": str(session.id),
            "customer_id": session.customer_id,
            "status": session.status.value,
            "language": session.language,
            "channel": session.channel.value if session.channel else None,
            "ai_confidence": session.ai_confidence,
            "sentiment": session.sentiment,
            "context_summary": session.context_summary,
            "created_at": session.created_at.isoformat() if session.created_at else None,
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
        }

    async def list_sessions(
        self,
        db: AsyncSession,
        page: int = 1,
        limit: int = 20,
        status: Optional[str] = None,
        customer_id: Optional[str] = None,
        channel: Optional[str] = None,
        tenant_id: Optional[str] = None,
    ) -> tuple[list, int]:
        """List sessions with pagination and optional filters."""
        from sqlalchemy import func as sa_func
        from app.models.session import Session as SessionModel

        conditions = [SessionModel.is_deleted == False]
        if tenant_id and tenant_id != "00000000-0000-0000-0000-000000000000":
            conditions.append(SessionModel.tenant_id == tenant_id)
        if status:
            try:
                conditions.append(SessionModel.status == SessionStatus(status))
            except ValueError:
                pass
        if customer_id:
            conditions.append(SessionModel.customer_id == customer_id)
        if channel:
            try:
                from app.models.session import ChannelType
                conditions.append(SessionModel.channel == ChannelType(channel))
            except ValueError:
                pass

        total_stmt = select(sa_func.count()).select_from(SessionModel).where(*conditions)
        total = (await db.execute(total_stmt)).scalar()

        query = select(SessionModel).where(*conditions)
        offset = (page - 1) * limit
        rows = (await db.execute(query.order_by(SessionModel.created_at.desc()).offset(offset).limit(limit))).scalars().all()

        def safe_channel_val(s):
            if s.channel is None:
                return None
            if hasattr(s.channel, 'value'):
                return s.channel.value
            return str(s.channel)

        items = [
            {
                "id": str(s.id),
                "customer_id": s.customer_id,
                "status": s.status.value if hasattr(s.status, 'value') else str(s.status),
                "language": s.language,
                "channel": safe_channel_val(s),
                "sentiment": s.sentiment,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in rows
        ]
        return items, total

    async def update_status(self, db: AsyncSession, session_id: str, new_status: str, updated_by: Optional[str] = None) -> Optional[dict]:
        """Update session status."""
        stmt = select(Session).where(Session.id == session_id, Session.is_deleted == False)
        result = await db.execute(stmt)
        session = result.scalar_one_or_none()
        if not session:
            return None

        try:
            session.status = SessionStatus(new_status)
        except ValueError:
            raise AppException(ErrorCode.INVALID_PARAMETER, f"Invalid status: {new_status}")

        if updated_by:
            session.updated_by = updated_by

        await db.flush()
        await db.refresh(session)

        try:
            await kafka_service.publish_session_event(
                "session.status_updated",
                session_id=str(session.id),
                old_status=new_status,
                new_status=new_status,
            )
        except Exception as exc:
            logger.error("Failed to publish session.status_updated event: %s", exc)

        return {
            "id": str(session.id),
            "status": session.status.value,
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
        }


session_service = SessionService()
