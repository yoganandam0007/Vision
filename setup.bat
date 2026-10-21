@echo off
title VISION - Setup Environment
cd /d "%~dp0"
echo ======================================================================
echo   Launching VISION Windows Setup & Environment Initializer
echo ======================================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup_windows.ps1" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Setup encountered an issue. See above for details.
)
echo.
pause
