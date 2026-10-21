# ==============================================================================
# VISION - Windows Setup & Environment Initialization Script
# ==============================================================================
[CmdletBinding()]
param (
    [switch]$SkipDockerBuild,
    [switch]$SkipOllamaPull
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   VISION - Versioned Intelligence Storage with Optimized Navigation  " -ForegroundColor Cyan
Write-Host "   Windows Setup & Environment Initializer                            " -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

$RootDir = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RootDir "backend"
$FrontendDir = Join-Path $RootDir "frontend"
$DockerDir = Join-Path $RootDir "docker\runner"

# 1. Check Python
Write-Host "[1/6] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Error "Python is not installed or not available in PATH. Please install Python 3.10+ from python.org."
}

# 2. Check Node.js & npm
Write-Host "[2/6] Checking Node.js and npm..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    $npmVersion = npm --version 2>&1
    Write-Host "  Found Node.js: $nodeVersion (npm: $npmVersion)" -ForegroundColor Green
} catch {
    Write-Error "Node.js / npm is not installed. Please install Node.js (v18+) from nodejs.org."
}

# 3. Setup Python Backend Environment & Dependencies
Write-Host "[3/6] Setting up Backend Python environment..." -ForegroundColor Yellow
Set-Location $BackendDir

$VenvDir = Join-Path $BackendDir ".venv"
if (-not (Test-Path $VenvDir)) {
    Write-Host "  Creating Python virtual environment in .venv..." -ForegroundColor Gray
    python -m venv .venv
}

$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$VenvPip = Join-Path $VenvDir "Scripts\pip.exe"
if (-not (Test-Path $VenvPython)) {
    # Fallback to system python if venv scripts not found
    $VenvPython = "python"
    $VenvPip = "pip"
}

Write-Host "  Installing backend dependencies from requirements.txt..." -ForegroundColor Gray
# Attempt pip upgrade safely without failing setup if pip.exe is held by an active handle
try {
    & $VenvPython -m pip install --upgrade pip --quiet 2>$null
} catch {}
& $VenvPython -m pip install -r requirements.txt --quiet
Write-Host "  Backend dependencies installed successfully." -ForegroundColor Green

# Generate .env if missing
$EnvFile = Join-Path $BackendDir ".env"
if (-not (Test-Path $EnvFile)) {
    Write-Host "  Generating default .env configuration and Fernet encryption key..." -ForegroundColor Gray
    $generatedKey = & $VenvPython -c "import os, base64; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
    $envContent = @"
# VISION Platform Configuration
VISION_ENV=development
VISION_DEBUG=true
VISION_SECRET_KEY=$generatedKey

# Database & Storage
DATABASE_PATH=data/vision.db
WORKSPACE_ROOT_DIR=data/workspaces
CHROMA_PERSIST_DIR=data/chroma_db

# Local Ollama Integration
OLLAMA_BASE_URL=http://localhost:11434

# Mock Fallbacks (for offline testing when API keys are absent)
MOCK_PROVIDERS_ENABLED=true
"@
    Set-Content -Path $EnvFile -Value $envContent
    Write-Host "  Created backend/.env with fresh encryption key." -ForegroundColor Green
} else {
    Write-Host "  Found existing backend/.env configuration." -ForegroundColor Green
}

# Ensure data directories exist
$DataDir = Join-Path $BackendDir "data"
$WorkspacesDir = Join-Path $DataDir "workspaces"
$ChromaDir = Join-Path $DataDir "chroma_db"
New-Item -ItemType Directory -Force -Path $DataDir | Out-Null
New-Item -ItemType Directory -Force -Path $WorkspacesDir | Out-Null
New-Item -ItemType Directory -Force -Path $ChromaDir | Out-Null

# 4. Setup Frontend Dependencies
Write-Host "[4/6] Setting up Frontend dependencies..." -ForegroundColor Yellow
Set-Location $FrontendDir
if (-not (Test-Path "node_modules")) {
    Write-Host "  Running npm install (this may take a minute on first run)..." -ForegroundColor Gray
    npm install
} else {
    Write-Host "  node_modules already present." -ForegroundColor Green
}
Write-Host "  Frontend dependencies ready." -ForegroundColor Green

# 5. Check Ollama (Local AI Provider)
Write-Host "[5/6] Checking local Ollama integration..." -ForegroundColor Yellow
$ollamaAvailable = $false
try {
    $ollamaVer = ollama --version 2>&1
    Write-Host "  Found Ollama: $ollamaVer" -ForegroundColor Green
    $ollamaAvailable = $true
} catch {
    Write-Host "  Ollama is not installed or not in PATH (Optional for local offline AI)." -ForegroundColor Gray
    Write-Host "  Download from https://ollama.ai if you want free local models (e.g., llama3.2)." -ForegroundColor Gray
}

if ($ollamaAvailable -and (-not $SkipOllamaPull)) {
    Write-Host "  Checking installed Ollama models..." -ForegroundColor Gray
    try {
        $models = ollama list 2>&1
        if ($models -notmatch "llama" -and $models -notmatch "mistral" -and $models -notmatch "qwen") {
            Write-Host "  No common local LLM found in Ollama." -ForegroundColor Yellow
            Write-Host "  Tip: Run 'ollama pull llama3.2' or 'ollama pull mistral' to enable local inference." -ForegroundColor Cyan
        } else {
            Write-Host "  Local models detected in Ollama." -ForegroundColor Green
        }
    } catch {
        Write-Host "  Ollama service is not currently running. Start it via 'ollama serve' if desired." -ForegroundColor Gray
    }
}

# 6. Check Docker Engine for Isolated Sandboxing
Write-Host "[6/6] Checking Docker engine for sandbox test runner..." -ForegroundColor Yellow
$dockerRunning = $false
try {
    $dockerInfo = docker info 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Docker engine is running and operational." -ForegroundColor Green
        $dockerRunning = $true
    } else {
        Write-Host "  Docker engine is installed but not currently running." -ForegroundColor Yellow
    }
} catch {
    Write-Host "  Docker CLI is not detected in PATH." -ForegroundColor Yellow
}

if ($dockerRunning -and (-not $SkipDockerBuild)) {
    Write-Host "  Building isolated runner image (vision-runner:latest)..." -ForegroundColor Gray
    Set-Location $RootDir
    docker build -t vision-runner:latest docker/runner
    Write-Host "  Docker runner image built successfully." -ForegroundColor Green
} elseif (-not $dockerRunning) {
    Write-Host "  NOTE: Docker Desktop is required for isolated test execution." -ForegroundColor Yellow
    Write-Host "        Untrusted code is strictly prohibited from running on the host." -ForegroundColor Yellow
    Write-Host "        Start Docker Desktop with WSL 2, then run: docker build -t vision-runner:latest docker/runner" -ForegroundColor Cyan
}

# Return to root
Set-Location $RootDir

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Green
Write-Host "   VISION Setup Complete! Ready for Development and Orchestration     " -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "To launch both the FastAPI backend and React frontend simultaneously, run:" -ForegroundColor Cyan
Write-Host "   powershell -ExecutionPolicy Bypass -File scripts\run_dev.ps1" -ForegroundColor White
Write-Host ""
