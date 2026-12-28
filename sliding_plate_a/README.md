# Anti-Bind `+X` Sliding-Gate Oil Cooler Restrictor — `sliding_plate_a` (Rev S4: Skel Ch3 + Dual Springs)

Ultra-low-part-count, Langmuir MR-1 CNC machinable **anti-bind `+X`-axis 2-plate sliding-gate airflow restrictor with skeletonized Chamber 3, guaranteed `>= 10%` minimum airflow floor (`12.1%` min / `42.9%` open), an under-plate `90°` Scotch-yoke bellcrank, and dual parallel `302 SS` fail-safe return springs (true N+1 redundancy)** for the **1977 Piper Turbo Arrow III (`PA-28R-201T` / Continental `TSIO-360`)**, designed alongside [`lourve_a/`](../lourve_a/) using the **exact same `PTFE_Bowden_Cable_Ref` Ch3 firewall exit** (`X = 210.20 mm, Y = +14.10 mm, Z = 92.50 → 105.0 mm`) and exact **`3.000"` (`76.20 mm`) `Baffle_FrontCylinderWall` mounting bolt pitch**.

> **Airworthiness Notice:** Any 3D-printed STLs or commercial hardware-store fit-up substitutes (nylon bushings, pop rivets, rubber clamps, 6063 angle) are strictly for static cowling clearance testing—never for engine-run or flight. Flight hardware requires aviation-spec components (`MS20426AD4-7`/`-9` solid rivets, `500°F` virgin PTFE slide bushings/roller/washers, `MS24694-S` / `AN3` fasteners, `AN310-3`/`AN320-3` castle nuts, `MS20995C32` `0.032"` SS safety wire, `MS21919WCJ4` Adel clamp, Alodined `6061-T6`) and appropriate FAA approval (Form 337 / DER) through your A&P/IA.

![Sliding-Plate Oil Cooler Restrictor Animation](sliding_plate_restrictor_animation.gif)

---

## Key Design Highlights (Rev S4 — Skeletonized Ch3, `>= 10%` Min Airflow Floor & Dual Springs)
- **Physically Impossible to Bind or Rack (`> 85×` Anti-Bind Safety Margin!):**
  - Sliding along **`+X` (`0.00 → +16.00 mm` / `0.630"` stroke)** puts the `4×` `500°F` PTFE guide slots on a long **`125.50 mm` (`4.941"`) wheelbase** vs. `81.00 mm` Z span (**`1.55:1` rail ratio** — `> 5×` better than a Z-axis drawer!) and drives `M2` within `8.5 mm` of its Z centerline.
  - Critical binding friction `mu_crit ≈ 7.0` vs. virgin PTFE `mu ≈ 0.08` → **`> 85×` anti-bind safety factor!** Front X-slots (`9.72 mm` wide) guide Z with `+0.10 mm/side` clearance; rear X-slots (`10.50 mm` wide) float laterally so thermal expansion can never pinch.
- **Skeletonized Chamber 3 + Guaranteed `>= 10%` Minimum Airflow Floor (`12.1%`–`42.9%` Verified by 3D Projection!):**
  - `M1` is skeletonized over Chamber 3 with **3 triangulated airflow pockets** (keeping a rigid outer box frame and bellcrank pivot truss), and `M2`'s trailing edge is notched back to `X = 152 mm` so Ch3 breathes freely.
  - Four enlarged full-height vertical slots (`18.5 × 62.0 mm`, `36.0 mm` pitch, `R4.5` corners; 2 in Ch1, 2 in Ch2) expose **all 8 horizontal fin rows uniformly**:
    - **Fully OPEN (`0.0 mm`):** **`42.9%` total cooler open** (`42.2%` Ch1+Ch2 + `44.7%` Skel Ch3; `57.1%` restricted).
    - **Fully RESTRICTED (`+16.0 mm`):** **`12.1%` total cooler open** (`2.5 mm` uniform bleed = `5.8%` Ch1+Ch2 + `29.6%` Skel Ch3; `87.9%` restricted — **strictly `>= 10%` airflow even fully closed!**).
- **Single Flat `1/8"` `90°` Scotch-Yoke Bellcrank (`M6`) Tucked Cleanly UNDER `M1`:**
  - Converts the straight `+Z` cable pull (exact same Ch3 firewall exit!) into smooth `+X` gate travel via **ONE vertical PTFE roller pin** riding directly in `M2`'s centerline Scotch-yoke slot (`9.72 × 12.2 mm`).
  - **ZERO connecting links, ZERO shafts, ZERO height penalty** — peak height stays `YMin = -25.46 mm` (**only `16.0 mm` / `0.63"` above `Baffle_Divider2`**, 30% slimmer than `lourve_a`!).
  - `M2` starts flush at `X = -1.60 mm` (**zero `-X` overhang** past `Baffle_LeftOuter`) and glides `+18.0 mm` cleanly into open Ch3 space.
- **Only 6 Flat 2.5D `6061-T6` CNC Plates + 1 COTS `1/2"` Angle Stick (Zero `303 SS`, Zero `H7` Reaming, Zero Op2 Flips):**
  - **Plate A (`1/8" × 12" × 12"` `6061-T6`):** `M1` `Fixed_Base_Plate`, `M2` `Sliding_Gate_Plate`, and `M6` `Bellcrank_90deg` cut completely flat in one setup (`01`–`05`, incl. automated `0.40 × 45°` top bevel).
  - **Plate B (`1/4" × 6" × 12"` `6061-T6`):** `M3` `Front_Mount_Plate` (exact `3.000"` pitch, flush front face → zero Op2 flip!), `M4` `Rear_CoreSupport_Plate` (rests flush on `OilCooler_Core` at `Y = +48.76 mm`), and `M5` `Ch3_Cable_Pull_DropTab` (`06`–`10`, incl. automated `0.60 × 45°` top bevel).
- **True Dual-Spring N+1 Fail-Safe Redundancy (`2×` Parallel `302 SS` Springs) & Zero-Galling `500°F` PTFE Stack:**
  - `2×` identical `McMaster 7749N198` `302 SS` return springs stacked vertically at `Y1 = +14.10 mm` & `Y2 = +25.60 mm` (`2.40 mm` coil air gap, identical full `33.50 mm` lever arm, `L = 1.29" → 2.06" < 2.56"`) share **ONE** front standoff post on `M1` (zero extra holes in `M1`!) and mount to two vertically pair-safety-wired `AN3` pins on `M5` (`24.5 × 39.3 × 6.35 mm`). If **either** spring breaks, the surviving spring still delivers **100%** of the full-open return torque!
  - `6×` `500°F` virgin PTFE bushings/rollers (`4×` guides + `1×` `M6` pivot + `1×` Scotch-yoke roller) + PTFE washers isolate all moving aluminum surfaces; rigid `3/16"` (`4.76 mm`) `#10` Al inner spacers let `AN310-3` castle nuts torque solid metal-to-metal with `0.15 mm` (`0.006"`) non-pinching running clearance.
- **Exhaustive 9-Position 3D Boolean Audit Passed (`CLASHES = 0` Across `0.00–16.00 mm +X`).**

---

## Directory Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf` | **7-Page Rev S4 Engineering Drawing Package: Exploded View (`M1`–`M7` / `B1`–`B8`), Mounted Views w/ Skel Ch3 & Dual Springs, MR-1 CNC Summary, Verified BOM + MAC's Hardware (Fargo, ND), Shop Drawings + Detail G PTFE Stack (Sheets 5–6), & MR-1 CAM Walkthrough (Sheet 7)** |
| `sliding_plate_restrictor_animation.mp4` / `.gif` | Synchronized Rev S4 dual-view animation (Left: 3/4 Mounted ISO w/ Skel Ch3, `90°` bellcrank & `2×` parallel springs, Right: Top-Down view showing `42.9%` open → `12.1%` min flow) |
| `mr1_cam/` | FreeCAD 1.1 dual-plate CAM files (`MR1_Sliding_PlateA_125_CAM.FCStd`, `MR1_Sliding_PlateB_250_CAM.FCStd`), `build_sliding_mr1_cam.py`, `mr1_sliding_plate_nests.png`, & **10 verified single-tool CutControl `.nc` files** (`vPlunge = 0`, `maxRamp <= 7.4°`) |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.FCStd` / `.step` | Complete FreeCAD 1.1 parametric assembly & full STEP export |
| `Sliding_Plate_CNC_Assembly.step` | Restrictor-only STEP export |
| `stl_3d_print/` | **6 bed-oriented flat STLs** (`M1`–`M6`, incl. `Bellcrank_90deg.stl`) for Bambu P1S cowling fit-up testing |
| `build_sliding_plate_restrictor.py` | Parametric FreeCAD Rev S2 CAD generator & exhaustive 9-position 3D boolean audit |
| `render_sliding_animation_and_views.py` | FreeCAD GUI script generating all 5 PDF views and the 44-frame dual-view animation |
| `generate_sliding_plate_pdf.py` | Script generating the 7-page Rev S2 engineering PDF package |
