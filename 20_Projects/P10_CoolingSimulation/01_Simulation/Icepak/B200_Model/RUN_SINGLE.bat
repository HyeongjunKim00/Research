@echo off
title B200 single run (12-high DLC): build+solve+post
echo Running b200 model AS-IS (no sweep/patch): build -^> solve -^> post -^> hot-column.
echo Config comes straight from b200_2die_8hbm.py (12-high DLC: N_DRAM=12, T_AMB=45, TIM2 removed).
echo This needs an interactive desktop session (run from RDP/console, not ssh).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_single.ps1"
echo.
echo ===== Finished. See Runs\B200_12hi_DLC\Export\summary_quick.txt =====
pause
