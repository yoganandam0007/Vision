from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.security.auth import CurrentUser, get_current_user
from app.memory.store import MemoryStore
from app.database import repository, models

router = APIRouter(prefix="/api/memory", tags=["memory"])

class CreateMemoryRequest(BaseModel):
    title: str
    content: str
    category: str = "general"
    tags: Optional[List[str]] = None

class UpdateMemoryRequest(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    rationale: Optional[str] = "Manual correction by user"

@router.get("")
async def list_memories(
    category: Optional[str] = None,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Lists general user memories and verified coding memories."""
    general_memories = await repository.get_user_memories(session, user.user_id, category)
    verified_fixes = await repository.get_verified_memories(session)

    return {
        "memories": [
            {
                "id": m.id,
                "title": m.title,
                "content": m.content,
                "category": m.category,
                "version": m.version,
                "created_at": m.created_at.isoformat() if m.created_at else None,
                "updated_at": m.updated_at.isoformat() if m.updated_at else None,
            }
            for m in general_memories
        ],
        "verified_coding_fixes": [
            {
                "id": vf.id,
                "bug_title": vf.bug_title,
                "root_cause": vf.root_cause,
                "patch_id": vf.patch_id,
                "verification_status": vf.verification_status,
                "version": vf.version,
                "created_at": vf.created_at.isoformat() if vf.created_at else None
            }
            for vf in verified_fixes
        ]
    }

@router.get("/search")
async def search_memory(
    q: str = Query(..., description="Query text for semantic search"),
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Semantic vector search across general memories and verified coding fixes."""
    user_matches = await MemoryStore.search_user_memories(session, user.user_id, q, limit=5)
    coding_matches = await MemoryStore.retrieve_relevant_fixes(session, q, limit=5)

    return {
        "query": q,
        "user_matches": user_matches,
        "coding_matches": coding_matches
    }

@router.post("")
async def create_memory(
    req: CreateMemoryRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Creates a new persistent general memory."""
    mem = await MemoryStore.store_user_memory(
        session=session,
        user_id=user.user_id,
        title=req.title,
        content=req.content,
        category=req.category,
        tags=req.tags
    )
    return {
        "id": mem.id,
        "title": mem.title,
        "version": mem.version,
        "category": mem.category
    }

@router.patch("/{memory_id}")
async def update_memory(
    memory_id: str,
    req: UpdateMemoryRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Edits a memory and creates an authoritative new version in history."""
    stmt = select(models.UserMemory).where(
        models.UserMemory.id == memory_id,
        models.UserMemory.user_id == user.user_id
    )
    res = await session.execute(stmt)
    mem = res.scalar_one_or_none()
    if not mem:
        raise HTTPException(status_code=404, detail="Memory not found")

    new_version = mem.version + 1
    if req.title:
        mem.title = req.title
    if req.content:
        mem.content = req.content
    mem.version = new_version

    # Add version history record
    v_rec = models.MemoryVersion(
        memory_id=mem.id,
        version_number=new_version,
        title=mem.title,
        content=mem.content,
        change_rationale=req.rationale
    )
    session.add(v_rec)
    await session.commit()

    return {"id": mem.id, "version": new_version, "status": "updated"}

@router.delete("/{memory_id}")
async def delete_memory(
    memory_id: str,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Soft-deletes or marks a memory as invalid."""
    stmt = select(models.UserMemory).where(
        models.UserMemory.id == memory_id,
        models.UserMemory.user_id == user.user_id
    )
    res = await session.execute(stmt)
    mem = res.scalar_one_or_none()
    if mem:
        mem.is_invalid = True
        await session.commit()
    return {"success": True, "message": "Memory deleted"}
