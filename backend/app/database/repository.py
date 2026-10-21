import json
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from sqlalchemy import select, update, delete, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import models

async def get_or_create_user(session: AsyncSession, user_id: str, name: str = "Developer", email: str = "developer@vision.local") -> models.User:
    stmt = select(models.User).where(models.User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        user = models.User(id=user_id, name=name, email=email)
        session.add(user)
        # Also ensure user_settings exists
        settings_entry = models.UserSettings(user_id=user_id)
        session.add(settings_entry)
        await session.commit()
        await session.refresh(user)
    return user

# Provider Connections
async def get_provider_connections(session: AsyncSession, user_id: str) -> List[models.ProviderConnection]:
    stmt = select(models.ProviderConnection).where(models.ProviderConnection.user_id == user_id)
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_provider_connection(session: AsyncSession, user_id: str, provider: str) -> Optional[models.ProviderConnection]:
    stmt = select(models.ProviderConnection).where(
        models.ProviderConnection.user_id == user_id,
        models.ProviderConnection.provider == provider
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def save_provider_connection(
    session: AsyncSession,
    user_id: str,
    provider: str,
    encrypted_key: Optional[str] = None,
    base_url: Optional[str] = None,
    selected_models: Optional[List[str]] = None,
    status: str = "connected",
    error_message: Optional[str] = None
) -> models.ProviderConnection:
    conn = await get_provider_connection(session, user_id, provider)
    if not conn:
        conn = models.ProviderConnection(
            user_id=user_id,
            provider=provider,
            encrypted_api_key=encrypted_key,
            base_url=base_url,
            selected_models_json=json.dumps(selected_models or []),
            status=status,
            error_message=error_message,
            last_tested_at=datetime.now(timezone.utc)
        )
        session.add(conn)
    else:
        if encrypted_key is not None:
            conn.encrypted_api_key = encrypted_key
        if base_url is not None:
            conn.base_url = base_url
        if selected_models is not None:
            conn.selected_models_json = json.dumps(selected_models)
        conn.status = status
        conn.error_message = error_message
        conn.last_tested_at = datetime.now(timezone.utc)
    
    await session.commit()
    await session.refresh(conn)
    return conn

# Workflow Runs
async def create_workflow_run(
    session: AsyncSession,
    user_id: str,
    prompt: str,
    task_type: str = "general",
    template_id: Optional[str] = None
) -> models.WorkflowRun:
    run = models.WorkflowRun(
        user_id=user_id,
        prompt=prompt,
        task_type=task_type,
        template_id=template_id,
        status="running"
    )
    session.add(run)
    await session.commit()
    await session.refresh(run)
    return run

async def get_workflow_run(session: AsyncSession, run_id: str) -> Optional[models.WorkflowRun]:
    stmt = select(models.WorkflowRun).where(models.WorkflowRun.id == run_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def list_workflow_runs(session: AsyncSession, user_id: str, limit: int = 50) -> List[models.WorkflowRun]:
    stmt = select(models.WorkflowRun).where(models.WorkflowRun.user_id == user_id).order_by(desc(models.WorkflowRun.started_at)).limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def create_agent_run(
    session: AsyncSession,
    workflow_run_id: str,
    node_id: str,
    agent_name: str,
    provider: str,
    model: str,
    role: str
) -> models.AgentRun:
    agent_run = models.AgentRun(
        workflow_run_id=workflow_run_id,
        node_id=node_id,
        agent_name=agent_name,
        provider=provider,
        model=model,
        role=role,
        status="waiting"
    )
    session.add(agent_run)
    await session.commit()
    await session.refresh(agent_run)
    return agent_run

async def get_agent_runs_for_workflow(session: AsyncSession, workflow_run_id: str) -> List[models.AgentRun]:
    stmt = select(models.AgentRun).where(models.AgentRun.workflow_run_id == workflow_run_id)
    result = await session.execute(stmt)
    return list(result.scalars().all())

# Usage Tracking
async def record_usage(
    session: AsyncSession,
    user_id: str,
    provider: str,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    estimated_cost: float,
    task_type: str = "general"
) -> models.UsageRecord:
    rec = models.UsageRecord(
        user_id=user_id,
        provider=provider,
        model=model,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        estimated_cost=estimated_cost,
        task_type=task_type
    )
    session.add(rec)
    await session.commit()
    return rec

async def get_usage_summary(session: AsyncSession, user_id: str) -> Dict[str, Any]:
    stmt = select(
        func.sum(models.UsageRecord.prompt_tokens).label("total_prompt"),
        func.sum(models.UsageRecord.completion_tokens).label("total_completion"),
        func.sum(models.UsageRecord.estimated_cost).label("total_cost"),
        func.count(models.UsageRecord.id).label("total_requests")
    ).where(models.UsageRecord.user_id == user_id)
    
    result = await session.execute(stmt)
    row = result.one()
    return {
        "total_prompt_tokens": row.total_prompt or 0,
        "total_completion_tokens": row.total_completion or 0,
        "total_tokens": (row.total_prompt or 0) + (row.total_completion or 0),
        "total_estimated_cost_usd": round(row.total_cost or 0.0, 4),
        "total_requests": row.total_requests or 0
    }

# General Memories
async def create_user_memory(
    session: AsyncSession,
    user_id: str,
    title: str,
    content: str,
    category: str = "general",
    tags: Optional[List[str]] = None,
    chroma_id: Optional[str] = None
) -> models.UserMemory:
    mem = models.UserMemory(
        user_id=user_id,
        title=title,
        content=content,
        category=category,
        tags_json=json.dumps(tags or []),
        chroma_id=chroma_id,
        version=1
    )
    session.add(mem)
    await session.commit()
    await session.refresh(mem)
    
    # Create initial version 1 entry
    v1 = models.MemoryVersion(
        memory_id=mem.id,
        version_number=1,
        title=title,
        content=content,
        change_rationale="Initial creation"
    )
    session.add(v1)
    await session.commit()
    await session.refresh(mem)
    return mem

async def get_user_memories(session: AsyncSession, user_id: str, category: Optional[str] = None) -> List[models.UserMemory]:
    stmt = select(models.UserMemory).where(
        models.UserMemory.user_id == user_id,
        models.UserMemory.is_invalid == False
    )
    if category:
        stmt = stmt.where(models.UserMemory.category == category)
    stmt = stmt.order_by(desc(models.UserMemory.updated_at))
    result = await session.execute(stmt)
    return list(result.scalars().all())

# Preserved Autonomous Coding & Debugging CRUD
async def create_project(session: AsyncSession, user_id: str, name: str, source_type: str, storage_path: str, file_count: int) -> models.Project:
    proj = models.Project(
        user_id=user_id,
        name=name,
        source_type=source_type,
        storage_path=storage_path,
        file_count=file_count
    )
    session.add(proj)
    await session.commit()
    await session.refresh(proj)
    return proj

async def get_project(session: AsyncSession, project_id: str) -> Optional[models.Project]:
    stmt = select(models.Project).where(models.Project.id == project_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def list_projects(session: AsyncSession, user_id: str) -> List[models.Project]:
    stmt = select(models.Project).where(models.Project.user_id == user_id).order_by(desc(models.Project.created_at))
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def create_bug_report(
    session: AsyncSession,
    project_id: str,
    title: str,
    description: str,
    error_traceback: Optional[str] = None,
    expected_behavior: Optional[str] = None,
    actual_behavior: Optional[str] = None,
    affected_file: Optional[str] = None
) -> models.BugReport:
    br = models.BugReport(
        project_id=project_id,
        title=title,
        description=description,
        error_traceback=error_traceback,
        expected_behavior=expected_behavior,
        actual_behavior=actual_behavior,
        affected_file=affected_file
    )
    session.add(br)
    await session.commit()
    await session.refresh(br)
    return br

async def create_job(
    session: AsyncSession,
    project_id: str,
    bug_report_id: str,
    model_name: str = "default",
    max_attempts: int = 3
) -> models.Job:
    job = models.Job(
        project_id=project_id,
        bug_report_id=bug_report_id,
        model_name=model_name,
        max_attempts=max_attempts,
        status="RECEIVED",
        current_stage="RECEIVED",
        current_attempt=0
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    return job

async def get_job(session: AsyncSession, job_id: str) -> Optional[models.Job]:
    stmt = select(models.Job).where(models.Job.id == job_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def list_jobs(session: AsyncSession, limit: int = 50) -> List[models.Job]:
    stmt = select(models.Job).order_by(desc(models.Job.started_at)).limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def create_attempt(session: AsyncSession, job_id: str, attempt_number: int) -> models.Attempt:
    att = models.Attempt(
        job_id=job_id,
        attempt_number=attempt_number,
        status="IN_PROGRESS"
    )
    session.add(att)
    await session.commit()
    await session.refresh(att)
    return att

async def create_patch(
    session: AsyncSession,
    job_id: str,
    attempt_id: str,
    diff_content: str,
    content_hash: str,
    changed_files: List[str],
    validation_status: str = "VALIDATED"
) -> models.Patch:
    patch = models.Patch(
        job_id=job_id,
        attempt_id=attempt_id,
        diff_content=diff_content,
        content_hash=content_hash,
        changed_files_json=json.dumps(changed_files),
        validation_status=validation_status
    )
    session.add(patch)
    await session.commit()
    await session.refresh(patch)
    return patch

async def create_test_run(
    session: AsyncSession,
    job_id: str,
    attempt_id: str,
    exit_code: int,
    stdout: str,
    stderr: str,
    passed: bool,
    collected_count: int,
    failed_count: int,
    duration_ms: int,
    infra_error: bool = False
) -> models.TestRun:
    tr = models.TestRun(
        job_id=job_id,
        attempt_id=attempt_id,
        exit_code=exit_code,
        stdout=stdout,
        stderr=stderr,
        passed=passed,
        collected_count=collected_count,
        failed_count=failed_count,
        duration_ms=duration_ms,
        infra_error=infra_error
    )
    session.add(tr)
    await session.commit()
    await session.refresh(tr)
    return tr

async def create_verified_memory(
    session: AsyncSession,
    project_id: str,
    bug_title: str,
    root_cause: str,
    patch_id: str,
    verification_status: str = "VERIFIED",
    chroma_id: Optional[str] = None
) -> models.VerifiedMemory:
    vm = models.VerifiedMemory(
        project_id=project_id,
        bug_title=bug_title,
        root_cause=root_cause,
        patch_id=patch_id,
        verification_status=verification_status,
        chroma_id=chroma_id
    )
    session.add(vm)
    await session.commit()
    await session.refresh(vm)
    return vm

async def get_verified_memories(session: AsyncSession) -> List[models.VerifiedMemory]:
    stmt = select(models.VerifiedMemory).where(models.VerifiedMemory.is_invalid == False).order_by(desc(models.VerifiedMemory.created_at))
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_dashboard_stats(session: AsyncSession) -> Dict[str, Any]:
    total_jobs = await session.scalar(select(func.count(models.Job.id))) or 0
    verified_fixes = await session.scalar(select(func.count(models.VerifiedMemory.id)).where(models.VerifiedMemory.verification_status == "VERIFIED")) or 0
    unresolved_jobs = await session.scalar(select(func.count(models.Job.id)).where(models.Job.status == "UNRESOLVED")) or 0
    completed_jobs = await session.scalar(select(func.count(models.Job.id)).where(models.Job.status.in_(["PASSED", "COMPLETED"]))) or 0
    
    avg_attempts = await session.scalar(select(func.avg(models.Job.current_attempt)).where(models.Job.current_attempt > 0)) or 1.0
    pass_rate = round((completed_jobs / total_jobs * 100), 1) if total_jobs > 0 else 0.0
    
    return {
        "total_jobs": total_jobs,
        "verified_fixes": verified_fixes,
        "unresolved_issues": unresolved_jobs,
        "average_patch_attempts": round(float(avg_attempts), 2),
        "actual_test_pass_rate": pass_rate
    }
