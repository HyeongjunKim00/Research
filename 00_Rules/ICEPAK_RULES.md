# Icepak 시뮬레이션 룰 (경계조건·메시·물성·Solve)

우리 열시뮬(Ansys Icepak, AEDT)에서 **경계조건·메시·물성·solve 설정**을 할 때
참고하는 기준. 출처는 Ansys Icepak Tutorials 2024 R2(공식) + 우리 모델 코드.
근거 등급 [A: Icepak 2024R2 Tutorials, 챕터 명시] / [우리모델: hbm_gpu_2p5d.py].

## 0. 우리 모델의 성격 (중요 — 대부분 튜토리얼과 다른 점)
- **정상상태(steady-state) · 전도 지배** 칩패키지. 외부면에 **HTC 벽(wall)** 을 걸어
  냉각을 표현하고(상단 콜드플레이트 h, 하단 라미네이트 h 또는 단열), **공기 유동
  도메인을 풀지 않는다**. [우리모델]
- 따라서 튜토리얼의 유동/난류/Reynolds·Peclet·fan·opening 설정은 **우리에겐 대부분
  불필요**. flow를 끄고 **에너지(전도) 방정식만** 풀면 빠르고 충분하다.
- 과도(transient)·자연대류 공기 도메인을 실제로 넣는 경우에만 유동 설정을 켠다.

---

## 1. 메시 가이드  [A: Ch2, Ch5, Ch8, Ch19]
- **Mesh type = Mesher-HD** 를 기본으로. (Ch8/Ch18/Ch11 모두 HD 전제)
- **임계 발열면 첫 셀 < 1 mm** (first-cut 기준). 얇은 다이/BEOL 층은 그보다 훨씬 작게.
  우리 모델은 `MESH_GAP` z=0.1 um 로 FEOL(0.15 um)·BEOL 박막을 살린다. [우리모델]
- **얇은 층엔 최소 2셀**: 두께방향으로 2셀 이상 들어가게 Max size/ gap 조정
  (우리: `MESH_DIE_MAX` z=0.02 로 28 um Si 에 2셀).
- **Max element size**: 전역은 크게, 다이/핫스팟 영역은 **per-object(Local 탭 Object
  params)** 로 국부 세분. 우리 `MESH_MAX=(0.25,0.25,0.25)` mm 전역 + die 영역 별도.
- **비정합 어셈블리(Non-conformal assembly)로 mesh bleeding 차단**: 핫한 블록 묶음을
  assembly 로 만들어 "Mesh separately" + slack 지정 → 메시 수 대폭 감소(튜토 700k→170k).
  - slack 권장 1~3 mm, **slack 영역 안에 2-3셀** 들어가게. 접하는 외벽쪽 slack=0.
  - 중첩(nested/recursive) 어셈블리로 더 줄일 수 있음.
- **Minimum gap(separation tolerance)**: 기본은 "모든 변경 허용". 얇은 발열 다이는
  **표면적이 온도예측의 임계변수**라 뭉개면 안 됨 → 경고 시 "Change value and mesh"로
  권장치 수용(= 다이를 살림). 메시 수 급할 땐 최소치수의 50%까지 gap 허용 가능하나
  발열 다이엔 쓰지 말 것.
- **Mesh priority = Model manager 트리 순서**: 아래쪽 노드일수록 우선순위 높음.
  블록이 교차하면 우선순위가 결과를 좌우 → 교차 블록 순서 주의. 뒤에 만든 객체가
  상대적으로 높은 우선순위를 가짐.
- **Multi-level meshing**: 레벨 n 이면 해상도 = Max size / 2^n. 예) 1 mm 해상도를
  2레벨로 원하면 Max size 를 그에 맞게. (Ch19)
- 메시 후 **Display/Quality 탭**으로 cut plane 확인, Case Check 매크로로 어셈블리 교차 검증.

## 2. 경계조건  [A: Ch2, Ch5, Ch18 / 우리모델]
- **Cabinet 벽 타입**: Default(단열 벽), **Wall(HTC 지정)**, Opening(유동 입출구),
  Fixed temperature, Heat flux 중 선택.
- **우리 냉각(HTC 벽)**: 상단 콜드플레이트 = TIM2 상면에 HTC 벽 `Cool_Lid`
  h=30000 W/m2K, 외부온도 20 degC. 하단 라미네이트 = h=200 **또는 단열**
  (Phase 3b+ 부터 `COOL_BOTTOM=False` 단열이 우리 기준). [우리모델]
- **발열(Source)**: 블록에 Total power(W) 또는 전력밀도 지정. 우리는 GPU 414 W
  (BSPDN 배경 + BEOL_MXY 핫스팟), HBM 40 W/스택 × 4. [우리모델]
- **Ambient / 기준온도**: T_AMB = 20 degC. 열저항·ΔT 는 항상 이 기준으로 환산.
- **컴팩트 패키지 모델(참고 옵션, 현재 미사용)**: 상세 블록 대신
  - Network block(Two-resistor): junction→case(Rjc)·junction→board(Rjb) 저항망.
  - CCM(Compact Conduction Model): 기하 단순화하되 열경로 보존, **BC 독립적**이고
    메시 적게 듦. 보드/시스템 레벨에서 패키지를 가볍게 넣을 때 유용.
  우리는 **다이 상세 모델**이라 full detail 을 쓰는 중 — 피크·확산을 봐야 하므로.

## 3. 물성 설정  [A: Ch5, Ch18 / 우리모델]
- **정상상태는 열전도율 k 만 필요**. ρ(밀도)·Cp(비열)는 **과도해석에서만** 필요 →
  현재 모델엔 없음. transient 가려면 추가해야 함.
- **이방성(aniso) 지원**: 면내/두께방향 k 를 따로. 우리 이방성 블록 3개 —
  BSPDN(83/71), uBump(0.59/19.28), CuPillar(0.54/13.25). **횡방향 확산은 면내 k**.
- **Default solid material** 을 지정해두면 객체 생성 시 매번 재질 선택 불필요
  (Basic parameters > Defaults 탭).
- 재질은 라이브러리에서 고르거나 custom k 로 정의. 우리는 `material_table()` 로
  15종 custom 정의(Lid=구리 400 등).
- 모델 빌드 후 **Summary(HTML) report** 로 객체별 재질·치수·전력 전수 검증.

## 4. Solve Setup  [A: Ch2, Ch5, Ch18]
- **Steady-state**: Problem setup wizard 에서 "Variables do not vary with time".
  우리는 유동 없이 **에너지(전도)만** 풀면 됨(유동 도메인 쓸 때만 flow regime 설정).
- **반복수(iterations)**: 기본 200~300. 수렴 안 되면 늘림.
- **수렴 판정**: residual 기본값(에너지 residual 은 다른 변수보다 더 엄격) **만으로
  판단하지 말 것**. **모니터 포인트(핵심 지점 온도)가 더는 안 변하는지**를 같이 봐야 함.
  → 핫스팟(GPU peak, HBM base 등)에 monitor point 걸어두기.
- **Under-relaxation(자연대류/유동 포함 시)**: Pressure 0.3, Momentum 0.7,
  Temperature 1.0 (Ch5 권장). 전도만이면 Temperature 중심.
- **Precision = Double** (Ch5). Joule heating 있을 때 Stabilization=BiCGSTAB.
- **Sequential solution of flow & energy**: 중력(부력) 커플링이 없으면 순차 해법으로
  수렴 가속(Ch18). 전도만이면 애초에 유동이 없음.
- **자연대류 공기 켤 때만**: 중력 반대방향으로 작은 초기속도(예 0.005 m/s) → 초기수렴 보조.
- Solve 시 **"Write overview of results when finished"** 켜서 **에너지/질량 밸런스**가
  맞는지 꼭 확인(안 맞으면 메시/BC 문제).

## 5. 후처리·검증  [A: Ch2, Ch5, Ch18 / 우리모델]
- **Summary report**로 객체별 heat flow(면별 itemize 가능: Comb 해제)·온도 추출.
  에너지 보존(입열 = 출열) 확인.
- Object face / Plane cut 으로 온도·플럭스 분포 확인. 핫스팟 중심/가장자리 경향 파악.
- **층별 온도강하(ΔT)는 "hot column" 정석 방식을 표준으로 쓴다** (2026-11-16 결정):
  die 핫스팟 (x,y) 한 곳을 고정하고, 각 층 **아래면·위면의 같은 (x,y)** 온도를 읽어
  층강하 = 아래면 − 위면. 단일 셀 노이즈를 피하려 핫스팟 **작은 패치(1×1mm) 평균**
  사용(전체 평면 평균 아님 — 찬 가장자리 섞이면 hot column이 뭉개짐).
  스크립트 `01_Simulation/Icepak/post_hotcolumn.py` (post-only, 솔브된 프로젝트에
  ExportOnGrid, geometry CSV에서 층 면 z 자동 계산 → `hotcolumn_profile.csv`).
  **앞으로 모든 런의 post 단계에 포함**시킨다.
- 객체별 Tmax/Tmin(`object_temperatures.csv`, ExportOnGrid `.fld`)은 **빠른 proxy**로
  병용(두 max의 xy가 다를 수 있어 근사). 엄밀 수치는 hot-column을 기준으로 한다.
- Tmax/hot-column 모두 **격자 의존**(가장 뜨거운 셀) → ΔT 보고 전 **격자 수렴성** 확인.
- 수치는 항상 **run 넘버와 BC(단열/HTC·전력·두께)**를 함께 기록.

---

## 6. 우리 모델 현재 기준값 (quick ref) [우리모델: hbm_gpu_2p5d.py]
```
냉각   : 상단 HTC 30000 (Cool_Lid, TIM2 상면), 하단 단열(COOL_BOTTOM=False), ambient 20C
메시   : Mesher-HD, 전역 Max 0.25mm, die z 0.02mm(2셀), gap z 0.1um(박막 보존)
전력   : GPU 414W(BSPDN배경+BEOL핫스팟10), HBM 40W/스택 x4 = 574W, 선형
재질   : k만(정상상태). Lid=400(Cu), TIM1=9.71, TIM2=5.2, Si=140, 이방성 3종
해석   : steady-state, 전도. 수렴은 핫스팟 모니터+residual 병행, Precision Double 권장
```

## 7. 출처
- Ansys Icepak Tutorials 2024 R2 (`Icepak_Tutorial_Package/Ansys_Icepak_Tutorials_2024_R2.pdf`)
  주요 챕터: Ch2(Finned Heat Sink, 기본 워크플로), Ch5(Cold-Plate, 메시우선순위·
  under-relax·Precision), Ch8(Mesh Enhancement, 비정합·slack·min gap), Ch11(열저항
  최소화), Ch18(Microelectronics Compact, Mesher-HD·Network/CCM·순차해법·모니터),
  Ch19(Multi-Level Meshing).
- 우리 모델 상수: `20_Projects/P10_CoolingSimulation/01_Simulation/Icepak/Run_008_Reference/hbm_gpu_2p5d.py`
