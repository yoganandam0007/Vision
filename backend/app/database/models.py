import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from app.database.connection import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    name = Column(String(128), nullable=False, default="Developer")
    email = Column(String(128), nullable=False, default="developer@vision.local")
    created_at = Column(DateTime, default=utc_now)

class ProviderConnection(Base):
    __tablename__ = "provider_connections"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    provider = Column(String(32), nullable=False)  # openai, gemini, anthropic, ollama
    encrypted_api_key = Column(Text, nullable=True)
    base_url = Column(String(255), nullable=True)
    selected_models_json = Column(Text, default="[]")
    is_active = Column(Boolean, default=True)
    status = Column(String(32), default="disconnected")  # connected, disconnected, error
    error_message = Column(Text, nullable=True)
    last_tested_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

class WorkflowTemplate(Base):
    __tablename__ = "workflow_templates"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(128), nullable=False)
    description = Column(Text, nullable=True)
    task_type = Column(String(64), default="general")
    nodes_json = Column(Text, default="[]")
    edges_json = Column(Text, default="[]")
    is_builtin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)

class WorkflowRun(Base):
    __tablename__ = "workflow_runs"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    template_id = Column(String(64), nullable=True)
    task_type = Column(String(64), default="general")
    prompt = Column(Text, nullable=False)
    status = Column(String(32), default="queued")  # queued, running, completed, failed, cancelled
    final_result = Column(Text, nullable=True)
    total_prompt_tokens = Column(Integer, default=0)
    total_completion_tokens = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, default=utc_now)
    finished_at = Column(DateTime, nullable=True)

class AgentRun(Base):
    __tablename__ = "agent_runs"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    workflow_run_id = Column(String(64), ForeignKey("workflow_runs.id", ondelete="CASCADE"), index=True, nullable=False)
    node_id = Column(String(64), nullable=False)
    agent_name = Column(String(128), nullable=False)
    provider = Column(String(32), nullable=False)
    model = Column(String(64), nullable=False)
    role = Column(String(64), nullable=False)
    status = Column(String(32), default="waiting")  # waiting, running, completed, failed, skipped
    prompt_preview = Column(Text, nullable=True)
    output_content = Column(Text, nullable=True)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    duration_ms = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

class UsageRecord(Base):
    __tablename__ = "usage_records"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    provider = Column(String(32), nullable=False)
    model = Column(String(64), nullable=False)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    task_type = Column(String(64), default="general")
    created_at = Column(DateTime, default=utc_now)

class UserMemory(Base):
    __tablename__ = "user_memories"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    chroma_id = Column(String(128), index=True, nullable=True)
    category = Column(String(64), default="general")  # preference, research, task_summary, guideline
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    tags_json = Column(Text, default="[]")
    version = Column(Integer, default=1)
    is_invalid = Column(Boolean, default=False)
    is_outdated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

class MemoryVersion(Base):
    __tablename__ = "memory_versions"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    memory_id = Column(String(64), ForeignKey("user_memories.id", ondelete="CASCADE"), index=True, nullable=False)
    version_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    change_rationale = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)

# Preserved Autonomous Coding & Debugging Models
class Project(Base):
    __tablename__ = "projects"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    name = Column(String(128), nullable=False)
    source_type = Column(String(32), default="upload")  # upload, git, demo
    storage_path = Column(String(512), nullable=False)
    file_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=utc_now)

class BugReport(Base):
    __tablename__ = "bug_reports"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    project_id = Column(String(64), ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    error_traceback = Column(Text, nullable=True)
    expected_behavior = Column(Text, nullable=True)
    actual_behavior = Column(Text, nullable=True)
    affected_file = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=utc_now)

class Job(Base):
    __tablename__ = "jobs"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    project_id = Column(String(64), ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False)
    bug_report_id = Column(String(64), ForeignKey("bug_reports.id", ondelete="CASCADE"), index=True, nullable=False)
    status = Column(String(32), default="RECEIVED")
    current_stage = Column(String(64), default="RECEIVED")
    current_attempt = Column(Integer, default=0)
    max_attempts = Column(Integer, default=3)
    model_name = Column(String(64), default="default")
    failure_reason = Column(Text, nullable=True)
    started_at = Column(DateTime, default=utc_now)
    finished_at = Column(DateTime, nullable=True)

class Attempt(Base):
    __tablename__ = "attempts"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    job_id = Column(String(64), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False)
    attempt_number = Column(Integer, nullable=False)  # 1, 2, 3
    status = Column(String(32), default="IN_PROGRESS")
    analysis_summary = Column(Text, nullable=True)
    patch_id = Column(String(64), nullable=True)
    test_run_id = Column(String(64), nullable=True)
    duration_ms = Column(Integer, default=0)
    created_at = Column(DateTime, default=utc_now)

class Patch(Base):
    __tablename__ = "patches"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    job_id = Column(String(64), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False)
    attempt_id = Column(String(64), nullable=True)
    diff_content = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False)
    base_revision = Column(String(64), default="initial")
    changed_files_json = Column(Text, default="[]")
    validation_status = Column(String(32), default="PROPOSED")  # PROPOSED, VALIDATED, REJECTED
    is_applied = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    is_rolled_back = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)

class TestRun(Base):
    __tablename__ = "test_runs"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    job_id = Column(String(64), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False)
    attempt_id = Column(String(64), nullable=True)
    exit_code = Column(Integer, default=-1)
    stdout = Column(Text, default="")
    stderr = Column(Text, default="")
    duration_ms = Column(Integer, default=0)
    passed = Column(Boolean, default=False)
    collected_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    infra_error = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)

class VerifiedMemory(Base):
    __tablename__ = "verified_memories"
    id = Column(String(64), primary_key=True, default=gen_uuid)
    chroma_id = Column(String(128), index=True, nullable=True)
    project_id = Column(String(64), nullable=False)
    bug_title = Column(String(255), nullable=False)
    root_cause = Column(Text, nullable=False)
    patch_id = Column(String(64), nullable=False)
    verification_status = Column(String(32), default="VERIFIED")  # VERIFIED, LIMITED_VERIFICATION
    version = Column(Integer, default=1)
    is_invalid = Column(Boolean, default=False)
    is_outdated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)

class UserSettings(Base):
    __tablename__ = "user_settings"
    user_id = Column(String(64), primary_key=True)
    theme = Column(String(16), default="light")
    default_provider = Column(String(32), default="ollama")
    default_model = Column(String(64), default="qwen2.5-coder:1.5b")
    max_parallel_agents = Column(Integer, default=4)
    spending_limit_usd = Column(Float, default=10.0)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
