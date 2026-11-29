# -*- coding: utf-8 -*-
# make_setup_diagram.py
# Generates an editable draw.io diagram (.drawio / .xml, opens in app.diagrams.net
# and imports into Visio) documenting the B200 2.5D thermal-model SETUP and its
# VERIFICATION STATUS against the IMEC IEDM 2025 paper (+ other sources).
# Hyeongjun fills in / updates the "to verify" and "notes" boxes over time.
# Hyeongjun, 2026-11-18.
import html, os

STATUS = {  # name -> fillColor (draw.io)
    "verified":  "#d5e8d4",  # green : matches paper / confirmed source
    "assumed":   "#fff2cc",  # yellow: our reasonable choice (not from paper)
    "unverified":"#f8cecc",  # red   : needs checking against paper
    "mismatch":  "#ffe6cc",  # orange: differs from the paper on purpose
}
cells = []
_id = [10]
def nid():
    _id[0] += 1; return "n%d" % _id[0]

def box(x, y, w, h, text, fill="#ffffff", stroke="#333333", font=11, bold=0, align="center"):
    i = nid()
    t = html.escape(text).replace("\n", "&lt;br&gt;")
    style = ("rounded=0;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;"
             "fontSize=%d;fontStyle=%d;align=%s;verticalAlign=middle;spacing=4;"
             % (fill, stroke, font, bold, align))
    cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="1">'
                 '<mxGeometry x="%d" y="%d" width="%d" height="%d" as="geometry"/></mxCell>'
                 % (i, t, style, x, y, w, h))
    return i

# ---- title ----
box(40, 16, 920, 40,
    "B200 2.5D Thermal Model — SETUP VERIFICATION vs IMEC IEDM 2025  (living doc; update the yellow/red boxes)",
    fill="#dae8fc", font=14, bold=1)

# ---- legend ----
box(40, 70, 300, 24, "VERIFICATION STATUS (color)", fill="#f5f5f5", font=11, bold=1)
box(40, 96,  300, 22, "GREEN  = verified / matches source [A]", fill=STATUS["verified"], font=10, align="left")
box(40, 118, 300, 22, "YELLOW = our assumption (not from paper)", fill=STATUS["assumed"], font=10, align="left")
box(40, 140, 300, 22, "RED    = UNVERIFIED — check vs paper", fill=STATUS["unverified"], font=10, align="left")
box(40, 162, 300, 22, "ORANGE = on-purpose mismatch vs paper", fill=STATUS["mismatch"], font=10, align="left")

# ---- vertical stack (top = cold plate, bottom = substrate) ----
sx, sw, sh, gap = 360, 300, 46, 6
sy = 70
stack = [
 ("Cold plate (top BC)", "HTC = 15000 W/m2K,  coolant 20 C", "assumed"),
 ("TIM2 (lid <-> cold plate)", "BLT 100 um,  k = 8 W/mK", "assumed"),
 ("Heat spreader (lid, Cu)", "k = 400,  60.3 x 64.95 mm,  t = SWEEP 0.25..16 mm", "assumed"),
 ("TIM1 (die <-> lid)", "GPU 100 um / HBM 300 um,  k = 8 W/mK", "assumed"),
 ("Dies", "GPU x2 (25x32, 414 W ea) + HBM x8 (8-high, 18 W ea)", "unverified"),
 ("Interposer (CoWoS)", "Si 95 um + BEOL 5 um + CuPillar 70 um", "assumed"),
 ("Substrate (laminate)", "75 x 75 mm, 300 um, k = 13 W/mK", "assumed"),
 ("Bottom BC", "ADIABATIC  (IMEC baseline used 200 W/m2K air)", "mismatch"),
]
for j, (nm, det, st) in enumerate(stack):
    y = sy + j*(sh+gap)
    box(sx, y, sw, sh, "%s\n%s" % (nm, det), fill=STATUS[st], font=10, bold=0)

# ---- right column: power ----
rx = 700
box(rx, 70, 260, 24, "POWER MAP", fill="#f5f5f5", font=11, bold=1)
box(rx, 96, 260, 150,
    "TOTAL ~972 W\n"
    "GPU: 414 W/die x2 = 828 W\n"
    "  (BSPDN background 50% + BEOL hotspots)\n"
    "HBM: 18 W/stack x8 = 144 W\n"
    "  (base die 6 W + DRAM 1.5 W x8)\n"
    "vs IMEC: GPU 414 W, HBM 40 W/stack (?)",
    fill=STATUS["unverified"], font=9, align="left")

# ---- right column: TO VERIFY checklist ----
box(rx, 262, 260, 24, "TO VERIFY vs IMEC (fill in)", fill="#f5f5f5", font=11, bold=1)
box(rx, 288, 260, 200,
    "[ ] IMEC exact lid size / material?\n"
    "[ ] IMEC TIM1/TIM2 k & BLT?\n"
    "[ ] IMEC cooling BC (HTC? coolant T?)\n"
    "[ ] IMEC GPU power map / hotspots?\n"
    "[ ] IMEC HBM power per die?\n"
    "[ ] HBM 8-high vs 12-high?\n"
    "[ ] interposer / substrate dims?\n"
    "[ ] bottom BC (air 200 vs adiabatic)?\n"
    "[ ] 69.1 C baseline reproduced under WHICH BC?",
    fill=STATUS["assumed"], font=9, align="left")

# ---- right column: notes (user fills) ----
box(rx, 504, 260, 24, "NOTES / FINDINGS (date them)", fill="#f5f5f5", font=11, bold=1)
box(rx, 530, 260, 90, "(add what you find here)\n- \n- ", fill="#ffffff", font=10, align="left")

# ---- bottom-left: sources ----
box(40, 200, 300, 160,
    "SOURCES / REFS\n"
    "- IMEC IEDM 2025 (Chen et al., STCO)\n"
    "- GB100/B200: TechPowerUp, TechInsights\n"
    "- TIM/lid: patents, ECTC, HIR 2025\n"
    "- our model: hbm_gpu_2p5d.py / b200_2die_8hbm.py\n"
    "(add DOI/URL + access date per AI_GUIDE)",
    fill="#ffffff", font=9, align="left")

xml = ('<mxfile host="app.diagrams.net" modified="2026-11-18" agent="Claude">\n'
       '<diagram name="Setup verification" id="verif1">\n'
       '<mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" '
       'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
       'pageWidth="1000" pageHeight="750" math="0" shadow="0">\n<root>\n'
       '<mxCell id="0"/>\n<mxCell id="1" parent="0"/>\n'
       + "\n".join(cells) +
       '\n</root>\n</mxGraphModel>\n</diagram>\n</mxfile>\n')

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "B200_setup_verification.drawio")
open(out, "w", encoding="utf-8").write(xml)
print("wrote", out, "(%d cells)" % len(cells))
