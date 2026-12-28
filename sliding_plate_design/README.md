# 2-Plate Sliding-Gate Oil Cooler Airflow Restrictor (Rev S1)

Ultra-low-part-count, Langmuir MR-1 CNC machinable **2-plate sliding-gate airflow restrictor** for the **1977 Piper Turbo Arrow III (`PA-28R-201T` / Continental `TSIO-360`)**, designed as a simpler seasonal alternative alongside the root counter-rotating louver design while using the **exact same `PTFE_Bowden_Cable_Ref` Ch3 firewall exit** (`X = 210.20 mm, Y = +14.10 mm, Z = 92.50 → 105.0 mm`) and exact **`3.000"` (`76.20 mm`) `Baffle_FrontCylinderWall` mounting bolt spacing**.

> **Airworthiness Notice:** Any 3D-printed STLs or commercial hardware-store fit-up substitutes (nylon bushings, pop rivets, rubber clamps, 6063 angle) are strictly for static cowling clearance testing—never for engine-run or flight. Flight hardware requires aviation-spec components (`MS20426AD4-7`/`-9` solid rivets, `500°F` virgin PTFE slide bushings & washers, `MS24694-S` / `AN3` fasteners, `AN310-3`/`AN320-3` castle nuts, `MS20995C32` `0.032"` SS safety wire, `MS21919WCJ4` Adel clamp, Alodined `6061-T6`) and appropriate FAA approval (Form 337 / DER) through your A&P/IA.

![Sliding-Plate Oil Cooler Restrictor Animation](sliding_plate_restrictor_animation.gif)

---

## Key Design Highlights (Rev S1)
- **Absolute Fewest Machined Parts (ONLY 5 Flat 2.5D `6061-T6` CNC Plates + 1 COTS `1/2"` Angle Stick):**
  - `M1` `Fixed_Base_Plate` (`1/8"` `6061-T6`) & `M2` `Sliding_Gate_Plate` (`1/8"` `6061-T6`) cut flat in one stress-free sheet setup (**Plate A**) with **zero step-facing**.
  - `M3` `Front_Mount_Plate` (`3.000"` exact bolt pitch), `M4` `Rear_CoreSupport_Plate` (rests flush on `OilCooler_Core` at `Y = +48.76 mm`), & `M5` `Ch3_Cable_Pull_DropTab` cut from one `1/4"` bar (**Plate B**) with **zero Op2 vise flips**.
  - **Eliminates** pivot shafts, `303 SS` machining, `H7` reaming, `D`-bores, cranks, reversing rocker, links, and clamp collars.
- **Zero-Galling `500°F` PTFE Guides & Kinematic Anti-Bind Geometry:**
  - `4×` `500°F` PTFE flanged sleeve bushings (`1/4"` ID × `3/8"` OD) + `4×` `0.025"` PTFE top washers completely isolate `M2` from `M1` (zero aluminum-on-aluminum contact).
  - `4×` rigid `3/16"` (`4.76 mm`) `#10` aluminum inner spacers (`McMaster 92510A641`) allow `AN310-3` castle nuts to torque solid metal-to-metal while guaranteeing `0.15 mm` (`0.006"`) non-pinching running clearance.
  - Right-side primary guide slots (`9.72 mm` wide, `52.0 mm` wheelbase, `45.2 mm` from pull axis) provide a **> 7× anti-bind safety margin** against PTFE friction (`mu ≈ 0.08`), while left slots (`10.50 mm`) float laterally to prevent thermal over-constraint.
- **Identical Ch3 Cable Exit & Colinear `302 SS` Fail-Safe Open Spring:**
  - Direct `+Z` linear stroke of **`19.5 mm` (`0.768"`)**: `0.0 mm` = **FULL OPEN** (~50% Ch1+Ch2 / ~64% total cooler open w/ Ch3 uncovered); `19.5 mm` = **FULL CLOSED** (100% Ch1+Ch2 sealed with `>= 1.5 mm` overlap on every edge).
  - `McMaster 7749N198` `302 SS` return spring (`L = 1.30" → 2.07" < 2.56"`) pulls dead-colinearly in `-Z` to snap the gate **FULL OPEN** if the cable breaks.
- **Ultra-Slim Profile & Zero-Clash Verified:**
  - Peak height `YMin = -25.46 mm` — **only `16.0 mm` (`0.63"`) above `Baffle_Divider2`** (`34%` slimmer than the louver design!).
  - Exhaustive 9-position all-pairs 3D boolean audit (`0.0 .. 19.5 mm`): **`CLASHES = 0`**, `2.00 mm` firewall clearance.

---

## Subdirectory Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf` | **7-Page Rev S1 Engineering Drawing Package: Exploded View (`M1`–`M6` / `B1`–`B8`), Mounted Views, MR-1 CNC Summary, Verified BOM + MAC's Hardware (Fargo, ND), Shop Drawings + Detail G PTFE Stack (Sheets 5–6), & MR-1 CAM Walkthrough (Sheet 7)** |
| `sliding_plate_restrictor_animation.mp4` / `.gif` | Synchronized dual-view animation (Left: 3/4 Mounted ISO w/ colinear Ch3 cable & spring, Right: Top-Down view into 2-plate sliding slots) |
| `mr1_cam/` | FreeCAD 1.1 dual-plate CAM files (`MR1_Sliding_PlateA_125_CAM.FCStd`, `MR1_Sliding_PlateB_250_CAM.FCStd`), `build_sliding_mr1_cam.py`, `mr1_sliding_plate_nests.png`, & **10 verified single-tool CutControl `.nc` files** (`vPlunge = 0`, `maxRamp <= 7.4°`) |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.FCStd` / `.step` | Complete FreeCAD 1.1 parametric assembly & full STEP export |
| `Sliding_Plate_CNC_Assembly.step` | Restrictor-only STEP export |
| `stl_3d_print/` | 5 bed-oriented flat STLs (`M1`–`M5`) for Bambu P1S cowling fit-up testing |
| `build_sliding_plate_restrictor.py` | Parametric FreeCAD Rev S1 CAD generator & exhaustive 9-position 3D boolean audit |
| `render_sliding_animation_and_views.py` | FreeCAD GUI script generating all 5 PDF views and the 44-frame dual-view animation |
| `generate_sliding_plate_pdf.py` | Script generating the 7-page Rev S1 engineering PDF package |
