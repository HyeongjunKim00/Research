@echo off
title AEDT area-average RESISTANCE post (42-cell, post only - no solve)
setlocal
REM Extracts area-averaged face temperatures + BC heat split from the already
REM solved 42-cell grid, for the thermal-resistance-network analysis.
REM NO re-solve. Sequential (one AEDT). Safe to re-run: done cells are skipped.
REM Add  -force  to re-extract everything.
set "BASE=E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak"
powershell -NoProfile -ExecutionPolicy Bypass -File "%BASE%\run_b200_resistance_post.ps1" %*
echo.
echo ===== Done. Check Runs\resistance_raw_grid.csv =====
pause
