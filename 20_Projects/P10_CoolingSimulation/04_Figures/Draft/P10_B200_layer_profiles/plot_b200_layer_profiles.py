# -*- coding: utf-8 -*-
# plot_b200_layer_profiles.py
# -----------------------------------------------------------------------------
# VLSI-paper style: temperature at each layer/die from the interposer up, one
# curve per lid thickness (+ lidless). Avoids the "heat consumed" misread of the
# dT stacked bar -- shows the ACTUAL temperature profile.
#   (a) GPU column: interposer -> GPU die -> TIM1 -> heat spreader -> TIM2
#   (b) HBM stack (die index): base die + DRAM1..8  (max over the 8 stacks)
# Reads gpu_column_profile.csv / hbm_stack_profile.csv (object Tmax per layer),
# built from object_temperatures.csv of each B200 run (HTC 15000, lid 60.3x64.95).
# Hyeongjun, 2026-11-17.
# -----------------------------------------------------------------------------
import os, csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "04_Figures", "Draft", "P10_B200_layer_profiles"))

def read_profile(fn):
    rows = list(csv.reader(open(os.path.join(OUT, fn))))
    hdr = rows[0]
    cols = hdr[2:]  # temperature columns
    labels = [r[1] for r in rows[1:]]
    series = {}
    for c, name in enumerate(cols):
        vals = []
        for r in rows[1:]:
            v = r[2 + c]
            vals.append(float(v) if v != "" else np.nan)
        series[name] = vals
    return labels, cols, series

def nice(col):  # column name -> legend label
    if "lidless" in col: return "lidless"
    return col.replace("T_", "").replace("mm_C", " mm").replace("_C", "")

fig, (axa, axb) = plt.subplots(1, 2, figsize=(14.5, 6.0))
thk_cols = ["T_0.25mm_C","T_0.5mm_C","T_1mm_C","T_2mm_C","T_4mm_C","T_8mm_C","T_12mm_C","T_16mm_C"]
colors = cm.viridis(np.linspace(0.08, 0.9, len(thk_cols)))

# (a) GPU column
labels, cols, S = read_profile("gpu_column_profile.csv")
x = range(len(labels))
for c, col in enumerate(thk_cols):
    axa.plot(x, S[col], "o-", color=colors[c], lw=2, ms=5, label=nice(col))
axa.plot(x, S["T_lidless_C"], "s--", color="k", lw=2, ms=6, label="lidless")
axa.set_xticks(list(x)); axa.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
axa.set_ylabel("temperature  [C]"); axa.set_title("(a)  GPU column: interposer -> die -> TIM1 -> lid -> TIM2")
axa.grid(alpha=0.3); axa.legend(title="lid", fontsize=8, ncol=2)

# (b) HBM stack (die index)
labels, cols, S = read_profile("hbm_stack_profile.csv")
x = range(len(labels))
for c, col in enumerate(thk_cols):
    axb.plot(x, S[col], "o-", color=colors[c], lw=2, ms=5, label=nice(col))
axb.plot(x, S["T_lidless_C"], "s--", color="k", lw=2, ms=6, label="lidless")
axb.set_xticks(list(x)); axb.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
axb.set_xlabel("HBM die index  (base at interposer -> DRAM8 at top)")
axb.set_ylabel("temperature  [C]"); axb.set_title("(b)  HBM stack die-index profile")
axb.grid(alpha=0.3); axb.legend(title="lid", fontsize=8, ncol=2)

fig.suptitle("B200 layer temperature profiles vs lid thickness (HTC 15000, coolant 20 C) "
             "-- base die (bottom) is hottest; thicker lid raises HBM, lowers GPU", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.95])
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, "b200_layer_profiles.%s" % ext), dpi=200, bbox_inches="tight")
print("wrote", OUT)
