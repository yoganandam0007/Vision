from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.connection import get_db
from app.security.auth import CurrentUser, get_current_user
from app.usage.cost_tracker import CostTracker

router = APIRouter(prefix="/api/usage", tags=["usage"])

@router.get("")
async def get_usage_metrics(
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Returns token usage, request counts, and estimated API costs for the current user."""
    summary = await CostTracker.get_user_metrics(session, user.user_id)
    return summary
