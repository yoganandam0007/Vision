@echo off
title VISION - Dev Launcher
cd /d "%~dp0"
echo ======================================================================
echo   Launching VISION Development Servers (Backend + Frontend)
echo ======================================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\run_dev.ps1" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Launcher encountered an issue.
    pause
)
