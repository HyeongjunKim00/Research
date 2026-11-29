# -*- coding: utf-8 -*-
"""Phase 3b: lid AREA x THICKNESS 2D sweep (BG39%, revised model).

Revised study model: TIM2 (lid<->coldplate, 100um k=5) added; laminate bottom
adiabatic. NOT comparable to paper-anchored Phase 1/2/3 absolute numbers.
lidless kept as method (b) (HTC on interposer-sized TIM top).

Bundle output (one folder, re-plottable in Origin):
  04_Figures/Draft/<FIG>/ : <FIG>.png, <FIG>.svg, <FIG>_data.csv,
                            this script, README.txt
"""
import os
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "P10_Phase3b_lid_area_thickness_grid"
THK   = [0.5, 1.0, 2.0, 4.0]                      # mm (rows)
AREAS = [(54, 24), (58, 38), (61, 51), (65, 65)]  # (w,h) mm (cols)
AREA_MM2 = [w * h for w, h in AREAS]

# GPU peak [thickness][area]
GPU = {
    0.5: [85.65, 83.82, 83.79, 83.79],
    1.0: [84.49, 81.19, 81.02, 81.00],
    2.0: [83.71, 78.38, 77.79, 77.68],
    4.0: [84.17, 76.51, 75.02, 74.58],
}
HBM = {
    0.5: [65.30, 63.41, 63.25, 63.19],
    1.0: [66.12, 62.89, 62.52, 62.36],
    2.0: [67.74, 62.68, 61.83, 61.48],
    4.0: [70.64, 63.34, 61.62, 60.88],
}
RUNID = {
    0.5: ["Run_020", "Run_021", "Run_022", "Run_023"],
    1.0: ["Run_024", "Run_025", "Run_026", "Run_027"],
    2.0: ["Run_028", "Run_029", "Run_030", "Run_031"],
    4.0: ["Run_032", "Run_033", "Run_034", "Run_035"],
}
LIDLESS = 74.83   # Run_036 (direct, method b, single TIM, adiabatic bottom)

BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
OUT = os.path.join(BASE, FIG)
os.makedirs(OUT, exist_ok=True)

# --- data CSV (Origin-ready, long format) ---------------------------------
csv_path = os.path.join(OUT, FIG + "_data.csv")
with open(csv_path, "w", encoding="utf-8") as f:
    f.write("run,thickness_mm,area_w_mm,area_h_mm,area_mm2,GPU_peak_C,HBM_base_C,GPU_vs_lidless_C\n")
    for thk in THK:
        for j, (w, h) in enumerate(AREAS):
            f.write(f"{RUNID[thk][j]},{thk},{w},{h},{w*h},{GPU[thk][j]},{HBM[thk][j]},{GPU[thk][j]-LIDLESS:+.2f}\n")
    f.write(f"Run_036,0,65,65,lidless,{LIDLESS},57.75,+0.00\n")

M = np.array([GPU[thk] for thk in THK])  # rows=thk, cols=area

# --- figure: heatmap + line plot ------------------------------------------
fig, (axh, axl) = plt.subplots(1, 2, figsize=(12.5, 5.0))

im = axh.imshow(M, cmap="RdYlBu_r", aspect="auto", origin="lower")
axh.set_xticks(range(len(AREAS)))
axh.set_xticklabels([f"{w}x{h}\n{w*h}mm\u00b2" for w, h in AREAS])
axh.set_yticks(range(len(THK)))
axh.set_yticklabels([f"{t}" for t in THK])
axh.set_xlabel("Lid footprint")
axh.set_ylabel("Lid thickness (mm)")
axh.set_title("GPU peak (\u00b0C) heatmap")
for i in range(len(THK)):
    for j in range(len(AREAS)):
        v = M[i, j]
        axh.text(j, i, f"{v:.1f}", ha="center", va="center",
                 color="white" if v > 80 else "black", fontsize=10, fontweight="bold")
cb = fig.colorbar(im, ax=axh, fraction=0.046, pad=0.04)
cb.set_label("GPU peak (\u00b0C)")

colors = ["#2e86c1", "#27ae60", "#e67e22", "#c0392b"]
for k, thk in enumerate(THK):
    axl.plot(AREA_MM2, GPU[thk], "o-", color=colors[k], lw=2, ms=6, label=f"{thk} mm")
axl.axhline(LIDLESS, color="k", ls="--", lw=1.5, label=f"lidless(direct) {LIDLESS}")
axl.set_xlabel("Lid footprint area (mm\u00b2)")
axl.set_ylabel("GPU peak (\u00b0C)")
axl.set_title("GPU peak vs lid area (per thickness)")
axl.grid(True, ls=":", alpha=0.4)
axl.legend(title="lid thickness", fontsize=8)

fig.suptitle("Phase 3b: Lid area x thickness  (BG39%, +TIM2 100um/k5, adiabatic bottom)",
             fontsize=12, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(os.path.join(OUT, FIG + ".svg"))
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)

shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "P10 Phase 3b - Lid area x thickness 2D sweep bundle\n"
        "===================================================\n"
        "Fixed: BG39%, Cu lid k=400, TIM1 200um/k9.71, TIM2 100um/k5 (lid<->coldplate),\n"
        "  h_top=30000 on TIM2 top (follows lid footprint), bottom ADIABATIC,\n"
        "  ambient 20C, conduction-only, steady, mesh global 0.25 + die(0.5,0.5,0.02).\n"
        "Swept: T_LID {0.5,1,2,4} mm x lid footprint {54x24,58x38,61x51,65x65} mm.\n"
        "Run_036 = lidless(direct, method b: HTC on interposer-sized TIM top, single TIM).\n\n"
        "WARNING: revised model (TIM2 + adiabatic bottom) -> absolute values are NOT\n"
        "comparable to paper-anchored Phase 1/2/3 (which had no TIM2 and h=200 bottom).\n"
        "lidless still method (b) -> cooled over 54x24 only, a known bias.\n\n"
        "Files: " + FIG + "_data.csv (long format for Origin), .png/.svg, this script.\n"
        "Source: remote Runs\\Run_020..036\\Export\\summary_quick.txt\n"
    )
print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
