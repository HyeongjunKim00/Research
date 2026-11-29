# HBM 미세구조 모델 참고값

**열람일:** 2026-11-15  
**목적:** iTherm 2022의 “silicon, TSV metal volume fraction, BEOL on-chip structure, micro bump configuration”을 자체 RVE/상세 모델링으로 이어가기 위한 1차 참고 데이터 정리.

> **중요 출처 상태 수정 (2026-11-18):** 아래 Chalise & Cahill HBM2 3ω/X-ray 자료(arXiv:2303.06785)는 저자가 X-ray tomography scale bar 오류로 구조 길이 분석이 잘못되었다며 withdrawn 처리했다. 따라서 HBM2의 die 두께, bump gap, 3ω로 추출한 k 및 whole-stack effective k는 수정된 대체 논문/저자 확인 전까지 **잠정값**이다. 기존 표의 [A]급 실측처럼 보이는 문구는 이 주의사항에 따라 낮춰 읽어야 한다. [arXiv record](https://arxiv.org/abs/2303.06785)

## 먼저 읽을 점

아래 숫자는 여러 논문·세대·구조에서 나온 **출발 범위/예시값**이지, 하나의 실제 HBM stack에 동시에 적용할 값이 아니다. 특히 k와 R''는 측정 방향, 온도, 접합 공정, underfill/NCF, bump 형상에 종속된다. 원 논문 iTherm 2022의 전문은 아직 확보하지 못했다. IEEE HIR 2023의 도식/설명은 방법을 요약하지만, iTherm의 모든 치수·추출 세부사항을 대체하지 않는다.

## 참고 데이터

| 모델 구성요소 | 문헌에서 확인된 값/범위 | 근거와 조건 | 우리 모델에서의 사용법/주의 |
|---|---|---|---|
| Silicon / HBM die | **잠정 보고값:** HBM memory layer in-plane k ≈ **140 W/m·K**; whole HBM effective k ≈ **100 in-plane / 7 through-plane W/m·K** | Chalise & Cahill의 3ω + X-ray tomography 보고값. arXiv version withdrawn due to incorrect tomography scale bar; dimensions and derived conductivity require correction/confirmation. [arXiv withdrawal notice](https://arxiv.org/abs/2303.06785) | Corrected replacement 확인 전에는 RVE calibration/validation target으로 사용하지 말 것. 140은 bulk silicon 전 방향 물성도 아니며, HBM measured claim 자체의 source status도 unresolved. |
| Silicon / HBM die thickness | 한 20Hi HBM 시뮬레이션 예: **45 µm Si** per memory layer. 별도 20Hi 설계 탐색은 상부 15층 10 µm + 하부 5층 50 µm를 사용 | 2024 VLSI conference paper Fig.6/9. [자료 PDF](https://raas-cip.org/jp/news/pdf/%2820240618%29JFS3.5_Tues_Takagi.pdf) | 구조 최적화 사례값. HBM 세대·stack-height와 맞는 실제 제품 치수인지는 제품별 확인 필요. |
| TSV geometry / Cu fraction | 한 HBM simulation: TSV pitch **40 µm**, nominal diameter **6 µm**, liner **0.5 µm**, Si **45 µm**. 다른 구조안에서는 TSV d=8 µm도 사용 | 위 VLSI 2024 paper. | 정사각 배열, 원형 via일 때 gross area fraction `f=πd²/(4p²)`: 6/40이면 1.77%; 0.5µm liner가 외경에 포함되어 Cu core d≈5µm라면 Cu fraction≈1.23%. Diameter 정의가 모호하므로 둘 다 범위 표시. Liner와 Cu를 나눠 explicit geometry로 그리면 단순 Cu fraction만으로 tensor k를 정하지 말 것. |
| TSV homogenization example | TSV RVE **50×50×50 µm³**, reported Cu metal volume fraction **3.14%**; materials Si/Cu/SiO₂. Example k: Cu 386, Si 130, SiO₂ 1.5 W/m·K | 2.5D package thermal homogenization study. [논문 페이지](https://pmc.ncbi.nlm.nih.gov/articles/PMC13413784/) | Generic 2.5D example, not a universal HBM design rule. Useful for checking our cell setup and anisotropic homogenization workflow. |
| BEOL effective conductivity | Layer-resolved measurements on six chips across **28–3 nm** process nodes found many effective interconnect-layer k values around **1–2 W/m·K** | IEDM 2025, TDTR layer mapping + SSTR cumulative resistance. [IEEE Xplore abstract](https://ieeexplore.ieee.org/abstract/document/11353753) | Strong order-of-magnitude plausibility reference for homogenized BEOL. Does not validate a specific HBM DRAM/base-die BEOL: layer stack, metal density, direction, and metrology target may differ. |
| BEOL range / structure | A recent full-chip extraction paper describes typical equivalent BEOL k range **0.1–10 W/m·K** and models detailed via connectivity | Zhu et al., ICCAD 2025 manuscript. [PDF](https://yibolin.com/publications/papers/THERMAL_ICCAD2025_Zhu.pdf) | Broad architecture-dependent span; not a recommended nominal value. Need distinguish in-plane vs through-plane and individual BEOL sublayers vs total stack. |
| Microbump geometry and measured joint R'' | Pb-free microbump diameter ≈ **25 µm**; pitches **50/71/100 µm**; average height **16.1 µm**. With underfill, reported unit thermal resistance **8.0/15.5/19.0 °C·mm²/W** respectively | Four high-chip stacks; measurements with/without underfill. IBM Research / SEMI-THERM 2012. [IBM record](https://research.ibm.com/publications/measurement-of-microbump-thermal-resistance-in-3d-chip-stacks) | Directly supports that joint resistance changes with pitch and includes the parallel underfill path. These are a specific Pb-free test vehicle, not an HBM4 or hybrid-bond property. Unit conversion: 1 °C·mm²/W = 10⁻⁶ m²K/W. |
| HBM gap-fill / bump fraction | HBM2E comparison table: TC-NCF gap-fill k **0.3 W/m·K**, bump area portion **<10%**; MR-MUF gap-fill k **0.7–2.0 W/m·K**, thermal-bump portion **~20% or more**; reported 8Hi relative stack thermal resistance MR-MUF **0.5–0.64** vs TC-NCF=1 | SK hynix 2023 conference submission material. [IEDM 2023 handout PDF](https://iedm23.mapyourshow.com/mys_shared/iedm23/handouts/15-6_Tue_14482.pdf) | Manufacturer/process-specific comparison; useful to justify including both metal fraction and gap-fill path. Relative R is not an absolute property and should not be transferred to another HBM generation. |
| iTherm “cookie” model contents | HIR reproduction of Fig.26 shows, through the joint: Si / Cu / Ni / NCF / solder / Ni / Cu / Si, and includes BEOL/joint detail before extracting a layer-effective k | IEEE HIR 2023 Ch.20 §2.10 / Fig.26. [Official HIR chapter](https://eps.ieee.org/wp-content/uploads/2025/11/ch20_thermal.pdf) | This is the closest method precedent. HIR says effective k includes 3D/lateral spreading and is used in integrated HBM model. Do not treat it as pure material k. HIR’s “~97%” wording/metric is not fully defined there. |

## Cookie-cell 재료를 넣을 때 쓸 수 있는 초기 proxy

아래 k는 iTherm 값이 아니라, 공개된 HBM thermal FEA 연구에서 사용한 **모델 입력 예시**다. 실제 공정 재료의 lot/process/온도별 실측값으로 취급하지 않는다.

| 재료 | k (W/m·K) | 확인 범위 | 주의 |
|---|---:|---|---|
| Si | 148 | HBM simulation material table | 결정 방향·온도·도핑에 따른 변화 가능. |
| Cu | 400 | HBM simulation material table | bulk-like proxy; nanoscale Cu/liner/interface에서 그대로 성립한다고 가정하지 않는다. |
| Ni | 90 | HBM simulation material table | 도금층의 미세조직/두께 효과는 미포함. |
| solder | 48 | 해당 연구의 solder/모델 material value | alloy/공정별로 변함. 다른 연구에서는 SAC solder 값 58–60도 사용됨. |
| NCF | 0.2 | 한 HBM thermal FEA 사례 | 다른 HBM FEA에서는 0.5; 조성·filler·경화·공극에 따라 달라짐. |
| EMC | 0.9 | 한 HBM FEA 사례 | HBM 측면 mold로 쓰일 수 있지만 iTherm cookie joint NCF와 같은 층 아님. |

근거: JSTS 공개 HBM thermal FEA article은 microbump를 solder+Ni, NCF 접착층으로 단순화하고 표에 Si 148, Cu 400, NCF 0.2, Ni 90, solder 48 W/m·K를 사용한다. [JSTS article](https://www.jsts.org/jsts/XmlViewer/f436715). 다른 HBM package study의 Si 145, Ni 90, solder 58, NCF 0.5, EMC 0.8 값은 [JSTS article](https://www.jsts.org/jsts/XmlViewer/f451682)에서 확인된다. 두 표는 재료별 실제값의 범위 추정치가 아니라 각각의 시뮬레이션 입력 예시다.

## What this implies for our first RVE

1. **TSV RVE:** obtain actual via pitch, outer diameter, Cu core diameter, liner/barrier thickness, Si thickness, and TSV density/layout. Apply a temperature gradient separately in x, y, z; report a conductivity tensor and the exact reference planes.
2. **BEOL RVE:** use actual or representative metal/via/ILD layers and metal fractions. Fit an orthotropic effective tensor; do not use bulk Cu k for a whole BEOL layer. The IEDM 2025 1–2 W/m·K measurements support the low effective scale, but not our exact stack.
3. **Joint RVE:** include full repeat pitch in x-y and Cu bump/pad + solder + underfill/NCF + interface layers. The output can be joint areal resistance R'' or joint-only k_eff. If silicon “half-dies” are included as buffers, extract R'' only between joint reference planes; otherwise the effective value includes the silicon buffers and would double-count them when reinserted into a package model.
4. **Validation:** simulation/RVE extraction is a prediction. Compare coupon or stack test measurements in an independent condition. The IBM bump study shows a practical measured joint-R'' precedent; iTherm reports HBM SiP testing, but its detailed test and extraction protocol still requires the full paper.

## 첫 microbump RVE를 설계할 때의 입력 레지스터

| 입력 | 현재 공개 출발점 | RVE에서 입력할 때 |
|---|---|---|
| Cell footprint | IBM test vehicle pitch 50/71/100µm; 별도 HBM simulation pitch 40µm | 정사각 반복 pitch를 x/y 주기 길이로 사용. 실제 HBM pitch를 확보하면 대체. |
| Cu bump / solder / Ni geometry | IBM d≈25µm, h≈16.1µm; iTherm HIR schematic은 Cu/Ni/Solder/NCF 스택을 나타내나 치수 미공개 | 서로 다른 연구에서 d와 h를 임의 조합하지 말 것. 단일 proxy geometry로 명확히 태그하거나 치수를 독립 sweep. |
| Gap fill | NCF FEA proxy k=0.2–0.5; TC-NCF/MR-MUF source-specific table gives 0.3 vs 0.7–2.0 | 한 구조에는 해당 bonding process의 한 gap-fill만 지정. NCF와 MUF를 한 RVE에 동시에 넣지 않는다. |
| BEOL/Pad/UBM | iTherm HIR figure includes BEOL and Cu/Ni contact details, but dimensions/properties absent | First idealized RVE may omit BEOL and report this limitation; higher fidelity requires actual pad/BEOL stack and metal density. |
| Interfaces | Exact iTherm interface R values not found | Initially perfect-contact boundary inside solid phases, then add measured/assumed TBR as explicit sensitivity. Do not silently absorb contact resistance into NCF k. |
| Outputs | Joint areal resistance R''; optionally k_eff=t_joint/R'' | Define joint reference planes at silicon/BEOL interface. Report both geometry and area used for normalization. Avoid counting silicon buffer in joint k. |

These are inputs for a **screening RVE**, not a validated replica of iTherm or a particular commercial HBM. The next useful research step is acquire iTherm full text or author slides to recover its exact dimensions/BCs; meanwhile an explicitly labeled proxy geometry can be built only after agreeing which process family (TC-NCF or MR-MUF) is represented.

## iTherm 2022 source status

Kim et al., “Thermal Modeling and Analysis of High Bandwidth Memory in 2.5D Si-interposer Systems,” DOI [10.1109/iTherm54085.2022.9899586](https://doi.org/10.1109/iTherm54085.2022.9899586). IEEE abstract reports measurement-based HBM SiP modeling, an experimental 2-ASIC/8-HBM system, a stack thermal-resistance method, and 97% temperature prediction accuracy. IEEE HIR 2023 summarizes the cookie-model/effective-k workflow and says validated against tests, but its “97% compared to detailed model” phrasing differs from the abstract. Until the full paper is inspected, exact geometry, extraction BCs, and the 97% metric remain unknown.
