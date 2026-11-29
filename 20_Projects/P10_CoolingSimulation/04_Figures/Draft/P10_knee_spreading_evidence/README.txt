Knee in GPU-peak(p): evidence for the spreading mechanism
=========================================================
Author: Hyeongjun Kim   Date: 2026-11-12

QUESTION
--------
GPU peak vs lid scale p drops STEEPLY from p=0 then flattens (4 mm: marginal
per 0.2 step = -3.46, -1.66, -0.83, -0.43, -0.24 C). We hypothesized the knee is
a copper LATERAL vs VERTICAL resistance crossing but had no data basis. This
bundle tests it.

SOURCE
------
Phase 3d, full-cover 54(1+p)x24(1+p), adiabatic bottom, BG39, 574 W. Per-object
Tmax/Tmin on the hot column from object_temperatures.csv (retrieved 2026-11-12):
  1 mm Run_072..077 ; 2 mm Run_078..083 ; 4 mm Run_084..089.

FINDINGS
--------
(a) The knee is real and its position MOVES with thickness: thin lids flatten
    almost immediately (1 mm nearly flat after p=0.2), thick lids keep gaining
    longer (4 mm still dropping to p~0.6).

(b) A literal lateral=vertical CROSSING does NOT happen. For the 4 mm lid the
    in-plane lateral gradient (LidMax-LidMin = 17.3 -> 24.5 C) is ALWAYS far
    larger than the through-thickness vertical drop (LidMax-TIM2Max = 7.1 ->
    6.1 C); the two curves never meet. So the knee is not a crossing of those
    two resistances.

(c) The knee IS the saturation of EFFECTIVE SPREADING AREA. The lid corner
    temperature (LidMin) cools toward ambient (20 C) as p grows; once the corner
    reaches ambient the extra footprint is "dead" copper at ambient that carries
    no heat, so the benefit flattens. The p* where the corner hits ~ambient
    (within 1 C) tracks the knee and grows with thickness:
        p* = 0.31 (1 mm),  0.43 (2 mm),  0.63 (4 mm)
    A thicker lid pushes heat farther before the corner dies -> it benefits from
    area out to a larger p. This scaling is consistent with a copper spreading
    (fin) length L ~ sqrt(k*t/h): thicker -> longer reach -> later saturation.
    That IS the lateral/vertical coupling the hypothesis was reaching for, but it
    shows up as an area-saturation point, not as a crossing of two dT curves.

BOTTOM LINE (defensible claim)
------------------------------
The GPU-peak knee = the lid scale at which the copper can no longer spread heat
out to the newly added footprint (corner -> ambient). It is set by the copper
lateral reach, which grows ~sqrt(thickness); it is NOT a lateral=vertical
resistance equality. Use panel (c) p* as the quantitative, simulation-based
basis.

CAVEAT: L ~ sqrt(k*t/h) is a fin-theory interpretation [inference]; the plotted
p* values are directly measured. The adiabatic bottom means all heat exits the
top, so this spreading story is clean (no bottom path to confound it).

FILES
-----
  knee_spreading_evidence.png / .svg  (a) GPU-peak knee for 1/2/4 mm,
                                      (b) 4 mm lateral vs vertical (no crossing),
                                      (c) corner-excess -> ambient, p* vs thickness.
  knee_spreading_evidence.csv         thk, p, GPU, LidMax/Min, TIM2Max, lateral dT,
                                      vertical dT, corner excess.
  plot_knee_spreading_evidence.py     self-contained; Origin-replottable.
