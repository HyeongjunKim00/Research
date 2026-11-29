# run_b200_htc_sweep.ps1 - B200 (2 GPU + 8 HBM) cooling-HTC (H_TOP) sweep.
# -----------------------------------------------------------------------------
# Sweeps the top cooling HTC (H_TOP, W/m2K) applied on the lid top, re-solving
# each time, for the professor's lid-regime map (cooling-strength axis).
# Everything else is taken AS-IS from b200_2die_8hbm.py (12-high DLC config,
# lid = laminate 75x75, T_LID = 3 mm). NO lid-geometry validation, NO lid patch.
#   H_TOP [W/m2K]: 1000 / 3000 / 5000 / 10000 / 15000 / 30000 / 50000  (7 runs)
# Dirs: Runs\B200_H<value>.  Per run: build -> solve -> post -> hot-column ->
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

# ---- EDIT HERE: HTC values [W/m2K] and their run labels ---------------------
$HTCS = @(@('1000.0','H1000'),  @('3000.0','H3000'),  @('5000.0','H5000'),
          @('10000.0','H10000'),@('15000.0','H15000'),@('30000.0','H30000'),
          @('50000.0','H50000'))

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

function Stage-And-Run([string]$name, [string]$hval) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (H_TOP=${hval} W/m2K, lid as-is) $(Get-Date -Format HH:mm:ss) ##########"
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
  $m = "$dst\Model"
  Copy-Item "$model0\b200_2die_8hbm.py" "$m\b200_2die_8hbm.py"
  Copy-Item "$model0\post_hotcolumn.py" "$m\post_hotcolumn.py" -ErrorAction SilentlyContinue
  if (-not (Test-Path "$m\post_hotcolumn.py")) { Copy-Item "$base\post_hotcolumn.py" "$m\post_hotcolumn.py" }
  foreach ($d in 'driver_2_solve.py','driver_3_post.py') { Copy-Item "$ref\$d" "$m\$d" }

  # patch ONLY H_TOP in the b200 script (generic: replaces current numeric value)
  $h = "$m\b200_2die_8hbm.py"
  $t = [System.IO.File]::ReadAllText($h, $UTF8)
  $t = $t -replace '(?m)^(H_TOP\s*=\s*)[0-9.]+', ('${1}' + $hval)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('(?m)^H_TOP\s*=\s*' + [regex]::Escape($hval) + '\b')) { throw "$name H_TOP edit failed" }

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
    $line = ("{0}: H_TOP={1}  GPU_peak={2:N2}  HBM_peak={3:N2}  model_min={4:N2}" -f $name,$hval,$gmax,$hmax,$mmin)
    Write-Host "  >>> $line"
    $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
    foreach ($tb in 'build_traceback.txt','solve_traceback.txt','post_log.txt') {
      if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
    }
  }
}

foreach ($hh in $HTCS) { Stage-And-Run ("B200_" + $hh[1]) $hh[0] }

Write-Host ""
Write-Host "===== B200 HTC sweep : GPU/HBM peak [C] (lid 3mm as-is, T_AMB 45) ====="
Write-Host ("  {0,-12} {1,10} {2,10}" -f 'H_TOP','GPU_peak','HBM_peak')
foreach ($hh in $HTCS) {
  $sf = Join-Path $runs ("B200_" + $hh[1] + "\Export\summary_quick.txt")
  if (Test-Path $sf) {
    $s = Get-Content $sf -Raw
    $gp = if ($s -match 'GPU_peak=([0-9.]+)') { $Matches[1] } else { 'NaN' }
    $hp = if ($s -match 'HBM_peak=([0-9.]+)') { $Matches[1] } else { 'NaN' }
    Write-Host ("  {0,-12} {1,10} {2,10}" -f $hh[0], $gp, $hp)
  } else { Write-Host ("  {0,-12} {1,10}" -f $hh[0], '---') }
}
Write-Host "done $(Get-Date -Format HH:mm:ss)"
