# -*- coding: utf-8 -*-
# plot_phase3f_thetaJA.py
# -----------------------------------------------------------------------------
# Phase 3f (theta_JA view): junction-to-ambient thermal resistance for BOTH the
# GPU and the HBM over the Phase 3d lid design space (thickness x scale p).
#
# NORMALIZATION (why total power): the bottom is adiabatic, so the FULL module
# power P_total = 574 W (GPU 414 + 4x40 W HBM) leaves through the top. The GPU
# junction is heated by its own 414 W AND by the HBM's 160 W (thermal coupling),
# so dividing (T_GPU-20) by P_GPU alone would wrongly blame HBM-induced heating
# on the GPU and overstate its theta. We therefore report, for each junction,
#     theta_JA = (T_junction - 20) / P_total ,   P_total = 574 W
# a single honest system metric at the fixed 414:160 power split, and we show
# the HBM junction too.
#
# CAVEAT (rigorous separation needs more runs): the clean physics is a coupling
# matrix [[th_GG, th_GH],[th_HG, th_HH]] mapping (P_GPU, P_HBM) -> (T_GPU, T_HBM).
# Extracting self vs mutual terms needs GPU-only and HBM-only runs (different
# power ratio); all current runs share one ratio, so they give only the lumped
# theta above. Decomposition runs can be added later if wanted.
#
# Data = Phase 3d nominal (574 W) peaks, Run_060..089 (adiabatic bottom, BG39).
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm

GPU_NOM = {
    0.25:[78.77,78.25,78.20,78.19,78.19,78.19],
    0.5 :[78.04,77.14,76.98,76.94,76.94,76.93],
    1.0 :[77.38,75.86,75.42,75.28,75.24,75.22],
    2.0 :[77.18,74.80,73.87,73.47,73.31,73.24],
    4.0 :[78.18,74.72,73.06,72.23,71.80,71.56],
}
HBM_NOM = {
    0.25:[60.56,59.93,59.89,59.88,59.87,59.87],
    0.5 :[60.82,59.71,59.57,59.55,59.54,59.53],
    1.0 :[61.47,59.57,59.21,59.11,59.07,59.06],
    2.0 :[62.85,59.85,59.03,58.73,58.61,58.56],
    4.0 :[65.48,61.12,59.52,58.83,58.49,58.31],
}
PP  = [0.0,0.2,0.4,0.6,0.8,1.0]
THK = [0.25,0.5,1.0,2.0,4.0]
AMB, P_TOTAL = 20.0, 574.0

def theta(T):  # K/W, normalized by total module power
    return (T - AMB) / P_TOTAL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.normpath(os.path.join(
    HERE,"..","..","04_Figures","Draft","P10_Phase3f_thetaJA"))
os.makedirs(OUT, exist_ok=True)

ZG = np.array([[theta(v) for v in GPU_NOM[t]] for t in THK])
ZH = np.array([[theta(v) for v in HBM_NOM[t]] for t in THK])
colors=cm.viridis(np.linspace(0.1,0.9,len(THK)))

fig,(ax1,ax2)=plt.subplots(1,2,figsize=(13,5.2),sharex=True)
for i,t in enumerate(THK):
    lab = ("%.2f mm"%t if t<1 else "%.0f mm"%t)
    ax1.plot(PP, ZG[i,:], "o-", color=colors[i], lw=2, ms=6, label=lab)
    ax2.plot(PP, ZH[i,:], "o-", color=colors[i], lw=2, ms=6, label=lab)
ax1.set_title(r"(a)  GPU  $\theta_{JA}=(T_{GPU}-20)/574$")
ax2.set_title(r"(b)  HBM  $\theta_{JA}=(T_{HBM}-20)/574$")
for ax in (ax1,ax2):
    ax.set_xlabel("lid scale  p   (footprint 54(1+p) x 24(1+p) mm)")
    ax.set_ylabel(r"$\theta_{JA}$  [K/W]   (per total 574 W)")
    ax.grid(alpha=0.3)
ax1.legend(title="lid thickness",fontsize=9)
fig.suptitle(r"Phase 3f | $\theta_{JA}$ per TOTAL module power 574 W "
             "(GPU 414 + HBM 160 W; power-independent; Phase 3d, adiabatic bottom)",
             fontsize=10.5)
fig.tight_layout(rect=[0,0,1,0.95])
for ext in("png","svg"):
    fig.savefig(os.path.join(OUT,"phase3f_thetaJA.%s"%ext),dpi=200,bbox_inches="tight")

with open(os.path.join(OUT,"phase3f_thetaJA.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["lid_thk_mm","lid_scale_p","GPU_peak_C","HBM_base_C",
                "theta_JA_GPU_per574_K_per_W","theta_JA_HBM_per574_K_per_W",
                "theta_JA_GPU_per414_K_per_W"])
    for i,t in enumerate(THK):
        for j,p in enumerate(PP):
            w.writerow([t,p,"%.2f"%GPU_NOM[t][j],"%.2f"%HBM_NOM[t][j],
                        "%.5f"%ZG[i,j],"%.5f"%ZH[i,j],
                        "%.5f"%((GPU_NOM[t][j]-AMB)/414.0)])
print("wrote",OUT)
print("GPU theta_JA (/574): %.4f..%.4f  |  HBM: %.4f..%.4f K/W"
      %(ZG.min(),ZG.max(),ZH.min(),ZH.max()))
