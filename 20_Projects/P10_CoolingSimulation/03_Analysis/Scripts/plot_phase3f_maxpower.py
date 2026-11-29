# -*- coding: utf-8 -*-
# plot_phase3f_maxpower.py
# -----------------------------------------------------------------------------
# Phase 3f : Maximum sustainable module power (analytic, no power sweep).
#
# The HBM-on-GPU 2.5D model is conduction + convection with constant k, constant
# h (h_top = 30000) and fixed ambient (20 C). The linearity batch (Run_150 x1 vs
# Run_151 x2) confirmed (T - 20) is proportional to total power to <0.01% error:
#   GPU ratio 2.000, HBM ratio 2.000 at 2x power.  [A: sim-measured, 2026-11-12]
#
# Therefore, for ANY existing nominal (574 W) run we can scale power analytically
# until the first device hits its junction limit:
#   GPU limit  T_GPU  = 95 C  -> power multiplier m_G = 75 / (T_GPU_nom  - 20)
#   HBM limit  T_HBM  = 85 C  -> power multiplier m_H = 65 / (T_HBM_nom  - 20)
#   P_max = min(m_G, m_H) * 574 W ;  limiter = whichever gives the smaller m.
#
# Design space = Phase 3d (Run_060..089, full-cover lid 54(1+p) x 24(1+p)):
#   lid thickness t = 0.25 / 0.5 / 1.0 / 2.0 / 4.0 mm
#   lid scale     p = 0 / 0.2 / 0.4 / 0.6 / 0.8 / 1.0
# Data below = each run's nominal GPU_peak and HBM_base (from summary_quick.txt).
#
# Limits: GPU junction 95 C, DRAM/HBM 85 C (datasheet class values; not swept).
# Nominal module power P0 = 574 W (P_GPU 414 + 4 x 40 W HBM stacks).
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import csv, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm

# (thickness_mm, p, GPU_peak_C, HBM_base_C, run)  -- Phase 3d nominal (574 W)
DATA = [
    (0.25,0.0,78.77,60.56,"Run_060"),(0.25,0.2,78.25,59.93,"Run_061"),
    (0.25,0.4,78.20,59.89,"Run_062"),(0.25,0.6,78.19,59.88,"Run_063"),
    (0.25,0.8,78.19,59.87,"Run_064"),(0.25,1.0,78.19,59.87,"Run_065"),
    (0.5,0.0,78.04,60.82,"Run_066"),(0.5,0.2,77.14,59.71,"Run_067"),
    (0.5,0.4,76.98,59.57,"Run_068"),(0.5,0.6,76.94,59.55,"Run_069"),
    (0.5,0.8,76.94,59.54,"Run_070"),(0.5,1.0,76.93,59.53,"Run_071"),
    (1.0,0.0,77.38,61.47,"Run_072"),(1.0,0.2,75.86,59.57,"Run_073"),
    (1.0,0.4,75.42,59.21,"Run_074"),(1.0,0.6,75.28,59.11,"Run_075"),
    (1.0,0.8,75.24,59.07,"Run_076"),(1.0,1.0,75.22,59.06,"Run_077"),
    (2.0,0.0,77.18,62.85,"Run_078"),(2.0,0.2,74.80,59.85,"Run_079"),
    (2.0,0.4,73.87,59.03,"Run_080"),(2.0,0.6,73.47,58.73,"Run_081"),
    (2.0,0.8,73.31,58.61,"Run_082"),(2.0,1.0,73.24,58.56,"Run_083"),
    (4.0,0.0,78.18,65.48,"Run_084"),(4.0,0.2,74.72,61.12,"Run_085"),
    (4.0,0.4,73.06,59.52,"Run_086"),(4.0,0.6,72.23,58.83,"Run_087"),
    (4.0,0.8,71.80,58.49,"Run_088"),(4.0,1.0,71.56,58.31,"Run_089"),
]
AMB, GPU_LIM, HBM_LIM, P0 = 20.0, 95.0, 85.0, 574.0

THK = [0.25, 0.5, 1.0, 2.0, 4.0]
PP  = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]

def rec(t, g, h):
    mG = (GPU_LIM - AMB) / (g - AMB)
    mH = (HBM_LIM - AMB) / (h - AMB)
    m  = min(mG, mH)
    return mG, mH, m * P0, ("GPU" if mG < mH else "HBM")

# ---- write results CSV ------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.normpath(os.path.join(
    HERE, "..", "..", "04_Figures", "Draft", "P10_Phase3f_maxpower"))
os.makedirs(OUT, exist_ok=True)
csv_path = os.path.join(OUT, "phase3f_maxpower.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["run","lid_thk_mm","lid_scale_p","GPU_peak_nom_C","HBM_base_nom_C",
                "m_GPU","m_HBM","P_max_W","P_max_over_nominal","limiter"])
    for t, p, g, h, r in DATA:
        mG, mH, pmax, lim = rec(t, g, h)
        w.writerow([r, t, p, g, h, "%.4f"%mG, "%.4f"%mH,
                    "%.1f"%pmax, "%.4f"%(pmax/P0), lim])

# grid for plotting
Z = np.zeros((len(THK), len(PP)))
LIMG = np.empty((len(THK), len(PP)), dtype=object)
look = {(t,p):(g,h,r) for t,p,g,h,r in DATA}
for i,t in enumerate(THK):
    for j,p in enumerate(PP):
        g,h,r = look[(t,p)]
        _,_,pmax,lim = rec(t,g,h)
        Z[i,j] = pmax; LIMG[i,j] = lim

# ---- figure -----------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))

# panel 1: P_max vs p, one line per thickness
colors = cm.viridis(np.linspace(0.1, 0.9, len(THK)))
for i,t in enumerate(THK):
    ax1.plot(PP, Z[i,:], "o-", color=colors[i], lw=2, ms=6,
             label="%.2f mm" % t if t < 1 else "%.0f mm" % t)
ax1.axhline(P0, color="0.5", ls="--", lw=1)
ax1.text(0.02, P0+4, "nominal 574 W", color="0.4", fontsize=9)
ax1.set_xlabel("lid scale  p   (footprint = 54(1+p) x 24(1+p) mm)")
ax1.set_ylabel("max sustainable module power  P_max  [W]")
ax1.set_title("(a)  P_max vs lid scale (all GPU-limited, 95 C)")
ax1.grid(alpha=0.3)
ax1.legend(title="lid thickness", fontsize=9, loc="lower right")

# panel 2: heatmap thickness x p
im = ax2.imshow(Z, origin="lower", aspect="auto", cmap="inferno",
                extent=[-0.5, len(PP)-0.5, -0.5, len(THK)-0.5])
ax2.set_xticks(range(len(PP))); ax2.set_xticklabels(["%.1f"%p for p in PP])
ax2.set_yticks(range(len(THK))); ax2.set_yticklabels(["%.2f"%t for t in THK])
ax2.set_xlabel("lid scale  p")
ax2.set_ylabel("lid thickness  [mm]")
ax2.set_title("(b)  P_max [W] grid   (L=limiter)")
for i in range(len(THK)):
    for j in range(len(PP)):
        ax2.text(j, i, "%d\n%s" % (round(Z[i,j]), LIMG[i,j]),
                 ha="center", va="center", fontsize=7.5,
                 color="white" if Z[i,j] < Z.max()*0.82 else "black")
cbar = fig.colorbar(im, ax=ax2); cbar.set_label("P_max [W]")

fig.suptitle("Phase 3f  |  Max sustainable module power  (GPU 95 C / HBM 85 C, "
             "linear model, analytic from Phase 3d Run_060-089)", fontsize=11)
fig.tight_layout(rect=[0,0,1,0.95])
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT, "phase3f_maxpower.%s"%ext),
                dpi=200, bbox_inches="tight")
print("wrote", OUT)
print("best:", max(DATA, key=lambda d: rec(d[0],d[2],d[3])[2])[4],
      "%.1f W" % max(rec(t,g,h)[2] for t,p,g,h,r in DATA))
