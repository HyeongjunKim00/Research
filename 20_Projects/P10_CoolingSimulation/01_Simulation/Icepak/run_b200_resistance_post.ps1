# run_b200_resistance_post.ps1  (2026-11-23)
# Re-POST the already-solved 42-cell B200 grid to extract AREA-AVERAGE face
# temperatures + BC heat split (post_resistance.py). NO re-solve: opens each
# solved .aedt, runs the field calculator, exits. Aggregates all cells'
# Export\resistance_profile.csv -> Runs\resistance_raw_grid.csv (wide, 1 row/cell).
# Trigger from the RDP desktop (needs interactive AEDT). Sequential, one AEDT.
$ErrorActionPreference = 'Stop'
$base   = 'E:\0_DSIL_Member\Hyeongjun\Research\20_Projects\P10_CoolingSimulation\01_Simulation\Icepak'
$runs   = Join-Path $base 'Runs'
$exe    = 'C:\Program Files\ANSYS Inc\v261\AnsysEM\ansysedt.exe'
$aedt   = 'B200_2die_8hbm.aedt'
$postsrc= Join-Path $base 'post_resistance.py'
if (-not (Test-Path $exe))     { throw "ansysedt not found: $exe" }
if (-not (Test-Path $postsrc)) { throw "post_resistance.py not found: $postsrc" }

function Wait-Driver([string]$scriptpath, [string]$donefile, [string]$lock, [int]$maxMin) {
  if (Test-Path $donefile) { Remove-Item $donefile -Force }
  Start-Process -FilePath $exe -ArgumentList '-ng','-RunScriptAndExit',"$scriptpath" -NoNewWindow | Out-Null
  $deadline = (Get-Date).AddMinutes($maxMin)
  while (-not (Test-Path $donefile)) {
    Start-Sleep -Seconds 3
    if ((Get-Date) -gt $deadline) { Write-Host "    TIMEOUT $(Split-Path $donefile -Leaf)"; return }
  }
  $t2 = (Get-Date).AddMinutes(2)
  while ((Test-Path $lock) -and ((Get-Date) -lt $t2)) { Start-Sleep -Seconds 2 }
  Start-Sleep -Seconds 2
}

$cells = Get-ChildItem $runs -Directory -Filter 'B200_H*' | Sort-Object Name
Write-Host ("RESISTANCE POST: {0} cells" -f $cells.Count)
$force = ($args -contains '-force')

foreach ($c in $cells) {
  $m   = Join-Path $c.FullName 'Model'
  $ex  = Join-Path $c.FullName 'Export'
  $prof= Join-Path $ex 'resistance_profile.csv'
  $aedtfile = Join-Path $m $aedt
  if (-not (Test-Path $aedtfile)) { Write-Host ("  SKIP {0}: no .aedt" -f $c.Name); continue }
  if ((Test-Path $prof) -and (-not $force)) { Write-Host ("  SKIP {0}: already extracted" -f $c.Name); continue }
  Write-Host ("########## {0}  {1} ##########" -f $c.Name, (Get-Date -Format HH:mm:ss))
  Copy-Item $postsrc (Join-Path $m 'post_resistance.py') -Force
  $lock = Join-Path $m ($aedt + '.lock')
  Wait-Driver (Join-Path $m 'post_resistance.py') (Join-Path $ex 'post_resistance_done.txt') $lock 10
  if (Test-Path $prof) {
    $kv = @{}; Import-Csv $prof | ForEach-Object { $kv[$_.key] = $_.value }
    Write-Host ("    Q_top={0} Q_bot={1} sum={2}  Tlidtop={3}" -f $kv['Q_top_W'],$kv['Q_bot_W'],$kv['Q_sum_W'],$kv['Tbar_lidtop_full'])
  } else { Write-Host "    !! no resistance_profile.csv" }
}

# ---- aggregate all cells into one wide CSV --------------------------------
$all = @()
$keys = New-Object System.Collections.Specialized.OrderedDictionary
foreach ($c in $cells) {
  $prof = Join-Path $c.FullName 'Export\resistance_profile.csv'
  if (-not (Test-Path $prof)) { continue }
  $kv = [ordered]@{}
  Import-Csv $prof | ForEach-Object { $kv[$_.key] = $_.value; if (-not $keys.Contains($_.key)) { $keys.Add($_.key, $true) } }
  $all += [pscustomobject]$kv
}
$cols = @($keys.Keys)
$agg = Join-Path $runs 'resistance_raw_grid.csv'
$all | Select-Object $cols | Export-Csv -Path $agg -NoTypeInformation -Encoding UTF8
Write-Host ""; Write-Host ("aggregated {0} cells -> {1}" -f $all.Count, $agg)
