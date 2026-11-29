@echo off
REM ===========================================================================
REM  HBM-on-GPU 2.5D thermal baseline  (IEDM 2025 Chen et al. reproduction)
REM  Bottom adiabatic, lid 3 mm full-cover, grease TIM2, BG39 power map.
REM  Portable: drivers auto-detect their own folder, so this package runs from
REM  anywhere. Edit AEDT below if your Ansys version is not v261.
REM ===========================================================================
setlocal
set "AEDT=C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe"
set "MODEL=%~dp0Model"

if not exist "%AEDT%" (
  echo [ERROR] ansysedt.exe not found at:
  echo         %AEDT%
  echo         Edit the AEDT path at the top of this file to your install.
  pause & exit /b 1
)

echo === 1/3 BUILD  (geometry + materials + BCs) ===
"%AEDT%" -ng -RunScriptAndExit "%MODEL%\driver_1_build.py"
echo === 2/3 SOLVE ===
"%AEDT%" -ng -RunScriptAndExit "%MODEL%\driver_2_solve.py"
echo === 3/3 POST  (export temperatures + fields) ===
"%AEDT%" -ng -RunScriptAndExit "%MODEL%\driver_3_post.py"

echo.
echo ===== Done. Results in: %~dp0Export =====
echo   summary_quick.txt / object_temperatures.csv  <- peak temps
pause
