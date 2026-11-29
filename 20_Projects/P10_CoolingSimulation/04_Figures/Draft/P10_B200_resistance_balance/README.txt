B200: does the heat spreader pay off? (resistance balance vs lidless)
====================================================================
Author: Hyeongjun Kim   Date: 2026-11-17

The 김성주-deck framework, from B200 data (HTC 15000, lid 60.3x64.95, ~972 W,
coolant 20 C). A spreader helps only when the convection resistance it REMOVES
(by spreading heat over more cold-plate area) exceeds the conduction resistance
it ADDS (lid + TIM2):
    GPU_lided - GPU_lidless = [added lid+TIM2] - [convection reduction]

HOW EACH TERM IS GOT (all in deg C = R x 972 W; /972 for K/W)
  added_dT          = dT across HeatSpreader + dT across TIM2   (hot column, measured)
  net_dT            = GPU_peak_lided - GPU_peak_lidless(82.19)  (measured)
  conv_reduction_dT = added_dT - net_dT                         (back-out)
  net_benefit       = conv_reduction - added = GPU_lidless - GPU_lided
  Assumes GPU-TIM & die-internal drops equal lided vs lidless; net is anchored to
  the measured peaks (self-consistent), only the split uses that assumption.

DATA (lid thickness 0.25 .. 8 mm)
  added_dT          : 7.92 7.82 7.95  8.66 10.53 14.24   (grows: lid t/kA + TIM2)
  conv_reduction_dT : 5.26 7.52 10.65 14.56 18.81 22.60  (grows: more spreading)
  net_benefit       : -2.66 -0.30 +2.70 +5.90 +8.28 +8.36

FINDINGS
  * Crossover ~0.5-0.6 mm: below it the lid ADDS more than it removes -> a thin
    lid is WORSE than no lid (net < 0). This is the deck inequality failing.
  * Above ~1 mm the lid clearly helps; benefit saturates at ~+8.3 C by 4-8 mm
    (convection reduction keeps growing but so does the lid's own vertical
    penalty, so the net flattens).
  * At HTC 15000 there is no U-turn within 8 mm (benefit never falls again), but
    it is essentially flat past 4 mm -> practical optimum ~4 mm.
  * (GPU only. HBM is always better lidless -- see P10_B200_lid_sweep.)

FILES: b200_resistance_balance.png/.svg, .csv (added / conv_reduction / net per
thickness), plot_b200_resistance_balance.py.
