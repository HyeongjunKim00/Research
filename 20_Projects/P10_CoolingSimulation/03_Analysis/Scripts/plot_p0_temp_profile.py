# -*- coding: utf-8 -*-
# plot_p0_temp_profile.py
# -----------------------------------------------------------------------------
# WHY 4 mm is hotter than 2 mm at p=0, shown with ONLY measured temperatures:
# the actual temperature profile from the GPU die up through the lid to the cold
# plate. No "penalty/gain" labels - just the real node temperatures vs height.
#
# Measured Tmax on the hot column (Phase 3d p=0, object_temperatures.csv):
#   2 mm Run_078 : GPU 77.18, Carrier 76.04, TIM1 70.12, Lid 49.93, TIM2 46.06
#   4 mm Run_084 : GPU 78.18, Carrier 77.04, TIM1 71.10, Lid 50.71, TIM2 43.57
# Heights use the real layer thicknesses (TIM1 0.20 mm, lid 2/4 mm, TIM2 0.04 mm);
# the die/carrier region below TIM1 is drawn compressed (its exact internal z does
# not matter and is identical for both). Ambient coolant = 20 C.
# Hyeongjun, 2026-11-13.
# -----------------------------------------------------------------------------
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AMB = 20.0
# node heights [mm] from die hotspot (0) upward; shared up to lid bottom
# die, carrier, TIM1(top), lid-bottom are common z; lid-top depends on thickness
z_die, z_car, z_t1, z_lidbot = 0.00, 0.06, 0.20, 0.40   # schematic die side, TIM1 0.2mm cliff
def profile(thk, GPU,CAR,TIM1,LID,TIM2):
    z_lidtop = z_lidbot + thk
    z_cp     = z_lidtop + 0.04
    zs = [z_die, z_car, z_t1, z_lidbot, z_lidtop, z_cp]
    Ts = [GPU,   CAR,   TIM1, LID,      TIM2,     TIM2]   # TIM2 top ~ TIM2max (thin grease)
    return zs, Ts

z2,T2 = profile(2.0, 77.18,76.04,70.12,49.93,46.06)
z4,T4 = profile(4.0, 78.18,77.04,71.10,50.71,43.57)

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..","..","04_Figures","Draft","P10_p0_temp_profile"))
os.makedirs(OUT, exist_ok=True)

fig,(ax,axz) = plt.subplots(1,2,figsize=(14,7.0),gridspec_kw={"width_ratios":[1.25,1]})

# ---- left: full profile die -> cold plate -----------------------------------
ax.plot(T2,z2,"s-",color="#2e86ab",lw=2.4,ms=8,label="2 mm lid  (Run_078)")
ax.plot(T4,z4,"o-",color="#d1495b",lw=2.4,ms=8,label="4 mm lid  (Run_084)")
ax.axvline(AMB,color="0.5",ls="--",lw=1)
ax.text(AMB+0.4, 4.6, "coolant 20 C", color="0.4", fontsize=9)
ax.annotate("die: 4mm hotter\n78.2 vs 77.2 C", (78.18, z_die), xytext=(60, 1.2),
            fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.annotate("TIM1 cliff ~20 C / 0.2mm\n(same for both)", (60.0,(z_t1+z_lidbot)/2),
            xytext=(34, 1.5), fontsize=8.5, color="0.35",
            arrowprops=dict(arrowstyle="->",color="0.5"))
ax.axhspan(z_lidbot, z_lidbot+4.0, xmin=0.95, xmax=1.0, color="0.85", alpha=0.6)
ax.text(79.5, z_lidbot+2.0, "lid", rotation=90, va="center", color="0.4", fontsize=9)
ax.set_xlabel("temperature [C]"); ax.set_ylabel("height above die  [mm]  (cold plate at top)")
ax.set_title("(a)  full path  die -> lid -> cold plate")
ax.grid(alpha=0.25); ax.legend(loc="upper center", fontsize=9.5); ax.set_xlim(28, 82)

# ---- right: ZOOM on the lid segment (the crux) ------------------------------
# lid segment only: bottom (z=z_lidbot) to each top
axz.plot([49.93,46.06],[z_lidbot,z_lidbot+2.0],"s-",color="#2e86ab",lw=2.6,ms=10,label="2 mm lid")
axz.plot([50.71,43.57],[z_lidbot,z_lidbot+4.0],"o-",color="#d1495b",lw=2.6,ms=10,label="4 mm lid")
# markers for the three facts
axz.annotate("lid TOP (faces cold plate)\n4mm = 43.6  <  2mm = 46.1\n-> 4mm spreads better, 2.5 C cooler",
             (43.57,z_lidbot+4.0), xytext=(44.0,3.1), fontsize=9, color="#d1495b",
             arrowprops=dict(arrowstyle="->",color="#d1495b"))
axz.annotate("2mm top", (46.06,z_lidbot+2.0), xytext=(46.3,1.75), fontsize=8.5, color="#2e86ab")
axz.annotate("lid BOTTOM (feeds the die)\n4mm = 50.7  >  2mm = 49.9\n-> climbing 4mm of copper (+7.1 vs +3.9)\n   overcomes the 2.5 C head start",
             (50.71,z_lidbot), xytext=(44.6,0.62), fontsize=9, color="#d1495b",
             arrowprops=dict(arrowstyle="->",color="#d1495b"))
axz.set_xlabel("temperature [C]"); axz.set_ylabel("height above die [mm]")
axz.set_title("(b)  zoom on the copper lid  (gradient ~1.8 C/mm both)")
axz.grid(alpha=0.25); axz.legend(loc="upper right", fontsize=9.5)
axz.set_xlim(42, 52); axz.set_ylim(0.2, 4.7)

fig.suptitle("p=0: why 4 mm is hotter - cooler at the cold plate, but the taller "
             "copper climbs back hotter by the die", fontsize=12)
fig.tight_layout(rect=[0,0,1,0.96])
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT,"p0_temp_profile.%s"%ext),dpi=200,bbox_inches="tight")

import csv
with open(os.path.join(OUT,"p0_temp_profile.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["node","z_mm_2mm","T_2mm_C","z_mm_4mm","T_4mm_C"])
    names=["die(GPU)","carrier","TIM1","lid_bottom","lid_top(TIM2)","coldplate_side"]
    for i,n in enumerate(names):
        w.writerow([n,z2[i],T2[i],z4[i],T4[i]])
print("wrote",OUT)
print("lid gradient 2mm = %.2f C/mm, 4mm = %.2f C/mm"
      %((49.93-46.06)/2.0,(50.71-43.57)/4.0))
