"""User model with RBAC role support."""

from enum import Enum as PyEnum

from sqlalchemy import Column, String, Boolean

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import DbEnum


class UserRole(str, PyEnum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    SUPERVISOR = "supervisor"
    AGENT = "agent"
    VIEWER = "viewer"
    API_USER = "api_user"


class User(AuditMixin, Base):
    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(DbEnum(UserRole, name="user_role_enum"), nullable=False, default=UserRole.AGENT.value, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
