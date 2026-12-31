# Native Parametric SolidCraft CAD Project — `sliding_plate_a` (Rev S7)

Complete native parametric **SolidCraft** design for the **1977 Piper Turbo Arrow III (`PA-28R-201T` / `TSIO-360`) Rev S7 MR-1 2-Op Workholding + Compact-Ch3 `+X` Sliding-Gate Oil Cooler Restrictor**:
- **MR-1 2-Op Zero-Tab Workholding (`5×` Slots on `1.000"` Pitch / `2.000"` Hold-Down Grid):**
  - Five vertical airflow slots (`13.50 × 60.00 mm`, `R3.50` corners) spaced on exact **`1.000"` (`25.40 mm`) X-pitch** (exact `1/2` factor of the `2.000"` MR-1 fixture plate grid).
  - **Op 1 (`M1_Op1_HoldDown_1..3` / `M2_Op1_HoldDown_1..3`):** Three `1/4"-20` (`Ø0.266"` / `6.76 mm`) hold-down holes at identical coordinates on **both `M1` and `M2`** (`X = 27.55, 78.35, 129.15 mm @ Y = 52.50 mm` — **exact `2.000"` / `50.80 mm` centers** inside future Slots 1, 3, and 5). Bolt the blank through those 3 holes to machine the full outer perimeter, mortises, and guide holes/slots with **zero tabs**.
  - **Op 2 (`M1_Op2_AirSlots_Cut` / `M2_Op2_AirSlots_Cut`):** Clamp the finished outside edges with toe clamps, remove the 3 interior bolts, and cut the 5 airflow slots cleanly (consuming the temporary hold-down holes). Suppress `*_Op2_AirSlots_Cut` in SolidCraft's timeline anytime to view/export the Op-1 blank!
  - Compact **`+11.50 mm` (`0.453"`) `+X` stroke** leaves a uniform `2.00 mm` bleed slit across all 5 slots + wide-open Chamber 3 (`>= 10%` floor guaranteed) while keeping `M2`'s main body (`150.50 mm`) completely inside Ch1+Ch2 when open!
- **Compact `1.500"` Symmetrical `M4` (`114.50 × 3.17 × 61.69 mm`):** `1.500"` (`38.10 mm`) legs centered in Ch1 (`X = 20.05..58.15`) & Ch2 (`X = 96.45..134.55`) with symmetrically centered tenons, wide `38.30 mm` Div1 bridge arch, and full CNC fillets (`R4.0` inner arch, `R1.60` tenon roots, `R2.0` outer corners, `R0.80` tenon tips) verified at **`0.000 mm³` interference** against `M1` and the oil cooler.
- **Unified Single-Piece Angle Bellcrank (`M5_Bellcrank_Angle`):** Monolithic `90°` bellcrank + drop leg (`38.10 × 33.70 × 30.44 mm`) cut from standard **`1-1/2" × 1-1/2" × 1/8"` angle stock** (`6061-T6` Al angle such as McMaster `8982K22`, or angle iron) — `R_drv = 20.0 mm`, `±16.71°` (`33.42°` total) sweep.
- **Single High-Mounted Fail-Safe Return Spring (`1×` `302 SS`, McMaster `7749N198`):** Raised to **`Z = +0.50 mm`** (coil top `+4.31 mm`, just `5.8 mm` under `M1` via a short `5/16"` spacer; `L = 1.46" → 2.25" < 2.56"` rated).

![SolidCraft Rev S7 Animated Stroke](renders/solidcraft_stroke_animation.gif)

---

## Files

| File | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc` | **Master Rev S7 Assembly** — links `M1`–`M5` & `TSIO360_Oil_Cooler_Ref`, includes hardware + single high spring, grounded frame, live `Gate_X_Slide` slider (`0–11.50 mm`), live `Bellcrank_Pivot` revolute (`0–33.42°`), kinematic `motion_link`, and built-in `Restrictor_Stroke` motion study (**0 collisions across all 37 poses**). |
| `parts/M1_Fixed_Base_Plate.sc` | Native parametric `M1` (`214.10 × 106.00 × 3.18 mm`) — 5× `1.000"`-pitch slots, `3×` `1/4"-20` Op-1 hold-down holes on `2.000"` centers, compact Ch3 arms, relieved mortises matching `M3` & centered `M4`, `7×` `100°` CSK `#9` holes, print face set. |
| `parts/M2_Sliding_Gate_Plate.sc` | Native parametric `M2` (`181.60 × 98.00 × 3.18 mm`) — 5× `1.000"`-pitch slots, matching `3×` `1/4"-20` Op-1 hold-down holes on `2.000"` centers, zero Ch3 guide ears, `11.50 mm` X-guide slots (`113.5 mm` wheelbase), compact yoke tab, print face set. |
| `parts/M3_Front_Mount_Plate.sc` | Native parametric `M3` (`132.00 × 3.18 × 40.92 mm`) — exact `3.000"` (`76.20 mm`) bolt pitch slots, Div1 notch, `2×` `13.0 × 2.80 mm` top tenons, print face set. |
| `parts/M4_Rear_CoreSupport_Plate.sc` | Native parametric `M4` (`114.50 × 3.17 × 61.69 mm`) — centered **`1.500"` (`38.10 mm`) legs in Ch1 & Ch2**, symmetrically centered tenons, `38.3 mm` Div1 arch w/ `R4.0` inner fillets, `R1.60` tenon roots, `R2.0` outer fillets, & `R0.80` tenon tips, print face set. |
| `parts/M5_Bellcrank_Angle.sc` | Native parametric **unified 1-piece `M5`** (`38.10 × 33.70 × 30.44 mm`) cut from `1-1/2" × 1-1/2" × 1/8"` angle stock — `Ø9.625 mm` PTFE pivot bore, `#9` drive hole (`R = 20.0`), `#9` cable swivel hole (`Z = -14.10`), and `#9` single high spring hole (`Z = +0.50`), print face set. |
| `parts/FitUp_B1B3_B2_Hardware.sc` | Native parametric 3D-printable static fit-up combined `B1+B3` guide/pivot (`5×`), combined `B1+B3` Scotch-yoke roller (`1×`), and `B2` top flat washer (`5×`), print faces set. |
| `parts/TSIO360_Oil_Cooler_Ref.sc` | Native parametric caliper-verified 3-chamber `TSIO-360` oil cooler & baffle reference (`48.76 mm` Div1, `58.23 mm` Div2, `3.000"` front bolt holes, semi-transparent firewall w/ Ch3 cable exit). |
| `stl_3d_print/` | Bed-oriented (`lay_on_print_faces=true`) 3D-print STLs exported directly from SolidCraft for `M1`–`M5` and `FitUp_B1B3_B2_Hardware`. |
| `renders/` | High-res GPU renders (`solidcraft_iso_mounted.png`, `solidcraft_ch3_closeup.png`, `solidcraft_top_open.png`, `solidcraft_top_closed.png`, `solidcraft_m4_front.png`, `solidcraft_m1_op1_holddowns.png`) & `solidcraft_stroke_animation.gif`. |
| `build_solidcraft_project.py` | Reproducible Python generator + automated SolidCraft verification suite. |
