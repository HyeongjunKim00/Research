> **2026-11-18 출처 감사 중요 공지 — 아래 원문 표의 해석에 우선 적용**  
> Chalise & Cahill, arXiv:2303.06785 [1]은 저자가 X-ray tomography scale-bar 오류를 이유로 철회한 자료입니다. 따라서 HBM2 die/gap 치수 및 그 두께를 이용해 산출한 140, 2, 100/7 W/m·K는 수정 자료 확인 전까지 검증 기준값으로 사용하지 않습니다. 이 문서 말미의 “출처 보강 및 수정 권고”가 본문 중 해당 값의 신뢰도 표시를 우선합니다.  
> 이 파일은 Downloads 원본을 변경하지 않은 별도 보강본입니다.

# HBM·GPU 열해석(Icepak) 입력자료 조사 보고서 (출처 표기판 v2)

작성일 2026-11-18 · v2: 이전 판에서 [미표기]였던 항목의 출처를 추가 검색으로 채움
신뢰도: ● 실측 또는 공식 자료, ◐ 논문 모델 가정 또는 2차 인용, ○ 블로그·집계 자료

## 출처 표기 범례

| 표기 | 의미 |
| --- | --- |
| [n] | 원 보고서가 해당 출처를 본문에 명시함 (n = 8장 번호) |
| [n]* | 원 보고서의 참고문헌 설명으로 연결을 추정함. 원문 확인 필요 |
| [n] §x | 해당 출처 안의 절 번호. 리뷰 논문 [2]는 내부에서 다른 논문을 인용하므로 "(원 저자)"를 함께 적음 |
| ✔본문 | 이번 조사에서 해당 논문·페이지 본문을 직접 열어 수치를 확인함 |
| ✔검색 | 검색 결과 발췌문에서 수치를 확인함. 원문 전체는 보지 못함 |
| [미해결] | 이번 검색으로도 출처를 찾지 못함 |
| (계산) / (제안) | 보고서 작성자가 계산하거나 종합한 값 |

신규 출처는 [23]~[33]이며 8장에 URL과 함께 있습니다.

**v2에서 바로잡은 점 (이전 판 대비)**
- Microbump + C4 등가층 5 W/mK, TIM 5.2 W/mK, Si interposer 148 W/mK, microbump 등가층 60 µm는 Zhou et al. [3]이 아니라 **Feng et al. [4]** (Appl. Sci. 14, 8114)의 Table 1과 본문에서 확인됨 ✔본문. [4]는 Zhou가 공저자이고 Zhou [3]을 참고한 후속 논문임.
- 같은 [4]의 모델은 interposer 두께 0.2 mm로, 2.2장의 "interposer 100 µm"([3] 기준)과 다름. 모델에 따라 값이 다르니 입력 시 확인 필요.

## 1. 핵심 요약

- 층별 두께와 열전도율을 모두 실측한 공개 자료는 HBM2 4-Hi 한 건뿐임 (Chalise & Cahill, UIUC, 3ω + X-ray tomography). HBM3 이후는 일부 층만 공개됨. — [1]
- HBM2 실측값: DRAM layer 면내 k 140±13 W/mK, microbump/polymer layer 면직 k 2±0.2 W/mK, 스택 전체 유효 k 면내 100±10, 면직 7±0.7 W/mK. — [1]
- HBM 스택당 발열은 출처마다 편차가 큼 (HBM2 약 12 W ~ HBM3E 15~32 W ~ HBM4 43 W). — [13], [14], 3.1장. GPU는 H100/H200 700 W, B200 1000 W. — [22]
- HBM 정상 동작 온도는 85°C(1x refresh), 95°C(2x refresh), 최신 세대는 105°C까지 명시됨. — [17], [18], [19]
- 공개 자료가 없는 항목(HBM3 이후 base die 두께, HBM4 bond gap 절대값, die별 전력 분배, HBM용 BEOL 등가 k, 벤더 MR-MUF/NCF의 k)은 6장 공백 목록이며 별도 출처 없음. 가정으로 두고 sensitivity 분석 필요(5장). — (제안)

## 2. 구조 모사 자료

### 2.1 HBM 스택 층별 두께

| 항목 | 세대 | 값 | 신뢰도 | 출처 |
| --- | --- | --- | --- | --- |
| 패키지 높이 (JEDEC) | HBM3 / HBM3E | 720 µm | ◐ | [24] ✔검색, [25] ✔검색 (HBM4에서 720→775 µm로 완화했다는 서술에서 확인) |
| 패키지 높이 (JEDEC) | HBM4 | 775 µm (12-Hi, 16-Hi 공통) | ◐ | [24], [25], [26] (JESD270-4, 2025년 4월로 서술) ✔검색 |
| 패키지 높이 (JEDEC) | HBM2 | 700 µm | ◐ | [미해결] |
| DRAM core die | HBM2 | 최상단 제외 약 75~80 µm (실측) | ● | [1] |
| DRAM core die | HBM2 | 특허 예시 55 µm | ◐ | [미해결] (특허 번호 미상) |
| DRAM core die | HBM3 8-Hi | 55 µm | ◐ | [11]* |
| DRAM core die | MI300X 12-Hi HBM3 | 37 µm | ◐ | [11]* |
| DRAM core die | HBM3E 12-Hi | 약 30 µm | ◐ | [미해결] |
| DRAM core die | HBM4 16-Hi | 약 50 µm | ◐ | [16] (SK hynix Hot Chips 2026) |
| 최상단 die | HBM2 | 약 120 µm (실측) | ● | [1] |
| Base die | HBM2 | 약 150 µm (실측) | ● | [1] |
| Base die, 최상단 die | HBM3 이후 | 수치 없음 (HBM4 base는 3/4 nm급 logic 공정) | - | [15]*, [16]* |
| Bonding layer | HBM2 | 약 65 µm (polymer + solder bump, 실측) | ● | [1] |
| Bonding layer | HBM3 | microbump 높이 14.5 µm | ◐ | [11] |
| Bonding layer | Samsung HBM3E 12H | TC-NCF 칩 간 간격 7 µm | ◐ | [23] ✔검색 (Samsung 2024-02 발표, 다수 매체 재게재) |
| Bonding layer | SK hynix | MR-MUF 약 13 µm (2차 자료) | ◐ | [27] ✔검색 (SemiHub 블로그. SK 공식 수치는 아님) |
| Bonding layer | HBM4 | 12-Hi 대비 gap 절반 (절대값 없음) | ◐ | [미해결] |
| Die 면적 | HBM2 | 상단 6×10 mm, base 7×11 mm (실측 샘플) | ● | [1] |
| Die 면적 | HBM3, HBM3E | 121.0 mm² (Samsung) | ◐ | [14]* |
| 패키지 크기 | Micron HBM3E | 11×11×0.72 mm | ● | [17] |
| TSV | HBM2 | 폭 약 10 µm (실측) | ● | [1] |
| TSV | HBM3E | 이전 세대 대비 2배 TSV 수 | ● | [17] |
| TSV | HBM4 | 전력용 TSV 증가 | ◐ | [미해결] |

**상충 가능성 (확인 필요):** 이번 검색에서 SK hynix가 CES 2026에서 16개 die를 각 약 30 µm로 얇게 해 48 GB HBM4를 775 µm 안에 넣었다는 서술이 나옴 ([26] ✔검색). 또 [27]은 SK가 die를 50 µm에서 30 µm로 줄였다고 서술함. 위 표의 "HBM4 16-Hi 약 50 µm ([16])"과 맞지 않을 수 있으니 [16]의 원문 슬라이드에서 확인하시길 권합니다.

주의: HBM2 실측 층 두께를 합산하면 (510 µm die + 260 µm gap) 약 770 µm로, 같은 논문의 총 두께 700 µm와 맞지 않음. 층별 ±5 µm 불확도가 있고 gap 65 µm는 microbump 높이로는 매우 큰 값이므로, 입력 시 보정이 필요함. — [1] 수치 기반 (계산)

### 2.2 패키지 레벨 (GPU + HBM + interposer)

- GPU die: GH100 814 mm² (TSMC 4N, reticle limit에 근접). B200은 GB100 2개를 NV-HBI로 연결한 dual-die 구조. — [22]
- Si interposer 두께 100 µm. — [3] (CoWoS 모델). Samsung I-cube 자료는 [미해결]. 참고로 [4]의 모델은 0.2 mm(200 µm)를 사용함 ✔본문.
- Interposer는 C4 bump(피치 180~200 µm)로 substrate에 연결. 해당 CoWoS 모델 패키지에 microbump 약 27만 개, C4 약 8,700개. — [3]
- Microbump 20~40 µm 피치. — [2] §2.5 (Oprins 등, 40 µm 피치 microbump) ✔본문, [33] (imec이 40 µm 및 20 µm 피치 microbump 어레이를 다룬다고 서술) ✔검색
- 열해석 논문에서 microbump 층을 약 60 µm 두께의 등가층으로 모델링한 사례. — [4] (microbump 층 0.06 mm) ✔본문
- Lid: Cu lid가 chiplet 상면에 TIM1, 주변부에 adhesive로 접합되고 상단에 TIM2 + heatsink. — [21]*, 유사 구조: [4] §2.1 ✔본문 (Cu heat sink lid를 TIM과 adhesive로 부착)
- TSMC 특허에서 TIM1 두께는 가장자리 400 µm 이하, 중앙 300 µm 이하 범위가 열 방출에 유리하다고 기술됨. — [21]
- 층 순서(아래에서 위로): substrate, C4 + underfill, Si interposer(TSV 포함), microbump + underfill, GPU die 및 HBM base die, DRAM die들, TIM1, Cu lid, TIM2, heatsink 또는 cold plate. — 종합 정리 (제안)
- HBM 온도는 자체 발열뿐 아니라 인접 GPU의 열 유입과 interposer, lid를 통한 결합에 크게 좌우됨. — [9]

## 3. 발열량

### 3.1 HBM 스택당 발열

| 출처 구분 | 값 | 신뢰도 | 출처 |
| --- | --- | --- | --- |
| Samsung 자료 인용 (Patsnap) | HBM2 12 W에서 HBM4E 42.5 W까지 증가 | ◐ | [14] |
| KAIST Teralab (heise 보도) | HBM3E 8/12-Hi 최대 32 W, HBM4 동일 용량 43 W, 48 GB는 75 W | ◐ | [13] |
| 엔지니어링 가이드류 | HBM3E 15 W(최대), 15~25 W, 20 W 초과 등 | ○ | [34]* (Wevolver 가이드 2종. 어느 수치가 어느 글인지는 원문 확인 필요) |
| 블로그 | HBM2e 3~5 W, HBM3 7~10 W (위 값과 불일치) | ○ | [미해결] |
| CoWoS 열모델 논문 | HBM 최대 35 W, GPU 최대 2000 W로 모델 범위 설정 | ◐ | [3] |

- 에너지 효율: HBM2E 약 4.3 pJ/bit, HBM3E는 그 대비 20% 감소, HBM4는 60% 감소 예상. — [12] (SK hynix IEDM 2023)
- Samsung은 HBM2 6.25 pJ/bit에서 HBM3E 4.05 pJ/bit로 보고. — [14]*
- 전력 밀도: Samsung Hot Chips 2026에서 PHY 전력 밀도가 0.5 W/mm²에서 2.0 W/mm² 이상으로 증가한다고 발표. Base die의 PHY가 국소 hotspot이 됨. — [15]
- 같은 취지로 HBM PHY 전력 밀도가 GPU를 넘어설 수 있다는 서술. — [2] §2.3 ✔본문
- 스택 내 die별 분배: 공개된 정량 breakdown은 찾지 못함. 정성적으로 base die(PHY, 제어)가 전력 밀도가 가장 높음. — [15]*
- HBM2 4-Hi에서 하단 die 면내 hotspot 차이 24°C라는 특허 인용 수치. — [미해결] (특허 번호 미상, ○)

### 3.2 GPU

| 제품 | TDP | 비고 | 출처 |
| --- | --- | --- | --- |
| H100 SXM5, H200 SXM | 700 W | GH100 814 mm². H100 PCIe는 350 W | [22] |
| B200 | 1000 W | dual-die, HBM3E 192 GB | [22] |
| MI300X | 750 W | 12개 chiplet | [4] 서론 (AMD 제품 페이지를 근거로 인용) ✔본문, AMD Instinct MI300 페이지 (https://www.amd.com/en/products/accelerators/instinct/mi300.html) |

- 단순 평균: 700 W / 8.14 cm² = 약 86 W/cm² (계산값, 실제 국소 hotspot은 이보다 훨씬 높음). — [22] 수치 기반 (계산)
- 평균 300 W/cm², 국소 500~1000 W/cm²: 3D GPU-HBM 적층 논문이 다른 문헌([5])을 인용해 서술함. — [28] ✔검색 (원 인용 문헌은 [28] 안의 참고문헌 5번이며 확인 못 함)

### 3.3 허용 온도

- 초기 세대 HBM: 85°C 단일 refresh, 95°C 2배 refresh. 이후 세대는 95°C, 105°C까지 확대. — [18] (Vertiv)
- Micron HBM3E 동작 온도 0~105°C. — [17]
- HBM2E 컨트롤러 가이드: 85°C 미만 throttling 없음, 85~94°C와 95~105°C 구간별 throttling, 105°C 초과 시 100% throttling. — [19]
- SoC junction 한계는 약 105°C. — [미해결]
- 블로그 분석(○): Hopper에서 HBM 약 95°C 부근에서 슬로다운, GPU die 65°C일 때 가장 뜨거운 HBM이 98°C인 사례. 검증용 참고값으로만 사용 권장. — [미해결]

## 4. 층별 열전도율

| 층·재료 | In-plane k (W/mK) | Out-of-plane k (W/mK) | 비고 | 신뢰도 | 출처 |
| --- | --- | --- | --- | --- | --- |
| DRAM layer (Si + BEOL + TSV, HBM2) | 140±13 (실측) | 측정 안 됨 (Si 기준 130~150 가정) | 3ω, 5개 die 모두 동일값 가정 | ● | [1] |
| Bulk Si | 130~150 | 130~150 | 열해석 논문 통상값 148, 150 | ◐ | [7] (148) ✔검색, [29] (interposer 148, chiplet 150) ✔검색, [28] (130~150) ✔검색, [4] (148) ✔본문 |
| Microbump + polymer 층 (HBM2) | 0.1 (저자 가정, 일반 polymer) | 2±0.2 (실측) | Sn bump 면적 약 20%이나 예상(약 10)보다 낮게 측정 | ● | [1] |
| Microbump + C4 등가층 | - | 5 (모델 가정) | metal + underfill 복합 | ◐ | [4] ✔본문 (본문에 "equivalent thermal conductivity of 5 W/mK"로 명시, Table 1에도 Bump 5) |
| Microbump 적층 열저항 | - | 4.2 mm²K/W (40 µm 피치, 13 µm standoff), 환산 약 3 W/mK (계산값) | imec Oprins | ◐ | [2] §2.5 ✔본문 (Oprins 등 인용). 원 논문 후보: [31] (4.2 수치 포함 여부는 원문 확인 필요) |
| Hybrid bonding 계면 | - | 0.8~1.2 mm²K/W | pad 밀도 20% 이상에서 이득 포화 | ◐ | [2] §2.5 ✔본문: 1.2는 Oprins 등, 0.8은 Cherman 등. 20% 포화는 §2.6.1 (Naeim 등) |
| Hybrid bonding Cu pad 배열 | - | 등가 k 2.7 / 4.2 / 7.2 | 3 µm/10 µm 피치, 5 µm/10 µm, 3 µm/6 µm 피치 순 | ◐ | [2] §2.6.1 ✔본문 (Han 등, C2W hybrid bonding) |
| Hybrid bonding Cu pad 밀도 증가 | - | 20.1에서 77.3 | z축 열전도율 285% 향상 | ◐ | [2] §2.7 ✔본문 (Kayaba 등) |
| Underfill 매트릭스 (순수 epoxy) | 약 0.2 (역산) | 약 0.2 | 아래 필러 복합재들의 "매트릭스 대비 배율"에서 역산: 0.85는 4배, 1.72는 약 8배, 10.18은 46배 | ◐ | [2] §2.4 ✔본문 (계산) |
| 필러 복합 underfill | 0.85 / 1.72 / 10.18 (through-plane) | - | h-BN+Al₂O₃ 50 wt%, Al₂O₃/BN 80 wt%, AlN/BN 75 wt% | ◐ | [2] §2.4 ✔본문 (Gao 등, Lee Sánchez 등, 세 번째 논문) |
| 자기정렬 h-BN underfill | 2.25 | 5.77 | 40 vol%, 자기장으로 수직 배향 | ◐ | [2] §2.4 ✔본문 (Hong 등) |
| Underfill (시뮬레이션 가정) | 1.0 (micro-C4 모델) | 1.0 | 논문별 가정 | ◐ | [8]* |
| Underfill (시뮬레이션 가정) | 1.4 | 1.4 | 논문별 가정 | ◐ | [미해결] |
| Adhesive (CoW 하이브리드) | 약 0.25 | 약 0.25 | MA 접착제 | ◐ | [2] §2.6.1 ✔본문 (Kayaba 등) |
| SiO₂ (TSV 절연, BEOL 유전체) | 1.38 | 1.38 | TSV 주변 passivation이 열 흐름을 막음 | ◐ | [7] ✔검색 (Si 148, Cu 401, Cu pad 401, SiO₂ 1.38을 함께 제시), [32] ✔검색 |
| Cu TSV, Cu | 372~401 | 372~401 | Cu 약 390 | ◐ | 401: [7] ✔검색. 372: [32] ✔검색. 390: [2] §2.5 ✔본문, [4] Table 1 (heat sink 390) ✔본문 |
| Solder (SnPb, SAC) | 약 50~60 | 약 50~60 | bulk Sn 약 65 | ◐ | 50: [29] ✔검색 (C4 SnPb 50, µbump SAC 50). 60과 bulk Sn 65는 [미해결] |
| Si interposer | 148 | 148 | TSV 등가 k는 피치와 passivation 의존 | ◐ | [4] ✔본문, [7], [29] |
| HBM 스택 전체 유효 (HBM2 4-Hi) | 100±10 | 7±0.7 | 병렬/직렬 저항 모델 | ● | [1] |
| TIM (칩과 lid 사이, 시뮬레이션 가정) | - | 5.2 | 실제 제품 값 아님 | ◐ | [4] ✔본문 (TIM 5.2 W/mK는 실험에 쓴 실리콘 그리스 DOW5888의 값, 같은 논문의 액체금속 TIM은 72 W/mK) |
| TIM 참고값 (indium) | - | 86 | 시뮬레이션 가정 | ◐ | [29] ✔검색 (보고서 원문에는 없던 비교용 값) |

- 체적 열용량: HBM2 stack 평균 약 2.6 MJ/m³K (실측, Si/polymer/Sn 단순 혼합 기대값보다 약 30% 높음). Si 비열 약 0.7 J/gK. — [1]
- Bonding 방식별 상대 효과: MR-MUF가 TC-NCF 대비 최고 junction 온도 14°C 낮음, TC-NCF에서 bonding 높이를 절반으로 하면 열저항 37% 감소, 유전체 k 2배는 6% 감소, hybrid bonding은 microbump 대비 열저항 22.8~47% 감소(16-Hi 시뮬레이션 47%). — [2] §2.3, §2.5 ✔본문 (각각 Lee 등, Kim 등, Kim 등, Mehta 등)
- BEOL: 면직과 면내 k가 layout(Cu 배선 방향, via 밀도)에 따라 달라지는 이방성 재료로, 단일 공개 수치는 없음. 층별 실측 프레임워크는 IEDM 2025 계열 논문과 UCSD의 BEOL + micro-C4 열저항 논문 참조. — [10], [8]
- TSV 밀도 효과: TSV 밀도 12%(11×11 어레이)에서 hotspot 약 20% 감소, 5%(7×7 어레이)에서는 오히려 악화(접착제 분포 불균일). — [2] §2.3 ✔본문 (Oprins 등)
- Cu 면적비 20~30% 이상에서 이득이 포화한다는 결과: 20%는 W2W hybrid bonding SoC 해석(Naeim 등), 30%는 TC-NCF 금속 밀도 해석(Kim 등). — [2] §2.3, §2.6.1 ✔본문

## 5. Icepak 모델링 시사점 (조사 결과에 기반한 제안)

- 선행 Icepak 사례: Zhou et al.(IEEE TCPMT 2022)는 Icepak에서 TIM, solder ball, microbump, C4를 2D plate 객체로 모델링한 CoWoS chiplet 열모델. — [3]. 단, 이 모델링 방식 자체는 이번에 원문으로 확인하지 못함.
- 참고: [4]는 Ansys 정상상태 열 모듈에서 약 102만 개 격자로 유사 구조를 해석함. 경계조건은 기판 하면 대류 2 W/m²K, heat sink 표면 50,000 W/m²K, 주위 22°C. ✔본문
- Cu-filled TSV chip의 등가 k를 Icepak으로 도출한 논문. — [7]*
- 추상화 절차(MFIT, 2025): microbump나 TSV 층의 작은 블록을 상세 모델로 풀어 k = q·l / (A·ΔT)로 등가 k를 구한 뒤 균질 블록으로 교체. 온도 강하 오차 0.1~0.5°C. Heatsink는 HTC 경계조건으로 단순화. — [5]
- 입력 방식: DRAM die는 orthotropic 블록(k_xy 약 140, k_z는 Si 기준 또는 TSV 반영), bond layer는 k_z 2~5, k_xy는 낮게(약 0.1~0.3) 설정하면 실측 구조에 가까움. — [1] 실측값 기반 (제안)
- 두께 선택: 세대별 두께(2.1장)를 쓰되, 공개값이 없는 base die 두께와 HBM4 gap은 가정치로 두고 민감도(±) 분석을 병행. — (제안)
- 중요 변수 우선순위(문헌 추세 기반): bond layer k_z와 gap, TIM1 두께와 k, base die 전력 분배, interposer 열결합. — [2], [3], [4], [9]에 근거한 종합 (제안)
- 검증 기준: 스택 유효 k(면직 약 7, 면내 약 100), HBM-GPU 온도차, 85/95/105°C 한계. — [1], [17], [18], [19]

## 6. 공개 자료 공백

- HBM3, HBM3E, HBM4의 base die와 최상단 die 두께(공개 실측 없음, 상용 teardown 보고서 가능성).
- HBM4 bond gap 절대값, 16-Hi 층별 두께.
- 벤더별 MR-MUF, NCF 재료의 k 값, TIM1(In, liquid metal)의 실제 k와 두께.
- 스택 내 die별 전력 분배와 PHY 영역 위치.
- HBM3 이후 세대의 실측 유효 k(면내, 면직).
- Si k의 온도 의존성 계수(신뢰할 수 있는 표기를 확보하지 못해 제외).

## 7. 이번 조사에서도 출처를 못 찾은 항목 ([미해결])

| 항목 | 위치 |
| --- | --- |
| HBM2 JEDEC 패키지 높이 700 µm | 2.1장 |
| 특허 인용 DRAM die 55 µm (HBM2 예시) | 2.1장 |
| HBM3E 12-Hi die 약 30 µm | 2.1장 |
| HBM4 bond gap이 12-Hi의 절반이라는 서술 | 2.1장 |
| HBM4 전력용 TSV 증가 | 2.1장 |
| Samsung I-cube interposer 100 µm | 2.2장 |
| 블로그의 HBM2e 3~5 W, HBM3 7~10 W | 3.1장 |
| HBM2 4-Hi 하단 die hotspot 차이 24°C (특허 인용) | 3.1장 |
| SoC junction 한계 약 105°C | 3.3장 |
| 블로그의 Hopper HBM 95°C 슬로다운, 98°C 사례 | 3.3장 |
| Underfill 시뮬레이션 가정값 1.4 W/mK | 4장 |
| Solder 약 60 W/mK, bulk Sn 약 65 W/mK | 4장 |

특허 인용 항목은 특허 번호가 없어 검색으로 특정하기 어려웠습니다. 원 보고서 작성 시 사용한 특허 번호나 URL이 있으면 알려주세요.

## 8. 참고문헌

**원 보고서 출처 ([1]~[22], 번호는 원 보고서 기준)**
- [1] Chalise & Cahill, Anisotropic thermal conductivity of high bandwidth memory, arXiv:2303.06785
- [2] Lee et al., Thermal Issues Related to Hybrid Bonding of 3D-Stacked HBM, Electronics 14(13), 2682, 2025 (https://www.mdpi.com/2079-9292/14/13/2682) ✔본문
- [3] Zhou et al., Thermal Modeling of a Chiplet-Based Packaging With a 2.5-D TSV Interposer, IEEE TCPMT 12(6), 956–963, 2022 (https://doi.org/10.1109/TCPMT.2022.3174608)
- [4] Feng et al., Thermal Interaction and Cooling of Electronic Device with Chiplet 2.5D Integration, Appl. Sci. 14(18), 8114, 2024 (https://doi.org/10.3390/app14188114) ✔본문
- [5] MFIT, arXiv:2410.09188
- [6] STAMP-2.5D, arXiv:2504.21140
- [7] Thermal Performance of 3D IC Package with Embedded TSVs (Icepak 12.1.6) (https://www.researchgate.net/publication/273997284_Thermal_Performance_of_3D_IC_Package_with_Embedded_TSVs)
- [8] UCSD, Back-End-of-Line and Micro-C4 Thermal Resistance (schen.ucsd.edu/lab/papers/paper73.pdf)
- [9] A Review of Multiscale Thermal Modeling in Heterogeneous 3D ICs, arXiv:2604.03290
- [10] BEOL layer-resolved thermal measurements, arXiv:2609.20379
- [11] TechInsights, Hybrid Bonding (HBM3 microbump, die 두께)
- [12] SK hynix, IEDM 2023 advanced packaging handout
- [13] heise, KAIST Teralab HBM power roadmap
- [14] Patsnap, The HBM Wars (Samsung 전력, 면적)
- [15] ServeTheHome, Samsung HBM Base Die at Hot Chips 2026
- [16] Tom's Hardware, SK hynix Hot Chips 2026
- [17] Micron HBM3E Product Brief
- [18] Vertiv, chip coolant temperature roadmap
- [19] Intel Agilex 7 M-Series HBM2E controller guide
- [20] Bakir, IEDM 2024 short course (2.5D/3D interposer)
- [21] TSMC 특허 US 11894287 (TIM, lid)
- [22] GPU 사양: Spheron, NextPCB 비교 글, Wikipedia Blackwell (GH100 814 mm²)

**이번 조사에서 추가한 출처 ([23]~[34])**
- [23] Samsung, "Samsung Develops Industry-First 36GB HBM3E 12H DRAM" (2024-02-27 보도자료). 재게재: https://www.techpowerup.com/319655/samsung-develops-industry-first-36gb-hbm3e-12h-dram, https://m.koreaherald.com/article/3336061 ✔검색
- [24] SemiEngineering, "HBM4 Sticks With Microbumps, Postponing Hybrid Bonding" (https://semiengineering.com/hbm4-sticks-with-microbumps-postponing-hybrid-bonding/) ✔검색
- [25] TechPowerUp, "JEDEC Agrees to Relax HBM4 Package Thickness" (https://www.techpowerup.com/320314/jedec-agrees-to-relax-hbm4-package-thickness) ✔검색
- [26] VLSI.kr, "HBM 8-High vs 12-High vs 16-High" (https://www.vlsi.kr/en/hbm-stack-height-8hi-12hi-16hi-en/) ✔검색 (JESD270-4 서술, 2차 자료)
- [27] SemiHub, "HBM4 Bonding Technology — MR-MUF·TC-NCF·HCB" (https://semihub.io/en/blog/hbm-guide-4.html) ✔검색 (MR-MUF 약 13 µm, 2차 자료)
- [28] Wang, Yan & Huang, Thermal analysis of 3D GPU-memory architectures with boron nitride interposer, MRS Commun., 2026 / arXiv:2510.11461 (https://arxiv.org/pdf/2510.11461) ✔검색
- [29] ThermLeT: Transformer-based Temperature Prediction for 2.5D Chiplet Architecture, arXiv:2611.21954 (https://arxiv.org/html/2611.21954) ✔검색
- [30] (예약, 미사용)
- [31] Oprins et al., Characterization and Benchmarking of the Low Intertier Thermal Resistance of 3D Hybrid Cu/Dielectric W2W Bonding, J. Electron. Packag. 139(1), 011008 (https://asmedigitalcollection.asme.org/electronicpackaging/article-abstract/139/1/011008/372641/Characterization-and-Benchmarking-of-the-Low) ✔검색 (4.2 mm²K/W 수치의 원 논문일 가능성, 미확인)
- [32] Thermal-Aware Floorplanner for 3D IC, including TSVs, Liquid Microchannels and Thermal Domains Optimization, arXiv:2402.14627 (https://arxiv.org/pdf/2402.14627) ✔검색 (TSV 372, SiO₂ 1.38)
- [33] NI / imec, Probing of Large-Array, Fine-Pitch Microbumps for 3D ICs (https://ni.com/ro-ro/innovations/case-studies/19/probing-of-large-array-fine-pitch-microbumps-for-3d-ics.html) ✔검색
- [34] Wevolver, HBM Memory: Complete Engineering Guide & Design Optimization 2025 (https://www.wevolver.com/article/hbm-memory-complete-engineering-guide-design-optimization-2025) 및 What is High Bandwidth Memory 3 (HBM3): Complete Engineering Guide 2025 (https://www.wevolver.com/article/what-is-high-bandwidth-memory-3-hbm3-complete-engineering-guide-2025) (이전 검색에서 확인, 어느 수치가 어느 글인지 미확인)


---

# 출처 보강 및 수정 권고

**감사 기준일:** 2026-11-18  
**목적:** 본문 수치 중 출처가 2차 자료·상용 발표·특정 시뮬레이션 조건에 기대는 부분을 1차 공개자료로 보강하고, 직접 입력값으로 사용하면 안 되는 주장을 표시한다. 출처가 공개되지 않은 내부 수치는 임의로 채우지 않았다.

## 핵심 판단

이 보고서는 입력 후보를 넓게 찾는 데 유용하지만, 수치들을 그대로 한 Icepak 형상에 합치면 실제 상용 HBM3/HBM4 모델이 되지 않는다. HBM2 철회 논문의 수치, HBM3 세대별 벤더 공정, HBM4의 표준 외형, 2.5D 시험차량의 가정 물성, 그리고 GPU 제품 TDP를 서로 분리해야 한다.

ISSCC/IEDM의 삼성·SK hynix 저자 발표는 공정·제품의 직접적인 제조사 기술 근거로 가치가 높다. 다만 제조사 자체 비교 결과는 독립된 실험 재현과 같은 수준이 아니다. 측정 시편, 경계조건, 원시 데이터, 불확도와 평가 지표가 공개되지 않은 발표값은 **벤더 보고값**으로 표시한다.

## 본문 항목별 보강

| 본문 항목 | 보강할 1차 출처 | 출처가 실제로 뒷받침하는 내용 | 모델 입력 시 주의 |
|---|---|---|---|
| HBM3/HBM3E 세대별 패키지 외형·bump | SK hynix Moon, Son & Lee, IEDM 2023 논문/핸드아웃 [35] | Table 1에 HBM3와 HBM3E 각각 11×11 mm, 7,775 microbumps, pitch 96×110 µm를 제시. 같은 문서의 Table 1은 용량/적층/속도도 세대별로 나열. | 제조사 기술자료의 대표 구성값이다. JEDEC device dimensions 표 및 특정 제품 데이터시트와 대조하고, 2023년 자료의 HBM3E 속도/제품 상태를 최신 SKU에 그대로 적용하지 않는다. Microbump pitch는 DRAM-DRAM die-to-die pitch와 같다고 단정하지 않는다. |
| TC-NCF와 MR-MUF 열 비교 | 같은 SK hynix IEDM 2023 자료 [35] | Table 2는 해당 비교에서 NCF k=0.3, MUF k=0.7–2.0 W/m·K, HBM2E 8-Hi 상대 열저항 TC-NCF=1, MR-MUF=0.5–0.64 이하, 특정 2 Gbps/1.25 VDD/IDD4 조건의 Tj 약 112/100°C를 제시. Fig.6은 2.0 Gbps IDD4에서 평균 ΔTj≈14°C로 표시. | HBM2E 8-Hi 조건의 벤더 비교값이지 HBM3E/HBM4의 보편 열전도도 또는 실측 제품 온도가 아니다. 전체 시편 구조·경계조건·통계가 제한적으로만 기술되므로 독립 검증 전에는 ‘제조사 평가값’으로 인용한다. NCF/MUF k를 다른 제품의 동일 재료 k로 복사하지 않는다. |
| HBM3E 12-Hi die thinning 및 TC-NCF gap | Samsung 공식 HBM3E 12H 발표 [36]; SK hynix 공식 HBM3E 12-Hi 양산 발표 [37] | Samsung은 12H가 8H와 같은 높이 규격을 만족하고 chip-to-chip gap 7 µm, 다양한 크기의 signal/thermal bumps를 사용한다고 발표. SK hynix는 DRAM die를 이전 8-Hi 대비 40% 얇게 하여 같은 package thickness에 12-Hi를 구현하고, 전 세대 대비 heat dissipation 10% 개선을 발표. | Samsung 7 µm는 해당 TC-NCF 제품의 chip gap 주장으로, NCF의 순수 두께·모든 계면의 BLT 또는 SK hynix 제품 치수가 아니다. SK의 40%는 상대 감소율이지 절대 die 두께가 아니다. ‘10% 개선’은 벤더 주장으로 조건/독립 측정값을 추가 확인해야 한다. |
| HBM4 제품 아키텍처 | Samsung, ISSCC 2026 Paper 15.6 공식 press kit [38]; SK hynix HBM4 제품 기술 페이지 [39] | Samsung 발표 개요는 36 GB, 12 DRAM die, 2,048 I/O, 3.3 TB/s 및 1c급 10 nm DRAM core + 4 nm logic base die를 기술. SK hynix 제품 페이지는 HBM4 2K I/O, 최대 16-Hi/48 GB 및 Advanced MR-MUF를 설명. | ISSCC press kit은 아키텍처/회로 제품 성능 자료이며 layer-by-layer thermal characterization이 아니다. SK 페이지는 제조사 주장이다. HBM4 die 두께·gap·TSV 치수·열물성이 이 자료로 확정되는 것은 아니다. JEDEC HBM4 표준 외형과 실제 제조사 제품 구성을 별도로 기록한다. |
| HBM 스택 모델 및 실험 검증 | Kim et al., Samsung, iTherm 2022 [40] | 측정 기반 HBM 열모델, 2 ASIC + 8 HBM SiP의 열 거동 실험, stack thermal resistance 평가 방법, system-level 온도 예측 “97% accuracy”를 초록에서 보고. | HBM thermal methodology의 가장 직접적인 참고자료다. 그러나 초록만으로 97% 지표의 수학적 정의·오차 분포·보정/검증 분할을 알 수 없다. “온도 오차 3%”처럼 환산하지 말고 전문 확보 전에는 정확도 정의 미확인으로 둔다. HBM3/4의 내부 k값을 주는 논문은 아니다. |
| BEOL 층별 열전도도 | Chen et al., IEDM 2025 [41] | TDTR layer-by-layer mapping 및 SSTR 누적 열저항 측정으로 28–3 nm 공정의 6개 칩 BEOL interconnect 층 대부분에서 effective k 약 1–2 W/m·K를 보고. | 보고서의 BEOL 등가 k의 규모를 점검할 강한 실측 참고다. 특정 GPU/HBM base-die의 layout·BEOL stack에 대한 직접 측정은 아니므로 GPU FEOL=7.9, BSPDN=83/71 또는 HBM BEOL에 바로 대입하지 않는다. DOI 초록까지만 확인; 전문의 layer 정의·방향·불확도를 추가 확인한다. |
| HBM3E workload power | “Understanding the Power Consumption of Modern HBM…”, 2026 arXiv [42] | HBM2 36개 실물 칩으로 전력 특성을 측정하고, 3대 NVIDIA H200의 HBM3E memory-power 측정 평균과 모델 예측을 비교. 논문 초록은 high-throughput read microbenchmark에서 2.4–5.3% 차이를 보고하며, 본문은 세 GPU 평균 약 248 W를 보고. | 248 W는 특정 H200들에 탑재된 전체 HBM memory subsystem의 해당 workload 측정이지 HBM 단일 stack power나 die별 공간 전력지도 아니다. HBM2 데이터로 모델을 만들고 HBM3E 시스템 측정에 대조한 연구이며 arXiv preprint다. 제품의 항상-최대 소비전력으로 쓰지 않는다. |
| HBM 제품 operating temperature | Micron HBM3E Product Brief [43] | Micron HBM3E의 form factor 11×11×0.72 mm 및 T_OPER 0–105°C를 해당 제품 사양으로 제시. | T_OPER은 해당 Micron 부품의 동작 온도 범위다. 모든 HBM의 junction limit, throttle onset, 신뢰성 수명 경계와 동의어가 아니다. refresh/throttle은 해당 HBM과 memory controller/플랫폼 문서로 각각 확인한다. |
| TIM·cold-plate 시험 사례 | Feng et al., Applied Sciences 2024 [44] (원 보고서 [4]) | 특정 2.5D chiplet FEM에서는 TIM=5.2 W/m·K, bump 복합층=5 W/m·K, TIM 두께 100 µm, bump layer 60 µm, interposer 200 µm 등을 사용. 별도 test vehicle에서 DOW5888 silicone grease와 liquid-metal TIM을 비교. | 이는 HBM3/HBM4 제품 구조를 재현한 것이 아니다. 모델의 5.2는 논문 시나리오 입력으로 보고하고 실제 TIM batch/BLT의 독립 측정값으로 표현하지 않는다. 해당 논문의 boundary/유량/접촉 조건까지 함께 인용한다. |

## 기존 출처 목록에서 우선 수정할 레코드

- **[1] 철회 상태를 명시하고 검증 목표에서 제외:** arXiv:2303.06785의 140/2/100/7 W/m·K와 HBM2 layer geometry는 corrected version/저자 확인 전까지 provisional. HBM3/HBM4 validation target으로 쓰지 않는다.
- **[2], [9] review는 논문 탐색 인덱스로 사용:** hybrid bond, filler underfill, 온도 개선률은 해당 review가 인용한 원 논문별 구조·시험 정의를 추적해 원문으로 교체한다.
- **[11] TechInsights:** 공개 가능한 제목/시편/그림/치수 페이지가 확보되지 않으면 수치의 1차 검증 출처로 쓰지 않는다. “상용 tear-down”의 제조사·HBM 세대·샘플 수와 측정 방법을 명시한다.
- **[13], [14], [15], [16], [18], [25]–[27], [34]:** 보도·리서치 플랫폼·블로그·기술 가이드는 공식 문서 또는 원 논문이 확인되면 1차 출처로 바꾸고, 불가능하면 보조자료라고 등급을 내린다.
- **[17], [22]:** Micron product brief는 HBM3E 제품 외형/온도 범위에 적합하다. GPU TDP는 H100 등 NVIDIA 공식 datasheet, MI300X는 AMD 공식 datasheet에서 인용한다. GPU TDP는 package 내 GPU die input이며 HBM 전력으로 분할하지 않는다.
- **[35]의 IEDM 열 비교값:** 기존 문서가 이 자료의 MR-MUF/TC-NCF 결과를 제품 일반값으로 요약했다면, HBM2E 8-Hi·시험 속도·전압·IDD mode를 붙여 범위를 제한한다.

## 모델 입력표에 추가할 provenance 열

각 입력마다 아래 항목을 채워야 같은 단위의 서로 다른 정의를 혼합하지 않는다.

| 열 | 기록 내용 |
|---|---|
| 대상 및 공정 | HBM 세대, 제조사, 8/12/16-Hi, TC-NCF/MR-MUF/hybrid bonding |
| 값의 종류 | JEDEC envelope / vendor datasheet / direct measurement / vendor evaluation / numerical-model input / assumption |
| 정의 및 방향 | bulk material k, layer effective k, in-plane/cross-plane, joint R'', package-level θ, TDP, stack power 등 |
| 기준면·형상 | reference planes, 면적, 실제 층 포함 범위, 접촉·TBR 포함 여부 |
| 조건 | 온도, power/workload, VDD, data rate, boundary conditions, TIM BLT/압력/유량 |
| 불확도 및 전용성 | uncertainty, 반복 수, 세대/공정 전용 여부, 독립 검증 여부 |

## 남겨둘 미해결 항목

현재 확인한 공개 ISSCC/IEDM 및 제조사 자료로도 HBM3/HBM4의 제품별 DRAM die 절대 두께, top/base die 두께, die별 TSV geometry/volume fraction, HBM3/4 각 층의 방향별 k, die별 전력지도, HBM4 bonding gap·NCF/MUF의 실제 k와 BLT를 보편값으로 확정할 수 없다. 이 항목은 숫자를 다른 세대나 자료에서 끌어와 채우지 말고, 특정 제품을 택한 뒤 (1) 제조사 공개 자료 추가 탐색, (2) 논문 저자/회사 technical paper, (3) coupon/RVE 상세모델, (4) 독립 TTV 측정의 순서로 검증해야 한다.

## 추가 참고문헌

**[35] 제조사 기술논문 / IEDM 2023**  
Ki-III Moon, Ho-Young Son, Kangwook Lee, “Advanced Packaging Technologies in Memory Applications for Future Generative AI Era,” IEEE IEDM 2023 handout. [PDF](https://iedm23.mapyourshow.com/mys_shared/iedm23/handouts/15-6_Tue_14482.pdf). Table 1 package generation data; Table 2 and Fig. 6 TC-NCF/MR-MUF comparison. Primary company-authored source; product comparison conditions must remain attached.

**[36] 제조사 공식 발표 / Samsung, 2024-02-27**  
“Samsung Develops Industry-First 36GB HBM3E 12H DRAM.” [Samsung Semiconductor newsroom](https://semiconductor.samsung.com/news-events/news/samsung-develops-industry-first-36gb-hbm3e-12h-dram/). Supports 12H/8H same-height claim, 7 µm chip gap and variable bump-size strategy. Vendor-reported product statement.

**[37] 제조사 공식 발표 / SK hynix, 2024-09-26**  
“SK hynix Begins Volume Production of the World’s First 12-Layer HBM3E.” [SK hynix newsroom](https://news.skhynix.com/en/sk-hynix-begins-volume-production-of-the-world-first-12-layer-hbm3e/). Supports 12-Hi, 36GB, 40% relative die thinning, same thickness as previous 8-Hi and claimed 10% heat-dissipation improvement. No absolute die thickness or full thermal test method in the release.

**[38] Conference primary material / Samsung, ISSCC 2026, Paper 15.6**  
“A 36GB 3.3TB/s HBM4 DRAM with Per-Channel TSV RDQS, Auto Calibration and Fully-Programmable MBIST.” [ISSCC 2026 Press Kit](https://static1.squarespace.com/static/6130ef779c7a2574bd4b8888/t/69a9c050c62f5720adbc05eb/1772732500368/ISSCC2026PressKit.pdf). Press-kit summary only: 12-Hi, 36GB, 2048 I/O, 3.3TB/s, 1c DRAM and 4nm base die. Does not validate thermal inputs.

**[39] 제조사 product page / SK hynix HBM4**  
[SK hynix HBM4 product information](https://product.skhynix.com/products/dram/hbm/hbm4.go). Manufacturer reports HBM4 2K I/O, Advanced MR-MUF and up-to-16-Hi configurations. Product-page claims; not a layer-property measurement.

**[40] 측정 기반 HBM thermal model / iTherm 2022**  
Taehwan Kim et al., “Thermal Modeling and Analysis of High Bandwidth Memory in 2.5D Si-interposer Systems,” IEEE iTherm 2022. DOI [10.1109/iTherm54085.2022.9899586](https://doi.org/10.1109/iTherm54085.2022.9899586). IEEE Xplore [record and abstract](https://ieeexplore.ieee.org/document/9899586/). Conference program lists Samsung authors [here](https://www.ieee-itherm.net/wp-content/uploads/2022/08/ITherm-2022-Final-Program.pdf). Full text remains needed to interpret its 97% metric and method details.

**[41] BEOL layer-resolved thermal metrology / IEDM 2025**  
“First Demonstration of Three-Dimensional Thermal Conductivity Distribution Measurements of Interconnect Stacks Down to 3nm Process Nodes,” IEEE IEDM 2025. DOI [10.1109/IEDM50572.2025.11353753](https://doi.org/10.1109/IEDM50572.2025.11353753). [IEEE Xplore abstract](https://ieeexplore.ieee.org/abstract/document/11353753). Abstract reports TDTR mapping/SSTR and effective k≈1–2 W/m·K for most layers across six 28–3 nm-node chips. Not HBM-specific.

**[42] HBM power characterization / preprint, 2026**  
“Understanding the Power Consumption of Modern High Bandwidth Memory: Experimental Analysis and Modeling Using Real HBM2 DRAM Chips.” [arXiv:2610.14244](https://arxiv.org/abs/2610.14244). HBM2 experimental characterization plus measured HBM3E-based H200 system power comparison; preprint, not a universal stack-power specification.

**[43] 공식 제품 자료 / Micron HBM3E, Rev. C, 2023-10**  
[Micron HBM3E Product Brief](https://assets.micron.com/adobe/assets/urn%3Aaaid%3Aaem%3Ab710d8f2-7f66-44c1-a234-456e2b986347/original/as/hbm3e-product-brief.pdf). 11×11×0.72 mm and T_OPER 0–105°C for this product brief only.

**[44] 2.5D chiplet test vehicle / 2024**  
Jianyu Feng et al., “Thermal Interaction and Cooling of Electronic Device with Chiplet 2.5D Integration,” *Applied Sciences* 14(18), 8114 (2024), DOI [10.3390/app14188114](https://doi.org/10.3390/app14188114). [Full text](https://www.mdpi.com/2076-3417/14/18/8114). Useful boundary/TIM/test-vehicle workflow analogue; not HBM product characterization.

**[45] GPU 공식 제품 자료**  
NVIDIA, [H100 datasheet](https://resources.nvidia.com/en-us-gpu-resources/h100-datasheet-24306) (H100 SXM up to 700 W); AMD, [MI300X datasheet](https://www.amd.com/content/dam/amd/en/documents/instinct-tech-docs/data-sheets/amd-instinct-mi300x-data-sheet.pdf) (maximum TBP 750 W). These are accelerator-level ratings, not HBM stack powers.

## 업데이트한 출처 상태

- 1차/공식: [35]–[45] as described above, with each source's claim scope limited.
- 제조사 주장: Samsung and SK hynix press/product pages and vendor-authored conference data; primary to the vendor's own reported configuration, not independent confirmation.
- Preprint: [42], useful new HBM2/HBM3E power measurement method/results, pending peer review.
- Prior HBM2 thermal reference [1]: withdrawn, not suitable as validation truth.
- Source access: reviewed full open text for [35], [36], [37], [44]; ISSCC Press Kit for [38]; abstracts/metadata for [40], [41]; arXiv manuscript for [42]. Exact standard values remain subject to the user's official JEDEC copies.

## 보충: 접합부·TIM의 실측 자료 및 제조사 비교자료

추가 열물성 조사 노트(`research_notes/HBM3 HBM4 참고문헌 보강/thermal_properties.md`)에서 확인한 내용 중, 입력표에 직접 도움이 되는 자료를 덧붙인다. 이 자료들은 이전 표의 공백을 줄여주지만, 어느 것도 완전한 상용 HBM3/HBM4 layer-by-layer 열물성 데이터셋은 아니다.

| 필요한 근거 | 추가 1차 자료 | 보고된 관찰 | 사용 범위와 한계 |
|---|---|---|---|
| HBM2E 계면 공정별 비교의 독립에 가까운 상세 조건 | SK hynix 저자 ECTC 2023 논문 [46] | 특정 8-Hi HBM proxy/Si-interposer package에서 die gap 15 µm를 보고. 2.0 Gbps, DRAM IDD4, VDD 1.26 V 조건에서 MR-MUF 평균 DRAM Tj가 TC-NCF보다 14°C 낮았다고 보고. | 동일 논문의 특정 시편·조건에서의 온도 비교다. MUF 열전도도 측정값이나 HBM3/HBM4 제품의 보편 성능이 아니다. 보고된 온도차를 k 또는 R''로 역산하지 않는다. |
| 마이크로범프+언더필 joint의 면적 정규화 열저항 | IBM, SEMI-THERM 2012 [47] | 특정 4-chip test vehicle에서 bump 지름 약 25 µm, pitch 50/71/100 µm, 접합 후 높이 평균 16.1 µm; joint 열저항 8.0/15.5/19.0 °C·mm²/W. | 해당 bump/underfill 및 기준면에 대한 시험차량 측정이다. 순수 Cu/솔더 k가 아니며 상용 HBM3/4 값으로 전용하지 않는다. 단위 환산: 1 °C·mm²/W = 10⁻⁶ m²·K/W. |
| TIM bulk 저항과 접촉저항 분리 | Amkor lidded FCBGA TTV 자료 [48] | TTV에서 BLT, 조립 상태와 ΘJC·A를 함께 다루며, TIM bulk term과 contact term을 분리해 해석하는 방법을 제시. | HBM 전용 시편이 아니라 TIM/패키지 TTV 방법 참고다. k만으로 조립체 열성능을 설명할 수 없음을 보여주는 방법론으로 인용한다. |
| 삼성·SK의 제품 세대 간 열성능 주장 | 삼성 HBM3E/HBM4 공식 제품 발표, SK hynix HBM3E 제품자료 [49] | 삼성은 HBM3E의 predecessor 대비 11% 열저항 개선, HBM4 발표는 HBM3E 대비 10% 열저항 개선 및 30% 열방출 개선을 주장. SK는 HBM3E Advanced MR-MUF의 10% 열방출 개선을 주장. | reference planes, 온도 metric, power, cooling, uncertainty가 공개 자료에 충분히 정의되지 않은 제조사 제품 비교 주장이다. 입력 k로 변환하거나 서로 직접 비교하지 않는다. 재현/비교 목표로만 취급한다. |

**연구 설계에 주는 함의:** 계면을 단일 등방성 k값으로 뭉개기 전에 joint의 면적 기준 열저항 `R''`와 기준면을 기록한다. 마이크로범프 RVE에는 bump 경로와 NCF/MUF 병렬 경로를 모두 넣고, TIM 평가에서는 `BLT/k`와 접촉저항을 분리한다. 온도 하나를 맞추기 위해 k·접촉저항·HTC를 동시에 피팅하면 서로 구분되지 않을 수 있으므로, 독립 coupon/TTV 관측량과 holdout 조건을 둔다. 이는 문헌의 직접 결론이 아니라 저항 분해와 파라미터 식별성에 근거한 모델링 권고다.

**[46] 측정 비교 / SK hynix 저자, ECTC 2023**  
“Thermal Characteristics of HBM with Molded Underfill and Non-Conductive Film,” [논문 PDF](https://conferences.computer.org/ectc/pdfs/ECTC2023-1NkkviSxgDnmPjptC1ysqm/349800a878/349800a878.pdf). Specific 8-Hi proxy package and operating condition; see full text for sample and test setup.

**[47] 측정 joint R'' / IBM, SEMI-THERM 2012**  
“Measurement of Microbump Thermal Resistance in 3D Chip Stacks,” [IBM Research record/abstract](https://research.ibm.com/publications/measurement-of-microbump-thermal-resistance-in-3d-chip-stacks). Abstract-level record; values apply to the reported test vehicle.

**[48] TIM TTV method / Amkor, 2021**  
“High Performance TIM for Lidded FCBGA Products,” [presentation PDF](https://imapsource.org/article/116398-high-performance-tim-for-lidded-fcbga-products/attachment/223693.pdf). A lidded FCBGA TTV and interface-resistance method, not an HBM-specific product dataset.

**[49] 제조사 제품 비교자료**  
Samsung [HBM3E](https://semiconductor.samsung.com/dram/hbm/hbm3e/), Samsung [HBM4 production release](https://news.samsung.com/global/samsung-ships-industry-first-commercial-hbm4-with-ultimate-performance-for-ai-computing), SK hynix [HBM3E product page](https://product.skhynix.com/products/dram/hbm/hbm3e.go?appTypCd=APX01&treeNo=1116). Product-level comparative claims; no disclosed layer-wise `k` or fully specified thermal reference plane in these public summaries.
