# HBM-on-GPU 2.5D Thermal Baseline — IEDM 2025 reproduction (adiabatic bottom, lid 3 mm)

Ansys Icepak (AEDT 2026 R1) model that reproduces the **2.5D baseline** of
Chen et al., *"Breaking the Thermal Bottleneck in 3D HBM-on-GPU Integration via
STCO,"* **IEDM 2025**. Self-contained and portable — drop this folder anywhere
and run `RUN.bat`.

## What this configuration is

| Item | Value | Note |
|---|---|---|
| Lid | **3.0 mm, full cover (65 × 65 mm = laminate)** | fixed; not swept |
| TIM2 | grease, 40 µm BLT, k = 5.2 W/mK | realistic uniform BLT for a large package |
| Bottom boundary | **adiabatic** (`COOL_BOTTOM = False`) | **lab convention** — see note below |
| GPU power | 414 W (BSPDN background + 10 BEOL hotspots) | nominal |
| HBM power | 40 W/stack × 4 = 160 W | → **total module 574 W** |
| GPU power map | `GPU_BG_FRAC = 0.39` | **IEDM-calibrated** background/hotspot split |
| Ambient / top HTC | 20 °C / h_top = 30000 W/m²K (cold plate) | |
| Mesh | global max 0.25 mm; die sub-region refined | |

### IEDM matching — read this
- The **power map and geometry are calibrated so the model reproduces the paper's
  2.5D peak of 69.1 °C**. The calibration knob is `GPU_BG_FRAC`; bracketing runs
  put the match at **≈ 0.39**, which is the value shipped here.
- **Boundary difference:** the IEDM paper's own 2.5D case uses an *air-cooled
  bottom* (~200 W/m²K). **This package uses an adiabatic bottom** (our lab's
  worst-case convention from 2026-11-11). An adiabatic bottom runs **hotter**
  than the paper's boundary, so this exact run is a *conservative* variant of the
  IEDM baseline, not a 1:1 digit match to 69.1 °C.
  - To reproduce the paper's boundary instead, set `COOL_BOTTOM = True` in
    `Model/hbm_gpu_2p5d.py` (applies 200 W/m²K to the laminate bottom).

## How to run

1. Make sure Ansys Electronics Desktop **2026 R1 (v261)** is installed. If your
   version differs, edit the `AEDT=` path at the top of `RUN.bat`.
2. Double-click **`RUN.bat`** (or run from a terminal). It executes three stages
   via `ansysedt.exe -ng -RunScriptAndExit`:
   - `driver_1_build.py` — new project, geometry, materials, boundary conditions
   - `driver_2_solve.py` — steady-state solve
   - `driver_3_post.py`  — export temperatures and field planes
3. Results land in **`Export/`**:
   - `summary_quick.txt` — one line: GPU_peak, GPU_min, HBM_base, model_min
   - `object_temperatures.csv` — per-object Tmax/Tmin (name, group, geometry, power)
   - `*.fld` — field planes (GPU BEOL, interposer, laminate bottom, lid top)

## Files

```
Baseline_IEDM2025_adiabatic_lid3mm/
├── RUN.bat                 # one-click: build → solve → post
├── README.md               # this file
├── Model/
│   ├── hbm_gpu_2p5d.py     # model generator (geometry/materials/power/BCs)  <- edit constants here
│   ├── driver_1_build.py   # MODEL path auto-detected from its own folder (portable)
│   ├── driver_2_solve.py
│   ├── driver_3_post.py
│   ├── analyze_results.py  # optional post-analysis
│   ├── plot_results.py     # optional quick plots
│   └── hbm_gpu_2p5d_geometry.csv   # regenerated on each build (dry-run of the model)
└── Export/                 # results written here
```

## Key constants (top of `Model/hbm_gpu_2p5d.py`)

```python
COOL_BOTTOM   = False     # adiabatic bottom (set True for paper's 200 W/m2K)
LAM_W, LAM_H  = 65.0, 65.0
INT_W, INT_H  = 54.0, 24.0   # interposer / chip
GPU_W, GPU_H  = 30.0, 22.0
LID_W, LID_H  = LAM_W, LAM_H  # lid = full laminate cover
T_LID         = 3.000         # lid thickness [mm]  (fixed)
T_TIM2        = 0.040         # TIM2 grease BLT [mm], k=5.2
P_GPU         = 414.0         # W
P_HBM         = 40.0          # W per stack (x4)  -> 574 W module total
GPU_BG_FRAC   = 0.39          # IEDM-calibrated background/hotspot split
```

## Notes
- The model is **linear** (constant k, constant h, fixed ambient): peak
  temperature rise `(T − 20 °C)` is proportional to total power. Verified
  directly (×1 vs ×2 power → ratio 2.000 on both GPU and HBM, 2026-11-12), so
  max-sustainable-power can be scaled analytically from this one run.
- Scripts use UTF-8 I/O (they contain Korean comments); run the drivers through
  `ansysedt.exe` as shown, and `python hbm_gpu_2p5d.py` alone only re-generates
  the geometry CSV (dry-run, no solver).
- Source of truth for ongoing work: `../Run_008_Reference/`. This folder is a
  frozen, share-ready snapshot (BG39, adiabatic, 3 mm).
