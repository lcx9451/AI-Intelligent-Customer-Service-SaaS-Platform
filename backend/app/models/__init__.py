"""AI 模型客户端接口定义。

定义统一的 AI 客户端协议：
- AIChatClient：聊天完成客户端协议
- 支持 Qwen/OpenAI/Anthropic 模型互换
"""

from app.models.user import User, UserRole
from app.models.session import Session, SessionStatus, ChannelType
from app.models.message import Message
from app.models.ticket import Ticket, TicketPriority, TicketStatus, TicketCategory
from app.models.customer import Customer
from app.models.template import Template, TemplateCategory
from app.models.prompt import PromptTemplate, PromptType
from app.models.audit_log import AuditLog
from app.models.api_key import APIKey
from app.models.marketing import MarketingStrategy, MarketingStrategyType

__all__ = [
    "User",
    "UserRole",
    "Session",
    "SessionStatus",
    "ChannelType",
    "Message",
    "Ticket",
    "TicketPriority",
    "TicketStatus",
    "TicketCategory",
    "Customer",
    "Template",
    "TemplateCategory",
    "PromptTemplate",
    "PromptType",
    "AuditLog",
    "APIKey",
    "MarketingStrategy",
    "MarketingStrategyType",
]
