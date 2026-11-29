# run_b200_htop_thickness.ps1 - B200 Tier-1: cold-plate HTC x lid thickness map.
# -----------------------------------------------------------------------------
# GOAL: find how the optimal heat-spreader thickness moves with cooling strength.
# At weak cooling (low HTC) spreading dominates -> thicker lid keeps helping
# (monotone, as seen at HTC 15000). At strong cooling the lid's own vertical
# penalty (t/kA) should win past some thickness -> a U-shape / optimum appears.
#   HTC [W/m2K] : 5000 / 30000 / 50000 / 100000   (15000 reuse earlier config B)
#   thickness   : 0.25 / 0.5 / 1 / 2 / 3 / 5 mm
#   FIXED: lid 60.3x64.95, bottom adiabatic, TIM1 k=8 (GPU 100/HBM 300 um),
#          TIM2 100 um k=8, HBM 8-high, ~972 W.
# Dirs: Runs/B200_H<htop>_T<um>.  Hyeongjun, 2026-11-17.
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

function Stage-And-Run([string]$name, [string]$htop, [string]$thk) {
  $dst = Join-Path $runs $name
  Write-Host "########## $name (HTC=${htop}  lid=${thk}mm) $(Get-Date -Format HH:mm:ss) ##########"
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
  $m = "$dst\Model"
  Copy-Item "$model0\b200_2die_8hbm.py" "$m\b200_2die_8hbm.py"
  if (Test-Path "$model0\post_hotcolumn.py") { Copy-Item "$model0\post_hotcolumn.py" "$m\post_hotcolumn.py" }
  else { Copy-Item "$base\post_hotcolumn.py" "$m\post_hotcolumn.py" }
  foreach ($d in 'driver_2_solve.py','driver_3_post.py') { Copy-Item "$ref\$d" "$m\$d" }

  $h = "$m\b200_2die_8hbm.py"
  $t = [System.IO.File]::ReadAllText($h, $UTF8)
  $t = $t -replace 'H_TOP(\s*=\s*)15000\.0', ('H_TOP${1}' + $htop + '.0')
  $t = $t -replace 'T_LID(\s*=\s*)3\.000\b', ('T_LID${1}' + $thk)
  [System.IO.File]::WriteAllText($h, $t, $U8)
  if ($t -notmatch ('H_TOP\s*=\s*' + [regex]::Escape($htop) + '\.0')) { throw "$name H_TOP edit failed" }
  if ($t -notmatch ('T_LID\s*=\s*' + [regex]::Escape($thk) + '\b'))   { throw "$name T_LID edit failed" }
  if ($t -notmatch 'LID_W, LID_H = 60\.3, 64\.95')                    { throw "$name lid changed" }

  foreach ($d in 'driver_2_solve.py','driver_3_post.py') {
    $p = "$m\$d"; $c = [System.IO.File]::ReadAllText($p, $UTF8)
    $c = $c -replace '(?m)^MODEL = r".*"', ('MODEL = r"' + $m + '"')
    $c = $c -replace '20261104_HBM2p5D_MeshGlobal025\.aedt', $aedt
    [System.IO.File]::WriteAllText($p, $c, $U8)
  }

  Write-Host "  GEOM  $(Get-Date -Format HH:mm:ss)"
  Push-Location $m; & python b200_2die_8hbm.py *> "$dst\Export\geom_regen.log"; Pop-Location
  if (-not (Select-String -Path "$m\hbm_gpu_2p5d_geometry.csv" -Pattern 'GPU1_hotspot' -Quiet)) {
    throw "$name geometry regen failed"
  }

  $lock = "$m\$aedt.lock"
  Write-Host "  BUILD $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\b200_2die_8hbm.py" "$dst\Export\build_done.txt" $lock 30
  Write-Host "  SOLVE $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_2_solve.py"  "$dst\Export\solve_done.txt" $lock 60
  Write-Host "  POST  $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_3_post.py"   "$dst\Export\post_done.txt"  $lock 20
  Wait-Driver "$m\post_hotcolumn.py" "$dst\Export\post_hotcolumn_done.txt" $lock 15

  $ot = "$dst\Export\object_temperatures.csv"
  if (Test-Path $ot) {
    $rows = Import-Csv $ot | Where-Object { $_.Tmax_C -ne 'nan' }
    $gmax = ($rows | Where-Object { $_.group -eq 'gpu' -or $_.group -eq 'src_gpu' } | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $hmax = ($rows | Where-Object { $_.group -eq 'base' -or $_.group -eq 'dram' -or $_.group -eq 'src_base' } | ForEach-Object { [double]$_.Tmax_C } | Measure-Object -Maximum).Maximum
    $line = ("{0}: GPU_peak={1:N2}  HBM_peak={2:N2}  (HTC={3} lid={4}mm)" -f $name,$gmax,$hmax,$htop,$thk)
    Write-Host "  >>> $line"; $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
  } else { Write-Host "  !! $name : no object_temperatures.csv" }
}

# ---- sweep: HTC (outer) x thickness (inner) --------------------------------
$HTOPS = @('5000','30000','50000','100000')      # 15000 = reuse earlier config B
$THKS  = @(@('0.250','T250um'),@('0.500','T500um'),@('1.000','T1000um'),
           @('2.000','T2000um'),@('4.000','T4000um'),@('8.000','T8000um'))
foreach ($ht in $HTOPS) {
  foreach ($tk in $THKS) { Stage-And-Run ("B200_H{0}_{1}" -f $ht, $tk[1]) $ht $tk[0] }
}

# ---- summary matrix -------------------------------------------------------
Write-Host ""
Write-Host "===== B200 GPU peak [C] : rows=HTC, cols=lid thickness (lid 60x65, adiabatic) ====="
Write-Host ("  {0,-8} {1,8} {2,8} {3,8} {4,8} {5,8} {6,8}" -f 'HTC','0.25','0.5','1.0','2.0','4.0','8.0')
foreach ($ht in $HTOPS) {
  $vals = @()
  foreach ($tk in $THKS) {
    $sf = Join-Path $runs ("B200_H{0}_{1}\Export\summary_quick.txt" -f $ht, $tk[1])
    if (Test-Path $sf) {
      $s = Get-Content $sf -Raw
      if ($s -match 'GPU_peak=([0-9.]+)') { $vals += ('{0,8:N2}' -f [double]$Matches[1]) } else { $vals += '{0,8}' -f 'NaN' }
    } else { $vals += '{0,8}' -f '---' }
  }
  Write-Host ("  {0,-8} {1} {2} {3} {4} {5} {6}" -f $ht, $vals[0],$vals[1],$vals[2],$vals[3],$vals[4],$vals[5])
}
Write-Host "done $(Get-Date -Format HH:mm:ss)"
