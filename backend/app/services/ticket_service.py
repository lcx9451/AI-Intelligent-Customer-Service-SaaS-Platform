"""工单管理服务。

处理工单 CRUD 操作：
- 创建工单
- 更新工单状态
- 分配工单
- 关闭工单
- 工单统计
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.models.ticket import Ticket, TicketPriority, TicketStatus, TicketCategory
from app.workers.kafka_worker import kafka_service

from app.core.logging import get_logger
logger = get_logger()


class TicketService:

    @staticmethod
    def _generate_ticket_number() -> str:
        now = datetime.now(timezone.utc)
        return f"TKT-{now.strftime('%Y%m%d%H%M%S%f')[:14]}"

    @staticmethod
    def _calculate_sla_deadline(priority: TicketPriority) -> datetime:
        sla_hours = {TicketPriority.P0: 2, TicketPriority.P1: 4, TicketPriority.P2: 24, TicketPriority.P3: 48}
        return datetime.now(timezone.utc) + timedelta(hours=sla_hours[priority])

    async def create_ticket(
        self, db: AsyncSession, customer_id: str, title: str, description: str,
        session_id: Optional[str] = None, category: Optional[str] = None,
        priority: str = "p2", created_by: Optional[str] = None,
    ) -> dict:
        """Create a new support ticket with auto-generated ticket number and SLA."""
        ticket_priority = TicketPriority(priority)
        ticket = Ticket(
            ticket_number=self._generate_ticket_number(),
            session_id=session_id,
            customer_id=customer_id,
            title=title,
            description=description,
            category=TicketCategory(category) if category else None,
            priority=ticket_priority,
            status=TicketStatus.OPEN,
            sla_deadline=self._calculate_sla_deadline(ticket_priority),
            created_by=created_by,
        )

        db.add(ticket)
        await db.flush()
        await db.refresh(ticket)

        try:
            await kafka_service.publish_ticket_event(
                "ticket.created",
                ticket_id=str(ticket.id),
                title=title,
                priority=priority,
            )
        except Exception as exc:
            logger.error("Failed to publish ticket.created event: %s", exc)

        return self._serialize(ticket)

    async def get_ticket(self, db: AsyncSession, ticket_id: str, tenant_id: Optional[str] = None) -> Optional[dict]:
        """Fetch a ticket by ID."""
        stmt = select(Ticket).where(Ticket.id == ticket_id, Ticket.is_deleted == False)
        if tenant_id:
            stmt = stmt.where(Ticket.tenant_id == tenant_id)
        result = await db.execute(stmt)
        ticket = result.scalar_one_or_none()
        return self._serialize(ticket) if ticket else None

    async def list_tickets(
        self, db: AsyncSession, page: int = 1, limit: int = 20,
        status: Optional[str] = None, priority: Optional[str] = None,
        category: Optional[str] = None, assigned_to: Optional[str] = None,
        customer_id: Optional[str] = None, tenant_id: Optional[str] = None,
    ) -> tuple[list, int]:
        """List tickets with pagination and filters."""
        base = select(Ticket).where(Ticket.is_deleted == False)
        if tenant_id:
            base = base.where(Ticket.tenant_id == tenant_id)
        if status:
            base = base.where(Ticket.status == TicketStatus(status))
        if priority:
            base = base.where(Ticket.priority == TicketPriority(priority))
        if category:
            base = base.where(Ticket.category == TicketCategory(category))
        if assigned_to:
            base = base.where(Ticket.assigned_to == assigned_to)
        if customer_id:
            base = base.where(Ticket.customer_id == customer_id)

        total = (await db.execute(select(func.count()).select_from(base.subquery()))).scalar()
        offset = (page - 1) * limit
        rows = (await db.execute(base.order_by(Ticket.created_at.desc()).offset(offset).limit(limit))).scalars().all()

        items = [
            {
                "id": str(t.id), "ticket_number": t.ticket_number, "title": t.title,
                "status": t.status.value, "priority": t.priority.value,
                "category": t.category.value if t.category else None,
                "assigned_to": t.assigned_to,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in rows
        ]
        return items, total

    async def update_ticket(
        self, db: AsyncSession, ticket_id: str,
        title: Optional[str] = None, description: Optional[str] = None,
        status: Optional[str] = None, category: Optional[str] = None,
        priority: Optional[str] = None, assigned_to: Optional[str] = None,
        updated_by: Optional[str] = None,
    ) -> Optional[dict]:
        """Update ticket fields."""
        stmt = select(Ticket).where(Ticket.id == ticket_id, Ticket.is_deleted == False)
        result = await db.execute(stmt)
        ticket = result.scalar_one_or_none()
        if not ticket:
            return None

        if title:
            ticket.title = title
        if description:
            ticket.description = description
        if status:
            ticket.status = TicketStatus(status)
        if category:
            ticket.category = TicketCategory(category)
        if priority:
            ticket.priority = TicketPriority(priority)
            ticket.sla_deadline = self._calculate_sla_deadline(ticket.priority)
        if assigned_to:
            ticket.assigned_to = assigned_to
        if updated_by:
            ticket.updated_by = updated_by

        await db.flush()
        await db.refresh(ticket)
        return self._serialize(ticket)

    async def assign_ticket(self, db: AsyncSession, ticket_id: str, assignee: str, assigned_by: Optional[str] = None) -> Optional[dict]:
        """Assign a ticket to an agent/team."""
        stmt = select(Ticket).where(Ticket.id == ticket_id, Ticket.is_deleted == False)
        result = await db.execute(stmt)
        ticket = result.scalar_one_or_none()
        if not ticket:
            return None

        ticket.assigned_to = assignee
        if ticket.status == TicketStatus.OPEN:
            ticket.status = TicketStatus.IN_PROGRESS
        if assigned_by:
            ticket.updated_by = assigned_by

        await db.flush()
        await db.refresh(ticket)
        return self._serialize(ticket)

    async def remind_ticket(self, db: AsyncSession, ticket_id: str, reminder_by: Optional[str] = None) -> Optional[dict]:
        """Send a reminder/escalation for a ticket."""
        stmt = select(Ticket).where(Ticket.id == ticket_id, Ticket.is_deleted == False)
        result = await db.execute(stmt)
        ticket = result.scalar_one_or_none()
        if not ticket:
            return None

        ticket.reminder_count = (ticket.reminder_count or 0) + 1
        ticket.last_reminder_at = datetime.now(timezone.utc)
        if reminder_by:
            ticket.updated_by = reminder_by

        await db.flush()
        await db.refresh(ticket)

        try:
            await kafka_service.publish_ticket_event(
                "ticket.reminder",
                ticket_id=ticket_id,
                reminder_count=ticket.reminder_count,
            )
        except Exception as exc:
            logger.error("Failed to publish ticket.reminder event: %s", exc)

        return self._serialize(ticket)

    async def merge_tickets(self, db: AsyncSession, source_ticket_ids: list, target_ticket_id: str, merged_by: Optional[str] = None) -> Optional[dict]:
        """Merge multiple tickets into one target ticket."""
        stmt = select(Ticket).where(Ticket.id == target_ticket_id, Ticket.is_deleted == False)
        result = await db.execute(stmt)
        target = result.scalar_one_or_none()
        if not target:
            return None

        for src_id in source_ticket_ids:
            if src_id == target_ticket_id:
                continue
            stmt = select(Ticket).where(Ticket.id == src_id, Ticket.is_deleted == False)
            result = await db.execute(stmt)
            src = result.scalar_one_or_none()
            if src:
                src.status = TicketStatus.CLOSED
                src.merged_into = target_ticket_id
                if merged_by:
                    src.updated_by = merged_by

        if merged_by:
            target.updated_by = merged_by

        await db.flush()
        await db.refresh(target)
        return self._serialize(target)

    async def split_ticket(self, db: AsyncSession, ticket_id: str, new_ticket_data: dict, split_by: Optional[str] = None) -> Optional[dict]:
        """Split a ticket into multiple tickets."""
        stmt = select(Ticket).where(Ticket.id == ticket_id, Ticket.is_deleted == False)
        result = await db.execute(stmt)
        original = result.scalar_one_or_none()
        if not original:
            return None

        new_ticket = Ticket(
            ticket_number=self._generate_ticket_number(),
            session_id=original.session_id,
            customer_id=original.customer_id,
            title=new_ticket_data.get("title", f"Split from {original.ticket_number}"),
            description=new_ticket_data.get("description", original.description),
            category=original.category,
            priority=TicketPriority(new_ticket_data.get("priority", original.priority.value)),
            status=TicketStatus.OPEN,
            sla_deadline=self._calculate_sla_deadline(TicketPriority(new_ticket_data.get("priority", original.priority.value))),
            split_from=ticket_id,
            created_by=split_by or original.created_by,
        )

        db.add(new_ticket)
        await db.flush()
        await db.refresh(new_ticket)

        return self._serialize(new_ticket)

    @staticmethod
    def _serialize(ticket: Ticket) -> dict:
        return {
            "id": str(ticket.id), "ticket_number": ticket.ticket_number,
            "session_id": ticket.session_id, "customer_id": ticket.customer_id,
            "title": ticket.title, "description": ticket.description,
            "category": ticket.category.value if ticket.category else None,
            "priority": ticket.priority.value, "status": ticket.status.value,
            "assigned_to": ticket.assigned_to,
            "ai_category_confidence": ticket.ai_category_confidence,
            "sla_deadline": ticket.sla_deadline.isoformat() if ticket.sla_deadline else None,
            "created_at": ticket.created_at.isoformat() if ticket.created_at else None,
            "updated_at": ticket.updated_at.isoformat() if ticket.updated_at else None,
        }


ticket_service = TicketService()
