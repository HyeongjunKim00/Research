# -*- coding: utf-8 -*-
# plot_b200_resistance_balance.py
# -----------------------------------------------------------------------------
# B200 lid vs lidless, resistance-balance view (the 김성주-deck framework):
#   GPU_lided - GPU_lidless = [added lid+TIM2 resistance] - [convection reduction]
# A heat spreader pays off only when the convection resistance it REMOVES (by
# spreading heat over more cold-plate area) exceeds the conduction resistance it
# ADDS (lid + TIM2).
#
#   added_dT(t)          = dT across HeatSpreader + dT across TIM2   (hot column)
#   net_dT(t)            = GPU_peak_lided(t) - GPU_peak_lidless      (measured)
#   conv_reduction_dT(t) = added_dT - net_dT                        (back-out)
#   net_benefit(t)       = conv_reduction - added = -net_dT = GPU_lidless - GPU_lided
# All in deg C (= resistance x Q; divide by Q=972 W for K/W). Assumes the GPU-TIM
# and die-internal drops are the same lided vs lidless (net is anchored to the
# measured peaks, so it is self-consistent; the split uses that assumption).
#
# Source: B200 lid sweep + lidless, 2026-11-17 (HTC 15000, lid 60.3x64.95, ~972 W).
# Hyeongjun, 2026-11-17.
# -----------------------------------------------------------------------------
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

THK = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 12.0, 16.0]
GPU_lided = [84.85, 82.49, 79.49, 76.29, 73.91, 73.83, 75.47, 77.61]
LIDLESS_GPU = 82.19
dHS   = [0.42, 0.84, 1.65, 3.17, 5.88, 10.34, 14.07, 17.38]  # HeatSpreader vertical drop
dTIM2 = [7.50, 6.98, 6.30, 5.49, 4.65, 3.90, 3.57, 3.39]     # TIM2 drop
Q = 972.0

added   = [round(dHS[i] + dTIM2[i], 2) for i in range(len(THK))]           # lid + TIM2 (added)
net     = [round(GPU_lided[i] - LIDLESS_GPU, 2) for i in range(len(THK))]  # lided - lidless
conv_red = [round(added[i] - net[i], 2) for i in range(len(THK))]          # convection reduction
benefit = [round(-net[i], 2) for i in range(len(THK))]                     # GPU_lidless - GPU_lided

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
      "..", "..", "04_Figures", "Draft", "P10_B200_resistance_balance"))
os.makedirs(OUT, exist_ok=True)

fig, (axa, axb) = plt.subplots(1, 2, figsize=(14, 5.7))

# (a) added vs convection-reduction
axa.plot(THK, added, "o-", color="#d1495b", lw=2.3, ms=7, label="added by lid + TIM2  (penalty)")
axa.plot(THK, conv_red, "s-", color="#2e86ab", lw=2.3, ms=7, label="convection reduction vs lidless  (gain)")
# crossover shading (added > reduction = lid worse than lidless)
axa.axvspan(0.2, 0.62, color="#f3d6c0", alpha=0.5)
axa.text(0.35, 20, "lid WORSE\nthan lidless\n(added > gain)", color="#8c3b3b", fontsize=8.5, ha="center")
axa.set_xscale("log"); axa.minorticks_off(); axa.set_xticks(THK)
axa.set_xticklabels([("%g" % t) for t in THK]); axa.set_xlim(0.2, 18)
axa.set_xlabel("heat-spreader thickness  [mm]")
axa.set_ylabel(r"temperature-drop contribution  [C]  (= R $\times$ 972 W)")
axa.set_title("(a)  added conduction (lid+TIM2) vs convection reduction")
axa.grid(alpha=0.3, which="both"); axa.legend(fontsize=9, loc="upper left")

# (b) net benefit = gain - penalty = GPU_lidless - GPU_lided
cols = ["#8c3b3b" if b < 0 else "#2e7d32" for b in benefit]
axb.bar(range(len(THK)), benefit, 0.6, color=cols)
axb.axhline(0, color="k", lw=1)
for xi, b in enumerate(benefit):
    axb.text(xi, b + (0.3 if b >= 0 else -0.6), "%+.1f" % b, ha="center", fontsize=9,
             color=("#2e7d32" if b >= 0 else "#8c3b3b"))
axb.set_xticks(range(len(THK))); axb.set_xticklabels([("%g" % t) for t in THK])
axb.set_xlabel("heat-spreader thickness  [mm]")
axb.set_ylabel("net benefit of the lid  [C]\n(GPU lidless - GPU lided)")
axb.set_title("(b)  net = convection reduction - added  (>0: lid helps)")
axb.grid(alpha=0.25, axis="y")

fig.suptitle("B200: does the spreader pay off? added (lid+TIM2) resistance vs "
             "convection resistance removed by spreading  (vs lidless GPU 82.2 C)", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.95])
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, "b200_resistance_balance.%s" % ext), dpi=200, bbox_inches="tight")

with open(os.path.join(OUT, "b200_resistance_balance.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["lid_thickness_mm", "GPU_lided_C", "GPU_lidless_C",
                 "added_dT_C",          # lid + TIM2 drops (conduction added)
                 "conv_reduction_dT_C", # convection resistance removed vs lidless
                 "net_dT_C",            # GPU_lided - GPU_lidless (signed)
                 "net_benefit_dT_C"])   # GPU_lidless - GPU_lided (>0 = lid helps)
    for i in range(len(THK)):
        wr.writerow([THK[i], GPU_lided[i], LIDLESS_GPU, added[i], conv_red[i], net[i], benefit[i]])
print("wrote", OUT)
print("added:", added); print("conv_reduction:", conv_red); print("net_benefit:", benefit)
