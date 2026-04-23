"""Customer profile service with tag system, RFM segmentation and behavior tracking."""

from typing import Optional
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer_profile import (
    CustomerProfile, CustomerTag, CustomerTagAssignment,
    BehaviorEvent, CustomerNote
)

from app.core.logging import get_logger
logger = get_logger()


class CustomerProfileService:
    """Service for customer profiles, RFM segmentation, tags and behavior tracking."""
    
    # -- Profile Management ----------------------------------------------------
    
    async def get_or_create_profile(
        self,
        customer_id: str,
        tenant_id: str,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Get existing profile or create a new one."""
        if db is None:
            return self._empty_profile(customer_id)
        
        stmt = select(CustomerProfile).where(
            CustomerProfile.customer_id == customer_id,
            CustomerProfile.tenant_id == tenant_id,
        )
        profile = (await db.execute(stmt)).scalar_one_or_none()
        
        if profile:
            return self._profile_to_dict(profile)
        
        # Create new profile
        profile = CustomerProfile(
            customer_id=customer_id,
            tenant_id=tenant_id,
        )
        db.add(profile)
        await db.flush()
        return self._profile_to_dict(profile)
    
    async def update_profile(self, customer_id: str, tenant_id: str, updates: dict, db: Optional[AsyncSession] = None) -> dict:
        """Update customer profile."""
        if db is None:
            return {"error": "Database session required"}
        
        stmt = select(CustomerProfile).where(
            CustomerProfile.customer_id == customer_id,
            CustomerProfile.tenant_id == tenant_id,
        )
        profile = (await db.execute(stmt)).scalar_one_or_none()
        
        if not profile:
            profile = CustomerProfile(customer_id=customer_id, tenant_id=tenant_id)
            db.add(profile)
            await db.flush()
        
        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        profile.last_updated_at = datetime.now(timezone.utc)
        await db.commit()
        return self._profile_to_dict(profile)
    
    async def compute_rfm(
        self,
        customer_id: str,
        tenant_id: str,
        session_data: dict,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Compute RFM scores and segmentation for a customer."""
        if db is None:
            return {"error": "Database session required"}
        
        # Calculate R (Recency) - days since last interaction
        last_interaction = session_data.get("last_interaction_at")
        if last_interaction:
            days_since = (datetime.now(timezone.utc) - last_interaction).days
            r_score = max(1, min(5, 5 - days_since // 30))
        else:
            r_score = 1
        
        # Calculate F (Frequency) - number of sessions
        total_sessions = session_data.get("total_sessions", 0)
        f_score = max(1, min(5, total_sessions // 10))
        
        # Calculate M (Monetary) - based on tickets/lifetime value
        lifetime_value = session_data.get("lifetime_value", 0)
        m_score = max(1, min(5, int(lifetime_value) // 100))
        
        # Determine segment
        rfm_total = r_score * 100 + f_score * 10 + m_score
        segment = self._rfm_segment(r_score, f_score, m_score)
        
        updates = {
            "recency_score": r_score,
            "frequency_score": f_score,
            "monetary_score": m_score,
            "rfm_segment": segment,
            "rfm_score": float(rfm_total),
            "total_sessions": total_sessions,
            "lifetime_value": lifetime_value,
        }
        
        return await self.update_profile(customer_id, tenant_id, updates, db)
    
    def _rfm_segment(self, r: int, f: int, m: int) -> str:
        """Determine customer segment based on RFM scores."""
        if r >= 4 and f >= 4 and m >= 4:
            return "champions"
        elif r >= 3 and f >= 3:
            return "loyal"
        elif r >= 4 and f <= 2:
            return "new_customers"
        elif r <= 2 and f >= 3 and m >= 3:
            return "at_risk"
        elif r <= 2 and f <= 2:
            return "lost"
        elif m >= 4:
            return "big_spenders"
        else:
            return "regular"
    
    # -- Tag System -------------------------------------------------------------
    
    async def create_tag(
        self,
        tenant_id: str,
        name: str,
        category: str = None,
        color: str = "#3b82f6",
        description: str = None,
        auto_tag: bool = False,
        rule_conditions: dict = None,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Create a customer tag."""
        if db is None:
            return {"error": "Database session required"}
        
        tag = CustomerTag(
            tenant_id=tenant_id,
            name=name,
            category=category,
            color=color,
            description=description,
            auto_tag=auto_tag,
            rule_conditions=rule_conditions or {},
        )
        db.add(tag)
        await db.commit()
        return {"id": str(tag.id), "name": tag.name}
    
    async def list_tags(self, tenant_id: str, category: str = None, db: Optional[AsyncSession] = None) -> list:
        """List all tags for a tenant."""
        if db is None:
            return []
        
        conditions = [CustomerTag.tenant_id == tenant_id]
        if category:
            conditions.append(CustomerTag.category == category)
        
        stmt = select(CustomerTag).where(*conditions).order_by(CustomerTag.name)
        tags = (await db.execute(stmt)).scalars().all()
        return [self._tag_to_dict(t) for t in tags]
    
    async def assign_tag(
        self,
        tenant_id: str,
        customer_id: str,
        tag_id: str,
        assigned_by: str = "system",
        assigned_by_user_id: str = None,
        confidence: float = None,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Assign a tag to a customer."""
        if db is None:
            return {"error": "Database session required"}
        
        # Check if already assigned
        existing = select(CustomerTagAssignment).where(
            CustomerTagAssignment.customer_id == customer_id,
            CustomerTagAssignment.tag_id == tag_id,
            CustomerTagAssignment.tenant_id == tenant_id,
        )
        if (await db.execute(existing)).scalar_one_or_none():
            return {"message": "Tag already assigned"}
        
        assignment = CustomerTagAssignment(
            tenant_id=tenant_id,
            customer_id=customer_id,
            tag_id=tag_id,
            assigned_by=assigned_by,
            assigned_by_user_id=assigned_by_user_id,
            confidence=confidence,
        )
        db.add(assignment)
        
        # Increment usage count
        tag_stmt = select(CustomerTag).where(CustomerTag.id == tag_id)
        tag = (await db.execute(tag_stmt)).scalar_one()
        tag.usage_count += 1
        
        await db.commit()
        return {"id": str(assignment.id), "tag_id": str(tag_id)}
    
    async def remove_tag(self, tenant_id: str, customer_id: str, tag_id: str, db: Optional[AsyncSession] = None) -> bool:
        """Remove a tag from a customer."""
        if db is None:
            return False
        
        stmt = select(CustomerTagAssignment).where(
            CustomerTagAssignment.customer_id == customer_id,
            CustomerTagAssignment.tag_id == tag_id,
            CustomerTagAssignment.tenant_id == tenant_id,
        )
        assignment = (await db.execute(stmt)).scalar_one_or_none()
        
        if assignment:
            await db.delete(assignment)
            await db.commit()
            return True
        return False
    
    async def get_customer_tags(self, tenant_id: str, customer_id: str, db: Optional[AsyncSession] = None) -> list:
        """Get all tags assigned to a customer."""
        if db is None:
            return []
        
        stmt = (
            select(CustomerTag, CustomerTagAssignment)
            .join(CustomerTagAssignment, CustomerTag.id == CustomerTagAssignment.tag_id)
            .where(
                CustomerTagAssignment.customer_id == customer_id,
                CustomerTagAssignment.tenant_id == tenant_id,
            )
        )
        rows = (await db.execute(stmt)).all()
        return [{"tag": self._tag_to_dict(r[0]), "assignment": self._assignment_to_dict(r[1])} for r in rows]
    
    # -- Behavior Tracking -----------------------------------------------------
    
    async def track_event(
        self,
        tenant_id: str,
        customer_id: str,
        event_type: str,
        event_name: str,
        event_data: dict = None,
        session_id: str = None,
        channel: str = None,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Track a customer behavior event."""
        if db is None:
            return {"error": "Database session required"}
        
        event = BehaviorEvent(
            tenant_id=tenant_id,
            customer_id=customer_id,
            event_type=event_type,
            event_name=event_name,
            event_data=event_data or {},
            session_id=session_id,
            channel=channel,
        )
        db.add(event)
        await db.flush()
        return {"id": str(event.id), "event_type": event_type}
    
    async def get_behavior_timeline(
        self,
        tenant_id: str,
        customer_id: str,
        days: int = 30,
        limit: int = 50,
        db: Optional[AsyncSession] = None,
    ) -> list:
        """Get customer behavior timeline."""
        if db is None:
            return []
        
        since = datetime.now(timezone.utc) - timedelta(days=days)
        stmt = (
            select(BehaviorEvent)
            .where(
                BehaviorEvent.customer_id == customer_id,
                BehaviorEvent.tenant_id == tenant_id,
                BehaviorEvent.created_at >= since,
            )
            .order_by(BehaviorEvent.created_at.desc())
            .limit(limit)
        )
        events = (await db.execute(stmt)).scalars().all()
        return [self._event_to_dict(e) for e in events]
    
    # -- Notes ------------------------------------------------------------------
    
    async def add_note(
        self,
        tenant_id: str,
        customer_id: str,
        content: str,
        note_type: str = "manual",
        is_private: bool = False,
        created_by: str = None,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Add a note to a customer."""
        if db is None:
            return {"error": "Database session required"}
        
        note = CustomerNote(
            tenant_id=tenant_id,
            customer_id=customer_id,
            content=content,
            note_type=note_type,
            is_private=is_private,
            created_by=created_by,
        )
        db.add(note)
        await db.flush()
        return {"id": str(note.id), "content": note.content[:100]}
    
    async def get_notes(self, tenant_id: str, customer_id: str, db: Optional[AsyncSession] = None) -> list:
        """Get all notes for a customer."""
        if db is None:
            return []
        
        stmt = select(CustomerNote).where(
            CustomerNote.customer_id == customer_id,
            CustomerNote.tenant_id == tenant_id,
        ).order_by(CustomerNote.created_at.desc())
        notes = (await db.execute(stmt)).scalars().all()
        return [self._note_to_dict(n) for n in notes]
    
    # -- Analytics --------------------------------------------------------------
    
    async def get_segment_stats(self, tenant_id: str, db: Optional[AsyncSession] = None) -> dict:
        """Get customer distribution by RFM segment."""
        if db is None:
            return {"segments": {}}
        
        stmt = select(CustomerProfile.rfm_segment, func.count(CustomerProfile.id)).where(
            CustomerProfile.tenant_id == tenant_id,
            CustomerProfile.rfm_segment.isnot(None),
        ).group_by(CustomerProfile.rfm_segment)
        
        rows = (await db.execute(stmt)).all()
        return {"segments": {row[0]: row[1] for row in rows}}
    
    async def get_tag_stats(self, tenant_id: str, db: Optional[AsyncSession] = None) -> list:
        """Get tag usage statistics."""
        if db is None:
            return []
        
        stmt = (
            select(CustomerTag.name, CustomerTag.usage_count)
            .where(CustomerTag.tenant_id == tenant_id)
            .order_by(CustomerTag.usage_count.desc())
        )
        rows = (await db.execute(stmt)).all()
        return [{"name": row[0], "usage_count": row[1]} for row in rows]
    
    # -- Helpers ----------------------------------------------------------------
    
    @staticmethod
    def _empty_profile(customer_id: str) -> dict:
        return {
            "customer_id": customer_id,
            "rfm_segment": None,
            "rfm_score": 0,
            "total_sessions": 0,
            "total_tickets": 0,
            "avg_satisfaction": 0,
            "lifetime_value": 0,
        }
    
    @staticmethod
    def _profile_to_dict(p: CustomerProfile) -> dict:
        return {
            "id": str(p.id),
            "customer_id": str(p.customer_id),
            "recency_score": p.recency_score,
            "frequency_score": p.frequency_score,
            "monetary_score": p.monetary_score,
            "rfm_segment": p.rfm_segment,
            "rfm_score": p.rfm_score,
            "total_sessions": p.total_sessions,
            "total_tickets": p.total_tickets,
            "resolved_tickets": p.resolved_tickets,
            "avg_satisfaction": p.avg_satisfaction,
            "lifetime_value": p.lifetime_value,
            "preferred_language": p.preferred_language,
            "preferred_channel": p.preferred_channel,
            "last_interaction_at": p.last_interaction_at.isoformat() if p.last_interaction_at else None,
            "avg_sentiment": p.avg_sentiment,
            "sentiment_trend": p.sentiment_trend,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        }
    
    @staticmethod
    def _tag_to_dict(t: CustomerTag) -> dict:
        return {
            "id": str(t.id),
            "name": t.name,
            "category": t.category,
            "color": t.color,
            "description": t.description,
            "auto_tag": t.auto_tag,
            "usage_count": t.usage_count,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        }
    
    @staticmethod
    def _assignment_to_dict(a: CustomerTagAssignment) -> dict:
        return {
            "id": str(a.id),
            "assigned_by": a.assigned_by,
            "assigned_by_user_id": str(a.assigned_by_user_id) if a.assigned_by_user_id else None,
            "confidence": a.confidence,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
    
    @staticmethod
    def _event_to_dict(e: BehaviorEvent) -> dict:
        return {
            "id": str(e.id),
            "event_type": e.event_type,
            "event_name": e.event_name,
            "event_data": e.event_data,
            "channel": e.channel,
            "country": e.country,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
    
    @staticmethod
    def _note_to_dict(n: CustomerNote) -> dict:
        return {
            "id": str(n.id),
            "content": n.content,
            "note_type": n.note_type,
            "is_private": n.is_private,
            "created_by": str(n.created_by) if n.created_by else None,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }


customer_profile_service = CustomerProfileService()
