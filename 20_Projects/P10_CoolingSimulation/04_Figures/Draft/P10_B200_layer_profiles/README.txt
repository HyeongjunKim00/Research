B200 layer temperature profiles (VLSI die-index style) vs lid thickness
======================================================================
Author: Hyeongjun Kim   Date: 2026-11-17

Per 김성주 prof: instead of a dT stacked bar (can be misread as "heat consumed
per layer"), show the ACTUAL temperature at each layer from the interposer up,
die-index on x, lid thickness as the legend. Heat is NOT consumed in a layer --
it conducts through; each layer just sits at some temperature.

B200 (2 GPU dies + 8 HBM), HTC 15000, lid 60.3x64.95, TIM k=8, ~972 W, coolant 20 C.
Values = object Tmax per layer (from object_temperatures.csv of each run).

FILES TO PLOT IN ORIGIN
  gpu_column_profile.csv : x = node (interposer -> GPU die -> TIM1 -> HeatSpreader
      -> TIM2); columns T_0.25mm_C ... T_8mm_C, T_lidless_C. One line per lid
      thickness (+ lidless). (lidless has no HeatSpreader/TIM2 -> blank there.)
  hbm_stack_profile.csv  : x = die index (base_die, DRAM1..DRAM8, max over the 8
      stacks); same temperature columns. Classic VLSI HBM die-index plot.

HOW TO PLOT
  x-axis = node_index (or layer/die name); y = each T_*mm_C column as a line;
  legend = lid thickness. Add T_lidless_C as a dashed reference line.

READING IT
  * HBM: base die (bottom, on the interposer) is HOTTEST, cooling monotonically
    up to DRAM8 (top, nearest the cold plate). A THICKER lid raises the whole HBM
    stack (8 mm highest); lidless is coolest -> HBM prefers no lid.
  * GPU column: a thicker lid LOWERS the whole GPU column (spreading). The big
    drop is across TIM1 and then the lid/convection region.
  * "How much the lid itself drops" = HeatSpreader node minus its neighbours;
    plot just that region separately if a zoom is wanted.

FILES: b200_layer_profiles.png/.svg, gpu_column_profile.csv, hbm_stack_profile.csv,
plot_b200_layer_profiles.py.
