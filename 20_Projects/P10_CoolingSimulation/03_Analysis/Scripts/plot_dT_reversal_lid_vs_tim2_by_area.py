# -*- coding: utf-8 -*-
# plot_dT_reversal_lid_vs_tim2_by_area.py
# -----------------------------------------------------------------------------
# How the lid-vs-TIM2 heat-drop trade REVERSES with lid AREA (footprint scale p).
#
# A thicker lid always pays a vertical-conduction penalty (bigger Lid->TIM2 drop)
# but spreads heat better (smaller TIM2+convection drop). Whether thick beats
# thin depends on how much AREA the lid has to spread into. We compare a THICK
# lid (4 mm) against a THIN-ish lid (2 mm) across lid scale p and decompose the
# GPU-peak difference into the two competing drops.
#
# Source = Phase 3d, fixed full-cover footprint 54(1+p) x 24(1+p), adiabatic
# bottom, BG39, 574 W. Per-layer Tmax on the hot column from each run's
# object_temperatures.csv (retrieved 2026-11-12):
#   2 mm : Run_078..083 (S00..S10)
#   4 mm : Run_084..089 (S00..S10)
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PP = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
# per-layer Tmax [C]: GPU peak, TIM1, Lid, TIM2
T2 = {  # 2 mm  (Run_078..083)
 "GPU":[77.18,74.80,73.87,73.47,73.31,73.24],
 "TIM1":[70.12,67.78,66.86,66.47,66.31,66.24],
 "Lid":[49.93,47.94,47.15,46.82,46.68,46.62],
 "TIM2":[46.06,44.31,43.63,43.35,43.23,43.17]}
T4 = {  # 4 mm  (Run_084..089)
 "GPU":[78.18,74.72,73.06,72.23,71.80,71.56],
 "TIM1":[71.10,67.65,66.02,65.20,64.77,64.53],
 "Lid":[50.71,47.53,46.05,45.30,44.90,44.69],
 "TIM2":[43.57,40.95,39.71,39.07,38.74,38.56]}
AMB = 20.0

def dT_lid(T):  return [T["Lid"][i]-T["TIM2"][i] for i in range(len(PP))]   # across lid (vertical penalty)
def dT_t2(T):   return [T["TIM2"][i]-AMB        for i in range(len(PP))]    # TIM2 + convection (spreading)

lid2, lid4 = dT_lid(T2), dT_lid(T4)
t2_2, t2_4 = dT_t2(T2),  dT_t2(T4)
dGPU   = [T4["GPU"][i]-T2["GPU"][i] for i in range(len(PP))]   # 4mm - 2mm
penalty= [lid4[i]-lid2[i] for i in range(len(PP))]            # extra lid vertical drop of thick lid (+)
gain   = [t2_4[i]-t2_2[i] for i in range(len(PP))]            # reduced TIM2+conv drop of thick lid (-)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.normpath(os.path.join(
    HERE,"..","..","04_Figures","Draft","P10_dT_reversal_lid_vs_tim2_by_area"))
os.makedirs(OUT, exist_ok=True)

fig,(ax1,ax2)=plt.subplots(1,2,figsize=(13,5.3))

# ---- (a) the crossover in GPU peak ------------------------------------------
ax1.plot(PP, T2["GPU"], "s-", color="#2e86ab", lw=2.2, ms=7, label="2 mm lid")
ax1.plot(PP, T4["GPU"], "o-", color="#d1495b", lw=2.2, ms=7, label="4 mm lid")
# crossover (linear interp of dGPU sign change)
for i in range(len(PP)-1):
    if dGPU[i]*dGPU[i+1] < 0:
        xc = PP[i] + (0-dGPU[i])*(PP[i+1]-PP[i])/(dGPU[i+1]-dGPU[i])
        yc = T2["GPU"][i] + (T2["GPU"][i+1]-T2["GPU"][i])*(xc-PP[i])/(PP[i+1]-PP[i])
        ax1.axvline(xc, color="0.5", ls=":", lw=1.2)
        ax1.annotate("crossover p≈%.2f\n(thick lid takes over)"%xc, (xc,yc),
                     xytext=(xc+0.08,yc+1.2), fontsize=9,
                     arrowprops=dict(arrowstyle="->"))
        break
ax1.set_xlabel("lid scale  p   (footprint 54(1+p) x 24(1+p) mm)")
ax1.set_ylabel("GPU peak [C]")
ax1.set_title("(a)  thick vs thin lid: ranking reverses with AREA")
ax1.grid(alpha=0.3); ax1.legend(fontsize=10)

# ---- (b) decomposition: penalty vs gain, net flips sign ---------------------
ax2.plot(PP, penalty, "o-", color="#d1495b", lw=2.2, ms=7,
         label=r"lid penalty  $\Delta$(Lid-TIM2)  [4mm-2mm]")
ax2.plot(PP, gain, "s-", color="#2e86ab", lw=2.2, ms=7,
         label=r"spreading gain  $\Delta$(TIM2+conv)  [4mm-2mm]")
ax2.plot(PP, dGPU, "D-", color="black", lw=2, ms=6,
         label=r"net = $\Delta$GPU peak (4mm-2mm)")
ax2.axhline(0, color="0.3", lw=1)
# reversal marker on net
for i in range(len(PP)-1):
    if dGPU[i]*dGPU[i+1] < 0:
        xc = PP[i] + (0-dGPU[i])*(PP[i+1]-PP[i])/(dGPU[i+1]-dGPU[i])
        ax2.axvline(xc, color="0.5", ls=":", lw=1.2)
        ax2.annotate("reversal p≈%.2f"%xc, (xc,0), xytext=(xc+0.06,0.8),
                     fontsize=9, color="#555",
                     arrowprops=dict(arrowstyle="->", color="#555"))
        break
ax2.set_xlabel("lid scale  p")
ax2.set_ylabel("heat-drop difference  [C]   (4 mm - 2 mm)")
ax2.set_title("(b)  penalty ~flat, gain grows with area -> net flips")
ax2.grid(alpha=0.3); ax2.legend(fontsize=8.8, loc="center right")

fig.suptitle("Lid vs TIM2 heat-drop reversal with lid AREA  "
             "(Phase 3d, 2 mm Run_078-083 vs 4 mm Run_084-089, adiabatic bottom)",
             fontsize=11)
fig.tight_layout(rect=[0,0,1,0.95])
for ext in("png","svg"):
    fig.savefig(os.path.join(OUT,"dT_reversal_lid_vs_tim2_by_area.%s"%ext),
                dpi=200,bbox_inches="tight")

with open(os.path.join(OUT,"dT_reversal_lid_vs_tim2_by_area.csv"),"w",newline="",
          encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["lid_scale_p","GPU_2mm_C","GPU_4mm_C","dGPU_4-2_C",
                "dT_lid_2mm_C","dT_lid_4mm_C","lid_penalty_C",
                "dT_TIM2conv_2mm_C","dT_TIM2conv_4mm_C","spreading_gain_C"])
    for i,p in enumerate(PP):
        w.writerow([p,"%.2f"%T2["GPU"][i],"%.2f"%T4["GPU"][i],"%.2f"%dGPU[i],
                    "%.2f"%lid2[i],"%.2f"%lid4[i],"%.2f"%penalty[i],
                    "%.2f"%t2_2[i],"%.2f"%t2_4[i],"%.2f"%gain[i]])
print("wrote",OUT)
print("dGPU(4-2):", ["%.2f"%v for v in dGPU])
