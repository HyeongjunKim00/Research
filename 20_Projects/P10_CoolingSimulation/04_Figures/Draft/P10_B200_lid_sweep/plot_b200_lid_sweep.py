# -*- coding: utf-8 -*-
# plot_b200_lid_sweep.py
# -----------------------------------------------------------------------------
# B200 (2 GPU dies + 8 HBM, 75x75 pkg, lid 60.3x64.95) heat-spreader thickness
# sweep vs the LIDLESS baseline. Cold-plate HTC 15000, bottom adiabatic,
# TIM1&TIM2 k=8 (GPU 100 / HBM 300 / TIM2 100 um), HBM 8-high, ~972 W, coolant 20 C.
# Lid thicknesses 0.25 / 0.5 / 1 / 2 / 4 / 8 mm.  Lidless = no spreader, no TIM2,
# cold plate directly on TIM1 tops.
#
# (a) GPU & HBM peak vs lid thickness, with the lidless peaks as dashed lines.
#     GPU: a lid beats lidless only above ~0.6 mm (a thin lid, adding TIM2+lid
#     resistance, is WORSE than no lid); saturates by ~4 mm. HBM: lidless is
#     always coolest -- a lid (esp. thick) makes HBM hotter.
# (b) GPU hot-column decomposition (above 20 C), 4 blocks stacked:
#     TIM_GPU | HeatSpreader (vertical) | TIM2 | convection. The lid's own
#     vertical band grows (t/kA); TIM2 + convection collapse (spreading).
#
# Source: B200 runs 2026-11-17. object_temperatures.csv (peaks),
# hotcolumn_profile.csv (hot column at GPU hotspot, patch-avg 1x1 mm).
# Hyeongjun, 2026-11-17.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

THK = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 12.0, 16.0]
GPU_peak = [84.85, 82.49, 79.49, 76.29, 73.91, 73.83, 75.47, 77.61]  # U-turn: min ~8mm
HBM_peak = [50.17, 50.57, 51.47, 52.78, 54.69, 57.65, 60.29, 62.84]
# hot-column at the GPU hotspot
DIEtop = [77.68, 75.23, 72.12, 68.85, 66.43, 66.31, 67.93, 70.08]
dTIM   = [9.13, 9.57, 10.02, 10.40, 10.61, 10.75, 10.76, 10.80]  # TIM_GPU drop
dHS    = [0.42, 0.84, 1.65, 3.17, 5.88, 10.34, 14.07, 17.38]     # HeatSpreader vertical drop
LIDtop = [67.94, 64.62, 60.24, 55.06, 49.73, 44.99, 42.87, 41.68] # spreader top T
CPtop  = [60.44, 57.64, 53.94, 49.57, 45.08, 41.09, 39.30, 38.29] # TIM2 top T (cold-plate side)
AMB = 20.0
dTIM2 = [round(LIDtop[i] - CPtop[i], 2) for i in range(len(THK))]   # across TIM2
conv  = [round(CPtop[i] - AMB, 2) for i in range(len(THK))]         # TIM2 top -> coolant
# LIDLESS baseline (no spreader, no TIM2; cold plate on TIM1)
LIDLESS_GPU, LIDLESS_HBM = 82.19, 47.58

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..", "..", "04_Figures", "Draft", "P10_B200_lid_sweep"))
os.makedirs(OUT, exist_ok=True)

fig, (axa, axb) = plt.subplots(1, 2, figsize=(14.5, 5.9))

# (a) peaks vs thickness, with lidless lines
axa.plot(THK, GPU_peak, "o-", color="#b5651d", lw=2.3, ms=7, label="GPU peak (lid)")
axa.plot(THK, HBM_peak, "s-", color="#2e86ab", lw=2.3, ms=7, label="HBM peak (lid)")
axa.axhline(LIDLESS_GPU, color="#b5651d", ls="--", lw=1.6)
axa.axhline(LIDLESS_HBM, color="#2e86ab", ls="--", lw=1.6)
axa.text(0.27, LIDLESS_GPU + 0.4, "lidless GPU %.1f" % LIDLESS_GPU, color="#b5651d", fontsize=8.5)
axa.text(0.27, LIDLESS_HBM + 0.4, "lidless HBM %.1f" % LIDLESS_HBM, color="#2e86ab", fontsize=8.5)
for x, y in zip(THK, GPU_peak):
    axa.annotate("%.1f" % y, (x, y), textcoords="offset points", xytext=(0, 7), fontsize=8, ha="center", color="#b5651d")
# crossover: GPU lid curve crosses lidless between 0.5 and 1 mm
axa.axvspan(0.25, 0.6, color="#f3d6c0", alpha=0.5)
axa.text(0.37, 60.5, "lid WORSE\nthan lidless", color="#8c3b3b", fontsize=8.5, ha="center")
axa.set_xscale("log"); axa.minorticks_off(); axa.set_xticks(THK)
axa.set_xticklabels([("%g" % t) for t in THK]); axa.set_xlim(0.2, 18)
axa.set_xlabel("heat-spreader thickness  [mm]")
axa.set_ylabel("peak temperature  [C]")
axa.set_title("(a)  GPU / HBM peak vs lid thickness, vs LIDLESS")
axa.grid(alpha=0.3, which="both"); axa.legend(fontsize=9, loc="center right")

# (b) 4-block hot-column decomposition (above ambient)
x = np.arange(len(THK)); w = 0.62
b0 = np.zeros(len(THK))
for arr, col, lab in [(dTIM, "#b9b9b9", "TIM_GPU (0.1mm)"),
                      (dHS,  "#d1495b", "HeatSpreader (vertical)"),
                      (dTIM2,"#e8a33d", "TIM2 (0.1mm)"),
                      (conv, "#2e86ab", "convection (-> coolant)")]:
    axb.bar(x, arr, w, bottom=b0, color=col, label=lab)
    b0 = b0 + np.array(arr)
for xi, tot in zip(x, b0):
    axb.text(xi, tot + 1.0, "%.0f" % (tot + AMB), ha="center", fontsize=8)
axb.set_xticks(x); axb.set_xticklabels([("%g" % t) for t in THK])
axb.set_xlabel("heat-spreader thickness  [mm]")
axb.set_ylabel("GPU die-top temperature rise above 20 C  [C]")
axb.set_title("(b)  GPU hot-column: TIM_GPU / HeatSpreader / TIM2 / convection")
axb.legend(fontsize=8.5, loc="upper right"); axb.grid(alpha=0.25, axis="y")

fig.suptitle("B200 lid-thickness sweep vs lidless (2 GPU + 8 HBM, ~972 W, HTC 15000, "
             "lid 60.3x64.95, TIM k=8, coolant 20 C)", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.95])
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, "b200_lid_sweep.%s" % ext), dpi=200, bbox_inches="tight")

with open(os.path.join(OUT, "b200_lid_sweep.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["lid_thickness_mm", "GPU_peak_C", "HBM_peak_C",
                 "T_GPU_dietop_C",        # GPU die-top temperature (hot column)
                 "dT_in_TIM_GPU_C",       # drop across GPU TIM1 (0.1 mm)
                 "dT_in_HeatSpreader_C",  # vertical drop across the Cu spreader
                 "dT_in_TIM2_C",          # drop across TIM2 (0.1 mm, spreader top -> TIM2 top)
                 "dT_convection_C",       # TIM2 top -> coolant (cold-plate convection)
                 "T_HeatSpreader_top_C", "T_TIM2_top_C"])
    for i in range(len(THK)):
        wr.writerow([THK[i], GPU_peak[i], HBM_peak[i], DIEtop[i],
                     dTIM[i], dHS[i], dTIM2[i], conv[i], LIDtop[i], CPtop[i]])
    wr.writerow(["lidless", LIDLESS_GPU, LIDLESS_HBM, "", "", "", "", "", "", ""])
print("wrote", OUT)
print("GPU peak:", GPU_peak, "| lidless", LIDLESS_GPU)
