"""Knowledge base model for RAG and document management."""

from sqlalchemy import Column, String, Text, Boolean, Integer, Float, DateTime, JSON
from sqlalchemy.sql import func

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import UUID


class KnowledgeDocument(AuditMixin, Base):
    """Knowledge document with vector indexing support."""
    __tablename__ = "knowledge_documents"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(100), nullable=True, index=True)
    tags = Column(JSON, default=list)
    language = Column(String(10), default="en", index=True)
    
    # Vector metadata
    vector_id = Column(String(100), unique=True, nullable=True)  # Milvus vector ID
    embedding_model = Column(String(50), nullable=True)
    vector_dim = Column(Integer, nullable=True)
    
    # Status
    status = Column(String(20), default="draft", index=True)  # draft/indexing/active/archived
    is_published = Column(Boolean, default=False)
    priority = Column(Integer, default=0)  # Higher = more important in RAG
    
    # Usage stats
    view_count = Column(Integer, default=0)
    helpful_count = Column(Integer, default=0)
    unhelpful_count = Column(Integer, default=0)
    
    # Source info
    source_url = Column(String(1000), nullable=True)
    source_file = Column(String(500), nullable=True)
    file_type = Column(String(20), nullable=True)  # pdf/docx/html/md
    
    # Metadata
    doc_metadata = Column(JSON, default=dict)
    
    def __repr__(self):
        return f"<KnowledgeDocument(id={self.id}, title={self.title}, status={self.status})>"


class KnowledgeCollection(AuditMixin, Base):
    """Collection/group of knowledge documents."""
    __tablename__ = "knowledge_collections"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    
    # Collection settings
    default_language = Column(String(10), default="en")
    auto_index = Column(Boolean, default=True)  # Auto index new documents
    embedding_model = Column(String(50), default="text-embedding-3-small")
    
    # Stats
    document_count = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<KnowledgeCollection(id={self.id}, name={self.name})>"


class KnowledgeQueryLog(AuditMixin, Base):
    """Log of knowledge base queries for analytics."""
    __tablename__ = "knowledge_query_logs"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    query_text = Column(Text, nullable=False)
    query_language = Column(String(10), nullable=True)
    
    # Results
    result_count = Column(Integer, default=0)
    top_result_id = Column(UUID(as_uuid=True), nullable=True)
    top_score = Column(Float, nullable=True)
    
    # Context
    session_id = Column(UUID(as_uuid=True), nullable=True)
    user_id = Column(UUID(as_uuid=True), nullable=True)
    source = Column(String(50), default="api")  # api/chat/search
    
    # Feedback
    was_helpful = Column(Boolean, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def __repr__(self):
        return f"<KnowledgeQueryLog(id={self.id}, query={self.query_text[:50]})>"
