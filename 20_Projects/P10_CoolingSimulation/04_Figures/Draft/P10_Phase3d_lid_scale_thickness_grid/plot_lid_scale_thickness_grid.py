# -*- coding: utf-8 -*-
"""Phase 3d: FIXED-ASPECT lid SCALE x THICKNESS 2D sweep (Run_060-089)
           + lidless reference (thickness 0 = no lid, Run_036).

Clean redesign of the "area" axis: the lid keeps the heat-input aspect ratio
(54:24 = 2.25:1) and is scaled by a common factor (1+p), so only SIZE changes,
not shape. Laminate scales with the lid; dies/TIM1 (heat input) stay fixed.
This removes the aspect-ratio confound of Phase 3b/3c (where x and y grew
unevenly) -> a single scientific "scale" variable.

The thickness=0 row is the LIDLESS case (Run_036, method b: no lid, no TIM2,
HTC directly on TIM1 top 54x24). It has no lid, so it does NOT depend on scale p
-> shown as a constant row / horizontal reference line (74.83 C). It is a
different geometry, included only for the lid-vs-lidless comparison.

Grid: T_LID {0,0.25,0.5,1,2,4} mm (rows; 0=lidless) x scale p {0..1.0} (cols).
TIM2 = grease (40um/k5.2, R"=0.077), bottom adiabatic, BG39.

Bundle output (image + original CSV + script + README, re-plottable in Origin):
  04_Figures/Draft/<FIG>/
"""
import os, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "P10_Phase3d_lid_scale_thickness_grid"
P   = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
FOOT = [f"{54*(1+p):.0f}x{24*(1+p):.0f}" for p in P]
LIDLESS = 74.83          # Run_036 (no lid, grease-TIM2 model); scale-independent
LIDLESS_HBM = 57.75

THK = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]   # 0.0 = lidless
# GPU peak [thickness][scale p]
GPU = {
    0.0:  [LIDLESS]*6,                                  # lidless (constant, no lid)
    0.25: [78.77, 78.25, 78.20, 78.19, 78.19, 78.19],
    0.5:  [78.04, 77.14, 76.98, 76.94, 76.94, 76.93],
    1.0:  [77.38, 75.86, 75.42, 75.28, 75.24, 75.22],
    2.0:  [77.18, 74.80, 73.87, 73.47, 73.31, 73.24],
    4.0:  [78.18, 74.72, 73.06, 72.23, 71.80, 71.56],
}
HBM = {
    0.0:  [LIDLESS_HBM]*6,
    0.25: [60.56, 59.93, 59.89, 59.88, 59.87, 59.87],
    0.5:  [60.82, 59.71, 59.57, 59.55, 59.54, 59.53],
    1.0:  [61.47, 59.57, 59.21, 59.11, 59.07, 59.06],
    2.0:  [62.85, 59.85, 59.03, 58.73, 58.61, 58.56],
    4.0:  [65.48, 61.12, 59.52, 58.83, 58.49, 58.31],
}
RUN0 = {0.25: 60, 0.5: 66, 1.0: 72, 2.0: 78, 4.0: 84}  # first run id per lidded row

BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
OUT = os.path.join(BASE, FIG); os.makedirs(OUT, exist_ok=True)

# --- data CSV (Origin-ready, long format) -------------------------------------
with open(os.path.join(OUT, FIG + "_data.csv"), "w", encoding="utf-8") as f:
    f.write("# Phase 3d fixed-aspect lid scale x thickness (Run_060-089) + lidless Run_036.\n")
    f.write("# lid = 54*(1+p) x 24*(1+p) mm, aspect 2.25:1 fixed; laminate scales with lid.\n")
    f.write("# thickness=0 => lidless (Run_036, no lid/TIM2, scale-independent).\n")
    f.write("run,thickness_mm,scale_p,lid_w_mm,lid_h_mm,GPU_peak_C,HBM_base_C,vs_lidless_C\n")
    f.write(f"Run_036,0,NA,lidless,lidless,{LIDLESS},{LIDLESS_HBM},+0.00\n")
    for thk in THK[1:]:
        for j, p in enumerate(P):
            rid = f"Run_{RUN0[thk]+j:03d}"
            f.write(f"{rid},{thk},{p},{54*(1+p):.1f},{24*(1+p):.1f},"
                    f"{GPU[thk][j]},{HBM[thk][j]},{GPU[thk][j]-LIDLESS:+.2f}\n")

M = np.array([GPU[thk] for thk in THK])

# --- figure: heatmap + saturation line plot -----------------------------------
fig, (axh, axl) = plt.subplots(1, 2, figsize=(14.0, 5.6))

im = axh.imshow(M, cmap="RdYlBu_r", aspect="auto", origin="lower")
axh.set_xticks(range(len(P)))
axh.set_xticklabels([f"{p}\n{FOOT[i]}" for i, p in enumerate(P)], fontsize=8)
axh.set_yticks(range(len(THK)))
axh.set_yticklabels(["0\n(lidless)" if t == 0.0 else f"{t}" for t in THK], fontsize=8)
axh.set_xlabel("Scale p   (lid = 54(1+p) x 24(1+p) mm)")
axh.set_ylabel("Lid thickness (mm)")
axh.set_title("GPU peak (\u00b0C)   \u2014 row 0 = lidless")
for i in range(len(THK)):
    for j in range(len(P)):
        axh.text(j, i, f"{M[i,j]:.1f}", ha="center", va="center",
                 color="white" if M[i, j] > 77.5 else "black", fontsize=9, fontweight="bold")
# mark the lidless row
axh.axhline(0.5, color="k", lw=1.2, ls="--")
fig.colorbar(im, ax=axh, fraction=0.046, pad=0.04).set_label("GPU peak (\u00b0C)")

colors = ["#9b59b6", "#2e86c1", "#27ae60", "#e67e22", "#c0392b"]
for k, thk in enumerate(THK[1:]):
    axl.plot(P, GPU[thk], "o-", color=colors[k], lw=2, ms=6, label=f"{thk} mm")
axl.axhline(LIDLESS, color="k", ls="--", lw=1.8, label=f"lidless (Run_036) {LIDLESS}")
axl.set_xlabel("Scale p"); axl.set_ylabel("GPU peak (\u00b0C)")
axl.set_title("GPU peak vs lid scale  (dashed = lidless)")
axl.grid(True, ls=":", alpha=0.4)
axl.legend(title="lid thickness", fontsize=8)
axl.annotate("thick lids (2,4mm) beat lidless\nonce p>=0.2; thin lids never do",
             xy=(0.6, 73.0), xytext=(0.30, 71.9), fontsize=8,
             arrowprops=dict(arrowstyle="->", color="gray"))

fig.suptitle("Phase 3d: Fixed-aspect lid scale x thickness vs lidless  (Run_060-089 + Run_036, "
             "grease TIM2, adiabatic bottom, BG39%)", fontsize=11.5, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(os.path.join(OUT, FIG + ".svg"))
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)

shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "P10 Phase 3d - Fixed-aspect lid scale x thickness + lidless (Run_060-089, Run_036)\n"
        "=================================================================================\n"
        "Clean 'area' axis: lid keeps heat-input aspect (54:24) and scales by (1+p);\n"
        "only SIZE changes, not shape -> single scientific variable (removes the\n"
        "x/y uneven-growth confound of Phase 3b/3c). Laminate scales with the lid;\n"
        "dies/interposer/TIM1 (heat input) stay fixed 54x24. All centered.\n"
        "Fixed: BG39%, Cu lid k=400, TIM1 200um/k9.71, TIM2 40um/k5.2 (grease),\n"
        "  h_top=30000 on TIM2 top, bottom ADIABATIC, ambient 20C, conduction-only.\n"
        "Grid: T_LID {0.25,0.5,1,2,4} mm x p {0,0.2,0.4,0.6,0.8,1.0} (Run_060-089).\n\n"
        "LIDLESS ROW (thickness=0): Run_036 = 74.83 C. Different geometry (no lid,\n"
        "no TIM2, HTC on TIM1 top 54x24, method b). It has NO lid so it is\n"
        "scale-independent -> drawn as a constant row / horizontal dashed line.\n"
        "NOTE: 'lid thickness -> 0' in the lidded model is NOT lidless (that would\n"
        "leave die->TIM1->TIM2->coldplate, two stacked TIMs); lidless removes both.\n\n"
        "RESULTS:\n"
        "- vs lidless (74.83): THIN lids lose. 0.25mm (76-79) and 0.5mm (77-78) are\n"
        "  hotter than lidless at every scale. Only THICK lids win: 2mm beats lidless\n"
        "  for p>=0.2 (74.80->73.24), 4mm for p>=0.2 (74.72->71.56). Best Run_089\n"
        "  (4mm,p=1.0,108x48)=71.56 = lidless -3.27 C.\n"
        "- Clean SATURATION in size: big drop p=0->0.2, knee ~p=0.4 (foot ~76x34),\n"
        "  flat after -> enlarging the lid beyond ~p=0.4 buys ~nothing (spreading\n"
        "  length limit), shown WITHOUT the aspect-ratio confound.\n"
        "- THICKNESS gates it: 0.25mm barely benefits from size (78.8->78.2); 4mm\n"
        "  benefits most (78.2->71.6) and saturates later (lambda ~ sqrt(k*t)).\n"
        "- p=0 non-monotonic in thickness (min at 2mm): at zero overhang, thickness\n"
        "  helps spread die(30x22)->lid(54x24) up to ~2mm, then only adds vertical\n"
        "  series R -> 4mm(78.18) ~ 0.5mm(78.04). U-shape; vanishes once p>=0.2.\n"
        "- VALIDATION: p=0 reproduces Phase 3c 54x24 EXACTLY -> laminate size is\n"
        "  thermally irrelevant (adiabatic bottom); scaling laminate is not a confound.\n\n"
        "Files: " + FIG + "_data.csv (long format, incl. vs_lidless), .png/.svg, this script.\n"
        "Source: 05_Results/Phase3d_lidscale/Run_060..089 + Phase3c_grease_TIM2/Run_036.\n"
    )
print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
