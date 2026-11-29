# R-network 입력자료 (B200 2.5D HBM-GPU, 상단 냉각경로)

생성 2026-11-29. 목적: B200 모델을 다른 도구에서 **3D 열저항망(유한체적)**으로 재구성하기 위한 입력 추출. **해석·결론 없음, 자료만.**
권위 소스: `../../01_Simulation/Icepak/B200_Model/b200_2die_8hbm.py` (+ `MODEL_SPEC.md`). 값은 짐작 없이 코드에서 추출, 줄번호 병기. 확인 못 한 건 "미확인".

> **주의/준수:** Dropbox 미접근. AEDT solve 미실행(형상 dry-run만). 원본 `.py` 미수정(TIM2는 임시복사본에서만). `.aedt` 미복사(아래 CSV는 Export 산출물). 사용자 지시로 **이 폴더는 git 커밋**함.

## 파일 목록
| 파일 | 내용 |
|---|---|
| `geometry_TIM2off.csv` | **현재 설정 그대로** dry-run (T_TIM2=0, LID_SIDE=75, T_LID=3, H_TOP=15000). 518 bodies. |
| `geometry_TIM2on.csv` | 임시복사본에서 **T_TIM2=0.040만** 바꿔 dry-run. 519 bodies(= TIM_ColdPlate 1개 추가). |
| `report_TIM2off.txt` | dry-run 텍스트 리포트(평면/단면 치수, z 스택, 전력, pre-flight). |
| `materials.csv` | 재질별 k_inplane/k_crossplane(+cross=Z축), 사용 블록 수·예시. |
| `code_excerpts.md` | build() TIM1/Lid/TIM2, 냉각 Wall, sources(), void 처리 — 줄번호 발췌. |
| `tim2_history.md` | TIM2 두께·k 후보 전수 + 출처·근거등급. (값 선택 안 함) |
| `open_questions.md` | MODEL_SPEC↔코드 불일치, HBM 스택 좌표, PHY 방향 등 코드로 확인. |
| `reference_results/` | 교차검증용 Icepak Export CSV(아래). |

## geometry_*.csv 열 정의 (dry_run, 코드 L1314)
헤더: `name,x,y,z,dx,dy,dz,material,power_W,group`
- **단위 mm**(좌표·치수), **power_W = 그 body의 총 발열량[W]**(체적 균일; 면열원 아님 → §sources).
- **좌표 기준:** 원점 (0,0,0) = laminate 왼쪽아래 모서리, **z 위쪽**(L274). `x,y,z`=body 최소 모서리, `dx,dy,dz`=변 길이. body 범위 = [x, x+dx] 등.
- `material` = `im_<재질>` (물성은 materials.csv). `group`: sub/gpu/base/dram/mold/hs/**src_gpu**/**src_base**. `src_*`는 host 층을 평면에서 쪼갠 발열 조각(나머지 조각은 `<host>_NN`으로 host의 잔여전력 보유).
- **합계(TIM2off):** 518 bodies, 총 1068 W(= GPU 2×414 + HBM 8×30). `power_W>0`인 body만 발열.

## reference_results/
| 파일 | 설명 |
|---|---|
| `object_temperatures_B200_A075mm_H15000.csv` | **TIM2=0 기준셀**(LID 75, H 15000, lid 3mm, T_amb 45). body별 Tmax/Tmin[°C]. GPU_peak=95.84 / HBM_peak=102.82. |
| `resistance_profile_B200_A075mm_H15000.csv` | 같은 셀, 면적평균 평면온도 + BC heat split(post_resistance.py). |
| `object_temperatures_B200_T3000um_TIM2on.csv` | **유일한 TIM2>0 solve 계열**(B200_T*um lid-두께 sweep)의 lid 3mm 셀. GPU=74.73 / HBM=53.55. **⚠ 옛 구성**: `T_TIM2=0.100`(k8), lid **60.3×64.95**(직사각, 75×75 아님), **T_AMB=20**(45 아님) → 현재 모델에 TIM2만 켠 것이 **아님**. 상세 open_questions/tim2_history. resistance_profile 없음(해당 run이 post_resistance.py보다 앞섬). |

### object_temperatures.csv 열·정의 (driver_3_post.py)
- 헤더 `name,group,x,y,z,dx,dy,dz,power_W,Tmax_C,Tmin_C` (L79). body 1개당 1행(geometry와 동일 순서).
- **Tmax_C/Tmin_C = 그 body의 체적 최대/최소 온도** — FieldCalculator `EnterVol(obj)`+`Maximum`/`Minimum` (L35-46, 83-84). 체적값(면 아님).
- **GPU/HBM peak 산출**(ps1 Peaks-From-OTC): GPU = group∈{gpu,src_gpu}의 Tmax 최대; HBM = group∈{base,dram,src_base}의 Tmax 최대. nan 행 제외.

### resistance_profile.csv / resistance_raw_grid.csv
- `post_resistance.py`가 **면적평균 평면온도**(지정 footprint에서 grid 샘플 평균; STEP 0.25mm die / 0.5mm lid·lam, 면에서 EPS=1µm 안쪽)와 BC heat split 추출. 열 정의는 code_excerpts §post.
- footprint: GPU=`GPU1/2_Carrier`(25×32), HBM=`HBM*_BaseSi`(10.975²×8), lid=`HeatSpreader`, laminate=`Substrate`(75×75), active=`Interposer_Si`(53×57).
- **⚠ Q_bot_W는 진단값:** `Q_bot = H_BOTTOM(200)×A_lambot×(Tbar_lambot−T_amb)`로 계산(L151) — 실제 solve는 바닥 **단열**(`COOL_BOTTOM=False`)이라 적용된 열유속 아님. `Q_sum=Q_top+Q_bot`도 그래서 1068 초과. 저항망에선 바닥=단열로 둘 것.
- **`../../01_Simulation/Icepak/Runs/resistance_raw_grid.csv`**: **lid두께 × HTC 42셀**(cell=`B200_H{htc}_LID{thk}um`, thk∈{500,1000,2000,4000,8000,12000,16000}µm × H∈{1000,5000,10000,15000,30000,50000}), **현재 구성(TIM2 off, 75×75, T_amb45)**. 기준 area셀(A075mm_H15000)은 **이 격자에 없음**; lid 3mm도 없어 `H15000_LID2000um`(Tbar_lidtop 57.658)·`H15000_LID4000um`(57.658)이 브라켓.

## dry-run 임시복사본 diff (요청대로 보고)
`geometry_TIM2on.csv`는 `_tmp_tim2_dryrun.py`(원본 복사)에서 **1줄만** 변경해 생성:
```
L89:  - T_TIM2       = 0.000   (원본)
      + T_TIM2       = 0.040   (BLT 40µm; MODEL_SPEC/README의 grease BLT 후보)
```
※ **두께만** 바꿈. TIM2의 k는 현재 `K["TIM2"]=8`(L111) 그대로 → TIM_ColdPlate가 `im_TIM2`(k8)로 생성됨. k=5.2 등 다른 값을 쓰려면 materials.csv/K를 별도 지정(선택 안 함). 원본 `b200_2die_8hbm.py`는 미변경.
