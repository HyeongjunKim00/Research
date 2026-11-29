# -*- coding: utf-8 -*-
# plot_budget_vs_area_by_thickness.py
# -----------------------------------------------------------------------------
# Per-thickness picture of how the lid's job changes as footprint scale p grows.
# Thin lid = almost a pure VERTICAL heat path (tiny own drop, and widening it
# barely helps because it cannot carry heat sideways). Thick lid = a lateral
# SPREADER: it has a vertical drop of its own, but widening the footprint lets it
# push heat out over more cold-plate area, so the TIM2+convection drop collapses.
#
# TOP row (one panel per thickness): stacked vertical temperature budget vs p,
#   segments sum to GPU_peak-20 (= theta_JA x 574 W):
#     above-lid (GPU - LidMax)   ~ die + TIM1, roughly constant
#     lid vertical (LidMax-TIM2) ~ conduction straight through the lid
#     TIM2+convection (TIM2-20)  ~ spreading + heat removal at the cold plate
# BOTTOM row: lid IN-PLANE lateral drop (LidMax - LidMin) vs p, all thicknesses
#   = the sideways temperature drop that appears as the lid spreads heat outward.
#
# Source: Phase 3d, full-cover 54(1+p)x24(1+p), adiabatic bottom, BG39, 574 W.
# Per-object Tmax/Tmin on the hot column from object_temperatures.csv (2026-11-12):
#   0.25 Run_060-065 / 0.5 Run_066-071 / 1 Run_072-077 / 2 Run_078-083 / 4 Run_084-089.
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib import cm

PP = [0.0,0.2,0.4,0.6,0.8,1.0]
D = {  # thickness: [GPU, LidMax, LidMin, TIM2Max] each length 6
 0.25:[[78.77,78.25,78.20,78.19,78.19,78.19],[52.72,52.37,52.33,52.33,52.33,52.32],
       [26.55,20.28,20.02,20.01,20.01,20.00],[52.19,51.84,51.80,51.80,51.80,51.80]],
 0.5 :[[78.04,77.14,76.98,76.94,76.94,76.93],[51.52,50.86,50.74,50.72,50.71,50.71],
       [27.90,20.80,20.10,20.02,20.01,20.00],[50.47,49.83,49.71,49.68,49.68,49.68]],
 1.0 :[[77.38,75.86,75.42,75.28,75.24,75.22],[50.45,49.28,48.93,48.83,48.80,48.79],
       [29.46,21.79,20.39,20.09,20.02,20.01],[48.41,47.30,46.98,46.88,46.85,46.84]],
 2.0 :[[77.18,74.80,73.87,73.47,73.31,73.24],[49.93,47.94,47.15,46.82,46.68,46.62],
       [31.30,23.34,21.10,20.37,20.13,20.05],[46.06,44.31,43.63,43.35,43.23,43.17]],
 4.0 :[[78.18,74.72,73.06,72.23,71.80,71.56],[50.71,47.53,46.05,45.30,44.90,44.69],
       [33.39,25.43,22.42,21.10,20.51,20.24],[43.57,40.95,39.71,39.07,38.74,38.56]],
}
THK = [0.25,0.5,1.0,2.0,4.0]
AMB = 20.0
C_above, C_lid, C_t2 = "#b9b9b9", "#d1495b", "#2e86ab"

def parts(t):
    GPU,LMX,LMN,T2 = D[t]
    above = [GPU[i]-LMX[i] for i in range(6)]   # die + TIM1
    lidv  = [LMX[i]-T2[i]  for i in range(6)]    # vertical through lid
    t2c   = [T2[i]-AMB     for i in range(6)]    # TIM2 + convection
    latd  = [LMX[i]-LMN[i] for i in range(6)]    # in-plane lateral drop
    return above,lidv,t2c,latd

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..","..","04_Figures","Draft","P10_budget_vs_area_by_thickness"))
os.makedirs(OUT, exist_ok=True)

fig = plt.figure(figsize=(16.5,8.4))
gs = gridspec.GridSpec(2,5, height_ratios=[2.0,1.15], hspace=0.34, wspace=0.12)

ymax = max(D[t][0][0]-AMB for t in THK) + 3
for j,t in enumerate(THK):
    ax = fig.add_subplot(gs[0,j])
    above,lidv,t2c,latd = parts(t)
    ax.stackplot(PP, above, lidv, t2c, colors=[C_above,C_lid,C_t2],
                 labels=["above-lid (die+TIM1)","lid vertical (Lid-TIM2)","TIM2+convection (TIM2-20)"])
    ax.plot(PP, [D[t][0][i]-AMB for i in range(6)], "k-", lw=1.0)  # total outline
    ax.set_title("%s mm" % ("%.2f"%t if t<1 else "%.0f"%t), fontsize=11)
    ax.set_xlim(0,1); ax.set_ylim(0,ymax)
    ax.set_xticks([0,0.5,1.0])
    if j==0: ax.set_ylabel("vertical temp budget\nΔT = GPU-20 [C]  (=R x574W)", fontsize=9)
    else: ax.set_yticklabels([])
    ax.set_xlabel("scale p", fontsize=9)
    # annotate the lid-vertical band thickness at p=0 and p=1
    ax.text(0.5, above[0]+lidv[0]/2, "", fontsize=7)

# bottom: lateral in-plane drop vs p for all thicknesses
axb = fig.add_subplot(gs[1,:])
cols = cm.viridis(np.linspace(0.1,0.9,5))
for k,t in enumerate(THK):
    _,_,_,latd = parts(t)
    axb.plot(PP, latd, "o-", color=cols[k], lw=2, ms=5,
             label="%s mm"%("%.2f"%t if t<1 else "%.0f"%t))
axb.set_xlabel("lid scale  p   (footprint 54(1+p) x 24(1+p) mm)")
axb.set_ylabel("lid in-plane lateral drop\nLidMax - LidMin  [C]")
axb.set_title("lateral (sideways) heat drop inside the lid — grows as heat is pushed out to the widening footprint")
axb.grid(alpha=0.3); axb.set_xlim(0,1)
axb.legend(title="lid thickness", fontsize=8.5, ncol=5, loc="lower right")

# shared legend for the stacked segments
h,l = fig.axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=3, fontsize=9.5, bbox_to_anchor=(0.5,0.965))
fig.suptitle("How the lid's role changes with footprint area, per thickness  "
             "(Phase 3d, adiabatic bottom, 574 W)", fontsize=12, y=1.0)
fig.tight_layout(rect=[0,0,1,0.93])
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT,"budget_vs_area_by_thickness.%s"%ext),dpi=200,bbox_inches="tight")

# ---- lidless reference (Run_036_Lidless_BG39v2): no Lid, no TIM2; HTC applied
# directly on the TIM1 top surface. With no lid, TIM1 ITSELF is the top spreader,
# so its own vertical drop maps onto the lid_vertical slot (not hidden in conv).
# TIM1 vertical drop measured FROM THE FIELD (post_tim1_lidless.py, 2026-11-13):
#   exported T on TIM1 bottom z=1.246 and top z=1.444, 0.1 mm grid.
#   hotspot x=32.5 y=28.1: bottom 67.96, top 49.70  ->  vertical drop 18.26 C [A].
#   (matches the earlier 1D estimate 18.4 C to 0.14 C.)
#   GPU 74.83; object TIM1max/min 68.06/22.07 (object_temperatures.csv) for lateral.
# AREA-INDEPENDENT (convection acts on the fixed TIM1 footprint 54x24) -> constant
# across p. Column remap for lidless, stack still sums to GPU-20 = 54.83:
#   above_lid_dT   = GPU - TIM1_bottom (field) = 74.83 - 67.96  (die+carrier)  = 6.87
#   lid_vertical_dT= TIM1_bottom - TIM1_top (field) = 67.96 - 49.70            = 18.26
#                    ^ TIM1 is the spreader here; this is its real vertical drop
#   TIM2+conv_dT   = TIM1_top (field) - 20 = 49.70 - 20                        = 29.70
#   lateral_inplane_dT = object TIM1max - TIM1min = 68.06 - 22.07              = 45.99
LIDLESS = {"GPU":74.83, "TIM1_bot":67.96, "TIM1_top":49.70,
           "TIM1max":68.06, "TIM1min":22.07}
ll_above = LIDLESS["GPU"]      - LIDLESS["TIM1_bot"]  # 6.87 : die+carrier -> TIM1 bottom
ll_lidv  = LIDLESS["TIM1_bot"] - LIDLESS["TIM1_top"]  # 18.26: TIM1 vertical (spreader cond.)
ll_t2c   = LIDLESS["TIM1_top"] - AMB                  # 29.70: TIM1 top -> convection -> ambient
ll_lat   = LIDLESS["TIM1max"]  - LIDLESS["TIM1min"]   # 45.99: TIM1 in-plane span

with open(os.path.join(OUT,"budget_vs_area_by_thickness.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["thk_mm","p","GPU_peak_C","above_lid_dT","lid_vertical_dT","TIM2+conv_dT","lateral_inplane_dT"])
    # lidless first (thk_mm = 0), constant across p
    for p in PP:
        w.writerow([0,p,"%.2f"%LIDLESS["GPU"],"%.2f"%ll_above,"%.2f"%ll_lidv,
                    "%.2f"%ll_t2c,"%.2f"%ll_lat])
    for t in THK:
        above,lidv,t2c,latd = parts(t)
        for i,p in enumerate(PP):
            w.writerow([t,p,"%.2f"%D[t][0][i],"%.2f"%above[i],"%.2f"%lidv[i],"%.2f"%t2c[i],"%.2f"%latd[i]])
print("wrote",OUT)
for t in THK:
    a,lv,tc,ld = parts(t)
    print("%4s mm: lid_vert p0=%.2f p1=%.2f | TIM2conv p0=%.2f p1=%.2f | lateral p0=%.2f p1=%.2f"
          %(t,lv[0],lv[5],tc[0],tc[5],ld[0],ld[5]))
