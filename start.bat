@echo off
setlocal
cd /d "%~dp0"

REM ============================================================
REM  Dispatcher. The launchers are start_all.bat and
REM  start_ai_research.bat; this file exists because every README
REM  on this platform tells you to type `start.bat`.
REM
REM    start.bat            everything     -> start_all.bat
REM    start.bat research   this module    -> start_ai_research.bat
REM    start.bat m09        same thing
REM    start.bat check      prerequisites, launch nothing
REM
REM  Then open http://localhost:5209/ai-research/today
REM
REM  What actually runs the services: scripts\launch.ps1
REM  What you add a service to:       scripts\services.txt
REM  What closes them again:          scripts\control.ps1
REM ============================================================

if /i "%~1"=="check"    goto CHECK
if /i "%~1"=="research" goto MODULE
if /i "%~1"=="m09"      goto MODULE
if /i "%~1"=="all"      goto ALL
if "%~1"==""            goto ALL
goto USAGE

:ALL
call "%~dp0start_all.bat"
goto :EOF

:MODULE
call "%~dp0start_ai_research.bat"
goto :EOF

:CHECK
call "%~dp0start_all.bat" -Check
goto :EOF

:USAGE
echo Usage: start.bat [all^|research^|m09^|check]
exit /b 1
