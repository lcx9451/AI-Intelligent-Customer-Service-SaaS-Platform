"""Customer profile API routes for tags, RFM segmentation and behavior tracking."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.services.customer_profile_service import customer_profile_service
from app.schemas.common import success_response

router = APIRouter()


# -- Profile Endpoints --------------------------------------------------------

@router.get("/profiles/{customer_id}", response_model=dict)
async def get_profile(
    req: Request,
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get or create customer profile."""
    result = await customer_profile_service.get_or_create_profile(
        customer_id=customer_id,
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.put("/profiles/{customer_id}", response_model=dict)
async def update_profile(
    req: Request,
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Update customer profile."""
    body = await req.json() if req.body else {}
    result = await customer_profile_service.update_profile(
        customer_id=customer_id,
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        updates=body,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/profiles/{customer_id}/compute-rfm", response_model=dict)
async def compute_rfm(
    req: Request,
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Compute RFM scores for a customer."""
    body = await req.json() if req.body else {}
    result = await customer_profile_service.compute_rfm(
        customer_id=customer_id,
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        session_data=body,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


# -- Tag Endpoints -------------------------------------------------------------

@router.post("/tags", response_model=dict)
async def create_tag(
    req: Request,
    name: str = Query(...),
    category: Optional[str] = Query(None),
    color: str = Query("#3b82f6"),
    description: Optional[str] = Query(None),
    auto_tag: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Create a customer tag."""
    result = await customer_profile_service.create_tag(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        name=name,
        category=category,
        color=color,
        description=description,
        auto_tag=auto_tag,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/tags", response_model=dict)
async def list_tags(
    req: Request,
    category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """List all customer tags."""
    result = await customer_profile_service.list_tags(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        category=category,
        db=db,
    )
    return success_response(data={"items": result, "total": len(result)}, request_id=req.state.request_id)


@router.post("/tags/assign", response_model=dict)
async def assign_tag(
    req: Request,
    customer_id: str = Query(...),
    tag_id: str = Query(...),
    assigned_by: str = Query("system"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Assign a tag to a customer."""
    result = await customer_profile_service.assign_tag(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        customer_id=customer_id,
        tag_id=tag_id,
        assigned_by=assigned_by,
        assigned_by_user_id=str(user.user_id) if user.user_id else None,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.delete("/tags/{tag_id}", response_model=dict)
async def remove_tag(
    req: Request,
    tag_id: str,
    customer_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Remove a tag from a customer."""
    result = await customer_profile_service.remove_tag(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        customer_id=customer_id,
        tag_id=tag_id,
        db=db,
    )
    return success_response(data={"removed": result}, request_id=req.state.request_id)


@router.get("/customers/{customer_id}/tags", response_model=dict)
async def get_customer_tags(
    req: Request,
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get all tags for a customer."""
    result = await customer_profile_service.get_customer_tags(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        customer_id=customer_id,
        db=db,
    )
    return success_response(data={"items": result, "total": len(result)}, request_id=req.state.request_id)


# -- Behavior Endpoints --------------------------------------------------------

@router.post("/behavior/events", response_model=dict)
async def track_event(
    req: Request,
    customer_id: str = Query(...),
    event_type: str = Query(...),
    event_name: str = Query(...),
    session_id: Optional[str] = Query(None),
    channel: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Track a customer behavior event."""
    body = await req.json() if req.body else {}
    result = await customer_profile_service.track_event(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        customer_id=customer_id,
        event_type=event_type,
        event_name=event_name,
        event_data=body,
        session_id=session_id,
        channel=channel,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/customers/{customer_id}/behavior", response_model=dict)
async def get_behavior_timeline(
    req: Request,
    customer_id: str,
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get customer behavior timeline."""
    result = await customer_profile_service.get_behavior_timeline(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        customer_id=customer_id,
        days=days,
        limit=limit,
        db=db,
    )
    return success_response(data={"items": result, "total": len(result)}, request_id=req.state.request_id)


# -- Notes Endpoints -----------------------------------------------------------

@router.post("/customers/{customer_id}/notes", response_model=dict)
async def add_note(
    req: Request,
    customer_id: str,
    content: str = Query(...),
    note_type: str = Query("manual"),
    is_private: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Add a note to a customer."""
    result = await customer_profile_service.add_note(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        customer_id=customer_id,
        content=content,
        note_type=note_type,
        is_private=is_private,
        created_by=str(user.user_id) if user.user_id else None,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/customers/{customer_id}/notes", response_model=dict)
async def get_notes(
    req: Request,
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get all notes for a customer."""
    result = await customer_profile_service.get_notes(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        customer_id=customer_id,
        db=db,
    )
    return success_response(data={"items": result, "total": len(result)}, request_id=req.state.request_id)


# -- Analytics Endpoints -------------------------------------------------------

@router.get("/analytics/segments", response_model=dict)
async def get_segment_stats(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get customer distribution by RFM segment."""
    result = await customer_profile_service.get_segment_stats(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/analytics/tag-stats", response_model=dict)
async def get_tag_stats(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get tag usage statistics."""
    result = await customer_profile_service.get_tag_stats(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data={"items": result}, request_id=req.state.request_id)
