@echo off
title AEDT Phase 4 (cold-plate HTC x lid thickness, 30 runs)
echo Starting AEDT runs (run_htop_thickness.ps1)...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak\run_htop_thickness.ps1"
echo.
echo ===== Finished. You can close this window. =====
pause
