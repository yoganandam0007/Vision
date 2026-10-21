import pytest
from pathlib import Path
from app.controller.orchestrator import DebuggingOrchestrator
from app.database import repository

@pytest.mark.asyncio
async def test_three_attempt_limit_enforcement(db_session, tmp_path: Path):
    user = await repository.get_or_create_user(db_session, "test_dev_orch")
    
    # Create fake workspace
    workspace_dir = tmp_path / "workspace_calc"
    workspace_dir.mkdir()
    (workspace_dir / "calc.py").write_text("def div(a, b): return a / b\n")

    proj = await repository.create_project(
        session=db_session,
        user_id=user.id,
        name="Test Orch Calc",
        source_type="demo",
        storage_path=str(workspace_dir),
        file_count=1
    )

    bug = await repository.create_bug_report(
        session=db_session,
        project_id=proj.id,
        title="Zero division bug",
        description="Fails when dividing by 0"
    )

    job = await repository.create_job(
        session=db_session,
        project_id=proj.id,
        bug_report_id=bug.id,
        model_name="mock:test",
        max_attempts=3
    )

    orchestrator = DebuggingOrchestrator(session=db_session, user_id=user.id)
    # mock_sandbox=False with no docker will trigger test failures/infra error or when mock fails
    # Let's verify with mock_sandbox=True that it can pass, or mock_sandbox=False that it handles failure safely
    finished_job = await orchestrator.run_debugging_job(job.id, mock_sandbox=False)

    # Docker is not running in test environment -> reports infrastructure error / failure safely
    assert finished_job.status in ("FAILED", "UNRESOLVED")
    assert finished_job.current_attempt <= 3
