# -*- coding: utf-8 -*-
# plot_knee_spreading_evidence.py
# -----------------------------------------------------------------------------
# EVIDENCE for the "knee" in GPU peak vs lid scale p: why the 4 mm curve drops
# steeply then flattens. Hypothesis was a copper lateral-vs-vertical resistance
# CROSSING. The data refines it:
#   (1) lateral in-lid gradient (LidMax-LidMin) is ALWAYS >> vertical through-lid
#       drop (LidMax-TIM2Max) -> they never cross. So the knee is NOT a
#       lateral=vertical resistance crossing.
#   (2) The knee is the SATURATION OF EFFECTIVE SPREADING AREA: the lid corner
#       (LidMin) cools to ambient (20 C). Beyond that, added footprint is "dead"
#       copper at ambient that carries no heat, so the benefit flattens.
#   (3) That saturation p* moves to LARGER p for THICKER lids (corner stays warm
#       longer), tracking the copper fin spreading length L ~ sqrt(k*t/h): this
#       IS the lateral/vertical coupling the hypothesis was reaching for, but it
#       is an area-saturation, not a curve crossing.
#
# Source: Phase 3d, full-cover 54(1+p)x24(1+p), adiabatic bottom, BG39, 574 W.
# Per-object Tmax/Tmin on hot column from object_temperatures.csv (2026-11-12):
#   1 mm Run_072..077 ; 2 mm Run_078..083 ; 4 mm Run_084..089.
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PP = [0.0,0.2,0.4,0.6,0.8,1.0]
GPU = {1:[77.38,75.86,75.42,75.28,75.24,75.22],
       2:[77.18,74.80,73.87,73.47,73.31,73.24],
       4:[78.18,74.72,73.06,72.23,71.80,71.56]}
LIDMAX={1:[50.45,49.28,48.93,48.83,48.80,48.79],
        2:[49.93,47.94,47.15,46.82,46.68,46.62],
        4:[50.71,47.53,46.05,45.30,44.90,44.69]}
LIDMIN={1:[29.46,21.79,20.39,20.09,20.02,20.01],
        2:[31.30,23.34,21.10,20.37,20.13,20.05],
        4:[33.39,25.43,22.42,21.10,20.51,20.24]}
TIM2MAX={1:[48.41,47.30,46.98,46.88,46.85,46.84],
         2:[46.06,44.31,43.63,43.35,43.23,43.17],
         4:[43.57,40.95,39.71,39.07,38.74,38.56]}
AMB=20.0
COL={1:"#2e86ab",2:"#6a4c93",4:"#d1495b"}

def lat(t): return [LIDMAX[t][i]-LIDMIN[t][i] for i in range(6)]   # in-plane spread
def ver(t): return [LIDMAX[t][i]-TIM2MAX[t][i] for i in range(6)]  # through-thickness

HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.normpath(os.path.join(HERE,"..","..","04_Figures","Draft","P10_knee_spreading_evidence"))
os.makedirs(OUT,exist_ok=True)

fig,(ax1,ax2,ax3)=plt.subplots(1,3,figsize=(16,5.1))

# (a) GPU peak vs p: the knee, for 3 thicknesses ------------------------------
for t in (1,2,4):
    ax1.plot(PP,GPU[t],"o-",color=COL[t],lw=2.2,ms=6,label="%d mm"%t)
ax1.set_xlabel("lid scale  p"); ax1.set_ylabel("GPU peak [C]")
ax1.set_title("(a)  GPU peak knee (steep then flat)")
ax1.grid(alpha=0.3); ax1.legend(title="lid thickness",fontsize=9)

# (b) lateral vs vertical gradient (4 mm): they do NOT cross ------------------
ax2.plot(PP,lat(4),"^-",color="#d1495b",lw=2.4,ms=7,label="lateral  LidMax-LidMin (in-plane)")
ax2.plot(PP,ver(4),"v-",color="#2e86ab",lw=2.4,ms=7,label="vertical  LidMax-TIM2Max (through t)")
ax2.set_ylim(0,28)
ax2.set_xlabel("lid scale  p"); ax2.set_ylabel("lid ΔT [C]")
ax2.set_title("(b)  4 mm: lateral >> vertical (no crossing)")
ax2.grid(alpha=0.3); ax2.legend(fontsize=8.6, loc="lower right")
ax2.annotate("lateral saturates\nwith the knee", (0.4,lat(4)[2]),
             xytext=(0.02,13.5), fontsize=8.5,
             arrowprops=dict(arrowstyle="->"))

# (c) corner temp -> ambient: the real knee mechanism, moves with thickness ----
pstar={}
for t in (1,2,4):
    y=[v-AMB for v in LIDMIN[t]]            # corner excess over ambient
    ax3.plot(PP,y,"o-",color=COL[t],lw=2.2,ms=6,label="%d mm"%t)
    # p where corner excess crosses 1 C (effectively ambient)
    for i in range(5):
        if y[i]>=1.0 and y[i+1]<1.0:
            pstar[t]=PP[i]+(y[i]-1.0)*(PP[i+1]-PP[i])/(y[i]-y[i+1]); break
ax3.axhline(1.0,color="0.5",ls=":",lw=1.2)
ax3.text(0.62,1.2,"corner ~ ambient (dead copper)",color="0.4",fontsize=8.5)
for t in (1,2,4):
    if t in pstar:
        ax3.annotate("p*=%.2f"%pstar[t],(pstar[t],1.0),
                     xytext=(pstar[t]-0.02,2.0+1.3*{1:0,2:1,4:2}[t]),
                     fontsize=8.5,color=COL[t],
                     arrowprops=dict(arrowstyle="->",color=COL[t]))
ax3.set_xlabel("lid scale  p"); ax3.set_ylabel("lid corner excess  LidMin-20  [C]")
ax3.set_title("(c)  corner->ambient sets the knee; p* grows with t")
ax3.grid(alpha=0.3); ax3.legend(title="lid thickness",fontsize=9)

fig.suptitle("Knee in GPU-peak(p) = effective spreading-area saturation "
             "(corner reaches ambient), set by copper reach ~sqrt(k*t/h)  "
             "[Phase 3d, adiabatic bottom]", fontsize=10.5)
fig.tight_layout(rect=[0,0,1,0.95])
for ext in("png","svg"):
    fig.savefig(os.path.join(OUT,"knee_spreading_evidence.%s"%ext),dpi=200,bbox_inches="tight")

with open(os.path.join(OUT,"knee_spreading_evidence.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["thk_mm","lid_scale_p","GPU_peak_C","LidMax_C","LidMin_C","TIM2Max_C",
                "lateral_dT_C","vertical_dT_C","corner_excess_C"])
    for t in (1,2,4):
        for i,p in enumerate(PP):
            w.writerow([t,p,"%.2f"%GPU[t][i],"%.2f"%LIDMAX[t][i],"%.2f"%LIDMIN[t][i],
                        "%.2f"%TIM2MAX[t][i],"%.2f"%lat(t)[i],"%.2f"%ver(t)[i],
                        "%.2f"%(LIDMIN[t][i]-AMB)])
print("wrote",OUT)
print("p* (corner~ambient):", {t:round(v,2) for t,v in pstar.items()})
print("GPU marginal per 0.2 step, 4mm:", ["%.2f"%(GPU[4][i+1]-GPU[4][i]) for i in range(5)])
