# plot_dlc_grid_42.py
# B200 12-high DLC: H_TOP x lid-thickness 6x7=42-cell grid.
# Figures requested 2026-11-19: per-H lid-thickness variation curves.
#   fig1  GPU & HBM peak vs lid thickness, one curve per H (2 panels)
#   fig2  small multiples: one panel per H (GPU/HBM/package peak + optimum lid)
#   fig3  package-peak heatmap (max(GPU,HBM)) over H x lid, limiter annotated
# Source: Runs/grid_HxLID.csv (object_temperatures.csv peaks, 42 cells).
# Peak defs: GPU = max Tmax over groups {gpu,src_gpu}; HBM = {base,dram,src_base}.
import csv, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator

def logx(ax, thk):
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(FixedLocator(thk))
    ax.xaxis.set_major_formatter(FixedFormatter([f"{t:g}" for t in thk]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlim(thk[0] * 0.85, thk[-1] * 1.18)

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, "grid_HxLID.csv")

# ---- load ----
rows = []
with open(SRC, newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append(dict(H=float(r["H_TOP"]), t=float(r["T_LID_mm"]),
                         gpu=float(r["GPU_peak_C"]), hbm=float(r["HBM_peak_C"]),
                         tmin=float(r["model_min_C"])))
HS  = sorted({r["H"] for r in rows})           # 1000,5000,10000,15000,30000,50000
THK = sorted({r["t"] for r in rows})           # 0.5,1,2,4,8,12,16
def cell(H, t, key):
    for r in rows:
        if r["H"] == H and r["t"] == t:
            return r[key]
    return np.nan

# Okabe-Ito colorblind-safe palette, assigned low->high H
OI = ["#000000", "#E69F00", "#56B4E9", "#009E73", "#CC79A7", "#D55E00"]
CH = {H: OI[i] for i, H in enumerate(HS)}
def hlbl(H): return f"H={int(H):,}".replace(",", " ")  # thin space grouping

plt.rcParams.update({"font.size": 11, "axes.grid": True,
                     "grid.alpha": 0.25, "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "svg.fonttype": "none"})

# ================= fig1: GPU & HBM vs thickness, curve per H =================
fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), sharex=True)
for ax, key, ttl in ((axes[0], "gpu", "GPU peak"), (axes[1], "hbm", "HBM peak")):
    for H in HS:
        y = [cell(H, t, key) for t in THK]
        ax.plot(THK, y, "-o", color=CH[H], lw=2, ms=5, label=hlbl(H))
    ax.set_title(f"{ttl}  vs lid thickness", fontsize=12)
    ax.set_xlabel("Lid (heat spreader) thickness  [mm]")
    logx(ax, THK)
axes[0].set_ylabel("Peak temperature  [°C]")
axes[1].legend(title="DLC cold-plate HTC [W/m²K]", fontsize=9,
               title_fontsize=9.5, loc="upper center", ncol=2, framealpha=0.92)
fig.suptitle("B200 12-high DLC — lid-thickness sweep per cooling strength  "
             "(2×414 W GPU + 8×30 W HBM = 1068 W, Tamb 45 °C)", fontsize=12.5)
fig.tight_layout(rect=(0, 0, 1, 0.96))
for ext in ("png", "svg"):
    fig.savefig(os.path.join(HERE, f"fig1_peak_vs_thickness_perH.{ext}"),
                dpi=200, bbox_inches="tight")
plt.close(fig)

# ================= fig2: small multiples, one panel per H =================
fig, axes = plt.subplots(2, 3, figsize=(14, 8), sharex=True)
for ax, H in zip(axes.ravel(), HS):
    g = np.array([cell(H, t, "gpu") for t in THK])
    h = np.array([cell(H, t, "hbm") for t in THK])
    pk = np.maximum(g, h)
    io = int(np.argmin(pk))
    ax.plot(THK, g, "-o", color="#000000", lw=1.8, ms=4, label="GPU peak")
    ax.plot(THK, h, "-s", color="#D55E00", lw=1.8, ms=4, label="HBM peak")
    ax.plot(THK, pk, "--", color="#56B4E9", lw=1.6, label="package peak = max")
    ax.scatter([THK[io]], [pk[io]], s=90, facecolors="none",
               edgecolors="#009E73", linewidths=2, zorder=5)
    lim = "GPU-limited" if g[io] >= h[io] else "HBM-limited"
    ax.annotate(f"opt {THK[io]:g} mm\n{pk[io]:.0f}°C\n({lim})",
                (THK[io], pk[io]), xytext=(8, -4), textcoords="offset points",
                fontsize=8, color="#009E73")
    ax.set_title(hlbl(H) + "  W/m²K", fontsize=11)
    logx(ax, THK)
    ax.tick_params(labelsize=8.5)
for ax in axes[-1]:
    ax.set_xlabel("Lid thickness [mm]", fontsize=9.5)
for ax in axes[:, 0]:
    ax.set_ylabel("Peak T [°C]", fontsize=9.5)
axes[0, 0].legend(fontsize=8.5, loc="upper right", framealpha=0.9)
fig.suptitle("B200 12-high DLC — per-H lid-thickness response "
             "(○ = package-peak optimum lid)", fontsize=12.5)
fig.tight_layout(rect=(0, 0, 1, 0.96))
for ext in ("png", "svg"):
    fig.savefig(os.path.join(HERE, f"fig2_smallmultiples_perH.{ext}"),
                dpi=200, bbox_inches="tight")
plt.close(fig)

# ================= fig3: package-peak heatmap =================
M = np.array([[max(cell(H, t, "gpu"), cell(H, t, "hbm")) for H in HS] for t in THK])
fig, ax = plt.subplots(figsize=(8.8, 6.2))
im = ax.imshow(M, origin="lower", aspect="auto", cmap="inferno")
ax.set_xticks(range(len(HS))); ax.set_xticklabels([f"{int(h)}" for h in HS])
ax.set_yticks(range(len(THK))); ax.set_yticklabels([f"{t:g}" for t in THK])
ax.set_xlabel("DLC cold-plate HTC  [W/m²K]")
ax.set_ylabel("Lid thickness  [mm]")
ax.set_title("Package peak temperature = max(GPU, HBM)  [°C]\n"
             "label = °C and limiter (G=GPU / H=HBM)")
for i, t in enumerate(THK):
    for j, H in enumerate(HS):
        g, h = cell(H, t, "gpu"), cell(H, t, "hbm")
        lim = "G" if g >= h else "H"
        v = max(g, h)
        tc = "white" if v < M.max() * 0.72 else "black"
        ax.text(j, i, f"{v:.0f}\n{lim}", ha="center", va="center",
                fontsize=8, color=tc)
# mark per-H optimum lid (min down each column)
for j in range(len(HS)):
    i = int(np.argmin(M[:, j]))
    ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                               edgecolor="#39FF14", lw=2.2))
fig.colorbar(im, ax=ax, label="Peak T [°C]")
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(HERE, f"fig3_packagepeak_heatmap.{ext}"),
                dpi=200, bbox_inches="tight")
plt.close(fig)

print("figures written:",
      [f for f in os.listdir(HERE) if f.startswith("fig") and f.endswith("png")])
