# run_linearity.ps1 - LINEARITY verification (power x1 vs x2).
# -----------------------------------------------------------------------------
# The model is conduction + convection with constant k, constant h (h_top=30000)
# and fixed ambient (20C) -> it should be LINEAR: (T - T_amb) proportional to
# total power. If so, the max-sustainable-power chart (Phase 3f) can be computed
# ANALYTICALLY from each existing run, with no power sweep. This batch proves it.
#
# Same geometry for both runs (REFERENCE lid sizing = full cover GPU+HBM):
#   lid = LAM = 65x65, T_LID = 3.0 mm, TIM2 grease 40um/k5.2, bottom adiabatic,
#   BG39. Only the POWER is scaled:
#     Run_150_P1X : P_GPU 414 W, P_HBM 40 W/stack  (x1, nominal)
#     Run_151_P2X : P_GPU 828 W, P_HBM 80 W/stack  (x2, everything doubled)
#   (P_PHY/P_TSV/P_DRAM scale from P_HBM automatically; GPU_BG_FRAC is a fraction.)
#
# EXPECT (if linear): (T_peak - 20) at x2 == 2 * (T_peak - 20) at x1, for BOTH
#   the GPU and the HBM, within solver tolerance (<~0.5%). Hyeongjun, 2026-11-12.
#
# Mechanics = run_lidthk_fullcover.ps1: stage ref, patch by regex (UTF-8), regen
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

# $pgpu/$phbm = GPU total W / HBM per-stack W. Geometry stays reference (full cover).
function Stage-And-Run([string]$name, [string]$bg, [string]$pgpu, [string]$phbm) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (BG=$bg GPU=${pgpu}W HBM=${phbm}W/stk lid=3mm 65x65 full-cover) $(Get-Date -Format HH:mm:ss) ##########"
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
  $t = $t -replace 'P_GPU(\s*=\s*)414\.0\b', ('P_GPU${1}' + $pgpu)
  $t = $t -replace 'P_HBM(\s+=\s*)40\.0\b',  ('P_HBM${1}' + $phbm)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('GPU_BG_FRAC\s*=\s*' + [regex]::Escape($bg)))  { throw "$name BG edit failed" }
  if ($t -notmatch ('P_GPU\s*=\s*' + [regex]::Escape($pgpu) + '\b')) { throw "$name P_GPU edit failed" }
  if ($t -notmatch ('P_HBM\s+=\s*' + [regex]::Escape($phbm) + '\b')) { throw "$name P_HBM edit failed" }
  # geometry must stay reference (full cover): lid=LAM, TIM1=INT, T_LID=3.000
  if ($t -notmatch 'LID_W, LID_H = LAM_W, LAM_H')  { throw "$name LID footprint changed" }
  if ($t -notmatch 'TIM_W, TIM_H = INT_W, INT_H')  { throw "$name TIM1 footprint changed" }
  if ($t -notmatch 'T_LID\s*=\s*3\.000')           { throw "$name T_LID changed" }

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
    $line = ("{0}: GPU_peak={1:N2}  GPU_min={2:N2}  HBM_base={3:N2}  model_min={4:N2}  (GPU={5}W HBM={6}W/stk)" -f $name,$gmax,$gmin,$hbm,$mmin,$pgpu,$phbm)
    Write-Host "  >>> $line"
    $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
    foreach ($tb in 'build_traceback.txt','solve_traceback.txt') {
      if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
    }
  }
}

# ---- two runs: x1 and x2 power, identical geometry -------------------------
Stage-And-Run 'Run_150_P1X' '0.39' '414.0' '40.0'
Stage-And-Run 'Run_151_P2X' '0.39' '828.0' '80.0'

# ---- linearity check ------------------------------------------------------
$AMB = 20.0
function GetVal([string]$name, [string]$key) {
  $s = Get-Content (Join-Path $runs "$name\Export\summary_quick.txt") -Raw
  if ($s -match ($key + '=([0-9.]+)')) { return [double]$Matches[1] } else { return [double]::NaN }
}
$g1 = GetVal 'Run_150_P1X' 'GPU_peak'; $g2 = GetVal 'Run_151_P2X' 'GPU_peak'
$h1 = GetVal 'Run_150_P1X' 'HBM_base'; $h2 = GetVal 'Run_151_P2X' 'HBM_base'
Write-Host ""
Write-Host "===== LINEARITY CHECK (expect ratio = 2.000) ====="
Write-Host ("  GPU : (x1) T-20 = {0:N2}   (x2) T-20 = {1:N2}   ratio = {2:N4}" -f ($g1-$AMB), ($g2-$AMB), (($g2-$AMB)/($g1-$AMB)))
Write-Host ("  HBM : (x1) T-20 = {0:N2}   (x2) T-20 = {1:N2}   ratio = {2:N4}" -f ($h1-$AMB), ($h2-$AMB), (($h2-$AMB)/($h1-$AMB)))
Write-Host "===== ALL DONE $(Get-Date -Format HH:mm:ss) ====="
