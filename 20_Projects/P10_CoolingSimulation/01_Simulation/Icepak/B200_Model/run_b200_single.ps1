# run_b200_single.ps1 - B200 (2 GPU dies + 8 HBM) SINGLE run, no sweep/patch.
# -----------------------------------------------------------------------------
# Runs the b200 model exactly as the .py file currently stands (no lid-thickness
# patch, no lid-geometry validation). Use this for the 12-high DLC config
# (N_DRAM=12, T_AMB=45, TIM2 removed, lid=laminate 75x75).
#   build (b200 script in AEDT) -> solve (driver_2) -> post (driver_3 +
#   post_hotcolumn) -> object_temperatures.csv + hotcolumn_profile.csv.
# Output dir: Runs\B200_12hi_DLC .   Hyeongjun, 2026-11-19.
#
# NOTE: AEDT needs an interactive desktop session. Run this from an RDP /
# console PowerShell on the shuttle, NOT from an ssh (session 0) shell.
$ErrorActionPreference = 'Stop'
$base   = 'E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak'
$model0 = Join-Path $base 'B200_Model'
$ref    = Join-Path $base 'Run_008_Reference'
$runs   = Join-Path $base 'Runs'
$exe    = 'C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe'
$aedt   = 'B200_2die_8hbm.aedt'
$name   = 'B200_12hi_DLC'
$U8   = New-Object System.Text.UTF8Encoding $false
$UTF8 = [System.Text.Encoding]::UTF8
if (-not (Test-Path $exe)) { throw "ansysedt not found: $exe" }
if (-not (Test-Path "$model0\b200_2die_8hbm.py")) { throw "b200 script not found" }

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

$dst = Join-Path $runs $name
Write-Host "########## $name (single run, as-is) $(Get-Date -Format HH:mm:ss) ##########"
if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
$m = "$dst\Model"
Copy-Item "$model0\b200_2die_8hbm.py" "$m\b200_2die_8hbm.py"
Copy-Item "$model0\post_hotcolumn.py" "$m\post_hotcolumn.py" -ErrorAction SilentlyContinue
if (-not (Test-Path "$m\post_hotcolumn.py")) { Copy-Item "$base\post_hotcolumn.py" "$m\post_hotcolumn.py" }
foreach ($d in 'driver_2_solve.py','driver_3_post.py') { Copy-Item "$ref\$d" "$m\$d" }

# --- NO lid-thickness patch, NO lid-geometry validation (single as-is run) ---
# informational echo of key constants so the console shows which config is run
$h = "$m\b200_2die_8hbm.py"
$t = [System.IO.File]::ReadAllText($h, $UTF8)
foreach ($k in 'N_DRAM','T_AMB','H_TOP','T_TIM2','P_DRAM') {
  $mm = [regex]::Match($t, ('(?m)^' + $k + '\s*=\s*[^\r\n#]+'))
  if ($mm.Success) { Write-Host ("  cfg: " + $mm.Value.Trim()) }
}

# patch MODEL path + AEDT filename in the solve/post drivers
foreach ($d in 'driver_2_solve.py','driver_3_post.py') {
  $p = "$m\$d"
  $c = [System.IO.File]::ReadAllText($p, $UTF8)
  $c = $c -replace '(?m)^MODEL = r".*"', ('MODEL = r"' + $m + '"')
  $c = $c -replace '20261104_HBM2p5D_MeshGlobal025\.aedt', $aedt
  [System.IO.File]::WriteAllText($p, $c, $U8)
}

# regenerate geometry CSV (pure-Python dry run; needed by driver_3_post)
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
  $line = ("{0}: GPU_peak={1:N2}  HBM_peak={2:N2}  model_min={3:N2}" -f $name,$gmax,$hmax,$mmin)
  Write-Host "  >>> $line"
  $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
} else {
  Write-Host "  !! $name : no object_temperatures.csv (solve/post failed)"
  foreach ($tb in 'build_traceback.txt','solve_traceback.txt','post_log.txt') {
    if (Test-Path "$dst\Export\$tb") { Write-Host "  -- $tb --"; Get-Content "$dst\Export\$tb" -Raw }
  }
}
Write-Host "done $(Get-Date -Format HH:mm:ss)"
