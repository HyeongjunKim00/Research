@echo off
title AEDT hot-column per-layer dT extract (post only)
setlocal
REM --- edit RUN to the solved run folder you want (must contain Model\ + Export\) ---
set "BASE=E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak"
set "RUN=Runs\Run_036_Lidless_BG39v2"
set "AEDT=C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe"
set "MODEL=%BASE%\%RUN%\Model"

echo Copying post_hotcolumn.py into %RUN% ...
copy /Y "%BASE%\post_hotcolumn.py" "%MODEL%\post_hotcolumn.py" >nul

echo Extracting hot-column per-layer dT (post only, no solve) ...
"%AEDT%" -ng -RunScriptAndExit "%MODEL%\post_hotcolumn.py"

echo.
echo ===== Done. Check %RUN%\Export\hotcolumn_profile.csv =====
pause
