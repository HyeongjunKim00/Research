Heat-spreader thermal resistance (optimal thickness & when the spreader wins)
=============================================================================
Author: Hyeongjun Kim   Date: 2026-11-15

IDEA
----
Reframe our sim data in RESISTANCE language (theta = dT / Q, Q = 574 W) to answer,
from our own data, the reviewer / 김성주-deck point: a heat spreader ADDS conduction
resistance (TIM1 + lid) but, by spreading heat over more cold-plate AREA, REDUCES the
convection resistance. So there is an OPTIMAL thickness (a U-shape), and the spreader
only pays off once it has enough area. theta in K/W, referenced to the total module
power 574 W (everything exits the top cold plate).

SOURCE
------
Phase 3d, full-cover lid 54(1+p)x24(1+p), adiabatic bottom, grease TIM2, BG39, 574 W.
hot-column Tmax from object_temperatures.csv:
  0.25 Run_060-065 / 0.5 Run_066-071 / 1 Run_072-077 / 2 Run_078-083 / 4 Run_084-089.
Lidless baseline Run_036_Lidless_BG39v2: GPU 74.83 -> theta_JA = 54.83/574 = 0.0955 K/W.
k_lid = 400 W/mK (copper), confirmed in hbm_gpu_2p5d.py line 106.

PANEL (a) theta_JA vs thickness, p=0 and p=1, with the lidless line
  theta_JA = (GPU_peak - 20) / 574.
  * p=0 (lid same 54x24 footprint, NO added area): every lidded case sits ABOVE the
    lidless line (0.0996-0.1024 > 0.0955). A lid with no area gain only ADDS the
    TIM1+lid+TIM2 stack -> always hurts. The U-shape still exists (min ~2 mm = 0.0996)
    but never beats lidless.
  * p=1 (footprint 2x on each side, big area gain): starts above lidless at 0.25 mm
    (0.1014, still hurts because a thin lid cannot use the area), crosses BELOW lidless
    around 0.5-1 mm, and keeps falling to 0.0898 at 4 mm -> the spreader WINS. The
    optimum is >= 4 mm (not reached in our sweep): more area pushes the optimal
    thickness thicker (consistent with the spreading length lambda = sqrt(k t / h)).

  Headline: an optimal thickness exists, and it MOVES with available area. The deck's
  inequality "R_TIM + R_HS < convection reduction" holds only for a thick-enough lid
  with enough footprint.

PANEL (b) resistance decomposition vs thickness at p=1 (the area-gain case)
  Each bar = theta_JA split into three series that sum to it:
    theta_above (die+TIM1, GPU-Lid)   [grey]  ~ constant overhead (~0.046 K/W)
    theta_lid   (lid vertical, Lid-TIM2)[red]  GROWS with t (t/kA): 0.0009 -> 0.0106
    theta_conv+spread (TIM2-20)        [blue]  SHRINKS with t: 0.055 -> 0.032
  The U-shape / monotone drop is the balance of the GROWING red (lid conduction) and
  the SHRINKING blue (convection, as the thicker lid spreads heat over more area).

NOTES / CAVEATS
---------------
* theta is referenced to TOTAL module power 574 W (GPU 414 + HBM 160), because all of
  it exits the top cold plate; this is the module-level resistance. (A GPU-junction
  theta on 414 W would scale the numbers but not the trends.)
* Bands are differences of per-OBJECT Tmax (GPU/Lid/TIM2 global maxima), so theta_above
  and theta_lid are hot-column proxies, not strict same-xy vertical drops (see the
  lidless field check in P10_budget_vs_area_by_thickness for the rigorous version).
* This is the DATA-ONLY step. Splitting theta_lid into a 1D part (t/kA) and a true
  spreading/constriction part (Muzychka-Culham-Yovanovich model) is the next step and
  needs the analytical model; the h-dependence of the optimum is Phase 4 (Run_200-229).

FILES: spreader_thermal_resistance.png/.svg, .csv (theta_JA + 3 bands, lidless +
p=0 + p=1), plot_spreader_thermal_resistance.py.
