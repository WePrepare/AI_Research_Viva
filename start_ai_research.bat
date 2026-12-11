@echo off
REM ============================================================
REM  M09 - AI Research Viva, on its own.
REM
REM  This module's services only (PORTS.txt: API 8109, web 5209).
REM  The backend is not built yet, so the web app runs on sample
REM  data and needs nothing else. Open:
REM      http://localhost:5209/ai-research/today
REM
REM  Usage:  start_ai_research.bat          launch M09
REM          start_ai_research.bat -Check   verify prerequisites only
REM ============================================================

cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\launch.ps1" -Only m09 -Title "M09 - AI Research Viva" %*
