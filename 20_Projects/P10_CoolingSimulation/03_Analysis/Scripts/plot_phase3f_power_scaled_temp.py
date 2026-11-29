# -*- coding: utf-8 -*-
# plot_phase3f_power_scaled_temp.py
# -----------------------------------------------------------------------------
# Phase 3f : GPU peak temperature vs lid design, as TOTAL module power is scaled
#            up (x1.0, x1.5, x2.0, ...). Same axes as the Phase 3d chart
#            (X = lid scale p, one line per lid thickness, Y = GPU peak C),
#            redrawn at several power multipliers to see how the lid thickness /
#            lid size effect grows with heat load.
#
# Linearity was verified directly (Run_150 x1 vs Run_151 x2): (T-20) is
# proportional to total power to <0.01%  [A: sim-measured, 2026-11-12]. So every
# scaled panel is exact, no re-solve:
#     T_GPU(m) = 20 + m * (T_GPU_nom - 20)
# where T_GPU_nom is the Phase 3d nominal (574 W) peak for that (thickness, p).
#
# Design space = Phase 3d, Run_060..089, full-cover lid 54(1+p) x 24(1+p):
#   lid thickness t = 0.25 / 0.5 / 1.0 / 2.0 / 4.0 mm ; lid scale p = 0..1.0
# GPU junction limit = 95 C (datasheet-class, drawn as a red line).
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm

# (thickness_mm, p, GPU_peak_nom_C)  -- Phase 3d nominal (574 W), from summaries
GPU_NOM = {
    0.25:[78.77,78.25,78.20,78.19,78.19,78.19],
    0.5 :[78.04,77.14,76.98,76.94,76.94,76.93],
    1.0 :[77.38,75.86,75.42,75.28,75.24,75.22],
    2.0 :[77.18,74.80,73.87,73.47,73.31,73.24],
    4.0 :[78.18,74.72,73.06,72.23,71.80,71.56],
}
PP   = [0.0,0.2,0.4,0.6,0.8,1.0]
THK  = [0.25,0.5,1.0,2.0,4.0]
AMB, GPU_LIM, P0 = 20.0, 95.0, 574.0
MULTS = [1.0, 1.5, 2.0, 2.5]           # total-power multipliers (x nominal 574 W)

def scaled(t, m):
    return [AMB + m*(v-AMB) for v in GPU_NOM[t]]

colors = cm.viridis(np.linspace(0.1, 0.9, len(THK)))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.normpath(os.path.join(
    HERE, "..", "..", "04_Figures", "Draft", "P10_Phase3f_power_scaled_temp"))
os.makedirs(OUT, exist_ok=True)

fig, axes = plt.subplots(2, 2, figsize=(13, 9), sharex=True)
for ax, m in zip(axes.ravel(), MULTS):
    for i, t in enumerate(THK):
        y = scaled(t, m)
        ax.plot(PP, y, "o-", color=colors[i], lw=2, ms=5,
                label=("%.2f mm"%t if t<1 else "%.0f mm"%t))
    ax.axhline(GPU_LIM, color="red", ls="--", lw=1.4)
    ax.text(0.02, GPU_LIM+ (2 if m>1 else 0.6), "GPU limit 95 C",
            color="red", fontsize=9, va="bottom")
    ax.set_title("x%.2f  total power = %d W" % (m, round(m*P0)))
    ax.grid(alpha=0.3)
    # ensure the 95 line is visible
    lo = min(min(scaled(t,m)) for t in THK)
    hi = max(max(scaled(t,m)) for t in THK)
    ax.set_ylim(min(lo, GPU_LIM)-2, max(hi, GPU_LIM)+3)
axes[0,0].legend(title="lid thickness", fontsize=8, loc="upper right")
for ax in axes[1,:]:
    ax.set_xlabel("lid scale  p   (footprint 54(1+p) x 24(1+p) mm)")
for ax in axes[:,0]:
    ax.set_ylabel("GPU peak  [C]")
fig.suptitle("Phase 3f  |  GPU peak vs lid design as total power scales "
             "(linear model, analytic from Phase 3d Run_060-089)", fontsize=12)
fig.tight_layout(rect=[0,0,1,0.96])
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT, "phase3f_power_scaled_temp.%s"%ext),
                dpi=200, bbox_inches="tight")

# ---- CSV: GPU peak at each (thickness, p, multiplier) -----------------------
import csv
with open(os.path.join(OUT,"phase3f_power_scaled_temp.csv"),"w",newline="",
          encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["power_mult","total_power_W","lid_thk_mm","lid_scale_p",
                                 "GPU_peak_nom_C","GPU_peak_scaled_C","over_95C"])
    for m in MULTS:
        for t in THK:
            for p,vn in zip(PP,GPU_NOM[t]):
                vs=AMB+m*(vn-AMB)
                w.writerow([m, round(m*P0), t, p, "%.2f"%vn, "%.2f"%vs,
                            "Y" if vs>GPU_LIM else "N"])
print("wrote", OUT)
# how far can total power go before the BEST design hits 95 C?
best_m = max(GPU_LIM-AMB)/0  if False else None
mmax = (GPU_LIM-AMB)/min(min(GPU_NOM[t])-AMB for t in THK)
print("best design (4mm,p=1.0) reaches 95C at x%.3f = %d W" % (mmax, round(mmax*P0)))
