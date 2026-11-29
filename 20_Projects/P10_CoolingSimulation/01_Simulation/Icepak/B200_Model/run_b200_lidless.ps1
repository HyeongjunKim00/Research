# run_b200_lidless.ps1 - B200 LIDLESS baseline (one run).
# -----------------------------------------------------------------------------
# No heat spreader, no TIM2: the cold plate sits directly on the TIM1 tops.
# Same everything else as the lid sweep config B (HTC 15000, adiabatic bottom,
# TIM1 k=8 GPU 100/HBM 300 um, ~972 W). Gives the GPU/HBM peak to overlay as a
# reference line on the lid-thickness sweep.  Dir: Runs/B200_lidless.
# Hyeongjun, 2026-11-17.
$ErrorActionPreference = 'Stop'
$base   = 'E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak'
$model0 = Join-Path $base 'B200_Model'
$ref    = Join-Path $base 'Run_008_Reference'
$runs   = Join-Path $base 'Runs'
$exe    = 'C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe'
$aedt   = 'B200_2die_8hbm.aedt'
$U8   = New-Object System.Text.UTF8Encoding $false
$UTF8 = [System.Text.Encoding]::UTF8

function Wait-Driver([string]$s, [string]$done, [string]$lock, [int]$max) {
  if (Test-Path $done) { Remove-Item $done -Force }
  Start-Process -FilePath $exe -ArgumentList '-ng','-RunScriptAndExit',"$s" -NoNewWindow | Out-Null
  $dl = (Get-Date).AddMinutes($max)
  while (-not (Test-Path $done)) { Start-Sleep 3; if ((Get-Date) -gt $dl) { Write-Host "    TIMEOUT $(Split-Path $done -Leaf)"; return } }
  $t2=(Get-Date).AddMinutes(3); while ((Test-Path $lock) -and ((Get-Date) -lt $t2)) { Start-Sleep 2 }
  Start-Sleep 2
}

$name = 'B200_lidless'
$dst = Join-Path $runs $name
Write-Host "########## $name (no lid / no TIM2, cold plate on TIM1, HTC 15000) $(Get-Date -Format HH:mm:ss) ##########"
if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
New-Item -ItemType Directory -Path "$dst\Model","$dst\Export" | Out-Null
$m = "$dst\Model"
Copy-Item "$model0\b200_2die_8hbm.py" "$m\b200_2die_8hbm.py"
foreach ($d in 'driver_2_solve.py','driver_3_post.py') { Copy-Item "$ref\$d" "$m\$d" }

$h = "$m\b200_2die_8hbm.py"
$t = [System.IO.File]::ReadAllText($h, $UTF8)
$t = $t -replace 'LIDLESS(\s*=\s*)False', ('LIDLESS${1}True ')
[System.IO.File]::WriteAllText($h, $t, $U8)
if ($t -notmatch 'LIDLESS\s*=\s*True') { throw "LIDLESS edit failed" }
if ($t -notmatch 'H_TOP\s*=\s*15000\.0') { throw "H_TOP not 15000" }

foreach ($d in 'driver_2_solve.py','driver_3_post.py') {
  $p="$m\$d"; $c=[System.IO.File]::ReadAllText($p,$UTF8)
  $c=$c -replace '(?m)^MODEL = r".*"', ('MODEL = r"'+$m+'"')
  $c=$c -replace '20261104_HBM2p5D_MeshGlobal025\.aedt', $aedt
  [System.IO.File]::WriteAllText($p,$c,$U8)
}

Write-Host "  GEOM  $(Get-Date -Format HH:mm:ss)"
Push-Location $m; & python b200_2die_8hbm.py *> "$dst\Export\geom_regen.log"; Pop-Location

$lock="$m\$aedt.lock"
Write-Host "  BUILD $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\b200_2die_8hbm.py" "$dst\Export\build_done.txt" $lock 30
Write-Host "  SOLVE $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_2_solve.py"  "$dst\Export\solve_done.txt" $lock 60
Write-Host "  POST  $(Get-Date -Format HH:mm:ss)"; Wait-Driver "$m\driver_3_post.py"   "$dst\Export\post_done.txt"  $lock 20

$ot="$dst\Export\object_temperatures.csv"
if (Test-Path $ot) {
  $rows = Import-Csv $ot | Where-Object { $_.Tmax_C -ne 'nan' }
  $gmax=($rows|Where-Object{$_.group -eq 'gpu' -or $_.group -eq 'src_gpu'}|ForEach-Object{[double]$_.Tmax_C}|Measure-Object -Maximum).Maximum
  $hmax=($rows|Where-Object{$_.group -eq 'base' -or $_.group -eq 'dram' -or $_.group -eq 'src_base'}|ForEach-Object{[double]$_.Tmax_C}|Measure-Object -Maximum).Maximum
  $line=("{0}: GPU_peak={1:N2}  HBM_peak={2:N2}  (lidless, HTC 15000)" -f $name,$gmax,$hmax)
  Write-Host "  >>> $line"; $line | Out-File -Encoding UTF8 "$dst\Export\summary_quick.txt"
} else { Write-Host "  !! no object_temperatures.csv"; Get-Content "$dst\Export\solve_traceback.txt" -Raw -ErrorAction SilentlyContinue }
Write-Host "done $(Get-Date -Format HH:mm:ss)"
