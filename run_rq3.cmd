@echo off
rem Double-click to run (or resume) RQ3: git history of every inconsistent tool.
rem Safe to close and rerun at any time: finished repos are skipped.
cd /d "%~dp0"
title MCP RQ3 git history - do not close
echo Cloning and blaming repos with inconsistencies. Keep this window open.
echo.
.venv\Scripts\python.exe scripts\rq3_git_history.py --workers 6
echo.
.venv\Scripts\python.exe scripts\rq3_git_history.py --summary
echo.
echo Done. If it stopped early, double-click run_rq3.cmd again to resume.
pause
