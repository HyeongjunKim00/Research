# -*- coding: utf-8 -*-
"""Phase 3c (A): per-layer temperature-drop (dT) budget along the GPU hotspot
vertical path -> where is the thermal bottleneck?

Node temperatures = hotspot-column temperature at the bottom face of each layer,
taken as that object's Tmax from object_temperatures.csv (the hotspot sits on the
GPU column, so each layer's Tmax lies on the vertical path). Sink = ambient 20 C.

CAVEAT (honest): Tmax/Tmin of a thin wide layer is dominated by LATERAL spread,
so these per-stage dT are the hotspot-column drop (good for locating the
bottleneck), not a pure 1-D probe. The last stage lumps TIM2 (tiny material R) +
lateral spreading + the convective coldplate boundary.

Cases:
  Run_055 = best lid (4mm x 65x65, grease TIM2)   -> die->lid->coldplate
  Run_036 = lidless (method b, single TIM1 -> HTC) -> die->coldplate

Bundle output (one folder, re-plottable in Origin):
  04_Figures/Draft/<FIG>/ : <FIG>.png, <FIG>.svg, <FIG>_data.csv, this script, README
"""
import os, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "P10_Phase3c_bottleneck_dT_budget"
BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
OUT = os.path.join(BASE, FIG)
os.makedirs(OUT, exist_ok=True)
T_AMB = 20.0

# --- node temps (C) at bottom face of each layer, hotspot column (from CSV) ---
# z = layer bottom height (mm); T = Tmax of that object
# Run_055 lidded
LID = [
    ("GPU junction",  0.510, 71.40),  # Src_GPU / BSPDN
    ("TIM1 bottom",   1.245, 64.38),  # TIM (die<->lid) hot face
    ("Lid bottom",    1.445, 44.55),  # Lid hot face (= TIM1 cold face)
    ("TIM2 bottom",   5.445, 38.45),  # TIM2 hot face (= Lid cold face)
    ("Coldplate",     5.485, T_AMB),  # HTC sink
]
# Run_036 lidless (method b)
LIDLESS = [
    ("GPU junction",  0.510, 74.83),
    ("TIM1 bottom",   1.245, 68.06),
    ("Coldplate",     1.445, T_AMB),  # HTC directly on TIM1 top (54x24)
]

# --- dT budget for the lidded case (stage = drop between consecutive nodes) ---
STAGES = [
    ("GPU die\n(active + Si carrier)", 71.40 - 64.38, "#7f8c8d"),
    ("TIM1\n(die <-> lid)",            64.38 - 44.55, "#c0392b"),  # bottleneck
    ("Lid\n(Cu, vertical)",            44.55 - 38.45, "#27ae60"),
    ("TIM2 + coldplate\n(spread + convection)", 38.45 - T_AMB, "#2e86c1"),
]
total = sum(s[1] for s in STAGES)

# --- data CSV -----------------------------------------------------------------
with open(os.path.join(OUT, FIG + "_data.csv"), "w", encoding="utf-8") as f:
    f.write("# Phase 3c (A) hotspot-column dT budget, GPU vertical path. sink=ambient 20C.\n")
    f.write("# node temps = object Tmax (C) at layer bottom face; source object_temperatures.csv.\n")
    f.write("case,node,z_mm,T_C\n")
    for nm, z, t in LID:     f.write(f"Run_055_lid,{nm},{z},{t}\n")
    for nm, z, t in LIDLESS: f.write(f"Run_036_lidless,{nm},{z},{t}\n")
    f.write("\n# dT budget (Run_055 lidded)\nstage,dT_C,percent\n")
    for nm, d, _ in STAGES:
        f.write(f'"{nm.replace(chr(10)," ")}",{d:.2f},{100*d/total:.1f}\n')
    f.write(f'"TOTAL above ambient",{total:.2f},100.0\n')

# --- figure -------------------------------------------------------------------
fig, (axp, axb) = plt.subplots(1, 2, figsize=(13.5, 6.0),
                               gridspec_kw={"width_ratios": [1.0, 1.15]})

# Panel 1: temperature vs height (vertical cross-section profile)
for data, col, lab, mk in [(LID, "#c0392b", "Run_055  lid 4mm x 65x65", "o-"),
                           (LIDLESS, "#2e86c1", "Run_036  lidless", "s--")]:
    z = [d[1] for d in data]; T = [d[2] for d in data]
    axp.plot(T, z, mk, color=col, lw=2.2, ms=7, label=lab, zorder=3)
# layer bands (lidded stack)
bands = [(0.510, 1.245, "GPU die/carrier", "#ecf0f1"),
         (1.245, 1.445, "TIM1", "#f5b7b1"),
         (1.445, 5.445, "Lid (Cu)", "#d5f5e3"),
         (5.445, 5.485, "TIM2", "#d6eaf8")]
for z0, z1, nm, c in bands:
    axp.axhspan(z0, z1, color=c, alpha=0.6, zorder=0)
    axp.text(76.5, (z0 + z1) / 2, nm, va="center", ha="left", fontsize=8, color="#555")
axp.axvline(T_AMB, color="k", ls=":", lw=1, alpha=0.6)
axp.text(T_AMB + 0.3, 5.0, "ambient 20 C", fontsize=8, color="k")
axp.set_xlabel("Hotspot-column temperature (\u00b0C)")
axp.set_ylabel("Height z (mm)  \u2191 toward coldplate")
axp.set_title("Temperature profile up the GPU hotspot column")
axp.set_xlim(18, 86)
axp.grid(True, ls=":", alpha=0.35)
axp.legend(loc="upper right", fontsize=8)

# Panel 2: dT budget bars (lidded)
names = [s[0] for s in STAGES]; vals = [s[1] for s in STAGES]; cols = [s[2] for s in STAGES]
y = np.arange(len(STAGES))[::-1]
axb.barh(y, vals, color=cols, edgecolor="black", lw=0.6)
for yi, v in zip(y, vals):
    axb.text(v + 0.4, yi, f"{v:.1f} \u00b0C  ({100*v/total:.0f}%)",
             va="center", ha="left", fontsize=10, fontweight="bold")
axb.set_yticks(y); axb.set_yticklabels(names, fontsize=9)
axb.set_xlabel("Temperature drop \u0394T (\u00b0C)")
axb.set_xlim(0, max(vals) * 1.35)
axb.set_title(f"\u0394T budget, best lid (total {total:.1f}\u00b0C above ambient)")
axb.grid(True, axis="x", ls=":", alpha=0.35)
axb.text(0.98, 0.04,
         "TIM1 (die\u2194lid) = single biggest material drop.\n"
         "Lid itself is cheap (6 \u00b0C); the rest is the\n"
         "cooling boundary / lateral spreading (area-driven).",
         transform=axb.transAxes, ha="right", va="bottom", fontsize=8,
         bbox=dict(boxstyle="round", fc="#fdf3e7", ec="#e67e22"))

fig.suptitle("Phase 3c (A): Where is the thermal bottleneck?  GPU hotspot \u0394T budget "
             "(BG39%, grease TIM2, adiabatic bottom)", fontsize=12, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(os.path.join(OUT, FIG + ".svg"))
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)

shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "P10 Phase 3c (A) - GPU hotspot dT budget (thermal bottleneck)\n"
        "============================================================\n"
        "Question: along the GPU hotspot vertical path, which layer drops the most\n"
        "temperature = the bottleneck? Argues whether the lid (or TIM2) is the\n"
        "problem, or something else.\n\n"
        "Method: node temp = each layer object's Tmax (C) from\n"
        "object_temperatures.csv (hotspot sits on the GPU column, so each layer's\n"
        "Tmax lies on the path). dT across a stage = drop between consecutive nodes.\n"
        "Sink = ambient 20 C (coldplate HTC 30000).\n\n"
        "RESULT (Run_055, best lid 4mm x 65x65, grease TIM2):\n"
        "  GPU die (active+Si carrier) : 7.0 C (14%)\n"
        "  TIM1 (die<->lid)            : 19.8 C (39%)  <-- BOTTLENECK\n"
        "  Lid (Cu, vertical)          : 6.1 C (12%)\n"
        "  TIM2 + coldplate conv/spread: 18.5 C (36%)\n"
        "  total above ambient         : 51.4 C\n"
        "-> The lid itself costs only ~6 C. The single biggest MATERIAL drop is\n"
        "   TIM1 (die<->lid interface). The remaining ~36% is the cooling boundary +\n"
        "   lateral spreading, which shrinks as lid area grows (why wider lid helps).\n"
        "   lidless (Run_036) starts hotter at the junction (74.8 vs 71.4) because its\n"
        "   small 54x24 convective area cannot pull the die-side cold -> lid lowers Tj.\n"
        "   ACTIONABLE: improve TIM1 (lower R'', e.g. thinner BLT / higher-k / direct\n"
        "   bond), not remove the lid.\n\n"
        "CAVEAT: Tmax of a thin wide layer is dominated by lateral spread, so per-stage\n"
        "dT is the hotspot-column drop (good for locating the bottleneck), not a pure\n"
        "1-D line probe. Last stage lumps TIM2 (tiny material R) + spreading + convection.\n"
        "A true vertical line-probe export would sharpen the last two stages.\n\n"
        "Files: " + FIG + "_data.csv, .png/.svg, this script.\n"
        "Source: 05_Results/Phase3c_grease_TIM2/Run_055.../ and Run_036.../object_temperatures.csv\n"
    )
print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
