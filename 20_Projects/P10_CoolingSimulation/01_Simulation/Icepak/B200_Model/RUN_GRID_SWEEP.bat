@echo off
title B200 2D grid sweep H_TOP x T_LID (build+solve+post each)
echo B200 2D grid sweep: cooling HTC (H_TOP) x lid thickness (T_LID).
echo Default grid 3 x 5 = 15 solves. Edit the arrays at the top of run_b200_grid_sweep.ps1 to change.
echo Each run: build -^> solve -^> post -^> hot-column. Sequential (one AEDT at a time). Takes many hours.
echo Needs interactive desktop (run from RDP/console). Run only when no other AEDT solve is active.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_grid_sweep.ps1"
echo.
echo ===== Grid sweep finished. See Runs\grid_HxLID.csv and Runs\B200_H*_LID*um\Export =====
pause
