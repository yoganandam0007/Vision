# ==============================================================================
# VISION - Development Server Launcher (Backend + Frontend)
# ==============================================================================
[CmdletBinding()]
param (
    [switch]$SingleWindow
)

$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RootDir "backend"
$FrontendDir = Join-Path $RootDir "frontend"

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   Starting VISION Development Environment                            " -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# Determine Python / Uvicorn executable
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"
$VenvUvicorn = Join-Path $BackendDir ".venv\Scripts\uvicorn.exe"

$BackendCmd = ""
if (Test-Path $VenvUvicorn) {
    $BackendCmd = "& '$VenvUvicorn' app.main:app --host 127.0.0.1 --port 8000 --reload"
} elseif (Test-Path $VenvPython) {
    $BackendCmd = "& '$VenvPython' -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
} else {
    $BackendCmd = "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
}

$FrontendCmd = "npm run dev -- --host 127.0.0.1 --port 5173"

if ($SingleWindow) {
    Write-Host "Starting processes concurrently..." -ForegroundColor Yellow
    # Start Backend in background job
    $backendJob = Start-Job -ScriptBlock {
        param($dir, $cmd)
        Set-Location $dir
        Invoke-Expression $cmd
    } -ArgumentList $BackendDir, $BackendCmd

    Write-Host "Backend process running as background Job ID: $($backendJob.Id)" -ForegroundColor Green
    Write-Host "Starting Frontend in current window..." -ForegroundColor Yellow
    Set-Location $FrontendDir
    Invoke-Expression $FrontendCmd
} else {
    Write-Host "Launching Backend and Frontend in dedicated windows..." -ForegroundColor Yellow
    
    # 1. Launch FastAPI Backend Window
    $BackendScript = @"
`$host.UI.RawUI.WindowTitle = 'VISION Backend (FastAPI :8000)'
Set-Location '$BackendDir'
Write-Host '===================================================' -ForegroundColor Cyan
Write-Host '   VISION FastAPI Backend Server (:8000)           ' -ForegroundColor Cyan
Write-Host '===================================================' -ForegroundColor Cyan
$BackendCmd
"@
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $BackendScript

    # 2. Launch Vite Frontend Window
    $FrontendScript = @"
`$host.UI.RawUI.WindowTitle = 'VISION Frontend (Vite :5173)'
Set-Location '$FrontendDir'
Write-Host '===================================================' -ForegroundColor Cyan
Write-Host '   VISION React + Vite Frontend (:5173)            ' -ForegroundColor Cyan
Write-Host '===================================================' -ForegroundColor Cyan
$FrontendCmd
"@
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $FrontendScript

    Write-Host ""
    Write-Host "Services successfully launched:" -ForegroundColor Green
    Write-Host "  - Frontend Web UI:    http://127.0.0.1:5173" -ForegroundColor White
    Write-Host "  - Backend API:        http://127.0.0.1:8000" -ForegroundColor White
    Write-Host "  - Interactive Docs:   http://127.0.0.1:8000/docs" -ForegroundColor White
    Write-Host "  - Health Check:       http://127.0.0.1:8000/api/health" -ForegroundColor White
    Write-Host "  - Readiness Monitor:  http://127.0.0.1:8000/api/readiness" -ForegroundColor White
    Write-Host ""
    Write-Host "Close the individual service windows to terminate the servers." -ForegroundColor Gray
    Write-Host ""
}
