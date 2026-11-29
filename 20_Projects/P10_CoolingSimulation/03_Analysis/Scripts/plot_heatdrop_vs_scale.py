# -*- coding: utf-8 -*-
# plot_heatdrop_vs_scale.py
# Per-layer heat drop (delta-T) vs lid scale factor p, for the 2 mm and 4 mm lids.
# Source: Phase 3d, full-cover 54(1+p) x 24(1+p), adiabatic bottom, BG39, 574 W.
#   2 mm Run_078..083 ; 4 mm Run_084..089. Tmax on hot column from
#   object_temperatures.csv (retrieved 2026-11-12).  Hyeongjun, 2026-11-12.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PP = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
T2 = {"GPU":[77.18,74.80,73.87,73.47,73.31,73.24],"TIM1":[70.12,67.78,66.86,66.47,66.31,66.24],
      "Lid":[49.93,47.94,47.15,46.82,46.68,46.62],"TIM2":[46.06,44.31,43.63,43.35,43.23,43.17]}
T4 = {"GPU":[78.18,74.72,73.06,72.23,71.80,71.56],"TIM1":[71.10,67.65,66.02,65.20,64.77,64.53],
      "Lid":[50.71,47.53,46.05,45.30,44.90,44.69],"TIM2":[43.57,40.95,39.71,39.07,38.74,38.56]}
AMB = 20.0

def drops(T):
    return (
        [T["GPU"][i]-T["TIM1"][i] for i in range(6)],  # above TIM1 (die->TIM1)
        [T["TIM1"][i]-T["Lid"][i] for i in range(6)],  # across TIM1
        [T["Lid"][i]-T["TIM2"][i] for i in range(6)],  # across lid
        [T["TIM2"][i]-AMB         for i in range(6)],  # TIM2 + convection
    )
a2,t12,l2,c2 = drops(T2)
a4,t14,l4,c4 = drops(T4)

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..","..","04_Figures","Draft","P10_heatdrop_vs_scale"))
os.makedirs(OUT, exist_ok=True)

fig,ax = plt.subplots(figsize=(8.2,5.6))
# 4 mm solid, 2 mm dashed
ax.plot(PP, t14,"o-",  color="#7a7a7a",lw=2.2,ms=6,label="TIM1 drop (4mm)")
ax.plot(PP, c4, "s-",  color="#2e86ab",lw=2.2,ms=6,label="TIM2+convection drop (4mm)")
ax.plot(PP, l4, "^-",  color="#d1495b",lw=2.4,ms=7,label="lid drop Lid-TIM2 (4mm)")
ax.plot(PP, t12,"o--", color="#bdbdbd",lw=1.6,ms=5,label="TIM1 drop (2mm)")
ax.plot(PP, c2, "s--", color="#8fc3de",lw=1.6,ms=5,label="TIM2+convection drop (2mm)")
ax.plot(PP, l2, "^--", color="#eaa0ab",lw=1.8,ms=6,label="lid drop Lid-TIM2 (2mm)")
ax.set_xlabel("lid scale factor  p   (footprint 54(1+p) x 24(1+p) mm)")
ax.set_ylabel("per-layer heat drop  ΔT  [C]")
ax.set_title("Per-layer heat drop vs lid scale factor\n(Phase 3d, 4mm solid / 2mm dashed, adiabatic bottom)")
ax.grid(alpha=0.3)
ax.legend(fontsize=8.5, ncol=2, loc="center right")
fig.tight_layout()
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT,"heatdrop_vs_scale.%s"%ext),dpi=200,bbox_inches="tight")

import csv
with open(os.path.join(OUT,"heatdrop_vs_scale.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["lid_scale_p","thk_mm","dT_die_TIM1","dT_TIM1","dT_lid_Lid-TIM2","dT_TIM2+conv"])
    for i,p in enumerate(PP):
        w.writerow([p,2,"%.2f"%a2[i],"%.2f"%t12[i],"%.2f"%l2[i],"%.2f"%c2[i]])
    for i,p in enumerate(PP):
        w.writerow([p,4,"%.2f"%a4[i],"%.2f"%t14[i],"%.2f"%l4[i],"%.2f"%c4[i]])
print("wrote",OUT)
print("4mm lid drop:", ["%.2f"%v for v in l4])
print("4mm TIM2+conv:", ["%.2f"%v for v in c4])
