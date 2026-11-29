# B200 2.5D HBM-GPU Icepak 모델 스펙 (단일 소스)

> **이 문서는 모델 상수의 1:1 기록이다. 값을 바꾸면 반드시 이 문서도 같이 갱신한다.**
> 권위 소스: `b200_2die_8hbm.py` (이 폴더). 아래 모든 값은 짐작이 아니라 그 스크립트에서 추출했고,
> 괄호 안 `(L##)`는 스크립트 줄번호다. 전수 좌표가 필요하면 `python b200_2die_8hbm.py`를 돌려
> `hbm_gpu_2p5d_geometry.csv`(모든 Block의 x/y/z/두께/재질/전력)와 텍스트 리포트를 재생성한다.

- **대상:** Chen et al., IEDM 2025 2.5D baseline(Fig.2)을 B200급(2 GPU die + 8 HBM, 75×75 패키지)으로 확장. Ansys Icepak(AEDT 2026 R1), **전도 전용(conduction-only)**.
- **마지막 검증:** 2026-11-25 (스크립트 L1~L859 대조).
- **근거 등급:** `[T]` Fig.2c 표 · `[L]` Fig.2a 배치 · `[S]` 본문/우리 지시 · `[제품]` 로드맵 스펙 · `[추론]` 도출값.

---

## 0. 좌표계 · 스위치
- 원점 (0,0,0) = laminate 왼쪽아래 모서리, **z 위쪽**. 패키지 중심 (cx,cy)=(37.5, 37.5) (L282).
- 스위치 (L55~65): `SYMMETRY="none"`(전체 모듈), `GROUP_SOURCES=False`(발열 물체마다 Block), `COOL_TOP=True`, `LIDLESS=False`, **`COOL_BOTTOM=False`**, `AUTO_MESH=True`.

## 1. 평면 치수 (mm) — L71~82
| 요소 | W×H (mm) | 중심 배치 (x 범위, y 범위) | 근거 |
|---|---|---|---|
| Laminate(substrate) | **75.0 × 75.0** | 0..75, 0..75 | [L] GB100 FCBGA |
| Interposer(CoWoS) | **53.0 × 57.0** | 11.0..64.0, 9.0..66.0 | [L] |
| GPU die ×2 | **25.0 × 32.0** (각) | GPU1 12.35..37.35 / GPU2 37.65..62.65, y 21.5..53.5 | [L] ~800mm² |
| GPU die-die gap | 0.3 | (NVLink 브리지 자리) | [L] |
| HBM base/DRAM footprint | **10.975 × 10.975** | 각 GPU die의 25mm 면(위·아래)에 2개씩 = 8개 | [L] HBM3e |
| GPU–HBM gap | 0.5 | | [L] |
| TIM1 footprint | = Interposer 53×57 | | [S] |
| Heat spreader(lid) | **LID_SIDE × LID_SIDE** (기본 75, **면적 sweep knob** L80) | 중심 정사각, 면적=LID_SIDE² | [S 2026-11-23] |

- **HBM 배치(L313~327):** GPU die 1개당 4개(위 2 + 아래 2), die 2개 → 8개. 한 면의 두 스택은 GPU 폭 중앙에 맞물려 배치(각 10.975, 합 21.95 < GPU 25). `N_DRAM=12`(12단, L79).
- GPU 발열맵 블록 크기/간격은 §4.

## 2. 층 스택업 (z 아래→위) · 두께 · 재질 — L84~105, build() L285~388
좌표계 z=0은 laminate 바닥. 두께 단위 mm.

**기판/인터포저 (공통, L287~291):**
Laminate `T_LAM=0.300` → CuPillar `T_CUPILLAR=0.070` → Interposer Si `T_INT=0.095` → Int_BEOL `T_INT_BEOL=0.005`. (인터포저 top z ≈ 0.470)

**GPU 스택 (인터포저 top 위, L302~308), 합 = 975 µm:**
uBump `T_UBUMP=0.040` → BSPDN `T_BSPDN=0.001715`(발열 배경) → FEOL `T_FEOL=0.00015` → BEOL_MXY `T_BEOL_MXY=0.0014`(발열 핫스팟) → BSPDN_Bond `T_BSPDN_BOND=0.0005` → **Si Carrier `T_CARRIER=0.931235`** [추론].
- 합 = 0.040+0.001715+0.00015+0.0014+0.0005+0.931235 = **0.975 mm**.

**HBM 스택 (인터포저 top 위, L330~347), 합 = 775 µm:**
uBump `T_UBUMP=0.040` → Base_BEOL `T_BASE_BEOL=0.005` → Base Si `T_BASE_SI=0.050` → DRAM 12단.
- DRAM 1단(아래 11개) = MUF uBump `T_DRAM_UBUMP=0.013` + DRAM_BEOL `T_DRAM_BEOL=0.003` + Si `T_DRAM_SI=0.035` = 0.051.
- top die(12번째) = 0.013 + 0.003 + **`T_DRAM_TOP=0.103`**[추론] = 0.119.
- 합 = 0.095 + 11×0.051 + 0.119 = **0.775 mm**.

**TIM1 / Lid / 냉각 (L370~388):**
- **TIM1은 영역별 2종(k=8):** HBM zone `T_TIM=0.300`(300µm), GPU zone `T_TIM_GPU=0.100`(100µm). (§3 참조)
- Lid(HeatSpreader) `T_LID=3.000`, 재질 Cu(k=400). lid 바닥은 평평(z=HBM_top+0.3).
- **TIM2 없음:** `T_TIM2=0.000` (L89) — DLC HTC를 **lid 윗면에 직접** 적용.
- `T_GPU_PED=0.200`은 개념값(=T_TIM−T_TIM_GPU)일 뿐, 별도 solid 아님.

## 3. GPU가 HBM보다 200 µm 높은 이유 (상단 열경로 핵심) — L97, L350~377
- GPU die top(975µm) − HBM top(775µm) = **200 µm, GPU가 더 높다.** 이 200µm는 `T_CARRIER`로 맞춤(GPU top = HBM 775 + 200 = 975, 고정층 43.765µm 제외).
- **그 틈을 무엇이 채우나:** lid 바닥은 평평(z = HBM_top + 0.300). GPU는 0.2mm 더 솟아 있어 **GPU 위 TIM1은 0.1mm, HBM 위 TIM1은 0.3mm.** 즉 200µm 높이차는 **TIM1 두께 차(300 vs 100µm)로 흡수**된다. 검증식: `z_gpu_top − z_hbm_top == T_TIM − T_TIM_GPU`를 build()가 assert(L351).
- **설계 의도:** 더 뜨거운 GPU 위 TIM을 얇게(100µm) → GPU-lid 열저항↓. (열저항 분해에서 GPU TIM1 ΔT 6.4°C vs HBM TIM1 8.6°C로 반영됨.)

## 4. 발열맵 (W) — L127~176, sources() L424~467
**총 전력 1068 W** = GPU 2×414 + HBM 8×30. (preflight L562가 검증)

**GPU (die당 414 W) — `GPU_BG_FRAC=0.5` (L165):**
- 배경 50% = **207 W**를 BSPDN 층 전체에 균일.
- 핫스팟 50% = **207 W**를 BEOL_MXY 층 블록들이 밀도×면적 가중으로 분배:
  - die당 2행(`GPU_ROWS_Y=(0.275,0.725)`) × 5블록 `[GPC,GPC,NV-HBI,GPC,GPC]` = **10 compute 핫스팟**. 밀도비 `GPU_BLOB_DENS=(1,1,1.25,1,1)`. 크기: GPC `3.0×7.7`, NV-HBI `4.0×7.7` (L170~172).
  - + 좌·우 edge **HBM-PHY 스트립 2개** `1.5×17.0`, 전력비 = 작은 핫스팟의 0.5 (`GPU_PHY_W=0.5`, L174~176).
- **⚠ IEDM 재현과 다른 점:** (1) 배경비율 **50%** (IEDM 검증의 39% 브라켓 아님). (2) **NVLink 제거** (L158~163: 4-HBM 패키지는 GPU-GPU 연결이 막혀 NVLink 근거 약함 → 제거, 몫은 정규화로 흡수). 발열 공간분포는 [추론](논문 비공개).

**HBM (스택당 30 W) — L133~143:**
- base(logic) die 6 W = PHY 4 + TSV 2 (base BEOL 층, Son et al. EDAPS2023 배치). `PHY_RECT`/`TSV_RECT`(L142~143), `PHY_FACE="gpu"`(각 스택 PHY가 GPU 쪽, L151).
- DRAM 12단 × 2.0 W (각 Si 층 균일) = 24 W.
- 합 6+24 = 30 W. (die당 고정 기준, 방향 a. 논문 40W/stack을 ×4/3 확대한 값이 기준.)

## 5. 경계조건 — L178~181, byhand_table() L775~787
| 면 | 조건 | 값 |
|---|---|---|
| **Lid 윗면** | Wall, HTC(DLC 콜드플레이트) | **H_TOP=15000 W/m²K**, T_ext=**45 °C** (면적 sweep은 15000 고정, HTC sweep은 이 값을 변경) |
| **Laminate 아랫면** | **단열(adiabatic)** | `COOL_BOTTOM=False` → **바닥 Wall 생성 안 함** |
| 그 외 모든 외부면 | 단열 | domain 경계에 Wall 없음 |
| 주변 온도 | T_AMB | 45 °C (2026-11-19, 이전 20) |

- **⚠ 바닥 BC 주의:** `H_BOTTOM=200.0`은 상수로 정의돼 있으나 **solve에는 적용되지 않는다**(byhand_table이 `COOL_BOTTOM` True일 때만 바닥 Wall 추가, 현재 False). `resistance_profile.csv`의 `Q_bot_W`(예 39.67W)는 post 스크립트가 `H_BOTTOM×A×ΔT`로 계산한 **진단값**이지 실제 바닥 열유속이 아니다 — 해석/저항망에서 바닥은 **단열로 취급**할 것.

## 6. 열전도율 k (W/m·K) — L107~125 (k_inplane, k_crossplane)
Lid 400 · **TIM/TIM2 8** · Si 140(DRAM/base/GPU carrier/interposer) · DRAM_BEOL 0.85 · Base_BEOL 1.5 · uBump (0.59, 19.28) · BSPDN_Bond 1.4 · BEOL_MXY 1.5 · FEOL 7.9 · BSPDN (83, 71) · Int_BEOL 1.2 · CuPillar (0.54, 13.25) · Laminate 13 · Mold 1.0 · MUF(die-die C2C) 1.1.

## 7. 메시 — L183~189
전역 max `(0.25,0.25,0.25)`mm, die 영역 `MESH_DIE_MAX=(0.5,0.5,0.02)`mm, 최소 gap z 0.1µm(FEOL 0.15µm 보존). 수렴 근거는 Research_Log(Phase1).

## 8. 파라메트릭 sweep knob (텍스트 패치로 변경)
러너 `run_b200_*.ps1`가 정규식으로 패치하는 상수:
- `H_TOP=` (냉각 세기), `T_LID=` (lid 두께), `LID_SIDE=` (스프레더 면적).
- 그 외(전력·치수·발열맵·바닥BC)는 패치 안 함 → 바꾸려면 **이 스크립트 상수 + 이 문서**를 함께 수정.

## 9. 집계 결과 (리포 `../Runs/`)
- `area_HxSIDE.csv` — 면적 5 × HTC 6 = 30셀 (SIDE 60/75/90/105/120 × H 1000~50000, t=3mm).
- `grid_HxLID.csv` — 두께 × HTC 격자.
- `resistance_raw_grid.csv` — 42셀 층별 면적평균 온도(열저항 추출용).

---
### 변경 이력
- 2026-11-25: 최초 작성. 스크립트 L1~859 1:1 대조. 바닥 BC 모호성 해소(solve=단열, CSV Q_bot은 진단값).
