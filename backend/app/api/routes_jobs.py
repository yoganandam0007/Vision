import asyncio
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db, AsyncSessionLocal
from app.security.auth import CurrentUser, get_current_user
from app.controller.orchestrator import DebuggingOrchestrator
from app.database import repository, models

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

class CreateJobRequest(BaseModel):
    project_id: str
    title: str
    description: str
    error_traceback: Optional[str] = None
    expected_behavior: Optional[str] = None
    actual_behavior: Optional[str] = None
    affected_file: Optional[str] = None
    model_name: Optional[str] = "default"
    mock_sandbox: bool = False

ACTIVE_DEBUGGING_TASKS: Dict[str, asyncio.Task] = {}

async def _run_job_background(job_id: str, user_id: str, mock_sandbox: bool):
    async with AsyncSessionLocal() as session:
        orchestrator = DebuggingOrchestrator(session=session, user_id=user_id)
        try:
            await orchestrator.run_debugging_job(job_id, mock_sandbox=mock_sandbox)
        except Exception:
            pass
        finally:
            ACTIVE_DEBUGGING_TASKS.pop(job_id, None)

@router.get("")
async def list_jobs(
    session: AsyncSession = Depends(get_db)
):
    """Lists debugging jobs along with real calculated dashboard statistics."""
    jobs = await repository.list_jobs(session)
    stats = await repository.get_dashboard_stats(session)

    jobs_data = []
    for j in jobs:
        proj = await repository.get_project(session, j.project_id)
        jobs_data.append({
            "id": j.id,
            "project_name": proj.name if proj else "Unknown Project",
            "status": j.status,
            "current_stage": j.current_stage,
            "current_attempt": j.current_attempt,
            "max_attempts": j.max_attempts,
            "model_name": j.model_name,
            "started_at": j.started_at.isoformat() if j.started_at else None,
            "finished_at": j.finished_at.isoformat() if j.finished_at else None,
            "failure_reason": j.failure_reason
        })

    return {
        "stats": stats,
        "jobs": jobs_data
    }

@router.post("")
async def create_debugging_job(
    req: CreateJobRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Creates a new debugging job and initiates the autonomous repair pipeline."""
    proj = await repository.get_project(session, req.project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")

    # Create BugReport
    bug_report = await repository.create_bug_report(
        session=session,
        project_id=proj.id,
        title=req.title,
        description=req.description,
        error_traceback=req.error_traceback,
        expected_behavior=req.expected_behavior,
        actual_behavior=req.actual_behavior,
        affected_file=req.affected_file
    )

    # Create Job
    job = await repository.create_job(
        session=session,
        project_id=proj.id,
        bug_report_id=bug_report.id,
        model_name=req.model_name or "default",
        max_attempts=3
    )

    # Launch background debugging task
    task = asyncio.create_task(_run_job_background(job.id, user.user_id, req.mock_sandbox))
    ACTIVE_DEBUGGING_TASKS[job.id] = task

    return {
        "id": job.id,
        "status": job.status,
        "current_stage": job.current_stage,
        "current_attempt": job.current_attempt,
        "max_attempts": 3
    }

@router.get("/{job_id}")
async def get_job_details(
    job_id: str,
    session: AsyncSession = Depends(get_db)
):
    """Returns complete attempt timeline, patches, and test outcomes for a job."""
    job = await repository.get_job(session, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Fetch attempts
    stmt = select(models.Attempt).where(models.Attempt.job_id == job_id).order_by(models.Attempt.attempt_number)
    att_res = await session.execute(stmt)
    attempts = list(att_res.scalars().all())

    attempts_data = []
    for a in attempts:
        patch_info = None
        if a.patch_id:
            p_stmt = select(models.Patch).where(models.Patch.id == a.patch_id)
            p_res = await session.execute(p_stmt)
            p = p_res.scalar_one_or_none()
            if p:
                patch_info = {
                    "id": p.id,
                    "diff": p.diff_content,
                    "content_hash": p.content_hash,
                    "validation_status": p.validation_status,
                    "is_applied": p.is_applied,
                    "is_approved": p.is_approved
                }

        test_info = None
        if a.test_run_id:
            t_stmt = select(models.TestRun).where(models.TestRun.id == a.test_run_id)
            t_res = await session.execute(t_stmt)
            t = t_res.scalar_one_or_none()
            if t:
                test_info = {
                    "id": t.id,
                    "passed": t.passed,
                    "exit_code": t.exit_code,
                    "stdout": t.stdout,
                    "stderr": t.stderr,
                    "duration_ms": t.duration_ms,
                    "infra_error": t.infra_error
                }

        attempts_data.append({
            "id": a.id,
            "attempt_number": a.attempt_number,
            "status": a.status,
            "analysis_summary": a.analysis_summary,
            "patch": patch_info,
            "test_run": test_info
        })

    return {
        "id": job.id,
        "status": job.status,
        "current_stage": job.current_stage,
        "current_attempt": job.current_attempt,
        "max_attempts": job.max_attempts,
        "model_name": job.model_name,
        "failure_reason": job.failure_reason,
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "finished_at": job.finished_at.isoformat() if job.finished_at else None,
        "attempts": attempts_data
    }

@router.get("/{job_id}/report")
async def get_job_report(
    job_id: str,
    format: str = "markdown",
    session: AsyncSession = Depends(get_db)
):
    """Generates an audit report in JSON or Markdown format."""
    job = await repository.get_job(session, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    proj = await repository.get_project(session, job.project_id)
    b_stmt = select(models.BugReport).where(models.BugReport.id == job.bug_report_id)
    b_res = await session.execute(b_stmt)
    bug = b_res.scalar_one_or_none()

    if format == "json":
        return {
            "job_id": job.id,
            "project_name": proj.name if proj else "N/A",
            "bug_title": bug.title if bug else "N/A",
            "final_status": job.status,
            "attempts_used": job.current_attempt,
            "failure_reason": job.failure_reason,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "finished_at": job.finished_at.isoformat() if job.finished_at else None,
        }

    # Generate Markdown Report
    md = [
        f"# VISION Debugging Audit Report — Job `{job.id}`",
        f"**Project**: {proj.name if proj else 'N/A'}",
        f"**Bug Title**: {bug.title if bug else 'N/A'}",
        f"**Final Status**: `{job.status}`",
        f"**Attempts Used**: {job.current_attempt} / {job.max_attempts}",
        f"**Model**: {job.model_name}",
        f"**Timestamp**: {job.started_at.isoformat() if job.started_at else 'N/A'}\n",
        "## Summary",
        bug.description if bug else "No description provided.",
        "\n## Execution Timeline",
    ]

    stmt = select(models.Attempt).where(models.Attempt.job_id == job_id).order_by(models.Attempt.attempt_number)
    att_res = await session.execute(stmt)
    for a in att_res.scalars().all():
        md.append(f"### Attempt {a.attempt_number} — Status: {a.status}")
        if a.analysis_summary:
            md.append(f"**Diagnosis**: {a.analysis_summary}")
        if a.patch_id:
            p_stmt = select(models.Patch).where(models.Patch.id == a.patch_id)
            p_res = await session.execute(p_stmt)
            p = p_res.scalar_one_or_none()
            if p:
                md.append(f"**Patch Validation**: `{p.validation_status}` (Hash: `{p.content_hash[:12]}`)")
                md.append(f"```diff\n{p.diff_content}\n```")
        if a.test_run_id:
            t_stmt = select(models.TestRun).where(models.TestRun.id == a.test_run_id)
            t_res = await session.execute(t_stmt)
            t = t_res.scalar_one_or_none()
            if t:
                md.append(f"**Tests**: Passed={t.passed}, Exit Code={t.exit_code}")
                if t.stderr:
                    md.append(f"```text\n{t.stderr[:500]}\n```")

    if job.status == "PASSED":
        md.append("\n## Outcome\nFix verified in isolated Docker sandbox and saved to persistent memory.")
    else:
        md.append(f"\n## Outcome\n{job.failure_reason or 'Issue could not be resolved automatically within attempt limits.'}")

    return {"report_markdown": "\n".join(md)}

@router.post("/{job_id}/cancel")
async def cancel_job(
    job_id: str,
    session: AsyncSession = Depends(get_db)
):
    """Cancels a running debugging job."""
    task = ACTIVE_DEBUGGING_TASKS.get(job_id)
    if task and not task.done():
        task.cancel()

    job = await repository.get_job(session, job_id)
    if job:
        job.status = "CANCELLED"
        job.current_stage = "CANCELLED"
        await session.commit()

    return {"success": True, "message": "Job cancelled"}
