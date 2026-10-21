import time
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, Dict, Any, Callable
from sqlalchemy.ext.asyncio import AsyncSession
from app.controller.state_machine import JobStage, validate_transition
from app.agents.analyzer import AnalyzerAgent, AnalyzerResult
from app.agents.coder import CoderAgent, CoderResult
from app.agents.debugger import DebuggerAgent, DebuggerResult
from app.patching.validator import validate_patch_security, PatchValidationError
from app.patching.diff_parser import parse_unified_diff, apply_patch_to_text
from app.patching.snapshot import SnapshotManager
from app.sandbox.docker_runner import DockerSandboxRunner, SandboxResult
from app.memory.store import MemoryStore
from app.providers.registry import ProviderRegistry
from app.database import repository, models

MAX_ALLOWED_ATTEMPTS = 3

class DebuggingOrchestrator:
    def __init__(self, session: AsyncSession, user_id: str):
        self.session = session
        self.user_id = user_id

    async def run_debugging_job(
        self,
        job_id: str,
        mock_sandbox: bool = False,
        progress_callback: Optional[Callable[[str, Dict[str, Any]], None]] = None
    ) -> models.Job:
        """
        Coordinates the complete autonomous debugging lifecycle.
        Strictly enforces the 3-attempt maximum limit and state transitions.
        """
        job = await repository.get_job(self.session, job_id)
        if not job:
            raise ValueError(f"Job not found: {job_id}")

        project = await repository.get_project(self.session, job.project_id)
        if not project:
            raise ValueError(f"Project not found: {job.project_id}")

        workspace_dir = Path(project.storage_path).resolve()
        
        # Fetch bug report
        from sqlalchemy import select
        stmt = select(models.BugReport).where(models.BugReport.id == job.bug_report_id)
        res = await self.session.execute(stmt)
        bug_report = res.scalar_one_or_none()
        if not bug_report:
            raise ValueError(f"Bug report not found: {job.bug_report_id}")

        # Resolve provider for the job
        provider_name = job.model_name.split(":")[0] if ":" in job.model_name else "ollama"
        if "mock" in job.model_name:
            provider_name = "mock"
        provider = await ProviderRegistry.get_provider(self.session, self.user_id, provider_name)

        # Baseline snapshot for clean rollbacks
        initial_snap_id = f"job_{job.id}_initial"
        SnapshotManager.take_snapshot(workspace_dir, initial_snap_id)

        # Stage 1: VALIDATING
        job.current_stage = JobStage.VALIDATING.value
        await self.session.commit()
        if progress_callback:
            progress_callback(JobStage.VALIDATING.value, {"msg": "Validating project workspace..."})

        if not workspace_dir.exists():
            job.status = JobStage.FAILED.value
            job.failure_reason = "Workspace directory does not exist"
            await self.session.commit()
            return job

        # Stage 2: MEMORY_RETRIEVAL
        job.current_stage = JobStage.MEMORY_RETRIEVAL.value
        await self.session.commit()
        if progress_callback:
            progress_callback(JobStage.MEMORY_RETRIEVAL.value, {"msg": "Retrieving relevant debugging memories..."})

        retrieved_memories = await MemoryStore.retrieve_relevant_fixes(
            session=self.session,
            query_text=f"{bug_report.title}\n{bug_report.description}",
            limit=2
        )
        memories_summary = ""
        if retrieved_memories:
            memories_summary = "\n".join([
                f"- Fix for '{m['bug_title']}': {m['root_cause']}"
                for m in retrieved_memories
            ])

        # Attempt tracking variables
        previous_failed_patch = None
        debugger_advice = None

        for attempt_num in range(1, MAX_ALLOWED_ATTEMPTS + 1):
            job.current_attempt = attempt_num
            await self.session.commit()

            # Record Attempt entry in DB
            attempt_rec = await repository.create_attempt(
                session=self.session,
                job_id=job.id,
                attempt_number=attempt_num
            )

            # Stage 3: ANALYZING
            job.current_stage = JobStage.ANALYZING.value
            await self.session.commit()
            if progress_callback:
                progress_callback(JobStage.ANALYZING.value, {"attempt": attempt_num, "msg": f"Attempt {attempt_num}: Analyzing root cause..."})

            analysis = await AnalyzerAgent.analyze_bug(
                provider=provider,
                workspace_dir=workspace_dir,
                bug_title=bug_report.title,
                bug_description=bug_report.description,
                error_traceback=bug_report.error_traceback,
                expected_behavior=bug_report.expected_behavior,
                actual_behavior=bug_report.actual_behavior,
                retrieved_memories=memories_summary,
                model=job.model_name
            )
            attempt_rec.analysis_summary = analysis.diagnosis

            # Stage 4: PATCH_PROPOSED
            job.current_stage = JobStage.PATCH_PROPOSED.value
            await self.session.commit()
            if progress_callback:
                progress_callback(JobStage.PATCH_PROPOSED.value, {"attempt": attempt_num, "msg": f"Attempt {attempt_num}: Generating patch diff..."})

            coder_res = await CoderAgent.propose_patch(
                provider=provider,
                workspace_dir=workspace_dir,
                analysis=analysis,
                previous_failed_patch=previous_failed_patch,
                debugger_advice=debugger_advice,
                model=job.model_name
            )

            # Stage 5: PATCH_VALIDATION
            job.current_stage = JobStage.PATCH_VALIDATION.value
            await self.session.commit()

            try:
                content_hash, changed_files = validate_patch_security(coder_res.diff_content, workspace_dir)
                val_status = "VALIDATED"
            except PatchValidationError as pve:
                val_status = "REJECTED"
                content_hash = "invalid"
                changed_files = []

            patch_rec = await repository.create_patch(
                session=self.session,
                job_id=job.id,
                attempt_id=attempt_rec.id,
                diff_content=coder_res.diff_content,
                content_hash=content_hash,
                changed_files=changed_files,
                validation_status=val_status
            )
            attempt_rec.patch_id = patch_rec.id
            await self.session.commit()

            if val_status == "REJECTED":
                # If patch failed validation, record as failed attempt and retry or fail
                if attempt_num >= MAX_ALLOWED_ATTEMPTS:
                    job.status = JobStage.UNRESOLVED.value
                    job.current_stage = JobStage.UNRESOLVED.value
                    job.failure_reason = "Proposed patches consistently failed security validation."
                    await self.session.commit()
                    return job
                continue

            # Take pre-patch attempt snapshot
            pre_patch_snap_id = f"job_{job.id}_attempt_{attempt_num}_pre"
            SnapshotManager.take_snapshot(workspace_dir, pre_patch_snap_id)

            # Apply patch to workspace files
            try:
                file_patches = parse_unified_diff(coder_res.diff_content)
                for fp in file_patches:
                    target_file = workspace_dir / (fp.new_file or fp.old_file)
                    if target_file.exists():
                        orig_text = target_file.read_text(encoding="utf-8", errors="replace")
                        patched_text = apply_patch_to_text(orig_text, fp.hunks)
                        target_file.write_text(patched_text, encoding="utf-8")
                patch_rec.is_applied = True
                await self.session.commit()
            except Exception as patch_err:
                # Patch application error - rollback and proceed to next attempt
                SnapshotManager.rollback_snapshot(workspace_dir, pre_patch_snap_id)
                if attempt_num >= MAX_ALLOWED_ATTEMPTS:
                    job.status = JobStage.UNRESOLVED.value
                    job.current_stage = JobStage.UNRESOLVED.value
                    job.failure_reason = f"Patch application failed: {str(patch_err)}"
                    await self.session.commit()
                    return job
                continue

            # Stage 6: TESTING
            job.current_stage = JobStage.TESTING.value
            await self.session.commit()
            if progress_callback:
                progress_callback(JobStage.TESTING.value, {"attempt": attempt_num, "msg": f"Attempt {attempt_num}: Running isolated tests in sandbox..."})

            test_result = DockerSandboxRunner.run_tests_in_sandbox(
                workspace_dir=workspace_dir,
                timeout_seconds=30,
                mock_mode=mock_sandbox
            )

            test_run_rec = await repository.create_test_run(
                session=self.session,
                job_id=job.id,
                attempt_id=attempt_rec.id,
                exit_code=test_result.exit_code,
                stdout=test_result.stdout,
                stderr=test_result.stderr,
                passed=test_result.passed,
                collected_count=test_result.collected_count,
                failed_count=test_result.failed_count,
                duration_ms=test_result.duration_ms,
                infra_error=test_result.infra_error
            )
            attempt_rec.test_run_id = test_run_rec.id
            await self.session.commit()

            # Handle Test Outcome
            if test_result.passed:
                # SUCCESS! Fix verified in sandbox
                job.status = JobStage.PASSED.value
                job.current_stage = JobStage.COMPLETED.value
                job.finished_at = datetime.now(timezone.utc)
                attempt_rec.status = "PASSED"
                await self.session.commit()

                # Store in persistent verified memory
                await MemoryStore.store_verified_fix(
                    session=self.session,
                    project_id=project.id,
                    bug_title=bug_report.title,
                    root_cause=analysis.root_cause,
                    patch_id=patch_rec.id,
                    verification_status="VERIFIED"
                )

                if progress_callback:
                    progress_callback(JobStage.COMPLETED.value, {"attempt": attempt_num, "msg": "Tests passed! Verified fix saved to memory."})
                return job

            else:
                # Tests failed or infrastructure error
                attempt_rec.status = "FAILED"
                previous_failed_patch = coder_res.diff_content

                if test_result.infra_error:
                    job.status = JobStage.FAILED.value
                    job.current_stage = JobStage.FAILED.value
                    job.failure_reason = test_result.error_message or "Infrastructure error: Docker unavailable"
                    SnapshotManager.rollback_snapshot(workspace_dir, initial_snap_id)
                    await self.session.commit()
                    return job

                # Code failure: diagnose with Debugger agent
                debugger_res = await DebuggerAgent.diagnose_failure(
                    provider=provider,
                    failed_patch=coder_res.diff_content,
                    test_result=test_result,
                    model=job.model_name
                )
                debugger_advice = debugger_res.recommended_revision

                # Rollback workspace to pre-patch state before next attempt
                SnapshotManager.rollback_snapshot(workspace_dir, pre_patch_snap_id)

                if attempt_num < MAX_ALLOWED_ATTEMPTS:
                    job.status = JobStage.RETRYING.value
                    job.current_stage = JobStage.RETRYING.value
                    await self.session.commit()
                    if progress_callback:
                        progress_callback(JobStage.RETRYING.value, {
                            "attempt": attempt_num,
                            "msg": f"Attempt {attempt_num} failed tests. Consulting Debugger agent for revision..."
                        })
                else:
                    # Maximum 3 attempts reached! Hard stop.
                    job.status = JobStage.UNRESOLVED.value
                    job.current_stage = JobStage.UNRESOLVED.value
                    job.failure_reason = "Maximum 3 patch-and-test attempts exhausted. Issue remains unresolved."
                    job.finished_at = datetime.now(timezone.utc)
                    # Clean rollback to baseline
                    SnapshotManager.rollback_snapshot(workspace_dir, initial_snap_id)
                    await self.session.commit()
                    if progress_callback:
                        progress_callback(JobStage.UNRESOLVED.value, {"msg": "Job ended: 3 attempts completed without passing tests."})
                    return job

        return job
