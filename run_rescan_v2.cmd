@echo off
rem Double-click to run (or resume) the detector v2 rescan at the same commits as v1.
rem Safe to close and rerun at any time: finished repos are skipped.
cd /d "%~dp0"
title MCP detector v2 rescan - do not close
echo Rescanning with detector v2. Keep this window open and the laptop plugged in.
echo.
.venv\Scripts\python.exe -X utf8 scripts\rescan_pinned.py --out data/results/scan_v2 --all --workers 4 --budget 480
echo.
echo Done. If it stopped early, double-click run_rescan_v2.cmd again to resume.
pause
