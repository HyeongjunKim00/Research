Phase 3f  |  Maximum sustainable module power (analytic, no power sweep)
=======================================================================
Author: Hyeongjun Kim   Date: 2026-11-12   Tool: Ansys Icepak (AEDT 2026 R1)

WHAT THIS IS
------------
For every full-cover lid design in Phase 3d (Run_060..089) this computes the
maximum total module power the package can carry before the first device hits
its junction-temperature limit, then plots it over the lid design space.

WHY NO POWER SWEEP WAS NEEDED
-----------------------------
The model is conduction + convection with constant k, constant h (h_top=30000),
fixed ambient 20 C -> it is LINEAR: (T - 20) is proportional to total power.
This was verified directly (not assumed):
  Run_150_P1X (574 W)  vs  Run_151_P2X (1148 W, everything x2)
    GPU : (T-20) 52.07 -> 104.13   ratio 2.000
    HBM : (T-20) 38.56 ->  77.12   ratio 2.000      [A: sim-measured, 2026-11-12]
So for any nominal (574 W) run, power scales analytically to the limit.

METHOD (per design)
-------------------
  nominal P0 = 574 W  (P_GPU 414 + 4 x 40 W HBM stacks)
  GPU limit  95 C ->  m_G = (95-20) / (GPU_peak_nom - 20)
  HBM limit  85 C ->  m_H = (85-20) / (HBM_base_nom - 20)
  P_max   = min(m_G, m_H) * 574 W
  limiter = GPU if m_G < m_H else HBM
Junction limits are datasheet-class values (GPU 95 C, DRAM/HBM 85 C); they are
inputs, NOT swept.  Inputs GPU_peak_nom / HBM_base_nom come from each run's
Export/summary_quick.txt (real simulation extraction).

KEY RESULT
----------
* ALL 30 designs are GPU-limited. HBM(85 C) is never the bottleneck here, so
  P_max is just a monotone rescaling of the GPU peak -> lower GPU_peak = more
  headroom.  (If a future design pushes HBM hotter, the limiter would switch.)
* Best = Run_089 (lid 4.0 mm, p=1.0, foot 108x48 mm): P_max = 835 W = 1.455 x
  nominal. Worst = Run_060 (0.25 mm, p=0): 732 W = 1.276 x.
* Spread across the whole space is modest (732-835 W, ~14%): the TIM1 ~20 C drop
  (thickness-independent) caps how much any lid change can help.

DESIGN SPACE (axes)
-------------------
  lid thickness t : 0.25 / 0.5 / 1.0 / 2.0 / 4.0 mm
  lid scale     p : 0 / 0.2 / 0.4 / 0.6 / 0.8 / 1.0 ; footprint 54(1+p)x24(1+p)
  bottom adiabatic (COOL_BOTTOM=False), TIM2 grease 40um k=5.2, BG same as 3d.

FILES
-----
  phase3f_maxpower.png / .svg   two-panel figure
      (a) P_max vs p, one line per lid thickness
      (b) P_max [W] grid over thickness x p, cell shows P_max and limiter (L)
  phase3f_maxpower.csv          per-design: run, t, p, GPU_peak_nom, HBM_base_nom,
                                m_GPU, m_HBM, P_max_W, P_max_over_nominal, limiter
  plot_phase3f_maxpower.py      self-contained; embeds the 30 nominal data points
                                (Origin re-plottable from the CSV).

TO RE-PLOT / CHANGE LIMITS
--------------------------
Edit GPU_LIM / HBM_LIM (or P0) at the top of plot_phase3f_maxpower.py and rerun:
  python plot_phase3f_maxpower.py
To re-plot in Origin, import phase3f_maxpower.csv directly.

CAVEAT
------
Linear extrapolation assumes k, h, ambient stay constant up to the limit temp.
Real material k(T) and any boiling/flow-regime change are NOT captured; treat
P_max as a first-order ceiling for this constant-property model.
