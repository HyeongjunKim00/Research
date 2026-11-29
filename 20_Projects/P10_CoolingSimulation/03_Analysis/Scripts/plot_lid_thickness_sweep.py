# -*- coding: utf-8 -*-
"""Phase 3: lid thickness sweep curve (GPU peak vs lid thickness, BG39% fixed).

Data = run summaries (summary_quick.txt), BG held at 0.39, lidded Cu lid.
0 mm point = lidless (Run_015). 3 mm = Run_014. Others = Run_016..019.
Steady-state conduction; spreading-resistance interpretation.

Bundle output: everything needed to re-plot (e.g. in Origin) in ONE folder
04_Figures/Draft/<FIG>/ : <FIG>.png, <FIG>.svg, <FIG>_data.csv, README.txt
"""
import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "P10_Phase3_lid_thickness_sweep"
# (thickness_mm, GPU_peak_C, HBM_base_C, run)
DATA = [
    (0.0, 74.26, 57.03, "Run_015_Lidless_BG39"),
    (0.5, 71.87, 56.53, "Run_016_Lid05_BG39"),
    (1.0, 70.81, 56.33, "Run_017_Lid10_BG39"),
    (2.0, 69.62, 56.20, "Run_018_Lid20_BG39"),
    (3.0, 69.01, 56.25, "Run_014_Lidded_BG39"),
    (4.0, 68.71, 56.39, "Run_019_Lid40_BG39"),
]
BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
OUT = os.path.join(BASE, FIG)
os.makedirs(OUT, exist_ok=True)

t    = [d[0] for d in DATA]
gpu  = [d[1] for d in DATA]
hbm  = [d[2] for d in DATA]
lidless = gpu[0]

# --- data CSV (Origin-ready) ---------------------------------------------
csv_path = os.path.join(OUT, FIG + "_data.csv")
with open(csv_path, "w", encoding="utf-8") as f:
    f.write("thickness_mm,GPU_peak_C,HBM_base_C,GPU_delta_from_lidless_C,run\n")
    for ti, gi, hi, r in DATA:
        f.write(f"{ti},{gi},{hi},{gi - lidless:+.2f},{r}\n")

# --- plot -----------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 4.8))
ax.plot(t, gpu, "o-", color="#c0392b", lw=2, ms=7, label="GPU peak")
ax.plot(t, hbm, "s--", color="#2e86c1", lw=1.5, ms=6, label="HBM base peak")
for ti, gi in zip(t, gpu):
    d = gi - lidless
    lbl = f"{gi:.1f}" if ti == 0 else f"{gi:.1f}\n(\u0394{d:+.2f})"
    ax.annotate(lbl, (ti, gi), textcoords="offset points", xytext=(6, 8),
                fontsize=8, color="#7b241c")
ax.axhline(lidless, color="#c0392b", ls=":", lw=1, alpha=0.5)
ax.text(3.7, lidless + 0.1, "lidless 74.26", fontsize=8, color="#c0392b",
        ha="right", va="bottom", alpha=0.8)
ax.set_xlabel("Lid thickness (mm)   [0 = lidless, HTC on TIM top]")
ax.set_ylabel("Temperature (\u00b0C)")
ax.set_title("Phase 3: Lid thickness sweep  (BG 39%, Cu lid k=400, h_top=30000)")
ax.set_xticks(t)
ax.grid(True, ls=":", alpha=0.4)
ax.legend(loc="upper right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, FIG + ".svg"))
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)

# --- copy the generating script + README ---------------------------------
shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "P10 Phase 3 - Lid thickness sweep bundle\n"
        "=========================================\n"
        "Fixed condition: BG 39% (paper-anchored), Cu lid k=400, TIM 200um,\n"
        "  h_top=30000 (coldplate), h_bottom=200, ambient 20C, conduction-only,\n"
        "  steady-state, global mesh 0.25mm + die (0.5,0.5,0.02).\n"
        "X=lid thickness; 0mm = lidless (HTC on TIM top). Variable swept: T_LID only.\n\n"
        "Files:\n"
        "  " + FIG + "_data.csv : raw points for re-plotting (Origin, etc.)\n"
        "       columns: thickness_mm, GPU_peak_C, HBM_base_C,\n"
        "                GPU_delta_from_lidless_C, run\n"
        "  " + FIG + ".png / .svg : rendered figure\n"
        "  " + os.path.basename(__file__) + " : exact script that made this bundle\n\n"
        "Source runs (remote E:\\...\\Icepak\\Runs\\<run>\\Export\\summary_quick.txt):\n"
    )
    for _, _, _, r in DATA:
        f.write("  " + r + "\n")

print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
