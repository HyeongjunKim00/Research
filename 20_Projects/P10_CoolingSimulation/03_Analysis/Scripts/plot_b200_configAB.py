# -*- coding: utf-8 -*-
# plot_b200_configAB.py
# -----------------------------------------------------------------------------
# B200 lid-thickness sweep: effect of lid footprint + TIM2 change.
#   A: lid 85x85,     TIM2 40 um  k=5.2 (grease)
#   B: lid 60.3x64.95, TIM2 100 um k=8   (same polymer as TIM1)   <- current
# Both: 2 GPU dies + 8 HBM, ~972 W, HTC 15000, bottom adiabatic, TIM1 k=8.
# Shows the smaller lid + thicker TIM2 raise GPU/HBM peak, more so for thick lids.
# Hyeongjun, 2026-11-17.
# -----------------------------------------------------------------------------
import os, csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

THK = [0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
GPU_A = [84.49, 82.61, 80.33, 77.27, 73.66, 71.54, 70.17, 69.27]
GPU_B = [86.95, 84.94, 82.56, 79.53, 76.31, 74.73, 73.93, 73.57]
HBM_A = [48.27, 48.62, 49.11, 49.71, 50.24, 50.48, 50.64, 50.79]
HBM_B = [49.74, 49.77, 50.26, 51.20, 52.53, 53.55, 54.44, 55.24]

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..", "..", "04_Figures", "Draft", "P10_B200_configAB"))
os.makedirs(OUT, exist_ok=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), sharex=True)
for ax, A, B, lab, cA, cB in [
    (ax1, GPU_A, GPU_B, "GPU peak", "#e3b778", "#b5651d"),
    (ax2, HBM_A, HBM_B, "HBM peak", "#9bc3dd", "#2e86ab")]:
    ax.plot(THK, A, "o--", color=cA, lw=2, ms=6, label="A: lid 85x85, TIM2 40um/k5.2")
    ax.plot(THK, B, "s-",  color=cB, lw=2.3, ms=7, label="B: lid 60x65, TIM2 100um/k8 (current)")
    ax.set_xscale("log"); ax.minorticks_off(); ax.set_xticks(THK)
    ax.set_xticklabels([("%g" % t) for t in THK]); ax.set_xlim(0.08, 6)
    ax.set_xlabel("heat-spreader thickness [mm]")
    ax.set_title("%s vs lid thickness" % lab)
    ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8.5)
ax1.set_ylabel("peak temperature [C]")
# annotate delta at 5mm on GPU
ax1.annotate("+4.3 C at 5mm\n(smaller lid hurts\nmore when thick)", (5, GPU_B[-1]),
             xytext=(1.3, 86), fontsize=9, color="#b5651d",
             arrowprops=dict(arrowstyle="->", color="#b5651d"))
fig.suptitle("B200 lid sweep: effect of shrinking the spreader (85->60x65) + "
             "TIM2 (40um grease -> 100um polymer)", fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.95])
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, "b200_configAB.%s" % ext), dpi=200, bbox_inches="tight")

with open(os.path.join(OUT, "b200_configAB.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["lid_mm", "GPU_A_85x85", "GPU_B_60x65", "HBM_A_85x85", "HBM_B_60x65"])
    for i in range(len(THK)):
        w.writerow([THK[i], GPU_A[i], GPU_B[i], HBM_A[i], HBM_B[i]])
print("wrote", OUT)
