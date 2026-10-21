# VISION — System Architecture & Technical Design

## 1. Executive Summary

**VISION (Versioned Intelligence Storage with Optimized Navigation)** is an enterprise-grade AI software engineering and multi-model orchestration platform. It is engineered around two core pillars:

1. **Autonomous Software Debugging Engine**: Analyzes Python repositories via AST inspection, generates minimal surgical unified diffs, applies atomic snapshot rollbacks, executes tests within strictly isolated Docker sandboxes (`--network none`, resource caps), adheres to an unbreakable 3-attempt controller limit, and persists verified debugging knowledge in dual-tier storage.
2. **Multi-AI Orchestration Platform**: Connects user-owned AI accounts (OpenAI, Google Gemini, Anthropic Claude, and local Ollama), stores credentials server-side encrypted via AES-256 Fernet, visualizes execution DAGs via React Flow, schedules parallel agent execution level-by-level via Kahn's topological sort and `asyncio.gather`, generates synthesized consensus reports preserving nuances/disagreements, enables side-by-side model comparisons, and tracks token consumption and costs transparently.

---

## 2. High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph UI ["Frontend Layer (React 18 + Vite + Tailwind M3)"]
        UI_Shell["App Shell & Navigation"]
        UI_Work["AI Workspace & Prompt Bar"]
        UI_Conn["Encrypted AI Connections"]
        UI_DAG["React Flow Visual DAG Builder"]
        UI_Orch["Live Execution Monitor & Timeline"]
        UI_Comp["Side-by-Side Model Comparison"]
        UI_Code["Coding Workspace (AST, Diffs, Sandbox)"]
        UI_Mem["Google Drive Semantic Memory Bank"]
        UI_Usage["Token & Cost Accounting Dashboard"]
    end

    subgraph API ["FastAPI Backend (REST API / Async Engine)"]
        AUTH["Tenant Isolation (X-User-Id)"]
        ROUTERS["10 Modular Routers"]
        CRYPTO["AES-256 Fernet Encryption & Redaction"]
        PATHGUARD["Path Traversal & Archive Guard"]
    end

    subgraph ORCH ["Multi-AI Orchestration Subsystem"]
        GRAPH_VAL["Topological Sort & Cycle Detection (Kahn)"]
        EXEC_ENG["Parallel Async Execution Engine"]
        SYNTH["Disagreement-Preserving Synthesizer"]
        COMP_SVC["Multi-Model Compare Service"]
        REGISTRY["Dynamic Provider Adapter Registry"]
    end

    subgraph DEBUG ["Autonomous Debugging Subsystem"]
        CONTROLLER["Deterministic State Machine (Max 3 Attempts)"]
        AST_ANALYZER["AST Code Inspector (File:Line Citations)"]
        CODER["Surgical Unified Diff Generator"]
        DEBUGGER["Test Failure Diagnostic Agent"]
        SNAPSHOT["Atomic Workspace Snapshot & Rollback"]
        DOCKER["Isolated Docker Sandbox Runner (--network none)"]
    end

    subgraph PERSIST ["Dual-Tier Persistence & Storage"]
        SQLITE["SQLite (WAL Mode, Foreign Keys)"]
        CHROMA["ChromaDB (384-dim Fast Deterministic Vector Index)"]
        WORKSPACES["Isolated Project Workspaces"]
    end

    UI -->|REST / JSON| AUTH
    AUTH --> ROUTERS
    ROUTERS --> ORCH
    ROUTERS --> DEBUG
    ORCH --> REGISTRY
    DEBUG --> CONTROLLER
    CONTROLLER --> DOCKER
    CONTROLLER --> SNAPSHOT
    DEBUG --> PERSIST
    ORCH --> PERSIST
```

---

## 3. Autonomous Software Debugging Pipeline

The debugging pipeline operates as a deterministic, bounded state machine managed by `DebuggingOrchestrator`:

```mermaid
sequenceDiagram
    participant User as Developer / UI
    participant Orch as Debugging Orchestrator
    participant AST as AST Analyzer
    participant Coder as Coder Agent
    participant Snap as Snapshot Manager
    participant Sand as Docker Sandbox
    participant Mem as Semantic Memory

    User->>Orch: Start Job (Project, Bug Report)
    Orch->>Mem: Query Similar Verified Fixes
    Mem-->>Orch: Return Past Verified Patterns (if any)
    
    loop Max 3 Attempts
        Orch->>AST: Inspect Workspace AST & Dependencies
        AST-->>Orch: File:Line Evidence & Suspicious Nodes
        Orch->>Coder: Generate Minimal Unified Diff
        Coder-->>Orch: Surgical Patch
        Orch->>Snap: Create Atomic Snapshot
        Orch->>Snap: Apply Patch to Workspace
        Orch->>Sand: Execute Pytest (--network none, 512MB, 1.0 CPU)
        
        alt Tests Pass (Exit 0)
            Sand-->>Orch: PASSED (Collected N, Failed 0)
            Orch->>Mem: Store in Verified Memory (SQLite + Chroma)
            Orch-->>User: JOB STATUS: PASSED
        else Tests Fail
            Sand-->>Orch: FAILED (Exit Code, Stdout, Stderr)
            Orch->>Snap: Rollback Workspace to Clean State
            opt Attempts < 3
                Orch->>Orch: Transition to Revision Iteration
            end
        end
    end

    alt All 3 Attempts Failed
        Orch-->>User: JOB STATUS: UNRESOLVED (Human Review Required)
    end
```

### Safety & Isolation Guarantees:
- **Strict Host Protection**: Untrusted repository code is **never** executed directly on the host operating system. If Docker is not running or available, an infrastructure error (`infra_error: true`) is cleanly returned with remediation steps.
- **Strict Attempt Bounding**: Under no circumstances can a job exceed 3 attempts. Once attempt 3 fails, the state transitions definitively to `UNRESOLVED`.
- **Atomic Rollback**: Every attempted patch is preceded by an in-memory/filesystem snapshot. If tests fail or the patch fails validation, the workspace is atomically restored to its baseline state.
- **Verified-Only Memory Policy**: Unverified or failed patches are strictly prohibited from entering the verified semantic knowledge bank.

---

## 4. Multi-AI Orchestration Engine

The multi-AI engine enables coordinated teamwork among heterogeneous models:

```mermaid
flowchart LR
    A["Analyst Agent<br/>(Claude 3.5 Sonnet)"] --> B["Builder Agent<br/>(GPT-4o)"]
    A --> C["Security Reviewer<br/>(Ollama Qwen2.5)"]
    B --> D["Synthesizer Agent<br/>(Gemini 1.5 Pro)"]
    C --> D
```

1. **DAG Validation**: Validates the user's graph using Kahn's algorithm, guaranteeing absence of circular dependencies and computing execution levels.
2. **Parallel Scheduling**: Nodes at the same topological level run concurrently using `asyncio.gather`. Predecessor outputs are injected into downstream prompts.
3. **Synthesis Engine**: Aggregates multi-agent perspectives, explicitly detecting and highlighting points of consensus while preserving legitimate trade-offs and disagreements.
4. **Token & Cost Accounting**: Tracks exact prompt tokens, completion tokens, execution latency, and dollar costs per provider, model, and workflow run.

---

## 5. Security & Isolation Architecture

1. **AES-256 Fernet Credential Encryption**:
   - Provider API keys are encrypted at rest using AES-256 in CBC mode with HMAC-SHA256 authentication.
   - Keys are decrypted only ephemerally in-memory when making an external API call.
   - Plaintext credentials are **never** returned to the frontend or exposed via REST responses (always masked as `sk-...1234`).
   - Logging redaction filters strip credit card and API key patterns automatically.
2. **Tenant Isolation**:
   - Multi-tenant data segregation enforced through user sessions and `X-User-Id` headers.
   - Database queries scope all operations to the authenticated user ID.
   - ChromaDB vector queries apply strict metadata filters (`where={"user_id": user_id}`).
3. **Filesystem Defense**:
   - `path_guard.py`: Validates all file operations against base directory boundaries, stopping path traversal attacks (`../`, `..\`).
   - `archive_validator.py`: Safe ZIP extraction preventing Zip Slip, symlinks, hardlinks, and decompression bombs.
   - `git_validator.py`: Safe HTTPS shallow clone with validation against SSRF to loopback and private/cloud metadata IPs (`169.254.169.254`).

---

## 6. Dual-Tier Persistence Architecture

| Layer | Technology | Primary Function | Guarantees |
|---|---|---|---|
| **Authoritative Store** | SQLite 3 (`aiosqlite`) | Relational entity storage, audit logs, job states, user accounts, versions | ACID compliance, WAL mode, foreign key enforcement |
| **Semantic Vector Index** | ChromaDB (`chromadb`) | Natural language semantic similarity search for verified bug fixes and notes | Deterministic 384-dim hash embeddings, zero-network, offline-ready |
| **Workspace Storage** | Local Disk Filesystem | Isolated clones, unpacked repositories, diff snapshots | Sandboxed file access via containment guards |
