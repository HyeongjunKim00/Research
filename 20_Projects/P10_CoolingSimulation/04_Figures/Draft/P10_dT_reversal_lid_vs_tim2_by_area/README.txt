Lid vs TIM2 heat-drop reversal with lid AREA (footprint scale p)
===============================================================
Author: Hyeongjun Kim   Date: 2026-11-12

WHAT
----
Whether a THICKER lid helps or hurts depends on how much AREA it has to spread
into. This decomposes the GPU-peak difference between a 4 mm (thick) and a 2 mm
(thin-ish) lid, as lid scale p grows, into the two competing heat drops and shows
where their balance REVERSES.

SOURCE
------
Phase 3d, full-cover footprint 54(1+p) x 24(1+p), adiabatic bottom, BG39, 574 W.
Per-layer Tmax on the hot column from each run's object_temperatures.csv
(retrieved 2026-11-12, all simulation-extracted):
  2 mm : Run_078 / 079 / 080 / 081 / 082 / 083   (p = 0 .. 1.0)
  4 mm : Run_084 / 085 / 086 / 087 / 088 / 089   (p = 0 .. 1.0)

TWO COMPETING DROPS  (defined as 4 mm minus 2 mm)
-------------------------------------------------
  lid penalty   = dT_lid(4mm) - dT_lid(2mm),   dT_lid = Tmax(Lid)-Tmax(TIM2)
                  -> the extra vertical conduction drop the thick lid adds.
  spreading gain= dT_TIM2c(4mm) - dT_TIM2c(2mm), dT_TIM2c = Tmax(TIM2)-20
                  -> the reduced TIM2+convection drop because the thick lid
                     spreads heat over more cold-plate area.
  net           = GPU_peak(4mm) - GPU_peak(2mm)  (~ penalty + gain + small TIM1 term)

NUMBERS (4mm - 2mm), p = 0 .. 1.0
  lid penalty  : +3.27 +2.95 +2.82 +2.76 +2.71 +2.68   (~flat, area-independent)
  spreading gain: -2.49 -3.36 -3.92 -4.28 -4.49 -4.61   (grows with area)
  net = dGPU   : +1.00 -0.08 -0.81 -1.24 -1.51 -1.68

READING
-------
(a) At p=0 (small lid 54x24) the 4 mm lid is ~1 C HOTTER than 2 mm: its vertical
    penalty beats its spreading gain (the small lid can't spread). As p grows the
    lines CROSS at p~0.19 and the 4 mm lid becomes the better one.
(b) The lid penalty stays ~+2.9 C regardless of area, but the spreading gain
    keeps growing (more area to spread into). Net flips negative at p~0.19 = the
    REVERSAL: beyond that area, the thick lid's spreading advantage outweighs its
    vertical penalty.

TAKEAWAY: a thick heat spreader only pays off once it has enough footprint. On a
small lid it is counterproductive; give it area and it wins. (Companion to the
thickness-swept reversal in P10_dT_reversal_lid_vs_tim2/, which is the p=0 cut.)

FILES
-----
  dT_reversal_lid_vs_tim2_by_area.png / .svg   (a) GPU-peak crossover,
                                               (b) penalty vs gain, net sign flip.
  dT_reversal_lid_vs_tim2_by_area.csv          per-p layer drops + decomposition.
  plot_dT_reversal_lid_vs_tim2_by_area.py      self-contained; Origin-replottable.
