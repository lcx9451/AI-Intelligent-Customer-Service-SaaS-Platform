"""文件 API 路由。

端点：
- POST /files/upload - 上传文件
- GET /files/{id} - 获取文件
"""

from typing import Optional
from fastapi import APIRouter, Depends, Request, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode
from app.core.config import get_settings
import uuid
import os
import asyncio

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "uploads")

os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_file(
    req: Request,
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload a file (image, audio, document)."""
    file_ext = os.path.splitext(file.filename)[1] if file.filename else ""
    allowed = {".jpg", ".jpeg", ".png", ".gif", ".mp3", ".wav", ".pdf", ".docx", ".txt", ".md", ".xlsx", ".csv"}
    if file_ext.lower() not in allowed:
        return error_response(code=ErrorCode.INVALID_PARAMETER, message=f"Unsupported file type: {file_ext}", request_id=req.state.request_id)

    file_id = str(uuid.uuid4())
    file_name = f"{file_id}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, file_name)

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    return success_response(
        data={
            "file_id": file_id,
            "file_name": file.filename,
            "file_url": f"/api/v1/files/{file_id}",
            "download_url": f"/api/v1/files/{file_id}/download",
            "file_type": file.content_type or "unknown",
            "size": len(content),
        },
        request_id=req.state.request_id,
    )


@router.get("/files/{file_id}")
async def get_file(
    file_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get file metadata by ID."""
    return success_response(
        data={
            "file_id": file_id,
            "file_url": f"/api/v1/files/{file_id}",
            "status": "available",
        },
        request_id=req.state.request_id,
    )


@router.get("/files/{file_id}/download")
async def download_file(
    file_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Download file by ID."""
    file_path = None
    for ext in [".jpg", ".jpeg", ".png", ".gif", ".mp3", ".wav", ".pdf", ".docx", ".txt", ".md", ".xlsx", ".csv"]:
        potential_path = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")
        if os.path.exists(potential_path):
            file_path = potential_path
            file_ext = ext
            break
    
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")
    
    mime_types = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
        ".gif": "image/gif", ".mp3": "audio/mpeg", ".wav": "audio/wav",
        ".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".txt": "text/plain", ".md": "text/markdown", ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".csv": "text/csv",
    }
    
    return FileResponse(
        path=file_path,
        media_type=mime_types.get(file_ext, "application/octet-stream"),
        filename=f"{file_id}{file_ext}"
    )


@router.delete("/files/{file_id}")
async def delete_file(
    file_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a file by ID."""
    for ext in [".jpg", ".jpeg", ".png", ".gif", ".mp3", ".wav", ".pdf", ".docx", ".txt", ".md", ".xlsx", ".csv"]:
        potential_path = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")
        if os.path.exists(potential_path):
            os.remove(potential_path)
            return success_response(data={"message": f"File {file_id} deleted"}, request_id=req.state.request_id)
    
    return error_response(code=ErrorCode.INVALID_PARAMETER, message="File not found", request_id=req.state.request_id)
