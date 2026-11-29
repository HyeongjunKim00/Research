@echo off
title B200 lid-thickness sweep (8 runs: build+solve+post)
echo Starting B200 heat-spreader thickness sweep (0.1/0.25/0.5/1/2/3/4/5 mm).
echo Each run: build -> solve -> post -> hot-column. This takes a while (8 solves).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_lid_sweep.ps1"
echo.
echo ===== Sweep finished. See Runs\B200_T*um\Export\summary_quick.txt =====
pause
