Per-layer temperature drop vs lid thickness - Phase 3d p=0 (Run_060/066/072/078/084)
===================================================================================
Line graph: X = lid thickness {0.25,0.5,1,2,4} mm, Y = temperature. One line per
layer on the vertical heat path (GPU junction peak > GPU carrier > TIM1 > Lid
bottom > TIM2/convection surface); ambient 20C floor. The GAP between two adjacent
lines = the dT across that layer -> shows where each thickness loses its heat.
Panel B plots those per-layer dT directly vs thickness.

SOURCE: object_temperatures.csv exported by the AEDT post step per run (per-object
Tmax/Tmin). Layer value = object Tmax on the hot column. Tmax locations can differ
laterally between layers, so this is the standard ~1D hot-column approximation
(same method as the Phase 3c bottleneck dT-budget). p=0 chosen: lid 54x24 covers
the HBMs (HBM ~60C) so there is NO HBM back-heating confound.

NUMBERS (Tmax, C):
  thk    GPUpk  Carr   TIM1   Lid    TIM2   | dT_lid  dT_conv
  0.25   78.77  77.64  71.88  52.72  52.19 |   0.53  32.19
  0.5    78.04  76.91  71.08  51.52  50.47 |   1.05  30.47
  1.0    77.38  76.24  70.36  50.45  48.41 |   2.04  28.41
  2.0    77.18  76.04  70.12  49.93  46.06 |   3.87  26.06
  4.0    78.18  77.04  71.10  50.71  43.57 |   7.13  23.57

WHAT THE GRAPH SHOWS:
- Lid-vertical dT (Lid bottom -> TIM2) OPENS with thickness: 0.53,1.05,2.04,3.87,
  7.13 C -- ~doubles per thickness doubling => vertical resistance t/kA LINEAR in t.
- TIM2+convection dT (TIM2 -> ambient) SHRINKS: 32.19,30.47,28.41,26.06,23.57 C --
  thicker lid spreads heat over more of the 54x24 convection area (spreading gain).
- GPU junction (top line) is U-shaped, min at 2mm: below 2mm the shrinking
  convection dT wins; above 2mm the growing lid-vertical dT wins -> peak rises again.
- TIM1 band (~20C) is the single biggest drop and is ~thickness-independent (the
  known bottleneck); GPU die / carrier bands are small and flat.

Files: P10_Phase3d_layer_temp_vs_thickness_p0_data.csv, .png/.svg, the 5 source object_temperatures.csv, script.
