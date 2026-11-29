@echo off
title AEDT TIM1 field extract (lidless Run_036, post only)
setlocal
set "BASE=E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak"
set "AEDT=C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe"
set "MODEL=%BASE%\Runs\Run_036_Lidless_BG39v2\Model"

echo Copying post script into the solved run folder...
copy /Y "%BASE%\post_tim1_lidless.py" "%MODEL%\post_tim1_lidless.py" >nul

echo Exporting TIM1 bottom/top planes (post only, no solve)...
"%AEDT%" -ng -RunScriptAndExit "%MODEL%\post_tim1_lidless.py"

echo.
echo ===== Done. Check Run_036_Lidless_BG39v2\Export\T_TIM1_bottom_lidless.fld / _top_lidless.fld =====
pause
