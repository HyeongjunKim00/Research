# -*- coding: utf-8 -*-
# plot_thin_vs_thick_vs_area.py
# -----------------------------------------------------------------------------
# Thin (0.25 mm) vs thick (4 mm) lid, as footprint area p grows. Shows directly:
#   - thin lid: almost NO vertical drop of its own (a transparent heat path to the
#     sink); and widening it barely lowers TIM2 (a thin lid cannot spread).
#   - thick lid: a real vertical drop (resistance x flux, NOT power loss); and
#     widening it strongly lowers the TIM2+convection drop (it spreads heat and
#     uses more cold-plate area).
#
# Stacked temperature budget per p; segments sum to GPU_peak-20 (= theta x 574 W):
#   above-lid (GPU-LidMax)  die + TIM1  (~const)
#   lid vertical (LidMax-TIM2Max)        <- ~0 for 0.25 mm, 6-7 C for 4 mm
#   TIM2+convection (TIM2Max-20)         <- flat for 0.25 mm, collapses for 4 mm
#
# Source: Phase 3d p=0..1, hot-column Tmax from object_temperatures.csv (2026-11):
#   0.25 mm Run_060-065 ; 4 mm Run_084-089. Adiabatic bottom, BG39, 574 W.
# Hyeongjun, 2026-11-13.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PP = [0.0,0.2,0.4,0.6,0.8,1.0]
# [GPU, LidMax, TIM2Max]
T025 = [[78.77,78.25,78.20,78.19,78.19,78.19],
        [52.72,52.37,52.33,52.33,52.33,52.32],
        [52.19,51.84,51.80,51.80,51.80,51.80]]
T4   = [[78.18,74.72,73.06,72.23,71.80,71.56],
        [50.71,47.53,46.05,45.30,44.90,44.69],
        [43.57,40.95,39.71,39.07,38.74,38.56]]
AMB = 20.0
Ca,Cl,Ct = "#b9b9b9","#d1495b","#2e86ab"

def bands(T):
    GPU,LMX,T2 = T
    above=[GPU[i]-LMX[i] for i in range(6)]
    lidv =[LMX[i]-T2[i] for i in range(6)]
    t2c  =[T2[i]-AMB    for i in range(6)]
    return above,lidv,t2c,GPU

OUT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
    "..","..","04_Figures","Draft","P10_thin_vs_thick_vs_area"))
os.makedirs(OUT,exist_ok=True)

fig,(ax1,ax2)=plt.subplots(1,2,figsize=(13.5,6.0),sharey=True)
ymax=60
for ax,T,ttl in [(ax1,T025,"0.25 mm lid  (thin = vertical path)"),
                 (ax2,T4,"4 mm lid  (thick = spreader)")]:
    a,lv,tc,GPU=bands(T)
    ax.stackplot(PP,a,lv,tc,colors=[Ca,Cl,Ct],
                 labels=["above-lid (die+TIM1)","lid vertical (Lid-TIM2)","TIM2+convection (TIM2-20)"])
    ax.plot(PP,[GPU[i]-AMB for i in range(6)],"k-",lw=1.2)
    ax.set_xlim(0,1); ax.set_ylim(0,ymax); ax.set_xlabel("lid scale  p (area)")
    ax.set_title(ttl,fontsize=11)
    # label the two moving bands at p=1
    ax.text(1.0, a[5]+lv[5]/2, "  %.1f"%lv[5], va="center", fontsize=9, color=Cl)
    ax.text(0.5, a[2]+lv[2]+tc[2]/2, "TIM2+conv", va="center", ha="center",
            fontsize=9, color="white", fontweight="bold")
ax1.set_ylabel("temperature budget  ΔT = GPU-20 [C]  (= R x 574 W)")

# annotations matching the physical story
ax1.annotate("lid drop ~0.5 C\n(just a path)", (0.5, 26.3), xytext=(0.3, 11),
             fontsize=9, color=Cl, arrowprops=dict(arrowstyle="->",color=Cl))
ax1.annotate("TIM2 stays ~32 C across p\n-> thin lid can't spread,\n   area does almost nothing",
             (0.8, 42), xytext=(0.12, 46), fontsize=9, color="#1b6a8c")
ax2.annotate("lid drop 7.1 -> 6.1 C\n(real vertical resistance)", (0.15, 30.5),
             xytext=(0.28, 13), fontsize=9, color=Cl, arrowprops=dict(arrowstyle="->",color=Cl))
ax2.annotate("TIM2 collapses 23.6 -> 18.6 C\n-> thick lid spreads,\n   area lowers TIM2 resistance",
             (0.8, 37), xytext=(0.30, 47), fontsize=9, color="#1b6a8c")

h,l=ax1.get_legend_handles_labels()
fig.legend(h,l,loc="upper center",ncol=3,fontsize=9.5,bbox_to_anchor=(0.5,0.965))
fig.suptitle("Thin vs thick lid as area grows: where the GPU's heat budget sits "
             "(p=0..1, adiabatic bottom, 574 W)", fontsize=11, y=1.0)
fig.tight_layout(rect=[0,0,1,0.90])
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT,"thin_vs_thick_vs_area.%s"%ext),dpi=200,bbox_inches="tight")

with open(os.path.join(OUT,"thin_vs_thick_vs_area.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["thk_mm","p","GPU_C","above_lid_dT","lid_vertical_dT","TIM2+conv_dT"])
    for thk,T in [(0.25,T025),(4.0,T4)]:
        a,lv,tc,GPU=bands(T)
        for i,p in enumerate(PP):
            w.writerow([thk,p,"%.2f"%GPU[i],"%.2f"%a[i],"%.2f"%lv[i],"%.2f"%tc[i]])
print("wrote",OUT)
for thk,T in [(0.25,T025),(4.0,T4)]:
    a,lv,tc,GPU=bands(T)
    print("%.2fmm: lid_vert %.2f..%.2f | TIM2+conv %.2f..%.2f | GPU %.2f..%.2f"
          %(thk,lv[0],lv[5],tc[0],tc[5],GPU[0],GPU[5]))
