# VISION — REST API Specification

All endpoints are served from `http://127.0.0.1:8000/api`. Interactive OpenAPI / Swagger UI is available at `http://127.0.0.1:8000/docs`.

Tenant isolation is governed by the `X-User-Id` HTTP header. If omitted, operations default to `"default_user"`.

---

## 1. System Health & Readiness

### `GET /api/health`
Returns quick server status and version.
```json
{
  "status": "healthy",
  "app": "VISION",
  "version": "1.0.0",
  "environment": "development"
}
```

### `GET /api/readiness`
Deep diagnostic readiness probe checking SQLite, ChromaDB, Ollama service, and Docker sandbox status.
```json
{
  "database": { "status": "ready", "path": "data/vision.db" },
  "chroma": { "status": "ready", "collections": 2 },
  "ollama": { "status": "ready", "installed": true, "version": "0.4.4" },
  "docker": { "status": "offline", "message": "Docker CLI is not detected in PATH" },
  "overall_ready": true
}
```

---

## 2. AI Provider Management

### `GET /api/providers`
Lists configured AI providers for the current user. API keys are always masked.
```json
[
  {
    "id": "prov_123",
    "provider_type": "openai",
    "model_name": "gpt-4o",
    "is_active": true,
    "api_key_masked": "sk-...1234",
    "created_at": "2026-10-14T10:00:00Z"
  }
]
```

### `POST /api/providers`
Registers or updates an AI account. The API key is encrypted on the server using AES-256 Fernet.
```json
// Request Body
{
  "provider_type": "openai",
  "model_name": "gpt-4o",
  "api_key": "sk-proj-abc123456789...",
  "base_url": null,
  "temperature": 0.2
}
```

### `POST /api/providers/test`
Validates connectivity with the specified provider using either saved or ad-hoc credentials.
```json
// Request Body
{
  "provider_type": "ollama",
  "model_name": "qwen2.5-coder:1.5b",
  "base_url": "http://localhost:11434"
}
// Response
{
  "success": true,
  "latency_ms": 210,
  "message": "Connected successfully to Ollama"
}
```

---

## 3. Multi-AI Workflows

### `GET /api/workflows/templates`
Retrieves pre-configured workflow DAG templates (e.g. *Collaborative AI Team*, *Research Team*, *Writing Team*).

### `POST /api/workflows/validate`
Validates a workflow DAG structure using Kahn's topological sort and cycle detection.
```json
// Request Body
{
  "nodes": [
    { "id": "analyst", "role": "analyst", "provider_id": "prov_1" },
    { "id": "builder", "role": "builder", "provider_id": "prov_2" }
  ],
  "edges": [
    { "source": "analyst", "target": "builder" }
  ]
}
// Response
{
  "is_valid": true,
  "topological_levels": [["analyst"], ["builder"]],
  "cycle_detected": false
}
```

### `POST /api/workflows/execute`
Executes a workflow asynchronously across connected models.
```json
// Request Body
{
  "workflow_id": "wf_team_1",
  "task_prompt": "Design and review a rate-limiting middleware for FastAPI"
}
// Response
{
  "run_id": "run_987",
  "status": "RUNNING",
  "created_at": "2026-10-14T12:00:00Z"
}
```

### `GET /api/workflows/runs/{run_id}`
Returns live status, agent logs, execution timeline, and synthesized output.

---

## 4. Multi-Model Comparison

### `POST /api/compare`
Evaluates the same prompt in parallel across 2-3 different models.
```json
// Request Body
{
  "prompt": "Explain the difference between SQLite WAL mode and Rollback Journal",
  "models": ["gpt-4o", "gemini-1.5-pro", "claude-3-5-sonnet-20241022"]
}
// Response
{
  "comparison_id": "cmp_555",
  "results": [
    {
      "model": "gpt-4o",
      "output": "...",
      "latency_ms": 1120,
      "prompt_tokens": 28,
      "completion_tokens": 312,
      "cost_usd": 0.0034
    }
  ]
}
```

---

## 5. Token & Cost Accounting

### `GET /api/usage/summary`
Returns aggregated token usage, cost breakdowns, and totals by provider and model.
```json
{
  "total_tokens": 142500,
  "total_prompt_tokens": 85000,
  "total_completion_tokens": 57500,
  "total_cost_usd": 0.8421,
  "provider_breakdown": {
    "openai": { "tokens": 92000, "cost_usd": 0.65 },
    "ollama": { "tokens": 50500, "cost_usd": 0.00 }
  }
}
```

---

## 6. Semantic Memory Bank

### `GET /api/memory`
Lists user memories with pagination, category filtering, and version metadata.

### `POST /api/memory`
Stores a new memory note in both SQLite and ChromaDB vector index.
```json
// Request Body
{
  "title": "FastAPI Async Guidelines",
  "content": "Avoid blocking I/O calls inside async route handlers. Use asyncio.to_thread for CPU-bound tasks.",
  "category": "engineering_guideline",
  "tags": ["fastapi", "asyncio", "python"]
}
```

### `POST /api/memory/search`
Performs vector semantic search over memories using tenant-isolated Chroma queries.

### `POST /api/memory/{id}/revert`
Reverts a memory note to a previous version number from its history.

---

## 7. Autonomous Coding & Debugging Projects

### `GET /api/projects`
Lists imported projects for the current user.

### `POST /api/projects/upload-zip`
Uploads and safely unpacks a Python project ZIP file with Zip Slip and bomb guards.
- Form Data: `file: <binary_zip_file>`

### `POST /api/projects/git-clone`
Safely clones a public Git repository with SSRF prevention.
```json
// Request Body
{
  "repo_url": "https://github.com/example/sample-python-repo.git",
  "branch": "main"
}
```

### `GET /api/projects/{id}/files`
Returns repository directory tree structure and source file contents.

---

## 8. Debugging Jobs & Controller

### `POST /api/jobs`
Creates a debugging job for a project and bug report.
```json
// Request Body
{
  "project_id": "proj_123",
  "title": "Fix ZeroDivisionError in core division logic",
  "description": "Running pytest fails when dividing by zero in calculator.core",
  "test_command": "pytest"
}
```

### `POST /api/jobs/{id}/start`
Triggers autonomous debugging orchestration (AST analysis $\rightarrow$ patch generation $\rightarrow$ isolated Docker test execution $\rightarrow$ rollback or verification).

### `GET /api/jobs/{id}`
Returns full job status, current attempt counter (1-3), attempt histories, and test run logs.

---

## 9. Patches, Snapshots & Review

### `GET /api/patches/{id}`
Returns unified diff, target files, hunk details, and AST explanation.

### `POST /api/patches/{id}/review`
Accepts human review decision: `"APPROVE"` or `"REJECT"`.

### `POST /api/patches/{id}/rollback`
Performs atomic workspace rollback to baseline snapshot.
