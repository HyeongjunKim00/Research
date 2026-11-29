# -*- coding: utf-8 -*-
# plot_spreader_thermal_resistance.py
# -----------------------------------------------------------------------------
# Heat-spreader thermal resistance, in resistance language (theta = dT / Q).
# Reproduces, from our OWN sim data, the picture the reviewer / the 김성주 deck
# ask for: a heat spreader ADDS conduction resistance but, by spreading heat over
# more cold-plate area, REDUCES the convection resistance -- so there is an OPTIMAL
# thickness (a U-shape), and the spreader only pays off once it has enough area.
#
# Q = 574 W (total module power; everything exits the top cold plate, so the lid /
# TIM2 / convection resistances are referenced to the full 574 W). theta in K/W.
#
# (a) theta_JA(thickness) for p=0 and p=1, with the LIDLESS baseline as a flat line.
#     p=0 (no added area): every lidded case sits ABOVE lidless -> lid only hurts.
#     p=1 (area added): a thick enough lid drops BELOW lidless -> lid wins; min = opt.
# (b) resistance decomposition vs thickness at p=1 (the area-gain case):
#       theta_above (die+TIM1) ~ const ; theta_lid (lid vertical) grows t/kA ;
#       theta_conv+spread (TIM2->ambient) collapses as area is used.
#     Their sum = theta_JA; the U-shape is the balance of the growing red and
#     the shrinking blue band.
#
# Source: Phase 3d, full-cover lid 54(1+p)x24(1+p), adiabatic bottom, BG39, 574 W.
#   hot-column Tmax/Tmin from object_temperatures.csv:
#   0.25 Run_060-065 / 0.5 Run_066-071 / 1 Run_072-077 / 2 Run_078-083 / 4 Run_084-089.
#   lidless baseline Run_036_Lidless_BG39v2: GPU 74.83 (theta_JA = 54.83/574).
# Hyeongjun, 2026-11-15.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

Q   = 574.0
AMB = 20.0
PP  = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
THK = [0.25, 0.5, 1.0, 2.0, 4.0]

# [GPU, LidMax, LidMin, TIM2Max] each length 6 (p=0..1)
D = {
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
LIDLESS_GPU = 74.83
th_lidless  = (LIDLESS_GPU - AMB) / Q      # K/W

def thetas(t, ip):
    """theta_JA, theta_above, theta_lid, theta_rest at thickness t, p-index ip."""
    GPU,LMX,LMN,T2 = D[t]
    th_JA    = (GPU[ip]-AMB)/Q
    th_above = (GPU[ip]-LMX[ip])/Q
    th_lid   = (LMX[ip]-T2[ip])/Q
    th_rest  = (T2[ip]-AMB)/Q
    return th_JA, th_above, th_lid, th_rest

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..","..","04_Figures","Draft","P10_spreader_thermal_resistance"))
os.makedirs(OUT, exist_ok=True)

C_above, C_lid, C_rest = "#b9b9b9", "#d1495b", "#2e86ab"
fig,(axa,axb) = plt.subplots(1,2,figsize=(13.8,5.8))

# ---- (a) theta_JA vs thickness, p=0 and p=1, + lidless line --------------------
jJA0 = [thetas(t,0)[0] for t in THK]
jJA1 = [thetas(t,5)[0] for t in THK]
axa.axhline(th_lidless, color="0.35", ls="--", lw=1.6)
axa.text(0.27, th_lidless+0.0004, "lidless (no spreader) %.4f K/W"%th_lidless,
         color="0.35", fontsize=9, va="bottom")
axa.plot(THK, jJA0, "o-", color="#8c3b3b", lw=2.2, ms=7, label="p=0  (same footprint)")
axa.plot(THK, jJA1, "s-", color="#1b6a8c", lw=2.2, ms=7, label="p=1  (footprint 2x each side)")
# mark minima
i0=int(np.argmin(jJA0)); i1=int(np.argmin(jJA1))
axa.annotate("opt ~%g mm"%THK[i0], (THK[i0],jJA0[i0]), xytext=(THK[i0]+0.3,jJA0[i0]+0.0012),
             fontsize=9, color="#8c3b3b", arrowprops=dict(arrowstyle="->",color="#8c3b3b"))
axa.annotate("opt >=%g mm\n(not reached)"%THK[i1], (THK[i1],jJA1[i1]),
             xytext=(1.15,jJA1[i1]+0.0009), fontsize=9, color="#1b6a8c",
             arrowprops=dict(arrowstyle="->",color="#1b6a8c"))
axa.set_xscale("log"); axa.minorticks_off()
axa.set_xticks(THK); axa.set_xticklabels([("%g"%t) for t in THK])
axa.set_xlim(0.2, 5.0)
axa.set_xlabel("lid thickness  t [mm]")
axa.set_ylabel(r"module resistance  $\theta_{JA}$ = (GPU-20)/574  [K/W]")
axa.set_title("(a)  optimal thickness & when the spreader wins")
axa.grid(alpha=0.3, which="both"); axa.legend(fontsize=9, loc="upper center")

# ---- (b) resistance decomposition vs thickness at p=1 --------------------------
ab=[thetas(t,5)[1] for t in THK]; li=[thetas(t,5)[2] for t in THK]; re=[thetas(t,5)[3] for t in THK]
x=np.arange(len(THK)); w=0.62
axb.bar(x, ab, w, color=C_above, label=r"$\theta_{above}$ die+TIM1 (GPU-Lid)")
axb.bar(x, li, w, bottom=ab, color=C_lid, label=r"$\theta_{lid}$ lid vertical (Lid-TIM2)")
axb.bar(x, re, w, bottom=np.array(ab)+np.array(li), color=C_rest,
        label=r"$\theta_{conv+spread}$ TIM2->ambient")
for xi,(a,l,r) in enumerate(zip(ab,li,re)):
    axb.text(xi, a+l+r+0.0008, "%.4f"%(a+l+r), ha="center", fontsize=8)
axb.set_xticks(x); axb.set_xticklabels([("%g"%t) for t in THK])
axb.set_xlabel("lid thickness  t [mm]   (at p=1)")
axb.set_ylabel(r"resistance  $\theta$ = dT/574  [K/W]")
axb.set_title("(b)  mechanism: lid resistance grows, convection resistance shrinks")
axb.legend(fontsize=8.5, loc="upper center", ncol=1)
axb.grid(alpha=0.25, axis="y")

fig.suptitle("Heat-spreader thermal resistance (Phase 3d, adiabatic bottom, 574 W, k_lid=400)",
             fontsize=12)
fig.tight_layout(rect=[0,0,1,0.95])
for ext in ("png","svg"):
    fig.savefig(os.path.join(OUT,"spreader_thermal_resistance.%s"%ext),dpi=200,bbox_inches="tight")

# ---- CSV ----------------------------------------------------------------------
with open(os.path.join(OUT,"spreader_thermal_resistance.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["case","thk_mm","p","theta_JA_KW","theta_above_KW","theta_lid_KW","theta_convspread_KW"])
    w.writerow(["lidless",0,"-","%.5f"%th_lidless,"","",""])
    for ip,p in [(0,0.0),(5,1.0)]:
        for t in THK:
            jJA,a,l,r = thetas(t,ip)
            w.writerow(["lid",t,p,"%.5f"%jJA,"%.5f"%a,"%.5f"%l,"%.5f"%r])
print("wrote",OUT)
print("lidless theta_JA = %.5f K/W"%th_lidless)
for ip,p in [(0,0.0),(5,1.0)]:
    print("p=%g:"%p, " ".join("%gmm=%.5f"%(t,thetas(t,ip)[0]) for t in THK))
