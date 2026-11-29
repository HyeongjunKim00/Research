# -*- coding: utf-8 -*-
"""Layer temperature vs lid thickness (p=0) -- where does the dT drop happen?

Line graph requested by Hyeongjun: X = lid thickness, Y = temperature, one line
per layer along the vertical heat path. The VERTICAL GAP between two adjacent
lines = the dT across that layer, so you can read off which layer each thickness
condition loses its temperature in, and how that shifts with thickness.

Data source: object_temperatures.csv exported by the AEDT post step for each run
(per-object Tmax/Tmin). We take the Tmax of each layer on the hot column:
  GPU junction (peak) > GPU carrier > TIM1 > Lid (bottom) > TIM2 (conv. surface)
and the ambient (20 C) as the floor. [Same extraction as the stacked-bar figure;
Tmax locations can differ laterally -> this is the standard ~1D hot-column
approximation, as in the Phase 3c bottleneck analysis.]

Runs: Phase 3d p=0 (lid 54x24, HBM covered & cool ~60C, NO back-heating confound)
  0.25mm Run_060 | 0.5mm Run_066 | 1.0mm Run_072 | 2.0mm Run_078 | 4.0mm Run_084

Key story (visible as gaps):
  - Lid<->TIM2 gap (lid vertical conduction) OPENS UP with thickness:
       0.53 -> 1.05 -> 2.04 -> 3.87 -> 7.13 C  (~doubles per doubling = t/kA linear)
  - TIM2<->ambient gap (TIM2+convection, spreading-limited) SHRINKS:
       32.19 -> 30.47 -> 28.41 -> 26.06 -> 23.57 C  (thicker spreads better)
  - GPU junction (top line) = U-shaped, min at 2mm (penalty overtakes gain past 2mm).

Bundle: 04_Figures/Draft/<FIG>/  (image + data CSV + source CSVs + script + README).
"""
import os, csv, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = r"C:\Users\user\AppData\Local\Temp\claude\87dbf724cecb6914\d723d676-d380-4053-8f22-f2f16b26e670\scratchpad\verify_ushape"
RUN = {0.25: "Run_060_T025_S00", 0.5: "Run_066_T05_S00", 1.0: "Run_072_T10_S00",
       2.0: "Run_078_T20_S00", 4.0: "Run_084_T40_S00"}
THK = [0.25, 0.5, 1.0, 2.0, 4.0]
AMB = 20.0

def layers(run):
    rows = list(csv.DictReader(open(os.path.join(SRC, run + "__object_temperatures.csv"))))
    def mx(p):
        v = [float(r["Tmax_C"]) for r in rows if p(r) and r["Tmax_C"] != "nan"]
        return max(v)
    return dict(
        GPU  = mx(lambda r: r["group"] in ("gpu", "src_gpu")),
        Carr = mx(lambda r: r["name"] == "GPU_Carrier"),
        TIM1 = mx(lambda r: r["name"] == "TIM"),
        Lid  = mx(lambda r: r["name"] == "Lid"),
        TIM2 = mx(lambda r: r["name"] == "TIM2"),
    )

D = {t: layers(RUN[t]) for t in THK}
x = np.arange(len(THK))                       # even spacing (log2-like) for 0.25..4

# interface temperature lines (top -> bottom of the heat path)
LINES = [
    ("GPU junction (peak)", "GPU",  "#c0392b", "o"),
    ("GPU carrier",         "Carr", "#e67e22", "s"),
    ("TIM1 top",            "TIM1", "#f1c40f", "^"),
    ("Lid bottom",          "Lid",  "#27ae60", "D"),
    ("TIM2 / conv. surface","TIM2", "#2e86c1", "v"),
]
# bands between adjacent lines = dT across a layer (which layer the drop is in)
BANDS = [
    ("GPU die",            "GPU",  "Carr", "#f2d7d5"),
    ("GPU carrier",        "Carr", "TIM1", "#fae5d3"),
    ("TIM1 (die<->lid)",   "TIM1", "Lid",  "#fcf3cf"),
    ("Lid vertical",       "Lid",  "TIM2", "#d5f5e3"),
    ("TIM2 + convection",  "TIM2", None,   "#d6eaf8"),
]

fig, (axa, axb) = plt.subplots(1, 2, figsize=(15.5, 6.2))

# --- (A) absolute layer temperatures, shaded dT bands ------------------------
for (name, ktop, kbot, color) in BANDS:
    top = np.array([D[t][ktop] for t in THK])
    bot = np.array([D[t][kbot] for t in THK]) if kbot else np.full(len(THK), AMB)
    axa.fill_between(x, bot, top, color=color, zorder=1)
for name, key, color, mk in LINES:
    axa.plot(x, [D[t][key] for t in THK], mk + "-", color=color, lw=2, ms=7,
             label=name, zorder=3)
axa.axhline(AMB, color="k", ls="--", lw=1.4, zorder=2)
axa.text(x[-1], AMB + 0.4, "ambient 20\u00b0C", ha="right", va="bottom", fontsize=8)
# annotate the two decisive bands at the thick end
axa.annotate(f"Lid vertical \u0394T\n0.5\u21927.1\u00b0C (grows, t/kA)",
             xy=(4, (D[4.0]["Lid"] + D[4.0]["TIM2"]) / 2), xytext=(2.1, 58),
             fontsize=8.5, color="#1e7e34",
             arrowprops=dict(arrowstyle="->", color="#1e7e34"))
axa.annotate(f"TIM2+convection \u0394T\n32\u219224\u00b0C (shrinks, spreading)",
             xy=(4, (D[4.0]["TIM2"] + AMB) / 2), xytext=(1.6, 30),
             fontsize=8.5, color="#1f618d",
             arrowprops=dict(arrowstyle="->", color="#1f618d"))
axa.set_xticks(x); axa.set_xticklabels([f"{t}" for t in THK])
axa.set_xlabel("Lid thickness (mm)")
axa.set_ylabel("Temperature (\u00b0C)")
axa.set_ylim(AMB, 82)
axa.set_title("Layer temperature vs lid thickness (p=0)\ngap between lines = \u0394T across that layer")
axa.legend(fontsize=8, loc="upper right")
axa.grid(True, axis="y", ls=":", alpha=0.35)

# --- (B) per-layer dT vs thickness (which layer the drop is in) ---------------
dT = {
    "GPU die":           [D[t]["GPU"]  - D[t]["Carr"] for t in THK],
    "GPU carrier":       [D[t]["Carr"] - D[t]["TIM1"] for t in THK],
    "TIM1 (die<->lid)":  [D[t]["TIM1"] - D[t]["Lid"]  for t in THK],
    "Lid vertical":      [D[t]["Lid"]  - D[t]["TIM2"] for t in THK],
    "TIM2 + convection": [D[t]["TIM2"] - AMB          for t in THK],
}
BCOL = {"GPU die": "#c0392b", "GPU carrier": "#e67e22", "TIM1 (die<->lid)": "#f1c40f",
        "Lid vertical": "#27ae60", "TIM2 + convection": "#2e86c1"}
for name, vals in dT.items():
    axb.plot(x, vals, "o-", color=BCOL[name], lw=2, ms=6, label=name)
    axb.text(x[-1] + 0.06, vals[-1], f"{vals[-1]:.1f}", color=BCOL[name], fontsize=8, va="center")
axb.set_xticks(x); axb.set_xticklabels([f"{t}" for t in THK])
axb.set_xlabel("Lid thickness (mm)")
axb.set_ylabel("\u0394T across layer (\u00b0C)")
axb.set_title("\u0394T per layer vs thickness\nLid vertical rises (linear in t); convection falls (spreading)")
axb.legend(fontsize=8, loc="center right")
axb.grid(True, ls=":", alpha=0.35)

fig.suptitle("Phase 3d p=0 (lid 54\u00d724, HBM cool): per-layer temperature drop vs lid thickness "
             "(Run_060/066/072/078/084)", fontsize=11.5, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.95])

BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
FIG  = "P10_Phase3d_layer_temp_vs_thickness_p0"
OUT  = os.path.join(BASE, FIG); os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)
fig.savefig(os.path.join(OUT, FIG + ".svg"))

with open(os.path.join(OUT, FIG + "_data.csv"), "w", encoding="utf-8") as f:
    f.write("# Layer Tmax (C) on the hot column vs lid thickness, Phase 3d p=0 (lid 54x24).\n")
    f.write("# Source: object_temperatures.csv (AEDT post). ambient=20C.\n")
    f.write("thickness_mm,run,GPU_junction_peak,GPU_carrier,TIM1_top,Lid_bottom,TIM2_conv,"
            "dT_GPUdie,dT_carrier,dT_TIM1,dT_lid_vertical,dT_TIM2_convection\n")
    for t in THK:
        d = D[t]
        f.write(f"{t},{RUN[t]},{d['GPU']:.3f},{d['Carr']:.3f},{d['TIM1']:.3f},{d['Lid']:.3f},{d['TIM2']:.3f},"
                f"{d['GPU']-d['Carr']:.3f},{d['Carr']-d['TIM1']:.3f},{d['TIM1']-d['Lid']:.3f},"
                f"{d['Lid']-d['TIM2']:.3f},{d['TIM2']-AMB:.3f}\n")
for t in THK:
    shutil.copy2(os.path.join(SRC, RUN[t] + "__object_temperatures.csv"),
                 os.path.join(OUT, RUN[t] + "__object_temperatures.csv"))
shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "Per-layer temperature drop vs lid thickness - Phase 3d p=0 (Run_060/066/072/078/084)\n"
        "===================================================================================\n"
        "Line graph: X = lid thickness {0.25,0.5,1,2,4} mm, Y = temperature. One line per\n"
        "layer on the vertical heat path (GPU junction peak > GPU carrier > TIM1 > Lid\n"
        "bottom > TIM2/convection surface); ambient 20C floor. The GAP between two adjacent\n"
        "lines = the dT across that layer -> shows where each thickness loses its heat.\n"
        "Panel B plots those per-layer dT directly vs thickness.\n\n"
        "SOURCE: object_temperatures.csv exported by the AEDT post step per run (per-object\n"
        "Tmax/Tmin). Layer value = object Tmax on the hot column. Tmax locations can differ\n"
        "laterally between layers, so this is the standard ~1D hot-column approximation\n"
        "(same method as the Phase 3c bottleneck dT-budget). p=0 chosen: lid 54x24 covers\n"
        "the HBMs (HBM ~60C) so there is NO HBM back-heating confound.\n\n"
        "NUMBERS (Tmax, C):\n"
        "  thk    GPUpk  Carr   TIM1   Lid    TIM2   | dT_lid  dT_conv\n"
        + "".join(f"  {t:<5} {D[t]['GPU']:6.2f} {D[t]['Carr']:6.2f} {D[t]['TIM1']:6.2f} "
                 f"{D[t]['Lid']:6.2f} {D[t]['TIM2']:6.2f} | {D[t]['Lid']-D[t]['TIM2']:6.2f} "
                 f"{D[t]['TIM2']-AMB:6.2f}\n" for t in THK)
        + "\nWHAT THE GRAPH SHOWS:\n"
        "- Lid-vertical dT (Lid bottom -> TIM2) OPENS with thickness: 0.53,1.05,2.04,3.87,\n"
        "  7.13 C -- ~doubles per thickness doubling => vertical resistance t/kA LINEAR in t.\n"
        "- TIM2+convection dT (TIM2 -> ambient) SHRINKS: 32.19,30.47,28.41,26.06,23.57 C --\n"
        "  thicker lid spreads heat over more of the 54x24 convection area (spreading gain).\n"
        "- GPU junction (top line) is U-shaped, min at 2mm: below 2mm the shrinking\n"
        "  convection dT wins; above 2mm the growing lid-vertical dT wins -> peak rises again.\n"
        "- TIM1 band (~20C) is the single biggest drop and is ~thickness-independent (the\n"
        "  known bottleneck); GPU die / carrier bands are small and flat.\n\n"
        "Files: " + FIG + "_data.csv, .png/.svg, the 5 source object_temperatures.csv, script.\n"
    )
print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
