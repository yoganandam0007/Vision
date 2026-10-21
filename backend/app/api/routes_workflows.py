import asyncio
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.connection import get_db, AsyncSessionLocal
from app.security.auth import CurrentUser, get_current_user
from app.workflows.models import WorkflowDefinition
from app.workflows.templates import get_all_templates, get_collaborative_team_template
from app.workflows.engine import WorkflowEngine
from app.database import repository, models

router = APIRouter(prefix="/api/workflows", tags=["workflows"])

class RunWorkflowRequest(BaseModel):
    prompt: str
    task_type: str = "general"
    workflow: Optional[WorkflowDefinition] = None
    template_id: Optional[str] = None

# In-memory registry of active workflow tasks for safe cancellation
ACTIVE_WORKFLOW_TASKS: Dict[str, asyncio.Task] = {}

async def _background_execute(run_id: str, user_id: str, workflow_def: WorkflowDefinition):
    async with AsyncSessionLocal() as session:
        run = await repository.get_workflow_run(session, run_id)
        if not run:
            return
        engine = WorkflowEngine(session=session, user_id=user_id)
        try:
            await engine.execute_workflow(run, workflow_def)
        except asyncio.CancelledError:
            run.status = "cancelled"
            await session.commit()
        except Exception as e:
            run.status = "failed"
            run.error_message = str(e)
            await session.commit()
        finally:
            ACTIVE_WORKFLOW_TASKS.pop(run_id, None)

@router.get("/templates")
async def list_templates():
    """Returns available multi-AI workflow templates including the Collaborative AI Team."""
    templates = get_all_templates()
    return {"templates": [t.model_dump() for t in templates]}

@router.post("/run")
async def start_workflow_run(
    req: RunWorkflowRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Starts an asynchronous multi-AI workflow run."""
    if not req.prompt or not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    workflow_def = req.workflow
    if not workflow_def:
        # Fallback to Collaborative AI Team template
        workflow_def = get_collaborative_team_template()

    run = await repository.create_workflow_run(
        session=session,
        user_id=user.user_id,
        prompt=req.prompt,
        task_type=req.task_type,
        template_id=req.template_id or workflow_def.id
    )

    # Launch background task
    task = asyncio.create_task(_background_execute(run.id, user.user_id, workflow_def))
    ACTIVE_WORKFLOW_TASKS[run.id] = task

    return {
        "run_id": run.id,
        "status": "running",
        "task_type": run.task_type,
        "nodes_count": len(workflow_def.nodes)
    }

@router.get("/runs")
async def list_runs(
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Lists recent workflow executions for the current user."""
    runs = await repository.list_workflow_runs(session, user.user_id)
    return {
        "runs": [
            {
                "id": r.id,
                "task_type": r.task_type,
                "prompt": r.prompt[:100],
                "status": r.status,
                "started_at": r.started_at.isoformat() if r.started_at else None,
                "finished_at": r.finished_at.isoformat() if r.finished_at else None,
                "total_tokens": r.total_prompt_tokens + r.total_completion_tokens,
                "estimated_cost_usd": r.estimated_cost
            }
            for r in runs
        ]
    }

@router.get("/runs/{run_id}")
async def get_run_details(
    run_id: str,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Fetches full execution state, timeline, and agent outputs for a workflow run."""
    run = await repository.get_workflow_run(session, run_id)
    if not run or run.user_id != user.user_id:
        raise HTTPException(status_code=404, detail="Workflow run not found")

    agent_runs = await repository.get_agent_runs_for_workflow(session, run.id)

    return {
        "id": run.id,
        "task_type": run.task_type,
        "prompt": run.prompt,
        "status": run.status,
        "final_result": run.final_result,
        "started_at": run.started_at.isoformat() if run.started_at else None,
        "finished_at": run.finished_at.isoformat() if run.finished_at else None,
        "total_prompt_tokens": run.total_prompt_tokens,
        "total_completion_tokens": run.total_completion_tokens,
        "estimated_cost_usd": run.estimated_cost,
        "error_message": run.error_message,
        "agents": [
            {
                "id": a.id,
                "node_id": a.node_id,
                "name": a.agent_name,
                "provider": a.provider,
                "model": a.model,
                "role": a.role,
                "status": a.status,
                "duration_ms": a.duration_ms,
                "output": a.output_content,
                "prompt_tokens": a.prompt_tokens,
                "completion_tokens": a.completion_tokens,
                "error_message": a.error_message
            }
            for a in agent_runs
        ]
    }

@router.post("/runs/{run_id}/cancel")
async def cancel_run(
    run_id: str,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Cancels an active workflow execution."""
    task = ACTIVE_WORKFLOW_TASKS.get(run_id)
    if task and not task.done():
        task.cancel()
    
    run = await repository.get_workflow_run(session, run_id)
    if run and run.user_id == user.user_id:
        run.status = "cancelled"
        await session.commit()

    return {"success": True, "message": "Workflow run cancelled"}
