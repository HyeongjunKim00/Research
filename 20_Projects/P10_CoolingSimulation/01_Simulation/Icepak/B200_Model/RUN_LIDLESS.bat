@echo off
title B200 lidless baseline (1 run)
echo B200 LIDLESS: no heat spreader / no TIM2, cold plate directly on TIM1 (HTC 15000).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_lidless.ps1"
echo.
echo ===== Done. See Runs\B200_lidless\Export\summary_quick.txt =====
pause
