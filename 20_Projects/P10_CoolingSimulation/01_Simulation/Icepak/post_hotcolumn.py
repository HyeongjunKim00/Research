# -*- coding: utf-8 -*-
# post_hotcolumn.py  --  STANDARD per-layer vertical temperature-drop extraction.
# -----------------------------------------------------------------------------
# Rigorous "hot column" method (replaces the per-object Tmax proxy for layer dT):
#   1) find the die hotspot (x,y) from the field on the die/source plane,
#   2) read the temperature at the SAME (x,y) on each layer FACE going up the
#      stack (die top / TIM1 bottom / TIM1 top / Lid bottom / Lid top / TIM2 top),
#   3) per-layer vertical drop = that layer's (bottom face - top face).
# At each face we average a small patch (default 1x1 mm, 0.1 mm grid) centred on
# the hotspot, so a single noisy cell cannot swing the value. This is NOT a
# whole-plane average (that would mix in the cold edges and hide the hot column).
#
# Post ONLY: open an already-solved project and export; no solve. Portable:
# MODEL = this file's own folder, so copy it into any solved Run's Model dir.
# Reads layer z/dz from hbm_gpu_2p5d_geometry.csv (so it auto-adapts to lid
# thickness, lidless, etc.). Writes Export/hotcolumn_profile.csv.
# Hyeongjun, 2026-11-16.
# -----------------------------------------------------------------------------
import os, io, csv, traceback

MODEL  = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.join(os.path.dirname(MODEL), "Export")
GEOM   = os.path.join(MODEL, "hbm_gpu_2p5d_geometry.csv")
SOLUTION = "Setup1 : SteadyState"
QTY = "Temp"
EPS = 0.001          # mm, sample just inside a face
PATCH = 0.5          # mm, half-width of the averaging patch at the hotspot
PSTEP = 0.1          # mm, patch grid step
log = []

def find_aedt():
    for f in os.listdir(MODEL):
        if f.lower().endswith(".aedt"):
            return os.path.join(MODEL, f)
    raise Exception("no .aedt in %s" % MODEL)

def read_grid_fld(path):
    """return list of (x,y,val) skipping nan; assumes 2 header lines."""
    pts = []
    with open(path) as f:
        next(f); next(f)
        for ln in f:
            p = ln.split()
            if len(p) < 4:
                continue
            v = p[3]
            if "nan" in v.lower():
                continue
            pts.append((float(p[0]), float(p[1]), float(v)))
    return pts

def export_patch(oFR, name, x0, x1, y0, y1, z, step):
    path = os.path.join(EXPORT, "_hc_%s.fld" % name)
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
    return path

def patch_mean(oFR, hx, hy, z):
    path = export_patch(oFR, "patch", hx-PATCH, hx+PATCH, hy-PATCH, hy+PATCH, z, PSTEP)
    pts = read_grid_fld(path)
    try: os.remove(path)
    except Exception: pass
    if not pts:
        return float("nan")
    return sum(v for _,_,v in pts) / len(pts)

try:
    # ---- layer faces from geometry (auto-adapts to thickness / lidless) -------
    objs = {r["name"]: r for r in csv.DictReader(open(GEOM))}
    def face(nm):
        r = objs[nm]; z = float(r["z"]); dz = float(r["dz"]); return z, z+dz
    B200 = "HeatSpreader" in objs          # B200 model (renamed components, zone TIM)
    if B200:
        # GPU column: GPU die top -> TIM_GPU (0.1) -> HeatSpreader -> TIM_ColdPlate.
        # hotspot search over both GPU dies' footprint; TIM_GPU picked after hotspot.
        g1 = objs["GPU1_uBump"]; g2 = objs["GPU2_uBump"]
        gx = min(float(g1["x"]), float(g2["x"]))
        gx1 = max(float(g1["x"]) + float(g1["dx"]), float(g2["x"]) + float(g2["dx"]))
        gy = float(g1["y"]); gdx = gx1 - gx; gdy = float(g1["dy"])
        gtop = face("GPU1_Carrier")[1]      # GPU die top (both dies same z)
        scan_z = gtop - EPS
        lb, lt = face("HeatSpreader")       # lid bottom/top
        t2t = face("TIM_ColdPlate")[1]
        ladder = [("GPU_die_top",        gtop - EPS),
                  ("TIM_GPU_bottom",     gtop + EPS),
                  ("TIM_GPU_top",        lb - EPS),
                  ("HeatSpreader_bottom", lb + EPS),
                  ("HeatSpreader_top",   lt - EPS),
                  ("ColdPlate_top",      t2t - EPS)]
    else:
        tim_b, tim_t = face("TIM")          # IEDM model: TIM1 bottom/top
        scan_z = tim_b - EPS
        ladder = [("die_top(carrier)", tim_b - EPS),
                  ("TIM1_bottom",      tim_b + EPS),
                  ("TIM1_top",         tim_t - EPS)]
        if "Lid" in objs:
            lb, lt = face("Lid"); ladder += [("Lid_bottom", lb + EPS), ("Lid_top", lt - EPS)]
        if "TIM2" in objs:
            ladder += [("TIM2_top", face("TIM2")[1] - EPS)]
        g = objs.get("GPU_uBump") or objs.get("BSPDN")
        gx, gy, gdx, gdy = float(g["x"]), float(g["y"]), float(g["dx"]), float(g["dy"])

    oProject = oDesktop.OpenProject(find_aedt())
    oDesign  = oProject.SetActiveDesign("HBM_GPU_2p5D")
    oFR = oDesign.GetModule("FieldsReporter")

    # 1) hotspot (x,y): argmax of T on the die top plane over the GPU footprint
    hp = export_patch(oFR, "scan", gx+0.3, gx+gdx-0.3, gy+0.3, gy+gdy-0.3, scan_z, 0.25)
    pts = read_grid_fld(hp)
    try: os.remove(hp)
    except Exception: pass
    hx, hy, hmax = max(pts, key=lambda t: t[2])
    log.append("hotspot (x,y)=(%.2f,%.2f)  T=%.3f" % (hx, hy, hmax))

    # 2) temperature at each face along that column (patch-averaged)
    prof = []
    for nm, z in ladder:
        T = patch_mean(oFR, hx, hy, z)
        prof.append((nm, z, T))
        log.append("  %-16s z=%.4f  T=%.3f" % (nm, z, T))

    # 3) write profile + per-layer drops
    out = io.open(os.path.join(EXPORT, "hotcolumn_profile.csv"), "w", encoding="utf-8")
    out.write(u"# hot column at (x,y)=(%.3f,%.3f), patch %gx%g mm\n" % (hx, hy, 2*PATCH, 2*PATCH))
    out.write(u"face,z_mm,T_C\n")
    for nm, z, T in prof:
        out.write(u"%s,%.4f,%.4f\n" % (nm, z, T))
    out.write(u"\nlayer,dT_C (bottom_face - top_face)\n")
    def dT(a, b):
        da = dict((n, t) for n, _, t in prof)
        if a in da and b in da:
            return da[a] - da[b]
        return None
    pairs = ([("TIM_GPU", "TIM_GPU_bottom", "TIM_GPU_top"),
              ("HeatSpreader", "HeatSpreader_bottom", "HeatSpreader_top")] if B200 else
             [("TIM1", "TIM1_bottom", "TIM1_top"), ("Lid", "Lid_bottom", "Lid_top")])
    for lab, a, b in pairs:
        d = dT(a, b)
        if d is not None:
            out.write(u"%s,%.4f\n" % (lab, d))
    out.close()
    log.append("wrote hotcolumn_profile.csv")
except Exception:
    log.append("FATAL\n" + traceback.format_exc())

try:
    fh = io.open(os.path.join(EXPORT, "post_hotcolumn_log.txt"), "w", encoding="utf-8")
    fh.write(u"\n".join(log) + u"\n"); fh.close()
    open(os.path.join(EXPORT, "post_hotcolumn_done.txt"), "w").write("done\n")
except Exception:
    pass
