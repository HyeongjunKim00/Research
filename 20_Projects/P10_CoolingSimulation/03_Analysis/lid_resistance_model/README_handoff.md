# Lid thermal-resistance modeling — handoff brief

**For:** an AI assistant continuing this thermal-packaging study.
**Goal:** model the top cooling path (TIM1 → Lid → TIM2 → convection) as a **3D thermal-resistance network** and use it to verify, as a resistance trade-off, the professor's framing of the lid-thickness question — then validate against an existing 42-cell Icepak grid.

This folder is self-contained. Files:
- `README_handoff.md` — this brief (the task + all inputs).
- `heat_source_placement.csv` — GPU×2 + HBM×8 center coordinates / footprints / power (lid 75×75 frame).
- `grid_HxLID.csv` — 42-cell Icepak result table to validate against.

---

## 1. Role / background

Target: a B200-class 2.5D HBM-GPU package (2 GPU dies + 8 HBM stacks on a Si interposer), **DLC (direct-liquid-cooled)** on top. We have already solved, in Ansys Icepak (conduction-only, AEDT 2026R1), a 2D grid of **top cold-plate HTC (H_TOP) × lid (heat-spreader) thickness** — 6 × 7 = **42 cells** (`grid_HxLID.csv`).

## 2. The task (professor's assignment — the point of this work)

Re-express the lid-thickness trade-off in terms of **thermal resistance**, not just temperature, and prove/test it:

- Trade-off to examine: the **max-temperature (Tmax) reduction** gained by adding/thickening the lid **vs** the **increase in total (series) thermal resistance** it causes.
- Model the top cooling path in **3D**: `TIM1 → Lid → TIM2 → convection`, as a resistance network. "3D" = include **heat spreading / constriction resistance**, not only 1D conduction.

**Hypothesis to verify (stay neutral; let the numbers decide):** thickening the lid (a) improves lateral spreading → heat reaches the cold-plate over a larger effective area → **Tmax down**, but (b) lengthens the vertical conduction path → **resistance up**; the **net** of the two produces an **optimum thickness**. Explicitly test whether "total resistance increases monotonically" is even true, or whether the total junction-to-coolant resistance **decreases, hits a minimum, then increases**. If the model disagrees with the professor's framing, present that with numbers — a reported result either way is the deliverable.

Note on consistency: junction-to-coolant resistance is `R_jc = (Tmax − T_coolant) / Q`, so "Tmax down" and "R_jc up" cannot both describe the *net* at once. To split "benefit vs cost," **decompose** R into its series components and show which rise and which fall with thickness.

## 3. Physical model to build (series resistance, top path, 3D spreading)

Junction (die top, heat-injection plane) → coolant:

```
R_jc(t) = R_TIM1 + R_lid(t) + R_TIM2 + R_conv
  R_TIM1      = BLT / (k_TIM · A_source)                 # 1D, per source area
  R_lid(t)    = R_spreading(t) + R_1D,lid(t)
       R_1D,lid     = t / (k_lid · A_lid)
       R_spreading  = constriction from small source area to full lid area,
                      t-dependent — use a published closed form:
                      Muzychka–Culham–Yovanovich (rectangular source on a
                      finite rectangular isotropic plate with uniform
                      convective back boundary), or Lee–Song–Moran–Garimella
                      (1995). State the equation, assumptions, and source grade.
  R_TIM2      = BLT2 / (k_TIM2 · A_lid)                   # DLC case: BLT2 = 0 (see §6)
  R_conv      = 1 / (h · A_lid,top)                       # full lid top; independent of t
```

Temperature (superposition for multiple sources):
```
T_source ≈ T_amb + Q_total·R_conv,mean
                 + Q_source·(R_spreading_local + R_1D,lid,local + R_TIM1)
```
Compute the **GPU path and the HBM path separately** so they map onto `GPU_peak` and `HBM_peak`. Superpose each source's spreading field for source-to-source interaction (coordinates in `heat_source_placement.csv`).

## 4. Inputs (exact, from model `b200_2die_8hbm.py`; units mm / W / °C / W·m⁻²K⁻¹)

**Geometry**
- Lid (heat spreader) = Cu, footprint **75 × 75**, thickness **t** (variable) ∈ {0.5, 1, 2, 4, 8, 12, 16}
- GPU die **25 × 32** (~800 mm²), ×2. HBM base **10.975 × 10.975** (~120 mm²), ×8.
- Source placement + power: see `heat_source_placement.csv` (origin = lid lower-left corner, x,y ∈ [0,75]).
- Si interposer 53 × 57 sits below the dies (lateral path below the junction; this task is the **top** path).

**Materials (k, W/mK)** — isotropic unless noted
- Lid (Cu): **400**
- TIM1 material: **8** (compliant polymer TIM)
- TIM2: parameter (DLC case absent)

**Layer BLT**
- GPU-zone TIM1 = **0.10 mm** (+ flat lid gives a **0.20 mm Cu pedestal** over GPU, k=400)
- HBM-zone TIM1 = **0.30 mm**
- TIM2 = **0.000 mm** (DLC: HTC applied directly on lid top — no TIM2)

**Power (total 1068 W)**
- GPU: **414 W/die × 2 = 828 W** (per die: 207 W uniform BSPDN background + 207 W concentrated BEOL_MXY hotspots)
- HBM: **30 W/stack × 8 = 240 W** (base/logic 6 W = PHY 4 + TSV 2; DRAM 2 W × 12 dies)

**Boundary conditions**
- Top convection: **H_TOP** (variable) ∈ {1000, 5000, 10000, 15000, 30000, 50000}, reference temp **T_amb = 45 °C**, applied on the lid top 75 × 75.
- Bottom: h = **200**, 45 °C (laminate package bottom; secondary path).

**Sim peak definitions (for comparison)**
- `GPU_peak` = max Tmax over groups {gpu, src_gpu}; `HBM_peak` = max Tmax over {base, dram, src_base}.

**Nearest-neighbor spacing (for interaction terms)**
- GPU1↔GPU2 center-to-center 25.3 mm; GPU↔adjacent HBM ≈ 24 mm; same-row HBM↔HBM 10.975 mm.

## 5. Validation (core step)

Compute model `Tmax(GPU)`, `Tmax(HBM)` as functions of (t, h) and compare to the 42 cells in `grid_HxLID.csv`. In particular:
- For each h, find the lid thickness that **minimizes package peak = max(GPU, HBM)**; compare model vs sim.
  Sim optima: **H1000→8, H5000→4, H10000→2, H15000→1, H30000→0.5, H50000→0.5 mm.**
- Plot `R_jc(t)` and its decomposition `R_TIM1 / R_spreading / R_1D,lid / R_conv` vs thickness; show whether total R is monotone-increasing or has a minimum.
- Analyze model↔sim discrepancies honestly (non-uniform 3D flux, intra-die hotspot secondary spreading, source-to-source coupling, finite-plate assumptions). Do **not** fabricate numbers; if it doesn't match, say so.

`grid_HxLID.csv` columns: `H_TOP`[W/m²K], `T_LID_mm`[mm], `GPU_peak_C`, `HBM_peak_C`, `model_min_C`[°C], `run`.

## 6. Deliverables

1. Reproducible calculation script (Python preferred) + short write-up (method, equations, sources, assumptions).
2. Figures: (a) `R_jc` and component decomposition vs thickness (several h); (b) model `Tmax(t)` vs sim `Tmax(t)` overlay; (c) optimum thickness vs h (model vs sim).
3. 1–2 paragraph conclusion: is the professor's "Tmax down vs total resistance up" description accurate for this system, or is "R_spreading down vs R_1D up → net minimum" the better description? Decide with numbers.

## 7. Constraints / rules

- Write math as **plain text + Unicode**, no LaTeX (read in a terminal).
- Attach a **source + confidence grade** to every key number and correlation (prefer primary literature). Never invent values.
- Don't mix different thermal-resistance definitions / reference temperatures / areas when comparing — state each definition.
- Keep **TIM2 as a parameter**: match the sim with TIM2 = 0 (DLC), **and** show one "conventional lidded + TIM2 > 0" case to illustrate the full TIM1→Lid→TIM2→convection stack the professor named.
- Do not send private research/personal information to external services.

---

*Source of truth for geometry/materials/power: `.../01_Simulation/Icepak/B200_Model/b200_2die_8hbm.py`. Coordinates in `heat_source_placement.csv` were extracted from the actual build output (`hbm_gpu_2p5d_geometry.csv`). Generated 2026-11-20.*
