B200 heat-spreader optimal-thickness trade-off (GPU)
====================================================
Author: Hyeongjun Kim   Date: 2026-11-17

Two resistances vs lid thickness at the GPU hot column (HTC 15000, lid 60.3x64.95,
TIM k=8, ~972 W, coolant 20 C), lid 0.25 ... 16 mm:
  R_lid+TIM2       = (dT_HeatSpreader + dT_TIM2)/Q   -> INCREASES (lid t/kA)
  R_ColdPlate/Conv = (T_TIM2_top - 20)/Q            -> DECREASES (spreading
                      enlarges the effective cold-plate area)

DATA (K/W ; dT in C)
  lid[mm]  R_lid+TIM2   R_conv      dT_lid+TIM2  dT_conv
  0.25     0.00815      0.04160     7.92         40.44
  0.5      0.00805      0.03872     7.82         37.64
  1        0.00818      0.03492     7.95         33.94
  2        0.00891      0.03042     8.66         29.57
  4        0.01083      0.02580    10.53         25.08
  8        0.01465      0.02170    14.24         21.09
  12       0.01815      0.01986    17.64         19.30
  16       0.02137      0.01882    20.77         18.29

FINDINGS
  * The two curves CROSS at ~13.6 mm (captured by the 12 & 16 mm runs): below it
    convection dominates (spreader keeps helping), above it the lid's own vertical
    resistance dominates.
  * The GPU PEAK bottoms out EARLIER, ~8 mm (73.8 C), then rises (12 mm 75.5,
    16 mm 77.6) -- see P10_B200_lid_sweep. The peak optimum (~8 mm) is where the
    MARGINAL rates balance (total R minimized); it precedes the absolute-curve
    crossing (~13.6 mm). Both are shown on the plot.
  * So at HTC 15000 the practical optimal spreader is ~8 mm; thicker hurts.
    (12-16 mm Cu is unrealistically thick -- parametric range to expose the optimum.)

FILES: b200_Rconv.png/.svg, b200_Rconv.csv (R & dT for both terms per thickness),
plot_b200_Rconv.py.
