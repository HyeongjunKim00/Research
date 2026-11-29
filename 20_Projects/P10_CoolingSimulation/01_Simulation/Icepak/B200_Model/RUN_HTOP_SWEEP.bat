@echo off
title B200 Tier-1: HTC x lid-thickness map (24 runs)
echo B200 Tier-1 sweep: cold-plate HTC {5000,30000,50000,100000} x thickness {0.25,0.5,1,2,3,5}.
echo 24 runs (build+solve+post each). Takes a while.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_htop_thickness.ps1"
echo.
echo ===== Done. See Runs\B200_H*_T*um\Export\summary_quick.txt + the GPU-peak matrix above =====
pause
