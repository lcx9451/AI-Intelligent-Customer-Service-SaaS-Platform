"""Knowledge base API routes for RAG search and document management."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.services.knowledge_service import knowledge_service
from app.schemas.common import success_response

router = APIRouter()


@router.post("/documents", response_model=dict)
async def create_document(
    req: Request,
    title: str = Query(...),
    content: str = Query(...),
    category: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    language: str = Query("en"),
    source_url: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Create a new knowledge document."""
    result = await knowledge_service.create_document(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        title=title,
        content=content,
        category=category,
        tags=tags.split(",") if tags else [],
        language=language,
        source_url=source_url,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/documents/search", response_model=dict)
async def search_documents(
    req: Request,
    query: str = Query(...),
    category: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    top_k: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Search knowledge documents using vector similarity."""
    result = await knowledge_service.search_documents(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        query=query,
        category=category,
        language=language,
        top_k=top_k,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/documents/{doc_id}", response_model=dict)
async def get_document(
    req: Request,
    doc_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get a single document by ID."""
    result = await knowledge_service.get_document(
        doc_id=doc_id,
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.put("/documents/{doc_id}", response_model=dict)
async def update_document(
    req: Request,
    doc_id: str,
    title: Optional[str] = Query(None),
    content: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Update a knowledge document."""
    updates = {}
    if title is not None:
        updates["title"] = title
    if content is not None:
        updates["content"] = content
    if category is not None:
        updates["category"] = category
    if tags is not None:
        updates["tags"] = tags.split(",")
    if status is not None:
        updates["status"] = status
    
    result = await knowledge_service.update_document(
        doc_id=doc_id,
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        updates=updates,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.delete("/documents/{doc_id}", response_model=dict)
async def delete_document(
    req: Request,
    doc_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Delete a knowledge document."""
    result = await knowledge_service.delete_document(
        doc_id=doc_id,
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data={"deleted": result}, request_id=req.state.request_id)


@router.post("/documents/bulk-import", response_model=dict)
async def bulk_import_documents(
    req: Request,
    documents: list = Query(...),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Bulk import documents from JSON array."""
    result = await knowledge_service.bulk_import(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        documents=documents,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/collections", response_model=dict)
async def create_collection(
    req: Request,
    name: str = Query(...),
    description: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Create a knowledge collection."""
    result = await knowledge_service.create_collection(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        name=name,
        description=description,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/collections", response_model=dict)
async def list_collections(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """List all knowledge collections."""
    result = await knowledge_service.list_collections(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data={"items": result, "total": len(result)}, request_id=req.state.request_id)


@router.get("/stats", response_model=dict)
async def get_stats(
    req: Request,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get knowledge base query statistics."""
    result = await knowledge_service.get_query_stats(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        days=days,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/rag/query", response_model=dict)
async def rag_query(
    req: Request,
    query: str = Query(...),
    top_k: int = Query(3, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """RAG query: search knowledge and return relevant context for AI."""
    result = await knowledge_service.search_documents(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        query=query,
        top_k=top_k,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)
