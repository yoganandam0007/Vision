# VISION — Windows Setup & Development Guide

This guide provides step-by-step instructions for running **VISION** on Windows 10/11 using PowerShell, Python, Node.js, and optional Docker Desktop / WSL 2.

---

## 1. Prerequisites Checklist

Before getting started, verify that the following tools are installed:

| Tool | Minimum Version | Installation Link | Verification Command |
|---|---|---|---|
| **Python** | 3.10+ (3.11+ recommended) | [python.org](https://www.python.org/downloads/) | `python --version` |
| **Node.js & npm** | Node v18+ | [nodejs.org](https://nodejs.org/) | `node --version && npm --version` |
| **Git** | 2.30+ | [git-scm.com](https://git-scm.com/) | `git --version` |
| **Docker Desktop** | Latest (WSL 2 engine) | [docker.com](https://www.docker.com/products/docker-desktop/) | `docker info` |
| **Ollama (Optional)** | 0.3+ | [ollama.com](https://ollama.com/) | `ollama --version` |

> [!IMPORTANT]
> When installing Python on Windows, make sure to check the box: **"Add Python to PATH"**.

---

## 2. Automated One-Click Setup

Open PowerShell as Administrator or standard user in the project root (`d:\VisionAi`):

```cmd
setup.bat
```
*(Or via PowerShell: `powershell -ExecutionPolicy Bypass -File scripts\setup_windows.ps1`)*

### What this script automates:
1. Verifies Python, Node.js, Git, Docker, and Ollama.
2. Creates a Python virtual environment in `backend/.venv`.
3. Installs backend dependencies from `backend/requirements.txt`.
4. Generates a cryptographic AES-256 Fernet secret key in `backend/.env`.
5. Ensures all data and storage directories exist (`backend/data/workspaces`, `backend/data/chroma`).
6. Installs frontend dependencies in `frontend/node_modules`.
7. Checks local Ollama models and Docker daemon readiness.
8. Builds the isolated Docker runner image (`vision-runner:latest`) if Docker is running.

---

## 3. Starting the Development Servers

To start both the FastAPI backend and Vite frontend simultaneously:

```cmd
run_dev.bat
```
*(Or via PowerShell: `powershell -ExecutionPolicy Bypass -File scripts\run_dev.ps1`)*

This will launch two dedicated console windows:
- **VISION Backend**: Running FastAPI with Uvicorn on [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **VISION Frontend**: Running Vite + React dev server on [http://127.0.0.1:5173](http://127.0.0.1:5173)

### Useful URLs:
- **Web Application**: [http://127.0.0.1:5173](http://127.0.0.1:5173)
- **Interactive Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Check**: [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)
- **Readiness Monitor**: [http://127.0.0.1:8000/api/readiness](http://127.0.0.1:8000/api/readiness)

---

## 4. Docker Sandbox Setup (Isolated Test Execution)

VISION protects the host operating system by strictly enforcing containerized execution:
**Untrusted code from imported repositories is NEVER executed directly on the host.**

If Docker Desktop is installed:
1. Start Docker Desktop and ensure WSL 2 integration is active in Settings $\rightarrow$ General.
2. Build the isolated runner image manually if not done by setup script:
   ```powershell
   docker build -t vision-runner:latest docker/runner
   ```
3. When debugging jobs are triggered, tests run inside disposable containers with:
   - `--network none` (complete network isolation)
   - `--memory 512m`
   - `--cpus 1.0`
   - `--pids-limit 100`
   - Unprivileged non-root user (`sandboxuser`)

> [!NOTE]
> If Docker is not running, the platform safely flags an infrastructure error with clear setup steps instead of risking host execution. Automated unit tests (`pytest tests`) use mock runners for instant offline validation.

---

## 5. Local Offline AI with Ollama

To use VISION completely offline without paying for external API tokens:
1. Download and install Ollama for Windows from [ollama.com](https://ollama.com/).
2. Pull a coding or general assistant model in PowerShell:
   ```powershell
   ollama pull qwen2.5-coder:1.5b
   # Or for larger models:
   ollama pull llama3.2
   ```
3. Open VISION at [http://127.0.0.1:5173](http://127.0.0.1:5173), navigate to **AI Connections**, select **Ollama**, and click **Test & Connect**.

---

## 6. Running Tests & Quality Verification

Run the full backend test suite:
```powershell
cd backend
pytest tests -v
```

Build the frontend production bundle:
```powershell
cd frontend
npm run build
```

---

## 7. Windows Troubleshooting

### 1. PowerShell Script Execution Policy Error
If you receive `File cannot be loaded because running scripts is disabled on this system`:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 2. Port Already in Use (:8000 or :5173)
To find and terminate processes holding port 8000 or 5173:
```powershell
# Check port 8000
Get-NetTCPConnection -LocalPort 8000 | Select-Object OwningProcess
# Terminate process by PID
Stop-Process -Id <PID> -Force
```

### 3. Windows Long Path Support
If Git clone or npm install fails with `Filename too long`:
Run PowerShell as Administrator:
```powershell
git config --system core.longpaths true
```
