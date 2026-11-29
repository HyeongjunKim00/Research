P10 Phase 3d - Fixed-aspect lid scale x thickness + lidless (Run_060-089, Run_036)
=================================================================================
Clean 'area' axis: lid keeps heat-input aspect (54:24) and scales by (1+p);
only SIZE changes, not shape -> single scientific variable (removes the
x/y uneven-growth confound of Phase 3b/3c). Laminate scales with the lid;
dies/interposer/TIM1 (heat input) stay fixed 54x24. All centered.
Fixed: BG39%, Cu lid k=400, TIM1 200um/k9.71, TIM2 40um/k5.2 (grease),
  h_top=30000 on TIM2 top, bottom ADIABATIC, ambient 20C, conduction-only.
Grid: T_LID {0.25,0.5,1,2,4} mm x p {0,0.2,0.4,0.6,0.8,1.0} (Run_060-089).

LIDLESS ROW (thickness=0): Run_036 = 74.83 C. Different geometry (no lid,
no TIM2, HTC on TIM1 top 54x24, method b). It has NO lid so it is
scale-independent -> drawn as a constant row / horizontal dashed line.
NOTE: 'lid thickness -> 0' in the lidded model is NOT lidless (that would
leave die->TIM1->TIM2->coldplate, two stacked TIMs); lidless removes both.

RESULTS:
- vs lidless (74.83): THIN lids lose. 0.25mm (76-79) and 0.5mm (77-78) are
  hotter than lidless at every scale. Only THICK lids win: 2mm beats lidless
  for p>=0.2 (74.80->73.24), 4mm for p>=0.2 (74.72->71.56). Best Run_089
  (4mm,p=1.0,108x48)=71.56 = lidless -3.27 C.
- Clean SATURATION in size: big drop p=0->0.2, knee ~p=0.4 (foot ~76x34),
  flat after -> enlarging the lid beyond ~p=0.4 buys ~nothing (spreading
  length limit), shown WITHOUT the aspect-ratio confound.
- THICKNESS gates it: 0.25mm barely benefits from size (78.8->78.2); 4mm
  benefits most (78.2->71.6) and saturates later (lambda ~ sqrt(k*t)).
- p=0 non-monotonic in thickness (min at 2mm): at zero overhang, thickness
  helps spread die(30x22)->lid(54x24) up to ~2mm, then only adds vertical
  series R -> 4mm(78.18) ~ 0.5mm(78.04). U-shape; vanishes once p>=0.2.
- VALIDATION: p=0 reproduces Phase 3c 54x24 EXACTLY -> laminate size is
  thermally irrelevant (adiabatic bottom); scaling laminate is not a confound.

Files: P10_Phase3d_lid_scale_thickness_grid_data.csv (long format, incl. vs_lidless), .png/.svg, this script.
Source: 05_Results/Phase3d_lidscale/Run_060..089 + Phase3c_grease_TIM2/Run_036.
