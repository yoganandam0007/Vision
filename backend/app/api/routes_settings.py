from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.security.auth import CurrentUser, get_current_user
from app.database import models

router = APIRouter(prefix="/api/settings", tags=["settings"])

class UpdateSettingsRequest(BaseModel):
    theme: Optional[str] = None
    default_provider: Optional[str] = None
    default_model: Optional[str] = None
    max_parallel_agents: Optional[int] = None
    spending_limit_usd: Optional[float] = None

@router.get("")
async def get_settings(
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Returns application and user settings."""
    stmt = select(models.UserSettings).where(models.UserSettings.user_id == user.user_id)
    res = await session.execute(stmt)
    us = res.scalar_one_or_none()
    if not us:
        us = models.UserSettings(user_id=user.user_id)
        session.add(us)
        await session.commit()

    return {
        "user_id": user.user_id,
        "theme": us.theme,
        "default_provider": us.default_provider,
        "default_model": us.default_model,
        "max_parallel_agents": us.max_parallel_agents,
        "spending_limit_usd": us.spending_limit_usd
    }

@router.patch("")
async def update_settings(
    req: UpdateSettingsRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Updates user preferences and resource limits."""
    stmt = select(models.UserSettings).where(models.UserSettings.user_id == user.user_id)
    res = await session.execute(stmt)
    us = res.scalar_one_or_none()
    if not us:
        us = models.UserSettings(user_id=user.user_id)
        session.add(us)

    if req.theme:
        us.theme = req.theme
    if req.default_provider:
        us.default_provider = req.default_provider
    if req.default_model:
        us.default_model = req.default_model
    if req.max_parallel_agents:
        us.max_parallel_agents = req.max_parallel_agents
    if req.spending_limit_usd is not None:
        us.spending_limit_usd = req.spending_limit_usd

    await session.commit()
    return {"success": True, "message": "Settings updated"}
