"""仪表盘 Schema 定义。

定义：
- DashboardOverview：仪表盘总览响应
"""

from typing import Optional
from pydantic import BaseModel, Field


class MetricsRequest(BaseModel):
    time_range: str = Field(default="today", description="today/week/month/custom")
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class CoreMetricsResponse(BaseModel):
    total_sessions: int
    ai_reply_rate: float
    customer_satisfaction: float
    avg_response_time_seconds: float
    total_tickets: int
    sla_compliance_rate: float
    sentiment_alert_count: int


class TrendPoint(BaseModel):
    timestamp: str
    value: float


class TrendDataResponse(BaseModel):
    metric: str
    data_points: list[TrendPoint]


class ReportRequest(BaseModel):
    report_type: str = Field(..., description="pdf/excel")
    time_range: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class ReportResponse(BaseModel):
    id: str
    report_type: str
    status: str
    file_url: Optional[str] = None
    created_at: str
