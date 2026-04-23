"""Knowledge base service with RAG search and document management."""

from typing import Optional
from datetime import datetime, timezone

from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import (
    KnowledgeDocument, KnowledgeCollection, KnowledgeQueryLog
)

from app.core.logging import get_logger
logger = get_logger()


class VectorStoreInterface:
    """Abstract interface for vector stores (Milvus, pgvector, etc.)."""
    
    async def connect(self, **kwargs):
        raise NotImplementedError
    
    async def create_collection(self, name: str, dim: int, **kwargs) -> bool:
        raise NotImplementedError
    
    async def insert(self, collection_name: str, vectors: list, metadata: list) -> list:
        raise NotImplementedError
    
    async def search(self, collection_name: str, vector: list, top_k: int = 5, filter_expr: str = None) -> list:
        raise NotImplementedError
    
    async def delete(self, collection_name: str, ids: list) -> bool:
        raise NotImplementedError
    
    async def get_collection_stats(self, collection_name: str) -> dict:
        raise NotImplementedError


class InMemoryVectorStore(VectorStoreInterface):
    """Simple in-memory vector store for development/testing."""
    
    def __init__(self):
        self.collections: dict = {}
    
    async def connect(self, **kwargs):
        logger.info("Using in-memory vector store (dev mode)")
    
    async def create_collection(self, name: str, dim: int, **kwargs) -> bool:
        if name not in self.collections:
            self.collections[name] = {"dim": dim, "vectors": [], "metadata": []}
        return True
    
    async def insert(self, collection_name: str, vectors: list, metadata: list) -> list:
        if collection_name not in self.collections:
            raise ValueError(f"Collection {collection_name} not found")
        
        ids = []
        for i, (vec, meta) in enumerate(zip(vectors, metadata)):
            idx = len(self.collections[collection_name]["vectors"])
            self.collections[collection_name]["vectors"].append(vec)
            self.collections[collection_name]["metadata"].append(meta)
            ids.append(f"{collection_name}_{idx}")
        return ids
    
    async def search(self, collection_name: str, vector: list, top_k: int = 5, filter_expr: str = None) -> list:
        """Simple cosine similarity search."""
        if collection_name not in self.collections:
            return []
        
        import math
        
        def cosine_similarity(v1, v2):
            dot = sum(a * b for a, b in zip(v1, v2))
            norm1 = math.sqrt(sum(a * a for a in v1))
            norm2 = math.sqrt(sum(b * b for b in v2))
            if norm1 == 0 or norm2 == 0:
                return 0
            return dot / (norm1 * norm2)
        
        results = []
        for i, stored_vec in enumerate(self.collections[collection_name]["vectors"]):
            score = cosine_similarity(vector, stored_vec)
            results.append({
                "id": f"{collection_name}_{i}",
                "score": score,
                "metadata": self.collections[collection_name]["metadata"][i],
            })
        
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
    
    async def delete(self, collection_name: str, ids: list) -> bool:
        if collection_name in self.collections:
            self.collections.pop(collection_name, None)
        return True
    
    async def get_collection_stats(self, collection_name: str) -> dict:
        if collection_name not in self.collections:
            return {"count": 0}
        return {"count": len(self.collections[collection_name]["vectors"])}


class MilvusVectorStore(VectorStoreInterface):
    """Milvus vector store for production RAG."""
    
    async def connect(self, host: str = "localhost", port: int = 19530, **kwargs):
        try:
            from pymilvus import connections
            connections.connect(host=host, port=port)
            logger.info(f"Connected to Milvus at {host}:{port}")
        except ImportError:
            logger.warning("pymilvus not installed, falling back to in-memory store")
            return InMemoryVectorStore()
        except Exception as e:
            logger.warning(f"Failed to connect to Milvus: {e}, falling back to in-memory store")
            return InMemoryVectorStore()


class EmbeddingInterface:
    """Interface for generating text embeddings."""
    
    async def embed_text(self, text: str, model: str = "text-embedding-3-small") -> list:
        raise NotImplementedError
    
    async def embed_texts(self, texts: list, model: str = "text-embedding-3-small") -> list:
        raise NotImplementedError


class OpenAIEmbedding(EmbeddingInterface):
    """OpenAI text embedding."""
    
    def __init__(self, api_key: str = None, model: str = "text-embedding-3-small"):
        self.api_key = api_key
        self.model = model
    
    async def embed_text(self, text: str, model: str = None) -> list:
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=self.api_key)
            response = await client.embeddings.create(
                model=model or self.model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"OpenAI embedding failed: {e}")
            return [0.0] * 1536  # Return zero vector as fallback
    
    async def embed_texts(self, texts: list, model: str = None) -> list:
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=self.api_key)
            response = await client.embeddings.create(
                model=model or self.model,
                input=texts
            )
            return [d.embedding for d in response.data]
        except Exception as e:
            logger.error(f"OpenAI batch embedding failed: {e}")
            return [[0.0] * 1536 for _ in texts]


class KnowledgeService:
    """Service for knowledge base operations with RAG support."""
    
    def __init__(self):
        self.vector_store: Optional[VectorStoreInterface] = None
        self.embedder: Optional[EmbeddingInterface] = None
    
    async def initialize(self, config: dict = None):
        """Initialize vector store and embedding service."""
        config = config or {}
        
        # Initialize vector store
        store_type = config.get("vector_store", "inmemory")
        if store_type == "milvus":
            self.vector_store = MilvusVectorStore()
            await self.vector_store.connect(
                host=config.get("milvus_host", "localhost"),
                port=config.get("milvus_port", 19530),
            )
        else:
            self.vector_store = InMemoryVectorStore()
            await self.vector_store.connect()
        
        # Initialize embedder
        embedder_type = config.get("embedder", "openai")
        if embedder_type == "openai":
            self.embedder = OpenAIEmbedding(
                api_key=config.get("openai_api_key"),
                model=config.get("embedding_model", "text-embedding-3-small"),
            )
    
    async def ensure_collection(self, tenant_id: str, collection_name: str = None):
        """Ensure vector collection exists for tenant."""
        name = collection_name or f"kb_{tenant_id.replace('-', '_')}"
        dim = 1536  # OpenAI embedding dimension
        await self.vector_store.create_collection(name, dim)
        return name
    
    # -- Document CRUD ---------------------------------------------------------
    
    async def create_document(
        self,
        tenant_id: str,
        title: str,
        content: str,
        category: str = None,
        tags: list = None,
        language: str = "en",
        source_url: str = None,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Create a new knowledge document and index it."""
        if db is None:
            return {"error": "Database session required"}
        
        doc = KnowledgeDocument(
            tenant_id=tenant_id,
            title=title,
            content=content,
            category=category,
            tags=tags or [],
            language=language,
            source_url=source_url,
            status="draft",
        )
        db.add(doc)
        await db.flush()
        
        # Auto-index if embedder available
        if self.embedder:
            try:
                await self._index_document(doc, db)
            except Exception as e:
                logger.error(f"Failed to index document {doc.id}: {e}")
        
        await db.commit()
        return {"id": str(doc.id), "status": doc.status}
    
    async def _index_document(self, doc: KnowledgeDocument, db: AsyncSession):
        """Generate embeddings and store in vector database."""
        if not self.embedder or not self.vector_store:
            return
        
        # Generate embedding
        embedding = await self.embedder.embed_text(doc.content[:8000])  # Truncate for embedding limit
        
        # Store in vector DB
        collection_name = await self.ensure_collection(str(doc.tenant_id))
        vector_ids = await self.vector_store.insert(
            collection_name,
            [embedding],
            [{"doc_id": str(doc.id), "title": doc.title, "category": doc.category}],
        )
        
        # Update document with vector info
        doc.vector_id = vector_ids[0] if vector_ids else None
        doc.embedding_model = self.embedder.model if hasattr(self.embedder, 'model') else "unknown"
        doc.vector_dim = len(embedding)
        doc.status = "active"
    
    async def search_documents(
        self,
        tenant_id: str,
        query: str,
        category: str = None,
        language: str = None,
        top_k: int = 5,
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """Search knowledge documents using vector similarity + metadata filter."""
        results = []
        
        # Vector search if embedder available
        if self.embedder and self.vector_store:
            try:
                query_embedding = await self.embedder.embed_text(query)
                collection_name = await self.ensure_collection(tenant_id)
                
                vector_results = await self.vector_store.search(
                    collection_name, query_embedding, top_k=top_k * 2
                )
                
                # Extract doc IDs
                doc_ids = [r["metadata"].get("doc_id") for r in vector_results if r.get("metadata")]
                
                # Fetch full documents from DB
                if db and doc_ids:
                    stmt = select(KnowledgeDocument).where(
                        KnowledgeDocument.id.in_(doc_ids),
                        KnowledgeDocument.tenant_id == tenant_id,
                        KnowledgeDocument.status == "active",
                    )
                    if category:
                        stmt = stmt.where(KnowledgeDocument.category == category)
                    if language:
                        stmt = stmt.where(KnowledgeDocument.language == language)
                    
                    db_results = (await db.execute(stmt)).scalars().all()
                    results = [self._doc_to_dict(d) for d in db_results]
            except Exception as e:
                logger.error(f"Vector search failed, falling back to text search: {e}")
        
        # Fallback to text search
        if not results and db:
            results = await self._text_search(tenant_id, query, category, language, top_k, db)
        
        # Log query
        if db:
            await self._log_query(tenant_id, query, language, len(results), db)
        
        return {"results": results, "total": len(results)}
    
    async def _text_search(
        self, tenant_id: str, query: str, category: str, language: str, top_k: int, db: AsyncSession
    ) -> list:
        """Fallback text search using ILIKE."""
        search_terms = query.split()
        conditions = [KnowledgeDocument.tenant_id == tenant_id, KnowledgeDocument.status == "active"]
        
        if category:
            conditions.append(KnowledgeDocument.category == category)
        if language:
            conditions.append(KnowledgeDocument.language == language)
        
        # Search in title and content
        text_conditions = []
        for term in search_terms:
            text_conditions.append(KnowledgeDocument.title.ilike(f"%{term}%"))
            text_conditions.append(KnowledgeDocument.content.ilike(f"%{term}%"))
        
        if text_conditions:
            conditions.append(or_(*text_conditions))
        
        stmt = select(KnowledgeDocument).where(*conditions).limit(top_k)
        docs = (await db.execute(stmt)).scalars().all()
        return [self._doc_to_dict(d) for d in docs]
    
    async def get_document(self, doc_id: str, tenant_id: str, db: AsyncSession) -> Optional[dict]:
        """Get a single document by ID."""
        stmt = select(KnowledgeDocument).where(
            KnowledgeDocument.id == doc_id,
            KnowledgeDocument.tenant_id == tenant_id,
        )
        doc = (await db.execute(stmt)).scalar_one_or_none()
        if doc:
            return self._doc_to_dict(doc)
        return None
    
    async def update_document(
        self, doc_id: str, tenant_id: str, updates: dict, db: AsyncSession
    ) -> dict:
        """Update a document and re-index if content changed."""
        doc = await self.get_document(doc_id, tenant_id, db)
        if not doc:
            return {"error": "Document not found"}
        
        stmt = select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
        doc_obj = (await db.execute(stmt)).scalar_one()
        
        for key, value in updates.items():
            if hasattr(doc_obj, key):
                setattr(doc_obj, key, value)
        
        # Re-index if content changed
        if "content" in updates or "title" in updates:
            try:
                await self._index_document(doc_obj, db)
            except Exception as e:
                logger.error(f"Re-indexing failed for {doc_id}: {e}")
        
        await db.commit()
        return {"id": doc_id, "status": "updated"}
    
    async def delete_document(self, doc_id: str, tenant_id: str, db: AsyncSession) -> bool:
        """Delete a document and remove from vector index."""
        stmt = select(KnowledgeDocument).where(
            KnowledgeDocument.id == doc_id,
            KnowledgeDocument.tenant_id == tenant_id,
        )
        doc = (await db.execute(stmt)).scalar_one_or_none()
        if not doc:
            return False
        
        # Remove from vector store
        if doc.vector_id and self.vector_store:
            try:
                collection_name = await self.ensure_collection(tenant_id)
                await self.vector_store.delete(collection_name, [doc.vector_id])
            except Exception as e:
                logger.error(f"Failed to delete from vector store: {e}")
        
        await db.delete(doc)
        await db.commit()
        return True
    
    async def bulk_import(
        self, tenant_id: str, documents: list, db: AsyncSession
    ) -> dict:
        """Bulk import documents."""
        created = 0
        failed = 0
        
        for doc_data in documents:
            try:
                result = await self.create_document(
                    tenant_id=tenant_id,
                    title=doc_data.get("title", "Untitled"),
                    content=doc_data.get("content", ""),
                    category=doc_data.get("category"),
                    tags=doc_data.get("tags", []),
                    language=doc_data.get("language", "en"),
                    db=db,
                )
                if "error" not in result:
                    created += 1
                else:
                    failed += 1
            except Exception as e:
                logger.error(f"Bulk import failed for doc: {e}")
                failed += 1
        
        return {"created": created, "failed": failed}
    
    # -- Collections -----------------------------------------------------------
    
    async def create_collection(
        self, tenant_id: str, name: str, description: str = None, db: Optional[AsyncSession] = None
    ) -> dict:
        """Create a knowledge collection."""
        if db is None:
            return {"error": "Database session required"}
        
        coll = KnowledgeCollection(
            tenant_id=tenant_id,
            name=name,
            description=description,
        )
        db.add(coll)
        await db.commit()
        return {"id": str(coll.id), "name": coll.name}
    
    async def list_collections(self, tenant_id: str, db: AsyncSession) -> list:
        """List all collections for a tenant."""
        stmt = select(KnowledgeCollection).where(
            KnowledgeCollection.tenant_id == tenant_id
        ).order_by(KnowledgeCollection.created_at.desc())
        colls = (await db.execute(stmt)).scalars().all()
        return [self._coll_to_dict(c) for c in colls]
    
    # -- Query logging ---------------------------------------------------------
    
    async def _log_query(self, tenant_id: str, query: str, language: str, result_count: int, db: AsyncSession):
        """Log knowledge base query for analytics."""
        log = KnowledgeQueryLog(
            tenant_id=tenant_id,
            query_text=query,
            query_language=language,
            result_count=result_count,
        )
        db.add(log)
        await db.flush()
    
    async def get_query_stats(self, tenant_id: str, days: int = 30, db: AsyncSession = None) -> dict:
        """Get query statistics for analytics."""
        if db is None:
            return {"total_queries": 0, "avg_results": 0}
        
        from datetime import timedelta
        since = datetime.now(timezone.utc) - timedelta(days=days)
        
        stmt = select(func.count()).select_from(KnowledgeQueryLog).where(
            KnowledgeQueryLog.tenant_id == tenant_id,
            KnowledgeQueryLog.created_at >= since,
        )
        total = (await db.execute(stmt)).scalar() or 0
        
        avg_stmt = select(func.avg(KnowledgeQueryLog.result_count)).where(
            KnowledgeQueryLog.tenant_id == tenant_id,
            KnowledgeQueryLog.created_at >= since,
        )
        avg_results = (await db.execute(avg_stmt)).scalar() or 0
        
        return {"total_queries": total, "avg_results": round(float(avg_results), 1)}
    
    # -- Helpers ---------------------------------------------------------------
    
    @staticmethod
    def _doc_to_dict(doc: KnowledgeDocument) -> dict:
        return {
            "id": str(doc.id),
            "title": doc.title,
            "content": doc.content[:500] + "..." if len(doc.content) > 500 else doc.content,
            "category": doc.category,
            "tags": doc.tags or [],
            "language": doc.language,
            "status": doc.status,
            "priority": doc.priority,
            "view_count": doc.view_count,
            "helpful_count": doc.helpful_count,
            "source_url": doc.source_url,
            "created_at": doc.created_at.isoformat() if doc.created_at else None,
            "updated_at": doc.updated_at.isoformat() if doc.updated_at else None,
        }
    
    @staticmethod
    def _coll_to_dict(coll: KnowledgeCollection) -> dict:
        return {
            "id": str(coll.id),
            "name": coll.name,
            "description": coll.description,
            "category": coll.category,
            "document_count": coll.document_count,
            "default_language": coll.default_language,
            "auto_index": coll.auto_index,
            "created_at": coll.created_at.isoformat() if coll.created_at else None,
        }


knowledge_service = KnowledgeService()
