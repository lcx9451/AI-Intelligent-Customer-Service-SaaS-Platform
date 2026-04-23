"""Notification service for multi-channel alerts and messaging."""

from typing import Optional
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import (
    Notification, NotificationRule, NotificationTemplate,
    NotificationChannel, NotificationPriority, NotificationStatus
)

from app.core.logging import get_logger
logger = get_logger()


class EmailProvider:
    """Email notification provider interface."""
    
    async def send(self, to: str, subject: str, body: str, **kwargs) -> dict:
        logger.info(f"[EMAIL] Would send to {to}: {subject}")
        return {"success": True, "message_id": "mock-email-001"}


class SMSProvider:
    """SMS notification provider interface."""
    
    async def send(self, to: str, body: str, **kwargs) -> dict:
        logger.info(f"[SMS] Would send to {to}: {body[:50]}...")
        return {"success": True, "message_id": "mock-sms-001"}


class PushProvider:
    """Push notification provider interface."""
    
    async def send(self, to: str, title: str, body: str, **kwargs) -> dict:
        logger.info(f"[PUSH] Would send to {to}: {title}")
        return {"success": True, "message_id": "mock-push-001"}


class WebhookProvider:
    """Webhook notification provider interface."""
    
    async def send(self, url: str, payload: dict, **kwargs) -> dict:
        logger.info(f"[WEBHOOK] Would POST to {url}")
        return {"success": True, "message_id": "mock-webhook-001"}


class NotificationService:
    """Service for multi-channel notifications with rule-based triggering."""
    
    def __init__(self):
        self.providers = {
            NotificationChannel.EMAIL: EmailProvider(),
            NotificationChannel.SMS: SMSProvider(),
            NotificationChannel.PUSH: PushProvider(),
            NotificationChannel.WEBHOOK: WebhookProvider(),
        }
    
    async def send_notification(
        self,
        tenant_id: str,
        title: str,
        content: str,
        channel: NotificationChannel,
        recipient: str,
        priority: NotificationPriority = NotificationPriority.MEDIUM,
        template_id: Optional[str] = None,
        metadata: Optional[dict] = None,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Send a notification through specified channel."""
        if db is None:
            return {"error": "Database session required"}
        
        # Create notification record
        notification = Notification(
            tenant_id=tenant_id,
            title=title,
            content=content,
            channel=channel,
            recipient=recipient,
            priority=priority,
            template_id=template_id,
            notification_metadata=metadata or {},
            status=NotificationStatus.PENDING,
        )
        db.add(notification)
        await db.flush()
        
        # Send through provider
        try:
            provider = self.providers.get(channel)
            if not provider:
                raise ValueError(f"Unknown channel: {channel}")
            
            if channel == NotificationChannel.EMAIL:
                result = await provider.send(recipient, title, content)
            elif channel == NotificationChannel.SMS:
                result = await provider.send(recipient, content)
            elif channel == NotificationChannel.PUSH:
                result = await provider.send(recipient, title, content)
            elif channel == NotificationChannel.WEBHOOK:
                result = await provider.send(recipient, {"title": title, "content": content})
            else:
                result = {"success": True, "message_id": "in-app"}
            
            if result.get("success"):
                notification.status = NotificationStatus.SENT
                notification.sent_at = datetime.now(timezone.utc)
                notification.external_id = result.get("message_id")
            else:
                notification.status = NotificationStatus.FAILED
                notification.error_message = result.get("error", "Unknown error")
            
            await db.commit()
            
            return {
                "id": str(notification.id),
                "status": notification.status.value,
                "external_id": notification.external_id,
            }
        except Exception as e:
            notification.status = NotificationStatus.FAILED
            notification.error_message = str(e)
            await db.commit()
            logger.error(f"Notification send failed: {e}")
            return {"error": str(e)}
    
    async def send_batch(
        self,
        tenant_id: str,
        title: str,
        content: str,
        channel: NotificationChannel,
        recipients: list,
        priority: NotificationPriority = NotificationPriority.MEDIUM,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Send notification to multiple recipients."""
        results = []
        for recipient in recipients:
            result = await self.send_notification(
                tenant_id=tenant_id,
                title=title,
                content=content,
                channel=channel,
                recipient=recipient,
                priority=priority,
                db=db,
            )
            results.append(result)
        
        success_count = sum(1 for r in results if "error" not in r)
        return {"total": len(results), "success": success_count, "failed": len(results) - success_count}
    
    async def trigger_rule(
        self,
        tenant_id: str,
        event_type: str,
        event_data: dict,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Check rules and trigger notifications based on event."""
        if db is None:
            return {"notifications_sent": 0}
        
        # Find matching rules
        stmt = select(NotificationRule).where(
            NotificationRule.tenant_id == tenant_id,
            NotificationRule.event_type == event_type,
            NotificationRule.enabled == True,
        )
        rules = (await db.execute(stmt)).scalars().all()
        
        notifications_sent = 0
        for rule in rules:
            # Check cooldown
            if rule.cooldown_seconds > 0:
                recent = await self._count_recent_notifications(
                    tenant_id, event_type, rule.cooldown_seconds, db
                )
                if recent >= rule.max_per_hour:
                    continue
            
            # Send notifications to recipients
            for channel_str in rule.channels or ["in_app"]:
                try:
                    channel = NotificationChannel(channel_str)
                except ValueError:
                    continue
                
                for recipient in rule.recipients or []:
                    result = await self.send_notification(
                        tenant_id=tenant_id,
                        title=f"Alert: {event_type}",
                        content=str(event_data),
                        channel=channel,
                        recipient=recipient,
                        priority=rule.priority_override or NotificationPriority.MEDIUM,
                        db=db,
                    )
                    if "error" not in result:
                        notifications_sent += 1
        
        return {"notifications_sent": notifications_sent, "rules_matched": len(rules)}
    
    async def create_rule(
        self,
        tenant_id: str,
        name: str,
        event_type: str,
        channels: list,
        recipients: list,
        conditions: Optional[dict] = None,
        cooldown_seconds: int = 300,
        max_per_hour: int = 10,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Create a notification rule."""
        if db is None:
            return {"error": "Database session required"}
        
        rule = NotificationRule(
            tenant_id=tenant_id,
            name=name,
            event_type=event_type,
            channels=channels,
            recipients=recipients,
            conditions=conditions or {},
            cooldown_seconds=cooldown_seconds,
            max_per_hour=max_per_hour,
        )
        db.add(rule)
        await db.commit()
        return {"id": str(rule.id), "name": rule.name}
    
    async def list_rules(self, tenant_id: str, db: AsyncSession) -> list:
        """List all notification rules."""
        stmt = select(NotificationRule).where(
            NotificationRule.tenant_id == tenant_id
        ).order_by(NotificationRule.created_at.desc())
        rules = (await db.execute(stmt)).scalars().all()
        return [self._rule_to_dict(r) for r in rules]
    
    async def create_template(
        self,
        tenant_id: str,
        name: str,
        event_type: str = None,
        email_subject: str = None,
        email_body: str = None,
        sms_body: str = None,
        push_title: str = None,
        push_body: str = None,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Create a notification template."""
        if db is None:
            return {"error": "Database session required"}
        
        template = NotificationTemplate(
            tenant_id=tenant_id,
            name=name,
            event_type=event_type,
            email_subject=email_subject,
            email_body=email_body,
            sms_body=sms_body,
            push_title=push_title,
            push_body=push_body,
        )
        db.add(template)
        await db.commit()
        return {"id": str(template.id), "name": template.name}
    
    async def list_templates(self, tenant_id: str, db: AsyncSession) -> list:
        """List all notification templates."""
        stmt = select(NotificationTemplate).where(
            NotificationTemplate.tenant_id == tenant_id
        ).order_by(NotificationTemplate.created_at.desc())
        templates = (await db.execute(stmt)).scalars().all()
        return [self._template_to_dict(t) for t in templates]
    
    async def get_notifications(
        self,
        tenant_id: str,
        user_id: Optional[str] = None,
        status: Optional[str] = None,
        channel: Optional[str] = None,
        page: int = 1,
        limit: int = 20,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Get notification list with filtering."""
        if db is None:
            return {"items": [], "total": 0}
        
        conditions = [Notification.tenant_id == tenant_id]
        if user_id:
            conditions.append(Notification.user_id == user_id)
        if status:
            conditions.append(Notification.status == status)
        if channel:
            conditions.append(Notification.channel == channel)
        
        # Count total
        count_stmt = select(func.count()).select_from(Notification).where(*conditions)
        total = (await db.execute(count_stmt)).scalar() or 0
        
        # Get page
        stmt = (
            select(Notification)
            .where(*conditions)
            .order_by(Notification.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        notifications = (await db.execute(stmt)).scalars().all()
        
        return {
            "items": [self._notification_to_dict(n) for n in notifications],
            "total": total,
            "page": page,
            "limit": limit,
        }
    
    async def get_stats(self, tenant_id: str, days: int = 30, db: Optional[AsyncSession] = None) -> dict:
        """Get notification statistics."""
        if db is None:
            return {"total_sent": 0, "success_rate": 0}
        
        since = datetime.now(timezone.utc) - timedelta(days=days)
        
        total_stmt = select(func.count()).select_from(Notification).where(
            Notification.tenant_id == tenant_id,
            Notification.created_at >= since,
        )
        total = (await db.execute(total_stmt)).scalar() or 0
        
        sent_stmt = select(func.count()).select_from(Notification).where(
            Notification.tenant_id == tenant_id,
            Notification.created_at >= since,
            Notification.status.in_([NotificationStatus.SENT, NotificationStatus.DELIVERED]),
        )
        sent = (await db.execute(sent_stmt)).scalar() or 0
        
        # By channel
        channel_stmt = select(Notification.channel, func.count()).where(
            Notification.tenant_id == tenant_id,
            Notification.created_at >= since,
        ).group_by(Notification.channel)
        channel_rows = (await db.execute(channel_stmt)).all()
        by_channel = {row[0]: row[1] for row in channel_rows}
        
        return {
            "total_sent": total,
            "successful": sent,
            "success_rate": round(sent / total * 100, 1) if total > 0 else 0,
            "by_channel": by_channel,
        }
    
    # -- Helpers ---------------------------------------------------------------
    
    async def _count_recent_notifications(
        self, tenant_id: str, event_type: str, cooldown_seconds: int, db: AsyncSession
    ) -> int:
        """Count recent notifications for rate limiting."""
        since = datetime.now(timezone.utc) - timedelta(seconds=cooldown_seconds)
        stmt = select(func.count()).select_from(Notification).where(
            Notification.tenant_id == tenant_id,
            Notification.created_at >= since,
        )
        return (await db.execute(stmt)).scalar() or 0
    
    @staticmethod
    def _notification_to_dict(n: Notification) -> dict:
        return {
            "id": str(n.id),
            "title": n.title,
            "content": n.content[:200] if n.content else "",
            "channel": n.channel.value if hasattr(n.channel, 'value') else str(n.channel),
            "recipient": n.recipient,
            "priority": n.priority.value if hasattr(n.priority, 'value') else str(n.priority),
            "status": n.status.value if hasattr(n.status, 'value') else str(n.status),
            "created_at": n.created_at.isoformat() if n.created_at else None,
            "sent_at": n.sent_at.isoformat() if n.sent_at else None,
        }
    
    @staticmethod
    def _rule_to_dict(r: NotificationRule) -> dict:
        return {
            "id": str(r.id),
            "name": r.name,
            "event_type": r.event_type,
            "channels": r.channels,
            "recipients": r.recipients,
            "enabled": r.enabled,
            "cooldown_seconds": r.cooldown_seconds,
            "max_per_hour": r.max_per_hour,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
    
    @staticmethod
    def _template_to_dict(t: NotificationTemplate) -> dict:
        return {
            "id": str(t.id),
            "name": t.name,
            "event_type": t.event_type,
            "email_subject": t.email_subject,
            "sms_body": t.sms_body,
            "push_title": t.push_title,
            "is_default": t.is_default,
            "language": t.language,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        }


notification_service = NotificationService()
