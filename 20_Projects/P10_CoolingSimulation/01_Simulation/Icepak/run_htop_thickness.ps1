# run_htop_thickness.ps1 - Phase 4: cold-plate HTC (h_top) x lid thickness sweep.
# -----------------------------------------------------------------------------
# GOAL: find the sweet point between heat-SINK resistance (top cold-plate HTC)
# and heat-SPREADER resistance (lid thickness). When the sink is NOT a perfect
# thermal ground (low h_top), the lid must spread heat laterally to use the whole
# cold-plate area, so the optimal lid thickness should grow as h_top drops.
# This needs real re-solves: h_top changes the convection BC, which couples
# non-linearly with in-lid spreading (that coupling IS the thing we measure).
#
# SWEEP (30 runs):
#   h_top [W/m2K] : 300 / 1000 / 3000 / 10000 / 30000(baseline) / 100000
#   lid thickness : 0.25 / 0.5 / 1.0 / 2.0 / 4.0 mm
# FIXED: adiabatic bottom, lid full cover (65x65=laminate), TIM2 grease 40um,
#        BG39 power map, nominal power (GPU 414 W + 4x40 W HBM = 574 W).
# Dirs: Run_2NN_H<htop>_T<thk>.  Hyeongjun, 2026-11-12.
#
# Mechanics = run_linearity.ps1: stage ref, patch by regex (UTF-8), regen
# geometry (pure-Python dry_run), build/solve/post via Wait-Driver.
$ErrorActionPreference = 'Stop'
$base = 'E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak'
$ref  = Join-Path $base 'Run_008_Reference'
$runs = Join-Path $base 'Runs'
$exe  = 'C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe'
$aedtname = '20261104_HBM2p5D_MeshGlobal025.aedt'
$U8   = New-Object System.Text.UTF8Encoding $false
$UTF8 = [System.Text.Encoding]::UTF8
if (-not (Test-Path $exe))                   { throw "ansysedt not found: $exe" }
if (-not (Test-Path "$ref\hbm_gpu_2p5d.py")) { throw "reference not found: $ref" }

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

# $htop = cold-plate HTC [W/m2K]; $thk = lid thickness [mm]. BG fixed 0.39.
function Stage-And-Run([string]$name, [string]$htop, [string]$thk) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (h_top=${htop} W/m2K  lid=${thk}mm 65x65 full-cover  BG39 574W) $(Get-Date -Format HH:mm:ss) ##########"
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
  foreach ($f in 'driver_1_build.py','driver_2_solve.py','driver_3_post.py',
                 'analyze_results.py','plot_results.py','hbm_gpu_2p5d.py','hbm_gpu_2p5d_geometry.csv') {
    Copy-Item "$ref\$f" "$dst\Model\$f"
  }
  $model = "$dst\Model"

  $h = "$model\hbm_gpu_2p5d.py"
  $t = [System.IO.File]::ReadAllText($h, $UTF8)
  $t = $t -replace 'GPU_BG_FRAC(\s*=\s*)0\.5\b', 'GPU_BG_FRAC${1}0.39'
  $t = $t -replace 'H_TOP(\s*=\s*)30000\.0\b',   ('H_TOP${1}' + $htop + '.0')
  $t = $t -replace 'T_LID(\s*=\s*)3\.000\b',     ('T_LID${1}' + $thk)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch 'GPU_BG_FRAC\s*=\s*0\.39\b')                 { throw "$name BG edit failed" }
  if ($t -notmatch ('H_TOP\s*=\s*' + [regex]::Escape($htop) + '\.0\b')) { throw "$name H_TOP edit failed" }
  if ($t -notmatch ('T_LID\s*=\s*' + [regex]::Escape($thk) + '\b'))     { throw "$name T_LID edit failed" }
  # geometry must stay reference full cover (only thickness changes)
  if ($t -notmatch 'LID_W, LID_H = LAM_W, LAM_H') { throw "$name LID footprint changed" }
  if ($t -notmatch 'TIM_W, TIM_H = INT_W, INT_H') { throw "$name TIM1 footprint changed" }
  if ($t -notmatch 'COOL_BOTTOM\s*=\s*False')     { throw "$name bottom not adiabatic" }

  foreach ($d in 'driver_1_build.py','driver_2_solve.py','driver_3_post.py') {
    $p = "$model\$d"
    $c = [System.IO.File]::ReadAllText($p, $UTF8)
    $c = $c -replace '(?m)^MODEL = r".*"', ('MODEL = r"' + $model + '"')
    [System.IO.File]::WriteAllText($p, $c, $U8)
  }

  Write-Host "  GEOM  $(Get-Date -Format HH:mm:ss)"
  Push-Location $model
  & python hbm_gpu_2p5d.py *> "$dst\Export\geom_regen.log"
  Pop-Location
  if (-not (Select-String -Path "$model\hbm_gpu_2p5d_geometry.csv" -Pattern 'Src_GPU_PHY' -Quiet)) {
    throw "$name geometry regen failed (no Src_GPU_PHY rows in geometry.csv)"
  }

  $lock = "$model\$aedtname.lock"
  Write-Host "  BUILD $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$model\driver_1_build.py" "$dst\Export\build_done.txt" $lock 20
  Write-Host "  SOLVE $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$model\driver_2_solve.py" "$dst\Export\solve_done.txt" $lock 40
  Write-Host "  POST  $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$model\driver_3_post.py"  "$dst\Export\post_done.txt"  $lock 20

  $ot = "$dst\Export\object_temperatures.csv"
  if (Test-Path $ot) {
    $rows = Import-Csv $ot | Where-Object { $_.Tmax_C -ne 'nan' -and $_.Tmin_C -ne 'nan' }
    $gpu  = $rows | Where-Object { $_.group -eq 'gpu' -or $_.group -eq 'src_gpu' }
    $gmax = ($gpu | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $gmin = ($gpu | ForEach-Object { [double]$_.Tmin_C } | Measure-Object -Minimum).Minimum
    $bsum = 0.0; $bn = 0
    foreach ($tag in 'L1','L2','R1','R2') {
      $bm = $rows | Where-Object { $_.name -like "HBM_${tag}_Base*" -or $_.name -like "Src_${tag}_*" } | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum
      if ($bm.Count -gt 0) { $bsum += $bm.Maximum; $bn++ }
    }
    $hbm  = if ($bn) { $bsum / $bn } else { [double]::NaN }
    $mmin = ($rows | ForEach-Object { [double]$_.Tmin_C } | Measure-Object -Minimum).Minimum
    $line = ("{0}: GPU_peak={1:N2}  GPU_min={2:N2}  HBM_base={3:N2}  model_min={4:N2}  (h_top={5} lid={6}mm)" -f $name,$gmax,$gmin,$hbm,$mmin,$htop,$thk)
    Write-Host "  >>> $line"
    $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
    foreach ($tb in 'build_traceback.txt','solve_traceback.txt') {
      if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
    }
  }
}

# ---- sweep: h_top (outer) x thickness (inner) -----------------------------
# htop value, label ; thk value, label
$HTOPS = @(
  @('300','H00300'), @('1000','H01000'), @('3000','H03000'),
  @('10000','H10000'), @('30000','H30000'), @('100000','H100000'))
$THKS = @(@('0.250','T025'), @('0.500','T05'), @('1.000','T10'), @('2.000','T20'), @('4.000','T40'))

$idx = 200
foreach ($ht in $HTOPS) {
  foreach ($tk in $THKS) {
    $name = ("Run_{0}_{1}_{2}" -f $idx, $ht[1], $tk[1])
    Stage-And-Run $name $ht[0] $tk[0]
    $idx++
  }
}

# ---- summary matrix -------------------------------------------------------
Write-Host ""
Write-Host "===== Phase 4 GPU peak [C] : rows=h_top, cols=lid thickness ====="
Write-Host ("  {0,-8} {1,8} {2,8} {3,8} {4,8} {5,8}" -f 'h_top','0.25mm','0.5mm','1.0mm','2.0mm','4.0mm')
$i = 200
foreach ($ht in $HTOPS) {
  $vals = @()
  foreach ($tk in $THKS) {
    $nm = ("Run_{0}_{1}_{2}" -f $i, $ht[1], $tk[1])
    $sf = Join-Path $runs "$nm\Export\summary_quick.txt"
    if (Test-Path $sf) {
      $s = Get-Content $sf -Raw
      if ($s -match 'GPU_peak=([0-9.]+)') { $vals += ('{0,8:N2}' -f [double]$Matches[1]) } else { $vals += '{0,8}' -f 'NaN' }
    } else { $vals += ('{0,8}' -f '---') }
    $i++
  }
  Write-Host ("  {0,-8} {1} {2} {3} {4} {5}" -f $ht[0], $vals[0], $vals[1], $vals[2], $vals[3], $vals[4])
}
Write-Host "===== ALL DONE $(Get-Date -Format HH:mm:ss) ====="
