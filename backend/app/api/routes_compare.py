from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.connection import get_db
from app.security.auth import CurrentUser, get_current_user
from app.comparison.compare_service import CompareService, ModelTarget

router = APIRouter(prefix="/api/compare", tags=["compare"])

class CompareRequest(BaseModel):
    prompt: str
    models: List[ModelTarget]
    system_prompt: Optional[str] = None

@router.post("")
async def run_comparison(
    req: CompareRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Submits a single prompt to multiple models concurrently for side-by-side evaluation."""
    if not req.prompt or not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    if len(req.models) < 1 or len(req.models) > 4:
        raise HTTPException(status_code=400, detail="Please select between 1 and 4 models to compare")

    result = await CompareService.run_comparison(
        session=session,
        user_id=user.user_id,
        prompt=req.prompt,
        targets=req.models,
        system_prompt=req.system_prompt
    )

    return result.model_dump()
