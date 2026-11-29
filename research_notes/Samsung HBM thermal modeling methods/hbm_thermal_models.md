# Samsung HBM thermal modeling papers: methods and transferability

## iTherm 2022: stack model, measurement basis, and validation

### Takeaway
The most useful contribution for the lab’s layer-property work is a measured, layer-resolved effective-property approach: model the HBM stack using effective thermal properties informed by a detailed “cookie” model of BEOL and joints, then validate the integrated SiP prediction against test results. Publicly accessible evidence supports the high-level workflow and a reported 97% prediction accuracy, but does not disclose enough primary-paper detail to reproduce its extraction or validation protocol.

### Cited Findings
- IEEE Xplore’s official record gives the title, authors (Taehwan Kim, Jonggyu Lee, Jaechoon Kim, Eung-Chang Lee, Heejung Hwang, Youngdeuk Kim, and Dong-Kyung-Soo Oh), 2022 iTherm venue, DOI 10.1109/iTherm54085.2022.9899586, and pages 1–5. The official abstract says the work develops an HBM thermal model “based on the measurement results,” experimentally demonstrates an SiP containing two ASICs and eight HBMs, proposes a standard methodology to evaluate HBM stack thermal resistance, and reports 97% accuracy for SiP-level temperature prediction. [IEEE Xplore: abstract/metadata only](https://ieeexplore.ieee.org/document/9899586/)
- The 2023 IEEE Heterogeneous Integration Roadmap (HIR), in its HBM thermal-modeling section citing this paper as ref. 23, describes a simplified extraction flow: build a “cookie model” containing BEOL and joint details, extract effective thermal conductivity for each HBM layer while considering 3D heat flow, and use those effective values in the integrated HBM model. It says the method was validated with testing results and showed accuracy around 97% compared with the detailed model. This is an official roadmap summary, not the conference paper itself. [IEEE HIR 2023, ch. 20, §2.10, pp. 15–16](https://eps.ieee.org/images/files/HIR_2023/ch20_thermalfinal.pdf)
- The abstract’s wording is “97% accuracy temperature prediction in the SiP level simulation”; HIR’s wording is “around 97% compared to the detailed model” and separately says validated with testing results. Those formulations are not fully equivalent. Without the full paper, the error metric, reference temperatures, sample count, operating conditions, and whether 97% is test-to-model error or model-to-detailed-model agreement cannot be resolved. [IEEE Xplore](https://ieeexplore.ieee.org/document/9899586/); [IEEE HIR 2023](https://eps.ieee.org/images/files/HIR_2023/ch20_thermalfinal.pdf)
- The accessible sources establish measurement-informed HBM stack-resistance modeling and SiP-level testing, but do not expose sensor type/location, power levels, boundary conditions, die count/stack height, calibration split, uncertainty, or the precise stack-resistance calculation. No specific extraction equation or numerical layer k values are available in the abstract/roadmap text. [IEEE Xplore](https://ieeexplore.ieee.org/document/9899586/); [IEEE HIR 2023](https://eps.ieee.org/images/files/HIR_2023/ch20_thermalfinal.pdf)

### Inferences
- This is a close methodological precedent for the lab’s stated goal: characterize detailed layer/joint structures separately, homogenize them into effective layer properties, and verify a package-scale model against independent measurements. It supports asking whether the IEDM table’s BEOL/joint entries are measured effective inputs or assumptions; it does not itself verify the IEDM values.
- A scalar k extracted from one package test could be condition- and geometry-specific. The lab should document what microstructure, interfaces, orientation, temperature, and boundary conditions were included in each effective layer, and validate the extracted representation on a separate stack/package condition. The cited sources do not establish that the Samsung paper used this exact separation or holdout strategy.
- The 97% claim should not be reused as a transferable benchmark until its metric and denominator are known. “97% accuracy” is not necessarily a 3% maximum or mean temperature error.

### Gaps
- **Full text status: not located/accessibly verified.** IEEE metadata and abstract are accessible; ResearchGate reports no full text. Search results did not reveal an author-hosted or institutional paper PDF. Do not attribute details beyond the abstract and HIR summary to the conference paper.
- Need full-paper evidence for the cookie geometry, equation/fit used to infer each k, number and direction of extracted properties, treatment of interface resistance, measured junction/surface temperatures, power and cooling boundary conditions, and definition of 97% accuracy.
- Need distinguish the HIR statement “testing results” from “compared to detailed model” by inspecting the underlying article; both may describe distinct validation comparisons.

## ECTC 2023: joint resistance, bonding comparison, and operating analysis

### Takeaway
The accessible abstract gives a concrete joint-level result: thermocompression (TC) bonding yielded 35% lower joint thermal resistance than mass-reflow (MR) bonding, attributed to reduced joint thickness. It also states that near-zero joint resistance under hybrid copper bonding (HCB) does not eliminate the high-stack/high-power thermal challenge, but lacks the test geometry, absolute resistance, and operating conditions needed for quantitative transfer to the lab’s GPU–HBM package.

### Cited Findings
- IEEE Xplore’s official abstract identifies the expected scaling motivation as >30 W HBM power and 12-or-more-high stacks. It says TC-bonded joints had 35% less thermal resistance than MR-bonded joints, attributing the improvement to joint-thickness reduction enabled by TC. The abstract does not provide absolute resistance, thicknesses, pitch, pressure, or measurement method. [IEEE Xplore: abstract/metadata only](https://ieeexplore.ieee.org/abstract/document/10195397/)
- The same abstract says the authors also analyzed operation below the refresh-limit temperature under high stack/high power conditions, with possible solutions including power reduction, on-chip optimization, and temperature-sensor location. It does not state the modeled stack height, input power, boundary conditions, sensor placement, limit value, or resulting temperature/power numbers. [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/10195397/)
- The abstract describes HCB joint thermal resistance as “almost zero” but says a thermal challenge remains at high stack and power. This is a qualitative description, not a measured zero or a universal HCB joint property. [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/10195397/)
- The official conference program places the presentation in ECTC 2023 Session 19, “Advances in 3D Integration and Hybrid Bonding”; IEEE metadata lists pages 767–771 and DOI 10.1109/ECTC51909.2023.00133. [ECTC program PDF](https://ectc.net/program/73-ECTCFinal-Web.pdf); [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/10195397/)

### Inferences
- This paper is directly relevant to the lab’s interface-model category: it treats the inter-die joint as a distinct thermal resistance and indicates that bond process changes joint thickness and thermal resistance. It is not evidence that a single bulk conductivity for the joint captures all real package interfaces; no accessible source says whether voids, area fraction, underfill/NCF/MUF, or contact resistance are included.
- The reported 35% is a relative comparison between the paper’s TC and MR cases. It cannot be applied as a blanket 35% reduction to the lab’s IEDM 2 µm hybrid-bond layer or to a 40 µm microbump layer: the joint types and reference structures differ, and absolute R, geometry, and boundary conditions are unavailable.
- The authors’ stated HCB result is a useful systems-level warning: removing most joint resistance may not remove the dominant stack resistance or package-level power/ambient/crosstalk constraints. It motivates a resistance budget, not a conclusion that joint characterization is unimportant.

### Gaps
- **Full text status: not located/accessibly verified.** IEEE abstract and official metadata are accessible. ResearchGate lists “No full-text available”; no author-hosted full-paper PDF was found in the searches performed.
- Missing experimental details: how joint resistance was measured or derived; sample design and count; bond thickness and pitch; MR/TC process conditions; use of thermal test vehicle versus product; uncertainty and statistical spread; and what layers were included in “joint” resistance.
- Missing model details: stack architecture and height, power map/total power, cooling boundary, ambient, refresh-limit definition, and quantitative results for power reduction, on-chip optimization, or sensor placement.

## Relevance to IEDM GPU–HBM verification and recommended use

### Takeaway
Use iTherm 2022 as a precedent for measured, 3D-informed layer homogenization plus package-level validation, and ECTC 2023 as evidence that bonding process and joint thickness can materially alter a joint-resistance term. Neither accessible record supplies enough detail to transplant Samsung’s numerical properties or validate the lab’s IEDM layer table.

### Cited Findings
- The lab’s current project context says the IEDM 2025 model uses a homogenized layer stack and that its shared Run_008 variant differs from the figure’s hybrid-bond/microbump assumptions. Those are internal project records, not claims from the Samsung papers. [P10 project handoff](../../00_Rules/AI_HANDOFF.md); [P10 Research Log](../../20_Projects/P10_CoolingSimulation/Research_Log.md)
- iTherm/HIR provide an applicable workflow concept—detailed BEOL/joint “cookie” model → layer-specific effective k → integrated package model → test comparison—but the available sources do not disclose enough to adopt the extraction recipe or numerical values. [IEEE Xplore](https://ieeexplore.ieee.org/document/9899586/); [IEEE HIR 2023](https://eps.ieee.org/images/files/HIR_2023/ch20_thermalfinal.pdf)
- ECTC’s 35% result is process-specific (TC versus MR joint) and its “almost zero” HCB phrasing is qualitative; neither value should be mapped directly onto the IEDM 2 µm hybrid-bond layer or the lab’s modified microbump geometry. [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/10195397/)

### Inferences
- **Best transfer:** define explicit constitutive models for (a) homogenized BEOL/joint layers and (b) discrete joint areal resistance, with orientation and boundary definition recorded; extract from representative coupon/TTV structures; then test package-level predictions on a holdout case. Keep the full-stack thermal resistance distinct from a single inter-die joint resistance.
- For the GPU–HBM study, first freeze the exact IEDM geometry and model inputs. Then identify which layers are already effective properties versus explicit material layers, and avoid counting the same Cu/joint pathways twice. Only after that should a Samsung-like homogenization or process comparison be introduced as a separate model variant.
- A robust validation matrix for the lab should report measured outputs and conditions (temperature-sensor location, power distribution, cooling boundary/flow and ambient, stack/bond type), uncertainty, and both absolute temperature error and resistance-extraction error. This is a research recommendation inferred from the project goal and the methodological gaps above, not a protocol stated by either paper.

### Gaps
- Both target conference papers remain **abstract/official-summary evidence only** for this review; no accessible complete primary PDF was verified. Therefore all unreported methods, assumptions, measured quantities, exact test conditions, and error definitions remain unknown.
- Author affiliation and exact identity mapping of “Jae Choon Kim” to “Jaechoon Kim” are bibliographically indicated by records but not independently resolved here; this review uses the paper records’ author spellings.

## Sources and access record

- Kim et al., “Thermal Modeling and Analysis of High Bandwidth Memory in 2.5D Si-interposer Systems,” iTherm 2022, DOI [10.1109/iTherm54085.2022.9899586](https://doi.org/10.1109/iTherm54085.2022.9899586). IEEE Xplore record/abstract accessed 2026-11-15; full paper PDF not located. ResearchGate record also says no full text: [ResearchGate](https://www.researchgate.net/publication/364078038_Thermal_Modeling_and_Analysis_of_High_Bandwidth_Memory_in_25D_Si-interposer_Systems).
- Kim et al., “Thermal Improvement of HBM with Joint Thermal Resistance Reduction for Scaling 12 Stacks and Beyond,” ECTC 2023, pp. 767–771, DOI [10.1109/ECTC51909.2023.00133](https://doi.org/10.1109/ECTC51909.2023.00133). IEEE Xplore record/abstract accessed 2026-11-15; full paper PDF not located. [IEEE Xplore record](https://ieeexplore.ieee.org/abstract/document/10195397/).
- IEEE Electronic Packaging Society, *Heterogeneous Integration Roadmap 2023*, Chapter 20, “Thermal,” §2.10, particularly pp. 15–16. Official roadmap chapter accessed 2026-11-15; it cites the iTherm paper and adds a concise account of effective-k extraction and validation. [PDF](https://eps.ieee.org/images/files/HIR_2023/ch20_thermalfinal.pdf).
- IEEE/ECTC 2023 official program. Used only to verify presentation session and program listing. [Program PDF](https://ectc.net/program/73-ECTCFinal-Web.pdf).
