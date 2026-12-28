# Zero-Rivet Flat `1/8"` `6061-T6` `+X` Sliding-Gate Restrictor — `sliding_plate_a` (Rev S5)

Single-sheet, zero-rivet, zero-angle-bracket, Langmuir MR-1 CNC machinable **anti-bind `+X`-axis 2-plate sliding-gate airflow restrictor with self-jigging interlocking tab-and-slot joints + underside TIG stitch-welds, skeletonized Chamber 3, guaranteed `>= 10%` minimum airflow floor (`11.8%` min / `41.8%` open), under-plate `90°` Scotch-yoke bellcrank, and dual parallel `302 SS` fail-safe return springs** for the **1977 Piper Turbo Arrow III (`PA-28R-201T` / Continental `TSIO-360`)**.

> **Airworthiness Notice:** Any 3D-printed STLs or commercial hardware-store substitutes (nylon bushings, rubber clamps) are strictly for static cowling clearance testing—never for engine-run or flight. Flight hardware requires aviation-spec components (`500°F` virgin PTFE bushings/rollers/washers, `MS24694-S` / `AN3` fasteners, `AN310-3`/`AN320-3` castle nuts, `MS20995C32` `0.032"` SS safety wire, `MS21919WCJ4` Adel clamp, `4043` TIG stitch-welded & Alodined `6061-T6`) and appropriate FAA approval (Form 337 / DER) through your A&P/IA.

![Sliding-Plate Oil Cooler Restrictor Animation](sliding_plate_restrictor_animation.gif)

---

## Key Design Highlights (Rev S5 — Option 2: 100% Flat `1/8"` `6061-T6` Tab-and-Slot + TIG)
- **ONE Single `1/8" × 12" × 16"` `6061-T6` Sheet — ZERO Rivets, ZERO Angles, ZERO Brake, ZERO Plate B, ONLY 3 `.nc` Files!**
  - **ALL 6 custom parts (`M1`–`M6`)** cut 100% flat in **ONE single MR-1 setup** from a single `1/8"` `6061-T6` sheet (~\$28 raw stock total — eliminates `1/4"` bar, `1/2"` angle stock, 20 rivets, `#30` drill, and ear step-facing!).
  - **`M3` (`2×` `13.0 × 2.80 mm` tenons)**, **`M4` (`2×` `13.0 × 2.80 mm` tenons)**, and **`M5` (`1×` `11.0 × 2.80 mm` tenon)** snap dead-square at `90°` into **`5×` precision `3.35 mm` mortise slots** in `M1` & `M6` (`0.375 mm` recessed below top PTFE slide faces!). Short `15–20 mm` `4043` TIG stitch fillet welds strictly on the **underside (`+Y`) corners** lock everything rigid with zero top grinding or warp.
- **Skeletonized Chamber 3 + Guaranteed `>= 10%` Minimum Airflow Floor (`11.8%`–`41.8%` Verified by 3D Projection!):**
  - `M1` is skeletonized over Chamber 3 with **3 triangulated airflow pockets**, and `M2`'s trailing edge is notched back to `X = 152 mm`.
  - Four full-height vertical slots (`18.5 × 60.0 mm`, `36.0 mm` pitch, `R4.5` corners) expose **all 8 horizontal fin rows uniformly**:
    - **Fully OPEN (`0.0 mm`):** **`41.8%` total cooler open** (`40.8%` Ch1+Ch2 + `44.4%` Skel Ch3; `58.2%` restricted).
    - **Fully RESTRICTED (`+16.0 mm`):** **`11.8%` total cooler open** (`2.5 mm` uniform bleed = `5.5%` Ch1+Ch2 + `29.4%` Skel Ch3; `88.2%` restricted — **strictly `>= 10%` airflow even fully closed!**).
- **Physically Impossible to Bind (`> 85×` Anti-Bind Safety Margin) & Ultra-Slim Profile:**
  - `125.50 mm` (`4.941"`) X-guide wheelbase (`1.55:1` ratio) + centerline Scotch-yoke drive (`M6` tucked cleanly under `M1`) → peak height stays **only `16.0 mm` (`0.63"`) above `Baffle_Divider2`**, using the exact same `PTFE_Bowden_Cable_Ref` Ch3 exit (`X = 210.20, Y = +14.10, Z = 92.50 → 105.0 mm`) and exact `3.000"` (`76.20 mm`) front mount bolt pitch.
- **True Dual-Spring N+1 Fail-Safe Redundancy (`2×` Parallel `302 SS` Springs):**
  - `2×` identical `McMaster 7749N198` `302 SS` springs stacked vertically (`Y1 = +14.10 mm` & `Y2 = +25.60 mm`, `2.40 mm` coil air gap, identical `33.50 mm` lever arm) share one front `M1` post and mount to two vertically pair-safety-wired `AN3` pins on `M5`.
- **Exhaustive 9-Position 3D Boolean Audit Passed (`CLASHES = 0` Across `0.00–16.00 mm +X`).**

---

## Directory Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf` | **7-Page Rev S5 Engineering Drawing Package: Exploded View (`M1`–`M6` / `B1`–`B7`, 0 Rivets!), Mounted Views, Single-Sheet MR-1 Summary, Verified BOM + MAC's Fargo (~\$236 total), Tab-and-Slot Shop Drawings + Detail G (Sheets 5–6), & 3-File MR-1 + TIG Walkthrough (Sheet 7)** |
| `sliding_plate_restrictor_animation.mp4` / `.gif` | Synchronized Rev S5 dual-view animation (Left: 3/4 Mounted ISO w/ zero-rivet tab-slot TIG & `2×` springs, Right: Top-Down view showing `41.8%` open → `11.8%` min flow) |
| `mr1_cam/` | Single-sheet FreeCAD 1.1 CAM (`MR1_Sliding_SingleSheet_125_CAM.FCStd`), `build_sliding_mr1_cam.py`, `mr1_sliding_plate_nests.png`, & **ONLY 3 verified single-tool CutControl `.nc` files** (`vPlunge = 0`, `maxRamp <= 7.4°`, 3 cutters total!) |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.FCStd` / `.step` | Complete FreeCAD 1.1 parametric assembly & full STEP export |
| `Sliding_Plate_CNC_Assembly.step` | Restrictor-only STEP export |
| `stl_3d_print/` | **6 bed-oriented flat STLs** (`M1`–`M6` with interlocking tenons & mortises) for Bambu P1S cowling fit-up testing |
| `build_sliding_plate_restrictor.py` | Parametric FreeCAD Rev S5 CAD generator, 9-position 0-clash audit & exact 3D airflow projection audit |
| `render_sliding_animation_and_views.py` | FreeCAD GUI script generating all 5 PDF views and the 44-frame dual-view animation |
| `generate_sliding_plate_pdf.py` | Script generating the 7-page Rev S5 engineering PDF package |
