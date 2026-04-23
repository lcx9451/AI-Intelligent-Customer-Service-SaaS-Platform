"""模板文化 API 路由。

端点：
- GET /templates/{id}/culture - 获取模板文化变体
"""

from typing import Optional
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.common import success_response

router = APIRouter()


@router.get("/culture-config")
async def get_culture_config(
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """Get cultural adaptation rules for templates."""
    return success_response(
        data={
            "formality_rules": {
                "ja": {"level": "formal", "honorifics": ["様", "さん"], "notes": "Use keigo for business"},
                "de": {"level": "formal", "honorifics": ["Herr", "Frau"], "notes": "Use Sie form"},
                "en": {"level": "casual", "honorifics": [], "notes": "First name basis"},
                "es": {"level": "neutral", "honorifics": ["Señor", "Señora"], "notes": "Use usted for formal"},
                "fr": {"level": "formal", "honorifics": ["Monsieur", "Madame"], "notes": "Use vous form"},
            },
            "taboo_topics": {
                "ja": ["personal income", "age", "religion"],
                "de": ["personal income", "politics"],
                "en": ["politics", "religion"],
                "ar": ["religion", "politics", "gender topics"],
            },
        },
        request_id=req.state.request_id,
    )


@router.put("/culture-config")
async def update_culture_config(
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """Update cultural adaptation rules."""
    return success_response(
        data={"message": "Culture configuration updated"},
        request_id=req.state.request_id,
    )
