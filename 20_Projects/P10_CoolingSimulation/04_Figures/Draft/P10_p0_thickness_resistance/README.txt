Why a thicker lid has HIGHER resistance at the base footprint (p=0)
==================================================================
Author: Hyeongjun Kim   Date: 2026-11-12

QUESTION
--------
At p=0 (lid = chip size 54x24) the GPU peak is: 0.25mm 78.77, 0.5mm 78.04,
1mm 77.38, 2mm 77.18, 4mm 78.18 C. The 2 mm lid is coolest; the 4 mm lid is
~1 C HOTTER. Why does adding copper thickness raise the resistance here?

ANSWER (two competing effects of thickness)
-------------------------------------------
Heat goes GPU -> TIM1 -> lid -> TIM2 -> cold plate (bottom adiabatic). Making the
lid thicker does two opposite things:
  (+) PENALTY  vertical conduction through the lid, R = t/(k*A): the heat must
      cross more copper thickness. Measured as Lid-TIM2 drop:
        0.53 -> 1.05 -> 2.04 -> 3.87 -> 7.13 C  (doubles each thickness doubling
        = linear t/kA). 2->4 mm costs +3.26 C.
  (-) GAIN     better lateral spreading -> the cold plate area is used more
      evenly -> lower TIM2+convection drop (TIM2-20):
        32.19 -> 30.47 -> 28.41 -> 26.06 -> 23.57 C. 2->4 mm saves -2.49 C.

At p=0 the lid is barely bigger than the die, so there is almost NO area to
spread into -> the spreading gain is small and saturates, while the vertical
penalty keeps growing linearly. Past ~2 mm the penalty wins:
        2->4 mm:  +3.26 (penalty)  -2.49 (gain)  =  net +0.77 C  -> 4 mm hotter.
(The measured GPU-peak step is +1.0 C; the ~0.2 C residual is small TIM1/carrier
shifts.) The other drops are ~constant with thickness: die->TIM1 ~6.9 C and
TIM1 ~20 C (TIM1 is the single biggest, thickness-independent bottleneck).

=> The lid thickness has an OPTIMUM (here 2 mm at p=0). Thinner wastes spreading;
thicker pays vertical resistance it can't recover on this small footprint. Give
the lid more AREA (raise p) and the spreading gain grows, moving the optimum to
thicker lids - at p>=0.2 the 4 mm lid becomes the best (see Phase 3d).

FIGURE
------
(a) Stacked temperature budget (= theta x 574 W) per thickness. Every bar sums to
    GPU_peak-20. The red "lid vertical" segment grows while the blue "TIM2+conv"
    shrinks; total dips to a minimum at 2 mm then rises again at 4 mm.
(b) The two competing terms vs thickness (log2): red penalty rises ~linearly,
    blue gain saturates; GPU peak (black, right axis) is the resulting U-shape,
    minimum at 2 mm, 4 mm back up.

SOURCE: Phase 3d p=0, per-layer Tmax on the hot column from object_temperatures
.csv: 0.25 Run_060 / 0.5 Run_066 / 1.0 Run_072 / 2.0 Run_078 / 4.0 Run_084.
Adiabatic bottom, grease TIM2, BG39, 574 W.

FILES: p0_thickness_resistance.png/.svg, .csv (layer drops + theta_JA/574),
       plot_p0_thickness_resistance.py (self-contained, Origin-replottable).
