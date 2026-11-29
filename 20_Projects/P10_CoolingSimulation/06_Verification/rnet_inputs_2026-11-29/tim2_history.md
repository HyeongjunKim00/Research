# TIM2 두께·k 후보 이력 (요청 4)

저장소(스크립트 이력·Research_Log·References·원격 run)에서 확인한 TIM2 **두께·k 후보 전수**. **값은 고르지 않음** — 선택은 사용자 몫.
TIM2 = lid ↔ 콜드플레이트 사이 계면재(`References/IEEE_EPS_2026_TIM_notes.md:16`).

| # | 두께(BLT) | k [W/mK] | R″ [K·cm²/W] | 쓰인 구성/run | 출처 · 근거등급 |
|---|---|---|---|---|---|
| 1 | 100 µm | **5.0** | 0.20 | IEDM baseline 수정(Run_016~036), 2026-11-11 | `Research_Log.md:14` — 형준 지시, **[T] 가정값·문헌 미대조**. `IEEE_EPS_2026_TIM_notes.md:23` 지적: 금속 TIM2보다 2.5~10× 고저항=비현실적 보수적 |
| 2 | 40 µm | **5.2** | 0.077 | Phase 3c(Run_040~055), 2026-11-11 | `Research_Log.md:17` — 형준 제공 스펙 **TC-5888급**. 문헌 근거 `05_Reports/..입력자료_v3.md:143,257`(Feng et al., Appl. Sci. 2024 — DOW5888 실리콘그리스 k=5.2, BLT 100µm/DOW5888 비교) **[B/C: 논문 시나리오 입력, 제품 실측 아님]** |
| 3 | **100 µm** | **8.0** | 0.125 | **B200 `B200_T*um` lid-두께 sweep (TIM2 ON)**, 2026-11-17 | 원격 `Runs/B200_T3000um/Model/b200_2die_8hbm.py:88` `T_TIM2=0.100` + `:110` `K["TIM2"]=(8,8)` **[S]**. TIM1과 **같은 폴리머(k8)** 가정. ⚠ 이 run들은 lid 60.3×64.95·T_amb20(옛 구성) |
| 4 | **0 (제거)** | (8.0, 미사용) | 0 | **현재 B200**(area/thickness sweep), 2026-11-19~ | `B200_Model/b200_2die_8hbm.py:89` `T_TIM2=0.000`, `:111` `K["TIM2"]=(8,8)`(정의만, 미사용). DLC HTC를 lid 윗면 직접 **[S]** |
| 5 | 40 µm | 5.2 | 0.077 | `Baseline_IEDM2025_adiabatic_lid3mm` | `.../Baseline_IEDM2025_adiabatic_lid3mm/README.md:13,73` `T_TIM2=0.040, k=5.2` **[동일: #2 grease]** |

## 참고 (금속 TIM2 벤치마크, 값 아님)
- `IEEE_EPS_2026_TIM_notes.md:7-24` [B, Indium "TIM Strategy for AI/HPC" 원문]: 솔더 k50–90·R″0.02–0.08, 액체금속 k>25·R″<0.05, 압축금속 R″0.05–0.15. NVIDIA 2025 LM 채택. → 후보 #1(R″0.20)은 이들보다 2.5~10× 고저항.

## 이번 dry-run에서 쓴 값
- `geometry_TIM2on.csv`는 **두께 40µm(0.040)** 만 적용(요청 4 기본값). **k는 현재 코드값 8.0 그대로**(변경 안 함). 다른 k를 쓰려면 `K["TIM2"]`를 바꿔야 하며, geometry CSV엔 k가 없으므로 `materials.csv`에서 지정. **어떤 (두께,k)를 쓸지는 선택하지 않음.**

## 미확인
- 후보 #2(5.2/40µm)의 contact resistance 성분, #3(8.0/100µm)의 BLT 근거 문헌: 저장소 내 1차 측정자료 없음(가정/논문 시나리오 입력).
