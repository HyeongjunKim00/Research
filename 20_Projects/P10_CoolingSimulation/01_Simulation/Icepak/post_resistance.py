# -*- coding: utf-8 -*-
# post_resistance.py -- AREA-AVERAGE face temperatures + BC heat-flow, for the
# resistance-network analysis of the top cooling path (TIM1 -> Lid -> convection).
# -----------------------------------------------------------------------------
# WHY (vs post_hotcolumn.py): a layer's thermal resistance is a 2D/3D quantity.
# The standard (ASTM D5470 / JESD51 style) definition uses AREA-AVERAGED face
# temperatures over the relevant footprint and the heat flowing THROUGH it:
#     R_layer = ( Tbar_bottom_face - Tbar_top_face ) / Q_through
# This script EXTRACTS ONLY the raw inputs (area-averaged plane temperatures over
# named footprints + the top/bottom convective heat split from the BC). All the
# resistance arithmetic and the R_spreading = R_lid,eff - R_1D split is done
# locally from resistance_profile.csv, so the definitions can be iterated without
# re-solving. Post ONLY: opens an already-solved project, no solve.
# Reuses the proven ExportOnGrid+read_fld pattern from post_hotcolumn.py.
# Hyeongjun, 2026-11-23.
# -----------------------------------------------------------------------------
import os, io, csv, re, traceback

MODEL  = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.join(os.path.dirname(MODEL), "Export")
GEOM   = os.path.join(MODEL, "hbm_gpu_2p5d_geometry.csv")
SOLUTION = "Setup1 : SteadyState"
QTY = "Temp"
EPS = 0.001        # mm, sample just inside a face
STEP_FINE = 0.25   # mm, grid step for die footprints
STEP_COARSE = 0.5  # mm, grid step for big (lid/laminate) footprints
T_AMB = 45.0
H_BOTTOM = 200.0
K_LID = 400.0      # W/mK, Cu lid
log = []

def find_aedt():
    for f in os.listdir(MODEL):
        if f.lower().endswith(".aedt"):
            return os.path.join(MODEL, f)
    raise Exception("no .aedt in %s" % MODEL)

def read_model_const(name, default=None):
    """grep a top-level numeric constant from the cell's model .py (e.g. H_TOP)."""
    for f in os.listdir(MODEL):
        if f.lower().endswith(".py") and "2die_8hbm" in f.lower():
            txt = io.open(os.path.join(MODEL, f), "r", encoding="utf-8", errors="ignore").read()
            m = re.search(r"(?m)^%s\s*=\s*([0-9.]+)" % re.escape(name), txt)
            if m:
                return float(m.group(1))
    return default

def read_fld(path):
    pts = []
    with open(path) as f:
        next(f); next(f)
        for ln in f:
            p = ln.split()
            if len(p) < 4:
                continue
            if "nan" in p[3].lower():
                continue
            pts.append((float(p[0]), float(p[1]), float(p[3])))
    return pts

def export_rect(oFR, tag, x0, x1, y0, y1, z, step):
    path = os.path.join(EXPORT, "_r_%s.fld" % tag)
    oFR.CalcStack("clear"); oFR.EnterQty(QTY)
    oFR.ExportOnGrid(path,
        ["%.6fmm" % x0, "%.6fmm" % y0, "%.6fmm" % z],
        ["%.6fmm" % x1, "%.6fmm" % y1, "%.6fmm" % z],
        ["%.6fmm" % step, "%.6fmm" % step, "%.6fmm" % step],
        SOLUTION, [],
        ["NAME:ExportOption", "IncludePtInOutput:=", True, "RefCSName:=", "Global",
         "PtInSI:=", False, "FieldInRefCS:=", True],
        "Cartesian", ["0mm", "0mm", "0mm"], False)
    oFR.CalcStack("clear")
    pts = read_fld(path)
    try: os.remove(path)
    except Exception: pass
    return pts

def areamean_over(oFR, rects, z, step):
    """area-average temperature at plane z pooled over a list of (x0,y0,dx,dy) footprints."""
    pool = []
    for i, (x, y, dx, dy) in enumerate(rects):
        pts = export_rect(oFR, "f%d" % i, x+EPS, x+dx-EPS, y+EPS, y+dy-EPS, z, step)
        pool += [v for _, _, v in pts]
    if not pool:
        return float("nan"), 0
    return sum(pool)/len(pool), len(pool)

try:
    rows = list(csv.DictReader(open(GEOM)))
    byname = {r["name"]: r for r in rows}
    def foot(r):   return (float(r["x"]), float(r["y"]), float(r["dx"]), float(r["dy"]))
    def ztop(nm):  r = byname[nm]; return float(r["z"]) + float(r["dz"])
    def zbot(nm):  return float(byname[nm]["z"])

    # --- footprints ---
    gpu_rects = [foot(byname["GPU1_Carrier"]), foot(byname["GPU2_Carrier"])]
    base_rects = {}
    for r in rows:
        if r["group"] == "base":
            m = re.match(r"(HBM\d+)_", r["name"])
            if m: base_rects.setdefault(m.group(1), foot(r))
    hbm_rects = list(base_rects.values())
    lid = byname["HeatSpreader"]; lid_rect = foot(lid)
    lam = byname["Substrate"];    lam_rect = foot(lam)
    intp = byname["Interposer_Si"]; active_rect = [foot(intp)]

    # --- stack z faces (auto-adapts to lid thickness) ---
    z_gpu_top = ztop("GPU1_Carrier")          # GPU die top
    z_tim_gpu_top = ztop("TIM_GPU1")          # = lid bottom
    z_hbm_top = zbot("TIM_HBM1")              # HBM stack top (TIM_HBM bottom)
    z_lid_bot = zbot("HeatSpreader")
    z_lid_top = ztop("HeatSpreader")
    t_lid = float(lid["dz"])
    h_top = read_model_const("H_TOP")

    oProject = oDesktop.OpenProject(find_aedt())
    oDesign  = oProject.SetActiveDesign("HBM_GPU_2p5D")
    oFR = oDesign.GetModule("FieldsReporter")

    rec = {}
    def put(k, fn):
        try:
            v = fn(); rec[k] = v; log.append("OK   %s = %s" % (k, v))
        except Exception:
            rec[k] = float("nan"); log.append("FAIL %s\n%s" % (k, traceback.format_exc()))

    # GPU path area-average face temps
    put("Tbar_GPU_dietop",   lambda: areamean_over(oFR, gpu_rects, z_gpu_top - EPS, STEP_FINE)[0])
    put("Tbar_TIMgpu_bot",   lambda: areamean_over(oFR, gpu_rects, z_gpu_top + EPS, STEP_FINE)[0])
    put("Tbar_TIMgpu_top",   lambda: areamean_over(oFR, gpu_rects, z_tim_gpu_top - EPS, STEP_FINE)[0])
    put("Tbar_lidbot_GPU",   lambda: areamean_over(oFR, gpu_rects, z_lid_bot + EPS, STEP_FINE)[0])
    # HBM path
    put("Tbar_HBM_top",      lambda: areamean_over(oFR, hbm_rects, z_hbm_top - EPS, STEP_FINE)[0])
    put("Tbar_TIMhbm_bot",   lambda: areamean_over(oFR, hbm_rects, z_hbm_top + EPS, STEP_FINE)[0])
    put("Tbar_TIMhbm_top",   lambda: areamean_over(oFR, hbm_rects, z_lid_bot - EPS, STEP_FINE)[0])
    put("Tbar_lidbot_HBM",   lambda: areamean_over(oFR, hbm_rects, z_lid_bot + EPS, STEP_FINE)[0])
    # lid planes
    put("Tbar_lidbot_active",lambda: areamean_over(oFR, active_rect, z_lid_bot + EPS, STEP_COARSE)[0])
    put("Tbar_lidtop_full",  lambda: areamean_over(oFR, [lid_rect], z_lid_top - EPS, STEP_COARSE)[0])
    put("Tbar_lambot_full",  lambda: areamean_over(oFR, [lam_rect], zbot("Substrate") + EPS, STEP_COARSE)[0])

    # geometry/areas (mm^2) and BC heat split
    A_lidtop = lid_rect[2] * lid_rect[3]
    A_lambot = lam_rect[2] * lam_rect[3]
    A_active = active_rect[0][2] * active_rect[0][3]
    A_gpu = sum(r[2]*r[3] for r in gpu_rects)
    A_hbm = sum(r[2]*r[3] for r in hbm_rects)
    def q(h, A_mm2, Tbar):   # W = h[W/m2K] * A[m2] * dT
        return h * (A_mm2 * 1e-6) * (Tbar - T_AMB)
    Q_top = q(h_top, A_lidtop, rec.get("Tbar_lidtop_full", float("nan"))) if h_top else float("nan")
    Q_bot = q(H_BOTTOM, A_lambot, rec.get("Tbar_lambot_full", float("nan")))

    out = io.open(os.path.join(EXPORT, "resistance_profile.csv"), "w", encoding="utf-8")
    out.write(u"key,value\n")
    meta = [("cell", os.path.basename(os.path.dirname(MODEL))),
            ("H_TOP", h_top), ("T_LID_mm", t_lid), ("T_AMB", T_AMB), ("H_BOTTOM", H_BOTTOM),
            ("K_LID", K_LID),
            ("A_lidtop_mm2", A_lidtop), ("A_lambot_mm2", A_lambot), ("A_active_mm2", A_active),
            ("A_gpu_mm2", A_gpu), ("A_hbm_mm2", A_hbm),
            ("z_gpu_top", z_gpu_top), ("z_hbm_top", z_hbm_top),
            ("z_lid_bot", z_lid_bot), ("z_lid_top", z_lid_top),
            ("Q_top_W", Q_top), ("Q_bot_W", Q_bot), ("Q_sum_W", Q_top + Q_bot)]
    for k, v in meta:
        out.write(u"%s,%s\n" % (k, v))
    for k in rec:
        out.write(u"%s,%.6f\n" % (k, rec[k]))
    out.close()
    log.append("Q_top=%.1f Q_bot=%.1f sum=%.1f (target 1068)" % (Q_top, Q_bot, Q_top + Q_bot))
    log.append("wrote resistance_profile.csv")
except Exception:
    log.append("FATAL\n" + traceback.format_exc())

try:
    io.open(os.path.join(EXPORT, "post_resistance_log.txt"), "w", encoding="utf-8").write(u"\n".join(log) + u"\n")
    open(os.path.join(EXPORT, "post_resistance_done.txt"), "w").write("done\n")
except Exception:
    pass
