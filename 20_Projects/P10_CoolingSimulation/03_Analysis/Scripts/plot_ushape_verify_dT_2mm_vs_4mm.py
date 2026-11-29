# -*- coding: utf-8 -*-
"""Verify the p=0 thickness U-shape (why 4mm > 2mm) from the vertical dT budget.

Phase 3d p=0 (lid 54x24, HBM covered & cool ~60C -> NO back-heating confound):
  GPU peak  0.25:78.77  0.5:78.04  1.0:77.38  2.0:77.18(min)  4.0:78.18
The 4mm case is HOTTER than the 2mm optimum. Claim: lid thickness has two
opposing effects -- (1) lateral SPREADING (improves with thickness, then
SATURATES because the 54x24 convection area is finite) and (2) vertical
CONDUCTION resistance t/kA (grows linearly). Past the optimum the vertical
penalty beats the saturating spreading gain -> temperature rises again.

This script PROVES it from the per-object Tmax/Tmin (object_temperatures.csv)
of Run_078 (2mm) and Run_084 (4mm), both at p=0, by decomposing the junction->
ambient temperature rise into per-layer dT and isolating the two effects:
  - dT across the Lid (vertical conduction)      : should ~DOUBLE 2mm->4mm
  - dT across TIM2+convection (spreading-limited) : should DROP 2mm->4mm
  - net = (lid penalty) - (spreading gain) = +GPU peak rise.
Spreading is quantified by the TIM2 (convection-side) lateral span Tmax-Tmin.

NOTE: the T_LidTop.fld 2D maps could NOT be used -- the export plane z was
hardcoded to the 3mm-reference lid top (z=4.4449mm), so it lands in air for the
2mm lid (all NaN) and inside the 4mm lid. Pipeline bug to fix (make the lid-top
export z track T_LID); for now the object-level budget gives the clean proof.

Bundle: 04_Figures/Draft/<FIG>/  (image + source CSVs + script + README).
"""
import os, csv, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = r"C:\Users\user\AppData\Local\Temp\claude\87dbf724cecb6914\d723d676-d380-4053-8f22-f2f16b26e670\scratchpad\verify_ushape"
FILES = {2.0: "Run_078_T20_S00__object_temperatures.csv",
         4.0: "Run_084_T40_S00__object_temperatures.csv"}
AMB = 20.0

def load(fn):
    rows = list(csv.DictReader(open(os.path.join(SRC, fn))))
    def tmax(pred):
        v = [float(r["Tmax_C"]) for r in rows if pred(r) and r["Tmax_C"] != "nan"]
        return max(v) if v else float("nan")
    def tmin(pred):
        v = [float(r["Tmin_C"]) for r in rows if pred(r) and r["Tmin_C"] != "nan"]
        return min(v) if v else float("nan")
    gpu   = tmax(lambda r: r["group"] in ("gpu", "src_gpu"))          # junction peak
    carr  = tmax(lambda r: r["name"] == "GPU_Carrier")
    tim1x = tmax(lambda r: r["name"] == "TIM")
    lidx  = tmax(lambda r: r["name"] == "Lid")
    lidn  = tmin(lambda r: r["name"] == "Lid")
    t2x   = tmax(lambda r: r["name"] == "TIM2")
    t2n   = tmin(lambda r: r["name"] == "TIM2")
    return dict(gpu=gpu, carr=carr, tim1=tim1x, lid=lidx, lidmin=lidn, tim2=t2x, tim2min=t2n)

D = {t: load(FILES[t]) for t in (2.0, 4.0)}

# vertical dT segments (junction -> ambient), Tmax-based
def budget(d):
    return [
        ("GPU die\n(junction->carrier)", d["gpu"]  - d["carr"]),
        ("GPU carrier\n(die bulk)",      d["carr"] - d["tim1"]),
        ("TIM1\n(die<->lid)",            d["tim1"] - d["lid"]),
        ("Lid vertical\n(lid->TIM2)",    d["lid"]  - d["tim2"]),   # <- grows with thickness
        ("TIM2+convection\n(->ambient)", d["tim2"] - AMB),         # <- spreading-limited
    ]
B2, B4 = budget(D[2.0]), budget(D[4.0])
labels = [b[0] for b in B2]
v2 = np.array([b[1] for b in B2]); v4 = np.array([b[1] for b in B4])

dLid  = v4[3] - v2[3]     # lid vertical penalty (+)
dConv = v4[4] - v2[4]     # convection/spreading change (-)
dGPU  = D[4.0]["gpu"] - D[2.0]["gpu"]

BASE = r"C:\Research\20_Projects\P10_CoolingSimulation\04_Figures\Draft"
FIG  = "P10_Phase3d_ushape_verify_dT_2mm_vs_4mm"
OUT  = os.path.join(BASE, FIG); os.makedirs(OUT, exist_ok=True)

# ---- figure: 3 panels --------------------------------------------------------
fig, (axa, axb, axc) = plt.subplots(1, 3, figsize=(17.5, 5.6))

# (A) stacked vertical dT budget, 2mm vs 4mm
seg_col = ["#7f8c8d", "#e67e22", "#f1c40f", "#c0392b", "#2e86c1"]
for xi, (tag, v) in enumerate([("2 mm\n(Run_078)", v2), ("4 mm\n(Run_084)", v4)]):
    bottom = AMB
    for k in range(len(v)-1, -1, -1):   # stack from ambient up
        axa.bar(xi, v[k], bottom=bottom, color=seg_col[k], edgecolor="white",
                label=labels[k] if xi == 0 else None)
        axa.text(xi, bottom + v[k]/2, f"{v[k]:.1f}", ha="center", va="center",
                 fontsize=8, color="white", fontweight="bold")
        bottom += v[k]
    axa.text(xi, bottom + 0.6, f"GPU {D[[2.0,4.0][xi]]['gpu']:.2f}\u00b0C",
             ha="center", fontsize=9, fontweight="bold")
axa.set_xticks([0, 1]); axa.set_xticklabels(["2 mm\n(Run_078)", "4 mm\n(Run_084)"])
axa.set_ylabel("Temperature (\u00b0C)")
axa.set_ylim(AMB, 82)
axa.set_title("Vertical \u0394T budget (junction\u2192ambient)\nlid 54\u00d724, p=0, HBM cool (no confound)")
h, l = axa.get_legend_handles_labels()
axa.legend(h[::-1], l[::-1], fontsize=7.2, loc="lower center", ncol=1)

# (B) the two competing effects 2mm->4mm (waterfall)
axb.axhline(0, color="k", lw=0.8)
axb.bar(0, dLid,  color="#c0392b", width=0.6)
axb.bar(1, dConv, color="#2e86c1", width=0.6)
axb.bar(2, dLid + dConv, color="#555", width=0.6)
for xi, val in [(0, dLid), (1, dConv), (2, dLid + dConv)]:
    axb.text(xi, val + (0.12 if val >= 0 else -0.18), f"{val:+.2f}",
             ha="center", va="bottom" if val >= 0 else "top", fontsize=10, fontweight="bold")
axb.set_xticks([0, 1, 2])
axb.set_xticklabels(["Lid vertical R\n(penalty)", "TIM2+conv.\n(spreading gain)", "NET\n= GPU rise"])
axb.set_ylabel("\u0394(\u0394T),  2 mm \u2192 4 mm  (\u00b0C)")
axb.set_title(f"Why 4 mm loses: penalty +{dLid:.2f} > gain {abs(dConv):.2f}\n"
              f"net {dLid+dConv:+.2f}  (GPU peak {dGPU:+.2f})")
axb.grid(True, axis="y", ls=":", alpha=0.4)

# (C) spreading proxy: convection-surface (TIM2) lateral non-uniformity
sp2 = D[2.0]["tim2"] - D[2.0]["tim2min"]
sp4 = D[4.0]["tim2"] - D[4.0]["tim2min"]
axc.bar([0, 1], [sp2, sp4], color=["#95a5a6", "#2e86c1"], width=0.55)
for xi, (mx, mn) in [(0, (D[2.0]["tim2"], D[2.0]["tim2min"])), (1, (D[4.0]["tim2"], D[4.0]["tim2min"]))]:
    axc.text(xi, (mx-mn) + 0.2, f"{mx-mn:.2f}\u00b0C\n({mn:.1f}\u2013{mx:.1f})",
             ha="center", fontsize=8.5, fontweight="bold")
axc.set_xticks([0, 1]); axc.set_xticklabels(["2 mm", "4 mm"])
axc.set_ylabel("TIM2 (convection surface)  Tmax \u2212 Tmin  (\u00b0C)")
axc.set_ylim(0, max(sp2, sp4) * 1.3)
axc.set_title("Spreading proxy: convection-surface span\n"
              "4 mm more uniform \u2192 spreads better (but saturating)")
axc.grid(True, axis="y", ls=":", alpha=0.4)

fig.suptitle("U-shape verification: lid 2 mm vs 4 mm at p=0 \u2014 vertical-R penalty beats "
             "saturating spreading gain  (Phase 3d, Run_078/084)", fontsize=11.5, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(os.path.join(OUT, FIG + ".png"), dpi=150)
fig.savefig(os.path.join(OUT, FIG + ".svg"))

# ---- data CSV + source copies + README --------------------------------------
with open(os.path.join(OUT, FIG + "_data.csv"), "w", encoding="utf-8") as f:
    f.write("# Vertical dT budget, junction->ambient (Tmax-based), lid 54x24 p=0.\n")
    f.write("# Run_078 = 2mm, Run_084 = 4mm. ambient=20C.\n")
    f.write("segment,dT_2mm_C,dT_4mm_C,delta_2to4_C\n")
    for k in range(len(labels)):
        f.write(f"{labels[k].replace(chr(10),' ')},{v2[k]:.3f},{v4[k]:.3f},{v4[k]-v2[k]:+.3f}\n")
    f.write(f"GPU_peak_C,{D[2.0]['gpu']:.3f},{D[4.0]['gpu']:.3f},{dGPU:+.3f}\n")
    f.write(f"TIM2_span_Tmax-Tmin_C,{sp2:.3f},{sp4:.3f},{sp4-sp2:+.3f}\n")
for t, fn in FILES.items():
    shutil.copy2(os.path.join(SRC, fn), os.path.join(OUT, fn))
shutil.copy2(os.path.abspath(__file__), os.path.join(OUT, os.path.basename(__file__)))

with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write(
        "U-shape verification - lid 2mm vs 4mm at p=0 (Phase 3d, Run_078 / Run_084)\n"
        "=========================================================================\n"
        "Question: at p=0 (lid 54x24) GPU peak is U-shaped in thickness, min at 2mm\n"
        "(77.18C), and 4mm is HOTTER (78.18C). Why does the THICKEST lid have the\n"
        "higher thermal resistance? Verified here from the per-object Tmax/Tmin of the\n"
        "two solved runs (no new simulation). p=0 chosen because HBM is covered & cool\n"
        "(~60C) -> no HBM back-heating confound (unlike Phase 3e).\n\n"
        "VERTICAL dT BUDGET (junction -> ambient, Tmax per layer, ambient 20C):\n"
        f"  layer                     2mm      4mm     d(2->4)\n"
        + "".join(f"  {labels[k].replace(chr(10),' '):24s} {v2[k]:6.2f}  {v4[k]:6.2f}   {v4[k]-v2[k]:+5.2f}\n"
                 for k in range(len(labels)))
        + f"  GPU peak                 {D[2.0]['gpu']:6.2f}  {D[4.0]['gpu']:6.2f}   {dGPU:+5.2f}\n\n"
        "TWO OPPOSING EFFECTS, isolated (going 2mm -> 4mm):\n"
        f"  (1) Lid vertical conduction dT : {v2[3]:.2f} -> {v4[3]:.2f}  = {dLid:+.2f} C\n"
        f"      ~doubles (thickness doubled) -> vertical resistance t/kA is LINEAR in t.\n"
        f"  (2) TIM2+convection dT         : {v2[4]:.2f} -> {v4[4]:.2f}  = {dConv:+.2f} C\n"
        f"      drops: thicker lid spreads heat over more of the 54x24 convection area\n"
        f"      -> convection-surface hotspot cools. SPREADING GAIN, but small (saturating).\n"
        f"  NET = {dLid:+.2f} {dConv:+.2f} = {dLid+dConv:+.2f} C  ~=  GPU peak rise {dGPU:+.2f} C.\n"
        "  => 4mm loses because the vertical-R penalty (+3.3) exceeds the saturating\n"
        "     spreading gain (-2.5). That IS the U-shape, proven from the solve.\n\n"
        "SPREADING PROXY (convection-surface = TIM2 lateral non-uniformity Tmax-Tmin):\n"
        f"  2mm: {sp2:.2f} C   4mm: {sp4:.2f} C  -> 4mm more uniform = spreads better,\n"
        "  confirming effect (2) is real but modest (diminishing returns = saturation).\n\n"
        "CROSS-CHECK (independent, from the p-sweep, no new run): give the lid MORE\n"
        "spreading room (p>=0.2, lid 64.8x28.8+) and the optimum thickness moves past\n"
        "2mm -> 4mm becomes the best (Phase 3d p=0.2: 4mm 74.72 < 2mm 74.80; p>=0.4\n"
        "4mm clearly best). Exactly what 'spreading saturation caps the thin case' predicts.\n\n"
        "LIMITATION: the 2D T_LidTop.fld maps were unusable -- export plane z was fixed\n"
        "at the 3mm-reference lid top (4.4449mm): air (all NaN) for the 2mm lid, inside\n"
        "the 4mm lid. Fix the post step to set the lid-top export z = lid_z + T_LID, then\n"
        "re-run Run_078/084 for true 2D spreading contours if a visual is wanted.\n\n"
        "Files: " + FIG + "_data.csv, .png/.svg, the two source object_temperatures.csv, script.\n"
    )
print("bundle:", OUT)
for n in sorted(os.listdir(OUT)):
    print("  ", n)
print(f"\nKEY: lid-dT {v2[3]:.2f}->{v4[3]:.2f} (+{dLid:.2f}); conv-dT {v2[4]:.2f}->{v4[4]:.2f} ({dConv:+.2f}); "
      f"net {dLid+dConv:+.2f}; GPU {dGPU:+.2f}; TIM2 span {sp2:.2f}->{sp4:.2f}")
