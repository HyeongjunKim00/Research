# HBM/GPU Icepak 공개자료 source register

조사일: 2026-11-18. 본 노트는 Icepak 형상·발열·열물성 입력을 위한 출처와 적용범위를 기록한다. old generation 관련 표·측정·비교 자료는 본 조사 범위에서 제외했다.

## 고정 가능한 외형과 제품 사례

- HBM3 JEDEC JESD238B.01 (2025 revision): 10.975 mm급 footprint, 4/8/12-high package height nominal 720 µm (695–745 µm)로 공개본에서 확인. 16-high 및 상세 주석은 사용자 보유 정식본 확인 전 입력 동결 금지. 공식 카탈로그: https://store.accuristech.com/standards/jedec-jesd238b-01?product_id=3017543
- HBM4 JESD270-4: 공개 표준 발췌의 Table 111에서 24Gb/die 폭 12.775 mm, 32Gb/die 폭 14.175 mm, 길이 10.975 mm, 4/8/12/16-high 높이 775 µm nominal (750–800 µm); high count는 memory die이며 base/interface die가 추가될 수 있음. 발췌: https://www.huwin.co.kr/doc/2_synopsys_trend_huwin_public.pdf
- Micron HBM3E product brief: 8H/12H, 11×11×0.72 mm, 24/36 GB, operating range. 제품 page/brief: https://assets.micron.com/adobe/assets/urn%3Aaaid%3Aaem%3Ab710d8f2-7f66-44c1-a234-456e2b986347/original/as/hbm3e-product-brief.pdf
- SK hynix ECTC 2023 HBM3 8Hi proxy: 10.8×9.8 mm logic chip, 10.5×9.5 mm memory chip, 720 µm package, 15 µm die gap; MR-MUF vs TC-NCF matched IDD4, 2.0 Gbps, 1.26 VDD에서 평균 DRAM Tj 14°C 차이. 이는 특정 test vehicle 비교이며 MUF k 측정은 아니다. https://conferences.computer.org/ectc/pdfs/ECTC2023-1NkkviSxgDnmPjptC1ysqm/349800a878/349800a878.pdf
- Samsung ISSCC 2026 press kit: 자사 HBM4 12 DRAM dies, 1c DRAM process, 4 nm logic base die. 세부 열물성/단면은 제시하지 않음. https://static1.squarespace.com/static/6130ef779c7a2574bd4b8888/t/69a9c050c62f5720adbc05eb/1772732500368/ISSCC2026PressKit.pdf
- 실물 2.5D accelerator 맥락: AMD MI300X 공식 page/datasheet는 192 GB HBM3, 5.3 TB/s, max TBP 750 W; 8 XCD architecture. TBP는 compute die 단독 열원이 아님. https://www.amd.com/en/products/accelerators/instinct/mi300/mi300x.html ; https://instinct.docs.amd.com/projects/system-acceptance/en/latest/gpus/mi300x.html
- NVIDIA H100 official architecture article: H100 SXM5 80 GB in five HBM3 stacks; datasheet class up to 700 W. Accelerator rating을 die power로 사용하지 말 것. https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/ ; https://resources.nvidia.com/en-us-gpu-resources/h100-datasheet-24306

## 열물성 및 test-vehicle 측정 근거

- IEDM 2025 HBM-on-GPU paper DOI 10.1109/IEDM50572.2025.11353711: model table에 등가 layer thickness와 in-/cross-plane k; 2.5D scenario GPU 414 W, HBM 40 W/stack, lid HTC 30,000 W/m²K, laminate bottom HTC 200 W/m²K, ambient 20°C. GPU spatial power map 자체는 공개되지 않음. https://imec-publications.be/entities/publication/30473574-9a4d-4f0c-bcc4-1b29345192bf/full
- IEDM 2025 BEOL metrology DOI 10.1109/IEDM50572.2025.11353753: TDTR layer mapping + SSTR cumulative resistance, six chips across 28–3 nm; most measured interconnect layers effective k≈1–2 W/mK. HBM-specific property deck은 아님. https://ieeexplore.ieee.org/abstract/document/11353753
- IBM SEMI-THERM 2012 microbump test vehicle: ~25 µm bump, pitch 50/71/100 µm, average height 16.1 µm, underfill 포함 R'' 8.0/15.5/19.0 °C·mm²/W. https://research.ibm.com/publications/measurement-of-microbump-thermal-resistance-in-3d-chip-stacks
- Oprins et al. ITHERM 2020 hybrid-bond thermal characterization, DOI 10.1109/ITherm45881.2020.9190392: Cu/dielectric test structures, interface thermal resistance method; use as test-vehicle evidence, not product k. https://doi.org/10.1109/ITherm45881.2020.9190392
- Amkor/IMAPS lidded FCBGA TTV: BLT/contact resistance split and assembled thermal-resistance examples. HBM-specific product value가 아닌 method precedent. https://imapsource.org/article/116398-high-performance-tim-for-lidded-fcbga-products/attachment/223693.pdf
- Kim et al. iTherm 2022, “Thermal Modeling and Analysis of High Bandwidth Memory in 2.5D Si-interposer Systems,” DOI 10.1109/iTherm54085.2022.9899586: 2 ASIC + 8 HBM SiP measurement based model; abstract states 97% accuracy, but accessible abstract does not define that metric precisely. https://ieeexplore.ieee.org/document/9899586/

## 연구 기록으로부터 옮긴 IEDM Fig.2(c) model values

이 값은 논문 표의 열해석 입력이며 제품별 독립 실측값으로 해석하지 않는다.

| Layer | t (µm) | k in-plane | k cross-plane |
|---|---:|---:|---:|
| Lid | 3000 | 400 | 400 |
| TIM1 | 200 | 9.71 | 9.71 |
| DRAM top-die Si | 169 | 140 | 140 |
| DRAM core-die Si | 41 | 140 | 140 |
| HBM die BEOL | 3 | 0.85 | 0.85 |
| Hybrid bonding | 2 | 4.8 | 4.8 |
| HBM base-die Si | 50 | 140 | 140 |
| Base-die BEOL | 5 | 1.5 | 1.5 |
| uBump | 40 | 0.59 | 19.28 |
| GPU Si carrier | 731.235 | 140 | 140 |
| BSPDN bonding | 0.5 | 1.4 | 1.4 |
| BEOL_MXY | 1.4 | 1.5 | 1.5 |
| GPU FEOL | 0.15 | 7.9 | 7.9 |
| BSPDN | 1.715 | 83 | 71 |
| Interposer BEOL | 5 | 1.2 | 1.2 |
| Si interposer | 95 | 140 | 140 |
| Cu pillar bump | 70 | 0.54 | 13.25 |
| Laminate | 300 | 13 | 13 |

## 출처 기반 권고

1. 논문 layer table을 baseline branch로 입력하고 product model과 혼합하지 않는다.
2. 상용 HBM3/HBM4에는 표준 외형과 vendor process branch를 사용하며, 미공개 k/BLT/TSV geometry/power map은 가정 또는 범위로 표시한다.
3. TDP/TBP를 die power로 오해하지 않는다. 열원은 GPU compute, I/O/base die, HBM memory die로 분리하고 power-map provenance를 남긴다.
4. 상세 RVE와 effective layer의 중복 적용을 피한다. k tensor 또는 joint R''의 reference planes를 정의한다.
5. HBM3/HBM4 외형 치수는 JEDEC 정식본의 current revision/footnotes와 다시 대조한 뒤 모델에 고정한다.

## SK hynix package-roadmap 5-stage data (user supplied)

| Stage | Stack count | Die t (µm) | uBump pitch (µm) | C2C BLT (µm) | MUF k (W/m·K) | Normalized Rth |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 50 | 30 | 15 | 0.7 | 1.00 |
| 2 | 8 | 50 | 25 | 15 | not supplied | 0.76 |
| 3 | 8 | 45 | 22 | 13 | 1.1 | 0.70 |
| 4 | 12 | 35 | 20 | 13 | 1.1* | 0.68 |
| 5 | >16 | 25 | <18 | <7 | 1.3 | 0.59 |

- The original slide/PDF and its stage labels, date/version, Rth normalization basis, reference planes, power and cooling conditions have not been located from the information supplied with the table. Preserve the numbers as user-provided roadmap data until primary-source page/figure is identified.
- Stage 4 is directly compatible with a 12-high geometry scenario, but stage number/count does not uniquely identify a commercial generation: SK hynix announced 12-layer HBM3 in 2023 and later 12-layer HBM3E; HBM4 definitions also include 12-high. First-party examples: https://news.skhynix.com/en/sk-hynix-develops-industrys-first-12-layer-hbm3/ ; https://news.skhynix.com/en/sk-hynix-begins-volume-production-of-the-world-first-12-layer-hbm3e/ ; HBM4 table extract: https://www.huwin.co.kr/doc/2_synopsys_trend_huwin_public.pdf
- For a provisional HBM3 12Hi geometry scenario, Stage 4's 12 die / 35 µm / 20 µm pitch / 13 µm C2C BLT are used. Per user instruction, Stage 4 MUF k is set to 1.1 W/m·K by carrying over Stage 3's value. Label this as an explicit modeling assumption, not a directly reported Stage 4 measurement.
- If common normalization/conditions hold, Stage 4 ratio 0.68 means 32% below Stage 1; it does not yield absolute K/W or R'' without Stage 1 absolute resistance, area/reference planes, and method. All geometry/material variables co-vary by stage, so this is not an isolated effect of any one variable.
- Stage 5 (>16) is not a label that can be assigned to the HBM4 standard envelope from this table alone; keep it outside the HBM3/HBM4 nominal branches until the original roadmap identifies its product stage.
- A related public research infographic exists but does not match all supplied values and is not an acceptable substitute for the missing primary source. Do not silently merge alternative roadmap numbers into the supplied table.
