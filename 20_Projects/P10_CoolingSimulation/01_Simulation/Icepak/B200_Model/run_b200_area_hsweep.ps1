# run_b200_area_hsweep.ps1  (2026-11-24)
# B200 (2 GPU + 8 HBM) 2D sweep: HEAT-SPREADER AREA (LID_SIDE) x cooling HTC (H_TOP).
# Lid thickness FIXED at 3.0 mm. Centered square lid, area = LID_SIDE^2.
# Sides 60/75/90/105/120 mm (75 = full laminate; >75 = overhang spreader).
# Each cell runs build -> solve -> post (object T) -> hotcolumn -> resistance post.
# Dirs: Runs\B200_A<side>mm_H<h>.  Aggregated -> Runs\area_HxSIDE.csv.
# Trigger from the RDP desktop (interactive AEDT). Sequential. Skip-if-done.
# Based on run_b200_grid_sweep.ps1 (proven Wait-Driver/build logic).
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

# ----- sweep axes -----------------------------------------------------------
$HTCS  = @('1000.0','5000.0','10000.0','15000.0','30000.0','50000.0')  # [S 2026-11-24] full 6 HTC (restored)
$SIDES = @('60','75','90','105','120')                                 # [S 2026-11-24] full 5 sides (restored); 30 cells
$TLID  = '3.000'                          # fixed lid thickness [mm]

$script:rows = @()

function Wait-Driver([string]$scriptpath, [string]$donefile, [string]$lock, [int]$maxMin) {
  if (Test-Path $donefile) { Remove-Item $donefile -Force }
  Start-Process -FilePath $exe -ArgumentList '-ng','-RunScriptAndExit',"$scriptpath" -NoNewWindow | Out-Null
  $deadline = (Get-Date).AddMinutes($maxMin)
  while (-not (Test-Path $donefile)) {
    Start-Sleep -Seconds 3
    if ((Get-Date) -gt $deadline) { Write-Host "    TIMEOUT $(Split-Path $donefile -Leaf)"; return }
  }
  $t2 = (Get-Date).AddMinutes(3)
  while ((Test-Path $lock) -and ((Get-Date) -lt $t2)) { Start-Sleep -Seconds 2 }
  Start-Sleep -Seconds 2
}

function Add-Row([string]$hval, [string]$side, [double]$g, [double]$h, [double]$m, [string]$name) {
  $script:rows += [pscustomobject]@{
    H_TOP = [double]$hval; LID_SIDE_mm = [double]$side; T_LID_mm = [double]$TLID
    GPU_peak_C = $g; HBM_peak_C = $h; model_min_C = $m; run = $name }
}

function Peaks-From-OTC([string]$otc) {
  $r = Import-Csv $otc | Where-Object { $_.Tmax_C -ne 'nan' -and $_.Tmin_C -ne 'nan' }
  $gpu = $r | Where-Object { $_.group -eq 'gpu' -or $_.group -eq 'src_gpu' }
  $g = ($gpu | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
  $hbm = $r | Where-Object { $_.group -eq 'base' -or $_.group -eq 'dram' -or $_.group -eq 'src_base' }
  $h = ($hbm | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
  $m = ($r | ForEach-Object { [double]$_.Tmin_C } | Measure-Object -Minimum).Minimum
  return @($g, $h, $m)
}

function Stage-And-Run([string]$hval, [string]$side) {
  $hlab = 'H' + ($hval -replace '\.0$','')
  $name = ('B200_A{0:D3}mm_{1}' -f [int]$side, $hlab)
  $dst  = Join-Path $runs $name
  $otc  = "$dst\Export\object_temperatures.csv"
  # ---- SKIP if already solved ----
  if ((Test-Path $otc) -and ((Get-Item $otc).Length -gt 0)) {
    $p = Peaks-From-OTC $otc
    Write-Host ("########## $name  SKIP (solved)  GPU={0:N2} HBM={1:N2}  $(Get-Date -Format HH:mm:ss) ##########" -f $p[0],$p[1])
    Add-Row $hval $side $p[0] $p[1] $p[2] $name
    return
  }
  Write-Host "########## $name (H_TOP=$hval, SIDE=${side}mm, T_LID=${TLID}mm) $(Get-Date -Format HH:mm:ss) ##########"
  # robust cleanup: a leftover AEDT lock (e.g. after a Ctrl+C) can hold the dir for
  # a few seconds. Retry instead of aborting the whole sweep.
  if (Test-Path $dst) {
    $ok = $false
    for ($k=0; $k -lt 10 -and -not $ok; $k++) {
      try { Remove-Item $dst -Recurse -Force -ErrorAction Stop; $ok = $true }
      catch { Write-Host ("    cleanup locked, retry $($k+1)/10 ..."); Start-Sleep -Seconds 6 }
    }
    if (-not $ok) { throw "CELL_SKIP $name : dir locked, cannot clean" }
  }
  New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
  $m = "$dst\Model"
  Copy-Item "$model0\b200_2die_8hbm.py" "$m\b200_2die_8hbm.py"
  Copy-Item "$model0\post_hotcolumn.py" "$m\post_hotcolumn.py" -ErrorAction SilentlyContinue
  if (-not (Test-Path "$m\post_hotcolumn.py")) { Copy-Item "$base\post_hotcolumn.py" "$m\post_hotcolumn.py" }
  Copy-Item "$base\post_resistance.py" "$m\post_resistance.py" -ErrorAction SilentlyContinue
  foreach ($d in 'driver_2_solve.py','driver_3_post.py') { Copy-Item "$ref\$d" "$m\$d" }

  # patch H_TOP, T_LID (fixed 3.0), and LID_SIDE (area knob)
  $h = "$m\b200_2die_8hbm.py"
  $t = [System.IO.File]::ReadAllText($h, $UTF8)
  $t = $t -replace '(?m)^(H_TOP\s*=\s*)[0-9.]+',    ('${1}' + $hval)
  $t = $t -replace '(?m)^(T_LID\s*=\s*)[0-9.]+',    ('${1}' + $TLID)
  $t = $t -replace '(?m)^(LID_SIDE\s*=\s*)[0-9.]+', ('${1}' + $side)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('(?m)^H_TOP\s*=\s*'    + [regex]::Escape($hval) + '\b')) { throw "$name H_TOP edit failed" }
  if ($t -notmatch ('(?m)^LID_SIDE\s*=\s*' + [regex]::Escape($side) + '\b')) { throw "$name LID_SIDE edit failed" }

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
  Write-Host "  BUILD  $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\b200_2die_8hbm.py" "$dst\Export\build_done.txt" $lock 30
  Write-Host "  SOLVE  $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_2_solve.py"  "$dst\Export\solve_done.txt" $lock 90
  Write-Host "  POST   $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_3_post.py"   "$dst\Export\post_done.txt"  $lock 20
  Write-Host "  HOTCOL $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\post_hotcolumn.py" "$dst\Export\post_hotcolumn_done.txt" $lock 15
  if (Test-Path "$m\post_resistance.py") {
    Write-Host "  RESIST $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\post_resistance.py" "$dst\Export\post_resistance_done.txt" $lock 15
  }

  $g = [double]::NaN; $hh = [double]::NaN; $mm = [double]::NaN
  if (Test-Path $otc) {
    $p = Peaks-From-OTC $otc; $g = $p[0]; $hh = $p[1]; $mm = $p[2]
    Write-Host ("  >>> {0}: GPU_peak={1:N2}  HBM_peak={2:N2}" -f $name,$g,$hh)
  } else { Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)" }
  Add-Row $hval $side $g $hh $mm $name
}

# ---- 2D sweep loop (sequential) --------------------------------------------
Write-Host ("AREA x H SWEEP: {0} SIDE x {1} H_TOP = {2} solves (T_LID={3}mm fixed)" -f $SIDES.Count,$HTCS.Count,($SIDES.Count*$HTCS.Count),$TLID)
foreach ($sd in $SIDES) { foreach ($hv in $HTCS) {
  try { Stage-And-Run $hv $sd }
  catch { Write-Host ("  !! cell failed, continuing: {0}" -f $_.Exception.Message) }
} }

# ---- aggregate -------------------------------------------------------------
$csv = Join-Path $runs 'area_HxSIDE.csv'
$script:rows | Export-Csv -Path $csv -NoTypeInformation -Encoding UTF8
Write-Host ""; Write-Host "aggregated -> $csv"

# ---- console matrix: GPU_peak, rows=SIDE[mm], cols=H_TOP -------------------
Write-Host ""; Write-Host "===== GPU_peak [C]  (rows LID_SIDE[mm], cols H_TOP[W/m2K]) ====="
$hdr = "{0,-9}" -f 'side\H'
foreach ($hv in $HTCS) { $hdr += ("{0,10}" -f $hv) }
Write-Host $hdr
foreach ($sd in $SIDES) {
  $line = "{0,-9}" -f $sd
  foreach ($hv in $HTCS) {
    $cell = $script:rows | Where-Object { $_.H_TOP -eq [double]$hv -and $_.LID_SIDE_mm -eq [double]$sd }
    $v = if ($cell -and -not [double]::IsNaN($cell.GPU_peak_C)) { '{0:N2}' -f $cell.GPU_peak_C } else { '---' }
    $line += ("{0,10}" -f $v)
  }
  Write-Host $line
}
Write-Host "done $(Get-Date -Format HH:mm:ss)"
