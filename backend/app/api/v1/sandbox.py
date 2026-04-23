"""API 沙箱路由。

端点：
- POST /api/sandbox - 测试 API 调用
"""

import time
from typing import Optional
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode
from pydantic import BaseModel, Field

router = APIRouter()

from app.core.logging import get_logger
logger = get_logger()


class SandboxTestRequest(BaseModel):
    endpoint: str = Field(..., description="API endpoint to test (e.g., /api/v1/customers)")
    method: str = Field(default="GET", description="HTTP method: GET/POST/PUT/DELETE")
    headers: dict = Field(default_factory=dict, description="Request headers")
    body: Optional[dict] = Field(default=None, description="Request body for POST/PUT")
    params: Optional[dict] = Field(default=None, description="Query parameters")


class SandboxTestResponse(BaseModel):
    status_code: int
    response_body: dict
    response_time_ms: float
    success: bool


@router.post("/sandbox/test", response_model=dict)
async def test_api_sandbox(
    req: SandboxTestRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Test API endpoint in sandbox environment."""
    allowed_endpoints = {
        "/api/v1/customers": {"GET": ["id"], "POST": []},
        "/api/v1/sessions": {"GET": [], "POST": ["title", "channel"]},
        "/api/v1/tickets": {"GET": ["id"], "POST": ["title", "description"]},
        "/api/v1/translate": {"POST": ["text", "source_lang", "target_lang"]},
        "/api/v1/ai/intent": {"POST": ["message"]},
    }

    endpoint = req.endpoint
    method = req.method.upper()

    if endpoint not in allowed_endpoints:
        return error_response(
            code=ErrorCode.INVALID_PARAMETER,
            message=f"Endpoint {endpoint} not available in sandbox",
            request_id=request.state.request_id,
        )

    if method not in allowed_endpoints[endpoint]:
        return error_response(
            code=ErrorCode.INVALID_PARAMETER,
            message=f"Method {method} not allowed for {endpoint} in sandbox",
            request_id=request.state.request_id,
        )

    start_time = time.time()

    try:
        result = await _execute_sandbox_call(endpoint, method, req.body or {}, req.params or {}, req.headers)
        response_time = (time.time() - start_time) * 1000

        return success_response(
            data={
                "status_code": result.get("status_code", 200),
                "response_body": result.get("data", {}),
                "response_time_ms": round(response_time, 2),
                "success": result.get("success", True),
                "endpoint": endpoint,
                "method": method,
            },
            request_id=request.state.request_id,
        )
    except Exception as exc:
        response_time = (time.time() - start_time) * 1000
        logger.error("Sandbox test failed: %s", exc)
        return error_response(
            code=ErrorCode.INTERNAL_ERROR,
            message=f"Sandbox test failed: {str(exc)}",
            request_id=request.state.request_id,
        )


async def _execute_sandbox_call(
    endpoint: str,
    method: str,
    body: dict,
    params: dict,
    headers: dict,
) -> dict:
    """Execute the sandbox API call with safety constraints."""
    from httpx import AsyncClient
    import json

    base_url = "http://127.0.0.1:8000"
    url = f"{base_url}{endpoint}"

    if params:
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        url = f"{url}?{query_string}"

    timeout = 10

    async with AsyncClient(timeout=timeout) as client:
        if method == "GET":
            response = await client.get(url, headers=headers)
        elif method == "POST":
            response = await client.post(url, json=body, headers=headers)
        elif method == "PUT":
            response = await client.put(url, json=body, headers=headers)
        elif method == "DELETE":
            response = await client.delete(url, headers=headers)
        else:
            response = await client.get(url, headers=headers)

        try:
            data = response.json()
        except:
            data = {"raw_response": response.text}

        return {
            "status_code": response.status_code,
            "data": data,
            "success": 200 <= response.status_code < 300,
        }


@router.get("/sandbox/endpoints", response_model=dict)
async def list_sandbox_endpoints(
    request: Request,
    user: CurrentUser = Depends(get_current_user),
):
    """List all available endpoints for sandbox testing."""
    available_endpoints = {
        "/api/v1/customers": {
            "methods": ["GET"],
            "description": "Customer management",
            "required_params": [],
        },
        "/api/v1/sessions": {
            "methods": ["GET", "POST"],
            "description": "Session management",
            "required_params": {"POST": ["title", "channel"]},
        },
        "/api/v1/tickets": {
            "methods": ["GET", "POST"],
            "description": "Ticket management",
            "required_params": {"POST": ["title", "description"]},
        },
        "/api/v1/translate": {
            "methods": ["POST"],
            "description": "Translation service",
            "required_params": {"POST": ["text", "source_lang", "target_lang"]},
        },
        "/api/v1/ai/intent": {
            "methods": ["POST"],
            "description": "Intent recognition",
            "required_params": {"POST": ["message"]},
        },
        "/api/v1/ai/sentiment": {
            "methods": ["POST"],
            "description": "Sentiment analysis",
            "required_params": {"POST": ["message"]},
        },
        "/api/v1/ai/vision": {
            "methods": ["POST"],
            "description": "Vision analysis",
            "required_params": {"POST": ["image_url"]},
        },
        "/api/v1/ai/ocr": {
            "methods": ["POST"],
            "description": "OCR text extraction",
            "required_params": {"POST": ["image_url"]},
        },
        "/api/v1/ai/document": {
            "methods": ["POST"],
            "description": "Document parsing",
            "required_params": {"POST": ["file_url"]},
        },
    }

    return success_response(
        data={"endpoints": available_endpoints},
        request_id=request.state.request_id,
    )