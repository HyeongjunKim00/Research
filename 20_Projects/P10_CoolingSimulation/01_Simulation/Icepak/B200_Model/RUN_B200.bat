@echo off
title AEDT build B200 2-die 8-HBM model
setlocal
set "AEDT=C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe"
set "HERE=%~dp0"
set "SCRIPT=%HERE%b200_2die_8hbm.py"

echo Building B200 model in Ansys Icepak (2 GPU dies + 8 HBM, 75x75 pkg, lid 85x85) ...
"%AEDT%" -ng -RunScriptAndExit "%SCRIPT%"

echo.
echo ===== Done. Open  %HERE%B200_2die_8hbm.aedt  in Ansys Electronics Desktop (Icepak). =====
echo (report: b200_2die_8hbm_report.txt ; geometry: hbm_gpu_2p5d_geometry.csv)
pause
