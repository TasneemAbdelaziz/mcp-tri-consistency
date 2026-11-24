@echo off
rem Double-click to run (or resume) the detector v2 rescan, small repos only.
rem Run run_rescan_v2_small.cmd and run_rescan_v2_large.cmd at the same time.
cd /d "%~dp0"
title MCP v2 rescan (small) - do not close
echo Rescanning small repos with detector v2 (6 workers, 240s each). Keep this window open.
echo.
.venv\Scripts\python.exe -X utf8 scripts\rescan_pinned.py --out data/results/scan_v2 --all --size small --workers 6 --budget 240
echo.
echo Done. If it stopped early, double-click this file again to resume.
pause
