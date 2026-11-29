# run_lidgrid.ps1 - Phase 3b: lid AREA x THICKNESS 2D sweep (BG39%, revised model).
# Revised study model (2026-11-11): TIM2 (lid<->coldplate, 100um k=5) added, and
# laminate bottom = adiabatic (COOL_BOTTOM=False) per Hyeongjun. So absolute values
# differ from the paper-anchored Phase 1/2/3 numbers - this is the new study baseline,
# not a paper comparison. lidless kept as method (b) (HTC on TIM top) by choice.
#
# Grid: T_LID in {0.5,1,2,4} mm  x  lid footprint in
#   {54x24(=TIM1, no overhang), 58x38, 61x51, 65x65(full)} = 16 runs
#   + 1 lidless(direct) reference (Run_036). Heat enters lid from TIM1 top (54x24);
#   footprint grows toward laminate 65x65. TIM2/HTC follow the lid footprint.
# Single RUN_AEDT.bat trigger runs the whole batch (~60 min unattended).
#
# Mechanics = run_next.ps1 / run_lidsweep.ps1: stage ref, patch constants by regex
# (UTF-8), regen geometry (pure-Python dry_run), build/solve/post via Wait-Driver.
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

# $tlid='0.5'..; $lidw/$lidh = lid footprint literals (mm); $lidless=$true -> direct ref
function Stage-And-Run([string]$name, [string]$bg, [string]$tlid, [string]$lidw, [string]$lidh, [bool]$lidless) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (BG=$bg lid=$tlid mm area=${lidw}x${lidh} lidless=$lidless) $(Get-Date -Format HH:mm:ss) ##########"
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
  foreach ($f in 'driver_1_build.py','driver_2_solve.py','driver_3_post.py',
                 'analyze_results.py','plot_results.py','hbm_gpu_2p5d.py','hbm_gpu_2p5d_geometry.csv') {
    Copy-Item "$ref\$f" "$dst\Model\$f"
  }
  $model = "$dst\Model"

  $h = "$model\hbm_gpu_2p5d.py"
  $t = [System.IO.File]::ReadAllText($h, $UTF8)
  $t = $t -replace 'GPU_BG_FRAC(\s*=\s*)0\.5\b', ('GPU_BG_FRAC${1}' + $bg)
  if ($lidless) {
    $t = $t -replace 'LIDLESS(\s*=\s*)False', 'LIDLESS${1}True'
  } else {
    $t = $t -replace 'T_LID(\s*=\s*)3\.000', ('T_LID${1}' + $tlid)
    $t = $t -replace 'LID_W,\s*LID_H\s*=\s*LAM_W,\s*LAM_H', ('LID_W, LID_H = ' + $lidw + ', ' + $lidh)
  }
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('GPU_BG_FRAC\s*=\s*' + [regex]::Escape($bg))) { throw "$name BG edit failed" }
  if ($lidless) {
    if ($t -notmatch 'LIDLESS\s*=\s*True') { throw "$name LIDLESS edit failed" }
  } else {
    if ($t -notmatch ('T_LID\s*=\s*' + [regex]::Escape($tlid)))                        { throw "$name T_LID edit failed" }
    if ($t -notmatch ('LID_W, LID_H = ' + [regex]::Escape($lidw) + ', ' + [regex]::Escape($lidh))) { throw "$name LID area edit failed" }
  }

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
  Write-Host "  SOLVE $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$model\driver_2_solve.py" "$dst\Export\solve_done.txt" $lock 30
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
    $area = if ($lidless) { 'lidless' } else { "${lidw}x${lidh}" }
    $thk  = if ($lidless) { '0' } else { $tlid }
    $line = ("{0}: GPU_peak={1:N2}  GPU_min={2:N2}  HBM_base={3:N2}  model_min={4:N2}  (lid={5}mm area={6})" -f $name,$gmax,$gmin,$hbm,$mmin,$thk,$area)
    Write-Host "  >>> $line"
    $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
    foreach ($tb in 'build_traceback.txt','solve_traceback.txt') {
      if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
    }
  }
}

# ---- 2D grid: thickness x area -------------------------------------------
$THK   = @('0.5','1.0','2.0','4.0')
$AREAS = @(@('54.0','24.0'), @('58.0','38.0'), @('61.0','51.0'), @('65.0','65.0'))
$TLAB  = @{ '0.5'='T05'; '1.0'='T10'; '2.0'='T20'; '4.0'='T40' }
$n = 20
foreach ($thk in $THK) {
  foreach ($a in $AREAS) {
    $alab = ($a[0] -replace '\..*','') + 'x' + ($a[1] -replace '\..*','')
    $name = 'Run_{0:D3}_{1}_A{2}' -f $n, $TLAB[$thk], $alab
    Stage-And-Run $name '0.39' $thk $a[0] $a[1] $false
    $n++
  }
}
# lidless (direct) reference under the revised model (adiabatic bottom, single TIM)
Stage-And-Run 'Run_036_Lidless_BG39v2' '0.39' '3.0' '65.0' '65.0' $true
Write-Host "===== ALL DONE $(Get-Date -Format HH:mm:ss) ====="
