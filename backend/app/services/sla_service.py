"""SLA 服务。

处理服务水平协议：
- SLA 规则管理
- SLA 计时
- SLA 告警
"""

from typing import Optional
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket


class SLAService:
    """Monitor and calculate SLA metrics for tickets."""

    async def get_sla_metrics(self, db: AsyncSession, tenant_id: str, time_range: str = "today") -> dict:
        """Calculate SLA compliance metrics."""
        now = datetime.now(timezone.utc)
        if time_range == "today":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif time_range == "week":
            start = now - timedelta(days=7)
        elif time_range == "month":
            start = now - timedelta(days=30)
        else:
            start = now - timedelta(days=1)

        conditions = [
            Ticket.tenant_id == tenant_id,
            Ticket.created_at >= start,
            Ticket.is_deleted == False,
        ]

        stmt = select(
            sa_func.count().label("total"),
        ).where(*conditions)

        result = await db.execute(stmt)
        row = result.first()

        total = row[0] or 0
        resolved = 0
        breached = 0

        if total > 0:
            resolved_stmt = select(
                sa_func.count()
            ).where(*conditions, Ticket.status.in_(["resolved", "closed"]))
            resolved_result = await db.execute(resolved_stmt)
            resolved = resolved_result.scalar() or 0

        return {
            "total_tickets": total,
            "resolved_tickets": resolved,
            "breached_tickets": breached,
            "sla_compliance": round((1 - breached / max(total, 1)) * 100, 2),
            "resolution_rate": round(resolved / max(total, 1) * 100, 2),
            "time_range": time_range,
        }


sla_service = SLAService()
