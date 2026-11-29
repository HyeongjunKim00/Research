# -*- coding: utf-8 -*-
# make_structure_diagram.py
# -----------------------------------------------------------------------------
# Editable draw.io (Visio-importable) multi-page diagram of the 2.5D HBM-GPU-HBM
# package: (1) full side-view cross-section with REAL block shapes + a property
# table beside it, (2) HBM3 / HBM3E / HBM4 internal stack structures + per-gen
# spec tables, (3) thermal-property master table (IEDM 2025 inputs + measured).
#
# Evidence grade is COLOR-CODED; values with weak/absent references carry a
# "WARN" flag meaning "needs a better source". Sources are graded per AI_GUIDE.
# Primary data: Hyeongjun's survey md (2026-11-18) + IEDM 2025 (Chen et al.)
# + JEDEC JESD238/JESD270-4 excerpts + ECTC2023 / IBM / Amkor test vehicles
# + 2026-11-18 web search (HBM4 775um, TC-NCF vs MR-MUF, microbump pitch).
# Saved to the Desktop.  Hyeongjun, 2026-11-18.
# -----------------------------------------------------------------------------
import html, os

# evidence grade -> fill color
G = {
    "std":  "#d5e8d4",  # [표준] JEDEC / official spec
    "prod": "#dae8fc",  # [제품] vendor product / press / paper claim
    "meas": "#d0e0e3",  # [측정] test-vehicle measurement
    "paper":"#fff2cc",  # [논문입력] IEDM model input (not product-measured)
    "infer":"#f8cecc",  # [추론/범위] derived / range
    "warn": "#ffe6cc",  # weak/absent ref -> needs better source
    "hdr":  "#e8e8e8",
    "white":"#ffffff",
}
# material fills for the cross-section
M = {
    "coldplate":"#cfd8dc", "tim":"#f3b05a", "lid":"#f6c14b", "si":"#b7d3e8",
    "dram":"#a7c7e7", "base":"#7fa8d0", "gpu":"#c9a0dc", "active":"#e0b0ff",
    "bump":"#d9d9d9", "interposer":"#9cc3de", "sub":"#c7b299", "ncf":"#ffe0b3",
}

pages = []          # list of (name, cells[])
cells = []          # current page cells
_id = [100]
def nid():
    _id[0]+=1; return "n%d"%_id[0]
def new_page(name):
    global cells
    cells=[]; pages.append((name, cells)); return cells

def box(x,y,w,h,text="",fill="#ffffff",stroke="#36393d",font=10,bold=0,
        align="center",valign="middle",rot=0,dashed=0):
    i=nid(); t=html.escape(str(text)).replace("\n","&lt;br&gt;")
    st=("rounded=0;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;fontSize=%d;"
        "fontStyle=%d;align=%s;verticalAlign=%s;spacing=3;%s%s"
        %(fill,stroke,font,bold,align,valign,
          ("rotation=%d;"%rot if rot else ""),
          ("dashed=1;dashPattern=4 4;" if dashed else "")))
    cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="1">'
                 '<mxGeometry x="%d" y="%d" width="%d" height="%d" as="geometry"/></mxCell>'
                 %(i,t,st,x,y,w,h)); return i

def line(x1,y1,x2,y2,stroke="#888888",dashed=1,w=1):
    i=nid()
    st=("endArrow=none;html=1;strokeColor=%s;strokeWidth=%d;%s"
        %(stroke,w,("dashed=1;dashPattern=2 2;" if dashed else "")))
    cells.append('<mxCell id="%s" style="%s" edge="1" parent="1">'
                 '<mxGeometry relative="1" as="geometry">'
                 '<mxPoint x="%d" y="%d" as="sourcePoint"/>'
                 '<mxPoint x="%d" y="%d" as="targetPoint"/></mxGeometry></mxCell>'
                 %(i,st,x1,y1,x2,y2)); return i

def table(x,y,headers,rows,colw,rh=22,hdrh=24,hdr_fill=G["hdr"],font=9,title=None):
    """rows: list of rows; each cell is text or (text, fill). returns bottom y."""
    y0=y
    if title:
        box(x,y0,sum(colw),22,title,fill="#f5f5f5",font=10,bold=1); y0+=22
    cx=x
    for j,hname in enumerate(headers):
        box(cx,y0,colw[j],hdrh,hname,fill=hdr_fill,font=font,bold=1); cx+=colw[j]
    y0+=hdrh
    for row in rows:
        cx=x
        for j,cell in enumerate(row):
            if isinstance(cell,tuple): txt,fl=cell
            else: txt,fl=cell,G["white"]
            box(cx,y0,colw[j],rh,txt,fill=fl,font=font,
                align=("left" if j==0 else "center")); cx+=colw[j]
        y0+=rh
    return y0

# =============================================================================
# PAGE 1 — package side-view cross-section (HBM | GPU | HBM) + property table
# =============================================================================
new_page("1. Package cross-section")
box(30,14,1500,34,"2.5D HBM-GPU-HBM PACKAGE — SIDE-VIEW CROSS-SECTION  (bottom: substrate -> top: cold plate).  "
    "NOT TO SCALE (thickness in labels).  Color = evidence grade (see legend).",
    fill="#dae8fc",font=13,bold=1)

# ---- legend (top-left) ----
lx,ly=30,56
box(lx,ly,250,20,"EVIDENCE GRADE (fill color)",fill="#f5f5f5",font=9,bold=1)
leg=[("[표준] JEDEC/official spec","std"),("[제품] vendor/press/paper","prod"),
     ("[측정] test-vehicle measured","meas"),("[논문입력] IEDM model value","paper"),
     ("[추론/범위] derived","infer"),("WARN  weak/no ref -> need source","warn")]
for k,(txt,g) in enumerate(leg):
    box(lx,ly+20+k*19,250,19,txt,fill=G[g],font=8,align="left")

# ---- cross-section geometry ----
X0=320; W=820                 # full-width shared bands span X0..X0+W
cx_hbmL=(X0+40,  200)         # (x, width)
cx_gpu =(X0+330, 240)
cx_hbmR=(X0+640, 200)
def band(y,h,fill,text,g=None,font=9):
    f = G[g] if g else fill
    return box(X0,y,W,h,text,fill=f,font=font)

y=70
band(y,34,M["coldplate"],"COLD PLATE  (convection boundary: HTC, coolant T)  — [논문입력] IEDM: lid-top HTC 30000 W/m2K, 20 C"); y+=34
band(y,16,M["tim"],"TIM2 (lid <-> cold plate)   BLT 100 um, k 8  —  [논문입력]/our choice  WARN"); y+=16
band(y,34,M["lid"],"HEAT SPREADER / LID (Cu)   k 400, t 3 mm (sweep)  —  [논문입력] IEDM 400/400"); y+=34
band(y,16,M["tim"],"TIM1 (die <-> lid)   GPU 100 / HBM 300 um, k 8 (IEDM 9.71)  —  [논문입력]  WARN BLT/contact def"); y+=16

# ---- die row (three columns on the interposer) ----
die_top=y; die_h=168
# GPU column
gx,gw=cx_gpu
box(gx,die_top,gw,die_h,"",fill="#ffffff",stroke="#ffffff")  # spacer
gy=die_top
box(gx,gy,gw,86,"GPU compute die — Si carrier\n~731 um, k 140  [논문입력]",fill=M["gpu"],font=9); gy+=86
box(gx,gy,gw,30,"GPU active: BEOL_MXY/FEOL/BSPDN\n~3.3 um total, anis k  [논문입력]",fill=M["active"],font=8); gy+=30
box(gx,gy,gw,24,"uBump 40 um  (anis k 0.59 / 19.28)  [논문입력]",fill=M["bump"],font=8); gy+=24
box(gx,gy,gw,die_top+die_h-gy,"underfill / gap",fill=M["ncf"],font=8)
box(gx,die_top-0,gw,0,"")  # noop
box(gx+gw/2-30,die_top-16,60,14,"GPU",fill="#ffffff",stroke="#ffffff",font=9,bold=1)

def hbm_col(x,w,label):
    yy=die_top
    box(x,yy,w,16,"top DRAM die 169 um Si  [논문입력]",fill=M["dram"],font=7); yy+=16
    # core dies with NCF gaps (show 5 representative of 8-Hi)
    for k in range(5):
        box(x,yy,w,2,"",fill=M["ncf"],stroke=M["ncf"]); yy+=2
        box(x,yy,w,13,("DRAM core die 41 um Si + BEOL 3 um" if k==0 else ""),fill=M["dram"],font=7); yy+=13
    box(x,yy,w,2,"",fill=M["ncf"],stroke=M["ncf"]); yy+=2
    box(x,yy,w,12,"DRAM core dies  x(N-1)  ... 8/12/16-Hi",fill=M["dram"],font=7,dashed=1); yy+=12
    box(x,yy,w,2,"",fill=M["ncf"],stroke=M["ncf"]); yy+=2
    box(x,yy,w,20,"HBM base/logic die  50 um Si + BEOL 5 um  [논문입력]",fill=M["base"],font=7); yy+=20
    box(x,yy,w,18,"uBump 40 um  [논문입력]",fill=M["bump"],font=7); yy+=18
    box(x,yy,w,die_top+die_h-yy,"gap",fill=M["ncf"],stroke=M["ncf"],font=7)
    box(x+w/2-26,die_top-16,52,14,label,fill="#ffffff",stroke="#ffffff",font=9,bold=1)
    # NCF/bond callout
    box(x+w+2,die_top+22,118,30,"die-die bond / NCF-MUF\ngap ~15 um (ECTC proxy)\nk 0.7-1.3  [측정] WARN",
        fill=G["warn"],font=7,align="left")
hbm_col(*cx_hbmL,"HBM"); hbm_col(*cx_hbmR,"HBM")
y=die_top+die_h

# ---- shared lower bands ----
band(y,14,M["interposer"],"Si INTERPOSER 95 um (k 140) + interposer BEOL 5 um (k 1.2)  —  [논문입력] (TSV/RDL = RVE/effective)"); y+=14
band(y,22,M["bump"],"Cu PILLAR / C4 package bump  70 um, anis k 0.54 / 13.25  —  [논문입력]  (pkg-level ubump pitch ~96 um [제품])"); y+=22
band(y,46,M["sub"],"PACKAGE SUBSTRATE (organic laminate)  300 um, k 13/13  —  [논문입력] WARN (real build-up+core is multilayer, anis)"); y+=46
# bottom BC note
box(X0,y+4,W,20,"BOTTOM BC:  IEDM baseline = HTC 200 W/m2K air @20 C  [논문입력]   /   our B200 runs = ADIABATIC (deliberate)  WARN",
    fill=G["warn"],font=9);

# ---- property table beside the figure (GPU cooling column) ----
tx=X0+W+150
box(tx,56,560,20,"KEY LAYERS — thickness / k / grade  (IEDM 2025 model inputs unless noted)",fill="#f5f5f5",font=9,bold=1)
rows=[
 ["Cold plate (HTC)","boundary","30000*","-","(prod/our) WARN"],
 ["TIM2","100","8","8","our/paper WARN"],
 ["Lid (Cu)","3000","400","400",("[논문입력]",G["paper"])],
 ["TIM1","200","9.71","9.71",("[논문입력] WARN",G["warn"])],
 ["DRAM top-die Si","169","140","140",("[논문입력]",G["paper"])],
 ["DRAM core-die Si","41","140","140",("[논문입력]",G["paper"])],
 ["DRAM BEOL","3","0.85","0.85",("[논문입력]",G["paper"])],
 ["Hybrid-bond joint","2","4.8","4.8",("[논문입력] WARN",G["warn"])],
 ["HBM base-die Si","50","140","140",("[논문입력]",G["paper"])],
 ["HBM base BEOL","5","1.5","1.5",("[논문입력]",G["paper"])],
 ["uBump","40","0.59","19.28",("[논문입력]",G["paper"])],
 ["GPU Si carrier","731.2","140","140",("[논문입력]",G["paper"])],
 ["GPU BSPDN","1.715","83","71",("[논문입력]",G["paper"])],
 ["GPU BEOL_MXY","1.4","1.5","1.5",("[논문입력]",G["paper"])],
 ["GPU FEOL","0.15","7.9","7.9",("[논문입력]",G["paper"])],
 ["Interposer BEOL","5","1.2","1.2",("[논문입력]",G["paper"])],
 ["Si interposer","95","140","140",("[논문입력]",G["paper"])],
 ["Cu pillar bump","70","0.54","13.25",("[논문입력]",G["paper"])],
 ["Laminate","300","13","13",("[논문입력] WARN",G["warn"])],
]
table(tx,76,["layer / equiv-layer","t (um)","k_in","k_cross","grade / flag"],
      rows,[180,70,70,80,160],rh=20,font=8)
box(tx,76+24+len(rows)*20+8,560,34,
    "* IEDM boundary: lid-top HTC 30000, substrate-bottom HTC 200, ambient 20 C, other faces adiabatic.\n"
    "WARN = value used but reference weak/absent or definition (BLT, contact R, reference plane) unconfirmed -> needs better source.",
    fill="#fffde7",font=8,align="left")

# =============================================================================
# PAGE 2 — HBM3 / HBM3E / HBM4 internal structure
# =============================================================================
new_page("2. HBM3 / 3E / 4 structures")
box(30,14,1500,34,"HBM3 / HBM3E / HBM4 — INTERNAL STACK STRUCTURE (side view) + per-generation spec.  NOT TO SCALE.",
    fill="#dae8fc",font=13,bold=1)

def draw_stack(x,label,ndie,envelope,height,bonding,gapfill,bump,basedie,grade_env="std"):
    top=90; w=190; dh=9; gap=2; baseh=20; ubh=14
    # title
    box(x,top-26,w,22,label,fill="#f5f5f5",font=12,bold=1)
    y=top
    # top die (thicker)
    box(x,y,w,14,"top DRAM die",fill=M["dram"],font=7); y+=14
    for k in range(ndie-1):
        box(x,y,w,gap,"",fill=M["ncf"],stroke=M["ncf"]); y+=gap
        box(x,y,w,dh,("DRAM core die" if k==0 else ""),fill=M["dram"],font=6); y+=dh
    box(x,y,w,gap,"",fill=M["ncf"],stroke=M["ncf"]); y+=gap
    box(x,y,w,baseh,"base / logic die",fill=M["base"],font=7); y+=baseh
    box(x,y,w,ubh,"uBump -> interposer",fill=M["bump"],font=7); y+=ubh
    # side brace for height
    box(x+w+6,top,16,y-top,"%s\n(%d-Hi)"%(height,ndie),fill="#eeeeee",font=7,rot=0)
    # spec table under stack
    rows=[
      ["stack (memory die)","%d-Hi"%ndie,grade_env],
      ["envelope (mm)",envelope,grade_env],
      ["pkg height (nom)",height,grade_env],
      ["die-die bond",bonding,"prod"],
      ["gap-fill / k",gapfill,"meas"],
      ["bump pitch",bump,"prod"],
      ["base die",basedie,"prod"],
    ]
    ty=y+14
    for r in rows:
        txt="%s:  %s"%(r[0],r[1])
        box(x,ty,w+22,19,txt,fill=G[r[2]],font=7,align="left"); ty+=19
    return ty

y3=draw_stack(70,"HBM3",8,"10.975 x 10.975","720 um","MR-MUF (SK) / TC-NCF (Samsung)",
    "MUF k ~0.7-1.1 WARN","~30-25 um","buffer/logic die")
draw_stack(400,"HBM3E",12,"~11 x 11","720->775 um","adv. MR-MUF / TC-NCF",
    "MUF k ~1.1-1.3 WARN","~25-40 um","logic base die")
draw_stack(730,"HBM4",16,"10.975 x 12.775 (24Gb)\n/ 14.175 (32Gb)","775 um","microbump MR-MUF (HB deferred)",
    "k WARN; HB pitch <18um future","~<25 um (halved)","4nm/12nm logic base die (2048-bit IO)")

# right-side notes
nx=1060
box(nx,64,460,20,"GENERATION NOTES (graded)",fill="#f5f5f5",font=10,bold=1)
notes=[
 "[표준] JEDEC relaxed HBM4 pkg height to 775 um for BOTH 12/16-Hi -> 16-Hi keeps microbumps (not hybrid bond). (TrendForce/AllAboutCircuits 2025)",
 "[표준] HBM4 = 2048-bit IO; 24/32 Gb die; 4/8/12/16-Hi; 16-Hi x 32Gb = 64 GB/stack. (JESD270-4)",
 "[제품] SK hynix 16-Hi HBM4 pkg ~12.4 x 11 mm, bump pitch ~halved to fit taller stack. (Hot Chips 2026)",
 "[제품] Bonding trade-off: TC-NCF = low thermal R but warpage-sensitive; MR-MUF = warpage-robust but higher thermal R. Ranking depends on stack/thickness/pitch. (ServeTheHome/SemiEng)",
 "[제품] Samsung HBM4: 12 DRAM die, 1c DRAM, 4nm FinFET logic base die. (ISSCC 2026 press kit)",
 "[측정] die-die gap 15 um & 720 um height = SK ECTC2023 8-Hi HBM3 PROXY test vehicle; MR-MUF Tj 14C < TC-NCF (same IDD4/2.0Gbps/1.26V). Do NOT transfer to other products.  WARN",
 "[추론] Per-die absolute thickness not public: use equal-thickness + range, verify total height closure. WARN",
 "[보도] 2026-03 single CN source: JEDEC may raise limit to 900 um for 16-20 layer. UNCONFIRMED.  WARN",
]
ny=86
for t in notes:
    h=18+14*(len(t)//64)
    box(nx,ny,460,h,t,fill=(G["warn"] if "WARN" in t else "#ffffff"),font=8,align="left"); ny+=h+4

# legend on page 2
box(70,y3+20,900,20,"Color = evidence grade: [표준]green / [제품]blue / [측정]teal / [추론]red / WARN(orange)=needs better source. "
    "Blocks are schematic (NOT to scale); die counts drawn = memory-die count, base die extra.",
    fill="#f5f5f5",font=8,align="left")

# =============================================================================
# PAGE 3 — thermal-property master table (+ measured references)
# =============================================================================
new_page("3. Property master table")
box(30,14,1500,34,"THERMAL-PROPERTY MASTER TABLE — IEDM 2025 model inputs + public measured references.  "
    "k in W/m-K, t in um.  WARN = needs better source.",fill="#dae8fc",font=12,bold=1)

box(30,58,1180,20,"A) IEDM 2025 (Chen et al.) equivalent-layer model inputs  [논문입력] — paper model values, NOT independent product measurements",
    fill="#f5f5f5",font=10,bold=1)
rowsA=[
 ["Lid (Cu)","3000","400","400","Cu-class equiv lid; alloy/measured unconfirmed"],
 ["TIM1 (die-lid)","200","9.71","9.71","BLT/contact/void definition to confirm  WARN"],
 ["DRAM top-die Si","169","140","140","Si equiv layer"],
 ["DRAM core-die Si","41","140","140","repeated memory-die Si substrate"],
 ["DRAM die BEOL","3","0.85","0.85","composite interconnect equiv"],
 ["Hybrid-bond joint","2","4.8","4.8","specific bond assumption; not general  WARN"],
 ["HBM base-die Si","50","140","140","Si equiv layer"],
 ["HBM base-die BEOL","5","1.5","1.5","effective layer"],
 ["uBump","40","0.59","19.28","anisotropic equiv (solder+metal+underfill)"],
 ["GPU Si carrier","731.235","140","140","split depends on paper definition"],
 ["BSPDN bonding","0.5","1.4","1.4","equiv layer"],
 ["BEOL_MXY","1.4","1.5","1.5","metal/dielectric equiv"],
 ["GPU FEOL","0.15","7.9","7.9","device layer equiv"],
 ["BSPDN","1.715","83","71","anisotropic equiv"],
 ["Interposer BEOL","5","1.2","1.2","effective layer"],
 ["Si interposer","95","140","140","Si equiv layer"],
 ["Cu pillar bump","70","0.54","13.25","anisotropic equiv"],
 ["Laminate","300","13","13","substrate equiv; not generic PCB  WARN"],
]
rowsA=[[c[0],c[1],c[2],c[3],((c[4],G["warn"]) if "WARN" in c[4] else c[4])] for c in rowsA]
endA=table(30,80,["layer / equiv-layer","t (um)","k_in","k_cross","note / caveat"],
      rowsA,[200,80,70,80,520],rh=19,font=8)

box(30,endA+16,1180,20,"B) Public MEASURED references (test-vehicle; method/sensitivity only — do NOT use as product values)  [측정]/[추론]",
    fill="#f5f5f5",font=10,bold=1)
rowsB=[
 ["BEOL interconnect k","~1-2 (28-3nm)","IEDM2025 Huang: layer-resolved TDTR/SSTR","plausibility ref; not HBM die k tensor"],
 ["Microbump+underfill","dia~25, pitch 50/71/100; h~16.1; R'' 8.0/15.5/19.0 C-mm2/W","IBM 4-chip TV (Colgan SEMI-THERM2012)","do NOT convert R'' to bulk k directly"],
 ["HBM3 bonding Tj","MR-MUF 14C < TC-NCF (same bias)","SK hynix ECTC2023 8-Hi HBM3 proxy","temp compare, not MUF k alone  WARN"],
 ["MUF process","filler 77%, max filler 3 um","ECTC2023 coupon","product blend k not disclosed"],
 ["Hybrid bond","relative bond R","Oprins ITHERM2020 Cu/dielectric TV","W2W/D2W TV only"],
 ["TIM joint","BLT 21.4 um, ThetaJC.A 19.46 C-mm2/W","Amkor lidded FCBGA TTV","cold-plate/TTV specific; not HBM-lid generic"],
 ["Silicon","140 (model)","IEDM input","T/orientation/thickness-dependent in reality"],
 ["Copper","~400 bulk","reference","thin-film/microbump/interface differ from bulk"],
]
rowsB=[[c[0],c[1],c[2],((c[3],G["warn"]) if "WARN" in c[3] else c[3])] for c in rowsB]
endB=table(30,endA+40,["material / structure","public value","source (what it directly says)","application limit"],
      rowsB,[170,300,340,370],rh=28,font=8)

box(30,endB+16,1180,80,
    "KEY PRINCIPLE (AI_GUIDE): keep the IEDM REPRODUCER model separate from a PRODUCT-specific model. Paper equiv-k != product measured k; "
    "module TDP/TBP (H100 700W, MI300X 750W) != GPU-die heat. For unknown inputs set an upper/lower range as a SENSITIVITY case rather than one invented value. "
    "1D check: R''=t/kz; TIM1 2.06e-5, lid 7.5e-6, lidHTC 3.33e-5 m2K/W (spreading/area/contact NOT included). "
    "Verify k-tensor/R'' on coupon/RVE first, then package vs TTV/stack temperature.",
    fill="#fffde7",font=9,align="left")

# =============================================================================
# emit multi-page .drawio to the Desktop
# =============================================================================
diagrams=[]
for name,cl in pages:
    diagrams.append(
       '<diagram name="%s" id="%s">\n'
       '<mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" '
       'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="1100" '
       'math="0" shadow="0">\n<root>\n<mxCell id="0"/>\n<mxCell id="1" parent="0"/>\n'
       %(html.escape(name),nid()) + "\n".join(cl) + '\n</root>\n</mxGraphModel>\n</diagram>')
xml='<mxfile host="app.diagrams.net" modified="2026-11-18" agent="Claude" pages="%d">\n'%len(pages)+"\n".join(diagrams)+"\n</mxfile>\n"

desktop=os.path.join(os.path.expanduser("~"),"Desktop")
if not os.path.isdir(desktop): desktop=os.path.dirname(os.path.abspath(__file__))
out=os.path.join(desktop,"HBM_GPU_2p5D_structure.drawio")
open(out,"w",encoding="utf-8").write(xml)
# also keep a copy next to the generator
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"HBM_GPU_2p5D_structure.drawio"),
     "w",encoding="utf-8").write(xml)
print("wrote",out,"(%d pages, %d cells total)"%(len(pages),sum(len(c) for _,c in pages)))
