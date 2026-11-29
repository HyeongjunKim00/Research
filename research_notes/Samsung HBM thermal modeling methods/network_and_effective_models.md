# Jaechoon Kim의 유효 열물성·열망 모델링 논문 검토

조사일: 2026-11-15. 범위는 사용자가 지정한 2025년 substrate ETNM 논문, 2025 ECTC 3D network 논문, 2026년 cold-plate 논문명, 그리고 두 핵심 논문의 계보/미해결 방법을 보완하는 선행 논문이다. `full text`/`abstract only`는 실제 열람 범위 기준이다. 출처 유형도 함께 표시한다.

## 1. 실제 방법과 열물리 제약: 물성을 만드는 모델인가, 해석을 빠르게 하는 모델인가?

### Takeaway

2025 IEEE Access 연구는 Cu/FR4 패턴의 단층(2D) 이방성 유효열전도도(ETC)를 이미지 기반 enhanced thermal network model(ETNM)과 CNN으로 빠르게 산출한다. 열저항망은 여러 방향의 열경로와 패턴 연결성을 반영하지만, 재료 물성을 실험으로 식별하거나 다층 package의 BEOL/TIM constitutive law를 만드는 방법은 아니다. 같은 연구진의 2025 ECTC는 이를 3D package pattern 및 through-plane ETC까지 확장했다고 초록에서 설명하지만, 공개 원문을 확보하지 못해 구현의 정확한 범위는 확정할 수 없다.

### Cited Findings

- **2025 IEEE Access, Park et al.**, “Image-Based Accelerated Prediction of Thermal Properties of Package Substrates Using Combined Deep-Learning and an Enhanced Thermal Network Model,” DOI [10.1109/ACCESS.2025.3580727](https://doi.org/10.1109/ACCESS.2025.3580727). **원문 확인: 저자 공개 manuscript 전문(ResearchGate), 서지/초록은 SKKU 공식 연구기록.** 여섯 장의 상용 substrate layer 이미지(Cu/FR4)를 180개의 512×512 layer pieces로 나누고, 기본 8×8 pixel unit-cell별로 12개의 직교·대각 열경로 및 인접 cell 연결저항을 갖는 ETNM을 구축한다. MATLAB FDM으로 unit-cell ETC를 산출하고 이미지 CNN이 ETC를 예측한다. 논문은 층간 via 연결을 제외하고 각 얇은 layer의 2D in-plane 패턴에 초점을 둔다. [저자 공개 전문](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model); [SKKU 서지·초록](https://pure.skku.edu/en/publications/image-based-accelerated-prediction-of-thermal-properties-of-packa/)
- 이 모델의 물리는 steady-state Fourier conduction 기반이다. 상세 Flotherm 기준모델에서 Cu k=385 W/m·K, FR4 k=0.2 W/m·K를 두고, 양 끝 397 K/297 K, 나머지 변 adiabatic으로 x/y 방향 해석 후 평균 열유속과 온도구배로 ETC를 계산한다. 재료 자체는 고정 입력이고, CNN이 추론하는 것은 패턴에 따른 ETC다. [저자 공개 전문, FEM 및 ETNM 방법](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model)
- 단층 실험 검증은 70×70 mm PCB layer-piece 시편, 양면 Peltier 기반 열원/싱크, PI film 부착 후 보정한 IR 온도측정이다. 모델의 별도 3D 실험조건 모사는 자연대류 h=10 W/m²K, ambient 17°C 등을 포함하고, 실험 프로파일의 평균 절대오차는 3D FEM에서 선정된 네 조각 기준 4.86–5.50 K, 2D FEM은 5.83–8.93 K였다. 이 실험은 상세 FEM/단층 열전도 근사의 타당성을 확인하며, 임의의 package, BEOL 또는 TIM의 독립 물성 검증과는 다르다. [저자 공개 전문, 실험 검증](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model)
- 2025 논문은 180 layer pieces의 ETC를 상세 FEM과 비교해 x/y RMSE 2.826/3.848 W/m·K, R² 약 1을 보고하고, layer temperature field RMSE를 약 5 K 미만으로 제시한다. 계산시간 절감은 비교 정의에 따라 ETNM+CNN 대 상세 모델의 96% 초과, 초록의 prediction-time 90% 초과, 본문 일부의 최대 98%로 표현된다. 이를 실험 대비 오차로 읽으면 안 된다. [저자 공개 전문](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model); [SKKU 초록](https://pure.skku.edu/en/publications/image-based-accelerated-prediction-of-thermal-properties-of-packa/)
- **2025 ECTC, Park et al.**, “An Effective 3D Thermal Network Integrated with Deep Learning for Improved Prediction of the 3D Thermal Properties of Complex Packaging Patterns,” DOI [10.1109/ECTC51687.2025.00271](https://doi.org/10.1109/ECTC51687.2025.00271), pp. 1589–1594. **초록만 확인(공식 SKKU 연구실적 기록 및 ECTC 프로그램에서 제목/저자 교차확인; IEEE 원문 미확보).** 초록은 ETC 기반 compact network가 직교 ETC에 대각 ETC를 추가하고, material-distribution image + 2D CNN 및 3D CNN으로 unit-cell의 in-plane/through-plane ETC를 추정한다고 설명한다. 상세 원모델 대비 ETC 오차 1% 이내, 온도 분포의 높은 정확도, 생성부터 후처리까지 총시간 약 90% 감소, Peltier device 실험 검증을 주장한다. [SKKU 공식 기록·초록](https://pure.skku.edu/en/publications/an-effective-3d-thermal-network-integrated-with-deep-learning-for/); [ECTC 공식 프로그램/수상 소개](https://ectc.net/75th-ectc-highlights/)
- **2026 “Addressing Thermal Crosstalk in AI Chips and Heterogeneous Packages with Topology-Optimized Cold Plates”**는 이 정확한 제목과 Jae Choon Kim 저자 조합을 검색한 공개 primary bibliographic record/DOI/초록에서 확인하지 못했다. 따라서 사용자 제공 제목을 독립 검증된 논문 서지로 취급하지 않으며 방법·물리·검증을 추정하지 않는다. 논문/초록 원문을 확보하기 전에는 이 문헌을 근거로 인용할 수 없다.

### Inferences

- ETNM은 단순히 전체 layer를 하나의 scalar k로 놓는 법보다 패턴 연결과 국소 방향성을 보존하는 reduced-order/effective-property model이다. 그러나 절점망의 열저항과 재료 k는 모델 입력·캘리브레이션의 일부이며, 그 자체가 물성 측정법은 아니다.
- 사용자의 BEOL 목표에는 *방법적 영감*이 있다: 실제 배선 이미지/기하를 RVE/단위셀로 나누고 방향별 effective tensor 및 축약망을 계산할 수 있다. 다만 현재 ETNM은 FR4 PCB의 마이크로/밀리미터 패턴 축약이므로 나노스케일 BEOL에서 필요한 Cu/low-k 계면 TBR, grain/size 효과, 온도의존성을 제공한다고 볼 근거가 없다.
- 현재 모델/검증에서 다루지 않은 TIM joint impedance(두께·압력·표면·온도 의존), 개별 계면 접촉저항, 적층 간 실제 접속의 보정 모델은 별도 실험/모델이 필요하다. 따라서 기존 k를 ETNM으로 재표현해도 독립 검증은 되지 않는다.

### Gaps

- 2025 ECTC 전문이 없어 구체 3D network topology, 학습 표본 수와 분할, experimental test vehicle/측정 오차, 1%와 90%의 정확한 denominator, physics constraints의 수식 구현은 확인 불가.
- 2026 cold-plate 제목의 원문, DOI, 저자 전체, 게재상태 확인 불가.

## 2. 데이터 출처, train/test 분리, 검증 및 불확실성·일반화

### Takeaway

2025 Access 모델은 Samsung 제공 상용 기판 이미지에 기반한 산업 데이터이며 실험과 상세 FEM 비교를 포함한다. 그러나 본문에서 명확한 보류형 독립 package-level test split이나 uncertainty calibration은 확인되지 않는다. 보고된 높은 R²는 주로 같은 데이터/기하 계열의 기준해석 대비 정확도이며, 새 공정·재료·BEOL/TIM에 대한 일반화 증거로 해석할 수 없다.

### Cited Findings

- 데이터 provenance: 저자 공개 원문은 PCB layer images가 Samsung Electronics에서 제공됐다고 밝힌다. Cu/FR4 물성 및 상용화 package substrate layer pattern이 사용됐으며 6 layer × 3,072×2,560 pixel, 180개의 512×512 layer-piece dataset으로 처리된다. [저자 공개 전문](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model)
- 본문 서술상 상세 FEM/실험 검증을 거친 layer-piece 및 ETC 데이터가 ETNM/CNN 평가에 쓰인다. 전문에서 unit-cell 생성·학습 파이프라인은 기술하지만, 별도 제조 lot/package를 통째로 holdout한 시험, 중복 유사 패턴을 그룹 단위로 막은 split, 외부기관 데이터는 확인되지 않았다. 따라서 train/test 누수 여부를 확정적으로 판정할 정보가 부족하다. [저자 공개 전문](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model)
- 2022 antecedent 논문은 split이 구체적이다: 네 장 중 한 layer를 test layer로 두고 나머지를 train layer로 삼았으며, 16,382개 unit cells 중 6,054개(약 27%)가 test dataset이고 test-layer images는 training에 쓰지 않았다고 명시한다. 다만 이는 같은 기판 설계군 내 한 layer holdout이지 외부 substrate family/process holdout은 아니다. [전문 PDF](https://www.researchgate.net/publication/360577501_Application_of_Convolutional-Neural-Network-to-Predict-Anisotropic-Effective-Thermal-Conductivity-of-Semiconductor-Package/fulltext/636b151b54eb5f547cb76d0c/Application-of-Convolutional-Neural-Network-to-Predict-Anisotropic-Effective-Thermal-Conductivity-of-Semiconductor-Package.pdf); [DOI](https://doi.org/10.1109/ACCESS.2022.3174882)
- 2022 논문도 label은 FE-derived unit-cell ETC다. copper 385 W/m·K, dielectric 0.2 W/m·K 고정; 별도 물성 측정이 아니라 FEM label을 CNN으로 근사한다. x/y는 pattern-aware CNN, z는 volume-fraction ETC 식으로 처리한다고 설명한다. test R²=0.9998이나 이는 FEM label 재현 성능이다. [전문 PDF](https://www.researchgate.net/publication/360577501_Application-of-Convolutional-Neural-Network-to-Predict-Anisotropic-Effective-Thermal-Conductivity-of-Semiconductor-Package/fulltext/636b151b54eb5f547cb76d0c/Application-of-Convolutional-Neural-Network-to-Predict-Anisotropic-Effective-Thermal-Conductivity-of-Semiconductor-Package.pdf)
- 논문에서 신뢰구간, Bayesian/ensemble uncertainty, aleatoric/epistemic 분해, calibration curve, out-of-distribution 탐지 또는 외부 domain adaptation 검증은 확인되지 않았다. unit-cell 크기를 8×8에서 16/32/64 pixel로 바꾸어 resolution/cost 민감도를 비교했지만, 이것은 예측 불확실도 추정과 다르다. [2025 저자 공개 전문](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model)
- 실험 데이터는 four selected substrate pieces의 온도 프로파일을 IR로 측정한 것이고, 모델 전체의 모든 unseen design에 대한 독립 experimental holdout 검증은 아니다. 본문은 각 실험 프로파일과 FEM 비교 오차를 제시한다. [저자 공개 전문, 실험절](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning-and-an_enhanced_thermal_network_model)

### Inferences

- 일반화 주장은 제한적으로 읽어야 한다. “새로운 substrate patterns를 빠르게 평가”는 학습 분포와 재료/제조 공정 내 interpolation일 수 있으며, 새 BEOL node, Cu/low-k 조합, via topology, TSV, TIM joint 또는 온도/압력 변화에 대한 extrapolation을 입증하지 않는다.
- lab-owned layer model에 활용하려면 세 수준의 독립성을 각각 확보할 필요가 있다: (1) 다른 layout/실험 coupon을 그룹 holdout한 network/CNN 평가, (2) k_eff tensor 또는 interface impedance의 별도 직접 측정, (3) package/TTV 조건 blind holdout. 한 결과의 R²/낮은 오차가 다른 두 검증을 대체하지 않는다.

### Gaps

- 2025 저자본문의 구체 CNN training/test index 및 split 표시는 공개 텍스트에서 재현 가능하게 추출되지 않았다. 데이터 비공개성이 있어 외부 연구자가 누수 여부를 감사하기 어렵다.
- 원 논문 부록/코드/원시 이미지·측정값은 확보하지 못해 uncertainty 및 generalized test에 대한 더 세밀한 감사는 불가능.
- 2025 ECTC의 split/실험 설계 및 2026 제목의 데이터 provenance·test separation은 원문 확인 전까지 미상.

## 3. BEOL/TIM/layer 연구와의 관련성 및 추가 문헌 선별

### Takeaway

가장 유용한 공헌은 물성의 독립 측정이 아니라, 패턴이 복잡한 층의 이방성 effective-property map을 열저항 네트워크와 CNN으로 빠르게 만드는 절차다. BEOL에는 스케일과 계면물리가 달라 직접 이전할 수 없지만 다중스케일 RVE homogenization 가속화의 출발 아이디어가 된다. TIM에는 직접성이 낮으며, 실험적으로 식별된 joint impedance 모델을 별도 개발해야 한다.

### Cited Findings

- **2022 IEEE Access, Kim et al.**, “Application of Convolutional Neural Network to Predict Anisotropic Effective Thermal Conductivity of Semiconductor Package,” DOI [10.1109/ACCESS.2022.3174882](https://doi.org/10.1109/ACCESS.2022.3174882). **전문 확인.** 이 선행연구가 x/y pattern-image CNN, unit-cell ETC map, z 방향 volume-fraction 모델, 독립 test layer를 명시한다. 2025 ETNM의 전신 방법이므로 train/test 구분 및 scalar effective k 대비 방향성/패턴연결성 추가가 어떻게 발전했는지 판단에 유의미하다. 다만 여기서도 학습 label은 FE simulation이며, 재료 물성을 직접 측정하는 모델은 아니다. [전문 PDF](https://www.researchgate.net/publication/360577501_Application-of-Convolutional-Neural-Network-to-Predict-Anisotropic-Effective-Thermal-Conductivity-of-Semiconductor-Package/fulltext/636b151b54eb5f547cb76d0c/Application-of-Convolutional-Neural-Network-to-Predict-Anisotropic-Effective-Thermal-Conductivity-of-Semiconductor-Package.pdf)
- **2024, Park et al.**, “Numerical analysis of thermal and mechanical characteristics with property maps in complex semiconductor package designs,” DOI/공식 원문 식별은 이 조사에서 확보하지 못해 본문 분석에서 제외. 저자 공개 profile에 초록 수준 기록은 있으나 2022/2025 ETC 방법과 겹치는 요약에 그쳐, 추가 방법을 확정할 primary source로 사용하지 않았다. [저자 연구목록의 초록 인덱스](https://www.researchgate.net/publication/392810318_Image-based_accelerated_prediction_of_thermal_properties_of_package_substrates_using_combined_deep-learning_and_an_enhanced_thermal_network_model)
- 결과물 적용 권고(추론): 실제 BEOL stack의 line/via/low-k RVE를 x/y/z 방향으로 해석해 tensor k_eff를 얻고, 나노스케일 계면 열저항/size effect가 중요한지 민감도 검토 후 필요하면 BTE/경계저항 모델을 포함한다. RVE의 k_eff가 기존 layer scalar를 대체하는지 정의해 double counting을 막고, coupon/TTV blind holdout으로 검증한다. ETNM의 이미지 CNN은 RVE simulation 결과의 surrogate로 활용 가능하나, train/test를 배선 geometry/process node 단위로 분리하고 extrapolation uncertainty를 보고해야 한다.
- TIM은 image-to-k 패턴문제가 아니라 접합체 impedance 문제다. BLT/압력/온도/표면 조도와 접촉저항에 의존하는 joint-level 모델을 독립 실험으로 식별해야 한다. 이 논문군은 그 실험 설계를 제공하지 않는다.

### Inferences

- 연구실 목표의 주요 novelty 경로는 ETNM 자체를 재현하는 데 있지 않다. stack-specific property definition/provenance, layer/interface constitutive behavior, measurement-based parameter identification, uncertainty budget, 독립 TTV validation을 묶어야 “effective property prediction accelerator”에서 “physics-grounded material/layer model”로 기여가 이동한다.
- 기존 2025 결과는 패키지 기판 Cu/FR4 층에서 이방성/국소 패턴을 보존하는 모델 축약의 feasibility를 보여준다. BEOL/TIM에서의 물리 타당성·정확도 증거로 인용해서는 안 된다.

### Gaps

- 2026 cold-plate 논문을 포함해 제목만으로 확인한 열관리 문헌은 논문 원문·DOI를 찾지 못해 내용 제외. 정확한 DOI나 PDF가 제공되면 topology optimization의 목적함수/제약, 유동·열 방정식, 고정 열원/실험 독립성, baseline 비교와 package crosstalk 정량 정의를 추가 검토해야 한다.
- 2025 ECTC 원문은 abstract-level source만 확보. 3D stack에서 실제 층간 via/접촉/interface를 어떻게 표현했는지, 결과의 experimental validation이 ETC 자체인지 온도장인지 확인할 필요.

## Source register / 판정 경계

- 2025 Access full text는 IEEE DOI와 일치하는 저자 공개 accepted manuscript 전문(ResearchGate)을 기준으로 판독했고, 정식 출판본의 편집 차이가 있을 수 있다. 전문 자체에 “accepted version, not yet fully edited” 표기가 남아 있다.
- 2025 ECTC는 초록만 확인했다. 공식 SKKU record와 ECTC program/IEEE DOI bibliographic record를 이용했다.
- 2026 cold plate 문헌은 사용자 제공 제목 외 독립 primary bibliographic record를 확인하지 못했다.
- 웹 열람일 2026-11-15.
