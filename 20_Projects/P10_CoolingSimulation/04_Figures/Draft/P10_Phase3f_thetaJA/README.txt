Phase 3f (theta_JA view) | junction-to-ambient resistance, GPU and HBM
=====================================================================
Author: Hyeongjun Kim   Date: 2026-11-12

WHAT
----
theta_JA of the GPU and of the HBM over the Phase 3d lid design space
(thickness x scale p), as thermal resistance instead of raw peak temperature.

DEFINITION  (read this - normalization matters)
-----------------------------------------------
Bottom is adiabatic -> ALL module power P_total = 574 W (GPU 414 + 4x40 W HBM)
leaves through the top. For each junction:
    theta_JA = (T_junction - 20 C) / P_total ,   P_total = 574 W
Because the model is linear and ambient fixed, theta_JA is POWER-INDEPENDENT
(same number at x1, x1.5, x2 ... power) - a pure design metric.

Why total power, not P_GPU alone: the GPU junction is heated by its own 414 W
AND by the HBM's 160 W through thermal coupling. Dividing (T_GPU-20) by 414 W
would blame HBM-driven heating on the GPU and overstate its theta. Normalizing
both junctions by the full 574 W is the honest single-number choice here.
(The CSV also lists theta_JA_GPU_per414 if the datasheet P_GPU convention is
wanted - but note the coupling caveat below.)

CAVEAT - rigorous separation needs more runs
--------------------------------------------
The clean physics is a 2x2 coupling matrix:
    [T_GPU-20]   [th_GG  th_GH] [P_GPU]
    [T_HBM-20] = [th_HG  th_HH] [P_HBM]
Self (th_GG, th_HH) vs mutual (th_GH, th_HG) terms can only be separated with
runs at DIFFERENT GPU:HBM power ratios (e.g. GPU-only and HBM-only). All current
runs use one fixed 414:160 ratio, so they yield only the lumped theta_JA above.
Add GPU-only / HBM-only decomposition runs to get the full matrix if needed.

KEY NUMBERS (per 574 W)
-----------------------
GPU theta_JA : 0.0898 (best, 4mm p=1.0 Run_089) .. 0.1024 (worst, 0.25mm p=0) K/W
HBM theta_JA : 0.0667 .. 0.0792 K/W
GPU improves monotonically with thicker+larger lid; HBM barely moves except at
p=0 (small lid), where thick lids run hotter HBM (back-heating) - see Phase 3e.

FILES
-----
  phase3f_thetaJA.png / .svg   two panels: (a) GPU theta_JA, (b) HBM theta_JA,
                               each vs p, one line per lid thickness.
  phase3f_thetaJA.csv          thk, p, GPU_peak, HBM_base, theta_GPU/574,
                               theta_HBM/574, theta_GPU/414 (alt convention).
  plot_phase3f_thetaJA.py      self-contained; Origin-replottable from the CSV.

Data source: Phase 3d nominal (574 W) peaks, Run_060..089, adiabatic bottom, BG39.
