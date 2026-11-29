# -*- coding: utf-8 -*-
# make_structure_vsdx.py
# -----------------------------------------------------------------------------
# Same 3-page HBM-GPU-HBM structure/verification diagram as make_structure_diagram.py,
# but emitted as a NATIVE Microsoft Visio file (.vsdx, opens directly in Visio).
# A .vsdx is an OPC (zip) package of Visio XML parts; shapes are plain rectangles
# with inline geometry, fill, line and text (no masters/stylesheets needed).
# Saved to the Desktop.  Hyeongjun, 2026-11-18.
# -----------------------------------------------------------------------------
import os, zipfile, xml.sax.saxutils as sx

# ---- evidence-grade + material colors (same as draw.io version) ----
G = {"std":"#D5E8D4","prod":"#DAE8FC","meas":"#D0E0E3","paper":"#FFF2CC",
     "infer":"#F8CECC","warn":"#FFE6CC","hdr":"#E8E8E8","white":"#FFFFFF"}
# [2026-11-19] 블록 색 = 시뮬 모델 b200_2die_8hbm.py 의 COLORS(재질별 RGB)와 동일.
#   Si(k140)는 DRAM/베이스/GPU캐리어/인터포저 공통 -> 같은 파랑(실제 Icepak과 동일).
M = {"coldplate":"#CFD8DC",   # 콜드플레이트 = 대류 경계(재질 아님) -> 중립 회색
     "tim":"#FAD7A0",         # TIM1   (250,215,160)
     "tim2":"#F5C382",        # TIM2   (245,195,130)
     "lid":"#AADCAA",         # Lid(Cu)(170,220,170)
     "si":"#78AADC","dram":"#78AADC","base":"#78AADC","gpu":"#78AADC",
     "interposer":"#78AADC",  # Si     (120,170,220)
     "active":"#E6788C",      # BEOL_MXY 대표(복합층)(230,120,140)
     "bump":"#5AA08C",        # uBump  (90,160,140)
     "sub":"#BED28C",         # Laminate(190,210,140)
     "ncf":"#D7D7C8",         # Mold/언더필(215,215,200)
     "muf":"#FFCD96"}         # MUF die-die C2C(255,205,150)

MULT=1.5   # [2026-11-19] 도형/글자 1.5배 확대(가시성). SCALE/PAGE/font 모두 x MULT.

pages=[]; boxes=[]
def new_page(name):
    global boxes; boxes=[]; pages.append((name,boxes)); return boxes
def box(x,y,w,h,text="",fill="#FFFFFF",stroke="#36393D",font=10,bold=0,
        align="center",valign="middle",rot=0,dashed=0):
    boxes.append(dict(x=x,y=y,w=w,h=h,text=str(text),fill=fill,stroke=stroke,
                      font=font*MULT,bold=bold,align=align,valign=valign))

# ---- 참고문헌(전체 URL): 표의 [R#] 태그가 아래 목록을 가리킴 ----
REFS=[
 ("R1","Chen et al., IEDM 2025 - 2.5D HBM-GPU 등가층 열모델. DOI 10.1109/IEDM50572.2025.11353711  |  https://doi.org/10.1109/IEDM50572.2025.11353711"),
 ("R2","Huang et al., IEDM 2025 - 층분해 TDTR/SSTR 배선 k. DOI 10.1109/IEDM50572.2025.11353753  |  https://ieeexplore.ieee.org/abstract/document/11353753"),
 ("R3","JEDEC JESD238B.01 (HBM3) 2025  |  https://img.antpedia.com/standard/files/pdfs_ora/20250603/JEDEC%20JESD238B.01-2025.pdf"),
 ("R4","JEDEC JESD270-4 (HBM4) 2025  |  https://img.antpedia.com/standard/files/pdfs_ora/20250520/JEDEC%20JESD270-4-2025.pdf"),
 ("R5","SK hynix - 12-layer HBM3 개발 (2023)  |  https://news.skhynix.com/en/sk-hynix-develops-industrys-first-12-layer-hbm3/"),
 ("R6","SK hynix - 12-layer HBM3E 양산 (2024)  |  https://news.skhynix.com/en/sk-hynix-begins-volume-production-of-the-world-first-12-layer-hbm3e/"),
 ("R7","SK hynix, ECTC 2023 - 8-Hi HBM3 MR-MUF vs TC-NCF Tj. DOI 10.1109/ECTC51909.2023.00133"),
 ("R8","Colgan et al., IBM - microbump 열저항, SEMI-THERM 2012  |  https://research.ibm.com/publications/measurement-of-microbump-thermal-resistance-in-3d-chip-stacks"),
 ("R9","Synopsys/Huwin - HBM4 치수 공개자료  |  https://www.huwin.co.kr/doc/2_synopsys_trend_huwin_public.pdf"),
 ("R10","HIR 2023 Ch.20 Thermal (IEEE EPS)  |  https://eps.ieee.org/wp-content/uploads/2025/11/ch20_thermal.pdf"),
 ("R11","Oprins et al., ITHERM 2020 - Cu/dielectric 하이브리드본드 TV (상대 접합 R)"),
 ("R12","Amkor - lidded FCBGA TTV (TIM joint ThetaJC)  |  https://amkor.com/packaging/laminate/"),
]
def ref_box(x,y,w,tags=None,title="참고문헌 / References (전체 URL - 바로 확인용)"):
    sel=[r for r in REFS if (tags is None or r[0] in tags)]
    box(x,y,w,20,title,fill="#F5F5F5",font=9,bold=1); yy=y+20
    for tag,txt in sel:
        box(x,yy,w,17,"[%s] %s"%(tag,txt),fill="#FFFFFF",font=7,align="left"); yy+=17
    return yy
def table(x,y,headers,rows,colw,rh=22,hdrh=24,hdr_fill=G["hdr"],font=9,title=None):
    y0=y
    if title: box(x,y0,sum(colw),22,title,fill="#F5F5F5",font=10,bold=1); y0+=22
    cx=x
    for j,hname in enumerate(headers):
        box(cx,y0,colw[j],hdrh,hname,fill=hdr_fill,font=font,bold=1); cx+=colw[j]
    y0+=hdrh
    for row in rows:
        cx=x
        for j,cell in enumerate(row):
            if isinstance(cell,tuple): txt,fl=cell
            else: txt,fl=cell,G["white"]
            box(cx,y0,colw[j],rh,txt,fill=fl,font=font,align=("left" if j==0 else "center")); cx+=colw[j]
        y0+=rh
    return y0

# =========================== PAGE 1 ==========================================
new_page("1. 패키지 단면도")
box(30,14,1500,34,"2.5D HBM-GPU-HBM 패키지 - 측면 단면도 (아래: 기판 -> 위: 콜드플레이트). "
    "축척 아님 (두께는 라벨 표기). 블록 색 = 실제 물성(재질) 색, Icepak 모델과 동일 (좌측 범례).",fill="#DAE8FC",font=13,bold=1)
lx,ly=30,56
box(lx,ly,250,20,"재질 색 (Icepak 모델과 동일)",fill="#F5F5F5",font=9,bold=1)
MATLEG=[("리드 Cu (k400)","#AADCAA"),("TIM1 폴리머 (k8)","#FAD7A0"),("TIM2 (DLC제거, k8)","#F5C382"),
 ("Si: DRAM/베이스/캐리어/인터포저 (k140)","#78AADC"),("DRAM BEOL (k0.85)","#C8BEDC"),("Base BEOL (k1.5)","#BEB4D2"),
 ("uBump (k0.59/19.28)","#5AA08C"),("BSPDN 본드 (k1.4)","#8CBE78"),("BEOL_MXY (k1.5)","#E6788C"),
 ("FEOL (k7.9)","#FA6E6E"),("BSPDN (k83/71)","#FAAAAA"),("Int BEOL (k1.2)","#C8C8E6"),
 ("Cu 필러 (k0.54/13.25)","#469682"),("라미네이트 (k13)","#BED28C"),("몰드/언더필 (k1.0)","#D7D7C8"),
 ("MUF C2C die-die (k1.1)","#FFCD96")]
for k,(txt,c) in enumerate(MATLEG):
    box(lx,ly+20+k*15,250,15,txt,fill=c,font=7,align="left")
box(lx,ly+20+len(MATLEG)*15,250,26,"콜드플레이트 = 대류 경계(재질 아님, 회색).\n표/노트 셀 색은 근거등급/주의(별도).",fill="#FFFDE7",font=7,align="left")

X0=320; W=820
def band(y,h,fill,text,font=9): box(X0,y,W,h,text,fill=fill,font=font)
y=70
band(y,34,M["coldplate"],"콜드플레이트 (대류 경계: HTC, 냉각수 온도) - [R1] IEDM 리드상단 HTC 30000 W/m2K, 20 C  (우리 DLC: h=H_TOP, 45 C)"); y+=34
band(y,16,M["tim2"],"TIM2 (리드<->콜드플레이트)  우리 DLC 모델=제거(0 um)  /  IEDM: BLT 100 um, k 8 [R1]  주의"); y+=16
band(y,34,M["lid"],"히트 스프레더 / 리드 (Cu, k 400)  우리 DLC=75x75, t=sweep(기본 3 mm)  /  IEDM: 65x65, 3 mm [R1]"); y+=34
band(y,16,M["tim"],"TIM1 (다이<->리드)  GPU 100 / HBM 300 um, k 8 (IEDM 9.71) - [R1]  주의 BLT/접촉 정의"); y+=16

die_top=y; die_h=168
# GPU column
gx,gw=X0+330,240
gy=die_top
box(gx+gw/2-30,die_top-16,60,14,"GPU",fill="#FFFFFF",stroke="#FFFFFF",font=9,bold=1)
box(gx,gy,gw,86,"GPU 연산 다이 - Si 캐리어\n~931 um, k 140  [R1]",fill=M["gpu"],font=9); gy+=86
box(gx,gy,gw,30,"GPU 활성층: BEOL_MXY/FEOL/BSPDN ~3.3 um, 이방성 k  [R1]",fill=M["active"],font=8); gy+=30
box(gx,gy,gw,24,"uBump 40 um (이방성 k 0.59 / 19.28)  [R1]",fill=M["bump"],font=8); gy+=24
box(gx,gy,gw,die_top+die_h-gy,"언더필 / 갭",fill=M["ncf"],font=8)
def hbm_col(x,w,label,annot=False):
    yy=die_top
    box(x+w/2-26,die_top-16,52,14,label,fill="#FFFFFF",stroke="#FFFFFF",font=9,bold=1)
    box(x,yy,w,16,"최상단 DRAM 103 um",fill=M["dram"],font=7); yy+=16
    for k in range(5):
        box(x,yy,w,2,"",fill=M["muf"],stroke=M["muf"]); yy+=2
        box(x,yy,w,13,("DRAM 코어 35 um +BEOL3" if k==0 else ""),fill=M["dram"],font=7); yy+=13
    box(x,yy,w,2,"",fill=M["muf"],stroke=M["muf"]); yy+=2
    box(x,yy,w,12,"DRAM 코어 x11 ... 12단",fill=M["dram"],font=7); yy+=12
    box(x,yy,w,2,"",fill=M["muf"],stroke=M["muf"]); yy+=2
    box(x,yy,w,20,"HBM 베이스 50 um +BEOL5",fill=M["base"],font=7); yy+=20
    box(x,yy,w,18,"uBump 40 um",fill=M["bump"],font=7); yy+=18
    box(x,yy,w,die_top+die_h-yy,"몰드/언더필 (k1.0)",fill=M["ncf"],stroke=M["ncf"],font=7)
    if annot:
        box(x+w+4,die_top+30,150,46,"다이간 접합 (C2C)\nMUF 13 um, k 1.1 [R5/R7]\nIEDM: 하이브리드본드 2um",fill=G["warn"],font=7,align="left")
hbm_col(X0+40,200,"HBM"); hbm_col(X0+640,200,"HBM",annot=True)
y=die_top+die_h
band(y,14,M["interposer"],"Si 인터포저 95 um (k 140) + 인터포저 BEOL 5 um (k 1.2) - [R1] (TSV/RDL = RVE/유효값)"); y+=14
band(y,22,M["bump"],"Cu 필러 / C4 패키지 범프 70 um, 이방성 k 0.54 / 13.25 - [R1] (패키지 ubump 피치 ~96 um [R9])"); y+=22
band(y,46,M["sub"],"패키지 기판 (유기 라미네이트) 300 um, k 13/13 - [R1] 주의 (실제 빌드업+코어 다층, 이방성)"); y+=46
box(X0,y+4,W,20,"하단 경계조건: IEDM 기준 = HTC 200 W/m2K 공기 @20 C [R1]  /  우리 B200 해석 = 단열 (의도적)  주의",fill=G["warn"],font=9)

tx=X0+W+150
box(tx,56,560,20,"핵심 층 - 두께 / k / 등급 (우리 12단 DLC 모델 입력; IEDM 원값은 비고 병기)",fill="#F5F5F5",font=9,bold=1)
rows=[["콜드플레이트 (HTC)","boundary","H_TOP","-",("[R1] DLC 45C 주의",G["warn"])],
 ["TIM2","제거(0)","-","-",("DLC=제거 /IEDM100 [R1]",G["warn"])],["리드 (Cu)","sweep","400","400",("DLC 75x75 /IEDM 65x65 [R1]",G["paper"])],
 ["TIM1","200","8","8",("k8(우리)/IEDM9.71 [R1] 주의",G["warn"])],["DRAM 최상단다이 Si","103","140","140",("[R1/R5] IEDM:169",G["paper"])],
 ["DRAM 코어다이 Si","35","140","140",("[R1/R5] IEDM:41",G["paper"])],["DRAM BEOL","3","0.85","0.85",("[R1]",G["paper"])],
 ["C2C 접합(MUF,die-die)","13","1.1","1.1",("[R5/R7] IEDM:HB 2/4.8",G["warn"])],["HBM 베이스다이 Si","50","140","140",("[R1]",G["paper"])],
 ["HBM 베이스 BEOL","5","1.5","1.5",("[R1]",G["paper"])],["uBump","40","0.59","19.28",("[R1]",G["paper"])],
 ["GPU Si 캐리어","931.2","140","140",("[R1] IEDM:731",G["paper"])],["GPU BSPDN","1.715","83","71",("[R1]",G["paper"])],
 ["GPU BEOL_MXY","1.4","1.5","1.5",("[R1]",G["paper"])],["GPU FEOL","0.15","7.9","7.9",("[R1]",G["paper"])],
 ["인터포저 BEOL","5","1.2","1.2",("[R1]",G["paper"])],["Si 인터포저","95","140","140",("[R1]",G["paper"])],
 ["Cu 필러 범프","70","0.54","13.25",("[R1]",G["paper"])],["라미네이트","300","13","13",("[R1] 주의",G["warn"])]]
table(tx,76,["층 / 등가층","t (um)","k_in","k_cross","등급 / 비고"],rows,[180,70,70,80,160],rh=20,font=8)
box(tx,76+24+len(rows)*20+8,560,46,"* 우리 12단 DLC: DRAM 코어 35 um / C2C MUF 13 um (k 1.1) / 베이스 50 um / top 103 um / 12단 775 um 스택, TIM2 제거, Cu 리드 75x75(두께 sweep), GPU Si 캐리어 931 um.\n"
    "* IEDM 원값(괄호/비고)은 Chen 2025 재현 입력. 주의 = 근거 약함 또는 BLT/접촉 R/기준면 정의 미확인 -> 더 나은 출처 필요.",fill="#FFFDE7",font=8,align="left")
ref_box(30,560,1800,tags={"R1","R5","R7","R9"})

# =========================== PAGE 2 ==========================================
new_page("2. HBM3/3E/4 구조")
box(30,14,1500,34,"HBM3 / HBM3E / HBM4 - 내부 스택 구조 (측면도) + 세대별 사양. 축척 아님.",fill="#DAE8FC",font=13,bold=1)
box(30,49,1000,15,"★ 우리 DLC 모델 = 12단: 코어 35 um / C2C MUF 13 um (k 1.1) / 베이스 50 um / top 103 um / 스택 775 um (SK Stage4 [R5/R7]). 아래 세대표는 대조 참고.",fill=G["std"],font=8,bold=1)
def draw_stack(x,label,ndie,envelope,height,bonding,gapfill,bump,basedie,grade_env="std"):
    top=90; w=190; dh=9; gap=2; baseh=20; ubh=14
    box(x,top-26,w,22,label,fill="#F5F5F5",font=12,bold=1)
    y=top
    box(x,y,w,14,"최상단 DRAM 다이",fill=M["dram"],font=7); y+=14
    for k in range(ndie-1):
        box(x,y,w,gap,"",fill=M["muf"],stroke=M["muf"]); y+=gap
        box(x,y,w,dh,("DRAM 코어 다이" if k==0 else ""),fill=M["dram"],font=6); y+=dh
    box(x,y,w,gap,"",fill=M["muf"],stroke=M["muf"]); y+=gap
    box(x,y,w,baseh,"베이스 / 로직 다이",fill=M["base"],font=7); y+=baseh
    box(x,y,w,ubh,"uBump -> 인터포저",fill=M["bump"],font=7); y+=ubh
    box(x+w+6,top,16,y-top,"%s (%d단)"%(height,ndie),fill="#EEEEEE",font=7)
    ty=y+14
    for r in [["스택 (메모리 다이)","%d단"%ndie,grade_env],["외형 (mm)",envelope,grade_env],
      ["패키지 높이 (공칭)",height,grade_env],["다이간 접합",bonding,"prod"],["갭필 / k",gapfill,"meas"],
      ["범프 피치",bump,"prod"],["베이스 다이",basedie,"prod"]]:
        box(x,ty,w+22,19,"%s:  %s"%(r[0],r[1]),fill=G[r[2]],font=7,align="left"); ty+=19
    return ty
y3=draw_stack(70,"HBM3",8,"10.975 x 10.975","720 um","MR-MUF (SK) / TC-NCF (삼성)","MUF k ~0.7-1.1 주의","~30-25 um","버퍼/로직 다이")
draw_stack(400,"HBM3E",12,"~11 x 11","720->775 um","개선형 MR-MUF / TC-NCF","MUF k ~1.1-1.3 주의","~25-40 um","로직 베이스 다이")
draw_stack(730,"HBM4",16,"10.975 x 12.775(24Gb)/14.175(32Gb)","775 um","마이크로범프 MR-MUF (하이브리드본드 보류)","k 주의; HB 피치 <18um 향후","~<25 um (절반)","4nm/12nm 로직 베이스 (2048-bit IO)")
nx=1060
box(nx,64,460,20,"세대 노트 (등급 표시)",fill="#F5F5F5",font=10,bold=1)
notes=["[std] JEDEC가 HBM4 패키지 높이를 12/16단 모두 775 um로 완화 -> 16단도 마이크로범프 유지(하이브리드본드 아님). (TrendForce/AllAboutCircuits 2025)",
 "[std] HBM4 = 2048-bit IO; 24/32 Gb 다이; 4/8/12/16단; 16단 x 32Gb = 64 GB/스택. (JESD270-4)",
 "[prod] SK하이닉스 16단 HBM4 패키지 ~12.4 x 11 mm, 더 높은 스택 수용 위해 범프 피치 ~절반. (Hot Chips 2026)",
 "[prod] 접합: TC-NCF = 열저항 낮으나 휨에 민감; MR-MUF = 휨에 강하나 열저항 높음. 우열은 스택/두께/피치에 의존. (ServeTheHome/SemiEng)",
 "[prod] 삼성 HBM4: DRAM 12다이, 1c DRAM, 4nm FinFET 로직 베이스 다이. (ISSCC 2026 보도자료)",
 "[meas] 다이간 갭 15 um & 높이 720 um = SK ECTC2023 8단 HBM3 대리값; MR-MUF Tj 14C < TC-NCF. 다른 제품에 전용 금지.  주의",
 "[infer] 다이별 절대 두께 비공개: 등두께 + 범위 사용, 높이 정합 확인.  주의",
 "[press] 2026-03 중국발 단일 출처: JEDEC가 16-20층 한계를 900 um로 상향 가능성. 미확인.  주의"]
ny=86
for t in notes:
    h=18+16*(len(t)//34)
    box(nx,ny,460,h,t,fill=(G["warn"] if "주의" in t else "#FFFFFF"),font=8,align="left"); ny+=h+4
box(70,y3+20,900,20,"색=등급: [std]초록 [prod]파랑 [meas]청록 [infer]빨강 주의(주황)=더 나은 출처 필요. "
    "블록 개략도(축척 아님); 그린 다이 수 = 메모리 다이 수, 베이스 다이 별도.",fill="#F5F5F5",font=8,align="left")
ref_box(70,y3+48,1480,tags={"R3","R4","R5","R6","R7","R9"})

# =========================== PAGE 3 ==========================================
new_page("3. 물성 마스터 표")
box(30,14,1500,34,"열물성 마스터 표 - IEDM 2025 모델 입력 + 공개 실측 참고. k 단위 W/m-K, t 단위 um. 주의=더 나은 출처 필요.",fill="#DAE8FC",font=12,bold=1)
box(30,58,1180,20,"A) 우리 12단 DLC 모델 입력 (IEDM 2025 Chen 등가층 기반; 12단 변경점 병기) [R1]",fill="#F5F5F5",font=10,bold=1)
rowsA=[["리드 (Cu)","sweep","400","400","우리 DLC=Cu k400, 75x75, 두께 sweep(기본3mm); IEDM: 65x65 [R1]"],
 ["TIM1 (다이-리드)","200","8","8","k=8(우리 폴리머); IEDM 9.71; BLT/접촉/보이드 정의 주의 [R1]"],["DRAM 최상단다이 Si","103","140","140","top die (775 스택 정합); IEDM:169 [R1/R5]"],
 ["DRAM 코어다이 Si","35","140","140","12단 코어 (SK Stage4); IEDM:41 [R1/R5]"],["DRAM 다이 BEOL","3","0.85","0.85","복합 배선 등가 [R1]"],
 ["C2C 접합 (MUF, die-die)","13","1.1","1.1","12단 die-die MUF; IEDM: 하이브리드본드 2um k4.8  주의 [R5/R7]"],["HBM 베이스다이 Si","50","140","140","Si 등가층 [R1]"],
 ["HBM 베이스다이 BEOL","5","1.5","1.5","유효층 [R1]"],["uBump","40","0.59","19.28","이방성 등가 (솔더+금속+언더필) [R1]"],
 ["GPU Si 캐리어","931.235","140","140","931 um (12단 975 top 정합); IEDM:731 [R1]"],["BSPDN 본딩","0.5","1.4","1.4","등가층 [R1]"],
 ["BEOL_MXY","1.4","1.5","1.5","금속/유전체 등가 [R1]"],["GPU FEOL","0.15","7.9","7.9","소자층 등가 [R1]"],
 ["BSPDN","1.715","83","71","이방성 등가 [R1]"],["인터포저 BEOL","5","1.2","1.2","유효층 [R1]"],
 ["Si 인터포저","95","140","140","Si 등가층 [R1]"],["Cu 필러 범프","70","0.54","13.25","이방성 등가 [R1]"],
 ["라미네이트","300","13","13","기판 등가; 일반 PCB 아님  주의 [R1]"]]
rowsA=[[c[0],c[1],c[2],c[3],((c[4],G["warn"]) if "주의" in c[4] else c[4])] for c in rowsA]
endA=table(30,80,["층 / 등가층","t (um)","k_in","k_cross","비고 (12단 / IEDM 원값) / 참고"],rowsA,[200,80,70,80,520],rh=19,font=8)
box(30,endA+16,1180,20,"B) 공개 실측 참고 (시험구조; 방법/민감도용 - 제품값으로 사용 금지) [meas]/[infer]",fill="#F5F5F5",font=10,bold=1)
rowsB=[["BEOL 배선 k","~1-2 (28-3nm)","IEDM2025 Huang: 층분해 TDTR/SSTR [R2]","타당성 참고; HBM 다이 k 텐서 아님"],
 ["마이크로범프+언더필","직경~25, 피치 50/71/100; h~16.1; R'' 8.0/15.5/19.0","IBM 4-chip TV (Colgan SEMI-THERM2012) [R8]","R''를 벌크 k로 직접 환산 금지"],
 ["HBM3 접합 Tj","MR-MUF 14C < TC-NCF (동일 조건)","SK하이닉스 ECTC2023 8단 HBM3 대리값 [R7]","온도 비교일 뿐 MUF k 단독 아님  주의"],
 ["MUF 공정","필러 77%, 최대 필러 3 um","ECTC2023 쿠폰 [R7]","제품 혼합 k 비공개"],
 ["하이브리드 본드","상대 접합 R","Oprins ITHERM2020 Cu/dielectric TV [R11]","W2W/D2W 시험구조 전용"],
 ["TIM 접합","BLT 21.4 um, ThetaJC.A 19.46 C-mm2/W","Amkor lidded FCBGA TTV [R12]","콜드플레이트/TTV 특정; HBM-리드 일반화 아님"],
 ["실리콘","140 (모델)","IEDM 입력 [R1]","실제론 온도/배향/두께 의존"],
 ["구리","~400 벌크","참고 [R1]","박막/마이크로범프/계면은 벌크와 다름"]]
rowsB=[[c[0],c[1],c[2],((c[3],G["warn"]) if "주의" in c[3] else c[3])] for c in rowsB]
endB=table(30,endA+40,["재료 / 구조","공개값","출처 (직접 언급 내용) / 참고","적용 한계"],rowsB,[170,300,340,370],rh=28,font=8)
kp=box(30,endB+16,1180,80,"핵심 원칙 (AI_GUIDE): IEDM 재현 모델과 제품 특정 모델을 분리한다. 논문 등가 k != 제품 실측 k; "
    "모듈 TDP/TBP (H100 700W, MI300X 750W) != GPU 다이 발열. 미상 입력은 하나의 임의값이 아니라 상/하한 범위를 민감도 케이스로 둔다. "
    "1D 점검: R''=t/kz; TIM1 2.06e-5, 리드 7.5e-6, 리드HTC 3.33e-5 m2K/W (확산/면적/접촉 미포함). "
    "k텐서/R''는 쿠폰/RVE에서 먼저 검증 후, 패키지 대 TTV/스택 온도 비교.",fill="#FFFDE7",font=9,align="left")
ref_box(30,endB+104,1180)

# =========================== PAGE 4 ==========================================
new_page("4. 8-Hi vs 12-Hi 비교")
box(30,14,1500,34,"8-Hi vs 12-Hi HBM 스택 비교 - 동일 공정(코어 35um / C2C MUF 13um k1.1 / 베이스 50um +BEOL5), DRAM 다이 수만 차이. "
    "축척 아님. 블록 색 = 실제 물성(재질), 페이지1 범례 참조.",fill="#DAE8FC",font=12,bold=1)

def draw_hbm_stack(x, label, ndram, stack_um, carrier_um, power_w):
    w=240; top=86
    box(x, top-26, w, 22, "%s" % label, fill="#F5F5F5", font=12, bold=1)
    y=top
    box(x,y,w,16,"최상단 DRAM 다이 35 um +BEOL3",fill=M["dram"],font=7); y+=16
    for k in range(ndram-1):
        box(x,y,w,5,"",fill=M["muf"],stroke=M["muf"]); y+=5                 # C2C MUF 13 um 본드
        box(x,y,w,16,("DRAM 코어 35 um +BEOL3" if k==0 else ""),fill=M["dram"],font=7); y+=16
    box(x,y,w,5,"",fill=M["muf"],stroke=M["muf"]); y+=5                     # base<->DRAM C2C
    box(x,y,w,24,"베이스/로직 다이 50 um +BEOL5",fill=M["base"],font=7); y+=24
    box(x,y,w,16,"uBump 40 um -> 인터포저",fill=M["bump"],font=7); y+=16
    box(x+w+4, top, 22, y-top, "%d단" % ndram, fill="#EEEEEE", font=9)
    # 아래 요약
    box(x, y+6, w+26, 54, "DRAM 다이 %d개\n스택 ~%d um\nHBM 전력 %d W/스택\nGPU Si 캐리어 ~%d um" % (ndram, stack_um, power_w, carrier_um),
        fill="#FFFDE7", font=8, align="left")
    return y

draw_hbm_stack(70,  "8-Hi (DRAM 8개)",  8,  571, 727, 22)
draw_hbm_stack(400, "12-Hi (DRAM 12개)", 12, 775, 931, 30)

# 차이 비교 표
box(760,60,760,20,"8-Hi vs 12-Hi 차이 (동일 공정 가정; 12-Hi=모델 확정, 8-Hi=다이수만 변경)",fill="#F5F5F5",font=10,bold=1)
cmp_rows=[["DRAM 다이 수","8","12 (현재 모델)"],
 ["코어 다이 Si","35 um","35 um (동일)"],
 ["DRAM BEOL","3 um, k0.85","동일"],
 ["C2C 접합 (MUF)","13 um, k1.1","동일"],
 ["베이스 다이","50 um Si +BEOL5","동일"],
 ["top die","35 um (무패딩)",("103 um (975 top 정합, 모델)",G["warn"])],
 ["스택 높이(근사)",("~571 um [추론]",G["warn"]),"775 um (모델 확정)"],
 ["HBM 전력/스택","22 W (6+8x2)","30 W (6+12x2)"],
 ["GPU Si 캐리어",("~727 um [추론]",G["warn"]),"931 um (모델)"],
 ["변경 방법","N_DRAM=8 (+캐리어 재정합)","N_DRAM=12 (현재)"]]
endC=table(760,80,["항목","8-Hi","12-Hi"],cmp_rows,[230,250,280],rh=22,font=9)
box(760,endC+12,760,58,"※ 8-Hi는 현재 sim config가 아니라 '동일 공정, 다이수만 8개' 가정 도면. 스택 높이/GPU 캐리어는 "
    "12-Hi 모델에서 코어 4개(각 코어35+BEOL3+C2C13=51 um) 제거로 유도한 [추론]값. 실제 8-Hi를 돌리려면 "
    "N_DRAM=8 로 바꾸고 T_CARRIER(GPU 캐리어)를 재정합해야 함. die-die 주황선=MUF, 그 외 색=페이지1 재질 범례.",fill="#FFFDE7",font=8,align="left")

# =========================== VSDX emit ========================================
SCALE=0.01*MULT; PAGE_W_IN=28.0; PAGE_H_IN=16.5   # 1.5x 확대 + 우측 표/참고문헌 수용
NS='http://schemas.microsoft.com/office/visio/2012/main'
def esc(s): return sx.escape(s)
def shape_xml(sid, b):
    pinx=(b["x"]+b["w"]/2.0)*SCALE
    piny=PAGE_H_IN-(b["y"]+b["h"]/2.0)*SCALE
    w=b["w"]*SCALE; h=b["h"]*SCALE
    size=b["font"]/72.0
    style=1 if b["bold"] else 0
    halign={"left":0,"center":1,"right":2}[b["align"]]
    valign={"top":0,"middle":1,"bottom":2}[b["valign"]]
    txt=esc(b["text"])
    return ('<Shape ID="%d" Type="Shape">'
        '<Cell N="PinX" V="%.4f"/><Cell N="PinY" V="%.4f"/>'
        '<Cell N="Width" V="%.4f"/><Cell N="Height" V="%.4f"/>'
        '<Cell N="LocPinX" V="%.4f" F="Width*0.5"/><Cell N="LocPinY" V="%.4f" F="Height*0.5"/>'
        '<Cell N="FillForegnd" V="%s"/><Cell N="FillPattern" V="1"/>'
        '<Cell N="LineColor" V="%s"/><Cell N="LineWeight" V="0.0035"/><Cell N="LinePattern" V="1"/>'
        '<Cell N="VerticalAlign" V="%d"/>'
        '<Section N="Character"><Row IX="0"><Cell N="Size" V="%.4f"/><Cell N="Color" V="#000000"/><Cell N="Style" V="%d"/></Row></Section>'
        '<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="%d"/></Row></Section>'
        '<Section N="Geometry" IX="0"><Cell N="NoFill" V="0"/><Cell N="NoLine" V="0"/>'
        '<Row T="RelMoveTo" IX="1"><Cell N="X" V="0"/><Cell N="Y" V="0"/></Row>'
        '<Row T="RelLineTo" IX="2"><Cell N="X" V="1"/><Cell N="Y" V="0"/></Row>'
        '<Row T="RelLineTo" IX="3"><Cell N="X" V="1"/><Cell N="Y" V="1"/></Row>'
        '<Row T="RelLineTo" IX="4"><Cell N="X" V="0"/><Cell N="Y" V="1"/></Row>'
        '<Row T="RelLineTo" IX="5"><Cell N="X" V="0"/><Cell N="Y" V="0"/></Row></Section>'
        '<Text>%s</Text></Shape>'
        %(sid,pinx,piny,w,h,w,h,b["fill"],b["stroke"],valign,size,style,halign,txt))
def page_xml(bxs):
    shp="".join(shape_xml(i+1,b) for i,b in enumerate(bxs))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<PageContents xmlns="%s" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
        '<Shapes>%s</Shapes></PageContents>'%(NS,shp))

parts={}
parts['[Content_Types].xml']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
 '<Default Extension="xml" ContentType="application/xml"/>'
 '<Override PartName="/visio/document.xml" ContentType="application/vnd.ms-visio.drawing.main+xml"/>'
 '<Override PartName="/visio/pages/pages.xml" ContentType="application/vnd.ms-visio.pages+xml"/>'
 +"".join('<Override PartName="/visio/pages/page%d.xml" ContentType="application/vnd.ms-visio.page+xml"/>'%(i+1) for i in range(len(pages)))
 +'<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
 '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
 '</Types>')
parts['_rels/.rels']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
 '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/document" Target="visio/document.xml"/>'
 '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/core-properties" Target="docProps/core.xml"/>'
 '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
 '</Relationships>')
parts['docProps/core.xml']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
 'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>HBM-GPU 2.5D structure</dc:title><dc:creator>Hyeongjun</dc:creator></cp:coreProperties>')
parts['docProps/app.xml']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Visio</Application></Properties>')
parts['visio/document.xml']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<VisioDocument xmlns="%s" xml:space="preserve"><DocumentSettings TopPage="0"/></VisioDocument>'%NS)
parts['visio/_rels/document.xml.rels']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
 '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/pages.xml"/></Relationships>')
# pages.xml
pg=[]
for idx,(name,bxs) in enumerate(pages):
    pg.append('<Page ID="%d" NameU="%s" Name="%s" ViewScale="-1" ViewCenterX="8" ViewCenterY="5.5">'
        '<PageSheet><Cell N="PageWidth" V="%.1f"/><Cell N="PageHeight" V="%.1f"/>'
        '<Cell N="DrawingScale" V="1"/><Cell N="PageScale" V="1"/></PageSheet>'
        '<Rel r:id="rId%d"/></Page>'%(idx,esc(name),esc(name),PAGE_W_IN,PAGE_H_IN,idx+1))
parts['visio/pages/pages.xml']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<Pages xmlns="%s" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">%s</Pages>'%(NS,"".join(pg)))
parts['visio/pages/_rels/pages.xml.rels']=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
 +"".join('<Relationship Id="rId%d" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page%d.xml"/>'%(i+1,i+1) for i in range(len(pages)))
 +'</Relationships>')
for idx,(name,bxs) in enumerate(pages):
    parts['visio/pages/page%d.xml'%(idx+1)]=page_xml(bxs)

desktop=os.path.join(os.path.expanduser("~"),"Desktop")
if not os.path.isdir(desktop): desktop=os.path.dirname(os.path.abspath(__file__))

# Dump the shape model to JSON so a Visio-COM builder can create a native file.
import json
HERE=os.path.dirname(os.path.abspath(__file__))
jpath=os.path.join(HERE,"structure_shapes.json")
json.dump({"scale":SCALE,"page_w_in":PAGE_W_IN,"page_h_in":PAGE_H_IN,
           "pages":[{"name":n,"boxes":b} for n,b in pages]},
          open(jpath,"w",encoding="utf-8"),ensure_ascii=False)
print("wrote",jpath,"(%d pages, %d shapes)"%(len(pages),sum(len(b) for _,b in pages)))
