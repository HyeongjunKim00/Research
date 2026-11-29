# -*- coding: utf-8 -*-
# plot_b200_Rconv.py  --  heat-spreader optimal-thickness trade-off (GPU).
# -----------------------------------------------------------------------------
# Two resistances vs lid thickness, at the GPU hot column (HTC 15000, lid 60.3x64.95):
#   R_lid+TIM2       = (dT_HeatSpreader + dT_TIM2)/Q  -> INCREASES (t/kA)
#   R_ColdPlate/Conv = (T_TIM2_top - 20)/Q            -> DECREASES (spreading
#                       enlarges the effective cold-plate area)
# They CROSS at ~13.6 mm (captured by the 12 & 16 mm extension). Note the GPU
# peak itself bottoms out EARLIER (~8 mm): the peak optimum is where the MARGINAL
# rates balance (total R minimized), which precedes the absolute-curve crossing.
# Q = 972 W (module). Source: B200 lid sweep 0.25..16 mm hot-column, 2026-11-17.
# Hyeongjun, 2026-11-17.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

THK   = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 12.0, 16.0]
dHS   = [0.42, 0.84, 1.65, 3.17, 5.88, 10.34, 14.07, 17.38]
dTIM2 = [7.50, 6.98, 6.30, 5.49, 4.65, 3.90, 3.57, 3.39]
CPtop = [60.44, 57.64, 53.94, 49.57, 45.08, 41.09, 39.30, 38.29]
AMB, Q = 20.0, 972.0
R_add  = [round((dHS[i] + dTIM2[i]) / Q, 5) for i in range(len(THK))]
R_conv = [round((CPtop[i] - AMB) / Q, 5) for i in range(len(THK))]

# crossing by linear interpolation on the bracketing segment (12-16 mm)
def crossing(xs, a, b):
    for i in range(len(xs) - 1):
        d0, d1 = a[i] - b[i], a[i+1] - b[i+1]
        if d0 == 0: return xs[i], a[i]
        if d0 * d1 < 0:
            f = d0 / (d0 - d1); return xs[i] + f*(xs[i+1]-xs[i]), a[i] + f*(a[i+1]-a[i])
    return None, None
tc, yc = crossing(THK, R_add, R_conv)

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..", "..", "04_Figures", "Draft", "P10_B200_Rconv"))
os.makedirs(OUT, exist_ok=True)

fig, ax = plt.subplots(figsize=(8.4, 5.9))
ax.plot(THK, R_add,  "o-", color="#d1495b", lw=2.4, ms=8, label="R(lid + TIM2)  -- conduction added")
ax.plot(THK, R_conv, "s-", color="#2e86ab", lw=2.4, ms=8, label="R(cold plate / convection)  -- removed by spreading")
if tc:
    ax.plot([tc], [yc], "*", color="k", ms=16, zorder=5)
    ax.annotate("crossing ~%.1f mm\n(R_lid+TIM2 = R_conv)" % tc, (tc, yc),
                xytext=(3.0, 0.030), fontsize=9.5, arrowprops=dict(arrowstyle="->", color="0.3"))
# mark the GPU-peak optimum (~8 mm, from the sweep)
ax.axvline(8.0, color="#2e7d32", ls="--", lw=1.3)
ax.text(8.0, 0.0425, "GPU peak min ~8 mm\n(marginal balance)", color="#2e7d32", fontsize=8.5, ha="center")
ax.set_xscale("log"); ax.minorticks_off()
ax.set_xticks(THK); ax.set_xticklabels([("%g" % t) for t in THK]); ax.set_xlim(0.2, 18)
ax.set_xlabel("heat-spreader thickness  [mm]")
ax.set_ylabel("thermal resistance  [K/W]   (= dT / 972 W)")
ax.set_title("GPU: added lid+TIM2 resistance vs cold-plate/convection resistance\n"
             "(they cross at ~13.6 mm; HTC 15000)")
ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=9, loc="center left")
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, "b200_Rconv.%s" % ext), dpi=200, bbox_inches="tight")

with open(os.path.join(OUT, "b200_Rconv.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["lid_thickness_mm", "R_lid_TIM2_KW", "R_ColdPlate_Conv_KW",
                "dT_lid_TIM2_C", "dT_ColdPlate_Conv_C"])
    for i in range(len(THK)):
        w.writerow([THK[i], R_add[i], R_conv[i], round(dHS[i]+dTIM2[i],2), round(CPtop[i]-AMB,2)])
print("wrote", OUT, "| crossing ~ %.2f mm" % (tc if tc else -1))
