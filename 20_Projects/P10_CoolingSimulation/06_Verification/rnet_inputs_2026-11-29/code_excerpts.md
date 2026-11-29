# 코드 발췌 (줄번호 포함) — `b200_2die_8hbm.py`

요청 3 대응. 모든 줄번호는 `../../01_Simulation/Icepak/B200_Model/b200_2die_8hbm.py` 기준(2026-11-29).

## A. TIM1 (GPU 100µm / HBM 300µm), Lid, TIM2(TIM_ColdPlate) — build() L370-388
```python
L370  # ---- zone TIM (GPU 0.1 / HBM 0.3) + heat spreader + cold-plate TIM ----
L373  z_lidbot = r9(z_die_top + T_TIM)                          # lid 바닥 = HBM_top + 0.3mm (평평)
L374  for nm_s, xb, yb in stacks:                               # HBM-zone TIM: 스택당 0.3mm 블록 1개
L375      B("TIM_%s" % nm_s, xb, yb, z_die_top, BASE_W, BASE_H, T_TIM, "TIM", grp="hs")
L376  for di, xg in enumerate(gpu_xs, start=1):                 # GPU-zone TIM: die당 0.1mm
L377      B("TIM_GPU%d" % di, xg, yg, z_gpu_top, GPU_W, GPU_H, T_TIM_GPU, "TIM", grp="hs")
L378  if LIDLESS:
L379      z_top = z_lidbot
L380  else:
L381      B("HeatSpreader", cx-LID_W/2, cy-LID_H/2, z_lidbot, LID_W, LID_H, T_LID, "Lid", grp="hs")
L382      z_lidtop = r9(z_lidbot + T_LID)
L383      if T_TIM2 > 0:
L384          B("TIM_ColdPlate", cx-LID_W/2, cy-LID_H/2, z_lidtop, LID_W, LID_H, T_TIM2, "TIM2", grp="hs")
L385          z_top = r9(z_lidtop + T_TIM2)
L386      else:
L387          z_top = z_lidtop     # [2026-11-19] TIM2 removed -> DLC HTC on lid top
```
- **TIM1**: HBM zone = 각 HBM 스택 footprint(10.975²)에 `T_TIM=0.300`(L86); GPU zone = 각 GPU die(25×32)에 `T_TIM_GPU=0.100`(L87). 두 TIM 모두 재질 `im_TIM`(k8). lid 바닥은 평평(z_lidbot) → GPU(0.2mm 높음) 위엔 0.1mm, HBM 위엔 0.3mm.
- **TIM2(TIM_ColdPlate)**: `T_TIM2>0`일 때만 생성. **footprint = lid 면적**(`LID_W×LID_H`, centered), **z = lid top(z_lidtop) .. +T_TIM2**. 재질 `im_TIM2`. 확인값(dry-run, T_TIM2=0.040): `TIM_ColdPlate,0,0,4.545,75,75,0.04,im_TIM2` → footprint 75×75, z 4.545..4.585.
- 실측 좌표(geometry_TIM2on.csv): `HeatSpreader … 1.545,75,75,3`; `TIM_GPU1 … 1.445,25,32,0.1`; `TIM_HBM1 … 1.245,10.975,10.975,0.3`.

## B. 냉각 Wall / HTC 적용 면 — byhand_table() L775-787 (+ 스위치 L57-59, L177-181)
```python
L777  if COOL_TOP:
L778      rows.append(("Thermal > Cool_Lid", "Heat Transfer Coeff", "%g" % H_TOP, "w_per_m2kel"))
L779      rows.append(("Thermal > Cool_Lid", "External Temperature", "%g" % T_AMB, "cel"))
L780  if COOL_BOTTOM:
L781      rows.append(("Thermal > Cool_Bottom", "Heat Transfer Coeff", "%g" % H_BOTTOM, ...))
```
- 냉각 Wall은 **모델 최상면 1개**(`COOL_TOP=True`). 최상면 z_top은 build()가 정함:
  - TIM2 **off**: z_top = lid top → **HTC가 lid 윗면에 직접**(면적 = LID_W×LID_H = 75×75).
  - TIM2 **on**: z_top = TIM_ColdPlate 윗면 → **HTC가 TIM2(ColdPlate) 윗면**(면적 동일 75×75, z 한 층 위).
- 값: `H_TOP=15000`(L177/179), `T_ext=T_AMB=45`(현재)·20(옛 T*um). 바닥: `COOL_BOTTOM=False`(L59) → **바닥 Wall 안 만듦 = 단열**. `H_BOTTOM=200`은 미적용(진단 전용).
- 그 외 모든 외부면: Wall 없음 = 단열(domain 경계).

## C. sources() — 발열을 체적에 균일, 블록 좌표·전력식 — L424-467
- **발열은 "실제 두께가 있는 층을 평면에서 쪼갠 Block"의 체적에 균일 부여**(면열원/시트 아님; L27, split_hosts L470-510). geometry CSV의 `power_W`가 그 Block 총 W.
```python
L434  for nm_s, xb, yb in L["stacks"]:                    # HBM base die: PHY / TSV
L436      for nm, rect, pw in (("PHY", PHY_RECT, P_PHY), ("TSV", TSV_RECT, P_TSV)):
L437          rx0, ry0, rx1, ry1 = orient(rect, face)     # face = GPU 마주보는 방향
L438          S("%s_%s"%(nm_s,nm), xb+rx0*BASE_W, yb+ry0*BASE_H, (rx1-rx0)*BASE_W, (ry1-ry0)*BASE_H, pw, "%s_BaseBEOL"%nm_s, "src_base")
L443  p_hot = P_GPU * (1.0 - GPU_BG_FRAC)                  # 핫스팟 몫 = 414*0.5 = 207W
L449  for r, yf in enumerate(GPU_ROWS_Y):                 # 2행
L451      for kk, dens in enumerate(GPU_BLOB_DENS):       # 5블록 [1,1,1.25,1,1]
L452          off = (kk-(nb-1)/2.0)*GPU_BLOB_PITCH        # 중심간격 4mm
L453          w,h = GPU_BLOB_BIG if kk==(nb-1)//2 else GPU_BLOB_SMALL   # 중앙 4x7.7(NV-HBI), 그외 3x7.7(GPC)
L456          blobs.append((..., dens*w*h))               # 가중치 = 밀도 x 면적
L460  for nm,x,y,w,h,wt in blobs:
L461      S(nm, x,y,w,h, p_hot*wt/wsum, host, "src_gpu")  # 전력 = p_hot * wt / Σwt
L463  S("GPU%d_hotspot_PHY_L", xg+GPU_EDGE_GAP, yp, pw_x, pw_y, p_hot*w_phy/wsum, ...)  # 좌 edge
L465  S("GPU%d_hotspot_PHY_R", xg+GPU_W-GPU_EDGE_GAP-pw_x, yp, pw_x, pw_y, ...)          # 우 edge
```
- **GPU 배경** 50% = `P_GPU*GPU_BG_FRAC` = 207W를 BSPDN 층 전체(25×32)에 균일(build L303).
- **GPU 핫스팟** 207W: 10 compute(2행×5) + 2 edge-PHY 스트립. 전력 = `p_hot·wt/Σwt`, wt=밀도×면적. (실측 전력: GPC 16.784W, NV-HBI 27.973W, edge-PHY 8.392W — geometry_TIM2off.csv.)
- **HBM base**: PHY 4W + TSV 2W, `PHY_RECT=(0.270,0.161,0.403,0.839)`·`TSV_RECT=(0.414,0.025,0.589,0.975)`(base 한 변=1 정규화, L142-143) → `orient(rect,face)`로 GPU 쪽 회전. **DRAM**: 각 Si 층에 2.0W 균일(build L344).
- 좌표 실측은 open_questions.md.

## D. 보이드/빈 공간 처리 (전도 경로 유무) — mold L356-368
```python
L356  # ---- mold (interposer minus dies, up to HBM top) ----
L364  for (za, zb, holes) in ((z_int_top, z_base_top, gpu_holes+base_holes),
L365                          (z_base_top, z_die_top, gpu_holes+dram_holes)):
L366      for rx0,ry0,rx1,ry1 in complement(outer, holes):     # outer = interposer 53x57
L368          B("Mold_%02d", ..., "Mold", grp="mold")
```
- **인터포저 내부(53×57)**: die/스택 **사이·GPU–HBM 간극·die-die 미접면**은 **Mold(k=1.0)로 채움** — `complement(인터포저, die구멍)`으로 생성, z는 인터포저 top~HBM top(z_die_top)까지. 즉 이 영역엔 전도 경로 있음(몰드).
- **인터포저 바깥(53×57 밖, laminate 75×75 안, lid 아래)**: **채우는 블록 없음**. 그 위로 lid(75×75)가 오버행하지만, laminate top↔lid bottom 사이 그 바깥 영역엔 solid 없음 = **전도 경로 없음(공기/보이드)**. lid로 가는 열은 **die 위 TIM1 블록(HBM/GPU zone)으로만**.
- **z_die_top ~ lid bottom(0.3mm 층)**: TIM 블록(HBM 스택/GPU die 위)만 존재. 몰드 위~lid 사이(die가 없는 곳)는 보이드. → 저항망에서 lid–die 결합은 TIM footprint로 한정.
- 확인: pre-flight(L548-555)가 "mold가 인터포저 체적을 정확히 채움"을 검사(보이드 경고). dry-run 리포트에 overlap/gap 0 확인.
