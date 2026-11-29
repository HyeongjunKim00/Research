B200 heat-spreader thickness sweep
==================================
Author: Hyeongjun Kim   Date: 2026-11-17

MODEL
-----
B200-scale 2.5D package, built & solved in Ansys Icepak (AEDT 2026 R1):
  * 2 GPU dies 25 x 32 mm (side by side) + 8 HBM3e (10.975 sq, 8-high, 2 per
    GPU 25mm face, above/below each die).
  * package 75 x 75, heat spreader (lid) 60.3 x 64.95 (= active 50.3x54.95 + 10
    each dim; smaller than the package), Cu k=400.
  * TIM compliant polymer k=8 W/mK everywhere: TIM1 zone BLT GPU 100 / HBM 300 um
    (GPU die made 200 um taller so one flat lid gives both BLTs; no pedestal),
    TIM2 (lid<->cold plate) 100 um, k=8.
  * bottom ADIABATIC, cold-plate HTC = 15000 W/m2K on the lid/TIM2 top.
  * power ~972 W: GPU 414 W/die x2 (background + hotspots) + HBM 18 W/stack
    (base 6 + 8 x 1.5) x8 = 144 W.
Runs: Runs/B200_T<um>um ; build (b200_2die_8hbm.py in AEDT) -> solve
(driver_2) -> post (driver_3 + post_hotcolumn). Sweep: run_b200_lid_sweep.ps1.

DATA (lid thickness 0.1 ... 5 mm)
  GPU_peak [C]: 86.95 84.94 82.56 79.53 76.31 74.73 73.93 73.57  (object Tmax)
  HBM_peak [C]: 49.74 49.77 50.26 51.20 52.53 53.55 54.44 55.24
  hot-column at GPU hotspot, patch-averaged 1x1 mm:
    GPU die-top [C] : 79.85 ... 66.08
    TIM_GPU drop[C] :  8.74 ...  10.67   (0.1mm TIM, k=8; ~const, slight rise)
    lid vert drop[C]:  0.17 ...   7.10   (HeatSpreader t/kA; grows with t)
    lid-top T  [C]  : 70.76 ...  48.09   (spreading: collapses with t)

PANEL (a) GPU & HBM peak vs lid thickness
  GPU peak falls MONOTONICALLY 84.5 -> 69.3 C and saturates (slope -3.6 C/mm near
  1-2 mm down to -0.9 C/mm at 4-5 mm). No U-turn within 5 mm: at weak cooling
  (HTC 15000) the convection/spreading resistance dominates the lid's own vertical
  penalty, so a thicker spreader keeps helping (diminishing returns). HBM peak
  rises slightly (48.3 -> 50.8) as the spreader redistributes a little more heat
  through the cooler HBM path. Optimal thickness is >= 5 mm (not reached here).

PANEL (b) GPU hot-column decomposition (die-top rise above 20 C)
  Stacked: TIM_GPU (grey, ~const ~10 C) + HeatSpreader vertical (red, 0.2 -> 6.9 C,
  = t/kA) + lid-top -> ambient (blue, = lid_top - 20, COLLAPSES 48 -> 24 C).
  The GROWING red (lid penalty) is far outweighed by the SHRINKING blue (spreading
  + convection), so the total (GPU die-top) drops. This is the spreading trade-off
  made visible with measured temperatures.

NOTES
-----
* GPU die-top (hot-column, e.g. 77.4 at 0.1mm) < GPU_peak (object Tmax 84.5): the
  object peak is the BEOL hotspot DEEPER in the die; the die-top is above the
  carrier. The ~7 C gap is the die-internal drop (BEOL -> carrier top).
* TIM_GPU drop ~10 C (not 0.1mm*q"/k alone) because the GPU flux is concentrated;
  the constriction adds to the 1D part.
* This is the B200 model line (separate from the IEDM 1-GPU-4-HBM reproduction).

FILES: b200_lid_sweep.png/.svg, .csv (peaks + hot-column per thickness),
plot_b200_lid_sweep.py.

CSV COLUMN GLOSSARY (b200_lid_sweep.csv) -- for Origin
  lid_thickness_mm          : heat-spreader (lid) thickness
  GPU_peak_C / HBM_peak_C   : object-max peak temperature (hottest cell)
  T_GPU_dietop_C            : GPU die-top temperature (hot-column, patch avg)
  dT_in_TIM_GPU_C           : drop ACROSS the GPU TIM1 block (0.1 mm, k=8)
  dT_in_HeatSpreader_C      : vertical drop ACROSS the Cu heat spreader (t/kA)
  T_HeatSpreader_top_C      : heat-spreader top-surface temperature
  dT_TIM2_plus_convection_C : spreader top -> coolant (TIM2 + convection/spread)
  NOTE: dT_in_TIM_GPU + dT_in_HeatSpreader + dT_TIM2_plus_convection
        = T_GPU_dietop - 20 C  (stack these 3 for a per-block stacked bar).
