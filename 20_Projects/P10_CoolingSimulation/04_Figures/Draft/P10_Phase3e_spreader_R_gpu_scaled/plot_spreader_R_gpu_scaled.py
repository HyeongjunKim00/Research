# -*- coding: utf-8 -*-
"""Phase 3e: heat-spreader thermal-resistance sweep, GPU-DIE-scaled lid (Run_090-119).

Lid (and TIM1, and the TIM2 convection patch) START at the GPU die footprint
(30x22) and scale by (1+p), keeping the die aspect (30:22). Laminate stays 65x65.
Intent was to make p=0 the "lid = heat source, zero overhang" spreader baseline.

WHAT ACTUALLY HAPPENED (key finding): the p=0 (G00) column is DEGENERATE, not a
clean baseline. Because the lid/TIM1/TIM2 and the ONLY convection surface all
shrink to the GPU footprint (30x22), the 4 HBM stacks lose every cooling path and
go adiabatic -> HBM_base ~ 405 C, which back-heats the GPU to ~165 C regardless of
lid thickness. So:
  - The hypothesis "thinnest 0.25mm wins at p=0" is REJECTED: at p=0 thickness
    barely matters (164-168 C); HBM back-heating dominates.
  - Normal physics returns only once the lid re-covers the HBMs: HBM_base falls to
    <=66 C at p>=0.6 (lid 48x35.2+). In that clean region thicker & bigger lid both
    monotonically lower GPU peak; best Run_119 (4mm, 60x44) = 71.94 C.
  - Design lesson: a spreader scoped to the GPU ONLY is counterproductive in a 2.5D
    package with otherwise-uncooled HBMs; the shared lid must cover the HBMs too.

Grid: T_LID {0.25,0.5,1,2,4} mm x scale p {0,0.2,0.4,0.6,0.8,1.0}. TIM2=grease
(40um/k5.2, R"=0.077), bottom adiabatic, BG39, conduction-only, ambient 20C.

Bundle output (image + original CSV + script + README, re-plottable in Origin):
  04_Figures/Draft/<FIG>/
"""
import os, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "P10_Phase3e_spreader_R_gpu_scaled"
P   = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
FOOT = [f"{30*(1+p):.0f}x{22*(1+p):.0f}" for p in P]
THK = [0.25, 0.5, 1.0, 2.0, 4.0]

# GPU peak [thickness][scale p]  (Run_090-119)
GPU = {
    0.25: [167.06, 78.77, 78.31, 78.21, 78.19, 78.18],
    0.5:  [165.66, 78.08, 77.22, 76.99, 76.94, 76.93],
    1.0:  [164.55, 77.70, 76.02, 75.46, 75.28, 75.23],
    2.0:  [164.68, 78.30, 75.30, 74.04, 73.53, 73.32],
    4.0:  [167.60, 80.86, 76.10, 73.72, 72.53, 71.94],
}
HBM = {
    0.25: [405.61, 214.42, 121.50, 64.95, 60.12, 59.89],
    0.5:  [404.24, 212.83, 120.43, 64.59, 59.99, 59.59],
    1.0:  [403.14, 211.69, 119.60, 64.34, 59.89, 59.25],
    2.0:  [403.20, 211.66, 119.55, 64.50, 60.01, 59.04],
    4.0:  [405.87, 213.65, 121.02, 65.69, 60.85, 59.40],
}
RUN0 = {0.25: 90, 0.5: 96, 1.0: 102, 2.0: 108, 4.0: 114}  # first run id per row

BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
OUT = os.path.join(BASE, FIG); os.makedirs(OUT, exist_ok=True)

# --- data CSV (Origin-ready, long format) -------------------------------------
with open(os.path.join(OUT, FIG + "_data.csv"), "w", encoding="utf-8") as f:
    f.write("# Phase 3e GPU-die-scaled lid (Run_090-119). lid=TIM1=conv.patch=30*(1+p)x22*(1+p);\n")
    f.write("# laminate 65x65 fixed. TIM2 grease 40um/k5.2, bottom adiabatic, BG39, ambient 20C.\n")
    f.write("# NOTE: p=0 (G00) is DEGENERATE -> HBM adiabatic (~405C) back-heats GPU (~165C).\n")
    f.write("run,thickness_mm,scale_p,lid_w_mm,lid_h_mm,GPU_peak_C,HBM_base_C,degenerate\n")
    for thk in THK:
        for j, p in enumerate(P):
            rid = f"Run_{RUN0[thk]+j:03d}"
            deg = "YES" if p == 0.0 else "no"
            f.write(f"{rid},{thk},{p},{30*(1+p):.1f},{22*(1+p):.1f},"
                    f"{GPU[thk][j]},{HBM[thk][j]},{deg}\n")

# --- figure: 3 panels ---------------------------------------------------------
fig, (axh, axg, axb) = plt.subplots(1, 3, figsize=(18.0, 5.4))
colors = ["#9b59b6", "#2e86c1", "#27ae60", "#e67e22", "#c0392b"]

# (1) heatmap of the CLEAN region (p>=0.2); G00 excluded so scale isn't washed out
Pc = P[1:]; FOOTc = FOOT[1:]
Mc = np.array([GPU[thk][1:] for thk in THK])
im = axh.imshow(Mc, cmap="RdYlBu_r", aspect="auto", origin="lower")
axh.set_xticks(range(len(Pc)))
axh.set_xticklabels([f"{p}\n{FOOTc[i]}" for i, p in enumerate(Pc)], fontsize=8)
axh.set_yticks(range(len(THK)))
axh.set_yticklabels([f"{t}" for t in THK], fontsize=8)
axh.set_xlabel("Scale p   (lid = 30(1+p) x 22(1+p) mm)")
axh.set_ylabel("Lid thickness (mm)")
axh.set_title("GPU peak (\u00b0C), p>=0.2 only\n(p=0 excluded: degenerate)")
for i in range(len(THK)):
    for j in range(len(Pc)):
        axh.text(j, i, f"{Mc[i,j]:.1f}", ha="center", va="center",
                 color="white" if Mc[i, j] > 78.5 else "black", fontsize=9, fontweight="bold")
fig.colorbar(im, ax=axh, fraction=0.046, pad=0.04).set_label("GPU peak (\u00b0C)")

# (2) GPU peak vs p (all points; degenerate p=0 marked)
for k, thk in enumerate(THK):
    axg.plot(P, GPU[thk], "o-", color=colors[k], lw=2, ms=6, label=f"{thk} mm")
axg.axvspan(-0.04, 0.04, color="red", alpha=0.10)
axg.annotate("p=0 DEGENERATE\n(HBM adiabatic ~405\u00b0C\n-> GPU ~165\u00b0C)",
             xy=(0.0, 150), xytext=(0.18, 140), fontsize=8, color="#c0392b",
             arrowprops=dict(arrowstyle="->", color="#c0392b"))
axg.set_xlabel("Scale p"); axg.set_ylabel("GPU peak (\u00b0C)")
axg.set_title("GPU peak vs lid scale\n(thinnest DOES NOT win at p=0)")
axg.grid(True, ls=":", alpha=0.4)
axg.legend(title="lid thickness", fontsize=8)

# (3) HBM base vs p -> shows the cooling-path collapse
for k, thk in enumerate(THK):
    axb.plot(P, HBM[thk], "s--", color=colors[k], lw=1.6, ms=5, label=f"{thk} mm")
axb.axhline(85, color="k", ls=":", lw=1.4)
axb.annotate("HBM Tjmax spec 85\u00b0C", xy=(0.75, 85), xytext=(0.55, 150),
             fontsize=8, arrowprops=dict(arrowstyle="->", color="gray"))
axb.set_xlabel("Scale p"); axb.set_ylabel("HBM base peak (\u00b0C)")
axb.set_title("HBM base vs lid scale\n(lid must COVER the HBMs: ok only p>=0.6)")
axb.grid(True, ls=":", alpha=0.4)
axb.legend(title="lid thickness", fontsize=8)

fig.suptitle("Phase 3e: GPU-die-scaled spreader (Run_090-119, grease TIM2, adiabatic bottom, BG39%) "
             "\u2014 scoping the lid to the GPU only starves the HBMs", fontsize=11.5, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(os.path.join(OUT, FIG + ".svg"))
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)

shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "P10 Phase 3e - GPU-die-scaled heat-spreader R sweep (Run_090-119)\n"
        "================================================================\n"
        "Lid (and TIM1, and the TIM2 convection patch) start at the GPU die footprint\n"
        "30x22 and scale by (1+p), keeping aspect 30:22. Laminate 65x65 fixed.\n"
        "Fixed: BG39%, Cu lid k=400, TIM1 200um/k9.71, TIM2 40um/k5.2 (grease),\n"
        "  h_top=30000 on the TIM2 top (= lid footprint), bottom ADIABATIC, amb 20C.\n"
        "Grid: T_LID {0.25,0.5,1,2,4} mm x p {0,0.2,0.4,0.6,0.8,1.0} = Run_090-119.\n\n"
        "KEY FINDING - p=0 (G00) IS DEGENERATE, NOT A CLEAN BASELINE:\n"
        "At p=0 the lid/TIM1/TIM2 and the ONLY convection surface all shrink to the\n"
        "GPU footprint (30x22). The 4 HBM stacks then have NO cooling path and go\n"
        "adiabatic -> HBM_base ~405 C, which back-heats the GPU to ~165 C regardless\n"
        "of lid thickness (164.6-167.6 C across 0.25-4mm). This is correct physics of\n"
        "a bad design, not a solver error (dry-run + object_temperatures confirm).\n"
        "  => Hypothesis 'thinnest 0.25mm wins at p=0' is REJECTED: thickness barely\n"
        "     matters at p=0; HBM back-heating dominates.\n\n"
        "HBM COOLING-PATH COLLAPSE (HBM_base vs p, grease):\n"
        "  p=0: ~405   p=0.2: ~213   p=0.4: ~120   p=0.6: ~65   p=0.8: ~60   p=1.0: ~59\n"
        "The lid only re-covers the HBMs around p>=0.6 (lid 48x35.2+). Below that the\n"
        "HBMs are 120-405 C and dominate the GPU peak -> at p=0.2 the 4mm lid is\n"
        "HOTTEST (80.9 C) because thick Cu conducts the 213 C HBM heat toward the GPU.\n\n"
        "CLEAN REGION (p>=0.6, HBM_base <=66 C) - normal physics returns:\n"
        "  thicker AND bigger lid both monotonically lower GPU peak.\n"
        "  p=1.0: 0.25mm 78.18 | 0.5mm 76.93 | 1mm 75.23 | 2mm 73.32 | 4mm 71.94 (best).\n"
        "  Best overall Run_119 (4mm, 60x44) = 71.94 C. (cf Phase 3d best Run_089\n"
        "  4mm/108x48 = 71.56 C: this GPU-scaled lid never grows as large, so ~0.4 C worse.)\n\n"
        "DESIGN LESSON: a heat spreader scoped to the GPU ONLY is counterproductive in\n"
        "a 2.5D package whose HBMs have no other cooling path - the shared lid must\n"
        "cover the HBMs too. Reconfirms Phase 3d from the opposite extreme.\n\n"
        "PANELS: (1) GPU-peak heatmap, p>=0.2 only (p=0 dropped so the scale is not\n"
        "washed out by the 165 C column); (2) GPU peak vs p, all points, p=0 flagged;\n"
        "(3) HBM base vs p, showing the cooling-path collapse and the 85 C spec line.\n\n"
        "Files: " + FIG + "_data.csv (long format, incl. degenerate flag), .png/.svg, this script.\n"
        "Source: Runs/Run_090..119/Export/summary_quick.txt (remote shuttle).\n"
    )
print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
