# 상용 HBM3·HBM4 열모델 기준선 선정 보고서

**작성일:** 2026-11-18  
**목적:** HBM 열해석의 목표 구조를 현대 상용 패키지로 정하고, JEDEC 표준으로 고정 가능한 형상과 추가 검증이 필요한 열 입력을 분리한다.

## 1. 연구 대상 결정

현실과 가까운 열해석을 위해 HBM3와 HBM4를 각각 독립적인 상용 세대 모델로 구성한다. IEDM 논문의 2.5D GPU–HBM 구조는 배경 비교 자료로 유지하되, 보고된 HBM2 물성이나 서로 다른 세대·공정의 수치를 새 모델의 실제 입력값처럼 섞지 않는다.

두 모델은 같은 GPU 열원, 패키지 구성, 냉각 조건 및 비교 지표를 사용해 HBM 세대 차이가 온도장과 열경로에 주는 영향을 비교하는 것을 목표로 한다. 먼저 표준으로 확인되는 외형·적층 조건을 고정하고, 표준에 없는 내부 구조와 열물성은 벤더 공개자료 또는 검증 가능한 모델로 채운다.

## 2. 표준에서 확인 가능한 형상 기준

| 항목 | HBM3 | HBM4 | 현재 해석 |
|---|---|---|---|
| JEDEC 문서 | JESD238B.01, 2025년 4월 개정판 | JESD270-4, 2025 | 실제 보유 표준의 판·주석 대조 필요 |
| 스택 높이 | 4/8/12-Hi: nominal 720 µm, 695–745 µm 범위. 16-Hi는 해당 표에서 TBD | 4/8/12/16-Hi: nominal 775 µm, 750–800 µm 범위 | 외형 제약으로 우선 사용. 내부 die/gap 두께를 뜻하지 않음 |
| footprint/외형 | 표준 문서의 X/Y 치수와 footprint/bump map을 판별해 추출할 항목 | 24Gb 및 32Gb die footprint variant가 있으므로 해당 표준 표/주석에서 별도 추출 | HBM3와 HBM4를 같은 가로·세로 크기로 가정하지 않음 |
| stack count 정의 | 표준 주석에서 memory-die 적층 수와 base/interface die 포함 여부를 확인 | 표준 주석에서 memory-die 적층 수와 base/interface die 포함 여부를 확인 | “12-Hi”를 총 실리콘 층수와 혼동하지 않도록 확인 |

HBM3 높이 값은 JESD238B.01 공개 문서 사본의 표를 확인했다. Micron의 HBM3E 제품 브리프는 제품 form factor를 11×11×0.72 mm로 제시해 12-Hi급 HBM3 계열의 대표 상용 예와 일치하는 부분이 있지만, 이는 Micron 특정 제품 자료이지 모든 HBM3의 보편 치수는 아니다. HBM4 높이는 JESD270-4 문서 사본에서 확인한 값이다. 자동으로 접근 가능한 JEDEC 공식 카탈로그는 확인하지 못했으므로, 실제 모델 입력으로 확정하기 전 사용자가 보유한 정식 표준본의 revision, notes, dimensional tables와 대조한다.

## 3. 표준이 정해주지 않는 열모델 입력

JEDEC의 package envelope와 bump/footprint 정의는 모델 형상에 강한 제약을 주지만, 열해석에 필요한 아래 항목을 전부 지정하지는 않는다.

- 각 DRAM die와 base/interface die의 실제 두께 및 층별 구성
- TSV의 직경, 피치, liner 두께와 실제 Cu 체적분율
- DRAM 및 base die의 BEOL 구조와 방향별 유효 열전도도
- microbump, underfill, TC-NCF, MR-MUF 또는 hybrid-bond의 실제 공정 variant와 치수
- 계면 열저항, 접촉 상태, void 및 재료의 온도 의존 물성
- 스택 내부 die별 전력 및 공간 전력 분포
- 제품 장착 상태의 TIM, lid/spreader, cold plate와 접촉 경계

따라서 표준의 외형만 맞춘 모델은 “표준 외형을 따르는 해석 구조”이지, 특정 상용 제품의 내부 열구조까지 검증된 모델은 아니다. 미공개 입력은 임의의 단일값으로 숨기지 않고, **근거 수준·불확도·민감도 범위**를 붙여 관리한다.

## 4. 자료 사용 원칙

1. **JEDEC 표준:** footprint, 외형 치수, stack configuration, bump map 등 표준이 명시한 형상 경계를 제공한다.
2. **벤더 공식 자료:** 제품 세대, 공개된 패키지 치수·전력·온도 사양과 bonding 관련 공개 주장을 제공한다. 사양은 해당 제품과 정의에 한정한다.
3. **동료심사 논문·측정 자료:** 미세구조, 물성, 계면 저항 또는 시험차량 값을 제공할 수 있으나, 공정·시편·방향·온도·측정면이 타깃 모델과 맞는지 확인한다.
4. **다른 논문의 시뮬레이션 입력:** 모델링 방법과 시작 범위의 참고 자료로만 사용한다. 실측 물성이나 제품 사양으로 승격하지 않는다.
5. **철회된 HBM2 3ω/X-ray 자료:** Chalise와 Cahill의 arXiv:2303.06785는 저자가 X-ray tomography scale-bar 오류를 이유로 철회한 자료다. 그 자료에 보고된 140, 2, 100/7 W/m·K는 대체·수정 자료가 확인되기 전까지 HBM3/HBM4의 보정 정답으로 사용하지 않는다.

## 5. 권장 모델 작성 순서

### 단계 A — 표준 형상 동결

사용자가 보유한 정식 JESD238B.01 및 JESD270-4에서 각 세대의 revision, X/Y/Z, 허용오차, 8/12/16-Hi configuration, base die 정의, footprint와 bump map을 추출해 원문 페이지와 함께 기록한다. 먼저 비교 가능한 적층 수를 선정하고, 표준 높이와 실제 외형의 기준을 분명히 한다.

### 단계 B — 상용 공정 variant 선택

HBM3와 HBM4 각각에 대해 벤더 자료로 확인할 수 있는 제조사/세대/bonding family를 정한다. TC-NCF와 MR-MUF처럼 서로 다른 공정을 한 스택에 혼합하지 않는다. 공정 세부가 공개되지 않으면 특정 벤더의 실제 내부 형상이라고 주장하지 않고 별도 가정 variant로 표시한다.

### 단계 C — 열 입력 등록

각 층에 대해 두께, k의 방향성, 밀도·비열(과도 해석 시), 계면 저항, 전력, 출처와 불확도를 기록한다. 값의 유형은 `표준 치수`, `공식 제품 사양`, `실측`, `논문 시뮬레이션 입력`, `우리 가정/미확인`으로 구분한다. 등가 k에는 포함된 형상과 기준면을 명시하고, joint resistance를 별도로 추출한 경우 중복 적용하지 않는다.

### 단계 D — 검증 수준을 단계별로 쌓기

- 단순 1D 열저항망으로 총 두께·열저항 규모와 에너지 수지를 점검한다.
- TSV/BEOL/bonding 등 반복 구조는 RVE 상세모델로 방향별 유효 k 또는 joint areal resistance를 추출한다.
- Icepak의 균질 등가층과 상세 형상 모델을 비교해 모델 축약 오차를 확인한다.
- 마지막으로 coupon 또는 thermal test vehicle의 독립 측정과 비교한다. 상세 모델과 등가 모델의 일치만으로 실물 검증이 끝났다고 판단하지 않는다.

### 단계 E — 세대 비교

GPU 전력·공간 분포, 냉각 하드웨어·경계조건, 주변 온도, 패키지 기준면을 공통으로 두고 HBM3와 HBM4의 구조 차이만 반영한다. 비교 출력은 GPU 및 HBM의 최대/평균 온도, die별 온도, 주요 층별 온도 강하와 열저항 기여도로 정한다. 표준 envelope 내 공정 변동은 별도 민감도 사례로 제시한다.

## 6. 지금 결론 내릴 수 있는 것과 남은 것

**현재 결정:** 연구 기준을 상용 HBM3/HBM4로 두고, 두 세대를 독립 모델로 만든다. IEDM 모델은 별도의 논문 재현 기준선으로 취급한다.

**현재 잠정 입력:** HBM3 4/8/12-Hi의 표준 높이 nominal 720 µm, HBM4 4/8/12/16-Hi의 표준 높이 nominal 775 µm. 모두 공개 표준 사본 기준이며 정식 보유본 확인 전 확정 입력은 아니다.

**아직 결정되지 않은 입력:** 비교할 정확한 stack count, HBM3/4 각각의 상용 제조 공정 variant, die별 상세 두께, bonding 구조, 내부 열물성, 전력 지도, GPU 및 냉각 조건. 이 값들이 정해지기 전에는 두 세대의 “현실적인 제품 온도”를 단일한 값으로 예측할 수 없다.

**가장 가까운 다음 작업:** 보유 JEDEC 표준에서 dimensional/configuration/bump-map 표를 추출해 HBM3–HBM4 형상 비교표를 확정한다. 이후 같은 적층 수를 비교할지, 실제 상용 대표 제품 구성을 비교할지 연구 질문에 따라 정하고, 미공개 열 입력은 별도 민감도·RVE 검증 항목으로 등록한다.

## 참고 자료

- JEDEC, *High Bandwidth Memory (HBM3) DRAM*, JESD238B.01 (April 2025), 공개 문서 사본: [PDF](https://img.antpedia.com/standard/files/pdfs_ora/20250603/JEDEC%20JESD238B.01-2025.pdf). JEDEC 공식 카탈로그 문서목록: [JESD238B.01](https://store.accuristech.com/standards/jedec-jesd238b-01?product_id=3017543). **공식 원문과의 대조는 미완료.**
- JEDEC, *High Bandwidth Memory (HBM4) DRAM*, JESD270-4 (2025), 공개 문서 사본: [PDF](https://img.antpedia.com/standard/files/pdfs_ora/20250520/JEDEC%20JESD270-4-2025.pdf). **공식 원문과의 대조는 미완료.**
- Micron, *HBM3E Product Brief*, Rev. C, October 2023: [PDF](https://assets.micron.com/adobe/assets/urn%3Aaaid%3Aaem%3Ab710d8f2-7f66-44c1-a234-456e2b986347/original/as/hbm3e-product-brief.pdf). 특정 Micron 제품의 11×11×0.72 mm 및 T_OPER 사양.
- Chalise & Cahill, *Anisotropic thermal conductivity of high bandwidth memory*, arXiv:2303.06785: [arXiv record](https://arxiv.org/abs/2303.06785). 철회 상태와 scale-bar 문제 확인용 기록.

**확인일:** 2026-11-18.  
**범위 한계:** JEDEC 공식 사이트의 자동 열람은 차단되어 공개 문서 사본·표준 목록과 기존 프로젝트 자료를 확인했다. 이 보고서는 입력 추적성과 모델 범위를 정리한 기준 문서이며, HBM3/HBM4 Icepak 시뮬레이션을 실행하거나 물성 검증을 완료했다는 뜻은 아니다.
