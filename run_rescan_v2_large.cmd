@echo off
rem Double-click to run (or resume) the detector v2 rescan, large repos only.
rem Run run_rescan_v2_small.cmd and run_rescan_v2_large.cmd at the same time.
cd /d "%~dp0"
title MCP v2 rescan (large) - do not close
echo Rescanning large repos with detector v2 (3 workers, 900s each). Keep this window open.
echo.
.venv\Scripts\python.exe -X utf8 scripts\rescan_pinned.py --out data/results/scan_v2 --all --size large --workers 3 --budget 900
echo.
echo Done. If it stopped early, double-click this file again to resume.
pause
