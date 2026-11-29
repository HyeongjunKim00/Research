How the lid's role changes with footprint area, per thickness
=============================================================
Author: Hyeongjun Kim   Date: 2026-11-12

IDEA
----
A thin lid is almost a pure VERTICAL heat path: it has negligible drop of its
own, and widening it barely helps because it cannot carry heat sideways. A thick
lid is a lateral SPREADER: it has a vertical drop of its own, but widening the
footprint lets it push heat out over more cold-plate area, so the TIM2+convection
drop collapses. These plots show that transition directly, per thickness.

SOURCE
------
Phase 3d, full-cover 54(1+p)x24(1+p), adiabatic bottom, grease TIM2, BG39, 574 W.
Per-object Tmax/Tmin on the hot column from object_temperatures.csv (2026-11-12):
  0.25 Run_060-065 / 0.5 Run_066-071 / 1 Run_072-077 / 2 Run_078-083 / 4 Run_084-089.

TOP ROW - stacked vertical temperature budget vs scale p (one panel per thickness)
Each panel stacks the temperature drops along the vertical heat path; the stack
total = GPU_peak - 20 C = theta_JA x 574 W. The three bands (legend):
  * above-lid (die+TIM1)  [grey]  = GPU_peak - LidMax. Heat getting from the die
    down to the lid: die/carrier (~7 C) + TIM1 (~20 C). Nearly CONSTANT with both
    thickness and p - it is the fixed overhead (TIM1 is the biggest single drop).
  * lid vertical (Lid-TIM2) [red] = LidMax - TIM2Max. The drop for heat to pass
    straight UP through the copper lid. ~0.5 C at 0.25 mm (the lid is "just a
    path") growing to ~7 C at 4 mm (R = t/kA). Almost flat in p.
  * TIM2+convection (TIM2-20) [blue] = TIM2Max - 20. Spreading + heat removal at
    the cold plate. This is the band that SHRINKS as p grows, and it shrinks far
    more for thick lids (0.25 mm: 32.2->31.8, almost no gain; 4 mm: 23.6->18.6,
    big gain) - because only a thick lid actually delivers heat to the added area.
  black outline = the stack total (GPU_peak - 20).

Read it as: going left (thin) to right (thick) the red band grows (thickness
penalty); within each panel, going p=0 -> 1 the blue band shrinks (area gain).
Thin panels are nearly flat across p (area does nothing); thick panels drop
clearly (area pays off). That is the "vertical path vs lateral spreader" story.

BOTTOM ROW - lid in-plane lateral drop (LidMax - LidMin) vs p, all thicknesses
The sideways temperature drop inside the lid: hot center vs cold edge. It GROWS
with p (as the footprint widens, the far edge sits colder) and then saturates
once the edge reaches ambient. Legend = lid thickness. Note the thin lid has the
LARGEST lateral drop (poor sideways conduction -> edge goes cold and "dead"),
the thick lid the smallest (it equalizes the lid better). So a large lateral drop
is the signature of a lid that CANNOT use its area; a thick lid keeps this drop
lower and thus benefits from area (consistent with the knee / p* evidence in
P10_knee_spreading_evidence/).

CAVEAT: top-row bands are drops along the hot vertical column; the bottom-row
lateral drop is an in-plane quantity, NOT part of the vertical stack sum.

LIDLESS REFERENCE (thk_mm=0 rows in the CSV; Run_036_Lidless_BG39v2)
With no lid, TIM1 itself is the top spreader (HTC applied on the TIM1 top face,
no Lid, no TIM2). So the lidless row is NOT lumped into convection any more: its
own TIM1 vertical drop is measured FROM THE FIELD and placed in the lid_vertical
slot, keeping the columns parallel to the lid cases. Updated 2026-11-13:
  * post_tim1_lidless.py exported T on the TIM1 bottom (z=1.246) and top (z=1.444)
    planes, 0.1 mm grid, on the already-solved run (post only, no re-solve).
  * hotspot x=32.5 y=28.1 mm: bottom 67.96 C, top 49.70 C
      -> TIM1 vertical drop = 18.26 C [A: field]  (1D estimate was 18.4 C; agree)
  Lidless column mapping (stack sums to GPU-20 = 54.83 C), constant across p
  (convection acts on the fixed 54x24 TIM1 footprint, so it is area-independent):
      above_lid_dT    = GPU - TIM1_bottom = 74.83 - 67.96 = 6.87  (die+carrier)
      lid_vertical_dT = TIM1_bottom - TIM1_top = 67.96 - 49.70 = 18.26 (TIM1 cond.)
      TIM2+conv_dT    = TIM1_top - 20 = 49.70 - 20 = 29.70  (top -> conv -> ambient)
      lateral_inplane_dT = object TIM1max - TIM1min = 68.06 - 22.07 = 45.99
  Note: field TIM1_bottom max (67.96) is 0.10 C below the object-cell TIM1max
  (68.06) because the field is sampled at an interior grid plane, not the cell max;
  lateral still uses the object min/max for consistency with the lid cases.

FILES: budget_vs_area_by_thickness.png/.svg, .csv (per thickness & p: the three
vertical bands + lateral drop; lidless at thk_mm=0), plot_budget_vs_area_by_thickness.py.
