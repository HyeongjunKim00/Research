# -*- coding: utf-8 -*-
"""Phase 3c: lid AREA x THICKNESS 2D sweep, REALISTIC grease TIM2.

Same grid as Phase 3b but TIM2 = high-performance thermal grease (TC-5888 class):
k=5.2 W/mK, BLT 40um -> R" = 0.077 K.cm2/W (vs 0.20 in Phase 3b's pessimistic
100um/k5). Bottom adiabatic; h_top=30000 on TIM2 top (follows lid footprint).
lidless unchanged by TIM2 (no lid) -> reuse Run_036 (74.83 C) as anchor.

Shows the key result: with a realistic TIM2, the lid RE-WINS over lidless once
the footprint is >=58x38 AND thickness >=2 mm. Negative delta = lid beats lidless.

Bundle output (one folder, re-plottable in Origin):
  04_Figures/Draft/<FIG>/ : <FIG>.png, <FIG>.svg, <FIG>_data.csv, this script, README.txt
"""
import os
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "P10_Phase3c_grease_TIM2_grid"
THK   = [0.5, 1.0, 2.0, 4.0]                      # mm (rows)
AREAS = [(54, 24), (58, 38), (61, 51), (65, 65)]  # (w,h) mm (cols)
AREA_MM2 = [w * h for w, h in AREAS]

# GPU peak [thickness][area]  (Run_040..055, grease TIM2)
GPU = {
    0.5: [78.04, 76.95, 76.93, 76.93],
    1.0: [77.38, 75.29, 75.22, 75.22],
    2.0: [77.18, 73.55, 73.24, 73.20],
    4.0: [78.18, 72.56, 71.63, 71.40],
}
HBM = {
    0.5: [60.82, 59.67, 59.58, 59.55],
    1.0: [61.47, 59.41, 59.20, 59.11],
    2.0: [62.85, 59.40, 58.90, 58.69],
    4.0: [65.48, 60.16, 59.05, 58.58],
}
RUNID = {
    0.5: ["Run_040", "Run_041", "Run_042", "Run_043"],
    1.0: ["Run_044", "Run_045", "Run_046", "Run_047"],
    2.0: ["Run_048", "Run_049", "Run_050", "Run_051"],
    4.0: ["Run_052", "Run_053", "Run_054", "Run_055"],
}
# Phase 3b (pessimistic TIM2 R"=0.20) for before/after comparison
GPU_3B = {
    0.5: [85.65, 83.82, 83.79, 83.79],
    1.0: [84.49, 81.19, 81.02, 81.00],
    2.0: [83.71, 78.38, 77.79, 77.68],
    4.0: [84.17, 76.51, 75.02, 74.58],
}
LIDLESS = 74.83   # Run_036 (direct, method b, single TIM, adiabatic bottom)

BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
OUT = os.path.join(BASE, FIG)
os.makedirs(OUT, exist_ok=True)

# --- data CSV (Origin-ready, long format) ---------------------------------
csv_path = os.path.join(OUT, FIG + "_data.csv")
with open(csv_path, "w", encoding="utf-8") as f:
    f.write("# Phase 3c grease TIM2 (k=5.2, 40um, R''=0.077). lidless anchor Run_036=74.83 C.\n")
    f.write("run,thickness_mm,area_w_mm,area_h_mm,area_mm2,GPU_peak_C,HBM_base_C,"
            "GPU_vs_lidless_C,GPU_peak_3b_C\n")
    for thk in THK:
        for j, (w, h) in enumerate(AREAS):
            f.write(f"{RUNID[thk][j]},{thk},{w},{h},{w*h},{GPU[thk][j]},{HBM[thk][j]},"
                    f"{GPU[thk][j]-LIDLESS:+.2f},{GPU_3B[thk][j]}\n")
    f.write(f"Run_036,0,65,65,lidless,{LIDLESS},57.75,+0.00,{LIDLESS}\n")

M  = np.array([GPU[thk] for thk in THK])            # GPU peak
D  = M - LIDLESS                                     # delta vs lidless

# --- figure: GPU heatmap | delta heatmap | line plot ----------------------
fig, (axh, axd, axl) = plt.subplots(1, 3, figsize=(17.5, 5.0))

# panel 1: GPU peak heatmap
im = axh.imshow(M, cmap="RdYlBu_r", aspect="auto", origin="lower")
axh.set_xticks(range(len(AREAS)))
axh.set_xticklabels([f"{w}x{h}\n{w*h}mm\u00b2" for w, h in AREAS])
axh.set_yticks(range(len(THK)))
axh.set_yticklabels([f"{t}" for t in THK])
axh.set_xlabel("Lid footprint"); axh.set_ylabel("Lid thickness (mm)")
axh.set_title("GPU peak (\u00b0C)")
for i in range(len(THK)):
    for j in range(len(AREAS)):
        axh.text(j, i, f"{M[i,j]:.1f}", ha="center", va="center",
                 color="white" if M[i,j] > 77 else "black", fontsize=10, fontweight="bold")
fig.colorbar(im, ax=axh, fraction=0.046, pad=0.04).set_label("GPU peak (\u00b0C)")

# panel 2: delta vs lidless (blue = lid wins)
vmax = np.abs(D).max()
imd = axd.imshow(D, cmap="RdBu_r", aspect="auto", origin="lower", vmin=-vmax, vmax=vmax)
axd.set_xticks(range(len(AREAS)))
axd.set_xticklabels([f"{w}x{h}" for w, h in AREAS])
axd.set_yticks(range(len(THK)))
axd.set_yticklabels([f"{t}" for t in THK])
axd.set_xlabel("Lid footprint"); axd.set_ylabel("Lid thickness (mm)")
axd.set_title("GPU peak \u2212 lidless  (blue = lid wins)")
for i in range(len(THK)):
    for j in range(len(AREAS)):
        axd.text(j, i, f"{D[i,j]:+.2f}", ha="center", va="center",
                 color="white" if abs(D[i,j]) > vmax*0.6 else "black",
                 fontsize=10, fontweight="bold")
fig.colorbar(imd, ax=axd, fraction=0.046, pad=0.04).set_label("\u0394 vs lidless (\u00b0C)")

# panel 3: GPU peak vs area per thickness, 3c (solid) vs 3b (dashed faint)
colors = ["#2e86c1", "#27ae60", "#e67e22", "#c0392b"]
for k, thk in enumerate(THK):
    axl.plot(AREA_MM2, GPU[thk], "o-", color=colors[k], lw=2, ms=6, label=f"{thk} mm (grease)")
    axl.plot(AREA_MM2, GPU_3B[thk], "s:", color=colors[k], lw=1, ms=4, alpha=0.45)
axl.axhline(LIDLESS, color="k", ls="--", lw=1.5, label=f"lidless {LIDLESS}")
axl.set_xlabel("Lid footprint area (mm\u00b2)"); axl.set_ylabel("GPU peak (\u00b0C)")
axl.set_title("Phase 3c solid vs 3b dotted")
axl.grid(True, ls=":", alpha=0.4)
axl.legend(fontsize=7, ncol=1)

fig.suptitle("Phase 3c: Lid area x thickness  (BG39%, +grease TIM2 40um/k5.2 R\"=0.077, adiabatic bottom)",
             fontsize=12, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(os.path.join(OUT, FIG + ".svg"))
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)

shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "P10 Phase 3c - Lid area x thickness 2D sweep, REALISTIC grease TIM2\n"
        "==================================================================\n"
        "Fixed: BG39%, Cu lid k=400, TIM1 200um/k9.71, TIM2 40um/k5.2 (grease,\n"
        "  R\"=0.077 K.cm2/W), h_top=30000 on TIM2 top (follows lid footprint),\n"
        "  bottom ADIABATIC, ambient 20C, conduction-only, steady,\n"
        "  mesh global 0.25 + die(0.5,0.5,0.02).\n"
        "Swept: T_LID {0.5,1,2,4} mm x lid footprint {54x24,58x38,61x51,65x65} mm.\n"
        "Run_036 = lidless(direct, method b: HTC on interposer-sized TIM top, single TIM).\n\n"
        "KEY RESULT: vs Phase 3b (pessimistic TIM2 R\"=0.20, where lid lost almost\n"
        "everywhere), a realistic grease TIM2 lets the lid RE-WIN over lidless in\n"
        "6/16 configs - all at footprint >=58x38 AND thickness >=2 mm. Best:\n"
        "4mm x 65x65 = 71.40 C (lidless -3.43 C). 54x24 (no overhang) always worst\n"
        "(bottleneck, no spreading room); thickness is non-monotonic there.\n\n"
        "WARNING: revised model (TIM2 + adiabatic bottom) -> absolute values NOT\n"
        "comparable to paper-anchored Phase 1/2/3. lidless still method (b) bias.\n\n"
        "Files: " + FIG + "_data.csv (long format; also carries Phase 3b column for\n"
        "before/after), .png/.svg, this script.\n"
        "Source: remote Runs\\Run_040..055 + Run_036\\Export (object_temperatures.csv\n"
        "mirrored to 05_Results\\Phase3c_grease_TIM2\\).\n"
    )
print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
