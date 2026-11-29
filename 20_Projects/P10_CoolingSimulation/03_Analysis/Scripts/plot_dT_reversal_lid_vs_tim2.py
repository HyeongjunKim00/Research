# -*- coding: utf-8 -*-
# plot_dT_reversal_lid_vs_tim2.py
# -----------------------------------------------------------------------------
# Shows how, as lid thickness scales up, the heat-drop (delta-T) trades off
# between the LID (vertical conduction) and the TIM2 + cold-plate side, and
# where that trade REVERSES the GPU peak trend (the U-shape minimum).
#
# Source = Phase 3d p=0 runs (lid 54x24 full chip cover; HBM covered, no back-
# heating), per-layer Tmax pulled from each run's object_temperatures.csv on the
# hot vertical column (the U-shape verification, 2026-11-12):
#   Run_060 0.25mm / Run_066 0.5 / Run_072 1.0 / Run_078 2.0 / Run_084 4.0
#
# Per-layer delta-T along GPU -> carrier -> TIM1 -> lid -> TIM2 -> ambient(20C):
#   dT_TIM1      = Tmax(TIM1) - Tmax(Lid)     ~20 C, thickness-INDEPENDENT bottleneck
#   dT_lid       = Tmax(Lid)  - Tmax(TIM2)    rises with thickness (t/kA vertical)
#   dT_TIM2+conv = Tmax(TIM2) - 20            falls with thickness (better spreading)
# The lid penalty (rising) eventually overtakes the spreading gain (falling) ->
# GPU peak stops dropping and rises: U-shape, minimum ~2 mm.
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

THK      = [0.25, 0.5, 1.0, 2.0, 4.0]
RUN      = ["Run_060","Run_066","Run_072","Run_078","Run_084"]
GPU_PK   = [78.77, 78.04, 77.38, 77.18, 78.18]
dT_TIM1  = [19.16, 19.56, 19.91, 20.19, 20.39]   # across TIM1 (~20, flat)
dT_LID   = [0.53,  1.05,  2.04,  3.87,  7.13]     # across lid (rises)
dT_TIM2c = [32.19, 30.47, 28.41, 26.06, 23.57]    # TIM2 + convection film (falls)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.normpath(os.path.join(
    HERE,"..","..","04_Figures","Draft","P10_dT_reversal_lid_vs_tim2"))
os.makedirs(OUT, exist_ok=True)

x = np.arange(len(THK))
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(13,5.4))

# ---- (a) opposite trends + GPU peak U ---------------------------------------
ax1.plot(x, dT_LID,   "o-", color="#d1495b", lw=2.2, ms=7, label="lid vertical  (Lid-TIM2)  ↑")
ax1.plot(x, dT_TIM2c, "s-", color="#2e86ab", lw=2.2, ms=7, label="TIM2 + convection  (TIM2-20)  ↓")
ax1.plot(x, dT_TIM1,  "^--",color="#888888", lw=1.6, ms=6, label="TIM1  (~20, flat bottleneck)")
ax1.set_xticks(x); ax1.set_xticklabels(["%.2f\n%s"%(t,r) for t,r in zip(THK,RUN)], fontsize=8)
ax1.set_xlabel("lid thickness [mm]")
ax1.set_ylabel("per-layer heat drop  ΔT  [C]")
ax1.set_title("(a)  lid vs TIM2 heat drop trade off oppositely")
ax1.grid(alpha=0.3); ax1.legend(fontsize=9, loc="center left")
axb = ax1.twinx()
axb.plot(x, GPU_PK, "D-", color="black", lw=1.8, ms=6, label="GPU peak")
axb.set_ylabel("GPU peak [C]")
imin = int(np.argmin(GPU_PK))
axb.annotate("U-min ~%.1fmm" % THK[imin], (x[imin], GPU_PK[imin]),
             xytext=(x[imin]-0.1, GPU_PK[imin]+0.4), fontsize=9,
             arrowprops=dict(arrowstyle="->"))
axb.legend(fontsize=9, loc="upper center")

# ---- (b) marginal per thickness-doubling: where net flips sign (reversal) ----
steps = ["0.25→0.5","0.5→1","1→2","2→4"]
pen  = np.diff(dT_LID)         # lid penalty (+)
gain = np.diff(dT_TIM2c)       # spreading gain (-)
net  = pen + gain              # net on the GPU side
xb = np.arange(len(steps)); w=0.38
ax2.bar(xb-w/2, pen,  w, color="#d1495b", label="lid penalty  +Δ(Lid-TIM2)")
ax2.bar(xb+w/2, gain, w, color="#2e86ab", label="spreading gain  Δ(TIM2+conv)")
ax2.plot(xb, net, "ko-", lw=2, ms=7, label="net (≈ ΔGPU peak)")
ax2.axhline(0, color="0.3", lw=1)
# mark reversal: first step where net turns positive
rev = next((i for i in range(len(net)) if net[i] > 0), None)
if rev is not None:
    ax2.annotate("reversal:\nlid penalty wins", (xb[rev], net[rev]),
                 xytext=(xb[rev]-0.9, net[rev]+1.2), fontsize=9, color="#d1495b",
                 arrowprops=dict(arrowstyle="->", color="#d1495b"))
ax2.set_xticks(xb); ax2.set_xticklabels(steps)
ax2.set_xlabel("lid thickness doubling step")
ax2.set_ylabel("ΔT change per step  [C]")
ax2.set_title("(b)  net flips sign where lid penalty > spreading gain")
ax2.grid(alpha=0.3, axis="y"); ax2.legend(fontsize=8.5, loc="upper left")

fig.suptitle("Lid vs TIM2 heat-drop reversal with lid thickness  "
             "(Phase 3d p=0, Run_060/066/072/078/084, adiabatic bottom)", fontsize=11)
fig.tight_layout(rect=[0,0,1,0.95])
for ext in("png","svg"):
    fig.savefig(os.path.join(OUT,"dT_reversal_lid_vs_tim2.%s"%ext),dpi=200,bbox_inches="tight")

with open(os.path.join(OUT,"dT_reversal_lid_vs_tim2.csv"),"w",newline="",encoding="utf-8") as f:
    w2=csv.writer(f)
    w2.writerow(["run","lid_thk_mm","GPU_peak_C","dT_TIM1_C","dT_lid_C","dT_TIM2+conv_C"])
    for i in range(len(THK)):
        w2.writerow([RUN[i],THK[i],GPU_PK[i],dT_TIM1[i],dT_LID[i],dT_TIM2c[i]])
    w2.writerow([])
    w2.writerow(["step","lid_penalty_C","spreading_gain_C","net_C"])
    for i,s in enumerate(steps):
        w2.writerow([s,"%.2f"%pen[i],"%.2f"%gain[i],"%.2f"%net[i]])
print("wrote",OUT)
print("net per step:", ["%.2f"%v for v in net], " -> reversal at step", steps[rev] if rev is not None else "none")
