@echo off
title B200 lid-thickness sweep (8 runs: build+solve+post)
echo B200 lid (HeatSpreader) thickness sweep: 0.25/0.5/1/2/3/4/6/8 mm.
echo Each run: build -^> solve -^> post -^> hot-column. 8 solves -- takes a while.
echo Needs interactive desktop (run from RDP/console). Run only when no other AEDT solve is active.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_lidthk_sweep.ps1"
echo.
echo ===== Lid-thickness sweep finished. See Runs\B200_LID*um\Export\summary_quick.txt =====
pause
