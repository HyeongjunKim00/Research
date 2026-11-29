# AI Handoff

## ⭐ 최신 상태 (2026-11-25) — 여기부터 읽을 것
이 아래 11-06~11-19 섹션은 과거 이력. 많은 "미완료/차단요인"은 이미 해결됨.

**완료:**
- **B200 단일 config 런처 제작됨** (11-19 핸드오프의 핵심 미완료 항목 해결). `B200_Model/run_b200_*.ps1` 계열 = 패치/lid검증 제거한 build→solve→post→hotcolumn→resistance 런처. `Wait-Driver`(done-file 폴링) + skip-if-done 멱등성.
- **원격 동기화 방식 확정:** 이 머신(`C:\Research`)에서 scp로 원격 랩 PC `E:\0_DSIL_Member\Hyeongjun\Research\...\Icepak`에 푸시. ssh 별칭 `shuttle`(실제 호스트/계정은 로컬 `~/.ssh/config`에만, 리포 미포함 — `SETUP.md` 참조). AEDT solve는 RDP 대화형 세션에서 사용자가 `RUN_*.bat` 트리거.
- **면적×냉각 스윕 30셀 완료:** SIDE {60,75,90,105,120}mm × H_TOP {1000,5000,10000,15000,30000,50000}, t_lid=3mm 고정, T_amb=45°C. 전력 1068W(GPU 414×2 + HBM 30×8). 결과 → `Runs/area_HxSIDE.csv`(리포에 포함됨).
- **리포트 번들 생성:** baseline=75mm/H15000/3mm (GPU 95.8°C, HBM 102.8°C) 고정 → HTC 스윕 / 면적 스윕 / 열저항 분해. matplotlib PNG 10 + README + 원본 CSV + `make_bundle.py`. 저장 위치는 Dropbox 개인 미팅폴더(공개 리포 제외). 재생성용 데이터·스크립트는 리포에 있음.

**핵심 결과:** 스프레더 면적은 **약냉각에서만** 강한 레버(crossover ~H=1e4). 현실 DLC(H=15000)에선 라미네이트 풋프린트(75mm) 초과 오버행 무의미. HBM>GPU인 이유 = HBM의 지배 저항이 **칩 내부(스택) 34.7°C**로 패키지 냉각·스프레더로 개선 불가 → 강냉각 리미터.

**집계 결과 CSV (리포 `.../Icepak/Runs/`):** `area_HxSIDE.csv`(30셀 면적×HTC), `grid_HxLID.csv`(두께×HTC), `resistance_raw_grid.csv`(42셀 층별 열저항 원본).

**⭐ 모델 상수 단일 소스:** `20_Projects/P10_CoolingSimulation/01_Simulation/Icepak/B200_Model/MODEL_SPEC.md` — 치수·스택업·두께·k·발열맵(배경 50%, NVLink 제거)·200µm 높이차·경계조건(바닥=단열, H_BOTTOM은 미적용/진단값)·sweep knob을 `b200_2die_8hbm.py`에서 1:1 추출해 박제함. **상수를 바꾸면 이 문서를 같은 변경에서 반드시 갱신**(다른 AI 공유용). 전수 좌표는 `python b200_2die_8hbm.py` → `hbm_gpu_2p5d_geometry.csv`.

**다음 후보 (미착수, 사용자 지시 대기):**
1. `resistance_raw_grid.csv`로 교수님 열저항 trade-off 분석 정리.
2. 리포트 번들 → PPT 슬라이드 배치(261119 덱 스타일).
3. (보류) Origin 그래프 복제 — H=50000 패널의 y=90 기준선이 COM으로 제거 안 됨. 사용자가 GUI에서 더블클릭→Delete 필요. 사용자가 Origin 작업 손절 선언함(matplotlib로 전환).

**다른 컴퓨터에서 이어받기:** 이 리포를 clone/pull → `C:\Research`(또는 임의 경로)에서 새 Claude Code 세션 → 이 핸드오프 + `Research_Log.md` 읽고 재개. 단, **Claude Code 대화기록·메모리는 리포에 없음**(로컬 `~/.claude`). 원격 AEDT 쓰려면 새 머신에 `~/.ssh/config`의 `shuttle` 블록 재설정 필요(SETUP.md).

---

## 현재 상태
작업 프로젝트는 `P10_CoolingSimulation` (첨단 패키징 열 시뮬레이션). IEDM 2025 Chen et al. 2.5D baseline(Fig. 2)을 Ansys Icepak(AEDT 2026 R1)에 재현하고 후속 파라미터 연구를 수행 중이다. 대용량 Ansys 원본 파일은 공개 저장소에 포함하지 않으며, 이 저장소에는 규칙·텍스트 연구 기록·공유 가능한 분석 자료만 보관한다.

## 완료 작업 (2026-11-06)
- 셋업 대조: 형상·층 두께·물성·냉각조건은 논문 Fig. 2(c)와 일치. 변경점은 DRAM 본딩(hybrid 2µm→microbump 15µm, 열적 영향 미미), 논문 비공개분 가정(GPU power map, lid·TIM 면적, DRAM 크기).
- 발열원 구조 파악: GPU 414 W = BSPDN 균일 50%(207 W) + BEOL_MXY 핫스팟 12블록 50%(207 W; GPC 16.78 W×8, NV-HBI 27.97 W×2, NVLink 8.39 W×2). HBM 40 W/스택 = base BEOL의 PHY 5.333 W + TSV&I/O 2.667 W + DRAM Si 2.667 W×12. 총량은 논문 [S], HBM 내부분배는 Son et al.(EDAPS 2023) 값을 ×1.333 선형확대 [B], GPU 공간분포는 형상 기반 가정 [추론].
- 경계조건 파악: lid 윗면 h=30000 W/m²K(액냉 콜드플레이트 수준), laminate 바닥 h=200 W/m²K, 주변 20°C, 그 외 면 단열, 전도 전용(conduction-only). 바닥은 574 W 중 ~10 W만 배출하는 부차 경로(바닥 h를 10으로 낮춰도 전체 온도 <1°C 변화로 추정).
- 메시 수렴: 전역 0.5→0.25 mm에서 GPU peak 0.36°C 변화(<0.5°C 기준)로 수렴. 거친 1 mm는 ~1.7°C 낮게 나왔음. 기준 메시 = 전역 0.25 + die (0.5, 0.5, 0.02) mm.
- 검증 결과: 수렴 메시에서 GPU peak 66.5°C(Run_008) vs 논문 69.1°C → −2.5°C. HBM base 56.2°C(−0.8°C). 열수지 574 W, residual ~1e-13.
- 민감도: GPU 배경비율 10%p당 GPU peak ~2°C(Run_003=40%, Run_005=30%); die 영역 메시 영향 ~0.1°C; DRAM 본딩 복원은 HBM base만 ~1.7°C.
- 환경 문제 규명: 이 PC(Intel UHD 730 내장그래픽, 4K, 260바디 모델)에서 AEDT **3D GUI 상호작용 시 크래시**(렉 후 종료). 라이선스 로그상 뜬 직후 재시작 반복, CHECKOUT은 정상 → 그래픽 한계일 뿐 솔브(CPU)·라이선스는 정상. 우회: 배치 실행 + 생성된 SVG/리포트로 확인. 이 때문에 원격 랩 PC로 이전함.

## 검증 완료 (2026-11-09, Phase 1 = 문헌 검증)
- 논문 원문(Dropbox `_Member/Hyeongjun/03_논문/ThermalAnalysis/Breaking_Thermal_Bottleneck...pdf`) 직접 확인 → GPU ≈32×20mm² 414W, HBM 11×11 12-Hi 40W/스택, 경계 h 30000/200·20°C, **2.5D GPU peak 69.1°C**(3D 141.7°C), 전력 공간맵은 비공개(총량만) — 전부 [A] 확정.
- 스택업 수치가 논문 Fig.2(c)와 일치(두께·k·경계·전력총량) 대조 완료.
- 수렴 메시 배경비율 민감도(원격 Run_008/009): BG50%→GPU peak **66.55°C**, BG30%→**71.08°C**. 논문 69.1°C를 브라켓, 보간 **BG≈39%**. HBM base는 배경비율 무관(56.2↔55.9).
- **결론: −2.5°C 갭은 비공개 GPU 전력맵 가정으로 전부 설명됨(구조오류 아님). 베이스라인 검증 완료**, Phase 2의 기준으로 사용.
- 원격 실행 환경: 랩 컴퓨터에서 AEDT 배치 해석을 수행한다. 실행에는 해당 컴퓨터의 대화형 데스크톱 세션이 필요하며, 원격 접속·실행 절차는 비공개 운영 메모에 둔다.

## 미완료 작업
- lidless(힛스프레더 제거) 케이스 셋업. **미결 결정**: 공정 비교를 위한 상단 냉각 경계 모델링 — (a) 양쪽에 동일 콜드플레이트 솔리드 + 그 윗면 HTC, (b) 노출면에 직접 HTC. (a) 권장(냉각 면적 교란 제거), 아직 미확정.
- lid/lidless 확정 후 **칩 크기 sweep**(지도교수 요청 결론 단계). 가설: 대형 AI 가속기에선 lidless가 냉각에 유리. **가정이 아니라 데이터로 검증할 대상.**
- 소 불일치: 논문 본문 GPU 32×20 vs 모델 30×22(Fig.2a 기준, 면적 +3%) — Phase 2 이후 민감도.
- `Research_Log.md` Phase 1 검증 기록 반영 완료(이후 계속 갱신).

## 연구 계획 순서 (형준님, 2026-11-09)
1. 기존 HBM 구조 시뮬 문헌 검증 — **완료**
2. 힛스프레더 유무(lid vs lidless) 열효율 러프 비교 (TIM·HTC 고정) — **완료**: Run_010 lidded 69.0°C(=논문 69.1 안착) vs Run_011 lidless(방식 b) 74.3°C → **Δ+5.2°C, 현 크기선 lid 유리**. 상세 `Research_Log.md` Phase 2 요약.
3. 특정 발열조건에서 힛스프레더 면적·두께의 필요 수준 ← 다음 (그래프 X축 ≥5점)
4. 국소 핫스팟/die 최고온 상승 시 힛스프레더 유효성과 쿨링 한계 제시
5. die 크기를 변수로 sweep (맨 마지막, 그래프 X축 ≥5점)

## 핵심 참고자료
- 원본 해석 파일과 대용량 solver 결과는 로컬/랩 저장 위치에 있으며 GitHub 공개 저장소에는 포함하지 않는다. 공유 가능한 텍스트 스크립트·요약 자료는 프로젝트 폴더의 안내를 참조한다.
- 구조 확인용 2D 도면: 각 Run `Model\hbm_gpu_2p5d_{section,top,sources}.svg` (3D GUI 없이 구조 확인 가능)
- 논문: Chen et al., "Breaking Thermal Bottleneck in 3D HBM-on-GPU Integration via System-Technology Co-Optimization", IEDM 2025
- HBM 전력 분배 출처: Son et al., EDAPS 2023 (logic die 전력 배치)

## 다음 AI용 프롬프트
최신 Phase 3c–3f 결과는 이 문서 하단의 2026-11-14 상태 보정과 프로젝트 `Research_Log.md`를 참조한다. 이전의 “Phase 3 시작” 지시는 오래된 내용이다.

AEDT 실행 주의: `ansysedt -ng`는 (1) **대화형 데스크톱 세션 필요**(ssh 세션0에선 공회전) (2) .bat에서 **비동기 반환**하므로 드라이버를 순차로 돌리려면 done 파일+`.aedt.lock` 해제를 기다려야 함(`run_next.ps1`에 구현). 소스 스크립트는 한글 주석 때문에 **반드시 UTF-8로 읽고 쓴다**(PowerShell `Get-Content` 기본 cp949는 파일을 깨뜨림). summary.json은 driver가 아니라 `analyze_results.py`(numpy)가 생성 — 성공 기준은 `Export\object_temperatures.csv`/`post_done.txt`로 보고, gpu_max는 그 CSV에서 group∈{gpu,src_gpu}의 Tmax 최대로 산출(=analyze 정의).

결론(lidless 유리)은 미리 단정하지 말고 **데이터로 검증**한다(칩 크기 sweep은 Phase 5). 미확인·충돌 항목은 해결된 것처럼 쓰지 말고, 조사 근거는 `Research_Log.md`에도 남긴다.

## Literature review 상태 (2026-11-12)
- 사용자가 제공한 대화 내보내기 `C:\Research\2026-11-12-132357-this-session-is-being-continued-from-a-previous-c.txt`를 문맥 자료로 읽고, lid 필요성 및 두께/폭 sweep 관련 문헌 1차 스크리닝을 진행.
- 가장 직접적인 선행연구: Wei et al. ITHERM 2019, 2.5D Si interposer test vehicle에서 lid/lidless 실험 및 lid/TIM DOE(두께/열전도율) 수행. 단 jet impingement cooling이며 footprint sweep은 확인되지 않음. 결과/한계와 인용은 `20_Projects/P10_CoolingSimulation/Research_Log.md`의 “Literature review 1차 조사” 기록.
- 더 넓은 문헌 스크리닝 미완료: Wei 원문 DOE 표 TIM 단위 재검증, Wakil·Hisada 세부 결과와 lid 치수 parameter 확인, 최신 GPU/HBM lid geometry 논문 확인 필요.
- 현시점 결론은 특정 냉각 경계에서 lidless가 우수할 수 있다는 직접 실험 근거가 존재한다는 것. 이를 콜드플레이트 GPU-HBM 일반론으로 확대하지 않는다. 이 프로젝트의 동일 coldplate/HTC 조건에서 lid 폭/두께와 lidless를 함께 sweep한 사례는 초기 검색에서 미발견이며 잠정 gap으로 관리.

## 2026-11-14 열전달 기초 학습/모델 입력 감사 착수
- 사용자는 열전달 배경지식 없이 Ansys를 진행 중이며, 교수님 피드백에 답하기 위해 IEDM 2025 Fig.2(c)의 각 layer property를 하나씩 검증하고 싶어함. 핵심 대화 원칙: 입문자에게 Fourier conduction/convection부터 직관적으로 설명하되, 수치·정의를 엄밀히 유지하고 한 번에 하나의 핵심 문제를 다룬다.
- 첫 계산은 areal thermal resistance R''=t/k와 convection 1/h 비교. TIM 200µm/k9.71 → 0.206 cm²K/W; lid 3mm/k400 →0.075 cm²K/W; HTC30,000 →0.333 cm²K/W. 이는 단순 1D 같은 면적 기준이며 패키지 전체 열저항이 아님.
- 다음 대화는 TIM k=9.71의 유효/출처/접촉저항 포함 여부 또는 HTC 경계 유효면적 정의 중 하나를 선택해 수업식으로 진행. 물성표 값 복사와 독립적 물리/실험 검증을 분리한다.

## 2026-11-14 방향 명확화: lab-owned property models
- 사용자는 추가 literature review보다 연구실 자체 측정과 모델링으로 물성별 모델을 만들고 독립적으로 엄밀 검증하고자 함. 후속 조언은 특정 한 논문 값의 plausibility 확인이 아니라 repeatable method + uncertainty + independent validation에 초점을 둘 것.
- 연구실 모델의 적절한 형태: k(T,direction), TIM joint R''(BLT, pressure, temperature, surfaces), composite layer k_eff tensor, boundary HTC(flow/T/location)로 분해. scalar k 하나를 무조건 맞추지 않는다.
- 제안 시작점은 TIM/interface. ASTM D5470 variable-BLT에서 impedance 대 thickness의 slope로 apparent k, intercept로 summed contact resistance 추정. 단 이 표준의 idealized 1D results는 실제 package 전체에 직접 대입 불가; 실험 조건을 고정/기록하고 독립 TTV에서 검증해야 함. ASTM E1461 LFA는 homogeneous isotropic solid 가정 범위가 주대상이라 BEOL/BSPDN 같은 composite stack 검증과 구별.
- 중요 방지점: 하나의 TTV peak 값에 TIM k, contact R, HTC를 동시에 fitting하면 non-identifiability. 우선 coupon characterization, 그다음 TTV에서 최소 nuisance calibration, 독립 holdout 조건 blind validation.

## 2026-11-14 BEOL explicit microstructure model
- Discussed user idea to model BEOL metal and dielectric explicitly. Feasible via multiscale RVE/homogenization; do not mesh nm interconnects across full GPU package. Build a realistic RVE of Cu lines/vias and low-k dielectric, solve x/y/z heat transport to obtain orthotropic effective conductivity, then use as package-level effective layer.
- Current paper's BEOL k may already be effective. Never combine detailed Cu/dielectric geometry with same scalar homogenized k (double-counting risk). Need verify property definition/provenance before implementation.
- Bulk k at nanoscale may miss boundary resistance, grain and size effects. Relevant prior model: Chang et al., IEEE TCPMT 2025 BTE-FEM, experimental validation at two nodes. Also IEDM 2025 layer-resolved measurements report interconnect effective TC 1–2 W/mK for many layers, much less than bulk Cu; this motivates size/interface physics.
- Next design, if user wants to proceed: request/locate stack cross-section/routing density and available test structures; construct a parameterized RVE first; compare with scalar-layer baseline; validate extracted effective properties against independent characterization/TTV. Mark synthetic geometry as generic if actual GPU layout unavailable.

## 2026-11-14 rules audit 및 현재상태 보정
- 사용자가 `00_Rules` 전체를 읽고 연구 방향과 AI 협업 원칙을 지속 적용해 달라고 요청. 숙지한 기준: `AGENTS.md`는 진입점, `AI_GUIDE.md` 공통 작업 규칙, `RESEARCH_STRATEGY.md` 산출물 중심/critical path/손절 우선, `PROJECT_CONTEXT.md` 사용자 선호, `Writing_Rules.md`는 사실·출처·추론 분리와 결과 암시 금지, `File_Naming.md` 원본 보존·검증 전 Final 금지, `Folder_Structure.md` 자료의 맥락 보존. CLAUDE/GEMINI는 공통 가이드 링크만 두는 진입 파일.
- 적용 원칙: 한 번에 한 핵심 문제, 직접 1차 자료와 조건을 확인, 수치·열저항 정의가 다르면 비교 금지, 불확실성은 명시, 작업 종료 시 project log와 handoff 갱신, 논문 산출물에 안 기여하는 추가 sweep은 비판적으로 평가.
- **핸드오프의 11/09 “Phase 3 다음 시작” 내용은 오래됨.** 최신 `Research_Log.md`와 Phase3f 자료에서 확인된 실제 상태: Phase3c 현실적 grease TIM2 grid 완료(16개 중 6개 lidless 능가, 최선 4mm×65×65 71.40°C); Phase3d 고정 aspect lid footprint×thickness 30 cases 완료(Run060–089, 최선 Run089 71.56°C, 835W analytic max power); Phase3e GPU-only scaled lid 조사에서 p=0 degenerate/HBM cooling path loss가 드러나고 p≥0.6부터 정상; Phase3f power linearity check Run150/151 완료(ratio 2.000), max-power derivation 완료. 상세 값/한계는 Research_Log.md의 최신 항목 및 05_Results 파일에 있음.
- 사용자의 최신 연구 방향: literature citation plausibility checks 자체가 목적이 아님. 연구실의 실제 stack/process를 반영한 BEOL·TIM 등 layer/interface model을 구성해 독립적인 coupon/TTV 데이터로 검증하는 것이 목표 후보. 명시적 BEOL RVE→orthotropic k_eff→package model 전달은 가능하지만, 실제 layout/stack data·검증 데이터·산출물 가치/임계경로를 먼저 평가하고 착수 여부 판단. synthetic RVE는 실제 GPU 검증이라고 과장하지 않는다.

## 노트북에서 이어서 시작할 때
1. 저장소를 노트북에 복제하고 Codex에서 저장소 폴더를 연다.
2. 새 Codex 대화에서 `00_Rules`의 공통 지침과 이 파일, `20_Projects/P10_CoolingSimulation/README.md`, `Research_Log.md`를 읽도록 요청한다.
3. 대화 기록이 기기 사이에 보이지 않더라도 이 핸드오프와 연구 로그를 기준으로 이어간다. 대용량 Ansys 원본은 저장소에 없으므로 실행이 필요하면 승인된 연구실 저장 위치에서 별도로 접근한다.

## 2026-11-18 HBM/GPU Icepak 공개 입력자료 보고서 상태
- 최신 요청은 기존 문서의 “검토”가 아니라 Icepak에서 HBM/GPU geometry를 구성할 수 있도록 공개 구조·발열·층별 directional k 자료를 넓게 모아 보고서로 만드는 것이었다. 사용자 지시에 따라 새 문서에서는 HBM2 관련 내용/수치/출처를 전부 제외했다.
- 산출물: `20_Projects/P10_CoolingSimulation/05_Reports/HBM_GPU_Icepak_구조_발열_열물성_공개자료_조사_2026-11-18.docx` 및 `.md`; claim/source register는 `research_notes/HBM GPU Icepak 입력자료 조사/source_register.md`.
- 보고서에는 HBM3/HBM4 JEDEC 외형(공개본, 정식 copy 대조 필요), ECTC 2023 HBM3 proxy, IEDM 2025 18개 등가 layer의 thickness/kx-ky/kz, GPU/HBM power scenarios, BEOL/µbump/bond/TIM 측정 근거, HTC/coldplate 모델링과 미공개 입력 목록을 수록했다.
- evidence boundary: IEDM layer table은 paper model input; ECTC 14°C는 특정 HBM3 proxy test vehicle/process comparison; accelerator TBP/TDP는 die-only heat source가 아님; vendor thermal percentages는 material k가 아님. 상용 제품별 내부 thermal tensor, cured MUF/NCF k and BLT distribution, die-resolved power map은 공개자료로 닫히지 않았다.
- DOCX 구조 검사는 통과(9 tables, IEDM layer table 18 rows; excluded-generation token absent). `soffice.exe`가 없어 render QA 실패, Word page visuals not verified. 후속 작업 전 렌더러 가능한 환경에서 눈으로 확인하는 것이 좋다.
- 현재 저장소 루트 `TODO.md`는 없음으로 확인. 최신 우선순위는 특정 상용 branch의 HBM3 vendor/process/stack count와 HBM4 vendor/process/stack count를 먼저 확정하고, 사용자 보유 JEDEC 정식본 note/revision을 확인한 뒤 exact geometry/provenance register를 만드는 것.

## 2026-11-18 SK hynix 5-stage roadmap update
- 사용자가 준 5-stage package roadmap를 앞선 HBM/GPU Icepak 보고서와 source register에 추가했다. Stage 4: 12-high / chip 35 µm / uBump pitch 20 µm / C2C BLT 13 µm / normalized resistance 0.68 / MUF k 미제공.
- 해석은 “12-high roadmap point”로 한정한다. 12-high는 HBM3에 맞지만 세대에 고유하지 않으며 HBM3E와 HBM4도 12-high 구성이 존재한다. Exact original SK hynix slide/source page and stage-to-generation legend remain unidentified. Avoid stating “Stage 4 = HBM3” as a verified mapping; it can be used provisionally as a geometry scenario for HBM3 12Hi.
- R4/R1=0.68 (32% lower than Stage 1) is a relative ratio only, assuming same definition/conditions. No absolute K/W or area-normalized R'' can be extracted without baseline resistance and reference planes/area. Since all roadmap variables co-vary, this cannot isolate die-thickness or bump-pitch effects. Do not fill Stage 4 MUF k using Stage 3's 1.1 W/m·K.
- Updated report: `20_Projects/P10_CoolingSimulation/05_Reports/HBM_GPU_Icepak_구조_발열_열물성_공개자료_조사_2026-11-18.docx` and `.md`; evidence notes in `research_notes/HBM GPU Icepak 입력자료 조사/source_register.md`. Check latest Research_Log entry for source links and QA.
- User then explicitly instructed to set Stage 4 MUF k to 1.1 W/m·K. This is applied in the report and source register as a carried-over Stage 3 value / modeling assumption, not as a Stage 4 published measurement. The current Stage 4 scenario is 12-high, 35 µm die, 20 µm pitch, 13 µm C2C BLT, k_MUF=1.1 W/m·K assumption, normalized R=0.68. Icepak was not run for this document-only update.

## 2026-11-15 layer inventory 대조 상태
- IEDM Fig.2(c)의 18개 층/계면 이름·두께·in-plane/cross-plane k를 `Research_Log.md` 2026-11-15 항목에 정리. 구조의 큰 틀(GPU와 HBM이 나란히 Si interposer 위, package substrate 아래)은 실제 2.5D 구조와 부합하나, 이 표는 homogenized thermal model이지 특정 상용 GPU/HBM의 완전한 process cross-section이 아님.
- 핵심 불일치: 논문 표의 hybrid bond/2µm와 달리 공유 Run_008 script는 GPU/HBM-base↔interposer에 40µm bump, DRAM 사이에 15µm microbump를 사용하고 DRAM Si 두께도 28µm 및 top 156µm로 바꾼 variant이며 report에 no hybrid bonding이라고 명시. TIM2도 추가돼 있으므로 이것을 IEDM frozen baseline이라고 부르지 말 것.
- 다음 검증 단계는 원문 설명과 script를 layer별로 diff해 논문 baseline config를 동결하는 것. 실제 HBM 제품/세대별 bonding·mold·underfill은 다를 수 있으므로 범용 구조와 특정 figure 가정을 구분한다.

## 2026-11-14 다음 작업의 구체 시작점
- 사용자가 IEDM baseline layer-by-layer 물리 모델의 근간을 묻고, 이 검증을 우선 시작하길 희망.
- 다음 시작: frozen IEDM baseline과 후속 modified model을 분리한 model-contract / layer inventory 작성. 핵심 식 steady conduction ∇·(K∇T)+q'''=0, interface ΔT=q''R'', convection q''=h(Ts−T∞), 전역 에너지수지.
- 공유 Run_008_Reference script 현재 포함 TIM2=40µm,k5.2 및 HTC@TIM2 top surface; 이를 original IEDM Fig.2(c) representation과 혼동 금지. 기존 baseline에선 DRAM microbump 변경도 발생. 검증 전 baseline config를 고정해야 함.
- 이후 layer deep dive는 ΔT budget/sensitivity와 data availability로 선택. TIM1은 현 phase result에서 GPU ΔT의 약39%로 model-based candidate, not independently validated. BEOL RVE는 별도 multiscale work package.

## 2026-11-15 Samsung HBM thermal model literature check
- User-requested iTherm 2022 and ECTC 2023 papers reviewed for transfer to IEDM GPU–HBM layer/property verification. Notes saved at `research_notes/Samsung HBM thermal modeling methods/hbm_thermal_models.md`; concise project record appended to `Research_Log.md`.
- Evidence level: iTherm and ECTC IEEE abstracts/metadata only; no accessible full conference PDF verified. IEEE HIR 2023 §2.10 gives an official summary of iTherm's detailed BEOL/joint cookie model → layer effective-k extraction with 3D heat flow → integrated HBM model and test validation. It reports ~97% but wording differs from the iTherm abstract; error metric/conditions remain unknown.
- ECTC official abstract reports TC joint resistance 35% below MR due to lower joint thickness; HCB joint resistance “almost zero” is qualitative. No absolute R, geometry, method, or operating conditions. Do not apply 35% or zero directly to IEDM hybrid-bond or current microbump layers.
- Next useful step if full text becomes available: recover extraction/evaluation method, test vehicle and sensing, exact boundary/power/stack conditions, and uncertainty; then map only method to the frozen IEDM baseline, not the numeric results.

## 2026-11-15 Samsung HBM thermal methods scan
- Completed source scan and wrote `research_notes/Samsung HBM thermal modeling methods/validation_methods.md`.
- Key result: 2023 TTV work is transient mobile AP modeling (ETC/RC, abstract-reported 95.6% DTMST); 2024 custom HBM work is simulation-only by accessible abstract; 2026 ECTC work is GPU-server 2.5D TTV experimental platform with heaters/sensors and TCB/HCB + air/liquid comparison. No accessible abstract discloses a defensible calibration/holdout split or uncertainty budget.
- Applicability to P10: 2026 is a useful system-level validation design precedent but cannot validate IEDM layer-specific k or interface R from abstract-only evidence. Keep steady-state package observables distinct from transient DTMST. See note for linked primary records and explicit gaps.
- Outstanding: acquire/review full texts, beginning with 2026 and 2023, to extract sensor locations, power/cooling test matrix, uncertainty, fitted parameters and independent validation conditions. Existing IEDM baseline-vs-Run_008 model distinction remains; do not treat these external studies as resolution of that configuration question.

## 2026-11-15 effective thermal network literature review
- Completed review of Jaechoon Kim coauthored substrate-property papers; detailed, cited note: `research_notes/Samsung HBM thermal modeling methods/network_and_effective_models.md`.
- Main finding: 2025 Access ETNM+CNN is a pattern-specific 2D Cu/FR4 ETC accelerator with 12-directional/diagonal cell network; via-linked 3D is explicitly excluded. It predicts effective properties from image pattern with fixed material k and steady Fourier/FEM labels; it is not a BEOL/TIM constitutive model or direct property measurement.
- Validation boundary: experimental IR/Peltier check exists for selected PCB pieces, while published R² is primarily comparison to FEM. Independent process-family holdout and uncertainty calibration are not established in inspected text. 2025 ECTC only abstract reviewed and the exact user-cited 2026 cold-plate title has no independently located primary record/DOI; do not repeat claims without original source.
- Research relevance: use the network/CNN as a possible acceleration layer for validated BEOL RVE tensor homogenization, with BEOL interface/size effects treated explicitly and held-out routing geometries; develop TIM joint impedance separately via measurements. Effective property replacement must avoid double counting.
- Next useful step only if needed for current modeling work: locate ECTC full text and DOI/source for the 2026 title; otherwise return to frozen baseline/property provenance and lab-specific measurement plan.

## 2026-11-15 Samsung HBM thermal modeling synthesis
- Completed requested report: `reports/Samsung HBM thermal modeling methods.md`.
- The cited Samsung-affiliated work is useful as method precedent only: detailed-to-effective layer modeling, separate joint resistance, TTV/compact model validation. It does not independently validate IEDM's layer-specific properties or justify copying reported percentages.
- Source access varies: full text for 2022/2025 IEEE Access substrate studies; abstracts/metadata for iTherm 2022, ECTC 2023 joint/AP, ECTC 2024 custom HBM, ECTC 2025 3D network, and ECTC 2026 GPU-server study. IEEE HIR provides an official summary of iTherm, not a substitute for its paper.
- Next concrete task: create a frozen IEDM baseline versus modified Run_008 layer/interface model-contract diff, then pick one interface coupon and a separate multi-location TTV holdout. Preserve unresolved paper metric definitions and experimental uncertainty as unknown.
- Laminate terminology/thermal resistance (2026-11-15): Fig.2(c) “Laminate” is interpreted as the package organic substrate, not the motherboard PCB and not one build-up sublayer. Motherboard/BGA are not explicit solids in this reduced model; h=200 W/m²K is applied directly to the laminate bottom as an idealized board/air-side boundary. Using t=0.3mm and isotropic k=13 W/mK gives R''z=2.31e-5 m²K/W, Rz=0.00546 K/W over 65×65mm², lateral sheet resistance ≈256 K/W per square; same-area h=200 convection R≈1.183 K/W, so this modeled bottom path is convection-dominated. Derivation and caveats are in Research_Log.md.
- New proposed first bottom-up model (2026-11-15): periodic RVE around repeated HBM bonding joint, potentially with half-die buffer regions on each side. Model the real composite (Cu bump/pad + underfill/NCF or hybrid-bond Cu/dielectric + interfaces), not “Cu bump k” alone. Important output distinction: whole sandwich k_eff includes the die buffer halves; if die are also explicit in package model, that would double-count. Prefer reporting joint R'' between defined joint reference planes and/or clearly named sandwich-equivalent k_eff. Need actual pitch/geometry/process data, then periodic side BC, cross-plane/in-plane homogenization, mesh/RVE convergence, and independent coupon/TTV validation. Benchmark methods against full iTherm 2022 paper; numerical k_eff alone is not experimental validation. Details/references in Research_Log.md 2026-11-15 RVE entry.
- 2026-11-15: compiled public starting values for silicon/TSV/BEOL/microbump in `20_Projects/P10_CoolingSimulation/References/HBM_microstructure_reference_values.md`. Examples: HBM in-plane memory-layer k≈140 and whole-stack k_eff≈100/7 (in-plane/through-plane); a specific 20Hi simulation TSV pitch40µm, d6µm, liner0.5µm, Si45µm; measured BEOL layer effective k≈1–2 across 28–3nm nodes; measured bump d≈25µm, pitch50/71/100µm, height≈16.1µm, joint R'' 8/15.5/19 °C·mm²/W. These are not universal values. iTherm 2022 full paper is still needed to identify exact geometry, extraction BCs, and its accuracy metric.
- Continued reference-value work added example FEA material inputs (Si 148, Cu 400, Ni 90, solder 48, NCF 0.2 W/mK; alternate study NCF 0.5/solder 58) and an input register for a screening microbump RVE. These are paper-specific simulation values, not measured universal values. Do not mix dimensions/materials across TC-NCF and MR-MUF; choose which process family the cell represents before geometry creation. iTherm HIR schematic lacks exact dimensions, so full paper/author slides remain the priority source gap.

## 2026-11-15 TIM2와 IEDM 냉각 경계 해석
- 실제 lid–coldplate 접합에는 보통 TIM2/contact interface가 필요하다는 사용자 지적에 동의. 다만 IEDM의 “convection applied to lid surface, h=30,000”은 coldplate와 TIM2를 명시적으로 그린 모델이 아니라 lid 표면에 냉각을 lump한 단순 경계로 읽어야 한다. 본문 인용만으로 TIM2가 h에 포함됐는지 확정 불가.
- `Run_008_Reference`는 lid 위 TIM2=40µm, k=5.2 W/mK 추가 후 그 위에 h=30,000 적용한 modified physical-stack case이며, IEDM baseline reproduction과 구별한다.
- 같은 면적 1D 직렬 저항의 조건부 예시에서 R''TIM2=7.69e-6, R''film=3.33e-5 m²K/W, h_eff≈24,375 W/m²K. 접촉저항과 coldplate spread는 제외.
- 근거/해석 상세는 P10 `Research_Log.md` 2026-11-15 TIM2 절. Coldplate/TIM 구성은 topology-dependent이며 IBM lid-integral coldplate 사례는 TIM2 제거가 가능한 예를 보인다. 다음에는 paper reference [5] 원문을 확인해 h가 fluid-side인지 system-effective인지 분리한다.

## 2026-11-15 IEDM layer property matrix completed
- New durable artifact: `20_Projects/P10_CoolingSimulation/References/IEDM_layer_property_verification_matrix.md`. It maps all 17 IEDM Fig.2(c) layers to IEDM thickness/k, public measured or structure-specific literature values, and a specific detailed-model/measurement validation route.
- Core finding: several values have useful independent analogues, but none of the analogues should be silently substituted across different HBM process generations or layer definitions. HBM 3ω/X-ray work gives memory-layer in-plane k=140±13 and bump-layer through-plane k≈2; 2025 IEDM layer-resolved BEOL measurement reports 1–2 for many layers; hybrid-bond work reports relative joint resistance; 2026 ASME TTV contrasts Si ~150 with organic substrates ~0.3–1.4 W/mK.
- Priority uncertainty items: laminate 13, uBump cross-plane 19.28, TIM 9.71, GPU FEOL 7.9, BSPDN 83/71. Treat these as provenance/definition questions, not demonstrated errors.
- Next step: read IEDM reference sources/provenance for each Fig.2(c) input; then select one bonding process (retain microbump baseline or branch to hybrid bond) and specify RVE geometry/reference planes/BC before building it. No solver run performed.

## 2026-11-18 외부 입력 보고서 v2 audit — source status update
- Reviewed user-provided Downloads report against our IEDM property matrix and primary sources. Report is a useful evidence map and responsibly marks many gaps, but not ready as a single realistic HBM–GPU Icepak deck: it combines HBM2 measured teardown, HBM3E manufacturer announcements, HBM4 secondary reports, and distinct chiplet FEA/test vehicles.
- Critical correction: Chalise & Cahill arXiv:2303.06785, which our earlier notes treated as a measured HBM thermal-property reference, is withdrawn. The arXiv record says the X-ray tomography scale bar was wrong and the analyzed structure lengths were wrong. The cited manuscript also states total stack thickness 700µm while reported layers (120+3×80+150 + 4×65µm interfaces) sum to 770µm. Mark die/gap geometry and thickness-derived conductivity values (140, 2, 100/7 W/mK) provisional until corrected source/author confirmation. Updated both reference matrices accordingly; do not use as calibration truth.
- Confirmed primary-spec examples: Micron HBM3E brief states form factor 11×11×0.72mm and (T_{OPER}=0–105°C); it is operating-temperature spec, not universal junction/throttle limit. Samsung official HBM3E 12H announcement says 7µm chip-to-chip gap; do not equate this automatically with neat polymer/NCF BLT. Feng et al. 2024 2.5D chiplet model's 5.2 TIM/5 W/mK bump/60µm bump layer/200µm interposer are its scenario inputs, not HBM product measurements. MFIT abstraction errors compare detailed-vs-homogenized simulation, not validation against physical hardware.
- Next required move for physical realism: select target package/process family (IEDM reconstruction vs specific commercial stack), then use one internally consistent geometry/power/cooling set; verify highest-impact uncertain inputs by coupon/TTV or documented provenance. Keep incompatible process generation values as separate variants.

## 2026-11-18 사용자 결정: 상용 HBM3/HBM4 모델을 우선
- 목표 구조: 현실적인 상용 HBM 기준. HBM3와 HBM4 각각 별도 세대 모델로 만들고 구세대 HBM2 자료를 geometry baseline으로 섞지 않는다.
- 표준 identifiers checked online: HBM3 JESD238B.01 (2025-04 revision); HBM4 JESD270-4 (2025). Extracted standard tables indicate HBM3 4/8/12-Hi 720µm nominal (695–745µm), HBM3 16-Hi TBD; HBM4 4/8/12/16-Hi 775µm nominal (750–800µm). Verify against user's licensed copies and revision/notes before freezing.
- JEDEC does not provide all thermal inputs or vendor process microstructure. Treat standard envelope/footprint/bump map as constraints; source bonding and layer internals from target vendor/process publications or mark them as assumptions/sensitivity/RVE targets.
- Next: prepare an HBM3 vs HBM4 standards extraction table (stack height, footprint/dimensions, stack count/base-die definition, bump map, revision), then select comparable target stacks and define same GPU/cooling/power comparison envelope. Keep public product specs distinct from unpublished process inputs.
- Source links and scope in P10 `Research_Log.md` 2026-11-18 entry. Prior HBM2 arXiv thermal-conductivity source remains withdrawn/provisional and is not a validation target.

## 2026-11-18 상용 HBM3/HBM4 모델 보고서 완료
- New report: `20_Projects/P10_CoolingSimulation/05_Reports/상용_HBM3_HBM4_열모델_기준선_보고서.md`.
- Captures user's decision to prioritize contemporary commercial HBM3 and HBM4 as separate generation models; IEDM stays a separate reproduction context. HBM3/HBM4 standard envelope dimensions are marked provisional until checked against the user's licensed standard revisions and notes.
- Report separates JEDEC-defined package constraints from unpublished die/bond/TSV/BEOL thermal properties and lays out standard extraction → process selection → property register → RVE/detailed-to-effective model → independent coupon/TTV validation.
- No Icepak runs or physical property validation were performed. Next: extract exact pages/tables from user's JEDEC copies; then decide comparable stack counts and common GPU/cooling/power conditions.

## 2026-11-18 Word본 생성
- Created `20_Projects/P10_CoolingSimulation/05_Reports/상용_HBM3_HBM4_열모델_기준선_보고서.docx` from the Markdown report, including one comparison table and five external hyperlinks.
- DOCX package/XML integrity and extracted text verified. Visual rendering was unavailable: LibreOffice is absent; its wrapper failed on Windows socket/temp profile permissions, and Word COM was unavailable. Mention this limit if relevant.

## 2026-11-18 HBM3/HBM4 geometry/process source audit
- Detailed evidence notes: `C:\Research\research_notes\HBM3 HBM4 참고문헌 보강\geometry_process.md`.
- Critical status: 30/37/55 µm claims have different provenance/configurations. 30 µm is SK Hynix's HBM3 12-layer conference claim; 37 µm MI300X-specific is not verified; patent KR20240087977A gives illustrative 55/38/27 µm by 8H/12H/16H, including thicker spacer-die embodiments. Do not treat as one product or standard spec.
- HBM3/JESD238A Table 96 supports 720µm nominal for 4/8/12-high (695–745 tolerance), 16-high TBD in that revision; current JESD238B.01 table still needs checking in user's licensed copy. HBM4/JESD270-4 Table 111 extracted via public secondary reproduction indicates 775µm nominal (750–800) for 4/8/12/16-high; verify against official standard copy before freeze.
- Separate vendor routes: Samsung HBM3E 12H TC-NCF and announced 7µm chip gap; SK Hynix HBM4 Advanced MR-MUF. Samsung ISSCC 2026 paper/press kit offers 12-DRAM stack, 6th-gen 10nm core and 4nm logic base, but no cross-section dimensions. SK official HBM4 page confirms Advanced MR-MUF and up to 16Hi, no internal dimensional data.
- HBM4 16Hi absolute die/gap numbers from FMS roadmap and Hot Chips coverage conflict and lack accessible original vendor slide; hold out of baseline.
- Next action: use original/current JEDEC copies plus an exact target vendor product and obtain primary slides or a teardown/cross-section. Don't infer proprietary layer geometry from nominal total stack height.

## 2026-11-18 HBM3/HBM4 thermal properties reference expansion
- Research note: `research_notes/HBM3 HBM4 참고문헌 보강/thermal_properties.md` adds primary-source review for measured/effective thermal k, joint areal resistance, commercial bonding processes, detailed RVE/coupon modeling, validation strength, and claims in the user's Icepak input report that should be downgraded/replaced.
- Most useful primary process evidence: SK hynix IEDM 2023 HBM2E 8-Hi TC-NCF/MR-MUF comparison and ECTC 2023 8-Hi proxy package. ECTC test reports mean DRAM Tj 14°C lower with MR-MUF at same IDD4 condition, 2.0Gbps, 1.26V; ECTC vehicle height/gap 720/15µm. IEDM handout lists gap-fill k 0.3 vs 0.7–2.0 W/mK and relative R 1 vs 0.5–0.64, but these are vendor/process-specific disclosures, not universal or independently measured material inputs.
- Useful measurement precedents: IBM microbump+underfill joint R'' at three pitches; Oprins W2W hybrid bonding interface thermometry+FEM; Amkor TIM TTV assembled resistance vs BLT/void/contact; IEDM 2025 BEOL layer-resolved TDTR/SSTR. None is a full vendor HBM3/4 thermal property dataset.
- Samsung ISSCC 2026 HBM4 paper is architecture/process context (12 DRAM, 1c core, 4nm logic base), not thermal-property disclosure. SK hynix official HBM4 says Advanced MR-MUF but lacks numeric internal properties. 2026 ECTC Samsung HCB/TCB test-vehicle paper abstract reports experimental server-level validation; full text needed for numeric/error details.
- Preserve critical distinction: detailed RVE vs homogenized model agreement verifies numerical abstraction only; validation against measured coupon/TTV/package data is separate. Do not use withdrawn Chalise & Cahill HBM2 values (140/2/100/7 W/mK, withdrawn after tomography scale-bar error) as calibration truth.
- Next: obtain iTherm 2022 full text and ECTC 2026 full paper; choose exact HBM3 and HBM4 vendor/process branches; complete a provenance-tagged input matrix with explicit direction, reference planes, temperature, and test conditions.

## 2026-11-18 HBM Icepak 입력자료 출처 보강
- User-provided Downloads report v2 was audited; untouched source remains in Downloads. Added `20_Projects/P10_CoolingSimulation/05_Reports/HBM_GPU_Icepak_입력자료_보고서_출처보강_v3.md` with claim-specific references [35]–[45], source scope/limitations, provenance fields, and unresolved HBM3/HBM4 inputs.
- Key sources added: SK hynix IEDM 2023 (HBM3/3E package/bump and vendor TC-NCF vs MR-MUF comparison), Samsung HBM3E 12H official release, SK hynix HBM3E 12H volume-production release, Samsung ISSCC 2026 HBM4 press kit, SK hynix HBM4 product page, iTherm 2022 measured HBM thermal model (abstract only), IEDM 2025 BEOL thermal metrology (abstract only), Micron HBM3E brief, measured HBM2/HBM3E system power preprint, chiplet TIM study, NVIDIA/AMD GPU datasheets.
- Do not overstate: manufacturer conference/press numbers are primary vendor claims, not independent validation; HBM4 ISSCC summary has architecture but no layerwise k; SK's 40% is relative thinning and Samsung's 7µm is a specific reported chip gap, not universal cured NCF BLT; H200 248W is whole HBM subsystem under a specific workload, not per stack. The HBM2 arXiv reference 2303.06785 is withdrawn; its geometry and derived k values are provisional, excluded from calibration truth.
- Remaining critical gaps: exact commercial HBM3/HBM4 die/base die thickness and TSV/bond geometry, layer-directional thermal properties, stack/die power maps, and iTherm 2022 full-text accuracy metric. No simulation or physical validation was performed in this source-audit task.
- Next: reconcile this supplement with `05_Reports/상용_HBM3_HBM4_열모델_기준선_보고서.md`; extract dimensions/notes from the user's official JEDEC copies; choose exact vendor + generation + stack count and retain distinct HBM3/HBM4 process variants. Keep estimates labeled as assumptions/sweeps until independently verified.

## 2026-11-18 supplementary interface/TIM evidence
- Reviewed `research_notes/HBM3 HBM4 참고문헌 보강/thermal_properties.md` and appended a compact supplementary section to `20_Projects/P10_CoolingSimulation/05_Reports/HBM_GPU_Icepak_입력자료_보고서_출처보강_v3.md` (references [46]–[49]).
- Added SK hynix-authored ECTC 2023 measured comparative 8-Hi proxy result (MR-MUF average DRAM Tj 14°C below TC-NCF at stated IDD4/2.0Gbps/VDD condition; not a bulk-k measurement), IBM 2012 microbump+underfill test-vehicle joint R'', Amkor TIM TTV bulk/contact-resistance method, and Samsung/SK generation-improvement claims explicitly limited to vendor reports.
- These supplement process/method evidence but do not close commercial HBM3/HBM4 layer-wise thermal properties. Keep measured test-vehicle R'', vendor comparison, material k and model input as separate evidence classes.

## 2026-11-18 attached source URL v3 Word comparison
- Created `20_Projects/P10_CoolingSimulation/05_Reports/HBM_GPU_열해석_자료대조_정확성검토_2026-11-18.docx` by comparing the user's Downloads DOCX against project source supplement and primary/public sources. Original Downloads file unchanged.
- Per user's direct instruction, the new report contains no content/references from earlier generations than HBM3. It includes evidence-class distinctions, claim-by-claim corrections, bounded use of HBM3/HBM4 product/standard inputs, and a separate model input schema.
- Checked ECTC 2023 original: HBM3 8-Hi proxy; 14°C average DRAM Tj delta at 2.0Gbps IDD4, VDD 1.26V. Do not call it a MUF bulk-k measurement. IEDM 2025 BEOL effective-k result is not specific to HBM. iTherm 2022 97% accuracy metric remains undefined in abstract.
- Structural validation: 5 tables, 19 hyperlinks, no HBM2 text in the DOCX. Visual inspection was not completed because packaged renderer lacks soffice and the existing Word windows were minimized/unavailable via CUA; tell user this limitation.
- Next: visually review in active Word window or supported renderer if available; verify package dimensions and notes against user's official licensed JEDEC copies before input freeze.

## 2026-11-18 lid selection regime literature scan
- User's research aim is a conditional design guide for when a heat-spreader lid is useful/dispensable, across cooling HTC and die power, resolving heat spreading/effective area versus added lid/TIM resistance.
- Literature scan found a closest direct precedent: Wei et al. ITHERM 2019, 2.5D Si-interposer test vehicle, lidded vs lidless direct jet cooling plus 625-case/flow DOE for lid thickness and lid/TIM properties; lidded showed 2.5–3× logic resistance under their particular test, mainly attributed to TIM. Follow-up ATE 2020 quantified normalized R across 300–1000 ml/min and showed lidded remains worse in that direct-jet setup, with TIM/lid's relative contribution increasing as flow cooling strengthens.
- Other relevant precedents: Wakil 2006 (package size, airflow, interface/lid thickness; abstract says outcome depends on heat sink/interface design), Huang & Gektin ASME 2018 (analytical lidded/lidless sensitivity/guidance, abstract only), Hong et al. ECTC 2018 (2.5D geometry design guideline and lid thickness/area study), Lin et al. EPTC 2024 (2.5D GPU/HBM liquid cooling; HTC dummy die + finned Cu lid claims allowable power 1200→1700W, not simple lid-vs-lidless boundary). See dated section “2026-11-18 lid 필요성·사용조건 문헌조사” in project Research_Log for source details and evidence limits.
- Provisional novelty assessment: did not locate a public study integrating same-coldplate lid/lidless comparisons with HTC × die-power regime map for modern GPU/HBM. This is a search-scoped gap, not proof of absence.
- Key analysis caution: the crossing of separately plotted `R_lid+TIM` and `R_conv` is not inherently the optimum or lid/no-lid boundary in nonuniform 3D heat flow. Use matched-system `R_j-to-coolant`, GPU peak and cooling-surface flux/temperature uniformity metrics, and clearly defined reference planes. Do not call 4 mm “uniform” without a specified metric and face.
- No simulation or new artifact created in this literature task. Further full-text access needed for Huang/Wakil and Amkor Galloway/Kanuparthi details; DOE source table for Wei 2019 has a likely extraction/print unit anomaly (TIM thickness max shown as 400 mm), so do not quote that maximum until visual full-text verification.

## 2026-11-19 시뮬레이션 모델 config 업데이트 (DLC + 12-high Stage-4) — 빌드 검증 완료, solve 대기
이 세션의 핵심 산출물. 사용자가 조사자료(Downloads md + SK 로드맵 Stage 4) 기반으로 B200 모델 구조·물성을 바꾸고 DLC 냉각 config로 전환했다.

- **대상 파일:** `20_Projects/P10_CoolingSimulation/01_Simulation/Icepak/B200_Model/b200_2die_8hbm.py` (C:\Research 로컬에서 수정).
- **변경 상수(전부 적용·검증됨):**
  - `N_DRAM` 8→**12** (12-high, SK Stage 4)
  - `T_DRAM_SI` 0.060→**0.035** (35µm core die)
  - `T_DRAM_UBUMP`(die-die C2C BLT) 0.015→**0.013** (13µm)
  - `T_DRAM_TOP` 0.060→**0.103** (상단 die를 키워 스택 **775µm** 클로저: 672+top=775)
  - `T_CARRIER` 0.875235→**0.931235** (GPU 총 **975µm** = HBM 775 + 200; 고정층 43.765µm)
  - `T_TIM2` 0.100→**0.000** (TIM2 **제거**)
  - `LID_W, LID_H` 60.3,64.95→**LAM_W, LAM_H (75×75, laminate 전체 크기)**
  - `T_AMB` 20→**45°C** (DLC 온수 냉매/HTC 기준온도)
  - `P_DRAM` 1.5→**2.0** (die당 고정=방향 a → **30W/stack** = base 6 + 2×12)
  - `K["Mold"]` (3.0)→**(1.0)** (NCF/MUF cured k ~0.7–1.3); **`K["MUF"]=(1.1,1.1)` 추가** (SK Stage-4 C2C). `COLORS`와 `material_table()` 키리스트에도 "MUF" 추가.
  - DRAM die-die 층 재료: `"uBump"`→**`"MUF"`** (build 루프 ~line 339).
  - `build()`: `T_TIM2>0`일 때만 TIM_ColdPlate 생성, 아니면 z_top=lid top.
  - 냉각 wall: `T_TIM2>0`이면 TIM_ColdPlate, 아니면 **HeatSpreader(lid) top에 Cool_Plate HTC 직접**. `H_TOP=15000`(DLC) 유지.
- **검증(dry-run, `hbm_gpu_2p5d_geometry.csv`):** HBM 스택 **775.0µm**, GPU **975.0µm**, GPU−HBM **200.0µm**, TIM_ColdPlate **0개**, die-die 재료 **im_MUF**, 겹침/에러 **0건**. 총전력 **1068W** (GPU 414×2=828 + HBM 30×8=240).
- **전력 기준 메모:** die당 고정(방향 a). IEDM 논문은 HBM 40W/stack이지만 우리 값은 가정. 다른 기준(stack당 고정) 원하면 재설정 가능.

### solve 차단요인 (미해결 — 다음 AI가 먼저 처리)
1. **동기화:** 수정은 `C:\Research`(이 머신)에만 있음. 실행 .ps1들은 `E:\0_DSIL_Member\Hyeongjun\Research\...\B200_Model`를 읽는데 **이 머신엔 그 폴더가 없음**(E: 드라이브는 있으나 0_DSIL_Member 없음) → `E:\0_DSIL_Member\...`는 **별도 원격 랩 PC**. 수정본을 원격에 동기화해야 함(git pull 추정, 사용자 확인 대기).
2. **기존 런처 비호환:** sweep `.ps1`(RUN_SWEEP/HTOP_SWEEP/LIDLESS/LID_EXTEND)은 `H_TOP`·`T_LID` 정규식 **패치** + `LID_W, LID_H = 60.3, 64.95` **검증** → lid를 LAM_W,LAM_H로 바꿔서 **"lid changed" throw로 멈춤**. `RUN_B200.bat`은 **build만**(solve/post 없음).
3. **→ 이 단일 config용 런처 미작성.** 필요: 기존 sweep ps1 구조(`Wait-Driver` build→`driver_2_solve`→`driver_3_post`+`post_hotcolumn`)에서 **패치/검증만 제거**한 단일 run 런처. 산출 `Export/object_temperatures.csv` + `hotcolumn_profile.csv`. (주의: 한글 주석 파일 UTF-8 I/O 필수; `ansysedt -ng`는 대화형 세션 필요·비동기 반환.)

### 병렬 작업 (파킹됨)
- 구조 검증 다이어그램: `C:\Users\user\Desktop\HBM_GPU_2p5D_structure.vsdx`(**4페이지**: ①패키지 측면 단면 ②HBM3/3E/4 내부 ③물성 마스터 표 ④8-Hi vs 12-Hi 비교) + 동명 `.drawio`(3페이지, 미갱신). 생성기 `06_Verification/make_structure_{diagram,vsdx}.py`, Visio COM 빌더 `06_Verification/build_vsdx_via_visio.ps1`, 셰이프 JSON `structure_shapes.json`.
- **2026-11-19 한글화 완료:** `make_structure_vsdx.py`의 모든 설명문·라벨을 한글로 번역(기술약어 HBM/GPU/TIM/BEOL/Si/Cu/k/um, 수치, 등급코드 [std]/[prod]/[meas]/[paper]/[infer]는 유지; "WARN"→"주의"로 바꾸며 색코딩 센티넬 조건도 "주의"로 수정). 페이지명도 한글. COM 빌더에 `Char.Font="맑은 고딕"` 추가. 페이지2 노트 박스 높이식 `//64`→`//34`(한글 줄바꿈). 영문 원하면 git에서 이전 버전 참조.
- **2026-11-19 가독성/정합성 개정(사용자 코멘트):** ①**1.5배 확대** — `make_structure_vsdx.py` 상단 `MULT=1.5`(box font×MULT), `SCALE=0.01*MULT`, 페이지 28x16.5in. ②**레이어 구분 강화** — COM 빌더 LineWeight 0.5pt→1pt. ③**die 값 12단 config 반영** — 기존 IEDM 재현값(코어41/하이브리드본드2/top169)을 **우리 12단 DLC 실측 config로 교체 + IEDM 원값 괄호 병기**: 코어 35µm, C2C MUF 13µm(k 1.1), top 103µm, 베이스 50µm, 12단 775µm, TIM2 제거, 라미 리드(모델 `b200_2die_8hbm.py` 값과 일치). 페이지2에 12단 모델 배너 추가. ④**참고문헌 URL 삽입** — `REFS`(R1~R12, 전체 URL)+`ref_box()` 헬퍼, 표의 `[paper]`를 `[R#]` 태그로 교체, 각 페이지 하단에 전체 URL 목록. R1=Chen IEDM2025, R2=Huang IEDM2025, R3=JESD238B.01, R4=JESD270-4, R5/R6=SK 12단, R7=SK ECTC2023, R8=IBM Colgan, R9=Synopsys/Huwin, R10=HIR2023, R11=Oprins, R12=Amkor. HBM 교차단면 라벨은 짧게(상세는 우측 표). 3페이지 PNG 검증 완료.
- **2026-11-19 모델 대조·오류수정(사용자: "시뮬 조건 그대로냐?"):** schematic을 `b200_2die_8hbm.py`와 층별 대조. '12단 교체' 때 낸 오류 3건 수정: ①**리드 재질** — 모델 `b200_2die_8hbm.py:380` HeatSpreader는 재질 `"Lid"`=**Cu k400**(75x75로 확대, 두께 sweep). 내가 "라미네이트 k13"으로 잘못 적었음(주석 line80 "laminate 75x75"는 **풋프린트** 뜻). → Cu k400으로 정정. ②**GPU Si 캐리어** — 모델 `T_CARRIER=0.931235`(931µm; 12단 975 top 정합), schematic 731 → 931로 정정. ③**TIM1 k** — 모델 `K["TIM"]=8`, 표에 IEDM 9.71로 적혀 있던 것 → 8(IEDM 9.71 병기)로 정정. ④HBM 측면 갭 라벨 "MUF"→"몰드/언더필 k1.0"(모델: 측면=Mold k1.0, die-die C2C=MUF k1.1). 나머지(코어35/C2C13/top103/베이스50/12단775/TIM2제거/uBump40 k0.59·19.28/BSPDN·FEOL·인터포저·Cu필러·라미/H_TOP·45C/414W·30W)는 모델과 일치 재확인. **교훈: '시뮬 조건 그대로'를 주장하기 전 모델 상수와 1:1 대조할 것.**
- **2026-11-19 블록 색=실제 물성 색(사용자 요청):** 단면도/스택의 블록 색을 모델 `b200_2die_8hbm.py`의 `COLORS` RGB(재질별)와 동일하게 매핑. 핵심: Si(k140)=DRAM/베이스/GPU캐리어/인터포저 공통 → 같은 파랑(#78AADC, Icepak과 동일). 리드 Cu=#AADCAA, TIM1=#FAD7A0, TIM2=#F5C382, uBump=#5AA08C, BSPDN본드=#8CBE78, BEOL_MXY=#E6788C, FEOL=#FA6E6E, BSPDN=#FAAAAA, Int_BEOL=#C8C8E6, CuPillar=#469682, Laminate=#BED28C, Mold=#D7D7C8, MUF(die-die C2C)=#FFCD96. 콜드플레이트=대류경계(재질 아님)→회색. 페이지1 좌측 범례를 "근거등급"에서 "재질 색"으로 교체(16재질+k). die-die 갭선=MUF색, 측면 갭=Mold색으로 분리. **정보 표/노트(물성표·세대스펙·generation notes)는 '블록'이 아니므로 근거등급 색 유지**(페이지2 "색=등급" 범례로 설명). `make_structure_vsdx.py` 상단 `M{}` 딕셔너리가 매핑 보유.
- **2026-11-19 페이지4 추가(8-Hi vs 12-Hi, 사용자 요청):** `make_structure_vsdx.py`에 `draw_hbm_stack()` 헬퍼로 두 스택을 재질 색으로 나란히 + 차이 표. 사용자 결정=**"동일 공정, 다이수만 8개"**(코어35/C2C MUF13/베이스50 동일, N_DRAM만 8). 8-Hi는 현 sim config 아님: 12-Hi 모델에서 코어 4개(각 51µm=Si35+BEOL3+C2C13) 제거로 유도한 **[추론]** 스택 ~571µm·GPU 캐리어 ~727µm·HBM 전력 22W(6+8×2). 12-Hi=775µm·931µm·30W(모델 확정). 실제 8-Hi 돌리려면 `N_DRAM=8` + `T_CARRIER` 재정합 필요. 도면에 가정/추론 명시. 현재 vsdx 4페이지.
- **색상 버그 해결됨(2026-11-19).** 근본 원인: `build_vsdx_via_visio.ps1`의 좌표 변수 `$B`(사각형 bottom)가 **PowerShell 변수명 대소문자 미구분** 때문에 박스 객체 `$b`를 덮어씀 → 이후 `$b.fill/.stroke/.text/.font`가 전부 null → 흰 채움·흰 선·글자 없음(= 흰색 증상). 좀비 프로세스는 원인 아님(격리테스트가 멀쩡했던 건 거기엔 `$b`/`$B` 충돌이 없어서였음). **수정:** 좌표 변수를 `$cx1,$cy1,$cx2,$cy2`로 개명. 3페이지 모두 색/글자/테두리 정상 렌더 확인(Visio COM Export PNG 검증). 산출물 `Desktop\HBM_GPU_2p5D_structure.vsdx`(51KB) + page1 프리뷰 PNG. Visio COM Quit 멈춤은 `$v.AlertResponse=7`로 해결(유지). **교훈: PowerShell 루프에서 단일문자 좌표 변수($B)와 객체 변수($b) 대소문자 충돌 주의.**
- 소스 조사자료(사용자 제공): `C:\Users\user\Downloads\HBM_GPU_Icepak_구조_발열_열물성_공개자료_조사_2026-11-18.md`. 웹 보강(2026-11-18): HBM4 775µm(12·16-Hi, 마이크로범프 유지), TC-NCF(저열저항·warpage민감) vs MR-MUF(열저항↑·warpage강함), 2048-bit/32Gb 16H=64GB.

### 상위 연구목표 (교수 코멘트 2026-11-18, 이 작업의 맥락)
냉각강도 **H**와 **die power** 평면에서 **lid 필요/불필요 regime을 구분하고 regime별 가이드** 제시가 최종 산출물. 핵심 물리: **dA(스프레더 확산에 의한 대류 유효면적↑) vs R_lid+TIM(추가 전도저항)**. 주의: 열저항 텀은 uniform 가정이라 얇은 lid엔 부정확. uniformity ~4mm knee는 lid/TIM2 온도 spread로 확인됨(0.25→4mm 급개선, 이후 완만). 이번 DLC(H 큰 영역)+고power config는 "강냉에서도 power 오르면 lid 유효"를 보는 regime 포인트. HTC sweep(`RUN_HTOP_SWEEP`, 단 위 비호환 이슈 동일) 대기.

### 다음 AI용 프롬프트 (2026-11-19)
1. 사용자에게 **원격 동기화 방식**(git pull? 수동?) 확인 → 수정된 b200 모델을 원격 랩 PC(E:\0_DSIL_Member\...)에 반영.
2. **단일 run 런처** 제작: sweep ps1에서 패치/lid검증 제거, build→solve→post. (lid 검증 라인 `if ($t -notmatch 'LID_W, LID_H = 60\.3, 64\.95')` 삭제, H_TOP/T_LID 패치 블록 삭제.)
3. 사용자가 RDP로 solve 트리거 → `Export/object_temperatures.csv`·`post_done.txt`로 성공 판정, gpu_max=group∈{gpu,src_gpu} Tmax 최대. 백그라운드 폴링으로 자동 회수 가능.
4. `Research_Log.md`에 이 config와 결과 기록(아직 미반영).
5. Visio 색상 버그 해결 완료(2026-11-19): `$B`/`$b` 대소문자 변수 충돌 → 좌표 변수 개명으로 수정, 3페이지 색 정상. vsdx `Desktop\HBM_GPU_2p5D_structure.vsdx` 재생성됨.
