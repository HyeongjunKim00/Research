# HBM/GPU Icepak 구조·발열·열물성 공개자료 조사

조사 기준일: 2026-11-18  
대상: 상용 HBM3/HBM4와 2.5D GPU 패키지의 Icepak 열모델 구성

## 1. 핵심 요약

공개 자료만으로 특정 상용 HBM3/HBM4의 완전한 3차원 단면, 모든 층의 방향별 열전도도, 각 다이의 실제 발열 지도까지 한꺼번에 확정할 수는 없다. 공개적으로 확보 가능한 입력은 세 부류로 나뉜다.

1. JEDEC와 제품 자료에서 고정할 수 있는 외형·stack count·일부 범프/높이 정보.
2. 논문이 열해석용 등가층으로 채택한 두께와 방향별 k.
3. 특정 test vehicle에서 측정한 접합부 열저항, 온도 차이, 공정 비교.

이 세 부류는 서로 대체할 수 없다. 특히 논문의 유효 k는 상용 제품의 직접 측정값과 같지 않고, 제품의 전체 전력(TDP/TBP)은 GPU 실리콘의 열원 값과 같지 않다. 따라서 Icepak에서는 **기준 논문 모델**과 **특정 제품을 겨냥한 상용 구조 모델**을 분리하고, 미공개 내부값은 출처 있는 범위 또는 민감도 입력으로 남겨야 한다.

가장 바로 쓸 수 있는 출발점은 IEDM 2025의 2.5D GPU+HBM 기준 stack 표다. 여기의 layer thickness, kx/ky, kz는 모델 재현용으로 정리하고, 실측·검증 상태를 별도 표시한다. 실제 HBM3/HBM4 구조의 외형은 JEDEC envelope와 공개 제품 자료로 덧씌운다. 공개 문헌상 가장 직접적인 검증 근거는 HBM test vehicle 온도 비교, microbump joint R'' 측정, BEOL 층별 TDTR/SSTR 측정이다.

## 2. 증거 표기와 모델 원칙

| 표기 | 의미 | Icepak에서의 용도 |
|---|---|---|
| [표준] | 공개 JEDEC 규격 또는 공식 규격 발췌 | package envelope/허용 치수. 보유 정식본·revision 대조 전 잠정 |
| [제품] | 제조사 제품 페이지·보도자료·논문 발표 | 해당 제품/공정의 공개 주장 또는 구조 단서 |
| [측정] | 특정 시편·test vehicle에서 실측 | 해당 시험 구조의 검증 기준. 제품 일반 물성으로 확대 금지 |
| [논문 입력] | 연구자가 열모델에 입력한 물성·치수 | 논문 모델 재현. 별도 측정으로 검증된 값이라는 뜻은 아님 |
| [추론/범위] | 공개 근거로 계산하거나 불확실성을 범위화 | 출처·계산식·가정을 함께 기록하고 기준값과 분리 |

Icepak 입력마다 방향, 온도, 층 경계면, 면적, 포함된 계면저항, k가 bulk인지 effective인지 기록한다. 접합 구조에는 단일 polymer k만 넣지 말고, 필요하면 joint의 areal resistance R''를 사용한다. 형상을 명시적으로 그린 RVE와 등가 k를 같은 층에 동시에 넣으면 열전도 경로를 중복 계산할 수 있다.

## 3. Icepak에서 만들 구조의 기준

### 3.1 2.5D GPU+HBM 패키지

아래에서 위 방향의 기본 배치는 다음과 같다.

| 위치 | 모델 객체 | Icepak 표현 | 근거/미확정 |
|---|---|---|---|
| 하부 | 유기 package substrate/laminate | 등가 orthotropic solid; 실제 build-up와 core를 분리할 데이터가 있으면 다층화 | IEDM 모델은 Laminate 300 µm, k=13/13. 실제 제품 substrate stack은 더 복잡 |
| 접속 | Cu pillar/C4 또는 package bump | 반복 범프를 explicit 또는 등가 접합층으로 모델링 | 논문 입력 70 µm, k=0.54/13.25. 형상·금속비율은 제품별 필요 |
| 중간 | Si interposer + interposer BEOL | Si와 등가 BEOL을 분리; TSV/RDL은 RVE 또는 유효층 | 논문 입력 95 µm Si + 5 µm BEOL |
| 상부 | GPU compute die 및 HBM stacks | GPU는 active layer/BEOL/Si 등가층, HBM은 base die+DRAM dies+bond joints | die별 전력 map·세부 cross-section은 제품 공개자료에서 제한적 |
| 냉각 | TIM1–lid–TIM2–cold plate 또는 등가 경계 | 냉각 하드웨어를 비교하려면 cold plate base를 양쪽 case에서 동일하게 둠 | IEDM 모델의 lid 상부 HTC는 축약 경계이며 별도 coldplate/TIM2를 직접 모델링한 것과 다름 |

GPU와 HBM이 같은 Si interposer 위에 나란히 놓이는 배치는 상용 2.5D accelerator의 유효한 시스템 수준 구조다. AMD MI300X는 HBM3를 포함한 공개 실물 사례이고, NVIDIA H100은 HBM3 기반 가속기 제품 공개 자료가 있다. 하지만 제품 보도자료가 die 간 세부 치수와 thermal property를 모두 제공하는 것은 아니다.

### 3.2 HBM stack 내부

HBM stack은 여러 DRAM core dies가 TSV를 통해 수직 연결되고, 하부 base/interface die를 통해 GPU/interposer 쪽과 통신하는 구조로 모델링한다. 내부 접합은 제품/공정에 따라 MR-MUF, TC-NCF, 또는 다른 bonding variant일 수 있다. HBM3와 HBM4가 같은 내부 재료·die 두께·접합 간격을 공유한다고 가정하지 않는다.

| 요소 | 공개적으로 확인 가능한 형상 단서 | Icepak 모델링 권고 |
|---|---|---|
| Stack 외형 | HBM3 nominal envelope 약 10.975×10.975 mm, 4/8/12-high height nominal 720 µm(공개 규격 발췌); HBM4 발췌 기준 24Gb die 폭 12.775 mm, 32Gb die 폭 14.175 mm, 길이 10.975 mm, 높이 nominal 775 µm | 외형은 표준 envelope로 고정하되 revision/footnote를 보유 규격에서 재확인 |
| Stack count | HBM3 제품은 8-high/12-high 공개 제품 사례. HBM4 규격 발췌는 4/8/12/16 memory die 구성을 표기 | “Hi”는 memory die 수를 의미할 수 있으며 base die는 추가될 수 있으므로 표준 note를 반영 |
| DRAM die 두께 | 제조사들은 12-high 제품의 die thinning을 공개하지만, 공개된 상대 개선율은 절대 두께를 정하지 않음 | 정확한 제품 단면이 없으면 동일두께 가정과 thickness range를 분리하고 총 height closure 확인 |
| Die-to-die gap/joint | SK hynix ECTC 2023 8-high HBM3 proxy는 15 µm chip-to-chip gap 및 720 µm package height를 보고 | 이는 해당 proxy test vehicle 값. 다른 제품의 bondline/underfill 두께로 전용하지 않음 |
| TSV | 공개 발표에는 stack당 TSV 개수 등의 제품 설명이 있으나, 전체 Cu core/liner/fill·배치의 열 단면은 부족 | 열확산 목적이면 TSV pitch/diameter/liner를 가진 periodic cell로 k tensor/R'' 산출 |
| Base die | 제품·세대별 logic/base die 공정이 다를 수 있음. Samsung ISSCC 2026 발표는 자사 HBM4의 4nm logic base die를 언급 | silicon/FEOL/BEOL/PHY를 분리할 데이터가 있으면 분리, 없으면 effective layer와 uncertainty 사용 |

HBM3 표준 envelope는 패키지 외형 기준이고 내부 die들의 실제 thickness split을 정하지 않는다. HBM4 외형 치수는 공개 표준 발췌본을 통해 확인했으며, Icepak 형상에 고정하기 전에 사용자의 정식 JEDEC 본문과 표 주석을 확인해야 한다.

## 4. 열모델의 물리 입력

### 4.1 IEDM 2025 논문 등가 stack 입력값

아래 값은 Chen et al. IEDM 2025 논문 Fig. 2(c)에서 사용한 열모델 입력이다. 논문 표의 in-plane/cross-plane k를 그대로 전사한 것이며, 각 값이 해당 상용 die/재료의 독립 실측 결과라는 뜻은 아니다. HBM die의 반복 횟수와 stack 형상은 논문 figure/model definition에 맞춰 구성한다.

| 층/등가층 | 두께 (µm) | k in-plane (W/m·K) | k cross-plane (W/m·K) | 증거 상태와 해석 |
|---|---:|---:|---:|---|
| Lid | 3000 | 400 | 400 | [논문 입력] Cu 계열 등가 lid 값. 실제 lid alloy와 제품별 측정 확인 없음 |
| TIM1 (die–lid) | 200 | 9.71 | 9.71 | [논문 입력] 특정 TIM 모델값. BLT·접촉저항·void 포함 정의 확인 필요 |
| DRAM top-die Si | 169 | 140 | 140 | [논문 입력] Si 등가층 |
| DRAM core-die Si substrate | 41 | 140 | 140 | [논문 입력] repeated memory-die silicon substrate layer |
| DRAM die BEOL | 3 | 0.85 | 0.85 | [논문 입력] 복합 interconnect 등가값. 제품별 BEOL 실측은 아님 |
| Hybrid-bonding joint | 2 | 4.8 | 4.8 | [논문 입력] 특정 접합 가정. 모든 HBM 공정에 일반화 불가 |
| HBM base-die Si | 50 | 140 | 140 | [논문 입력] Si 등가층 |
| HBM base-die BEOL | 5 | 1.5 | 1.5 | [논문 입력] effective-layer 입력 |
| uBump | 40 | 0.59 | 19.28 | [논문 입력] 방향 이방성 등가층 |
| GPU Si carrier | 731.235 | 140 | 140 | [논문 입력] 의미/치수 분할은 논문 정의에 종속 |
| BSPDN bonding | 0.5 | 1.4 | 1.4 | [논문 입력] 등가층 |
| BEOL_MXY | 1.4 | 1.5 | 1.5 | [논문 입력] 등가 metal/dielectric layer |
| GPU FEOL | 0.15 | 7.9 | 7.9 | [논문 입력] 등가 device layer |
| BSPDN | 1.715 | 83 | 71 | [논문 입력] 이방성 등가층 |
| Interposer BEOL | 5 | 1.2 | 1.2 | [논문 입력] effective-layer 입력 |
| Si interposer | 95 | 140 | 140 | [논문 입력] Si 등가층 |
| Cu pillar bump | 70 | 0.54 | 13.25 | [논문 입력] 방향 이방성 등가층 |
| Laminate | 300 | 13 | 13 | [논문 입력] package-substrate 등가층으로 사용; 일반 PCB 물성으로 취급 금지 |

주의: 논문의 열모델 층들은 실제 물리 부품과 1:1로 모두 분리된 cross-section이 아니다. FEOL/BEOL/BSPDN는 실리콘 die 내부의 등가 thermal layers일 수 있고, bump k는 솔더·금속·underfill이 함께 기여하는 homogenized property일 수 있다. 각 layer의 reference plane, 처리된 계면저항, 표면적 정의를 논문 본문/모델과 대조한 뒤 같은 층 이름을 실제 제품 부품으로 오해하지 않도록 한다.

### 4.2 공개된 측정값과 범위 설정 근거

| 재료/구조 | 공개 수치 | 출처가 직접 말하는 것 | 적용 한계 |
|---|---|---|---|
| BEOL interconnect layers | 대부분의 측정층에서 약 1–2 W/m·K | 2025 IEDM 연구가 6개 공정 칩(28–3 nm)의 layer-resolved TDTR mapping 및 cumulative SSTR로 effective k를 측정 | 특정 HBM DRAM/base die의 anisotropic k tensor가 아님; order-of-magnitude plausibility check |
| Microbump + underfill joint | bump dia 약 25 µm, pitch 50/71/100 µm, postbond height 평균 16.1 µm; joint unit R'' 8.0/15.5/19.0 °C·mm²/W | IBM 4-chip test vehicle에서 underfill 포함 측정 | commercial HBM3/4의 제품값 아님; R''를 bulk k로 환산해 그대로 쓰지 말 것 |
| HBM3 bonding process comparison | 같은 IDD4, 2.0 Gbps, VDD 1.26 V 조건에서 MR-MUF 평균 DRAM Tj가 TC-NCF보다 14°C 낮음 | SK hynix ECTC 2023의 8-high HBM3 proxy test vehicle 실험 | 온도 비교이지 MUF k 단독 측정 아님; bump 수·재료·공정이 함께 변함 |
| Underfill/MUF 공정 | 연구 시편의 MUF filler content 77%, 최대 filler size 3 µm 등의 공정 데이터 | 위 ECTC 시편의 material/process optimization | proprietary 제품 배합의 thermal conductivity는 공개 자료에서 확인되지 않음 |
| Hybrid bond interface | test-vehicle 단위의 bond resistance 상대 비교 자료 | Oprins et al. ITHERM 2020은 Cu/dielectric hybrid bond 열특성을 측정·모델링 | 해당 W2W/D2W test vehicle에 한정; HBM 제품 k로 직접 전용 불가 |
| TIM joint | Amkor TTV에서 BLT 21.4 µm, ΘJC·A 19.46 °C·mm²/W 등 조립 상태 사례 | TIM bulk term과 contact resistance를 분리해 조립 열저항을 평가 | HBM lid TIM의 보편값이 아니며 cold plate/TTV와 package 조건에 종속 |
| Silicon | IEDM 모델 등가값 140 W/m·K | 논문 모델 입력 | 온도·결정 방향·두께·공정상태에 따른 실제 값은 별도 조건화 필요 |
| Copper | 일반 bulk reference는 약 400 W/m·K; IEDM lid 입력도 400 | 비교 reference 및 모델값 | Cu 배선·미세범프·박막·계면은 bulk 값과 다름 |
| Samsung HBM4 die/process | 12 DRAM die, 1c-generation DRAM, 4 nm FinFET logic base die | ISSCC 2026 공식 press kit의 아키텍처 설명 | 두께·k·joint R''·전력 map은 공개하지 않음 |

### 4.3 SK hynix HBM package roadmap 값의 단계 해석

사용자가 제공한 SK hynix 공개자료의 5-stage 숫자를 입력 후보로 추가했다. 다만 원본 slide/PDF의 제목·발행시점·단계별 범례와 열저항 정의가 함께 제공되지 않아, 아래 표는 현재 **공개 원문과 대조가 끝난 제품 사양이 아니라 사용자 제공 roadmap 데이터**로 취급한다.

| Stage | Stack 수 | Chip 두께 (µm) | uBump pitch (µm) | C2C BLT (µm) | MUF k (W/m·K) | 정규화 열저항 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 50 | 30 | 15 | 0.7 | 1.00 |
| 2 | 8 | 50 | 25 | 15 | 미공개 | 0.76 |
| 3 | 8 | 45 | 22 | 13 | 1.1 | 0.70 |
| 4 | 12 | 35 | 20 | 13 | 1.1* | 0.68 |
| 5 | >16 | 25 | <18 | <7 | 1.3 | 0.59 |

**세대 매핑:** Stage 번호만으로 HBM 세대를 확정할 수 없다. SK hynix는 2023년에 12-layer HBM3를 발표했고, 이후 12-layer HBM3E도 공개했으며, HBM4 표준/제품 자료 역시 12-high와 16-high 구성을 포함한다. 따라서 Stage 4는 “12-high stack의 패키지 기술점”으로는 HBM3 12Hi 모델의 유용한 시작점이지만, HBM3 전용이라고 단정할 근거는 부족하다. 특히 HBM3 12Hi와 HBM3E 12Hi, HBM4 12Hi를 같은 재료·치수로 합치면 안 된다. 공개 출처에서도 HBM3 12-layer 구조가 2023년 제품으로 확인되고, SK hynix는 이후 12-layer HBM3E 제품을 별도로 발표했다. [SK hynix HBM3 12-layer announcement](https://news.skhynix.com/en/sk-hynix-develops-industrys-first-12-layer-hbm3/); [HBM3E 12-layer production announcement](https://news.skhynix.com/en/sk-hynix-begins-volume-production-of-the-world-first-12-layer-hbm3e/); [HBM4 package dimensions](https://www.huwin.co.kr/doc/2_synopsys_trend_huwin_public.pdf)

**Stage 4를 HBM3 12Hi baseline으로 쓸 때:** 12 dies, chip thickness 35 µm, bump pitch 20 µm, C2C BLT 13 µm를 잠정 형상 scenario로 둔다. Stage 4의 MUF k에는 사용자 요청에 따라 **1.1 W/m·K를 입력**한다. 이 값은 roadmap의 Stage 3에 기재된 값의 이전이며, Stage 4 고유의 공개 측정값이 확인된 것은 아니므로 Icepak 입력표에서는 `1.1 W/m·K (Stage 3 값 적용 가정)`으로 관리한다.

**정규화 열저항이 제공하는 정보:** 공통 기준이 Stage 1이고 모든 단계에서 동일 정의·조건을 썼다는 전제 아래, 표의 비는 `R4/R1 = 0.68`을 뜻하므로 Stage 4는 Stage 1보다 정규화 열저항이 32% 낮다. 나머지는 Stage 2 24%, Stage 3 30%, Stage 5 41% 낮다. 이것은 **상대비**만 제공하며 Stage 1의 절대 Rth(K/W), reference area, sensor/reference planes, power, 냉각조건, 측정/계산방법이 없으면 절대 저항이나 R''(m²K/W)로 환산할 수 없다.

또한 stack count·die thickness·bump pitch·BLT·MUF k가 단계마다 동시에 달라지므로, Stage 1→4의 32% 저항 감소를 chip thickness 또는 bump pitch 단독 효과로 분해할 수 없다. 이 roadmap은 전체 패키지 기술점의 비교 기준으로 쓰고, 개별 변수의 인과효과는 별도 controlled sweep 또는 test vehicle로 분리한다. 원본 단계표와 측정/계산 정의를 확보하기 전에는 해당 32%를 제품 HBM3의 실측 개선값으로 쓰지 않는다.

Stage 5의 `>16` stack은 HBM3의 12-high 기준보다 높은 구성이다. HBM4 공개 규격은 최대 16-high 구성을 포함하므로, Stage 5를 HBM4로 부르거나 HBM4 baseline에 넣을 근거도 현재 표만으로는 부족하다.

### 4.4 등가층을 만들 때 반드시 정의할 식

균질층의 1D cross-plane 저항은 `R = t/(kz A)`이며, 면적 정규화하면 `R'' = t/kz`이다. 반대로 RVE의 두 기준면 사이에서 얻은 `R''`로 등가 cross-plane k를 정의하려면 `kz,eff = t/R''`를 사용한다. 단, t와 reference planes에 접합 계면/인접 Si가 포함되는지 먼저 고정해야 한다.

면내 열전도는 독립 방향으로 구한다. RVE 또는 상세 coupon에서 각각 x/y/z 방향 열유속을 인가해 `kx, ky, kz`를 추출한다. 범프 배열, metal routing, filler 배향이 비등방이면 isotropic k 하나로 대체하지 않는다. 접촉저항을 유효 k에 흡수한 값은 해당 두께·reference planes에서만 유효할 수 있다.

## 5. 발열 입력: 공개된 값과 적용 가능한 의미

| 출처/사례 | 공개 전력 정보 | Icepak에서의 해석 |
|---|---|---|
| IEDM 2025 2.5D 기준 시뮬레이션 | GPU 414 W, HBM 40 W/stack. 0.5 mm power-map resolution 언급 | 재현 기준 시나리오. GPU map 원본은 공개되지 않아 total power만으로 동일한 hotspot 재현은 불가능 |
| NVIDIA H100 SXM product/datasheet | accelerator maximum power class up to 700 W; 80 GB HBM3 구성은 NVIDIA architecture article에서 설명 | board/module power rating을 GPU die heat로 통째로 할당하지 말 것. 실제 die loss와 주변 전력 분배가 필요 |
| AMD Instinct MI300X | maximum TBP 750 W, 192 GB HBM3, 5.3 TB/s; 공개 문서상 8 HBM stacks | accelerator-level envelope이지 compute die 단독 전력은 아님. MI300X의 여러 compute/I/O dies와 memory를 개별 열원으로 나눌 전력자료가 추가로 필요 |
| SK hynix/Samsung HBM 제품 발표 | 대역폭, 용량, 상대 power efficiency/thermal improvements 등 공개 | 효율 개선률은 절대 W 또는 per-die power map이 아니다 |
| Micron HBM3E 기술 brief | 특정 H200 workload 비교에서 상대 소비전력 정보 | 시스템/workload 비교로 활용. 보편 stack당 고정 W를 주지 않음 |

GPU 총전력을 균일 체적열원으로 만드는 것은 초기 solver bring-up에는 쓸 수 있지만, peak temperature 평가에는 power map 가정이 지배적일 수 있다. HBM은 전체 stack power만 입력해도 die별 활성도와 TSV/PHY 주변 집중도를 잃을 수 있다. 공개되지 않은 값은 “vendor 제품 데이터”로 표시하지 말고, (a) 균일 기준선, (b) 공개 근거에 기반한 block-level 분배, (c) hotspot 강도 민감도 케이스를 나눠 운전한다. 열수지 `ΣP = ΣQout`를 매 solve에서 확인한다.

## 6. 경계조건과 냉각 구조

IEDM 2025 모델은 lid 상부에 HTC 30,000 W/m²·K, package laminate 하부에 HTC 200 W/m²·K, 주변 20°C를 적용하고 다른 면은 단열로 둔 단순화된 경계조건을 보고한다. 이 구성은 상부 냉각을 등가 대류 경계로 처리한 모델이다. 실제 cold plate를 형상화하면 **lid–외부 TIM–cold plate base–유체 대류**의 경로를 둘 수 있고, 이 경우 논문의 lid HTC를 cold plate에 다시 적용해 중복 냉각하지 않는다.

| 비교 목적 | 추천 경계 모델 |
|---|---|
| 논문 모델 재현 | 논문의 HTC와 ambient를 보고된 면에 직접 적용하고 나머지 조건을 동일하게 둠 |
| 상용 냉각 구조 재현 | cold plate solid, coolant-facing HTC/유량 및 접촉/외부 TIM을 명시; 제조사 또는 실험 조건 사용 |
| lid 유무 비교 | 두 case에 같은 면적/재질/두께의 cold plate base, 같은 유체측 HTC와 ambient를 사용. lid가 바뀌면서 외부 대류면적이 의도치 않게 바뀌지 않게 함 |
| TIM 영향 조사 | BLT, bulk k, 접촉저항, void/압력·온도 의존성을 분리. 한 번에 한 입력 묶음만 바꿈 |

### 논문 모델의 단순 R'' 빠른 확인

IEDM 입력만 같은 면적·1D로 단순 비교하면 TIM1 `t/k = 0.0002/9.71 = 2.06×10⁻⁵ m²K/W`, lid `0.003/400 = 7.5×10⁻⁶ m²K/W`, lid HTC `1/h = 3.33×10⁻⁵ m²K/W`이다. 이 계산은 각 요소의 순수 1D 저항만 비교하며, 실제 전체 패키지의 spreading, 서로 다른 면적, 계면저항과 병렬 경로는 포함하지 않는다.

## 7. Icepak 모델 제작 순서

1. **모델 목적 선택:** 논문 재현(2.5D) 또는 특정 상용 제품(HBM3/HBM4, vendor/stack count) 중 하나를 고른다.
2. **형상 envelope 고정:** GPU footprint, HBM package X/Y/Z, stack count, interposer·substrate outline를 표준/공식 자료로 동결한다. 내부 die thickness는 별도 provenance를 달고 높이 closure를 확인한다.
3. **레이어 표현 선택:** (a) bulk body, (b) homogenized anisotropic layer, (c) explicit RVE 중 무엇인지 각 layer마다 표시한다.
4. **열원 정의:** die별 총 W, 활성 면적, 공간 power map, duty/운전조건을 기록한다. power map을 못 구하면 시나리오 가정으로 분리한다.
5. **접합 및 계면 지정:** bump/underfill 또는 hybrid bond를 explicit하게 그리거나, 명시된 reference plane의 joint R''로 치환한다. 같은 경로를 두 번 모델링하지 않는다.
6. **냉각 조건 설정:** 논문 HTC 재현과 실제 coldplate 구성은 별도 design point다. TIM2 및 contact resistance를 누락/중복하지 않도록 layer stack을 명시한다.
7. **검산:** 전력보존, 방향별 열저항 hand calculation, mesh convergence, source/BC 면적, temperature probe 위치를 확인한다.
8. **검증:** coupon/RVE에서 k tensor 또는 joint R''를 먼저 검증하고, 그 다음 TTV/stack temperature로 package model을 holdout 조건에서 검증한다. solver mesh independence는 물리 모델 validation과 구분한다.

## 8. 현재 공개자료에서 비어 있는 중요한 입력

| 미공개/불충분 입력 | 왜 필요한가 | 현재 처리 |
|---|---|---|
| HBM3/HBM4 특정 제품의 전체 internal cross-section와 die별 absolute thickness | stack의 열저항·height closure | 표준 외형 + 해당 제품의 공개 상대정보; 내부값은 scenario/range |
| DRAM/base-die의 directional BEOL, FEOL, TSV effective k | 수직 및 lateral path | IEDM table은 paper model value; BEOL metrology는 공정별 직접 대응 전까지 plausibility reference |
| vendor-specific NCF/MUF cured k, BLT distribution, pressure/T dependence, void fraction | HBM die-to-die joint 저항 | ECTC 실험은 온도 비교를 제공하나 해당 polymer k를 공개하지 않음 |
| GPU/HBM die-resolved power maps | peak T와 열 상호작용 | 논문에서 map 해상도와 총전력은 언급하나 map 자체는 공개되지 않음 |
| cold plate 유량/채널/물성, package-to-coldplate TIM/contact | boundary HTC의 실제 의미 | HTC-only 모델과 explicit coldplate 모델을 분리 |
| 기판 내 구리 plane/via 분율 및 적층 | package substrate의 x/y/z anisotropy | IEDM laminate 13/13을 재현 입력으로 쓰고 실제 substrate 모델에는 별도 stack 자료 필요 |

공개자료가 없는 입력은 임의의 단일값으로 채우는 것보다, 중요도에 따라 상한/하한을 설정하고 민감도 분석 대상으로 표시하는 편이 재현성과 해석 가능성이 높다.

## 9. 우선 참고자료

1. Chen et al., “Breaking Thermal Bottleneck in 3D HBM-on-GPU Integration via System-Technology Co-Optimization,” IEDM 2025, DOI: [10.1109/IEDM50572.2025.11353711](https://doi.org/10.1109/IEDM50572.2025.11353711). 모델 구조/등가 layer 표/경계와 발열 시나리오의 기준.
2. JEDEC, JESD238B.01, HBM3 (2025 revision), [공식 표준 카탈로그](https://store.accuristech.com/standards/jedec-jesd238b-01?product_id=3017543). 규격 외형/정의는 정식본 revision과 note 확인.
3. JEDEC, JESD270-4, HBM4, [공개 표준 발췌본](https://www.huwin.co.kr/doc/2_synopsys_trend_huwin_public.pdf). HBM4 dimension table 재현본; 모델 동결 전 정식본 대조.
4. SK hynix authors, “A Study on the Advanced Chip to Wafer Stack for Better Thermal Dissipation of High Bandwidth Memory,” ECTC 2023, [원문 PDF](https://conferences.computer.org/ectc/pdfs/ECTC2023-1NkkviSxgDnmPjptC1ysqm/349800a878/349800a878.pdf). HBM3 proxy 구조/공정 비교와 온도 측정.
5. Kim et al., “Thermal Modeling and Analysis of High Bandwidth Memory in 2.5D Si-interposer Systems,” iTherm 2022, DOI: [10.1109/iTherm54085.2022.9899586](https://doi.org/10.1109/iTherm54085.2022.9899586). 2 ASIC + 8 HBM SiP 측정 기반 stack model; 초록의 97% accuracy metric 정의는 전문에서 추가 확인해야 함.
6. Huang et al., “First Demonstration of Three-Dimensional Thermal Conductivity Distribution Measurements of Interconnect Stacks Down to 3nm Process Nodes,” IEDM 2025, DOI: [10.1109/IEDM50572.2025.11353753](https://doi.org/10.1109/IEDM50572.2025.11353753). layer-resolved BEOL thermal metrology.
7. Colgan et al., “Measurement of Microbump Thermal Resistance in 3D Chip Stacks,” SEMI-THERM 2012, [IBM Research record](https://research.ibm.com/publications/measurement-of-microbump-thermal-resistance-in-3d-chip-stacks). bump+underfill test vehicle의 pitch별 joint resistance.
8. Oprins et al., “Thermal Characterization of Cu/Dielectric Hybrid Bonding for 3D Integration,” ITHERM 2020, DOI: [10.1109/ITherm45881.2020.9190392](https://doi.org/10.1109/ITherm45881.2020.9190392). hybrid-bond test vehicle 열저항 측정/모델 방법.
9. Galloway et al., “High Performance TIM for Lidded FCBGA Products,” Amkor/IMAPS, [PDF](https://imapsource.org/article/116398-high-performance-tim-for-lidded-fcbga-products/attachment/223693.pdf). BLT/contact 저항과 TTV 측정 방법.
10. IEEE Heterogeneous Integration Roadmap 2023, Chapter 20, [Thermal Management](https://eps.ieee.org/images/files/HIR_2023/ch20_thermalfinal.pdf). HBM cookie/effective k 접근법의 공개 요약.
11. Samsung, ISSCC 2026 press kit, [공식 세션 자료](https://static1.squarespace.com/static/6130ef779c7a2574bd4b8888/t/69a9c050c62f5720adbc05eb/1772732500368/ISSCC2026PressKit.pdf). Samsung HBM4 die/process 공개 설명; thermal property 표는 아님.
12. SK hynix, HBM3E 12-high launch, [공식 발표](https://news.skhynix.com/en/sk-hynix-begins-volume-production-of-the-world-first-12-layer-hbm3e/). 해당 제품의 stack-height/thinning 비교 주장.
13. Samsung, HBM3E 12H release, [공식 발표](https://semiconductor.samsung.com/news-events/news/samsung-develops-industry-first-36gb-hbm3e-12h-dram/). 해당 제품의 die-gap/stack claim; NCF bulk thickness와 동일시 금지.
14. Micron, HBM3E product brief, [제품 PDF](https://assets.micron.com/adobe/assets/urn%3Aaaid%3Aaem%3Ab710d8f2-7f66-44c1-a234-456e2b986347/original/as/hbm3e-product-brief.pdf). form factor/operating range 등 제품 수준 data.
15. NVIDIA H100, [architecture article](https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/) and [datasheet](https://resources.nvidia.com/en-us-gpu-resources/h100-datasheet-24306). accelerator-level specs; die-only heat load 아님.
16. AMD Instinct MI300X, [제품 페이지](https://www.amd.com/en/products/accelerators/instinct/mi300/mi300x.html) and [CDNA 3 white paper](https://www.amd.com/content/dam/amd/en/documents/instinct-tech-docs/white-papers/amd-cdna-3-white-paper.pdf). HBM3 포함 accelerator 실제 사례 및 module power envelope.
17. Feng et al., “Thermal Interaction and Cooling of Electronic Device with Chiplet 2.5D Integration,” Applied Sciences 2024, DOI: [10.3390/app14188114](https://doi.org/10.3390/app14188114). chiplet model 입력의 대체 예시; 상용 HBM 물성으로 간주하지 말 것.

## 10. 모델 세팅을 시작할 때 가져갈 최소 기준표

| 입력군 | 첫 기준 입력 | 상태 |
|---|---|---|
| 구조 | IEDM 2.5D stack을 논문 재현 branch로 유지; HBM3와 HBM4의 package envelope는 각각 규격 branch로 분리 | 공개 외형과 논문 추상모델을 구분 |
| 고체 열물성 | IEDM 표의 kx/ky/kz 및 thickness를 baseline reproducer에 입력 | paper assumptions; product-measured 아님 |
| 접합부 | SK hynix ECTC 2023 HBM3 proxy와 IBM/Oprins interface data를 method/sensitivity reference로 사용 | 각 test vehicle 조건 밖으로 직접 전용하지 않음 |
| 발열 | IEDM 414 W GPU + 40 W/HBM stack은 재현 case; 제품 TBP/TDP는 별도 envelope | die별 실제 분배는 미공개/별도 가정 |
| 냉각 | 논문 HTC-only와 explicit coldplate/TIM2를 서로 다른 case로 관리 | HTC를 실제 냉각 부품으로 오인하지 않음 |
| 검증 | RVE/coupon의 방향별 k/R'' → TTV/stack measurement → Icepak package response | numerical verification과 experimental validation 분리 |

이 보고서는 공개자료 기반 입력 후보와 구조 제작 근거를 수집한 자료다. 특정 제품의 제조 비공개 단면을 확정하거나, 수치해석 결과의 실물 일치를 보증하는 자료는 아니다. 다음으로 가장 가치가 큰 입력은 사용자의 JEDEC 정식본 표/주석 확인과, 선택한 HBM 제품/공정 variant의 실제 bonding branch 및 die-height closure 확정이다.

