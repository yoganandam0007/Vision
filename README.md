# VISION — Versioned Intelligence Storage with Optimized Navigation

<div align="center">

**Autonomous AI Software Debugging & Enterprise Multi-AI Orchestration Platform**

*One task, multiple specialized AIs, one coordinated result.*

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg?logo=react)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF.svg?logo=vite)](https://vitejs.dev)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC.svg?logo=tailwind-css)](https://tailwindcss.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Memory-orange.svg)](https://chromadb.com)
[![Docker](https://img.shields.io/badge/Docker-Sandboxed_Execution-2496ED.svg?logo=docker)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## 🌟 Overview

**VISION** combines two powerful capabilities into a cohesive, Google-inspired platform:

1. **Autonomous Software Debugging Engine**: Ingests Python repositories (via safe ZIP upload or SSRF-guarded Git clone), performs Abstract Syntax Tree (AST) code inspection with exact file:line citations, generates minimal surgical unified diffs, applies atomic rollback snapshots, runs tests in strictly isolated Docker containers (`--network none`, resource caps), adheres to an unbreakable 3-attempt limit, and archives verified fixes in persistent semantic memory.
2. **Multi-AI Orchestration Platform**: Connects user-owned AI accounts (OpenAI GPT, Google Gemini, Anthropic Claude, and local Ollama), encrypts credentials server-side via AES-256 Fernet, builds visual DAG workflows using React Flow, schedules parallel agents level-by-level via Kahn's topological sort and `asyncio.gather`, generates synthesized consensus reports preserving disagreements, facilitates side-by-side model comparisons, and tracks exact token consumption and dollar costs.

---

## 🚀 Key Features

### 1. Personal AI Accounts & Credential Security
- Connect OpenAI, Google Gemini, Anthropic Claude, or local Ollama.
- Server-side AES-256 Fernet credential encryption; plaintext keys are never returned to the frontend or printed in logs (masked as `sk-...1234`).
- Local offline inference support via Ollama with zero token costs.

### 2. Multi-AI Visual DAG Workflow Builder
- Interactive drag-and-drop DAG builder powered by React Flow.
- Pre-built templates:
  - **Collaborative AI Team**: Analyst $\rightarrow$ Builder $\rightarrow$ Security Reviewer $\rightarrow$ Synthesizer.
  - **Research Team**: Scout $\rightarrow$ Deep Researcher $\rightarrow$ Fact Checker $\rightarrow$ Editor.
  - **Writing & Documentation Team**: Outline Architect $\rightarrow$ Technical Writer $\rightarrow$ Critic $\rightarrow$ Polisher.
- Real-time cycle detection and topological sorting prevents infinite agent loops.
- Level-by-level parallel async execution engine via `asyncio.gather`.

### 3. Disagreement-Preserving Synthesis Engine
- Aggregates multi-agent insights into a structured report.
- Highlights points of consensus while explicitly identifying nuanced architectural trade-offs, disagreements, and risk flags.

### 4. Side-by-Side Model Comparison
- Run identical prompts across 2–3 different AI models simultaneously.
- Compare output quality, latency, token consumption, and cost per request side-by-side.

### 5. Autonomous Coding & Debugging Workspace
- **AST Code Inspector**: Pinpoints syntax errors, suspicious division operations, missing exception handlers, and unresolved references.
- **Surgical Unified Diff Generator**: Generates clean, minimal hunk patches that modify only the broken logic without disrupting unrelated code.
- **Isolated Docker Sandbox**: Pytest runs inside a disposable container with `--network none`, 512MB RAM cap, and 1 CPU limit. Untrusted code is **never** executed directly on the host.
- **Strict 3-Attempt Hard Limit**: Deterministic controller transitions to human review if 3 attempts fail.
- **Atomic Rollback**: Restores original repository files cleanly if any test fails.

### 6. Google Drive-Inspired Semantic Memory Bank
- Dual-tier persistence: Authoritative SQLite (ACID, WAL mode) + ChromaDB vector index.
- Fast, zero-network deterministic 384-dimensional embeddings for instant offline semantic search.
- Complete version history for engineering notes and guidelines with 1-click rollback.
- Verified-only memory policy: only fixes with passed tests are saved as verified solutions.

### 7. Google-Inspired Material 3 UI/UX
- Clean, approachable Google aesthetic with default light theme (`#F8F9FA`) and accessible dark theme (`#131314`).
- Persistent theme toggle stored in `localStorage`.
- Live system readiness monitor (SQLite, ChromaDB, Ollama, Docker sandbox).

---

## 🛠️ Quick Start (Windows)

### Prerequisites
- Python 3.10+ ([python.org](https://www.python.org/downloads/))
- Node.js v18+ ([nodejs.org](https://nodejs.org/))
- Git for Windows ([git-scm.com](https://git-scm.com/))
- *(Optional)* Docker Desktop with WSL 2 ([docker.com](https://www.docker.com/products/docker-desktop/))
- *(Optional)* Ollama for Windows ([ollama.com](https://ollama.com/))

### 1. One-Click Setup
Double-click `setup.bat` or run in Command Prompt / PowerShell:
```cmd
setup.bat
```
*(Or via PowerShell: `powershell -ExecutionPolicy Bypass -File scripts\setup_windows.ps1`)*

### 2. Launch Development Servers
Double-click `run_dev.bat` or run in Command Prompt / PowerShell:
```cmd
run_dev.bat
```
*(Or via PowerShell: `powershell -ExecutionPolicy Bypass -File scripts\run_dev.ps1`)*

Access the applications:
- **Frontend Web UI**: [http://127.0.0.1:5173](http://127.0.0.1:5173)
- **Backend REST API**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Readiness Probe**: [http://127.0.0.1:8000/api/readiness](http://127.0.0.1:8000/api/readiness)

---

## 🐳 Docker Compose Deployment

To build and run the entire stack (FastAPI backend + Vite frontend + Docker runner) using Docker Compose:

```bash
docker compose up --build
```

---

## 🧪 Testing & Verification

Run the comprehensive backend pytest suite (18 unit & integration tests):
```powershell
cd backend
pytest tests -v
```

Build the React frontend production bundle:
```powershell
cd frontend
npm run build
```

---

## 📂 Repository Structure

```
VisionAi/
├── backend/
│   ├── app/
│   │   ├── agents/          # AST Analyzer, Surgical Coder, Debugger
│   │   ├── api/             # 10 REST routers (health, providers, workflows, etc.)
│   │   ├── comparison/      # Parallel multi-model evaluation service
│   │   ├── controller/      # State machine & orchestrator (3-attempt bound)
│   │   ├── database/        # Async SQLAlchemy models & repository (WAL mode)
│   │   ├── memory/          # Dual-persistence store (SQLite + ChromaDB)
│   │   ├── patching/        # Unified diff parser, validator & snapshots
│   │   ├── providers/       # OpenAI, Gemini, Claude, Ollama, Mock adapters
│   │   ├── sandbox/         # Isolated Docker test runner (--network none)
│   │   ├── security/        # AES-256 Fernet crypto, path & archive guards
│   │   ├── usage/           # Token consumption & cost tracker
│   │   └── workflows/       # DAG validator, templates, parallel engine
│   └── tests/               # 18 comprehensive pytest tests
├── frontend/
│   ├── src/
│   │   ├── components/      # Material 3 UI design system & AppShell
│   │   └── features/        # 11 feature views (Workflows, DAG, Memory, etc.)
│   └── package.json
├── demo_projects/
│   └── broken_python_demo/  # Ready-to-debug sample Python repository
├── docker/
│   └── runner/              # Isolated sandbox runner Dockerfile & entrypoint
├── docs/
│   ├── ARCHITECTURE.md      # Detailed architectural specification & diagrams
│   ├── API_SPEC.md          # REST API endpoints & payload schemas
│   ├── WINDOWS_SETUP.md     # Step-by-step Windows configuration guide
│   └── SECURITY.md          # Threat model & defensive programming rules
├── scripts/
│   ├── setup_windows.ps1    # Automated environment setup script
│   └── run_dev.ps1          # Simultaneous server launcher
├── docker-compose.yml       # Production container orchestration
└── README.md
```

---

## 📖 Documentation

- [Architecture & Design Details](docs/ARCHITECTURE.md)
- [REST API Specification](docs/API_SPEC.md)
- [Windows Setup Guide](docs/WINDOWS_SETUP.md)
- [Security Architecture & Threat Model](docs/SECURITY.md)

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
