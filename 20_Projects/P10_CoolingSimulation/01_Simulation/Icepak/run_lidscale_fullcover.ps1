# run_lidscale_fullcover.ps1 - CORRECTED 2D sweep: lid ALWAYS covers GPU + HBM.
# -----------------------------------------------------------------------------
# Fixes Phase 3e (which scoped the lid to the GPU die -> HBMs starved, 405 C).
# The lid baseline (p=0) is the FULL LAMINATE 65x65, which covers the GPU AND all
# 4 HBM stacks. It is then scaled up by (1+p) in BOTH X and Y keeping its 1:1
# aspect, so it stays a full-cover lid at every size (grows as overhang beyond the
# package for p>0). Thickness is swept independently.
#
#   lid  = 65*(1+p) x 65*(1+p)   (patched: LID_W,LID_H = LAM_W,LAM_H -> literals)
#   TIM2 = lid (follows LID_W/H in the model) -> convection patch grows WITH it
#   TIM1 = INT = 54x24 (covers the heat-dissipating dies; NOT scaled)
#   laminate stays 65x65 (adiabatic bottom -> laminate size thermally irrelevant,
#            validated in Phase 3d; lid overhangs it for p>0)
#
# This removes the HBM back-heating confound of Phase 3e (HBMs are always cooled)
# and gives a clean thickness x size spreader map (Hyeongjun, 2026-11-12).
#
# Grid: T_LID {0.25,0.5,1,2,4} mm (5) x scale p {0,0.2,0.4,0.6,0.8,1.0} (6) = 30.
#   lid foot: 65x65, 78x78, 91x91, 104x104, 117x117, 130x130. BG39, grease TIM2
#   (40um/k5.2), bottom adiabatic, ambient 20C, conduction-only.
# Runs 120-149. Built-in validation: p=0 / T_LID=4.0 (Run_144) should reproduce
#   Phase 3c 4mm x 65x65 = 71.40 C.
#
# NOTE on "square vs die-aspect": baseline is the 65x65 laminate (1:1). To scale by
#   the die-layout aspect instead, change $BASE_W/$BASE_H below to 54/24.
#
# Mechanics = run_lidscale_gpu.ps1: stage ref, patch constants by regex (UTF-8),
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

# $tlid thickness (mm); $lw/$lh = full-cover lid(=TIM2) footprint literals (mm)
function Stage-And-Run([string]$name, [string]$bg, [string]$tlid, [string]$lw, [string]$lh) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (BG=$bg lid=$tlid mm foot=${lw}x${lh} FULL-COVER GPU+HBM) $(Get-Date -Format HH:mm:ss) ##########"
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
  $t = $t -replace 'LID_W, LID_H = LAM_W, LAM_H', ('LID_W, LID_H = ' + $lw + ', ' + $lh)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('GPU_BG_FRAC\s*=\s*' + [regex]::Escape($bg)))                     { throw "$name BG edit failed" }
  if ($t -notmatch ('T_LID\s*=\s*' + [regex]::Escape($tlid)))                         { throw "$name T_LID edit failed" }
  if ($t -notmatch ('LID_W, LID_H = ' + [regex]::Escape($lw) + ', ' + [regex]::Escape($lh))) { throw "$name LID edit failed" }
  # TIM1 (die cover) must stay at the interposer footprint 54x24 -> NOT scaled
  if ($t -notmatch 'TIM_W, TIM_H = INT_W, INT_H')  { throw "$name TIM1 footprint changed (must stay INT=54x24)" }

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
    $line = ("{0}: GPU_peak={1:N2}  GPU_min={2:N2}  HBM_base={3:N2}  model_min={4:N2}  (lid={5}mm foot={6}x{7} full-cover)" -f $name,$gmax,$gmin,$hbm,$mmin,$tlid,$lw,$lh)
    Write-Host "  >>> $line"
    $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
    foreach ($tb in 'build_traceback.txt','solve_traceback.txt') {
      if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
    }
  }
}

# ---- 2D grid: thickness x full-cover size (square 65x65 base) --------------
$BASE_W = 65.0; $BASE_H = 65.0            # full-cover baseline (laminate). 54/24 for die-aspect.
$THK   = @('0.25','0.5','1.0','2.0','4.0')
$TLAB  = @{ '0.25'='T025'; '0.5'='T05'; '1.0'='T10'; '2.0'='T20'; '4.0'='T40' }
$PVALS = @(
  @('G00', 0.0),
  @('G02', 0.2),
  @('G04', 0.4),
  @('G06', 0.6),
  @('G08', 0.8),
  @('G10', 1.0)
)
$n = 120
foreach ($thk in $THK) {
  foreach ($pv in $PVALS) {
    $p  = [double]$pv[1]
    $lw = ('{0:N3}' -f ($BASE_W * (1.0 + $p)))
    $lh = ('{0:N3}' -f ($BASE_H * (1.0 + $p)))
    $name = 'Run_{0:D3}_{1}_{2}' -f $n, $TLAB[$thk], $pv[0]
    Stage-And-Run $name '0.39' $thk $lw $lh
    $n++
  }
}
Write-Host "===== ALL DONE $(Get-Date -Format HH:mm:ss) ====="
