# run_b200_lidthk_sweep.ps1 - B200 (2 GPU + 8 HBM) lid-thickness (T_LID) sweep.
# -----------------------------------------------------------------------------
# Sweeps the HeatSpreader (lid) block thickness T_LID [mm], re-solving each time,
# for the professor's lid-regime study (spreading dA vs added R_lid). Everything
# else is taken AS-IS from b200_2die_8hbm.py (12-high DLC config, H_TOP=15000,
# lid footprint = laminate 75x75). NO lid-geometry validation.
#   T_LID [mm]: 0.25 / 0.5 / 1 / 2 / 3 / 4 / 6 / 8   (8 runs; knee ~4mm)
# Dirs: Runs\B200_LID<um>um.  Per run: build -> solve -> post -> hot-column ->
# object_temperatures.csv + hotcolumn_profile.csv.  Hyeongjun, 2026-11-19.
#
# NOTE: AEDT needs an interactive desktop session -> run from RDP/console, not
# ssh. One AEDT solve at a time: start this only after other solves finish.
$ErrorActionPreference = 'Stop'
$base   = 'E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak'
$model0 = Join-Path $base 'B200_Model'
$ref    = Join-Path $base 'Run_008_Reference'
$runs   = Join-Path $base 'Runs'
$exe    = 'C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe'
$aedt   = 'B200_2die_8hbm.aedt'
$U8   = New-Object System.Text.UTF8Encoding $false
$UTF8 = [System.Text.Encoding]::UTF8
if (-not (Test-Path $exe)) { throw "ansysedt not found: $exe" }
if (-not (Test-Path "$model0\b200_2die_8hbm.py")) { throw "b200 script not found" }

# ---- EDIT HERE: lid thickness [mm] (value, label) ---------------------------
$THKS = @(@('0.250','LID250um'), @('0.500','LID500um'), @('1.000','LID1000um'),
          @('2.000','LID2000um'),@('3.000','LID3000um'),@('4.000','LID4000um'),
          @('6.000','LID6000um'),@('8.000','LID8000um'))

function Wait-Driver([string]$scriptpath, [string]$donefile, [string]$lock, [int]$maxMin) {
  if (Test-Path $donefile) { Remove-Item $donefile -Force }
  Start-Process -FilePath $exe -ArgumentList '-ng','-RunScriptAndExit',"$scriptpath" -NoNewWindow | Out-Null
  $deadline = (Get-Date).AddMinutes($maxMin)
  while (-not (Test-Path $donefile)) {
    Start-Sleep -Seconds 3
    if ((Get-Date) -gt $deadline) { Write-Host "    TIMEOUT waiting for $(Split-Path $donefile -Leaf)"; return }
  }
  $t2 = (Get-Date).AddMinutes(3)
  while ((Test-Path $lock) -and ((Get-Date) -lt $t2)) { Start-Sleep -Seconds 2 }
  Start-Sleep -Seconds 2
}

function Stage-And-Run([string]$name, [string]$thk) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (T_LID=${thk}mm, H_TOP as-is) $(Get-Date -Format HH:mm:ss) ##########"
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
  $m = "$dst\Model"
  Copy-Item "$model0\b200_2die_8hbm.py" "$m\b200_2die_8hbm.py"
  Copy-Item "$model0\post_hotcolumn.py" "$m\post_hotcolumn.py" -ErrorAction SilentlyContinue
  if (-not (Test-Path "$m\post_hotcolumn.py")) { Copy-Item "$base\post_hotcolumn.py" "$m\post_hotcolumn.py" }
  foreach ($d in 'driver_2_solve.py','driver_3_post.py') { Copy-Item "$ref\$d" "$m\$d" }

  # patch ONLY T_LID in the b200 script (generic: replaces current numeric value)
  $h = "$m\b200_2die_8hbm.py"
  $t = [System.IO.File]::ReadAllText($h, $UTF8)
  $t = $t -replace '(?m)^(T_LID\s*=\s*)[0-9.]+', ('${1}' + $thk)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('(?m)^T_LID\s*=\s*' + [regex]::Escape($thk) + '\b')) { throw "$name T_LID edit failed" }

  # patch MODEL path + AEDT filename in the solve/post drivers
  foreach ($d in 'driver_2_solve.py','driver_3_post.py') {
    $p = "$m\$d"
    $c = [System.IO.File]::ReadAllText($p, $UTF8)
    $c = $c -replace '(?m)^MODEL = r".*"', ('MODEL = r"' + $m + '"')
    $c = $c -replace '20261104_HBM2p5D_MeshGlobal025\.aedt', $aedt
    [System.IO.File]::WriteAllText($p, $c, $U8)
  }

  Write-Host "  GEOM  $(Get-Date -Format HH:mm:ss)"
  Push-Location $m
  & python b200_2die_8hbm.py *> "$dst\Export\geom_regen.log"
  Pop-Location
  if (-not (Select-String -Path "$m\hbm_gpu_2p5d_geometry.csv" -Pattern 'GPU1_hotspot' -Quiet)) {
    throw "$name geometry regen failed (no GPU1_hotspot rows)"
  }

  $lock = "$m\$aedt.lock"
  Write-Host "  BUILD $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\b200_2die_8hbm.py" "$dst\Export\build_done.txt" $lock 30
  Write-Host "  SOLVE $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_2_solve.py"  "$dst\Export\solve_done.txt" $lock 90
  Write-Host "  POST  $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_3_post.py"   "$dst\Export\post_done.txt"  $lock 20
  Write-Host "  HOTCOL $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\post_hotcolumn.py" "$dst\Export\post_hotcolumn_done.txt" $lock 15

  $ot = "$dst\Export\object_temperatures.csv"
  if (Test-Path $ot) {
    $rows = Import-Csv $ot | Where-Object { $_.Tmax_C -ne 'nan' -and $_.Tmin_C -ne 'nan' }
    $gpu  = $rows | Where-Object { $_.group -eq 'gpu' -or $_.group -eq 'src_gpu' }
    $gmax = ($gpu | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $hbm  = $rows | Where-Object { $_.group -eq 'base' -or $_.group -eq 'dram' -or $_.group -eq 'src_base' }
    $hmax = ($hbm | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $mmin = ($rows | ForEach-Object { [double]$_.Tmin_C } | Measure-Object -Minimum).Minimum
    $line = ("{0}: T_LID={1}mm  GPU_peak={2:N2}  HBM_peak={3:N2}  model_min={4:N2}" -f $name,$thk,$gmax,$hmax,$mmin)
    Write-Host "  >>> $line"
    $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
    foreach ($tb in 'build_traceback.txt','solve_traceback.txt','post_log.txt') {
      if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
    }
  }
}

foreach ($tk in $THKS) { Stage-And-Run ("B200_" + $tk[1]) $tk[0] }

Write-Host ""
Write-Host "===== B200 lid-thickness sweep : GPU/HBM peak [C] (H_TOP 15000, T_AMB 45) ====="
Write-Host ("  {0,-10} {1,10} {2,10}" -f 'lid[mm]','GPU_peak','HBM_peak')
foreach ($tk in $THKS) {
  $sf = Join-Path $runs ("B200_" + $tk[1] + "\Export\summary_quick.txt")
  if (Test-Path $sf) {
    $s = Get-Content $sf -Raw
    $gp = if ($s -match 'GPU_peak=([0-9.]+)') { $Matches[1] } else { 'NaN' }
    $hp = if ($s -match 'HBM_peak=([0-9.]+)') { $Matches[1] } else { 'NaN' }
    Write-Host ("  {0,-10} {1,10} {2,10}" -f $tk[0], $gp, $hp)
  } else { Write-Host ("  {0,-10} {1,10}" -f $tk[0], '---') }
}
Write-Host "done $(Get-Date -Format HH:mm:ss)"
