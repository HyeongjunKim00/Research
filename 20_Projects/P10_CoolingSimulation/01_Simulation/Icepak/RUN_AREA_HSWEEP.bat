@echo off
title B200 heat-spreader AREA x H sweep (build+solve+post, 30 cells)
setlocal
REM Heat-spreader AREA (LID_SIDE 60/75/90/105/120 mm) x cooling HTC (6 values),
REM lid thickness fixed 3 mm. 5 x 6 = 30 solves, sequential, one AEDT.
REM Safe to re-run: already-solved cells are skipped. Each cell also runs the
REM area-average resistance post. Needs the interactive RDP desktop.
set "BASE=E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak"
powershell -NoProfile -ExecutionPolicy Bypass -File "%BASE%\B200_Model\run_b200_area_hsweep.ps1" %*
echo.
echo ===== Done. Check Runs\area_HxSIDE.csv =====
pause
