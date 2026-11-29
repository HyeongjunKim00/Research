P10 Phase 3e - GPU-die-scaled heat-spreader R sweep (Run_090-119)
================================================================
Lid (and TIM1, and the TIM2 convection patch) start at the GPU die footprint
30x22 and scale by (1+p), keeping aspect 30:22. Laminate 65x65 fixed.
Fixed: BG39%, Cu lid k=400, TIM1 200um/k9.71, TIM2 40um/k5.2 (grease),
  h_top=30000 on the TIM2 top (= lid footprint), bottom ADIABATIC, amb 20C.
Grid: T_LID {0.25,0.5,1,2,4} mm x p {0,0.2,0.4,0.6,0.8,1.0} = Run_090-119.

KEY FINDING - p=0 (G00) IS DEGENERATE, NOT A CLEAN BASELINE:
At p=0 the lid/TIM1/TIM2 and the ONLY convection surface all shrink to the
GPU footprint (30x22). The 4 HBM stacks then have NO cooling path and go
adiabatic -> HBM_base ~405 C, which back-heats the GPU to ~165 C regardless
of lid thickness (164.6-167.6 C across 0.25-4mm). This is correct physics of
a bad design, not a solver error (dry-run + object_temperatures confirm).
  => Hypothesis 'thinnest 0.25mm wins at p=0' is REJECTED: thickness barely
     matters at p=0; HBM back-heating dominates.

HBM COOLING-PATH COLLAPSE (HBM_base vs p, grease):
  p=0: ~405   p=0.2: ~213   p=0.4: ~120   p=0.6: ~65   p=0.8: ~60   p=1.0: ~59
The lid only re-covers the HBMs around p>=0.6 (lid 48x35.2+). Below that the
HBMs are 120-405 C and dominate the GPU peak -> at p=0.2 the 4mm lid is
HOTTEST (80.9 C) because thick Cu conducts the 213 C HBM heat toward the GPU.

CLEAN REGION (p>=0.6, HBM_base <=66 C) - normal physics returns:
  thicker AND bigger lid both monotonically lower GPU peak.
  p=1.0: 0.25mm 78.18 | 0.5mm 76.93 | 1mm 75.23 | 2mm 73.32 | 4mm 71.94 (best).
  Best overall Run_119 (4mm, 60x44) = 71.94 C. (cf Phase 3d best Run_089
  4mm/108x48 = 71.56 C: this GPU-scaled lid never grows as large, so ~0.4 C worse.)

DESIGN LESSON: a heat spreader scoped to the GPU ONLY is counterproductive in
a 2.5D package whose HBMs have no other cooling path - the shared lid must
cover the HBMs too. Reconfirms Phase 3d from the opposite extreme.

PANELS: (1) GPU-peak heatmap, p>=0.2 only (p=0 dropped so the scale is not
washed out by the 165 C column); (2) GPU peak vs p, all points, p=0 flagged;
(3) HBM base vs p, showing the cooling-path collapse and the 85 C spec line.

Files: P10_Phase3e_spreader_R_gpu_scaled_data.csv (long format, incl. degenerate flag), .png/.svg, this script.
Source: Runs/Run_090..119/Export/summary_quick.txt (remote shuttle).
