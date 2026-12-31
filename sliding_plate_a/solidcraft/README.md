# Native Parametric SolidCraft CAD Project — `sliding_plate_a` (Rev S5)

Complete native parametric **SolidCraft** recreation of the **1977 Piper Turbo Arrow III (`PA-28R-201T` / `TSIO-360`) Rev S5 Flat `1/8"` `6061-T6` Tab-and-Slot `+X` Sliding-Gate Oil Cooler Restrictor**—including all 6 custom machined plates (`M1`–`M6`), 3D-printable static fit-up bushings/washers (`B1+B3` & `B2`), the caliper-verified 3-chamber oil cooler reference, hardware stacks (`B1`–`B19`), live working assembly joints, and a built-in motion study.

![SolidCraft Animated Stroke](renders/solidcraft_stroke_animation.gif)

---

## Files

| File | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc` | **Master Assembly** — links `M1`–`M6` & `TSIO360_Oil_Cooler_Ref`, includes `B1`–`B19` hardware, grounded frame, live `Gate_X_Slide` slider (`0–16.0 mm`), live `Bellcrank_Pivot` revolute (`0–42.65°`), kinematic `motion_link`, and built-in `Restrictor_Stroke` motion study (**0 collisions across all 37 poses**). |
| `parts/M1_Fixed_Base_Plate.sc` | Native parametric `M1` (`221.60 × 106.00 × 3.175 mm`) — 4 air slots, 3 skeletonized Ch3 pockets, 4 mortise slots (`3.35 mm`), `7×` `100°` countersunk `#9` holes, `0.40 mm` bevels, print face set. |
| `parts/M2_Sliding_Gate_Plate.sc` | Native parametric `M2` (`186.60 × 98.00 × 3.175 mm`) — notched Ch3 edge, 4 air slots, 4 horizontal X-guide slots (`9.72 / 10.50 mm`), vertical Scotch-yoke slot, print face set. |
| `parts/M3_Front_Mount_Plate.sc` | Native parametric `M3` (`132.00 × 3.175 × 40.925 mm`) — exact `3.000"` (`76.20 mm`) bolt pitch slots, Div1 notch, `2×` `13.0 × 2.80 mm` top tenons, print face set. |
| `parts/M4_Rear_CoreSupport_Plate.sc` | Native parametric `M4` (`147.00 × 3.175 × 61.685 mm`) — Ch1/Ch2 core header pads resting flush at `Z = -48.76 mm`, Div1 notch, `2×` top tenons, print face set. |
| `parts/M5_Ch3_Cable_Pull_DropTab.sc` | Native parametric `M5` (`3.175 × 24.50 × 42.06 mm`) — `11.0 × 2.80 mm` top tenon, `3×` `#9` holes (swivel + dual springs), print face set. |
| `parts/M6_Bellcrank_90deg.sc` | Native parametric `M6` (`36.00 × 35.70 × 3.175 mm`) — `Ø9.625 mm` PTFE pivot bore, `#9` drive pin hole (`R = 22.0`), `14.6 × 3.35 mm` mortise slot, print face set. |
| `parts/FitUp_B1B3_B2_Hardware.sc` | Native parametric 3D-printable static fit-up combined `B1+B3` guide/pivot (`5×`), combined `B1+B3` Scotch-yoke roller (`1×`), and `B2` top flat washer (`5×`), all with print faces set. |
| `parts/TSIO360_Oil_Cooler_Ref.sc` | Native parametric caliper-verified 3-chamber `TSIO-360` oil cooler & baffle reference (`48.76 mm` Div1, `58.23 mm` Div2, `3.000"` front bolt holes, semi-transparent firewall w/ Ch3 cable exit). |
| `build_solidcraft_project.py` | Reproducible Python generator + automated SolidCraft verification suite (bounding boxes, DOF/conflicts, `0 → 8 → 16 mm` drive check, 37-pose `motion.interference` audit, GPU snapshots & GIF export). |

---

## Using in SolidCraft Desktop
1. **Open Assembly:** Open `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc` directly in SolidCraft Desktop.
2. **Actuate the Mechanism:** Drive **`Bellcrank_Pivot`** (`0°` Full Open → `42.65°` Min Flow) or play the **`Restrictor_Stroke`** motion study—`M6`, `M5`, the Scotch-yoke pin, and `M2` (`Gate_X_Slide`: `0 → 16.0 mm`) move together smoothly with zero collisions.
3. **Export for 3D Printing:** Every machined plate (`M1`–`M6`) and fit-up bushing/washer (`FitUp_B1B3_B2_Hardware.sc`) already has its **`body.print_face`** set, so exporting `.3mf` / `.stl` with `lay_on_print_faces: true` lays every part flat on `Z = 0`.
4. **Rebuild & Re-Verify from CLI:**
   ```bash
   python3 build_solidcraft_project.py
   ```
