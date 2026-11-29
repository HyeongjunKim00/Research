@echo off
title B200 HTC sweep (7 runs: build+solve+post)
echo B200 cooling-HTC (H_TOP) sweep: 1000/3000/5000/10000/15000/30000/50000 W/m2K.
echo Each run: build -^> solve -^> post -^> hot-column. 7 solves -- takes a while.
echo Needs interactive desktop (run from RDP/console). Run only when no other AEDT solve is active.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_htc_sweep.ps1"
echo.
echo ===== HTC sweep finished. See Runs\B200_H*\Export\summary_quick.txt =====
pause
