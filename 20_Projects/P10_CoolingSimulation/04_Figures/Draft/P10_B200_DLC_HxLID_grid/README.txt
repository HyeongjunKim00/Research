B200 12-high DLC — H_TOP x lid-thickness grid (42 cells)
========================================================
Generated 2026-11-19. Supersedes the earlier 15-cell (3 H x 5 lid) bundle.

WHAT THIS STUDY IS FOR
----------------------
Design guidance: in a DLC (direct-liquid-cooled) 2.5D HBM-GPU package, WHEN does a
thicker lid / heat spreader help and when does it hurt — as a function of cooling
strength (cold-plate HTC) and the GPU-vs-HBM thermal bottleneck. The open
literature has lid/lidless and lid-thickness DOEs separately but no unified
lid x HTC x power regime map for a modern GPU/HBM 2.5D stack (see Research_Log
2026-11-18 lid literature survey). This grid fills that gap.

MODEL / CONDITIONS
------------------
- Model: b200_2die_8hbm.py — 2 GPU dies + 8 HBM stacks on Si interposer, laminate 75x75.
- Power: 2 x 414 W GPU + 8 x 30 W HBM = 1068 W (per-die breakdown in the .xlsx "Power" sheet).
- Cooling: DLC cold-plate HTC H_TOP applied directly on the lid top (NO TIM2);
  H_BOTTOM = 200 W/m2K; T_amb = 45 C. Icepak conduction-only, AEDT 2026R1.
- Swept: H_TOP in {1000, 5000, 10000, 15000, 30000, 50000} W/m2K
         lid  in {0.5, 1, 2, 4, 8, 12, 16} mm   -> 6 x 7 = 42 cells.
- Peak defs: GPU_peak = max Tmax over {gpu, src_gpu};
             HBM_peak = max Tmax over {base, dram, src_base}.

FILES
-----
grid_HxLID.csv .................. source data, 42 rows (from each cell's Export/object_temperatures.csv)
B200_DLC_HxLID_grid_42cells_2026-11-19.xlsx
    Conditions .................. run/BC summary
    Power ....................... per-die / per-stack power breakdown, total = 1068 W (formulas)
    Grid ........................ 42 rows: H, lid, GPU_peak, HBM_peak, package_peak(=MAX), limiter(=IF), model_min
    GPU_matrix / HBM_matrix ..... lid(rows) x H(cols) peak tables + native Excel line chart (per-H thickness curves)
fig1_peak_vs_thickness_perH.(png/svg) .... GPU & HBM peak vs lid thickness, one curve per H (log-x)
fig2_smallmultiples_perH.(png/svg) ....... one panel per H: GPU/HBM/package peak vs thickness, optimum lid marked
fig3_packagepeak_heatmap.(png/svg) ....... package peak = max(GPU,HBM) over H x lid; green box = per-H optimum lid; G/H limiter
plot_dlc_grid_42.py ...................... regenerates the three figures from grid_HxLID.csv
build_grid_workbook.py ................... regenerates the .xlsx

KEY RESULT (regime crossover)
-----------------------------
Optimum lid thickness (min of package-peak) gets THINNER as cooling strengthens:
    H=1000 -> 8 mm   H=5000 -> 4 mm   H=10000 -> 2 mm
    H=15000 -> 1 mm  H=30000 -> 0.5 mm  H=50000 -> 0.5 mm
Mechanism: weak cooling = GPU-limited (concentrated hotspots) -> a thicker lid
spreads heat to a larger effective convective area and lowers GPU peak. Strong
cooling = HBM-limited (convective resistance already small) -> a thicker lid just
adds vertical conduction resistance (R_lid) and RAISES HBM peak. The G/H labels in
fig3 show the limiter flipping across the map.

CAVEAT (from Research_Log 2026-11-18)
-------------------------------------
The crossing of R_lid and R_conv curves is NOT guaranteed to be the true optimum in
a non-uniform 3D flux field; judge by the directly computed peak/mean temperatures
and cooling-face flux, which is what these peaks are. DRAM die power is a fixed
2 W/die assumption — the die-power axis is not yet explored.
