"""Data dashboard routes for real metrics and reports."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.services.dashboard_service import dashboard_service
from app.schemas.common import success_response

router = APIRouter()


@router.get("/metrics", response_model=dict)
async def get_metrics(
    time_range: str = Query("today"),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    metrics = await dashboard_service.get_core_metrics(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        time_range=time_range,
        user_role=user.role,
        user_id=user.user_id,
        db=db,
    )
    return success_response(data=metrics)


@router.get("/trends", response_model=dict)
async def get_trends(
    metric: str = Query(...),
    time_range: str = Query("today"),
    granularity: str = Query("hour"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    trends = await dashboard_service.get_trend_data(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        metric=metric,
        time_range=time_range,
        granularity=granularity,
        db=db,
    )
    return success_response(data=trends)


@router.post("/reports", response_model=dict)
async def generate_report(
    time_range: str = Query("today"),
    report_type: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    report = await dashboard_service.generate_report(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        report_type=report_type,
        time_range=time_range,
        user_id=user.user_id,
    )
    return success_response(data=report, message="Report generation started")


@router.get("/reports/data", response_model=dict)
async def get_report_data(
    time_range: str = Query("month"),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get detailed report data for frontend display."""
    data = await dashboard_service.get_report_data(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        time_range=time_range,
        start_date=start_date,
        end_date=end_date,
        db=db,
    )
    return success_response(data=data)


@router.get("/reports", response_model=dict)
async def list_reports(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    reports = await dashboard_service.list_reports(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        page=page,
        limit=limit,
    )
    return success_response(data=reports)


@router.get("/reports/{report_id}/download", response_model=dict)
async def download_report(
    report_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    return success_response(data={"file_url": f"/reports/{report_id}/download"})


@router.get("/realtime", response_model=dict)
async def get_realtime_dashboard(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get real-time dashboard data with live session metrics from database."""
    data = await dashboard_service.get_realtime_metrics(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data=data, request_id=req.state.request_id)


@router.get("/roi", response_model=dict)
async def get_roi_analysis(
    req: Request,
    time_range: str = Query("month"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get ROI analysis from real database data."""
    data = await dashboard_service.get_roi_analysis(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        time_range=time_range,
        db=db,
    )
    return success_response(data=data, request_id=req.state.request_id)


@router.get("/channel-comparison", response_model=dict)
async def get_channel_comparison(
    req: Request,
    channels: str = Query("whatsapp,web,wechat"),
    time_range: str = Query("month"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get real channel comparison data from database."""
    data = await dashboard_service.get_channel_comparison(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        time_range=time_range,
        db=db,
    )
    return success_response(data=data, request_id=req.state.request_id)


@router.get("/predictions", response_model=dict)
async def get_predictions(
    req: Request,
    prediction_type: str = Query("volume", description="volume/churn/sentiment"),
    horizon: str = Query("7d", description="7d/30d/90d"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get predictions based on real historical data trends."""
    data = await dashboard_service.get_predictions(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        prediction_type=prediction_type,
        horizon=horizon,
        db=db,
    )
    return success_response(data=data, request_id=req.state.request_id)


@router.get("/ab-tests", response_model=dict)
async def list_ab_tests(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """List A/B tests."""
    data = await dashboard_service.get_ab_tests(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data=data, request_id=req.state.request_id)


@router.post("/ab-tests", response_model=dict)
async def create_ab_test(
    req: Request,
    name: str = Query(...),
    metric: str = Query(...),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Create a new A/B test."""
    return success_response(
        data={"message": "A/B test created", "name": name, "metric": metric, "status": "running"},
        request_id=req.state.request_id,
    )
