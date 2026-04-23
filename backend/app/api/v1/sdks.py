"""SDK API 路由。

端点：
- GET /sdks/config - 获取 SDK 配置
"""

from fastapi import APIRouter, Request
from app.schemas.common import success_response

router = APIRouter()


@router.get("/sdks")
async def list_sdks(req: Request):
    """List available SDKs for download."""
    sdks = [
        {"id": "sdk-js", "name": "JavaScript SDK", "version": "1.2.0", "url": "/sdks/download/js", "size": "45 KB"},
        {"id": "sdk-python", "name": "Python SDK", "version": "1.1.5", "url": "/sdks/download/python", "size": "38 KB"},
        {"id": "sdk-java", "name": "Java SDK", "version": "1.0.3", "url": "/sdks/download/java", "size": "120 KB"},
        {"id": "sdk-go", "name": "Go SDK", "version": "1.0.1", "url": "/sdks/download/go", "size": "52 KB"},
    ]
    return success_response(data={"sdks": sdks}, request_id=req.state.request_id)


@router.get("/sdks/download/{language}")
async def download_sdk(language: str, req: Request):
    """Download SDK for a specific language."""
    return success_response(
        data={"message": f"SDK download started for {language}", "download_url": f"/sdks/files/{language}.zip"},
        request_id=req.state.request_id,
    )
