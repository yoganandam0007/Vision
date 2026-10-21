from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pathlib import Path
from app.database.connection import get_db
from app.patching.snapshot import SnapshotManager
from app.database import repository, models

router = APIRouter(prefix="/api/patches", tags=["patches"])

@router.get("/{patch_id}")
async def get_patch(
    patch_id: str,
    session: AsyncSession = Depends(get_db)
):
    """Returns patch diff, validation status, and content hash."""
    stmt = select(models.Patch).where(models.Patch.id == patch_id)
    res = await session.execute(stmt)
    patch = res.scalar_one_or_none()
    if not patch:
        raise HTTPException(status_code=404, detail="Patch not found")

    return {
        "id": patch.id,
        "job_id": patch.job_id,
        "diff_content": patch.diff_content,
        "content_hash": patch.content_hash,
        "validation_status": patch.validation_status,
        "is_applied": patch.is_applied,
        "is_approved": patch.is_approved,
        "is_rolled_back": patch.is_rolled_back,
        "created_at": patch.created_at.isoformat() if patch.created_at else None
    }

@router.post("/{patch_id}/approve")
async def approve_patch(
    patch_id: str,
    session: AsyncSession = Depends(get_db)
):
    """Marks a validated patch as approved by the human developer."""
    stmt = select(models.Patch).where(models.Patch.id == patch_id)
    res = await session.execute(stmt)
    patch = res.scalar_one_or_none()
    if not patch:
        raise HTTPException(status_code=404, detail="Patch not found")

    patch.is_approved = True
    await session.commit()
    return {"success": True, "message": "Patch approved"}

@router.post("/{patch_id}/reject")
async def reject_patch(
    patch_id: str,
    session: AsyncSession = Depends(get_db)
):
    """Marks a patch as rejected and triggers rollback in the workspace."""
    stmt = select(models.Patch).where(models.Patch.id == patch_id)
    res = await session.execute(stmt)
    patch = res.scalar_one_or_none()
    if not patch:
        raise HTTPException(status_code=404, detail="Patch not found")

    patch.is_approved = False
    patch.validation_status = "REJECTED"
    
    # Rollback workspace if job and project exist
    job = await repository.get_job(session, patch.job_id)
    if job:
        proj = await repository.get_project(session, job.project_id)
        if proj:
            initial_snap = f"job_{job.id}_initial"
            SnapshotManager.rollback_snapshot(Path(proj.storage_path), initial_snap)
            patch.is_rolled_back = True

    await session.commit()
    return {"success": True, "message": "Patch rejected and rolled back"}

@router.post("/{patch_id}/rollback")
async def rollback_patch(
    patch_id: str,
    session: AsyncSession = Depends(get_db)
):
    """Rolls back the workspace snapshot associated with this patch."""
    stmt = select(models.Patch).where(models.Patch.id == patch_id)
    res = await session.execute(stmt)
    patch = res.scalar_one_or_none()
    if not patch:
        raise HTTPException(status_code=404, detail="Patch not found")

    job = await repository.get_job(session, patch.job_id)
    if job:
        proj = await repository.get_project(session, job.project_id)
        if proj:
            initial_snap = f"job_{job.id}_initial"
            SnapshotManager.rollback_snapshot(Path(proj.storage_path), initial_snap)
            patch.is_rolled_back = True
            await session.commit()

    return {"success": True, "message": "Workspace successfully rolled back"}

@router.get("/{patch_id}/export")
async def export_patch(
    patch_id: str,
    session: AsyncSession = Depends(get_db)
):
    """Exports raw unified diff as a downloadable .patch file."""
    stmt = select(models.Patch).where(models.Patch.id == patch_id)
    res = await session.execute(stmt)
    patch = res.scalar_one_or_none()
    if not patch:
        raise HTTPException(status_code=404, detail="Patch not found")

    return Response(
        content=patch.diff_content,
        media_type="text/x-diff",
        headers={"Content-Disposition": f"attachment; filename=vision_patch_{patch.id[:8]}.patch"}
    )
