# -*- coding: utf-8 -*-
# plot_p0_thickness_resistance.py
# -----------------------------------------------------------------------------
# WHY, at the base footprint p=0 (lid = 54x24), a THICKER lid gives HIGHER GPU
# temperature (higher resistance): the thickness penalty (vertical conduction
# through the lid) outgrows the spreading gain (lower TIM2+convection drop),
# because at p=0 there is almost no area to spread into.
#
# Stacked temperature budget per layer (= resistance x 574 W). All segments add
# up to GPU_peak - 20. Source = Phase 3d p=0, per-layer Tmax on the hot column
# (U-shape verification, object_temperatures.csv):
#   0.25 Run_060 / 0.5 Run_066 / 1.0 Run_072 / 2.0 Run_078 / 4.0 Run_084
# Hyeongjun, 2026-11-12.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

THK = [0.25,0.5,1.0,2.0,4.0]
RUN = ["Run_060","Run_066","Run_072","Run_078","Run_084"]
# layer Tmax on hot column [C]: GPU, Carrier, TIM1, Lid, TIM2
GPU  = [78.77,78.04,77.38,77.18,78.18]
CARR = [77.64,76.91,76.24,76.04,77.04]
TIM1 = [71.88,71.08,70.36,70.12,71.10]
LID  = [52.72,51.52,50.45,49.93,50.71]
TIM2 = [52.19,50.47,48.41,46.06,43.57]
AMB, P = 20.0, 574.0

# per-layer heat drops (sum = GPU-20)
d_die = [GPU[i]-CARR[i] for i in range(5)]   # die -> carrier (~const)
d_car = [CARR[i]-TIM1[i] for i in range(5)]  # carrier -> TIM1 (~const)
d_t1  = [TIM1[i]-LID[i]  for i in range(5)]   # across TIM1 (~20, flat)
d_lid = [LID[i]-TIM2[i]  for i in range(5)]   # ACROSS LID (vertical penalty, rises)
d_t2  = [TIM2[i]-AMB     for i in range(5)]   # TIM2 + convection (spreading, falls)
total = [GPU[i]-AMB for i in range(5)]

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..","..","04_Figures","Draft","P10_p0_thickness_resistance"))
os.makedirs(OUT, exist_ok=True)

x = np.arange(5)
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(13.5,5.6))

# ---- (a) stacked temperature budget per thickness ---------------------------
segs = [("die→TIM1 (const)", [d_die[i]+d_car[i] for i in range(5)], "#b0b0b0"),
        ("TIM1 (~20, flat)",  d_t1, "#f4b860"),
        ("lid vertical (Lid-TIM2) ↑ PENALTY", d_lid, "#d1495b"),
        ("TIM2+convection (TIM2-20) ↓ GAIN",  d_t2, "#2e86ab")]
bottom = np.zeros(5)
for name,val,c in segs:
    ax1.bar(x, val, 0.62, bottom=bottom, color=c, label=name, edgecolor="white", linewidth=0.5)
    bottom += np.array(val)
for i in range(5):
    ax1.text(x[i], total[i]+0.4, "%.1f"%total[i], ha="center", fontsize=9, fontweight="bold")
imin=int(np.argmin(total))
ax1.annotate("min @ 2mm", (x[imin], total[imin]), xytext=(x[imin]-0.2, total[imin]+4.5),
             fontsize=9, arrowprops=dict(arrowstyle="->"))
ax1.set_xticks(x); ax1.set_xticklabels(["%.2f\n%s"%(t,r) for t,r in zip(THK,RUN)], fontsize=8)
ax1.set_xlabel("lid thickness [mm]")
ax1.set_ylabel("temperature budget  ΔT = GPU_peak - 20  [C]   (= R x 574 W)")
ax1.set_title("(a)  where the GPU's heat drop goes, vs lid thickness (p=0)")
ax1.legend(fontsize=8.3, loc="lower center", ncol=1, framealpha=0.95)
ax1.set_ylim(0, 66)

# ---- (b) the two competing terms + GPU peak U -------------------------------
ax2.plot(THK, d_lid, "^-", color="#d1495b", lw=2.4, ms=8, label="lid vertical penalty  (Lid-TIM2) ↑")
ax2.plot(THK, d_t2,  "s-", color="#2e86ab", lw=2.4, ms=8, label="spreading+conv gain  (TIM2-20) ↓")
ax2.set_xscale("log", base=2)
ax2.set_xticks(THK); ax2.set_xticklabels(["%.2f"%t for t in THK])
ax2.set_xlabel("lid thickness [mm]  (log2)")
ax2.set_ylabel("heat drop  ΔT  [C]")
ax2.set_title("(b)  penalty rises linearly, gain saturates -> U-shape")
ax2.grid(alpha=0.3)
ax2.legend(fontsize=8.8, loc="center left")
axb = ax2.twinx()
axb.plot(THK, GPU, "D--", color="black", lw=1.8, ms=6, label="GPU peak")
axb.set_ylabel("GPU peak [C]")
axb.annotate("4mm HOTTER\nthan 2mm (+1.0C)", (4.0, GPU[4]),
             xytext=(1.15, GPU[4]+0.15), fontsize=9, color="black",
             arrowprops=dict(arrowstyle="->"))
axb.annotate("min @2mm", (2.0, GPU[3]), xytext=(2.0, GPU[3]+0.18), fontsize=9,
             ha="center", color="black")
axb.legend(fontsize=9, loc="upper center")

fig.suptitle("Why 4 mm has higher resistance at p=0: 2->4mm vertical penalty +3.26C "
             "> spreading gain -2.49C = net +0.77C  [Phase 3d, adiabatic bottom]",
             fontsize=10.5)
fig.tight_layout(rect=[0,0,1,0.95])
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT,"p0_thickness_resistance.%s"%ext),dpi=200,bbox_inches="tight")

with open(os.path.join(OUT,"p0_thickness_resistance.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["run","thk_mm","GPU_peak_C","dT_die_carrier","dT_carrier_TIM1","dT_TIM1",
                "dT_lid_vertical","dT_TIM2+conv","total_GPU-20","theta_JA_/574_K_per_W"])
    for i in range(5):
        w.writerow([RUN[i],THK[i],"%.2f"%GPU[i],"%.2f"%d_die[i],"%.2f"%d_car[i],"%.2f"%d_t1[i],
                    "%.2f"%d_lid[i],"%.2f"%d_t2[i],"%.2f"%total[i],"%.5f"%(total[i]/P)])
print("wrote",OUT)
print("lid vertical (penalty):", ["%.2f"%v for v in d_lid])
print("TIM2+conv  (gain)     :", ["%.2f"%v for v in d_t2])
print("GPU peak total        :", ["%.2f"%v for v in GPU], " min idx", int(np.argmin(GPU)))
