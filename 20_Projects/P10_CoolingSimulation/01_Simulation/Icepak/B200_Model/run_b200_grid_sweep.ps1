# run_b200_grid_sweep.ps1 - B200 (2 GPU + 8 HBM) 2D grid sweep: H_TOP x T_LID.
# -----------------------------------------------------------------------------
# Sweeps BOTH the cooling HTC (H_TOP) and the lid thickness (T_LID) as a 2D grid,
# re-solving every (H, lid) combination, to build the professor's lid-regime map
# (array / heatmap: GPU peak over cooling-strength x lid-thickness). Everything
# else is AS-IS from b200_2die_8hbm.py (12-high DLC, T_AMB=45, lid 75x75).
#   runs = (#H_TOP) x (#T_LID).  Default 3 x 5 = 15 solves. 7 x 8 would be 56.
# Dirs: Runs\B200_H<h>_LID<um>um.  Aggregated -> Runs\grid_HxLID.csv (+ console
# matrix of GPU_peak).  Hyeongjun, 2026-11-19.
#
# NOTE: AEDT needs an interactive desktop session -> run from RDP/console, not
# ssh. Runs are sequential (one AEDT at a time). Start only when no other solve
# is active. This can take many hours; begin coarse, then refine.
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

# ---- EDIT HERE: grid axes -------------------------------------------------
#   H_TOP [W/m2K]   (cooling-strength axis)  -- denser: +1000 +10000 +30000
$HTCS = @('1000.0','5000.0','10000.0','15000.0','30000.0','50000.0')
#   T_LID [mm]      (lid-thickness axis)      -- extended to 12, 16 mm
$THKS = @('0.500','1.000','2.000','4.000','8.000','12.000','16.000')
# Cells already solved (object_temperatures.csv present) are SKIPPED and reused,
# so re-running this only solves the NEW (H, lid) combinations. 6 x 7 = 42 total;
# with the first 3x5=15 done, 27 new solves remain. Delete a cell dir to force it.
# ---------------------------------------------------------------------------

$script:rows = @()   # aggregated results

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

function Stage-And-Run([string]$hval, [string]$thk) {
  $tum  = [int]([math]::Round([double]$thk * 1000))
  $hlab = 'H' + ($hval -replace '\.0$','')
  $name = ('B200_{0}_LID{1:D4}um' -f $hlab, $tum)
  $dst  = Join-Path $runs $name
  $otc  = "$dst\Export\object_temperatures.csv"
  # ---- SKIP if already solved: reuse the existing cell -----------------------
  if ((Test-Path $otc) -and ((Get-Item $otc).Length -gt 0)) {
    $r = Import-Csv $otc | Where-Object { $_.Tmax_C -ne 'nan' -and $_.Tmin_C -ne 'nan' }
    $gpu = $r | Where-Object { $_.group -eq 'gpu' -or $_.group -eq 'src_gpu' }
    $g0  = ($gpu | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $hbm = $r | Where-Object { $_.group -eq 'base' -or $_.group -eq 'dram' -or $_.group -eq 'src_base' }
    $h0  = ($hbm | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $m0  = ($r | ForEach-Object { [double]$_.Tmin_C } | Measure-Object -Minimum).Minimum
    Write-Host ("########## $name  SKIP (already solved)  GPU={0:N2} HBM={1:N2}  $(Get-Date -Format HH:mm:ss) ##########" -f $g0,$h0)
    $script:rows += [pscustomobject]@{
      H_TOP=[double]$hval; T_LID_mm=[double]$thk; GPU_peak_C=$g0; HBM_peak_C=$h0; model_min_C=$m0; run=$name }
    return
  }
  Write-Host "########## $name (H_TOP=$hval, T_LID=${thk}mm) $(Get-Date -Format HH:mm:ss) ##########"
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
  $m = "$dst\Model"
  Copy-Item "$model0\b200_2die_8hbm.py" "$m\b200_2die_8hbm.py"
  Copy-Item "$model0\post_hotcolumn.py" "$m\post_hotcolumn.py" -ErrorAction SilentlyContinue
  if (-not (Test-Path "$m\post_hotcolumn.py")) { Copy-Item "$base\post_hotcolumn.py" "$m\post_hotcolumn.py" }
  foreach ($d in 'driver_2_solve.py','driver_3_post.py') { Copy-Item "$ref\$d" "$m\$d" }

  # patch BOTH H_TOP and T_LID (generic: replace current numeric values)
  $h = "$m\b200_2die_8hbm.py"
  $t = [System.IO.File]::ReadAllText($h, $UTF8)
  $t = $t -replace '(?m)^(H_TOP\s*=\s*)[0-9.]+', ('${1}' + $hval)
  $t = $t -replace '(?m)^(T_LID\s*=\s*)[0-9.]+', ('${1}' + $thk)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('(?m)^H_TOP\s*=\s*' + [regex]::Escape($hval) + '\b')) { throw "$name H_TOP edit failed" }
  if ($t -notmatch ('(?m)^T_LID\s*=\s*' + [regex]::Escape($thk)  + '\b')) { throw "$name T_LID edit failed" }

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

  $gmax = [double]::NaN; $hmax = [double]::NaN; $mmin = [double]::NaN
  $ot = "$dst\Export\object_temperatures.csv"
  if (Test-Path $ot) {
    $r = Import-Csv $ot | Where-Object { $_.Tmax_C -ne 'nan' -and $_.Tmin_C -ne 'nan' }
    $gpu = $r | Where-Object { $_.group -eq 'gpu' -or $_.group -eq 'src_gpu' }
    $gmax = ($gpu | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $hbm = $r | Where-Object { $_.group -eq 'base' -or $_.group -eq 'dram' -or $_.group -eq 'src_base' }
    $hmax = ($hbm | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $mmin = ($r | ForEach-Object { [double]$_.Tmin_C } | Measure-Object -Minimum).Minimum
    Write-Host ("  >>> {0}: GPU_peak={1:N2}  HBM_peak={2:N2}" -f $name,$gmax,$hmax)
  } else {
    Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
  }
  $script:rows += [pscustomobject]@{
    H_TOP      = [double]$hval
    T_LID_mm   = [double]$thk
    GPU_peak_C = $gmax
    HBM_peak_C = $hmax
    model_min_C= $mmin
    run        = $name
  }
}

# ---- 2D grid loop (sequential) ---------------------------------------------
Write-Host ("GRID: {0} H_TOP x {1} T_LID = {2} solves" -f $HTCS.Count,$THKS.Count,($HTCS.Count*$THKS.Count))
foreach ($hv in $HTCS) { foreach ($tk in $THKS) { Stage-And-Run $hv $tk } }

# ---- aggregate CSV (one row per run) ---------------------------------------
$csv = Join-Path $runs 'grid_HxLID.csv'
$script:rows | Export-Csv -Path $csv -NoTypeInformation -Encoding UTF8
Write-Host ""; Write-Host "aggregated -> $csv"

# ---- console matrix: GPU_peak, rows=lid[mm], cols=H_TOP --------------------
Write-Host ""
Write-Host "===== GPU_peak [C] matrix  (rows T_LID[mm], cols H_TOP[W/m2K]) ====="
$hdr = "{0,-9}" -f 'lid\H'
foreach ($hv in $HTCS) { $hdr += ("{0,10}" -f $hv) }
Write-Host $hdr
foreach ($tk in $THKS) {
  $line = "{0,-9}" -f $tk
  foreach ($hv in $HTCS) {
    $cell = $script:rows | Where-Object { $_.H_TOP -eq [double]$hv -and $_.T_LID_mm -eq [double]$tk }
    $v = if ($cell -and -not [double]::IsNaN($cell.GPU_peak_C)) { '{0:N2}' -f $cell.GPU_peak_C } else { '---' }
    $line += ("{0,10}" -f $v)
  }
  Write-Host $line
}
Write-Host "done $(Get-Date -Format HH:mm:ss)"
