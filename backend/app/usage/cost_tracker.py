from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import repository

class CostTracker:
    @staticmethod
    async def get_user_metrics(session: AsyncSession, user_id: str) -> Dict[str, Any]:
        """Fetches aggregate token and cost usage for the user."""
        return await repository.get_usage_summary(session, user_id)
