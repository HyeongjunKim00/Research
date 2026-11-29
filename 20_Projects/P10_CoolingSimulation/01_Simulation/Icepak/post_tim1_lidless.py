# -*- coding: utf-8 -*-
# post_tim1_lidless.py - one-off POST ONLY on the already-solved lidless run
# (Run_036_Lidless_BG39v2). Exports the TIM1 bottom (die side) and top (heat-sink
# side) temperature planes so the vertical drop ACROSS TIM1 can be measured from
# the field. No solve - just opens the solved project and exports two grids.
#
# TIM1 geometry (from hbm_gpu_2p5d_geometry.csv): origin z=1.245 mm, thickness
# 0.200 mm, footprint x 5.5..59.5, y 20.5..44.5 mm. We sample just inside each
# face: bottom z=1.246, top z=1.444 (captures ~0.198 of the 0.200 mm layer).
# Launched by: ansysedt.exe -ng -RunScriptAndExit post_tim1_lidless.py
# Hyeongjun, 2026-11-13.
import os, io, traceback

MODEL  = os.path.dirname(os.path.abspath(__file__))  # portable: this file's folder
EXPORT = os.path.join(os.path.dirname(MODEL), "Export")
AEDT   = os.path.join(MODEL, "20261104_HBM2p5D_MeshGlobal025.aedt")
DONE   = os.path.join(EXPORT, "post_tim1_done.txt")
SOLUTION = "Setup1 : SteadyState"
QTY = "Temp"
log = []

def grid(oFR, name, x0, x1, y0, y1, z, step_mm):
    path = os.path.join(EXPORT, name + ".fld")
    oFR.CalcStack("clear")
    oFR.EnterQty(QTY)
    oFR.ExportOnGrid(path,
                     ["%.6fmm" % x0, "%.6fmm" % y0, "%.6fmm" % z],
                     ["%.6fmm" % x1, "%.6fmm" % y1, "%.6fmm" % z],
                     ["%.6fmm" % step_mm, "%.6fmm" % step_mm, "%.6fmm" % step_mm],
                     SOLUTION, [],
                     ["NAME:ExportOption", "IncludePtInOutput:=", True, "RefCSName:=", "Global",
                      "PtInSI:=", False, "FieldInRefCS:=", True],
                     "Cartesian", ["0mm", "0mm", "0mm"], False)
    oFR.CalcStack("clear")
    return os.path.exists(path)

try:
    oProject = oDesktop.OpenProject(AEDT)
    oDesign = oProject.SetActiveDesign("HBM_GPU_2p5D")
    oFR = oDesign.GetModule("FieldsReporter")
    # TIM1 bottom (die side) and top (heat-sink side), fine 0.1 mm grid
    ok1 = grid(oFR, "T_TIM1_bottom_lidless", 5.5, 59.5, 20.5, 44.5, 1.246, 0.1)
    log.append("T_TIM1_bottom_lidless exists=%s (z=1.246)" % ok1)
    ok2 = grid(oFR, "T_TIM1_top_lidless",    5.5, 59.5, 20.5, 44.5, 1.444, 0.1)
    log.append("T_TIM1_top_lidless exists=%s (z=1.444)" % ok2)
except Exception:
    log.append("FATAL\n" + traceback.format_exc())

try:
    fh = io.open(os.path.join(EXPORT, "post_tim1_log.txt"), "w", encoding="utf-8")
    fh.write(u"\n".join(log) + u"\n"); fh.close()
    open(DONE, "w").write("done\n")
except Exception:
    pass
