@echo off
title B200 lid extend (12 mm, 16 mm)
echo B200 lid thickness extend: 12 mm, 16 mm (HTC 15000) -- to capture the crossing.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_b200_lid_extend.ps1"
echo.
echo ===== Done. See Runs\B200_T12000um / B200_T16000um \Export\summary_quick.txt =====
pause
