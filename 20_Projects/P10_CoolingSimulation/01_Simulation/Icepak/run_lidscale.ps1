# run_lidscale.ps1 - Phase 3d: FIXED-ASPECT lid SIZE x THICKNESS 2D sweep.
# Scientific redesign of the area axis: instead of growing x and y unevenly,
# scale the heat-input footprint (TIM1 = 54x24, aspect 2.25:1) by a common
# factor (1+p). So the lid KEEPS its shape and only its SIZE changes -> a clean
# single "scale" variable. Laminate scales with the lid (LAM = LID via ref line
# 80, so we only patch LAM_W,LAM_H). Dies/interposer/TIM1 stay FIXED (54x24),
# i.e. the heat input is constant; only the spreader size grows. All centered.
#
# p=0  -> 54x24   (= TIM1, overhang ~0, hottest baseline)
# p=1  -> 108x48  (lid doubled each side)
# Grid: T_LID {0.25,0.5,1,2,4} mm (5) x scale p {0,0.2,0.4,0.6,0.8,1.0} (6) = 30.
# TIM2 = grease (40um/k5.2, R"=0.077), bottom adiabatic, BG39 (current ref state).
# Runs 060-089 (keep Phase 3b 020-036 and 3c 040-055 intact for comparison).
#
# Mechanics = run_lidgrid2.ps1: stage ref, patch constants by regex (UTF-8),
# regen geometry (pure-Python dry_run), build/solve/post via Wait-Driver.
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

# $tlid thickness (mm); $lamw/$lamh = scaled laminate(=lid) footprint literals (mm)
function Stage-And-Run([string]$name, [string]$bg, [string]$tlid, [string]$lamw, [string]$lamh) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (BG=$bg lid=$tlid mm foot=${lamw}x${lamh}) $(Get-Date -Format HH:mm:ss) ##########"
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
  $t = $t -replace 'T_LID(\s*=\s*)3\.000', ('T_LID${1}' + $tlid)
  $t = $t -replace 'LAM_W,\s*LAM_H\s*=\s*65\.0,\s*65\.0', ('LAM_W, LAM_H = ' + $lamw + ', ' + $lamh)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('GPU_BG_FRAC\s*=\s*' + [regex]::Escape($bg)))                     { throw "$name BG edit failed" }
  if ($t -notmatch ('T_LID\s*=\s*' + [regex]::Escape($tlid)))                         { throw "$name T_LID edit failed" }
  if ($t -notmatch ('LAM_W, LAM_H = ' + [regex]::Escape($lamw) + ', ' + [regex]::Escape($lamh))) { throw "$name LAM edit failed" }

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
    $line = ("{0}: GPU_peak={1:N2}  GPU_min={2:N2}  HBM_base={3:N2}  model_min={4:N2}  (lid={5}mm foot={6}x{7})" -f $name,$gmax,$gmin,$hbm,$mmin,$tlid,$lamw,$lamh)
    Write-Host "  >>> $line"
    $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
    foreach ($tb in 'build_traceback.txt','solve_traceback.txt') {
      if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
    }
  }
}

# ---- 2D grid: thickness x fixed-aspect scale ------------------------------
$THK   = @('0.25','0.5','1.0','2.0','4.0')
$TLAB  = @{ '0.25'='T025'; '0.5'='T05'; '1.0'='T10'; '2.0'='T20'; '4.0'='T40' }
# scale p -> laminate(=lid) footprint = 54*(1+p) x 24*(1+p)
$SCALE = @(
  @('S00','54.000','24.000'),
  @('S02','64.800','28.800'),
  @('S04','75.600','33.600'),
  @('S06','86.400','38.400'),
  @('S08','97.200','43.200'),
  @('S10','108.000','48.000')
)
$n = 60
foreach ($thk in $THK) {
  foreach ($s in $SCALE) {
    $name = 'Run_{0:D3}_{1}_{2}' -f $n, $TLAB[$thk], $s[0]
    Stage-And-Run $name '0.39' $thk $s[1] $s[2]
    $n++
  }
}
Write-Host "===== ALL DONE $(Get-Date -Format HH:mm:ss) ====="
