# P10 Research Log

| 날짜 | 질문/변경 | 조건 및 근거 | 결과/상태 | 다음 단계 |
|---|---|---|---|---|
| 2026-11-06 | 초기 폴더 구조 설정 | 사용자가 제공한 Ansys 모델 경로 기록 | 실행 결과 미기록 | 저장소 연결 및 프로젝트 조건 확인 |
| 2026-11-09 | 논문 입력값 1차 확인 | IEDM 2025 Chen et al. 원문(Dropbox PDF) 직접 열람 | GPU ≈32×20mm² 414W, HBM 11×11 12-Hi 40W/스택, 경계 h 30000/200·20°C, 2.5D peak 69.1°C 확인 [A] | 모델 스택업과 대조 |
| 2026-11-09 | 스택업 수치 대조 | `hbm_gpu_2p5d.py` 상수 vs 논문 Fig.2(c) 표 | 층 두께·k·경계·전력총량 일치. 의도적 차이: DRAM hybrid bonding→microbump 15µm. 미해결: GPU 32×20(논문 본문) vs 30×22(모델, Fig.2a) | 검증 solve |
| 2026-11-09 | 베이스라인 논문 재현 검증 | Run_008(BG50%)·Run_009(BG30%), converged 메시 0.25mm, 원격 AEDT 배치 | GPU peak 66.55°C / 71.08°C → 논문 69.1°C를 브라켓. 보간 BG≈39%에서 69.1°C. 갭은 비공개 전력맵 가정으로 설명됨 | Phase 2 (lid vs lidless) 설계 |
| 2026-11-09 | Phase 2: lid vs lidless 러프 비교 | BG39 고정, converged, lidded(=베이스라인) vs lidless(방식 b: lid 제거·TIM 상면에 직접 HTC), 원격 배치 | Lidded GPU 69.0°C(=논문 69.1 안착) vs Lidless 74.3°C → **Δ+5.2°C**. HBM base 56.0↔56.8(+0.7). 현 칩 크기선 lid가 냉각에 유리 | Phase 3 (면적·두께 sweep) |
| 2026-11-10 | GPU 발열맵 교정: NVLink 위치 | 형준님이 모델 검토 중 발견 — NVLink를 HBM 쪽(좌·우 ±x) edge에 뒀던 게 논문 본문 "HBM blocks two sides→GPU-GPU 연결 불가"와 상충. NVLink를 HBM 없는 면(위·아래 ±y)으로 이동, HBM 쪽 edge엔 GPU-측 HBM PHY 배치 [추론] | 소스 14개 겹침0·경계이탈0 검증. peak 위치는 NV-HBI 유지. **Phase 1·2 재실행 필요**(발열맵 변경) | 재실행 후 Phase 1/2 수치 갱신 |
| 2026-11-10 | HIR 2025 Thermal 챕터 참고 추가 | HIR Ch.20 Thermal(56쪽) 발췌 [B] | h=30000→~150 W/cm², 액냉/제트/마이크로채널 구간 정합 확인. HBM 40W는 보수적(최신 60W+). GPU 국소 flux 우리 맵이 추세(>4 W/mm²)보다 완만. `References/HIR_Thermal_2025_notes.md` | Phase 3/4에 HBM 60W·Tjmax 한계선 반영 |
| 2026-11-10 | 교정맵 재검증 (NVLink 제거) | Run_012~015: BG50/30/39 lidded + BG39 lidless, converged, 원격 배치 | GPU peak 66.53/71.05/**69.01**/**74.26**°C → 구값과 ±0.03°C. 69.1 앵커·lid Δ+5.25°C 유지. **Phase 1·2 확정**. 파이프라인 개선: run_next.ps1이 런마다 geometry 재생성(유령행 제거) | Phase 3 (면적·두께 sweep) |
| 2026-11-11 | Phase 3: lid 두께 sweep | BG39 고정, lidded, 두께 0.5/1/2/4mm 신규(Run_016~019) + 앵커 Run_014(3mm)·Run_015(lidless=0mm). 모델=Phase 2와 동일(TIM2 없음, 바닥 h=200) | GPU peak: 0mm 74.26 / 0.5 71.87 / 1.0 70.81 / 2.0 69.62 / 3.0 69.01 / 4.0 68.71°C. √(두께) 수확체감, 1~2mm서 이득 대부분(2mm=84%, 3mm=95%). HBM base 두께 무관(56.2~56.5). 번들 `04_Figures/Draft/P10_Phase3_lid_thickness_sweep/` | 면적 변수 추가(2D) |
| 2026-11-11 | 모델 수정 (형준님 지시) | ① 바닥면 adiabatic(`COOL_BOTTOM=False`, 논문은 h=200) ② TIM2 추가: lid↔콜드플레이트, 두께 100µm·k=5.0 W/mK 등방 **[T, 가정값·문헌 미대조]**. HTC를 TIM2 상면으로 이동. lidless는 방식(b) 유지 | 참조 스크립트 수정·검증(dry_run). 이후 run의 새 스터디 baseline. **절대값은 Phase 1/2/3과 비교 불가** | Phase 3b 돌림 |
| 2026-11-11 | Phase 3b: 면적×두께 2D sweep | BG39, 두께{0.5,1,2,4}mm × lid footprint{54×24,58×38,61×51,65×65}mm 16run + lidless 1 (Run_020~036), 수정 모델 | **반전**: lidless(직접)=74.83°C인데 lidded 최선 4mm×65×65=74.58(−0.25, 사실상 tie), 나머지 15개 모두 lidless보다 **더 뜨거움**. TIM2 직렬저항이 lid 확산이득 상쇄. 면적 지배(첫 확장서 급락 후 포화)·두께×면적 상호작용 확인. 번들 `.../P10_Phase3b_lid_area_thickness_grid/` | TIM2 민감도 / method(a) 재확인 |
| 2026-11-11 | TIM2 값 검증 (IEEE EPS 2026) | Indium Corp "TIM Strategy for AI/HPC" [B, 원문 직접] — 솔더 k50–90·R″0.02–0.08, 액체금속 k>25·R″<0.05, 압축금속 R″0.05–0.15 K·cm²/W. NVIDIA 2025 LM 채택. `References/IEEE_EPS_2026_TIM_notes.md` | 기존 TIM2(k5/100µm·R″0.20)는 **모든 금속 TIM2보다 2.5~10배 고저항=비현실적 보수적** → Phase 3b 반전은 아티팩트 가능성 | 현실적 그리스 TIM2로 재실행 |
| 2026-11-11 | TIM2 → 고성능 그리스로 수정 | 형준님 제공 스펙: k=5.2 W/mK(TC-5888급), BLT 40µm → R″=0.077 K·cm²/W. 참조 `K['TIM2']=5.2`, `T_TIM2=0.040` | Phase 3c 재실행 준비. Run_040~055(lidded 16), lidless는 TIM2 무관이라 Run_036(74.83) 재사용. Phase 3b 그리드는 before/after용 보존 | Phase 3c 결과 회수 |
| 2026-11-11 | Phase 3c: 면적×두께 2D sweep, **현실적 그리스 TIM2** | BG39, 두께{0.5,1,2,4}mm × footprint{54×24,58×38,61×51,65×65} 16run(Run_040~055) + lidless Run_036. TIM2=40µm/k5.2(R″=0.077). 나머지 Phase 3b와 동일 | **반전 해소**: lidless=74.83°C 대비 lid가 **16중 6개서 재역전**(전부 면적≥58×38 AND 두께≥2mm). 최선 4mm×65×65=**71.40°C(−3.43)**. 54×24(오버행0)는 항상 최악(77~78, 두께 비단조). Phase 3b "lid 패배"는 보수적 TIM2 아티팩트 확정. CSV+원본 `05_Results/Phase3c_grease_TIM2/`, 번들 `04_Figures/Draft/P10_Phase3c_grease_TIM2_grid/` | TIM2 k 민감도(임계 TIM2 찾기)/method(a) 공정비교/HBM60W·Tjmax 한계선 |
| 2026-11-12 | 병목 분석 (A): GPU 핫스팟 ΔT 버짓 | Run_055(최선 lid)·Run_036(lidless) 수직 경로 층별 Tmax로 ΔT 분해 | 총 51.4°C 중 **TIM1(die↔lid)=19.8°C(39%) 최대 병목**, Lid 자체 6.1°C(12%)뿐, TIM2+대류/확산 18.5°C(36%), die 7.0°C. **개선 타깃=lid 아니라 TIM1**(R″ 0.21, TIM2의 2.7배). 번들 `04_Figures/Draft/P10_Phase3c_bottleneck_dT_budget/`. 단서: Tmax기반 근사(순수 1D 아님) | TIM1 R″ 민감도 |
| 2026-11-12 | Phase 3d: **고정 아스펙트** lid scale×두께 sweep | 면적축 재설계 — lid가 열입력 아스펙트(54:24) 유지하며 (1+p) 배율만, 모양 불변→단일 scale 변수(3b/3c의 x/y 불균일 성장 교란 제거). 라미네이트도 같이 스케일, 칩/TIM1 고정. 두께{0.25,0.5,1,2,4} × p{0,0.2,0.4,0.6,0.8,1.0} 30run(Run_060~089). 그리스 TIM2·단열·BG39 | **깨끗한 포화 확인**: p=0→0.2 급락, knee ~p=0.4(foot~76×34), 이후 평탄 — lid 더 키워도 무의미(확산길이 한계). **두께가 게이트**: 0.25mm는 크기 이득 거의 0(78.8→78.2), 4mm 최대(78.2→71.6)·포화 늦음(λ~√(k·t)). 최선 Run_089(4mm,108×48)=71.56≈3c 최선. **검증**: p=0(라미 54×24 축소)이 3c 54×24와 완전 일치 → 단열바닥서 라미 크기 열적 무관(스케일 교란 아님). **lidless(Run_036=74.83) 두께0 행으로 포함**: 얇은 lid(0.25·0.5mm)는 전 구간 lidless보다 뜨겁고, 2·4mm만 p≥0.2에서 lidless 이김(최선 −3.27°C) → lid가 이기려면 "두껍게+오버행" 둘 다 필요. p=0 두께 비단조(min 2mm): 오버행0서 두께는 die(30×22)→lid(54×24) 확산을 ~2mm까지만 돕고 이후 수직저항만↑. CSV `05_Results/Phase3d_lidscale/`, 번들 `04_Figures/Draft/P10_Phase3d_lid_scale_thickness_grid/` | TIM1 개선 정량화 / HBM60W·Tjmax 한계선 |
| 2026-11-12 | Phase 3e: **GPU-die 스케일** 스프레더 R sweep | lid·TIM1·대류패치가 전부 GPU die(30×22)에서 출발해 (1+p) 스케일(아스펙트 30:22), 라미네이트 65×65 고정. p=0을 "lid=발열원, 오버행0" 베이스라인으로 삼으려던 의도. 두께{0.25,0.5,1,2,4} × p{0~1.0} 30run(Run_090~119). 그리스 TIM2·단열·BG39 | **p=0(G00) 컬럼은 degenerate — 베이스라인 아님**: lid/TIM1/TIM2·유일 대류면이 전부 GPU 풋프린트로 축소→HBM 4스택 냉각경로 상실·단열 → HBM_base≈**405°C**가 GPU를 **≈165°C**로 역가열(두께 164.6~167.6 무관, 솔버 오류 아닌 나쁜 설계의 정확한 물리). **가설 기각**: "p=0서 0.25mm 최저"는 틀림, p=0선 두께 무의미. **HBM 냉각경로 붕괴**(HBM_base vs p): 405→213→120→65→60→59 — lid가 HBM 재커버하는 **p≥0.6(lid 48×35.2+)**부터 정상 복귀. 그 전(p=0.2)엔 4mm가 **최고온(80.9°C)**: 두꺼운 Cu가 213°C HBM열을 GPU로 더 전도. **깨끗한 영역(p≥0.6)**: 두껍고 클수록 단조↓, p=1.0서 0.25→78.18, 4mm→**71.94**(Run_119 최선; 3d 최선 71.56보다 ~0.4↑, lid가 60×44까지밖에 안 커서). **교훈**: GPU만 덮는 스프레더는 2.5D(HBM 타경로無)서 역효과 — 공유 lid는 HBM도 덮어야(3d 반대극서 재확인). CSV `05_Results/Phase3e_spreader_R/`, 번들 `04_Figures/Draft/P10_Phase3e_spreader_R_gpu_scaled/` | Phase 3f 최대전력(GPU95/HBM85) 해석 차트 |
| 2026-11-12 | U자형 검증: p=0 두께별 층별 열강하 분해 | "왜 4mm가 2mm보다 뜨거운가"를 **기존 solve의 object_temperatures.csv 층별 Tmax**로 분해(새 시뮬 없음). Phase 3d **p=0**(lid 54×24, HBM 덮임·60°C → 역가열 교란 없음) 5두께 Run_060/066/072/078/084. 수직경로 Tmax를 인접층 차분→층별 ΔT. | **U자 = 2개 상반 효과의 합, 시뮬로 증명**: ① **lid 수직 ΔT(Lid바닥−TIM2): 0.53→1.05→2.04→3.87→7.13°C** — 두께 2배마다 2배 = **t/kA 선형** 수직저항. ② **TIM2+대류 ΔT: 32.19→30.47→28.41→26.06→23.57°C** — 단조↓(두꺼울수록 확산 개선; TIM2 스팬 16.9→12.7°C로 대류면 균일화). 2→4mm: 페널티 **+3.26** > 확산이득 **−2.49** = net **+0.78** ≈ GPU peak 실측 +1.0 → **4mm가 짐**. **TIM1 ΔT ~20°C로 두께 무관·최대 병목**(기존 결론 재확인). 교차검증: p↑로 확산공간↑면 최적두께가 2mm→4mm로 밀림(p0.2서 4mm<2mm). **파이프라인 버그 발견**: `T_LidTop.fld` export z가 3mm 레퍼런스(4.4449)에 고정→두께별 lid 상면과 불일치(2mm는 공기, 4mm는 내부) → post에서 `z=lid_z+T_LID`로 수정 필요. 번들 `04_Figures/Draft/P10_Phase3d_ushape_verify_dT_2mm_vs_4mm/`·`P10_Phase3d_layer_temp_vs_thickness_p0/` | 선형성 검증(Run_150 1×/151 2×) 후 Phase 3f |
| 2026-11-12 | 선형성 검증 배치 세팅(대기) | 모델이 전도+대류·상수물성·고정 h/주변 → **선형** 가정 검증용. 동일 geometry(3mm·65×65 전면커버·BG39)에서 전력만 ×1(Run_150: GPU414/HBM40)·×2(Run_151: GPU828/HBM80). `run_linearity.ps1`, RUN_AEDT.bat 연결·원격 푸시·로컬 dry-run(2× patch exit=0, assert 통과) 완료. **사용자 RDP 트리거 대기** | 기대: `(T−20)_2× / (T−20)_1× = 2.000`(GPU·HBM 모두, 솔버 오차 내). 2.000이면 Phase 3f 최대전력(GPU95/HBM85)을 **스윕 없이 각 기존 run에서 해석 계산** 정당화. 결과 회수 후 기록 | 트리거 결과 ratio 확인 → Phase 3f 차트 |
| 2026-11-12 | 선형성 검증 **완료** + Phase 3f 최대전력 차트 | Run_150/151 회수. 선형 확정 후 Phase 3d 30run(Run_060~089)에서 **스윕 없이 해석 계산**: m_G=75/(GPU−20), m_H=65/(HBM−20), P_max=min×574W. 한계 GPU95/HBM85°C(datasheet급, 비스윕). | **선형성 [A]**: 전력 ×2에 (T−20) GPU 52.07→104.13 **ratio 2.000**, HBM 38.56→77.12 **ratio 2.000**(솔버 오차<0.01%). **Phase 3f 결과**: **30개 조합 전부 GPU-limited** — HBM(85°C)은 이 설계공간서 한 번도 병목 아님(TIM1 ~20°C 강하가 상한 지배). P_max는 GPU_peak의 단조 재스케일. 최선 **Run_089(4mm,p=1.0)=835W**(nominal 574W의 1.455×), 최악 Run_060(0.25mm,p=0)=732W(1.276×). 스프레드 ~14%. 번들 `04_Figures/Draft/P10_Phase3f_maxpower/`, CSV·선형성기록 `05_Results/Phase3f_maxpower/` | HBM을 더 뜨겁게 미는 설계(저전도 TIM1↑ 등)면 limiter 전환 가능 — 필요 시 검토. T_LidTop.fld export-z 버그는 2D 등온맵 필요 시 수정 |

---

## Phase 1 검증 요약 (2026-11-09)

**대상:** IEDM 2025 Chen et al. "Breaking Thermal Bottleneck in 3D HBM-on-GPU Integration via STCO"의 **2.5D baseline(Fig. 2)** 재현.

**논문 확인값 [A, 원문 직접]:** GPU 다이 ≈32×20mm² ≈414W, HBM 스택 ≈11×11mm² 12-Hi ≈40W/스택. 경계: lid측 콜드플레이트 HTC 30,000 W/m²K, 라미네이트측 200 W/m²K, 주변 20°C, lid·라미네이트만 대류·나머지 단열, 전도 전용. **2.5D GPU peak 69.1°C**(3D baseline은 141.7°C). GPU/HBM 전력 공간맵은 "commercial power profiles, 0.5mm 해상도"로 **비공개**(총량만 공개).

**검증 결과:**
1. **구조 정합 [A 대조]**: 모델 층 두께·열전도율·경계·전력총량이 논문 Fig.2(c)와 일치.
2. **내부검증 [A, 자체]**: 에너지수지 닫힘(입력 574W = 출력 lid 564 + laminate 10W), 메시 수렴(전역 0.5→0.25mm에서 GPU peak +0.36°C), residual ~1e-13.
3. **논문값 재현 [A, 민감도]**: GPU 배경비율(BSPDN 균일분)만 바꾼 결과 —
   - BG 50% → GPU peak **66.55°C** (논문 −2.55°C)
   - BG 30% → GPU peak **71.08°C** (논문 +1.98°C)
   - 두 값이 논문 69.1°C를 **브라켓**, 선형보간 **BG≈39%**에서 69.1°C.
   - HBM base는 배경비율에 거의 무관(56.20 ↔ 55.93°C).

**결론 [추론, 근거 위 1–3]:** 모델은 논문 2.5D 베이스라인을 구조·경계·총전력에서 정확히 재현하며, GPU peak의 −2.5°C 차이는 **비공개 GPU 전력맵 가정(배경비율)** 범위 안에서 전부 설명된다. 구조적 오류가 아님. → 베이스라인을 Phase 2(lid 유무 비교)의 신뢰 가능한 기준으로 사용.

**의도적 모델 변경(문서화):** DRAM 본딩을 논문 hybrid bonding 2µm(k4.8)에서 microbump 15µm으로 교체, DRAM Si 41→28·top 169→156µm으로 줄여 스택 높이 유지. 열영향 작음(Run_004: HBM base만 ~1.7°C).

**남은 불일치(소):** 논문 본문 GPU 32×20mm² vs 모델 30×22mm²(Fig.2a 도면 기준, 면적 +3%). Phase 2 이후 민감도로 확인 가능.

**실행 환경:** 랩 원격 PC(AEDT 2026 R1) 배치 실행(`ansysedt.exe -ng -RunScriptAndExit` build→solve→post). 결과 `Runs/Run_00X/Export/`. 상세 참고: `01_Simulation/Icepak/Run_008_Reference/`.

---

## Phase 2 요약 (2026-11-09): 힛스프레더 유무 러프 비교

**목적:** TIM·HTC·전력을 고정(콜드플레이트 h=30000, 20°C, GPU 414W@BG39, HBM 40W/스택, converged 메시)하고 **lid 유무만** 바꿔 열효율 차이를 본다.

**모델:** lidless는 방식 (b) — lid와 그 위 냉각면을 제거하고 **HTC를 TIM 상면(54×24, die+mold 상면)에 직접** 부여(`LIDLESS` 스위치). lid 제거의 "순효과"(Cu 확산 소실 + 냉각면적 65×65→54×24 축소)를 함께 반영.

**결과 (object_temperatures.csv에서 analyze_results.py 정의로 산출):**
| | GPU peak | GPU min | HBM base(4스택 평균) |
|---|---|---|---|
| Run_010 Lidded (BG39) | **69.03°C** | 34.90 | 56.05 |
| Run_011 Lidless (BG39) | **74.26°C** | 35.42 | 56.78 |
| Δ (lidless − lidded) | **+5.23** | +0.52 | +0.73 |

**결론 [추론, 근거 위 결과]:**
1. **검증 쐐기**: 보간값 BG39에서 lidded GPU peak 69.0°C가 논문 69.1°C에 정합 → Phase 1 검증을 데이터로 완결.
2. **Phase 2 답**: 현재 칩 크기(GPU 30×22mm, ~660mm²)에선 **힛스프레더가 냉각에 유리**(제거 시 GPU +5.2°C). 지도교수 가설(대형 가속기 lidless 유리)은 이 크기에선 성립하지 않으며, 역전 지점은 Phase 5 칩 크기 sweep에서 검증 대상.

**한계·주의:** (a) lidless는 방식 (b)라 확산·면적 효과가 섞임 — "확산만의 기여"는 방식 (a)로 별도 확인 필요. (b) post에서 `ExportMeshStats/ExportConvergence`는 이 AEDT 빌드에 없어 실패(결과 무관). (c) lidless의 geometry.csv에 유령 "Lid" 행(nan)이 남아 object_temperatures.csv에 nan 1행 — GPU/HBM 산출엔 영향 없음(그룹 필터), 추후 per-run geometry.csv 재생성으로 정리 예정.

> **[2026-11-10 재검증 완료] 발열맵 교정(NVLink 제거, HBM PHY 정립) 후 Run_012~015 재실행 →
> 결과가 구 베이스라인과 사실상 동일하여 Phase 1·2 결론 확정.**
> | Run | 조건 | GPU peak (신) | (구) | HBM base |
> |---|---|---|---|---|
> | 012 | BG50 lidded | 66.53 | 66.55 | 56.36 |
> | 013 | BG30 lidded | 71.05 | 71.08 | 56.16 |
> | 014 | BG39 lidded | **69.01** | 69.03 | 56.25 |
> | 015 | BG39 lidless | **74.26** | 74.26 | 57.03 |
> → BG50/BG30이 논문 69.1을 재브라켓(BG≈39 앵커 유지), lidded 69.0=논문 정합, lidless Δ**+5.25°C**.
> 전력분배가 교정 전과 동일(GPC 16.78/NV-HBI 27.97/PHY 8.39 W)하여 열결과 불변 — 교정은 발열맵
> 라벨/위치 정합성만 개선. **Phase 1·2는 더 이상 잠정값이 아님.**
> (주의: 이번 4개 run의 object_temperatures.csv는 교정 전 geometry.csv로 post돼 **유령 NVL행(nan)·
> PHY행 누락·power열 구값** — 단 Tmax/peak는 solved 실값이라 정확. 다음 run부터 run_next.ps1이
> 런마다 geometry 재생성해 자동 클린. 완전 클린 CSV가 필요하면 post-only 재실행으로 획득 가능.)

---

## Phase 3 / 3b 상세 (2026-11-11)

### Phase 3 — lid 두께 1D sweep (Phase 2 모델: TIM2 없음, 바닥 h=200)
BG39 고정, lidded. 0mm=lidless(Run_015), 3mm=Run_014 앵커 재사용.

| 두께(mm) | 0(lidless) | 0.5 | 1.0 | 2.0 | 3.0 | 4.0 |
|---|---|---|---|---|---|---|
| GPU peak(°C) | 74.26 | 71.87 | 70.81 | 69.62 | 69.01 | 68.71 |
| Δ vs lidless | — | −2.39 | −3.45 | −4.64 | −5.25 | −5.55 |

- 단조 감소·기울기 급감(−4.8→−0.3°C/mm) = √(두께) 수확체감. 전체 이득의 62%(1mm)·84%(2mm)·95%(3mm) 확보 → 열적으로 **1~2mm면 충분**, 그 이상 미미. 역전점은 4mm까지 안 나옴.
- HBM base 56.2~56.5°C로 두께 무관(lid 확산은 GPU 핫스팟 전용).

### Phase 3b — 면적×두께 2D grid (수정 모델: +TIM2 100µm/k5, 바닥 adiabatic)
BG39. lidless(직접, 방식 b) = **74.83°C** (Run_036).

**GPU peak(°C):**
| 두께＼면적 | 54×24 | 58×38 | 61×51 | 65×65 |
|---|---|---|---|---|
| 0.5mm | 85.65 | 83.82 | 83.79 | 83.79 |
| 1.0mm | 84.49 | 81.19 | 81.02 | 81.00 |
| 2.0mm | 83.71 | 78.38 | 77.79 | 77.68 |
| 4.0mm | 84.17 | 76.51 | 75.02 | **74.58** |

**결론 [추론, 위 데이터]:**
1. **힛스프레더 이득 붕괴**: 16개 lidded 중 lidless(74.83)보다 나은 건 4mm×65×65(74.58, −0.25°C) 하나뿐, 나머지 15개는 모두 더 뜨거움. Phase 3의 lid +5.25°C 이득이 **TIM2 추가만으로 ~0으로 반전**. 물리: die→TIM1→lid→TIM2→HTC 직렬저항이 lid 확산·면적 이득을 상쇄.
2. **면적 지배 + 상호작용**: 54×24→58×38 첫 확장서 급락(4mm: 84.2→76.5), 이후 포화. 작은 면적(54×24)선 두께↑ 무의미·역전(2→4mm 83.7→84.2, 직렬저항만); 큰 면적선 두께 단조 도움. → "얇은 lid는 면적 못 살림 / 두꺼운 lid라야 면적 이득" 확인.
3. HBM base: 작은 면적+두꺼운 lid서 최고(70.6°C, 열 갇힘), lidless 최저(57.8°C).

**한계·주의:**
- **TIM2 k=5.0/100µm는 가정값 [T], 특정 문헌 대조 안 함.** 결론이 이 값에 극도로 민감(반전의 주범) → TIM2 민감도(k·두께) 필수.
- lidless 방식(b) 비대칭(냉각면적 54×24) 여전 → method(a)로 재확인하면 "lid 불리" 더 뚜렷해질 것.
- 절대값은 Phase 1/2/3(TIM2 없음·h=200)과 직접 비교 불가.

---

## 참고자료 (2026-11-10 추가)
- `References/HIR_Thermal_2025_notes.md` — HIR 2025 Thermal 챕터 [B] 발췌. 핵심: ①콜드플레이트
  h=30000(≈150 W/cm²)이 액냉/제트/마이크로채널 실존 한계 구간에 정합 → 상단 경계 타당성 보강,
  ②HBM 40 W/스택은 보수적(최신 60 W+), ③우리 GPU 국소 heat flux는 업계 추세(>4 W/mm²)보다
  완만(핫스팟 보수적), ④Phase 4 한계선 후보: 핫스팟 >100°C, HBM Tjmax ~95–105°C.

## Literature review 1차 조사 (2026-11-12, 열람일)

**질문:** 열 스프레더/lid가 항상 필요한지 검증한 연구, lid 두께·너비/면적 sweep 연구가 있는가?

### 직접 관련성이 높은 자료
- Wei et al., “Thermal Analysis of Polymer 3D Printed Jet Impingement Coolers for High Performance 2.5D Si Interposer Packages,” ITHERM 2019, DOI [10.1109/ITHERM.2019.8757402](https://doi.org/10.1109/ITHERM.2019.8757402), [원문 PDF](https://s-pack.org/wp-content/uploads/2022/12/Thermal-Analysis-of-Polymer-3D-Printed-Jet-Impingement-Coolers-for-High-Performance-2.5-D-Si-Interposer-Packages.pdf). [A: 원문 직접 확인]
  - 2.5D Si 인터포저, 8×8 mm² test die 2개, lidded(0.3mm Cu lid, TIM 80µm/k=1.9)와 lidless를 제작·실험 비교. lidless 직접 제트 냉각은 TIM/lid 제거.
  - 실험에서 lidded logic의 열저항이 lidless보다 2.5–3배 높았다고 보고. 저자들은 주원인을 TIM으로 해석. 단 이는 특정 고유량 액체 제트 냉각 조건이며 보편적 결론이 아님.
  - DOE 625 cases/flow 조건: lid 두께 0.05–1mm, lid k 20–600 W/mK, TIM 두께 0.02–400 (PDF 표 단위 표기 재확인 필요; 맥락상 μm 가능성), TIM k 1–20 W/mK. width/footprint sweep은 확인되지 않음.
  - lid 두께 영향은 TIM k<4에서 거의 무시 가능; 고유량 1000ml/min에선 TIM 열저항이 10 mm²K/W 이하일 때 lidded가 lidless 성능과 동등 가능. 낮은 유량 300ml/min에선 lidless 성능을 lidded가 따라잡지 못한 조건이 있다고 보고. 강제 제트 냉각의 결과라 우리 HTC coldplate에 직접 수치 전용 금지.
- Wei et al., “Experimental and numerical investigation of direct liquid jet impinging cooling using 3D printed manifolds on lidded and lidless packages for 2.5D integrated systems,” Applied Thermal Engineering 164 (2020) 114535, DOI [10.1016/j.applthermaleng.2019.114535](https://doi.org/10.1016/j.applthermaleng.2019.114535). [A: 논문 초록 및 PDF 검색 추출 확인]
  - 동일 연구 계열의 실험/수치 비교. lidless bare-die의 inter-chip thermal coupling 4%로 낮았고, lid는 spreading을 통해 열을 옆 die로 전달하는 특성도 강조. 냉각면적·TIM 저항의 tradeoff.
- Hisada & Yamada, “Computational Analysis on Thermal Performance of 2.5D Package,” Transactions of The Japan Institute of Electronics Packaging 7(1), 114–122 (2014), DOI [10.5104/jiepeng.7.114](https://doi.org/10.5104/jiepeng.7.114). [A: 공식 초록 확인, PDF 전체 결과 미확인]
  - Si/glass interposer 및 MCM 2.5D package에서 lidless/lidded/heat-sink-on-lid 옵션, 공기유속과 logic power 변화를 CFD 분석. 현 2.5D 문맥에 직접 유용하지만 lid는 옵션 비교이지 lid footprint/thickness DOE로 확인되지는 않음.
- Wakil, “Thermal performance impacts of heat spreading lids on flip chip packages: With and without heat sinks,” Microelectronics Reliability 46 (2006), 380–385, DOI [10.1016/j.microrel.2005.01.007](https://doi.org/10.1016/j.microrel.2005.01.007). [A: publisher abstract/preview only]
  - IBM SLC flip-chip의 lidded vs bare die를 JEDEC wind tunnel 시험과 FloTHERM으로 비교. 초록은 lid 유무 이득이 airflow·package size에 의존하고, heat sink를 쓰면 interface resistance/lid design/비교 기준에 따라 lid가 더 좋거나 나쁠 수 있다고 결론. lid thickness도 다루지만 열람한 자료에서 실제 sweep 범위는 확인하지 못함.

### 인접 사례 (직접 적용 주의)
- Sturdivant, Bogdon & Chong, “Balancing Thermal and Electrical Packaging Requirements for GaN Microwave and Millimeter-Wave High Power Amplifier Modules,” JECTC 7 (2017), DOI [10.4236/jectc.2017.71001](https://doi.org/10.4236/jectc.2017.71001). [A: 공개 논문 페이지 확인]
  - GaN RF 모듈의 CuW heat spreader 두께를 수치 sweep, 열·전기 성능 tradeoff 및 최적 두께 논의. GPU 패키지와 냉각 구조가 달라 직접 비교 사례보다는 두께 최적화 방법 참고.
- Liu et al., “Optimal design analysis for thermal performance of high power 2.5D package,” Journal of Semiconductors 37 (2016), 035006, DOI [10.1088/1674-4926/37/3/035006](https://doi.org/10.1088/1674-4926/37/3/035006). [A: 공식 초록/그림목록 확인]
  - ANSYS/Icepak 2.5D 고전력 CPU. substrate k, TIM k, fin height가 중요 변수라고 보고. lid의 Γ_jC 기여 그래프는 있으나 lid 치수 sweep인지는 미확인.
- Chen et al., IEDM 2025, [DOI 10.1109/IEDM50572.2025.11353711](https://doi.org/10.1109/IEDM50572.2025.11353711). [A: 공식 초록 확인]
  - 우리 기준 논문. HBM-on-GPU의 시스템 기술 최적화와 2.5D baseline을 다루지만, 공개 초록상 lid 크기/두께 sweep은 아님.

### 현재까지의 답과 공백 가설
- lid가 항상 유리/필수라는 보편 규칙은 문헌에서도 지지되지 않는다. lid는 lateral spreading과 냉각면적 확대를 제공하지만 TIM 추가 열저항, 높아진 thermal coupling이 단점이며 냉각 경계(airflow/jet/heat sink), 접촉저항, die footprint에 따라 순위가 바뀐다.
- 2.5D package에서 lid/lidless를 비교하고 lid 두께 및 TIM 특성을 DOE한 논문은 확인했다. 다만 현 시점 1차 검색에서는 **현대 대형 GPU+HBM의 동일 coldplate/동일 HTC에서 lid의 면적(폭)과 두께를 함께 sweep하고, lidless와 교차점을 보는** 논문은 아직 찾지 못했다. 이것은 검색 범위에 한정된 잠정 공백이지 문헌 부재의 증명은 아니다.
- 우리 Phase 3d는 fixed-aspect scale sweep(0.25–4mm lid thickness × footprint scale 0–1)이며 TIM2/바닥 adiabatic 같은 경계가 기존 제트 논문과 다르다. 독창성/비교를 주장하기 전, Wei et al. DOE의 논문 표 단위와 width sweep 유무를 PDF 원문에서 재확인하고, Wakil/Hisada 원문 결과 및 2022 ITherm multi-chip lid paper를 추가 스크리닝해야 한다.


## 열전달 기초 감사 시작 (2026-11-14)

사용자 요청: IEDM 2025 Chen et al. Fig.2(c) stackup 물성을 한 항목씩 물리적으로 검증하는 학습형 협업 시작. 이 표는 모델 입력의 출처이지, 개별 물성값의 독립적인 실험 검증 그 자체는 아님. 논문 레코드/초록은 [imec publication record](https://imec-publications.be/entities/publication/30473574-9a4d-4f0c-bcc4-1b29345192bf), DOI 10.1109/IEDM50572.2025.11353711.

첫 개념 점검(표 값에서 계산, 1D 면적 열저항 R''=t/k; 대류 R''=1/h):
- TIM t=200µm, k=9.71 W/mK → R''≈2.06×10⁻⁵ m²K/W =0.206 cm²K/W.
- Cu lid t=3mm, k=400 W/mK → R''≈7.50×10⁻⁶ m²K/W =0.075 cm²K/W.
- HTC 30,000 W/m²K → 1/h≈3.33×10⁻⁵ m²K/W =0.333 cm²K/W.
이 수치는 동일한 투영면적에서의 단순 수직 1D 저항만 비교한다. 실제 모델에서는 lid의 면적확장, spreading, TIM 접촉저항, 비균일 power map이 있어 전체 Rth나 peak T를 대신하지 않는다. 따라서 첫 audit target은 TIM 및 HTC의 유효면적/인터페이스 모델, 이어서 비등방성 BSPDN·uBump 좌표 방향, 그리고 얇은 BEOL/FEOL의 유효물성 정의로 제안.

검증 용어: (1) 문헌에서 값 재현 = provenance 확인, (2) 물리적 타당성 = 재료/방향/온도 범위에 적절한지, (3) 수치 검증 = mesh/solver convergence, (4) 실험 검증 = 독립 TTV/측정과 비교. 서로 대체하지 않음. 향후 한 번에 한 물성/모델 가정만 점검하고, fact/source claim/inference를 분리.

## 방향 수정: 연구실 고유 물성 모델 (2026-11-14)

사용자 명확화: 목표는 기존 레퍼런스의 값을 더 찾아 대조하는 literature review가 아니라, 연구실 자체의 측정·모델링을 통해 각 층/계면의 물성 모델을 구성하고 독립 검증하는 것.

핵심 방법론:
- 물성표 숫자를 단일 scalar k로 취급하기보다, bulk conductivity k(T, direction), TIM joint impedance R''(BLT, pressure, temperature, surface), anisotropic homogenized layer tensor k_eff, 냉각 boundary HTC h(flow,T,location)로 나눠 구성.
- TIM 후보 첫 실험: ASTM D5470 variable-thickness method. 동일 재료·압력·표면/온도 조건에서 여러 BLT의 총 areal impedance를 측정하고 R''=t/k_app+R''_contact 양변 회귀. ASTM은 TIM성 재료의 steady-state thermal impedance 측정 표준이며, 실측 impedance를 대부분의 실제 비균일 구조에 직접 옮길 수 없다고 명시하므로 시편/접촉/압력 기록과 TTV 검증 필요. [ASTM D5470-17(2024), https://store.astm.org/standards/d5470]
- 벌크 균질 고체의 k는 LFA로 α 측정 후 k=αρCp에서 산출 가능하나, ASTM E1461은 주로 균질·등방 고체용이므로 BEOL/BSPDN/범프의 유효 tensor를 직접 재는 절차와 혼동 금지. [ASTM E1461-13(2022), https://store.astm.org/standards/e1461]
- Anisotropic/composite layers: 미세구조 기반 unit-cell/homogenization으로 k_eff tensor를 산출하고 독립 coupon 또는 package-level TTV로 확인하는 방향.
- HTC는 고체 물성이 아니라 boundary parameter. 유량/입구온도/유체 bulk temp/기준면적을 명시해 별도로 측정·식별.
- 단일 TTV의 peak temperature만으로 TIM k, interface resistance, HTC를 모두 fitting하면 비식별/보상 오차 위험. 개별 coupon characterization → TTV에서 소수 nuisance parameter 교정 → 분리된 holdout 조건에서 blind validation 권장.

초기화 우선순위: TIM/interface joint model, 이후 anisotropic BSPDN·uBump effective model, then HTC. 상용 재료의 전형값과 실험실 모델은 경쟁하는 게 아니라 scope가 다름: 모델은 시편/공정/조립압력/온도에 국한됨.

## 2026-11-14 multiscale BEOL geometry modeling discussion
- 사용자 제안: BEOL을 scalar layer로만 두지 않고 metal/dielectric 실제 미세구조를 모델링해 k_eff를 직접 도출·검증할 수 있는지 검토.
- 답: 가능하며 적절한 접근은 system GPU/package에 nm-scale metal을 전부 직접 mesh하는 것이 아니라, 실제 routing/stack geometry의 representative volume element(RVE)에서 Cu/low-k/via를 명시해 x/y/z heat flux를 풀고 orthotropic k_eff tensor를 추출한 뒤 package-scale layer로 전달하는 multiscale/homogenization. 단, nanoscale에서 bulk k 사용만 하면 metal/dielectric boundary TBR, size/grain effects를 놓칠 수 있어 필요시 BTE-FEM/modified material model.
- 선행 방법: Chang et al. 2025 IEEE TCPMT, “Thermal Modeling and Analysis of Equivalent Thermal Properties for Advanced BEOL Stacks,” DOI 10.1109/TCPMT.2025.3564833. Official imec record says BTE-FEM, metal density and BC DOE, two process-node experimental validation, realistic 12-layer/18nm-pitch BEOL application. https://imec-publications.be/entities/publication/5cb1eff7-476f-4891-9958-86296d1b6560
- Additional evidence/context: 2025 IEDM layer-resolved measurement of interconnects DOI 10.1109/IEDM50572.2025.11353753 reports effective TC of many layers ~1–2 W/mK across 28–3nm, far below bulk Cu, attributed to metal/dielectric TBR, grain boundaries/amorphous features. https://ieeexplore.ieee.org/abstract/document/11353753
- Important caution: Fig.2(c) BEOL k=1.2 W/mK may already be an effective homogenized property. Explicit geometry and same scalar k cannot be applied together; replace layer with RVE and compare extracted k_eff, avoid double-counting metal pathways. Need identify what source model intends.
- Feasible study sequence: (1) reproduce baseline scalar k layer; (2) parameterized RVE Cu line/via + dielectric; (3) solve along x/y/z with periodic/lateral BC and extract k tensor; (4) replace only one BEOL layer in package model and examine GPU/HBM impact; (5) independent measurement/coupon/TTV blind validation. Without actual routing/GDS or stack cross-section, synthetic RVE only supports generic sensitivity, not a claim about a particular commercial GPU.
- Potential original contribution is not merely explicit CAD geometry; it is exact stack-specific effective-property model, uncertainty, and package-level validation against an independent measurement.

## 2026-11-14 규칙 적용 합의 및 핸드오프 상태 점검
사용자가 `00_Rules`의 전체 문서를 학습하고 협업 내내 준수해달라고 요청. AI_GUIDE + RESEARCH_STRATEGY를 모든 다음 작업의 기준으로 함: 산출물 기여도와 성공 가능성으로 우선순위, 막다른 길은 손절/전환 선제 제안, 한 번에 하나의 핵심문제, facts/source claims/inference 분리, 재현·수치검증·실험검증을 서로 구분. AI_HANDOFF의 구식 계획을 그대로 반복하지 않도록 최신 Research_Log 및 Phase3f 결과와 대조해 11/14 handoff 보정 기록 추가.

## 2026-11-14 첫 실행 단계 합의(모델 물리 검증)
- 질문: IEDM physical model의 layer-by-layer thermal modeling 근간과 시작 순서.
- 시작 원칙: layer 값을 곧바로 하나씩 찾아 대조하거나 전부 미세구조로 모델링하지 않는다. 먼저 frozen IEDM baseline의 model contract 작성: (i) 지배방정식, (ii) 층별 representation(균질/유효/explicit), (iii) 계면 연속/접촉저항, (iv) 경계조건 및 면적, (v) 열원, (vi) 검증 가능한 관측량.
- 지배식(steady): ∇·(K∇T)+q'''=0; passive layer 내부 q'''=0; K는 필요시 tensor. 완전접합 계면은 T와 normal heat flux 연속, 유한 계면저항은 ΔT=q''R''. 대류 경계 q''=h(T_s−T∞). 전역 열수지 ΣP=ΣQ_out.
- 중요 상태 경고: 현재 공유 `Run_008_Reference/hbm_gpu_2p5d.py`는 TIM2=40µm,k=5.2를 포함하고 상단 HTC가 TIM2 면에 걸리는 구조(line 86–87,107–108,367–368,1107); 이건 원래 IEDM Fig.2(c) 표에 보이는 die–lid TIM + lid 상부 HTC baseline과 구별해야 한다. 따라서 논문 baseline을 검증할 때 TIM2 변형 및 microbump 교체 등 후속 수정과 분리된 frozen model/config를 우선 확보해야 한다.
- 추천 첫 활동: actual script를 source of truth로 baseline-vs-modified inventory 작성. 이후 민감도/ΔT budget을 근거로 deep dive 선택. 기존 Run_055 기반 bookkeeping에서 TIM1 구간이 GPU ΔT의 약 39%로 보고됐으므로 TIM1 effective joint model은 유력 첫 물성 후보이나, 이는 현 모델의 열강하 분해이지 독립 실험 검증은 아니다. BEOL explicit RVE는 scale-modeling subtask이며, 해당 layer 물성 민감도와 routing data 접근성 확인 뒤 결정.
- 단계 구분: (A) IEDM setup reproduction/verification (B) lab-specific layer constitutive model (C) heat-spreader design study. 모델 변경 없이 baseline 검증 완료 후 B/C 진행해 혼합효과 방지.

## 2026-11-15 IEDM Fig. 2(c) 레이어를 실제 HBM/GPU 패키지와 대조

**범위:** 사용자가 제공한 IEDM Fig. 2(b,c)의 cross-section/property table을 실제 일반적 패키지 구조와 대조. 논문 원문 4쪽 전체 파일은 현재 워크스페이스에 없으므로, figure 수치는 사용자가 제공한 이미지 및 저장소에 남은 이전 원문 확인 기록을 근거로 하고, 독립 웹 확인은 논문 메타데이터/초록과 ASE·Samsung·IEEE HIR 공개 설명으로 한정한다.

**모델 stack (Fig.2c 값, 위→아래):** Lid(3000µm, 400/400), TIM(200µm, 9.71/9.71), DRAM top Si(169µm, 140/140), DRAM Si(각 41µm, 140/140), HBM DRAM BEOL(3µm, 0.85/0.85), Hybrid Bonding(2µm, 4.8/4.8), HBM base Si(50µm, 140/140), base BEOL(5µm, 1.5/1.5), uBump(40µm, 0.59 in-plane / 19.28 cross-plane), GPU Si carrier(731.235µm, 140/140), BSPDN bonding(0.5µm, 1.4/1.4), BEOL_MXY(1.4µm, 1.5/1.5), GPU FEOL(0.15µm, 7.9/7.9), BSPDN(1.715µm, 83/71), interposer BEOL(5µm, 1.2/1.2), Si interposer(95µm, 140/140), Cu pillar bump(70µm, 0.54 in-plane / 13.25 cross-plane), organic laminate(300µm, 13/13). Figure's in-plane/cross-plane columns are material tensors, not two different layer types.

**구조 정합 판정:** HBM DRAM dies가 수직 적층되고 base/logic die를 거쳐 package interconnect에 연결되는 점은 실제 HBM과 부합 [A: Samsung HBM product description]. GPU와 HBM이 나란히 Si interposer 위에 놓이고 그 아래 package substrate가 오는 점도 표준적 2.5D 구조와 부합 [A: ASE; IEEE HIR]. 모델의 interposer→Cu pillar→laminate 하부 경로도 그 구조를 단순화해 표현한다. GPU의 FEOL/BEOL/BSPDN는 실리콘 다이 내부 기능층을 thermal-equivalent layers로 구분한 표현으로 해석해야 하며, 별도 패키지 부품을 뜻하지 않는다.

**중요한 이상화/미확인점:** (1) 논문 표의 hybrid bond 2µm는 해당 모델의 접합 기술 가정이며 모든 상용 HBM 세대/제품의 보편 구조로 일반화할 수 없다. 실제 구현은 제품/세대별 접합·underfill/NCF·MUF 구조가 다를 수 있다. (2) 공개된 Run_008 Python은 이 표를 그대로 구현하지 않는다: GPU↔interposer 및 HBM base↔interposer bump는 40µm, DRAM die 사이 microbump는 15µm로 두고 report에 “no hybrid bonding”으로 기록; DRAM Si를 28µm(최상단 156µm)로 수정해 높이 정합. 따라서 그 script는 논문 figure의 frozen reproduction이 아니라 modified variant다. (3) 모델은 BEOL/FEOL/BSPDN를 균질 유효층으로 놓으며 실제 나노 배선 미세구조를 직접 mesh하지 않는다. (4) figure 표에는 mold/underfill, 실제 TSV·RDL·범프 패턴·계면저항이 별도 행으로 보이지 않는다; 이들이 생략/유효화됐는지는 원문 설명과 모델 구현을 추가 대조해야 한다. (5) GPU Si carrier 731.235µm 및 DRAM top Si 169µm의 의미·치수 closure는 논문 본문/원시 모델 설명에서 출처를 더 확인해야 한다.

**검증 결론:** topological architecture는 현실적인 2.5D GPU+HBM 패키지의 큰 틀과 맞지만, layer table은 실제 제품의 완전한 제조 stack cross-section이라기보다 열해석용 homogenized abstraction이다. 무엇보다 저장소의 실행 script와 논문 표가 bonding, DRAM thickness, TIM2/상단 냉각 경계에서 다르므로 먼저 두 모델을 분리해 baseline contract를 고정해야 한다. 다음 critical check는 논문 원문 stack definition과 현재 script의 layer-by-layer diff를 만들고, 어느 run/config가 진짜 논문 baseline인지 특정하는 것이다.

**출처:** Chen et al., IEDM 2025, DOI 10.1109/IEDM50572.2025.11353711 (imec publication metadata/abstract: https://imec-publications.be/entities/publication/30473574-9a4d-4f0c-bcc4-1b29345192bf/full); ASE 2.5D/3D packaging (https://ase.aseglobal.com/3d-ic-packaging/); Samsung HBM (https://semiconductor.samsung.com/dram/hbm/); IEEE Heterogeneous Integration Roadmap overview PDF (https://eps.ieee.org/wp-content/uploads/2025/11/ch01_overview.pdf). 열람일 2026-11-15.

## 2026-11-15 Laminate 용어와 방향별 열저항
- IEDM Fig.2(c)의 Laminate(300µm, kxy=kz=13 W/mK)는 메인보드 PCB가 아니라 GPU/HBM package substrate(organic laminate)를 가리키는 모델 층으로 해석. 실제 패키지에서 package substrate와 system PCB는 서로 다른 부품이며 보통 solder/BGA를 통해 연결됨. 현재 Fig.2 단순 모델은 motherboard/BGA를 별도 body로 두지 않고 laminate 바닥에 h=200 W/m²K를 직접 걸어 보드/주변 냉각을 축약한 경계로 처리.
- 논문 값을 균질 isotropic layer로 그대로 쓴 단순계산: 수직 면적 열저항 R''=t/k=2.31×10⁻⁵ m²K/W=0.231 cm²K/W. 65×65mm² 전체면적이면 laminate 자체 Rz≈0.00546 K/W.
- 면내 단순 sheet resistance per square =1/(kxy·t)=256.4 K/W/square; 임의 직사각 경로의 1D 저항 R≈256.4·(L/W) K/W. 이는 균질층 근사이며 실제 구리 plane/via/build-up stack의 방향별 유효 k를 대신하지 않는다.
- Laminate 바닥 대류 h=200이면 R''conv=1/h=0.005 m²K/W. 같은 65×65 면적에서 Rconv≈1.183 K/W, 고체 laminate와 직렬 합은 약 1.189 K/W; 합의 약 99.5%가 대류막 저항이므로 이 경계에서 laminate 자체 kz는 지배 병목이 아니다. 실제 board path의 lumped abstraction 여부는 원문 추가 확인 필요.
- 출처: IEDM Fig.2(c) user-provided figure; package substrate와 system PCB 분리 구조는 https://www.sciencedirect.com/science/article/pii/S0026271418307716 (2.5D package description) 및 Amkor https://amkor.com/packaging/laminate/ 참조. 열람일 2026-11-15.

## 2026-11-15 제안: 반복 bump 접합부 RVE로 독립 모델링
- 사용자는 bump layer 단독이 아니라 DRAM die 일부 + Cu bump bonding layer + 다음 die 일부를 반복 셀로 잘라 모델링하고 유효 k를 추출하는 접근을 제안. 이는 microstructure-resolved RVE/FE homogenization 및 package-scale 전달이라는 multiscale 접근과 합치며, 2022 iTherm HBM 모델링 방법을 벤치마크하기 적합한 후보.
- 핵심 모델링 정의: 반복 bump joint는 단일 Cu 재료층이 아니라 Cu bump/pad + underfill/NCF 또는 hybrid-bond dielectric/Cu + 계면의 복합구조. 실제 bump pitch를 포함한 x-y periodic unit cell을 쓰고, z 방향뿐 아니라 x/y 방향 유효 k tensor도 추출할 수 있음. 문헌은 RVE에서 periodic BC가 유효전도도 추정에 적합하다고 설명하며, microbump thermal resistance는 별도 실험으로 측정된 선례도 있음: https://doi.org/10.1016/j.ijheatmasstransfer.2019.01.072; https://research.ibm.com/publications/measurement-of-microbump-thermal-resistance-in-3d-chip-stacks (열람일 2026-11-15).
- 주의: die 반쪽까지 포함해 바깥 reference planes 사이 ΔT로 k=QL/(AΔT)를 계산하면 결과는 die halves+bump를 모두 포함한 sandwich k다. 이를 bump layer의 k로 오인해 package model에서 die를 또 별도 모델링하면 double count. bump joint reference planes를 따로 정의해 R''joint=ΔT/(Q/A)를 산출하거나, 포함한 전체 구간을 통째로 한 등가층으로 교체해야 함. die halves는 local spreading/경계영향 완화용 buffer로 둘 수 있으나 output quantity를 joint-only와 sandwich-equivalent로 구분.
- 첫 구현 변수: 실제 bonding 세대/유형, bump pitch·diameter·height·Cu fraction, underfill/NCF gap/filler/k, pad/passivation/BEOL 접근, void/접촉/TBR. 부족한 값은 민감도 변수로 남기며 실제 제품 물성인 것처럼 확정 금지. Side periodic BC, top/bottom imposed ΔT or heat flux, steady conduction/energy balance; mesh·RVE size·BC sensitivity 확인 후 detailed larger-stack model, independent coupon/TTV로 validation.
- 결론: 유망한 첫 multiscale modeling exercise이지만 계산으로 나온 k_eff는 독립 측정 없이는 “우리 모델의 예측값”이지 실증 검증된 물성이 아니다. 먼저 2022 iTherm full paper의 cell geometry, extraction planes/BC, TTV validation method를 확보하고 위 정의와 비교한다.

## 2026-11-15 HBM RVE 초기 참고값 조사
- 출처별 silicon/TSV/BEOL/microbump 초기값·조건·이전 한계를 `References/HBM_microstructure_reference_values.md`에 표로 수록.
- 핵심 참고: 3ω/X-ray 기반 HBM memory-layer in-plane k≈140 W/mK, whole HBM k_eff≈100 in-plane/7 through-plane; separate HBM 20Hi simulation example TSV pitch40µm/d6µm/liner0.5µm and Si45µm; IEDM2025 layer-resolved BEOL measurements report many effective layers≈1–2 W/mK across 28–3nm nodes; IBM measured microbumps d≈25µm, pitch50/71/100µm, height≈16.1µm and underfilled joint R''=8/15.5/19 °C·mm²/W; HBM2E TC-NCF vs MR-MUF source-specific gap fill/bump-area fractions also included.
- TSV nominal circular area-fraction calculation: square pitch f=πd²/(4p²), so d=6,p=40 gives 1.77% if d means Cu diameter; with a 0.5µm radial liner and 6µm outer diameter, Cu core d≈5µm gives 1.23%. Source figure's diameter convention must be verified.
- No listed value is promoted to a universal HBM property. iTherm full text remains needed for its exact cookie-cell geometry, material/interface definitions, BCs, layer extraction and “97%” metric. Reference note separates direct experimental values, paper-specific simulation examples, and unresolved assumptions.
- Continued: added a separate material-input proxy table (Si 148, Cu 400, Ni 90, solder 48, NCF 0.2 W/mK from one public HBM FEA study; another study uses NCF 0.5 and solder 58), explicitly labeled as simulation inputs rather than measured/process-universal constants. Added RVE input register and rule not to mix TC-NCF and MR-MUF gap fills or geometry from unrelated vehicles.
- First model decision now visible: we can define a screening RVE workflow, but should not generate a pretend-real geometry until process family is chosen. iTherm HIR diagram establishes layer order/material categories but does not publish exact dimensions in the accessible summary. Full iTherm paper/author slides remain highest-value missing source.
- Sources checked 2026-11-15: HIR 2023 Fig.26 https://eps.ieee.org/wp-content/uploads/2025/11/ch20_thermal.pdf ; JSTS HBM material-input examples https://www.jsts.org/jsts/XmlViewer/f436715 and https://www.jsts.org/jsts/XmlViewer/f451682 .

## Samsung HBM thermal modeling papers for IEDM layer verification (2026-11-15)
- Kim et al., iTherm 2022, DOI 10.1109/iTherm54085.2022.9899586: IEEE abstract reports a measurement-based HBM stack thermal model, experiment on a SiP with two ASICs/eight HBMs, proposed stack-resistance evaluation methodology, and “97% accuracy” SiP temperature prediction. Full paper not accessible in this search. IEEE HIR 2023 §2.10 summarizes a detailed cookie model including BEOL/joints, effective k extraction per HBM layer with 3D heat flow, and validation with tests; HIR’s “around 97% compared to detailed model” wording does not resolve the abstract’s metric. Do not treat 97% as a known temperature error until full methods are checked.
- Kim et al., ECTC 2023, DOI 10.1109/ECTC51909.2023.00133: official IEEE abstract reports TC joint thermal resistance 35% below MR, attributed to reduced joint thickness; HCB joint resistance described as almost zero, but high-stack/high-power refresh-limit challenge remains. Abstract also mentions power reduction, on-chip optimization, and sensor location analysis. No absolute resistance, tested joint dimensions, model conditions, or numeric operating findings accessible; full paper not located.
- Relevance: methodological precedent for separate layer effective-property extraction and joint resistance; no direct numerical property transfer to IEDM GPU–HBM. Need freeze baseline stack first and keep layer k, joint R, and package-level measured validation distinct. Full cited details/gaps are in `research_notes/Samsung HBM thermal modeling methods/hbm_thermal_models.md`.
- Sources accessed 2026-11-15: IEEE Xplore iTherm abstract https://ieeexplore.ieee.org/document/9899586/ ; IEEE Xplore ECTC abstract https://ieeexplore.ieee.org/abstract/document/10195397/ ; IEEE HIR 2023 ch.20 https://eps.ieee.org/images/files/HIR_2023/ch20_thermalfinal.pdf .

## 2026-11-15 Samsung-affiliated thermal validation methods literature scan
- Saved detailed source-graded notes to `research_notes/Samsung HBM thermal modeling methods/validation_methods.md`.
- Distinguish the three papers: Park et al. 2023 AP paper uses a TTV for transient prediction, ML-derived substrate effective thermal conductivity and RC network; abstract reports 95.6% DTMST prediction accuracy but omits metric definition, calibration/holdout split and uncertainty. Chatterjee et al. 2024 custom-HBM paper is a 3D thermal/mechanical simulation study per accessible abstract, not experimental validation. 2026 GPU-server paper is published in ECTC/IEEE and describes OCP-server 2.5D TTVs, embedded sensors and controllable GPU/HBM heaters; abstract reports TCB/HCB and air/liquid comparisons but does not expose detailed metrology, validation split or uncertainty.
- Applicability: 2026 is the closest package/system analogue, but abstract evidence does not establish layer-resolved property validation or equivalence to IEDM 2025 stack/boundaries/power maps. 2023 supports transient TTV/compact-model workflow, not direct steady-state accuracy. 2024 informs architecture/hotspot hypotheses only.
- Full-text access and methods audit remain outstanding. Search priority: 2026 full paper, 2023 full paper, then 2024 full paper. Do not use reported percentages as temperature error or K/W without definitions.
- Sources and DOI URLs, source scope, inference/gaps, and suggested independent coupon/TTV calibration–holdout strategy are recorded in the note.

## 2026-11-15 Jaechoon Kim effective thermal property/network papers
사용자 요청에 따라 Park et al.의 2025 IEEE Access 논문, 2025 ECTC 3D network 논문, 제시된 2026 topology-optimized cold plate 제목을 조사했다. 상세 facts, source URLs, full-text/abstract 확인 범위, method/validation separation/uncertainty 및 BEOL·TIM relevance는 `research_notes/Samsung HBM thermal modeling methods/network_and_effective_models.md`에 정리.
- 2025 IEEE Access DOI 10.1109/ACCESS.2025.3580727 저자 공개 전문 확인: six Samsung commercial Cu/FR4 substrate layers → 180 layer pieces, image/unit-cell ETNM (12 directional/diagonal paths) + CNN, 2D in-plane anisotropic ETC. Explicitly excludes via connections between layers. Steady Fourier conduction; FEM labels/material k inputs; not material-property identification.
- 전문에 실험(70×70 mm PCB, Peltier, IR/PI coating)과 상세 FEM 대조가 있으나 4 selected pieces의 profile check에 한정. Separate manufacturing/process-family holdout, uncertainty calibration, OOD/generalization evidence는 확정 불가. R² near 1 is chiefly simulation-reference agreement.
- 2025 ECTC DOI 10.1109/ECTC51687.2025.00271은 official SKKU abstract+conference listing only: 3D ETC network, 2D/3D CNN, detailed model error <1%, ~90% runtime reduction, Peltier validation claimed. Full paper unavailable; topology/test split details unknown.
- Exact 2026 “Addressing Thermal Crosstalk in AI Chips and Heterogeneous Packages with Topology-Optimized Cold Plates” record/DOI not independently located; method claims withheld pending primary source.
- 2022 antecedent DOI 10.1109/ACCESS.2022.3174882 full text checked; adds explicit test-layer split (~27%) and anisotropic x/y CNN, z volume-fraction model. Useful method lineage, but still FEM-generated labels, no independent material identification.
- Relevance: pattern-aware ETC extraction can inspire BEOL RVE surrogate only after size/interface physics and process geometry are modeled; TIM joint resistance needs separate BLT/pressure/surface/temperature measurements. Neither paper validates BEOL or TIM physics.

## 2026-11-15 Samsung HBM thermal modeling synthesis for IEDM layer/interface work
- Synthesized the three research notes into `reports/Samsung HBM thermal modeling methods.md`, separating author-reported claims from lab-specific inference and marking full-text versus abstract/metadata access per paper.
- Decision: methods are useful as workflow precedents, not transferable validation or numeric inputs. Adopt hierarchical detailed-to-effective layer modeling, explicit joint/interface resistance, compact network only after physical parameterization, and multi-location TTV validation with withheld conditions.
- Limitations: iTherm 2022 and ECTC 2023 joint paper are abstract/metadata plus IEEE HIR summary only; 2023 AP, 2024 custom HBM, and 2026 GPU server are abstract-level; 2025 ECTC is abstract-level. 2025 IEEE Access and 2022 IEEE Access are full-text accessible. Metrics (97%, 95.6%, 35%, 2.2/9.8%) are scoped to their own definitions/conditions and cannot be converted into IEDM layer k/R or steady-state temperature error.
- First concrete step: freeze and diff IEDM Fig.2(c) baseline versus current modified script at each layer/interface; then define one coupon measurement and blind TTV holdout. Cold-plate topology-optimization title was not independently confirmed in available notes and is not used as evidence.

## 2026-11-15 lid–coldplate TIM2 모델 경계 clarification
- 사용자의 지적: 실제 조립에서는 lid와 coldplate 사이에 보통 TIM2/접촉층이 필요하다. 맞지만, 이는 물리적 하드웨어 스택과 IEDM의 reduced thermal model을 구분해야 한다.
- 논문이 명시한 `convection on lid surface, h=30,000 W/m²K`는 lid 외부에서 냉각을 추상화한 경계조건이다. 인용된 문장만으로 coldplate solid 및 lid–coldplate TIM2를 명시적으로 모델링했다고 볼 수 없다. 따라서 원 논문 baseline 재현에서는 임의의 TIM2를 넣지 말고, 생략/등가화 여부를 미확인으로 표시한다. 실제 장치 예측에는 TIM2/contact resistance와 coldplate base를 별도 모델링하거나 검증된 등가 경계로 포함한다.
- 현재 `Run_008_Reference` 스크립트는 lid 3 mm 위에 TIM2=40 µm, k=5.2 W/mK를 추가하고 TIM2 상면에 h=30,000을 적용한다. 이는 원 논문의 direct-lid-surface boundary와 다른 후속 변형이다.
- 조건부 1D, 같은 기준면적 계산: TIM2 R''=t/k=7.69e-6 m²K/W; fluid film 1/h=3.33e-5 m²K/W; 직렬 합이면 h_eff≈24,375 W/m²K (접촉저항·coldplate spread 무시). 즉 해당 입력에서 TIM2는 film 저항의 약 23%를 더하므로 자동으로 무시할 수 없다. 면적이 다르면 이 단순 환산을 적용하지 않는다.
- 근거: IEDM paper excerpt (사용자 제공, convection boundary statement); IBM Research, “LID-integral cold plate topology integration, performance, and reliability” (TIM2를 제거할 수 있는 topology라고 명시), https://research.ibm.com/publications/lid-integral-cold-plate-topology-integration-performance-and-reliability--1 . 확인 2026-11-15. 이 구조는 인터페이스가 topology-dependent임을 보여주는 예이지 일반 TIM2 수치 근거는 아니다.

## 2026-11-15 IEDM layer property verification matrix
- Added `References/IEDM_layer_property_verification_matrix.md`: all 17 Fig.2(c) layers, the IEDM thickness/k values, comparable measured or published structure values, and a layer-specific detailed-simulation/experimental verification route.
- Key literature checks: HBM measurement reports memory-layer in-plane k=140±13 W/mK and polymer/solder bump-layer through-plane k≈2, not a direct replacement for IEDM sublayers; IEDM 2025 layer-resolved BEOL work reports 1–2 W/mK for many measured layers across 28–3 nm nodes; hybrid-bond interface experiment reports relative resistance versus microbump+underfill, not a universal k; 2026 Si/organic TTV publication gives broad material contrast Si≈150 vs organic substrate≈0.3–1.4 W/mK.
- Main audit flags, not conclusions of error: IEDM laminate k=13, uBump kz=19.28, TIM k=9.71, GPU FEOL k=7.9 and BSPDN k=83/71 lack a directly equivalent independent public measured value in the sources checked. Confirm layer definition, direction, area/reference planes, and whether interfaces are absorbed before assigning validity.
- Research priority: freeze current IEDM microbump stack as baseline; create a distinct modern hybrid-bond branch only after selecting a process family and recovering geometry. For RVE outputs record directional k_eff and joint R'', plus mesh/RVE convergence and a separate experimental holdout. Source access/limitations are itemized in the matrix.

## 2026-11-18 외부 Icepak 입력 보고서 v2 검토 및 핵심 출처 수정
- 사용자 제공 `C:\Users\user\Downloads\HBM_GPU_열해석_Icepak_입력자료_조사_보고서_출처표기_v2 (1).md`를 기존 IEDM layer matrix 및 공개 원문과 대조했다. 보고서는 1차 출처/공백을 많이 분리했고 HBM2 두께 합계 불일치, HBM4 공개 공백, 공정별 bump 차이를 스스로 표시한 점이 좋다. 그러나 “자료 지도”로는 유용해도, 현재 상태 그대로 HBM–GPU 한 구조의 Icepak 입력 확정표로 쓰기엔 부적합하다.
- 중대 정정: 보고서와 우리 기존 matrix/reference note가 사용한 Chalise & Cahill arXiv:2303.06785 HBM 3ω/X-ray 자료는 arXiv가 저자 요청 withdrawn 상태이며, X-ray tomography scale-bar 오류로 분석에 사용한 구조 길이가 잘못됐다고 명시한다. 공개 manuscript는 sample total 700µm, 개별 layer 120+3×80+150µm 및 4×65µm gap을 동시에 보고해 합계 770µm로 불일치. 따라서 die/gap 두께와 두께 이용해 추출된 k_eff(140, 2, 100/7) 및 density/volumetric quantities를 corrected source나 author confirmation 전까지 provisional only로 낮춰야 한다. 이 주의사항을 `References/IEDM_layer_property_verification_matrix.md`와 `References/HBM_microstructure_reference_values.md`에 반영.
- 보고서의 다른 유효한 정합: Micron HBM3E 공식 brief는 11×11×0.72mm, operating temperature (T_{OPER}=0–105°C)를 명시; 삼성 HBM3E 12H 공식 release는 7µm inter-chip gap 발표. 다만 (T_{OPER})는 보편 junction/throttle limit이 아니며 7µm를 NCF bulk thickness나 모든 HBM joint의 BLT로 동일시하지 않는다.
- 2024 Feng et al. chiplet 논문은 모델에서 TIM=5.2, bump composite=5 W/mK, bump layer=60µm, interposer=200µm를 사용하고 DOW5888(5.2)와 liquid metal(72) cooling test vehicle을 비교한다. 이는 실제 HBM product stack 측정값이 아니라 해당 2.5D chiplet test/model 조건. MFIT RVE abstraction의 0.1–0.5°C agreement는 detailed model과 abstracted model 간 수치 일치 검증이며 실물 실험/물성 검증이 아님.
- 추가 해석 주의: review-derived hybrid bonding, underfill composite, power/temperature figures는 각 원 논문/제품·정의·test condition과 연결 전에는 secondary evidence. 다양한 generation/process의 숫자를 하나의 synthetic HBM stack에 섞지 말 것. 모델 목적별로 (1) IEDM reproduction stack, (2) specific commercial HBM process stack을 분리할 것.
- 핵심 결론: 사용자 목표(현실과 맞닿은 model) 기준, 자료를 더 많이 쌓는 것보다 먼저 target stack/process를 고정하고, geometry/property/source provenance와 interface reference planes를 일관되게 정의해야 한다. 자세한 대화 검토는 2026-11-18 handoff에 기록.

## 2026-11-18 모델 대상 선정: 상용 HBM3/HBM4
- 연구 기준을 IEDM 단일 모델 재현에서 현대 상용 HBM 구조로 확장하되, HBM3와 HBM4를 서로 다른 표준/세대의 독립 패키지 모델로 구성하기로 사용자와 합의. 구세대 HBM2 구조값을 두 모델의 기하 기준으로 섞지 않는다.
- 조사한 표준 식별자: HBM3는 JESD238B.01 (2025-04 revision); HBM4는 JESD270-4 (2025). 확인 가능한 표준 추출본에서 HBM3 4/8/12-high package height nominal 720 µm (695–745 µm), 16-high는 TBD로 표기. HBM4는 4/8/12/16-high의 device height nominal 775 µm (750–800 µm)로 제시된 extract를 확인. 공개 JESD 본문은 표준 문서 복제 사이트에서 확인한 값이므로, 정식 보유본과의 revision/footnote 대조를 거쳐 모델 입력으로 동결한다.
- 중요한 범위: JEDEC는 제품 호환성/전기 인터페이스/외형 등 표준화 항목을 제약하지만, 본 연구에 필요한 모든 DRAM die, base die, TSV, BEOL, NCF/MR-MUF, joint/contact의 열전도도·세부 미세구조를 정해주지는 않는다. 따라서 표준 외형만으로 “실제 상용 내부 열모델”이 완성되는 것은 아니다.
- 모델 원칙: HBM3와 HBM4 각각에 대해 표준 envelope/stack count/footprint를 고정하고, 벤더 공개자료로 bonding family 및 세부 형상을 특정할 수 있는 경우 그 variant를 별도 가지로 정의한다. 세부 열물성이 공개되지 않으면 물성 범위/민감도 또는 RVE 추출 대상으로 남기고, 표준값처럼 쓰지 않는다. 동일 GPU/냉각/비교조건 아래 generation별 thermal response를 비교한다.
- 다음 임계 작업: 사용자의 JEDEC 보유본에서 HBM3/4의 device dimension, height notes, footprint/bump map, stack definition, revision을 대조해 입력표 작성; 이어 타깃을 예컨대 HBM3 12-Hi 및 HBM4 12-Hi/16-Hi 중 비교 가능한 구성을 정하고, 공식 벤더 공정정보와 미공개 입력을 분리한다. 파일 내보내기 전 온도·전력 운전 조건을 각 모델 시나리오로 명시한다.
- 온라인 확인 출처: [JESD238B.01 document listing](https://store.accuristech.com/standards/jedec-jesd238b-01?product_id=3017543), [HBM3 JESD238B.01 copy](https://img.antpedia.com/standard/files/pdfs_ora/20250603/JEDEC%20JESD238B.01-2025.pdf), [JESD270-4 HBM4 copy](https://img.antpedia.com/standard/files/pdfs_ora/20250520/JEDEC%20JESD270-4-2025.pdf). JEDEC official catalog blocked automated access; user-provided licensed standard remains source of record.

## 2026-11-18 상용 HBM3/HBM4 모델 기준선 보고서
- 사용자가 상용 모델을 우선하고 HBM3와 HBM4를 다루기로 결정함에 따라, 목표 구조 결정·JEDEC에서 고정 가능한 형상·비표준 열물성 공백·모델/검증 순서를 정리한 `05_Reports/상용_HBM3_HBM4_열모델_기준선_보고서.md` 작성.
- 표준 추출본 기준 잠정 치수: HBM3 JESD238B.01 4/8/12-Hi 720µm nominal (695–745µm), 16-Hi TBD; HBM4 JESD270-4 4/8/12/16-Hi 775µm nominal (750–800µm). 공식 JEDEC 원문과 사용자 보유 표준본의 페이지/주석 대조 전까지 provisional.
- 보고서는 standard envelope와 내부 열물성을 분리하고, 실제 공정 variant 및 공통 GPU·cooling 조건을 선택한 후 상세 RVE, Icepak 등가화 비교, 독립 coupon/TTV validation 순서로 진행하도록 제안. 시뮬레이션 자체는 실행하지 않음.

## 2026-11-18 HBM3/HBM4 기준선 보고서 Word본
- Markdown 기준선 보고서를 Word 파일 `05_Reports/상용_HBM3_HBM4_열모델_기준선_보고서.docx`로 변환했다. 표와 외부 출처 하이퍼링크를 포함하며 표 너비를 A4 본문 폭에 맞췄다.
- DOCX zip/XML 무결성, 텍스트 추출, 표 1개 및 외부 링크 5개를 확인했다. 시각 렌더링은 로컬 LibreOffice 미설치/실행 불가 및 Word COM 사용 불가로 수행하지 못했다. LibreOffice wrapper는 Windows AF_UNIX 부재 및 임시 프로필 권한에서 실패했다.

## 2026-11-18 HBM3/HBM4 geometry and packaging source audit
- Added `research_notes/HBM3 HBM4 참고문헌 보강/geometry_process.md` with source-by-source geometry/process evidence, exact claim locations where available, confidence and gaps. Scope was limited to stack geometry, bonding/TSV and package/interface dimensions.
- Key correction: report's 30/37/55 µm figures are not interchangeable. 30 µm traces to SK hynix HBM3 12-layer GTC 2022 vendor talk (middle die thinning); 37 µm MI300X-specific public primary evidence not found; Samsung patent KR20240087977A has illustrative 8H ~55 µm, 12H ~38 µm, 16H ~27 µm, and also uses ~55 µm as a thicker spacer die among thinner layers. Patent embodiments do not establish shipped-product geometry.
- HBM3 standard text located (JESD238A Table 96): 4/8/12-high package Z 695/720/745 µm, 16-high TBD in that revision. Current JESD238B.01 mirror located, but current Table 96 not fully extracted; verify against user's licensed revision.
- HBM4 JESD270-4 Table 111 values were found via public Synopsys deck reproduction: nominal Z 775 µm (750–800) for 4/8/12/16-high; X depends on density (24Gb: 12.775 nominal, 32Gb: 14.175 nominal), Y nominal 10.975 mm. “High” counts memory dies and base/interface die may be additional. Verify exact values/notes in official copy before freezing.
- Product/process evidence: Samsung official HBM3E 12H release: TC-NCF, same height spec as 8H, 7 µm “chip gap” (do not equate with cured neat NCF BLT); Micron HBM3E official product brief gives 11×11×0.72 mm, but catalog product data gives 10.98×10.98×0.78 mm for a particular part; SK official HBM4 page confirms Advanced MR-MUF / logic foundry base die / up to 16Hi. Samsung ISSCC 2026 press kit Paper 15.6 confirms 12 DRAM dies, 6th-gen 10nm-class core and 4nm logic base die but no physical cross-section details.
- Conflict unresolved: HBM4 16Hi die/gap estimates differ (2025 FMS secondary roadmap: gap ~5 µm and core die 20–25 µm; Hot Chips 2026 coverage: ~50 µm and half-gap; other report says ~30 µm). No original complete vendor deck found; exclude these from baseline pending source resolution.
- Next: obtain user's licensed JESD238B.01/JESD270-4 (and amendments) and original vendor slide/teardown material; select one exact vendor + generation + stack count before assigning internal dimensions. Do not use the withdrawn HBM2 thermal-property paper or stack arithmetic as validation truth.

## 2026-11-18 HBM3/HBM4 thermal property citation gap research
- Added detailed source notes at `research_notes/HBM3 HBM4 참고문헌 보강/thermal_properties.md` for directional/effective k, interface R'', geometry, process microstructure, RVE/coupon methods, actual validation, and report citation downgrades.
- Primary evidence added: SK hynix IEDM 2023 handout compares HBM2E 8-Hi TC-NCF vs MR-MUF (gap-fill k listed 0.3 vs 0.7–2.0 W/mK; relative stack R 1 vs 0.5–0.64; thermal bump area <10% vs ~20%+); SK hynix ECTC 2023 paper measures 14°C lower average DRAM Tj for MR-MUF in its 8-Hi proxy at IDD4, 2.0Gbps, 1.26V, and gives 15µm chip gap / 720µm package height. These are process/vehicle-specific, and gap-fill k is not a standalone validation of commercial compound formulation.
- Additional primary benchmarks: IBM measured microbump+underfill R''=8.0/15.5/19.0 °C·mm²/W at 50/71/100µm pitch (25µm diameter, 16.1µm high); Oprins ITHERM 2020 experimental W2W hybrid-bond interface characterization; Amkor 60-BD TTV shows TIM assembled resistance depends on BLT/contact/void state; IEDM 2025 layer-resolved BEOL measurements report 1–2 W/mK for many layers across six 28–3nm chips.
- Current commercial gap: Samsung ISSCC 2026 confirms 12Hi HBM4 with 1c DRAM / 4nm base die, and official Samsung HBM4 release reports comparative thermal claims, but public material does not disclose internal thermal k/R''. SK hynix official HBM4 release says Advanced MR-MUF but likewise no detailed layer-property deck. A Samsung-coauthored ECTC 2026 abstract describes HCB/TCB HBM test vehicles and experimental server-level validation, but numerical data/calibration split require full text.
- Method distinction reiterated: MFIT detailed-vs-homogenized agreement is numerical reduction verification, not experimental validation. iTherm 2022 cookie model and “97%” need primary full-text definitions/reference planes before reuse.
- Corrected/downgraded report items identified: withdrawn Chalise & Cahill HBM2 values excluded from calibration truth; review-derived numbers must trace original papers; vendor heat-dissipation percentages remain vendor claims; operating temperature is not universal Tj limit; microbump/hybrid-bond R'' values require geometry/reference planes; simulation inputs remain model-specific, not measured product values.
- No Icepak simulation or experimental work performed. Next: obtain iTherm 2022 and ECTC 2026 full papers; specify target HBM3 (vendor/process) and HBM4 (vendor/process) branches; create source/provenance table without filling proprietary gaps with invented nominals.

## 2026-11-18 Icepak 입력자료 보고서 출처 보강본
- 사용자가 제공한 `C:\Users\user\Downloads\HBM_GPU_열해석_Icepak_입력자료_조사_보고서_출처표기_v2.md`를 검토하고, 원본은 그대로 두고 프로젝트 보고서 폴더에 출처 보강본 `05_Reports\HBM_GPU_Icepak_입력자료_보고서_출처보강_v3.md`를 작성했다.
- 본문 말미에 Samsung/SK hynix IEDM·ISSCC·공식 자료, iTherm 2022 측정 기반 모델, IEDM 2025 BEOL metrology, HBM power 측정 preprint, Micron HBM3E 제품 사양, chiplet TIM 시험사례, GPU 공식 datasheet를 claim-by-claim로 매핑했다. 각 출처가 실제로 뒷받침하는 범위와 모델 입력으로 전용할 때의 제한을 표기했다.
- 우선 정정: Chalise & Cahill arXiv:2303.06785는 철회 자료이므로 그 HBM2 geometry와 140/2/100/7 W/m·K는 교정/저자 확인 전까지 검증값으로 쓰지 않는다. HBM3E vendor 발표의 7µm gap 및 40% thinning은 각 제조사/제품 주장이지 보편 BLT/절대 die 두께가 아니다. HBM4 ISSCC 자료는 아키텍처 근거이며 층별 열물성 자료가 아니다.
- 공개 1차 문헌을 추가해도 HBM3/4의 제품별 절대 die 두께, die별 TSV/BEOL 열물성, 스택별 전력지도 등은 확정되지 않았다. 보고서는 빈칸을 추정치로 메우지 않고 unresolved로 유지한다. 현재 파일의 [42] HBM power 연구는 2026 arXiv preprint로 peer review 전이며, 그 248W는 특정 H200 3대의 전체 HBM memory subsystem workload 측정이지 stack당 값이 아니다.
- 검토 범위는 공개 출처 및 보고서 인용 대조이며, 사용자의 보유 JEDEC 정식본 대조와 iTherm/IEDM 전문 원문 접근은 아직 필요하다. 다음 단계는 상용 HBM3/HBM4 기준선 보고서와 이 출처 보강본을 통합해 claim/provenance 표를 만들고, JEDEC 정식본 및 특정 vendor/process를 동결하는 것.

## 2026-11-18 추가 열물성 출처: 접합부 및 TIM 실측
- 추가 노트 `research_notes/HBM3 HBM4 참고문헌 보강/thermal_properties.md`를 검토하고, 요약을 출처 보강 보고서 v3에 반영했다.
- 추가 핵심 근거: SK hynix 저자 ECTC 2023의 특정 8-Hi proxy에서 MR-MUF/TC-NCF 평균 DRAM Tj 14°C 차이(2.0Gbps, IDD4, 1.26VDD; 비교 결과이지 bulk k 아님); IBM 2012 마이크로범프+underfill test vehicle의 pitch별 joint R''; Amkor lidded FCBGA TTV에서 TIM BLT와 contact resistance를 분리하는 방법; Samsung/SK hynix 제품 세대 개선율은 시험 정의가 제한된 vendor-level claim으로 구분.
- 상용 HBM3/4 물성 입력으로 수치 전용하지 않고, 비교/방법/검증 설계 근거로 추가했다. 자세한 claim scope와 DOI/URL은 `05_Reports/HBM_GPU_Icepak_입력자료_보고서_출처보강_v3.md`의 보충 절 및 참고문헌 [46]–[49] 참조.

## 2026-11-18 첨부 출처URL v3 Word 대조 검토본
- 사용자가 제공한 `C:\Users\user\Downloads\HBM_GPU_열해석_Icepak_입력자료_조사_보고서_출처URL_v3.docx`(84 paragraphs, 8 tables)를 기존 출처 보강 자료와 공개 1차/공식 자료에 대조해 `05_Reports\HBM_GPU_열해석_자료대조_정확성검토_2026-11-18.docx`로 정리했다. Downloads 원본은 수정하지 않았다.
- 사용자 지시에 따라 결과 Word에는 HBM3 이전 세대 관련 본문·수치·문헌을 넣지 않았다. 검토 문서는 v3의 개선점, 조건과 정의가 섞인 전력/온도/geometry/k 입력을 지적하고, evidence type/model status 구분, HBM3/HBM4 분리 variant 및 다음 입력 기준을 담는다.
- ECTC 2023 원문에서 논문 제목/시편은 HBM3 8Hi proxy이며, MR-MUF가 동일 DRAM IDD4 조건의 TC-NCF보다 평균 Tj 14°C 낮은 결과임을 확인했다(2.0Gbps, VDD 1.26V). 이는 특정 구조의 시스템 비교이지 MUF k 측정값이 아니다. IEDM 2025 BEOL 1–2 W/m·K는 6개 28–3nm 공정 chip의 대부분 층에 대한 effective k 측정으로, 특정 HBM stack 측정이 아니다. iTherm 2022 초록의 97% metric definition remains unresolved.
- 문서에는 16 hyperlinks와 5 tables가 포함된다. DOCX 구조/텍스트를 확인했고 HBM2 string absence verified. 시각 QA 미완료: bundled LibreOffice renderer could not find soffice; Word application window was minimized and CUA could not inspect it. Must disclose this limitation; do not describe layout as visually verified.
- Next: if user wants further finalization, review the Word in an active visible Word window or render using an available supported Word/LibreOffice renderer; confirm licensed JEDEC dimensions/revisions before freezing model geometry.

## 2026-11-18 HBM/GPU Icepak 공개 입력자료 조사 보고서
- 사용자의 최신 요청에 따라 앞선 “정확성 검토”와 별도로, Icepak에서 HBM/GPU 구조를 구성하는 데 쓰일 공개 geometry·power·directional thermal conductivity 자료를 새 보고서로 정리했다. 사용자 명시 지시에 따라 HBM2 관련 내용/값/출처는 새 산출물에서 제외했다.
- Word 보고서와 Markdown 원본: `05_Reports/HBM_GPU_Icepak_구조_발열_열물성_공개자료_조사_2026-11-18.docx`, `.md`; 세부 출처 register: `research_notes/HBM GPU Icepak 입력자료 조사/source_register.md`; 보고서 작업본: `reports/HBM GPU Icepak 입력자료 조사/`.
- 보고서 범위: HBM3/HBM4 package envelope, HBM3 proxy cross-section 및 bonding-process evidence, AMD MI300X/NVIDIA H100 product-level system examples, IEDM 2025 18-layer thickness/kx-ky/kz table, BEOL layer-resolved measurement, IBM microbump R'' measurement, ECTC HBM3 Tj comparison, hybrid-bond/TIM test-vehicle methods, GPU/HBM power inputs, HTC/coldplate modeling choices, Icepak setup order and publicly unavailable inputs.
- 핵심 구분: IEDM layer values는 논문 열모델 입력이지 제품별 독립 실측값이 아니다. ECTC의 14°C는 HBM3 proxy 구조/조건 간 온도 차이지 MUF k 측정이 아니다. GPU TBP/TDP는 compute-die W가 아니다. JEDEC geometry는 내부 die별 k/두께를 정하지 않는다.
- DOCX 구조 검사: 9 tables, 18 body rows in IEDM layer table, 19 source URLs; text extracted and checked for replacement characters and excluded-generation token (0 occurrences). Packaged renderer failed because `soffice.exe` is unavailable; page-by-page visual QA remains incomplete and is not claimed.
- TODO.md는 저장소 루트에서 찾지 못했으며 현재 요청과 관계없는 기존 자료는 수정하지 않았다.
- Next: user can select a target commercial branch (HBM3 vendor/process and stack count; HBM4 vendor/process and count); compare JEDEC licensed copy notes; then create exact CAD dimensions and explicit-vs-effective property assignment register. Do not start simulation or claim product-specific validation until those unknowns are closed.

## 2026-11-18 SK hynix 5-stage HBM thermal roadmap supplement
- 사용자가 제공한 roadmap JSON을 구조/물성 참고자료로 이전 보고서에 추가했다. Stage 4 입력 후보는 12-high, chip 35 µm, uBump pitch 20 µm, C2C BLT 13 µm, normalized R=0.68이며 MUF k는 미제공이다. Stage 3의 1.1 W/m·K를 Stage 4에 전용하지 않는다.
- 세대 판정: Stage 4는 12-high package scenario와 부합하지만 HBM3 전용으로 확정할 수 없다. SK hynix는 HBM3 12-layer를 2023년 발표했고 이후 HBM3E 12-layer도 발표했으며, HBM4에도 12-high 구성이 존재한다. 따라서 현재 사용 가능한 이름은 “Stage 4 12-high roadmap scenario”; HBM3 12Hi 모델에는 잠정 geometry proxy로 사용 가능하나 HBM3E/HBM4와 동일시하지 않는다.
- 정규화 저항 산술: 공통 기준/정의라는 조건에서 Stage 4 R/R1=0.68, 즉 기준 Stage 1 대비 32% 감소. Stage 1의 absolute K/W, reference area/planes, test/power/cooling condition 없이는 absolute Rth 또는 R''를 계산할 수 없다. 여러 변수 동시 변경이므로 효과를 단일 변수에 귀속할 수 없다.
- 정확히 일치하는 SK hynix 원본 slide/PDF/page와 stage label, normalized Rth definition은 이번 공개검색에서 특정하지 못했다. 사용자 제공값을 roadmap table로 반영하되 provenance incomplete로 기록. SK hynix official product records: 12-layer HBM3 (https://news.skhynix.com/en/sk-hynix-develops-industrys-first-12-layer-hbm3/); 12-layer HBM3E (https://news.skhynix.com/en/sk-hynix-begins-volume-production-of-the-world-first-12-layer-hbm3e/); HBM4 dimension extract https://www.huwin.co.kr/doc/2_synopsys_trend_huwin_public.pdf.
- Word/Markdown 보고서와 source register에 반영 완료. 보고서에 Stage 1–5 표를 추가하고 HBM3/HBM4 mapping limits, missing MUF k, relative-vs-absolute resistance, confounded variables를 명시했다. DOCX integrity/text structure check passed: 10 tables, IEDM layer table 18 data rows, roadmap table 5 data rows, excluded-generation token absent, no replacement characters, ZIP package valid. Visual render remains unavailable because `soffice.exe` is absent.

## 2026-11-18 Stage 4 MUF k scenario update
- 사용자 지시에 따라 Stage 4 MUF 열전도도 입력을 1.1 W/m·K로 설정했다. 이는 roadmap Stage 3의 값을 Stage 4에 적용하는 모델링 가정으로 표기하며, Stage 4 자체의 공개 측정값인 것처럼 표현하지 않는다.
- 보고서 Word/Markdown 및 source register 업데이트 완료. Stage 4 12-high scenario의 geometry/property deck에는 35 µm die, 20 µm uBump pitch, 13 µm C2C BLT, k_MUF=1.1 W/m·K (Stage 3 value carried over assumption), normalized R=0.68이 들어간다.
- 이 업데이트는 문서 입력만 변경했으며 Icepak simulation은 실행하지 않았다. DOCX 구조 검증 통과: 10 tables, roadmap 5 data rows, Stage 4 1.1* present, stated carry-over assumption present, excluded-generation token absent, replacement characters absent, ZIP package valid; project copy and report working copy hashes match. Visual render unavailable because `soffice.exe` is absent.

## 2026-11-18 lid 필요성·사용조건 문헌조사
- 사용자가 공유한 AI 대화 텍스트(첨부 경로: `C:\Users\user\.codex\attachments\7fe35e83-59ec-489e-9633-eb1d3085cc3a\붙여넣은 텍스트.txt`)를 문맥 자료로 검토. 목표는 특정 패키지에서 lid가 언제 성능/운전한계상 필요한지, 언제 생략 가능한지를 냉각강도·전력 조건에 따른 설계 guidance로 제시하는 것.
- 가장 직접적인 근거: Wei et al., ITHERM 2019, DOI 10.1109/ITHERM.2019.8757402. 2.5D Si-interposer의 2×8×8 mm² heater/sensor die를 lidded/lidless로 제작·측정하고, 0.3 mm Cu lid, TIM k=1.9 W/mK·target BLT 80 µm 사용. lid/TIM/유량 DOE는 flow rate별 625 simulation이며 lid thickness 0.05–1 mm, lid k 20–600 W/mK를 sweep. 저자들은 lidless 대비 lidded logic thermal resistance 2.5–3배, 차이의 주원인으로 TIM을 지목; lid thickness 영향은 TIM k<4 W/mK에서 거의 미미. 본 연구의 가장 유사한 benchmark이나 GPU/HBM·HTC regime map은 아님. DOE 표의 TIM thickness max가 추출본에 “400 mm”로 표시되어 본문/그림과 불일치하므로 숫자를 인용하지 않고 원문 시각 확인 대기.
- 후속 Wei et al., Applied Thermal Engineering 164 (2020) 114535, DOI 10.1016/j.applthermaleng.2019.114535. 같은 계열의 2.5D dual-die direct liquid jet test에서 50 W active die 및 300–1000 ml/min 조건을 비교. 논문 Table 3의 lidded/lidless normalized total R은 각각 0.85/0.47, 0.68/0.26 cm²K/W(300, 1000 ml/min); 추가 lid+TIM R'' 약 0.45 cm²K/W 추정. 열적 coupling은 lidded에서 더 크고, 유량 증가로 대류 저항이 낮아질수록 TIM/lid 전도부의 상대 기여가 커진다고 설명. 여기서도 시험 cooler는 bare die direct jet을 허용해 lidless가 유리한 특정 실험 구성.
- 체계적 분석 선례: Wakil, Microelectronics Reliability 46 (2006), DOI 10.1016/j.microrel.2005.01.007. IBM SLC package의 실험+FloTHERM/JEDEC 풍동으로 lid thickness/interface resistance, package size/airflow를 다룸. 초록은 heat sink 없는 경우 lid가 더 나을 수 있고, heatsink와 함께선 interface/lid design/비교기준에 따라 우열이 달라진다고 명시. full text 미확인이라 구체 수치·변수범위 미기록.
- 설계 guidance 선례: Huang & Gektin, “Lidded vs. Lidless: A Thermal Study,” ASME InterPACK 2018, DOI 10.1115/IPACK2018-8294. 초록상 analytical sensitivity of thermal spreading resistance 및 Rja를 lidded/lidless 변수에 대해 분석하고 guidance를 제시. 공개 초록만 확인하여 모델/수치/변수범위는 미확정.
- 2.5D parametric guideline 선례: Hong et al., ECTC 2018, DOI 10.1109/ECTC.2018.00108. lid thickness, lid attach area, interposer area 등 geometry parametric study. 초록은 열저항 영향인자로 EMC coverage, fan speed, TIM conductivity 등을 제시하고 warpage와 thermal management를 함께 다룸. 리드 선택 regime map은 아니지만 geometry DOE 방법의 선례.
- GPU/HBM 고전력 liquid-cooling 관련 근접 선례: Lin et al., EPTC 2024, “High-Thermal-conductivity Dummy Die and Finned Lid for Enhanced Liquid Cooling of 2.5D ICs,” DOI 10.1109/EPTC62800.2024.10909892. 초록은 HTC dummy die와 대형 finned Cu lid로 effective cooling area를 늘려, 같은 조건에서 allowable GPU power를 1200W에서 1700W로 높였다고 주장. HBM 포함 2.5D/liquid cooling 직접 관련성이 높지만 enhanced architecture를 추가한 비교이며 lid/no-lid 선택 경계나 단순 lid thickness sweep은 아님; conference abstract 수준에서 검토.
- 보조 산업 자료: Amkor 2020 공개 교육자료는 비균일 power일수록 두꺼운 lid가 이득일 수 있고, lid 온도 균일성이 heatsink 효율/유효 접촉면적과 연관됨을 그림으로 설명. 연구 논문/정량 validation이 아닌 vendor 교육자료로 등급 제한.
- 잠정 문헌 결론: (i) lid 유무의 우열은 보편적인 “액냉이면 lidless” 법칙이 아니라 die 크기/열원 분포, TIM1/TIM2 접촉저항, 실제 냉각 접촉면적, coldplate/jet 분포, mechanical/contact 조건에 의존한다. (ii) 직접 2.5D liquid-jet 비교와 lid-thickness/TIM DOE, package-size/airflow 기반 분석, 2.5D geometry guideline, 고전력 2.5D liquid-cooling finned-lid 사례는 각각 존재한다. (iii) 이번 탐색에서는 최신 GPU/HBM에 대해 동일 coldplate/contact geometry 아래 lid/lidless × HTC × die power를 통합한 공개 regime map을 찾지 못했다. 이는 문헌 검색 범위 내 잠정 연구 공백이며 부재 증명 아님.
- 연구 해석상 주의: `R_lid+TIM` 곡선과 `R_conv` 곡선이 서로 교차하는 지점 자체가 일반적인 최적 두께/선택 경계라는 보장은 없다. 비균일 3D 열유속에서는 경로가 결합되며 총 성능은 직접 계산한 `R_j-to-coolant=(Tj−Tbulk)/P`, peak/mean 온도 및 냉각면 열유속 분포로 판단해야 한다. lid uniformity는 하나의 `Tmax−Tmin` 기준만으로 “거의 균일”이라 부르지 말고 지정된 면과 기준(예: normalized spread, area-weighted standard deviation, hotspot-to-area-mean)을 명시해야 한다.
- 출처(열람일 2026-11-18): [Wei ITHERM 2019 PDF](https://s-pack.org/wp-content/uploads/2022/12/Thermal-Analysis-of-Polymer-3D-Printed-Jet-Impingement-Coolers-for-High-Performance-2.5-D-Si-Interposer-Packages.pdf); [Wei ATE 2020 PDF](https://s-pack.org/wp-content/uploads/2022/12/Experimental-and-numerical-investigation-of-direct-liquid-jet-impinging-cooling-using-3D-printed-manifolds-on-lidded-and-lidless-packages-for-2.5D-integrated-systems.pdf); [Wakil 2006 DOI](https://doi.org/10.1016/j.microrel.2005.01.007); [Huang & Gektin 2018 DOI](https://doi.org/10.1115/IPACK2018-8294); [Hong et al. ECTC 2018 DOI](https://doi.org/10.1109/ECTC.2018.00108); [Lin et al. EPTC 2024 DOI](https://doi.org/10.1109/EPTC62800.2024.10909892); [Hisada & Yamada JIEP 2014](https://doi.org/10.5104/jiepeng.7.114); [AMD lidded/lidless design guidance](https://docs.amd.com/r/en-US/xapp1377-heatsinks-thermal/Lidded-vs.-Lidless-Devices).
- 조사 범위는 공개 검색 결과/원문 접근 가능한 논문 전문·초록 및 공식 문서. “문헌이 없다”는 확정은 하지 않음. 다음 문헌 작업은 Huang/Wakil full text 확보 여부와 Galloway/Kanuparthi/Amkor 실험·모델 비교 세부를 확인하는 것.

## 2026-11-19 DLC 12-high H×lid 격자 sim + Origin 플롯
- B200 12-high DLC 모델(2 GPU 414W + 8 HBM 30W, 총 1068W 가정; DLC h=H_TOP, ambient 45°C, laminate lid 75×75, TIM2 제거, 12-high HBM 775µm)로 **H_TOP × lid두께 3×5=15셀** 2D 격자를 원격 셔틀에서 전부 solve 완료. 셀 dir `Runs\B200_H<h>_LID<um>um`, 각 `Export\object_temperatures.csv`. peak 정의: GPU=group∈{gpu,src_gpu} Tmax 최대, HBM=group∈{base,dram,src_base} Tmax 최대.
- 결과(°C). GPU_peak 매트릭스(행 lid[mm], 열 H[W/m²K]):
  - lid0.5: H5000 155.68 / H15000 102.55 / H50000 78.67
  - lid1.0: 145.86 / 100.13 / 78.70
  - lid2.0: 135.18 / 97.36 / 79.08
  - lid4.0: 126.23 / 94.95 / 80.23
  - lid8.0: 121.44 / 94.11 / 82.64
  - HBM_peak: H5000 134.9→130.5, H15000 102.2→104.5, H50000 90.7→94.9 (lid 0.5→8mm).
- Regime 해석: **약냉(H5000)=GPU 병목**이고 두꺼운 lid가 GPU peak를 낮춤(스프레딩→유효 대류면 확대). **강냉(H50000)=HBM 병목**이고 두꺼운 lid가 오히려 해로움(R_lid+TIM 추가, 대류저항 이미 작음). **H15000=GPU≈HBM 균형**(crossover). 즉 lid 유불리가 냉각강도 regime에 따라 뒤집히는 경계가 데이터로 확인됨. 전력은 die당 2W 고정 가정이므로 die-power 축은 아직 미탐색.
- 플롯: `261117 김성주 교수님 미팅\261117_Heat spreader.opju`에 **기존 자료를 건드리지 않고 새 워크시트 `DLC_HxLID` + 새 그래프 `DLC_TempGPUHBM` 추가**. 포맷은 기존 `TempGPUHBM` 복제로 상속(GPU 검정/HBM 빨강, X=lid두께, Y=peak온도, H는 선종류로 구분). 산출물: 같은 폴더에 `DLC_TempGPUHBM_2026-11-19.png`, `DLC_grid_summary_2026-11-19.txt`. opju 백업 `_BACKUP_2026-11-19.opju` 및 `_autobak_20261119_040424.opju`. 그래프의 y=90°C 수평선은 원본 템플릿에서 상속된 참조선(제거 가능).
- 주의/한계: y축은 실데이터로 자동 재스케일(기존 80–120 범위 초과). 전력은 가정값, die-power sweep 미실시. 격자 자동회수 poller는 단일run 잔여 done파일을 오인해 조기종료 → grid CSV는 수동 scp로 회수(매칭 버그, 결과엔 영향 없음).
- Figure draft 번들: `04_Figures/Draft/P10_B200_DLC_HxLID_grid/` (png/svg + cell별 CSV + plot 스크립트 + README). 2패널 — (a) lid두께별 GPU/HBM peak(H별 선종류), (b) package-peak=max(GPU,HBM) H×lid 히트맵에 limiter(G/H) 표기. 두 sweep(두께·H) 모두 포함. 데이터는 object_temperatures.csv 15셀 peak 임베드.

## 2026-11-19 DLC 격자 확장 42셀 완료 + H별 두께 그래프 + 엑셀 시트
- 격자를 **6 H × 7 lid = 42셀**로 확장 완료(H에 1000/10000/30000 추가, lid에 12·16 mm 추가). 원격 셔틀에서 전부 solve, `Runs\grid_HxLID.csv` 42행 회수. skip-if-done으로 기존 15셀 재사용. (중간에 H30000_LID0500이 build↔solve 사이라 일시적으로 멈춘 것처럼 보였으나 정상 진행이었고 완주함.)
- **핵심 결과 — regime crossover 정량화**: package-peak(=max(GPU,HBM)) 최소가 되는 **최적 lid 두께가 냉각 강해질수록 얇아짐**: H1000→8mm, H5000→4mm, H10000→2mm, H15000→1mm, H30000·H50000→0.5mm. 약냉=GPU 병목(두꺼운 lid가 스프레딩으로 유효 대류면↑ → GPU peak↓), 강냉=HBM 병목(대류저항 이미 작음, 두꺼운 lid는 R_lid만 추가 → HBM peak↑). limiter가 map 위에서 G↔H로 뒤집히는 경계 확인.
- 산출물(번들 `04_Figures/Draft/P10_B200_DLC_HxLID_grid/`, 옛 15셀 png/svg/csv/script 제거): `grid_HxLID.csv`(42행), `fig1_peak_vs_thickness_perH`(GPU·HBM peak vs 두께, H별 곡선, log-x), `fig2_smallmultiples_perH`(H별 패널 6개, GPU/HBM/package + 최적 lid ○ 표기), `fig3_packagepeak_heatmap`(H×lid, 열별 최적 lid 녹색박스 + G/H limiter), `plot_dlc_grid_42.py`.
- **엑셀**: `B200_DLC_HxLID_grid_42cells_2026-11-19.xlsx` — 시트 Conditions / Power(die당 발열량 상세: GPU die 414W=BSPDN 207+BEOL 207, ×2=828; HBM stack 30W=base 6(PHY4+TSV2)+DRAM 2×12=24, ×8=240; 총 1068W, 전부 SUM/곱 수식) / Grid(42행, package_peak=MAX·limiter=IF 수식) / GPU_matrix·HBM_matrix(lid×H 표 + 네이티브 라인차트, H별 두께곡선). 주의: 로컬에 LibreOffice 없어 자동 재계산 미실시, 수식은 Excel 표준함수(MAX/IF/SUM/곱)만 사용해 열람 시 자동계산.
- 한계: DRAM die 전력 2W 고정 가정 유지(die-power 축 미탐색). R_lid·R_conv 교차가 비균일 3D 플럭스에서 반드시 최적 보장은 아님 — 직접 peak로 판단(본 결과가 그 직접 peak).

## 2026-11-24 저항 모델링 전환(a) + heat-spreader 면적×h sweep 준비
- 교수님 과제: lid trade-off를 "Tmax 저하 vs 전체 열저항 증가"로, 상단경로(TIM1→Lid→(TIM2)→convection)를 3D 저항망으로 모델링·검증. 앞으로 저항 추출은 (a) **면적평균 면온도 + BC 열유속** 방식으로 통일(핫컬럼 1점-라인 ΔT는 국소구배 진단용이지 층 열저항 정의로는 비표준 — ASTM D5470/JESD51/Yovanovich spreading은 면적평균·소스평균 정의).
- **산출물은 2갈래**: ① 온도(peak) 그래프=기존 체적 Tmax(완료), ② 저항 그래프=신규 면적평균(R_jc 및 R_TIM1/R_lid,1D/R_spreading/R_conv 분해). 축이 달라(°C vs K/W) 한 그래프 불가.
- **post_resistance.py**(신규): solve된 .aedt 열어 각 층 face의 **면적평균 온도**를 footprint(GPU 다이, HBM base, 인터포저 active, lid 전체, laminate)별로 ExportOnGrid+평균으로 추출, BC 에너지밸런스로 Q_top/Q_bot 산정(Q_top=h_top·A_lidtop·(T̄_lidtop−45)). **원격은 추출만**, 저항 산정·플롯은 로컬(정의 반복 안전). 재solve 없음.
- **run_b200_resistance_post.ps1 / RUN_RESISTANCE_POST.bat**: 기존 42셀 전부 post-only 재처리 → `Runs\resistance_raw_grid.csv`(셀당 1행 wide). skip-if-done.
- **모델 파라미터화**: `LID_SIDE`(중앙정렬 정사각 lid 변) 노브 추가, `LID_W,LID_H=LID_SIDE,LID_SIDE`. 기본 75=laminate 전체(기존과 동일, geometry 검증). 60(중앙60×60)·120(오버행, x=-22.5) 빌드 OK 확인.
- **run_b200_area_hsweep.ps1 / RUN_AREA_HSWEEP.bat**(신규 solve): LID_SIDE {60,75,90,105,120}mm × H_TOP 6개, **두께 3mm 고정**, 5×6=30셀. 셀명 `B200_A<side>mm_H<h>`. 셀당 build→solve→post→hotcolumn→resistance. 집계 `Runs\area_HxSIDE.csv`. (75=laminate 참조, >75=오버행 스프레더.)
- 상태: 스크립트 전부 원격 동기화 완료. **사용자가 RDP에서 트리거 대기** — 저항 post(빠름, ~15분, 재solve X) 먼저, 면적 sweep(신규 30 solve, ~3–4h) 다음 권장. 완료되면 로컬에서 저항 산정+그래프, 면적 figure/엑셀 생성.

## 2026-11-24 (추가) — 면적 sweep Origin 그래프 포맷 복제 계획
- **요청**: 2차 시뮬(면적 sweep) 완료 시, 교수님 미팅 PPT(`261119_DB_형준_힛스프레더 두께 변화 시뮬레이션 결과 공유.pptx`)의 그래프 포맷(폰트·크기·축/틱 두께·라인 두께·색상)을 **그대로 복제**해 Origin으로 그릴 것. 새 .opju를 `C:\Users\user\Dropbox\[DSIL공유폴더]\_Member\Hyeongjun\02_미팅자료\261124_김성주 교수님 미팅\`에 저장.
- **포맷 소스 분석 완료**: PPT 내 EMF 3개 = Origin 그래프. 소스 .opju(`261117_Heat spreader.opju`) 그래프 3종 확인 —
  - `TempGPUHBM`(emf6): Peak temp vs lid thickness. GPU 검정■/실선+lidless 점선, HBM 빨강●/실선+lidless 점선. Y 45–90, X 0–16 선형.
  - `TempDropDieThick`(emf7): stacked bar(TIM1 회색/TIM2 진빨강/Lid 연회색/Convection 주황), Y 온도강하 0–70.
  - `DieTemp_DieIndex`(emf8): T_Peak,HBM vs die index(0–8), 두께별 rainbow(0mm 점선→0.25red●→…→16mm cyan★).
  - 공통: 두꺼운 검정 4-side box frame, bold 큰 축제목(Arial), 두꺼운 tick/line, 큰 marker.
- **데이터↔그래프 바인딩**(소스 opju): Book6 "Lid thickness" 시트 col1 lid_thickness, col2 GPU(lided), col3 HBM(lided), col4 GPU(lidless), col5 HBM(lidless)→TempGPUHBM; col7–10 TIM1/Lid/TIM2/Convection→TempDropDieThick. "HBM_Die index" 시트→DieTemp_DieIndex. "DLC_HxLID" 시트(멀티-H: GPU/HBM H=5000/15000/50000 vs thickness) 이미 존재.
- **환경 확인**: Origin2026 설치, COM(Origin.ApplicationSI) 작동, originpro 설치 → 자동 .opju 생성 가능. 복제 방식: 소스 그래프를 **템플릿/클론**해 면적 데이터로 재플롯(포맷 전부 상속).
- **확정 산출물(사용자: "둘 다")**: ① emf8식 rainbow 2장 — GPU peak vs 면적(H 6곡선), HBM peak vs 면적(H 6곡선); ② emf6식 per-H GPU/HBM 패널 6장(H 하나당 1장). x축=heat spreader 면적(또는 변 길이). 두께 3mm 고정.
- **상태**: 포맷·환경·매핑 준비 완료. **`area_HxSIDE.csv` 대기**(사용자가 RDP에서 `RUN_AREA_HSWEEP.bat` 트리거). 데이터 오면 Origin 스크립트 작성→렌더 검증→.opju를 261124 폴더에 저장.

## 2026-11-24 (추가2) — 면적 sweep 축소 + PPT 산출물 확정
- **면적 sweep 12셀로 축소**(6시 완료 목표): SIDE {60,75,90,120}mm × H_TOP {1000,15000,50000}, 두께 3mm 고정. run_b200_area_hsweep.ps1 $HTCS/$SIDES 수정·원격 동기화. 셀당 ~14.5분(POST 지배). side60 H1000·H15000는 기존 완료분 skip-if-done 재사용 → 남은 10셀 ~2h25m.
- **ps1 견고화**: (1) stale 셀 폴더 Remove-Item 실패(AEDT lock, 예: Ctrl+C 후 고아 solve) 시 최대 60초(6s×10) 재시도 후 그 셀만 건너뜀. (2) foreach 루프 본문 try/catch로 감싸 한 셀 실패해도 전체 sweep 계속. (이전엔 $ErrorActionPreference='Stop' 탓에 한 셀 lock→전체 중단 발생.)
- **산출물 확정(사용자)**: area_HxSIDE.csv 완료 시 → ① 새 .opju(PPT 포맷 복제 그래프: rainbow 2장[GPU/HBM peak vs 면적, H 3곡선] + per-H 패널 3장[H마다 GPU■+HBM● vs 면적])을 `...\261124_김성주 교수님 미팅\`에 저장. ② 그래프 EMF export → **261119 PPT 덱을 복사해 뒤에 면적 sweep 슬라이드 추가**, **바탕화면**에 저장. 포맷은 261119(EMF 벡터 삽입) 방식 그대로.
- 포맷 소스: 바탕화면 `261119_DB_형준_힛스프레더 두께 변화 시뮬레이션 결과 공유.pptx`(그래프 3종 EMF), opju `261117_Heat spreader.opju`(그래프 TempGPUHBM/TempDropDieThick/DieTemp_DieIndex, Book6 데이터).
- **대기**: 사용자가 ~3시간 뒤 완료 신호(또는 area_HxSIDE.csv) 주면 실행.

### 2026-11-25 — 면적×냉각 스윕 full 30셀 완료
- **run_b200_area_hsweep.ps1 full 복구**(사용자: 시간 여유 생겨 원래 계획대로): SIDE {60,75,90,105,120}mm × H_TOP {1000,5000,10000,15000,30000,50000} = 30셀, t_lid=3mm 고정. 기존 12셀 skip-if-done 재사용, 신규 18셀 solve. 전 30셀 정상 집계 → Runs\area_HxSIDE.csv (30행).
- **결과 요약**(GPU/HBM peak, °C):
  - 면적 효과는 냉각 세기에 종속(crossover ~H=10⁴). 약냉각 H=1000: 측면 60→120mm → GPU 380.7→212.5 (−168, −44%). 강냉각 H=50000: 79.74→79.63 (−0.1, 무의미). H≥30000이면 면적 변화 0.5°C 미만.
  - 면적 수익 체감: H=1000 GPU 60→75 −91, 75→90 −43, 90→105 −22, 105→120 −12°C. 라미네이트 풋프린트(75mm) 초과 오버행은 단계마다 반감.
  - GPU/HBM 핫스팟 역전: 약냉각 동률(≈381), 강냉각 HBM 우세(92 vs 79.6). 강냉각에서 병목이 국부 수직경로로 이동 → HBM 스택 지배.
  - 물리: 약냉각=lid 상면 대류저항 작음→횡 스프레딩 이득 큼. 강냉각=병목이 die→TIM→lid 국부경로→스프레딩 무효.
- **미사용 대기**: resistance_raw_grid.csv(42셀 열저항, 11-24 생성됨) 교수님 열저항 분석용. Origin/PPT 그래프 작업은 사용자 지시 대기(이전 세션서 보류).
- **리포트 번들 생성**(baseline 중심 서술, matplotlib): baseline=75mm/H15000/3mm (GPU 95.8, HBM 102.8°C) 고정 → ②HTC 스윕 ③면적 스윕(각 통합/GPU/HBM) ④baseline 열저항 분해. 저장: `...\261124_김성주 교수님 미팅\B200_area_sweep_bundle\` (PNG 10 + README + 원본CSV 2 + make_bundle.py). 핵심: 현실 DLC(H15000)에서 라미네이트 풋프린트(75mm) 초과 오버행 무의미(GPU 0.3°C). 온도예산 분해로 HBM>GPU 원인 규명 — HBM은 칩 내부(스택) 저항 34.7°C가 지배, 패키지 냉각으로 개선 불가 → 강냉각 리미터.
- **모델 스펙 문서 신설** `B200_Model/MODEL_SPEC.md`: b200_2die_8hbm.py 상수를 1:1 박제(짐작 금지, 줄번호·근거등급 유지). 다른 AI가 묻던 공백 전부 해소 — TIM1 영역별 두께(HBM 300µm/GPU 100µm, k8), GPU die 25×32 2개+HBM 10.975² 8개 배치, 발열맵(배경 **50%**·NVLink **제거**, die당 414W), **200µm 높이차=GPU carrier로 맞춰 TIM1 두께차(300 vs 100)로 흡수**, 바닥 **단열**(COOL_BOTTOM=False; resistance CSV의 Q_bot는 H_BOTTOM×A×ΔT 진단값, 미적용), 인터포저 53×57·laminate 75×75. **규칙: 상수 변경 시 MODEL_SPEC.md 동시 갱신**(메모리·핸드오프 반영).
- **R-network 입력자료 추출**(외부 AI 협업용, `06_Verification/rnet_inputs_2026-11-29/`): b200 dry-run으로 geometry CSV 2벌(TIM2 off 518 / on 519, 임시복사본서 T_TIM2=0.040만 변경·원본 무수정), materials.csv, code_excerpts.md(TIM1/Lid/TIM2·냉각Wall·sources·void 줄번호 발췌), tim2_history.md(후보 5종 출처·근거등급), open_questions.md, reference_results(기준셀 object_temp/resistance_profile + TIM2-on run). **발견:** TIM2>0 solve는 `B200_T*um` lid-두께 sweep뿐이나 **옛 구성**(T_TIM2=0.1·k8, lid 60.3×64.95, T_amb20) → 현재 모델에 TIM2만 켠 게 아님. **코드 불일치 2건:** GPU edge-PHY 스트립이 ±x인데 HBM은 ±y(주석 전제와 어긋남); HBM_PAIR_GAP=1.0 미사용(스택 맞닿음). AEDT 미실행·Dropbox 미접근·원본 미수정 준수.
