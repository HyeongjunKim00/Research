# build_vsdx_via_visio.ps1
# Build a NATIVE .vsdx by driving the installed Visio engine over COM, from the
# shape model in structure_shapes.json. Visio's own object model guarantees a
# valid file (no hand-rolled OPC schema). Hyeongjun, 2026-11-18.
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$json = Get-Content -Raw -Encoding UTF8 (Join-Path $here "structure_shapes.json") | ConvertFrom-Json
$out  = Join-Path ([Environment]::GetFolderPath("Desktop")) "HBM_GPU_2p5D_structure.vsdx"
if (Test-Path $out) { Remove-Item $out -Force }

$PH = [double]$json.page_h_in
$PW = [double]$json.page_w_in
$sc = [double]$json.scale

function HexRGB([string]$hex) {
  if ([string]::IsNullOrWhiteSpace($hex)) { return "RGB(255,255,255)" }
  $hex = $hex.Trim().TrimStart('#')
  if ($hex.Length -lt 6) { return "RGB(255,255,255)" }
  $r = [Convert]::ToInt32($hex.Substring(0,2),16)
  $g = [Convert]::ToInt32($hex.Substring(2,2),16)
  $bl = [Convert]::ToInt32($hex.Substring(4,2),16)
  return "RGB($r,$g,$bl)"
}

$visio = New-Object -ComObject Visio.InvisibleApp
$visio.AlertResponse = 7                # auto-dismiss dialogs (prevents Quit hangs/zombies)
try {
  $doc = $visio.Documents.Add("")      # blank drawing, no template -> plain shapes
  $alignMap = @{ "left"=0; "center"=1; "right"=2 }
  $valignMap = @{ "top"=0; "middle"=1; "bottom"=2 }

  for ($pi = 0; $pi -lt $json.pages.Count; $pi++) {
    $pg = $json.pages[$pi]
    if ($pi -eq 0) { $page = $doc.Pages.Item(1) } else { $page = $doc.Pages.Add() }
    $page.NameU = $pg.name
    $page.Name  = $pg.name
    $page.PageSheet.CellsU("PageWidth").FormulaU  = "$PW in"
    $page.PageSheet.CellsU("PageHeight").FormulaU = "$PH in"

    $si = 0
    foreach ($b in $pg.boxes) {
      $si++
      try {
      # NOTE: PowerShell variable names are CASE-INSENSITIVE, so a coordinate
      # named $B would alias $b (the box object) and clobber it -> every later
      # $b.fill/.stroke/.text read returns null -> white, borderless, textless
      # shapes. That was the "white vsdx" bug. Keep coords as $cx1..$cy2.
      $cx1 = [double]$b.x * $sc
      $cx2 = ([double]$b.x + [double]$b.w) * $sc
      $cy2 = $PH - ([double]$b.y * $sc)
      $cy1 = $PH - (([double]$b.y + [double]$b.h) * $sc)
      $shp = $page.DrawRectangle($cx1, $cy1, $cx2, $cy2)
      # detach from the document THEME (QuickStyle=100 themed -> 0 explicit),
      # otherwise the theme overrides FillForegnd/Char.Color and renders white.
      foreach ($qc in @("QuickStyleLineColor","QuickStyleFillColor","QuickStyleLineMatrix",
                        "QuickStyleFillMatrix","QuickStyleType","QuickStyleVariation",
                        "QuickStyleShadowColor","QuickStyleFontColor")) {
        $shp.CellsU($qc).FormulaForceU = "0"
      }
      $shp.CellsU("FillForegnd").FormulaForceU = HexRGB $b.fill
      $shp.CellsU("FillPattern").FormulaForceU = "1"
      $shp.CellsU("LineColor").FormulaForceU   = HexRGB $b.stroke
      $shp.CellsU("LineWeight").FormulaForceU  = "1 pt"   # thicker -> clearer layer separation
      $shp.CellsU("LinePattern").FormulaForceU = "1"
      $shp.CellsU("Rounding").FormulaU         = "0"
      $shp.CellsU("VerticalAlign").FormulaU    = [string]$valignMap[[string]$b.valign]
      $shp.CellsU("Char.Color").FormulaForceU  = "RGB(0,0,0)"
      $shp.CellsU("Char.Font").FormulaForceU   = '"맑은 고딕"'   # Korean-capable font
      $shp.CellsU("Char.Size").FormulaForceU   = "$([double]$b.font) pt"
      $shp.CellsU("Char.Style").FormulaForceU  = $(if ([int]$b.bold -eq 1) {"1"} else {"0"})
      $shp.CellsU("Para.HorzAlign").FormulaU    = [string]$alignMap[[string]$b.align]
      if ($b.text -ne "") {
        $shp.Text = ([string]$b.text).Replace("\n", [string][char]10)
      }
      }
      catch {
        throw ("page {0} shape {1} FAILED (fill={2} stroke={3} font={4} align={5}): {6}" -f `
               ($pi+1), $si, $b.fill, $b.stroke, $b.font, $b.align, $_.Exception.Message)
      }
    }
  }
  # in-session render of page 1 to PNG (color/text verification without reopening)
  try {
    $vpng = Join-Path (Split-Path -Parent $out) "HBM_GPU_2p5D_page1_preview.png"
    $doc.Pages.Item(1).Export($vpng)
    Write-Output ("PREVIEW PNG: " + $vpng)
  } catch { Write-Output ("preview export skipped: " + $_.Exception.Message) }
  $doc.SaveAs($out)
  $doc.Close()
  Write-Output ("SAVED: " + $out)
}
finally {
  $visio.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($visio) | Out-Null
}
