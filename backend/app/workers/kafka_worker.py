"""Kafka event producer and consumer with local fallback support."""

import json
import uuid
import asyncio
from collections import deque
from datetime import datetime, timezone
from typing import Any, Callable

from app.core.config import get_settings

from app.core.logging import get_logger
logger = get_logger()
settings = get_settings()


class InMemoryEventQueue:
    """In-memory event queue for local development fallback."""
    
    _consumers: dict[str, list[Callable]] = {}
    _queues: dict[str, deque] = {}
    
    @classmethod
    def publish(cls, topic: str, message: dict[str, Any]) -> None:
        """Publish message to in-memory queue and notify consumers."""
        if topic not in cls._queues:
            cls._queues[topic] = deque(maxlen=1000)
        cls._queues[topic].append(message)
        
        if topic in cls._consumers:
            for callback in cls._consumers[topic]:
                asyncio.create_task(cls._safe_callback(callback, message))
    
    @classmethod
    def register_consumer(cls, topic: str, callback: Callable) -> None:
        """Register consumer callback for a topic."""
        if topic not in cls._consumers:
            cls._consumers[topic] = []
        cls._consumers[topic].append(callback)
        
        if topic in cls._queues:
            for message in cls._queues[topic]:
                asyncio.create_task(cls._safe_callback(callback, message))
    
    @staticmethod
    async def _safe_callback(callback: Callable, message: dict[str, Any]) -> None:
        """Safely execute callback with error handling."""
        try:
            await callback(message)
        except Exception:
            logger.exception("Error processing in-memory event")


class KafkaEventService:
    """Kafka-based event publisher with local fallback."""
    
    def __init__(self) -> None:
        self._producer = None
        self._consumers: dict[str, Any] = {}
        self._initialized = False
        self._use_fallback = not settings.kafka_enabled
    
    async def start(self) -> None:
        """Initialize Kafka producer or enable fallback mode."""
        if self._initialized:
            return
        
        if self._use_fallback:
            logger.info("📦 Kafka disabled (local mode), using in-memory event queue")
            self._initialized = True
            return
        
        if not settings.kafka_bootstrap_servers:
            logger.info("Kafka not configured, falling back to in-memory queue")
            self._use_fallback = True
            self._initialized = True
            return
        
        try:
            from aiokafka import AIOKafkaProducer
            self._producer = AIOKafkaProducer(
                bootstrap_servers=settings.kafka_bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                acks="all",
                retries=3,
                max_in_flight_requests_per_connection=1,
            )
            await self._producer.start()
            self._initialized = True
            logger.info("✅ Kafka producer started: %s", settings.kafka_bootstrap_servers)
        except Exception as exc:
            logger.warning("⚠️  Kafka unavailable (%s), using in-memory fallback", exc)
            self._use_fallback = True
            self._initialized = True
    
    async def stop(self) -> None:
        """Shutdown the Kafka producer and consumers."""
        for consumer in self._consumers.values():
            try:
                if hasattr(consumer, 'stop'):
                    await consumer.stop()
            except Exception:
                pass
        self._consumers.clear()
        if self._producer and hasattr(self._producer, 'stop'):
            await self._producer.stop()
        self._initialized = False
    
    async def publish(self, topic: str, event_type: str, payload: dict[str, Any]) -> None:
        """Publish an event to Kafka or in-memory queue."""
        message = {
            "event_id": str(uuid.uuid4()),
            "event_type": event_type,
            "payload": payload,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        
        if self._use_fallback:
            InMemoryEventQueue.publish(topic, message)
            logger.debug("📦 Event queued (in-memory): %s → %s", topic, event_type)
            return
        
        if not self._initialized or not self._producer:
            logger.warning("Kafka producer not initialized, event dropped: %s", event_type)
            return
        
        try:
            from aiokafka.errors import KafkaError
            await self._producer.send_and_wait(topic, message)
            logger.debug("Event published to %s: %s", topic, event_type)
        except Exception as exc:
            logger.error("Failed to publish event to %s: %s", topic, exc)
            raise

    async def publish_session_event(
        self,
        event_type: str,
        session_id: str,
        **kwargs: Any,
    ) -> None:
        """Publish a session-related event."""
        await self.publish(
            "session.events",
            event_type,
            {"session_id": session_id, **kwargs},
        )

    async def publish_ticket_event(
        self,
        event_type: str,
        ticket_id: str,
        **kwargs: Any,
    ) -> None:
        """Publish a ticket-related event."""
        await self.publish(
            "ticket.events",
            event_type,
            {"ticket_id": ticket_id, **kwargs},
        )

    async def publish_ai_event(
        self,
        event_type: str,
        session_id: str,
        **kwargs: Any,
    ) -> None:
        """Publish AI-related event."""
        await self.publish(
            "ai.events",
            event_type,
            {"session_id": session_id, **kwargs},
        )

    async def publish_audit_event(
        self,
        event_type: str,
        user_id: str,
        resource: str,
        action: str,
        **kwargs: Any,
    ) -> None:
        """Publish an audit log event."""
        await self.publish(
            "audit.events",
            event_type,
            {
                "user_id": user_id,
                "resource": resource,
                "action": action,
                **kwargs,
            },
        )
    
    def register_consumer(
        self,
        topic: str,
        group_id: str,
        callback: Callable,
    ) -> None:
        """Register a consumer callback for a topic."""
        if self._use_fallback:
            InMemoryEventQueue.register_consumer(topic, callback)
            logger.debug("📦 In-memory consumer registered: topic=%s", topic)
            return
        
        from aiokafka import AIOKafkaConsumer
        from aiokafka.errors import KafkaError
        
        consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=settings.kafka_bootstrap_servers,
            group_id=group_id,
            value_deserializer=lambda v: json.loads(v.decode("utf-8")),
            auto_offset_reset="earliest",
            enable_auto_commit=True,
        )
        consumer_key = f"{topic}:{group_id}"
        self._consumers[consumer_key] = consumer
        
        async def _consume_loop() -> None:
            try:
                await consumer.start()
                logger.info("Kafka consumer started: topic=%s, group=%s", topic, group_id)
                async for msg in consumer:
                    try:
                        await callback(msg.value)
                    except Exception:
                        logger.exception("Error processing message from %s", topic)
            except KafkaError:
                logger.error("Consumer loop interrupted for %s", topic)
        
        asyncio.create_task(_consume_loop())
    
    @property
    def is_using_fallback(self) -> bool:
        """Check if using in-memory fallback."""
        return self._use_fallback


kafka_service = KafkaEventService()
