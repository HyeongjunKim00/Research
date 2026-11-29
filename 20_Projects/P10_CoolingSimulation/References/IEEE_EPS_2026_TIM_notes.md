# IEEE EPS 2026 — TIM Strategy for AI/HPC (발췌 노트)

- **출처:** Jie Geng (Indium Corporation), "Thermal Interface Materials (TIM) Strategy for Thermal Management in AI and HPC Applications", IEEE EPS Newsletter, 2026-03.
- **URL:** https://eps.ieee.org/wp-content/uploads/2026/03/M-and-P-TC-Thermal-Interface-Materials-TIM-Strategy-for-Thermal-Management-in-AI-and-HPC-Applications-2026-IEEE-EPS-Newsletter_Final_YL2.pdf
- **등급:** [B] 신뢰 2차(업계 기술자 기고, 솔더/금속 TIM 제조사 관점). 열람 2026-11-11, pdftotext 전문 확인.

## 핵심 수치 (lid↔콜드플레이트 TIM2급 재료)
| 종류 | bulk k (W/mK) | 총 면적저항 R″ (K·cm²/W) | 비고 |
|---|---|---|---|
| 솔더 TIM | 50–90 | 0.02–0.08 (<50µm BLT) | 금속 결합, warpage시 피로 위험 |
| 갈륨 액체금속 | >25 | <0.05 | 순응성↑, 봉지·마이그레이션 관리 필요 |
| 압축 금속(인듐 Heat-Spring) | metal | 0.05–0.15 | 비평탄면 허용, 압력·형상 의존 |
| 그리스/PCM | (2–10 / 1–5) | — | pump-out·dry-out 열화, 본문은 k 미명시 |

## 개념·추세
- **TIM 위치별 명명:** TIM1 = die↔lid, **TIM2 = lid↔콜드플레이트**, TIM1.5 = die↔콜드플레이트(lidless 직접냉각).
- lidless/direct-to-cold-plate는 **실재·성장** 아키텍처. 단 die warpage를 stiff heat spreader 없이 받아야 해 TIM1.5가 가장 민감.
- 대형 패키지(>55×58mm급)는 warpage가 공칭 BLT에 필적 → 균일 BLT 가정이 깨짐. 열저항은 conductivity만이 아니라 **BLT 균일성·접촉압력**이 지배.
- **업계 추세:** 금속계 TIM으로 이동. NVIDIA 2025-01 RTX 5090에 그리스→액체금속 채택 [17]. Sony PS5도 LM.
- warpage 연구 [10]: clamp 400kPa에서 BLT ~36µm→~9µm로 감소, 열저항 개선.

## P10 적용 함의
- 우리 초기 TIM2 가정(k=5.0/100µm → R″=0.20)은 위 **모든 금속 TIM2보다 2.5~10배 고저항** = AI/HPC 콜드플레이트엔 비현실적으로 보수적. Phase 3b "lid 이득 붕괴"는 이 가정 아티팩트 가능성.
- 2026-11-11 형준님 지시로 TIM2 → **고성능 그리스 k=5.2/40µm (R″=0.077)**로 수정해 Phase 3c 재실행.
- TIM1(우리 k=9.71/200µm → R″≈0.21)도 그리스급이라 lid에 불리하게 편향 — 추후 검토 대상.
