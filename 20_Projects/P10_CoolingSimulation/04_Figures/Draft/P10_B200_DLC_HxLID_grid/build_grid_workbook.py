# build_grid_workbook.py  (2026-11-19)
# B200 12-high DLC H_TOP x lid-thickness 42-cell grid -> Excel workbook.
# Sheets: Conditions | Power(per-die) | Grid(42 rows) | GPU_matrix(+chart) | HBM_matrix(+chart)
# Raw peaks are literals (sim output); derived cells use Excel formulas.
import csv, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference, Series
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, "grid_HxLID.csv")
OUT  = os.path.join(HERE, "B200_DLC_HxLID_grid_42cells_2026-11-19.xlsx")

rows = []
with open(SRC, newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append((float(r["H_TOP"]), float(r["T_LID_mm"]),
                     float(r["GPU_peak_C"]), float(r["HBM_peak_C"]),
                     float(r["model_min_C"]), r["run"]))
HS  = sorted({r[0] for r in rows})
THK = sorted({r[1] for r in rows})
def cell(H, t, idx):
    for r in rows:
        if r[0] == H and r[1] == t:
            return r[idx]
    return None

# ---- styles ----
F   = "Arial"
h1  = Font(name=F, size=14, bold=True)
h2  = Font(name=F, size=11, bold=True, color="FFFFFF")
bold= Font(name=F, size=10, bold=True)
reg = Font(name=F, size=10)
inp = Font(name=F, size=10, color="0000FF")          # blue = hardcoded input
note= Font(name=F, size=9, italic=True, color="595959")
hdrfill = PatternFill("solid", fgColor="305496")
subfill = PatternFill("solid", fgColor="D9E1F2")
keyfill = PatternFill("solid", fgColor="FFF2CC")
ctr = Alignment(horizontal="center", vertical="center")
lft = Alignment(horizontal="left", vertical="center", wrap_text=True)
thin= Side(style="thin", color="BFBFBF")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()

# ============== Conditions ==============
ws = wb.active; ws.title = "Conditions"
ws["A1"] = "B200 12-high DLC — H_TOP × lid-thickness grid (42 cells)"; ws["A1"].font = h1
ws.merge_cells("A1:D1")
cond = [
 ("Model", "b200_2die_8hbm.py (2 GPU dies + 8 HBM stacks, 2.5D on Si interposer)"),
 ("Package footprint", "laminate 75 × 75 mm (lid = laminate footprint, Cu k=400)"),
 ("HBM stack", "12-high (N_DRAM=12), stack ≈ 775 µm; base 11×11 mm"),
 ("Cooling (top)", "DLC cold-plate HTC H_TOP applied directly on lid top — NO TIM2"),
 ("Cooling (bottom)", "H_BOTTOM = 200 W/m²K"),
 ("Reference/ambient T", "T_amb = 45 °C (warm-water coolant reference)"),
 ("Solver", "Icepak conduction-only (AEDT 2026R1)"),
 ("Swept axes", "H_TOP ∈ {1000,5000,10000,15000,30000,50000} W/m²K  ×  lid ∈ {0.5,1,2,4,8,12,16} mm"),
 ("Peak definitions", "GPU_peak = max Tmax over {gpu,src_gpu}; HBM_peak = max Tmax over {base,dram,src_base}"),
 ("Package peak", "max(GPU_peak, HBM_peak); limiter = whichever is higher"),
 ("Data source", "Runs\\grid_HxLID.csv (per-cell Export\\object_temperatures.csv)"),
 ("Generated", "2026-11-19"),
]
r = 3
for k, v in cond:
    ws.cell(r, 1, k).font = bold
    c = ws.cell(r, 2, v); c.font = reg; c.alignment = lft
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    r += 1
ws.column_dimensions["A"].width = 20
for col in "BCDE": ws.column_dimensions[col].width = 24

# ============== Power (per-die) ==============
ws = wb.create_sheet("Power")
ws["A1"] = "Power dissipation — per die / per stack (total design power)"; ws["A1"].font = h1
ws.merge_cells("A1:E1")
ws["A2"] = "Blue = hardcoded input (from model b200_2die_8hbm.py). Black = formula. Grand total must equal 1068 W."
ws["A2"].font = note; ws.merge_cells("A2:E2")

def hdr(row, labels, c0=1):
    for j, t in enumerate(labels):
        c = ws.cell(row, c0 + j, t); c.font = h2; c.fill = hdrfill
        c.alignment = ctr; c.border = box

# -- GPU block --
ws["A4"] = "GPU die"; ws["A4"].font = Font(name=F, size=12, bold=True)
hdr(5, ["Component", "Per-die layer power [W]", "Note"])
gpu_layers = [
 ("BSPDN background (uniform)", 207.0, "P_GPU × GPU_BG_FRAC = 414 × 0.5"),
 ("Hotspots in BEOL_MXY",       207.0, "P_GPU × (1−0.5); split over 10 hotspots + 2 NVLink"),
]
rr = 6
for nm, w, nt in gpu_layers:
    ws.cell(rr,1,nm).font = reg; ws.cell(rr,1).border = box
    cc = ws.cell(rr,2,w); cc.font = inp; cc.alignment = ctr; cc.border = box
    ws.cell(rr,3,nt).font = note; ws.cell(rr,3).border = box; ws.cell(rr,3).alignment = lft
    rr += 1
ws.cell(rr,1,"GPU die TOTAL (P_GPU)").font = bold; ws.cell(rr,1).border = box
ws.cell(rr,2,f"=SUM(B6:B{rr-1})").font = bold; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"per single GPU die").font = note; ws.cell(rr,3).border = box
gpu_die_row = rr
rr += 1
ws.cell(rr,1,"Number of GPU dies (N_GPU_DIE)").font = reg; ws.cell(rr,1).border = box
ws.cell(rr,2,2).font = inp; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
n_gpu_row = rr
rr += 1
ws.cell(rr,1,"GPU subtotal").font = bold; ws.cell(rr,1).fill = subfill; ws.cell(rr,1).border = box
ws.cell(rr,2,f"=B{gpu_die_row}*B{n_gpu_row}").font = bold; ws.cell(rr,2).fill = subfill
ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"414 × 2 = 828 W").font = note; ws.cell(rr,3).border = box
gpu_sub_row = rr

# -- HBM block --
rr += 2
ws.cell(rr,1,"HBM stack (12-high)").font = Font(name=F, size=12, bold=True)
rr += 1
hdr(rr, ["Component", "Power [W]", "Note"]); hbm_hdr = rr
rr += 1
ws.cell(rr,1,"Base / logic die (PHY 4 + TSV 2)").font = reg; ws.cell(rr,1).border = box
ws.cell(rr,2,6.0).font = inp; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"P_BASE = P_PHY + P_TSV").font = note; ws.cell(rr,3).border = box
base_row = rr
rr += 1
ws.cell(rr,1,"DRAM die (each)").font = reg; ws.cell(rr,1).border = box
ws.cell(rr,2,2.0).font = inp; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"P_DRAM, uniform in Si layer").font = note; ws.cell(rr,3).border = box
dram_each_row = rr
rr += 1
ws.cell(rr,1,"DRAM dies per stack (N_DRAM)").font = reg; ws.cell(rr,1).border = box
ws.cell(rr,2,12).font = inp; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ndram_row = rr
rr += 1
ws.cell(rr,1,"DRAM subtotal per stack").font = reg; ws.cell(rr,1).border = box
ws.cell(rr,2,f"=B{dram_each_row}*B{ndram_row}").font = reg; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"2 × 12 = 24 W").font = note; ws.cell(rr,3).border = box
dram_sub_row = rr
rr += 1
ws.cell(rr,1,"HBM stack TOTAL (P_HBM)").font = bold; ws.cell(rr,1).border = box
ws.cell(rr,2,f"=B{base_row}+B{dram_sub_row}").font = bold; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"6 + 24 = 30 W per stack").font = note; ws.cell(rr,3).border = box
hbm_stack_row = rr
rr += 1
ws.cell(rr,1,"Number of HBM stacks").font = reg; ws.cell(rr,1).border = box
ws.cell(rr,2,8).font = inp; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"2 GPU dies × 4 stacks each").font = note; ws.cell(rr,3).border = box
n_hbm_row = rr
rr += 1
ws.cell(rr,1,"HBM subtotal").font = bold; ws.cell(rr,1).fill = subfill; ws.cell(rr,1).border = box
ws.cell(rr,2,f"=B{hbm_stack_row}*B{n_hbm_row}").font = bold; ws.cell(rr,2).fill = subfill
ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"30 × 8 = 240 W").font = note; ws.cell(rr,3).border = box
hbm_sub_row = rr

# -- grand total --
rr += 2
ws.cell(rr,1,"MODULE TOTAL POWER").font = Font(name=F, size=12, bold=True)
ws.cell(rr,1).fill = keyfill; ws.cell(rr,1).border = box
ws.cell(rr,2,f"=B{gpu_sub_row}+B{hbm_sub_row}").font = Font(name=F, size=12, bold=True)
ws.cell(rr,2).fill = keyfill; ws.cell(rr,2).alignment = ctr; ws.cell(rr,2).border = box
ws.cell(rr,3,"828 + 240 = 1068 W (design power for the whole grid)").font = note; ws.cell(rr,3).border = box
ws.column_dimensions["A"].width = 34
ws.column_dimensions["B"].width = 20
ws.column_dimensions["C"].width = 46

# ============== Grid (42 rows) ==============
ws = wb.create_sheet("Grid")
ws["A1"] = "42-cell grid results (per-cell peaks)"; ws["A1"].font = h1
ws.merge_cells("A1:G1")
cols = ["H_TOP [W/m²K]","Lid thk [mm]","GPU_peak [°C]","HBM_peak [°C]",
        "Package peak [°C]","Limiter","model_min [°C]"]
hdr_row = 3
for j, t in enumerate(cols, start=1):
    c = ws.cell(hdr_row, j, t); c.font = h2; c.fill = hdrfill; c.alignment = ctr; c.border = box
r = hdr_row + 1
data_sorted = sorted(rows, key=lambda x: (x[0], x[1]))
for (H, t, g, h, mn, run) in data_sorted:
    ws.cell(r,1,int(H)).alignment = ctr
    ws.cell(r,2,t).alignment = ctr
    ws.cell(r,3,round(g,2)).alignment = ctr
    ws.cell(r,4,round(h,2)).alignment = ctr
    ws.cell(r,5,f"=MAX(C{r},D{r})").alignment = ctr                 # formula
    ws.cell(r,6,f'=IF(C{r}>=D{r},"GPU","HBM")').alignment = ctr     # formula
    ws.cell(r,7,round(mn,2)).alignment = ctr
    for j in range(1,8):
        ws.cell(r,j).font = reg; ws.cell(r,j).border = box
    r += 1
for j,w in zip("ABCDEFG",[13,12,13,13,15,9,14]):
    ws.column_dimensions[j].width = w
ws.freeze_panes = "A4"

# ============== matrices + charts ==============
def matrix_sheet(name, idx, title):
    ws = wb.create_sheet(name)
    ws["A1"] = title; ws["A1"].font = h1; ws.merge_cells("A1:H1")
    ws["A2"] = "Rows = lid thickness [mm]; columns = H_TOP [W/m²K]. Values = peak °C (sim)."
    ws["A2"].font = note; ws.merge_cells("A2:H2")
    hr = 4
    ws.cell(hr,1,"Lid \\ H").font = h2; ws.cell(hr,1).fill = hdrfill
    ws.cell(hr,1).alignment = ctr; ws.cell(hr,1).border = box
    for j,H in enumerate(HS, start=2):
        c = ws.cell(hr,j,int(H)); c.font = h2; c.fill = hdrfill; c.alignment = ctr; c.border = box
    for i,t in enumerate(THK, start=1):
        rr = hr + i
        c = ws.cell(rr,1,t); c.font = bold; c.alignment = ctr; c.border = box; c.fill = subfill
        for j,H in enumerate(HS, start=2):
            v = cell(H,t,idx)
            cc = ws.cell(rr,j, round(v,2)); cc.font = reg; cc.alignment = ctr; cc.border = box
    # line chart: x = thickness, one series per H
    ch = LineChart(); ch.title = title; ch.style = 2
    ch.x_axis.title = "Lid thickness [mm]"; ch.y_axis.title = "Peak T [°C]"
    ch.height = 9; ch.width = 18
    data = Reference(ws, min_col=2, max_col=1+len(HS), min_row=hr, max_row=hr+len(THK))
    cats = Reference(ws, min_col=1, max_col=1, min_row=hr+1, max_row=hr+len(THK))
    ch.add_data(data, titles_from_data=True)
    ch.set_categories(cats)
    for s in ch.series:
        s.smooth = False
        s.marker.symbol = "circle"; s.marker.size = 5
    ws.add_chart(ch, "A" + str(hr + len(THK) + 3))
    ws.column_dimensions["A"].width = 10
    for j in range(2,2+len(HS)):
        ws.column_dimensions[get_column_letter(j)].width = 9
    return ws

matrix_sheet("GPU_matrix", 2, "GPU peak [°C] vs lid thickness, per H_TOP")
matrix_sheet("HBM_matrix", 3, "HBM peak [°C] vs lid thickness, per H_TOP")

wb.save(OUT)
print("wrote", OUT)
