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

## 1-to-1 Live-Verified Bill of Materials (`S1` & `B1`–`B19` — Matches Sheet 1 & Sheet 4)

| ID | Individual Part Name & Verified Specification | Use | Order | Verified McMaster-Carr / Aviation PN | MAC's Hardware (Fargo, ND) Cross-Ref | Pack Price |
| :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| **S1** | `6061-T6` Sheet `1/8" × 12" × 24"` *(cuts all `M1`–`M6` + `12"×8"` spare)* | 1 | 1 ea | McMaster **`89015K28`** *(ASTM B209 / AMS4027)* | Not stocked in `6061` sheet — order McMaster | \$57.73 |
| **B1** | `500°F` Virgin PTFE Flanged Bearing (`1/4"` ID × `3/8"` OD, `1/2"` flg; trim barrel to `1/8"`) | 6 | 6 ea | McMaster **`2706T13`** (`\$6.59` ea; straight alt: `2639T5`) | Hillman nylon flg bushing *(FIT-UP ONLY — NO FLIGHT!)* | \$39.54 |
| **B2** | `500°F` Virgin PTFE Flat Washer (`0.281"` ID × `0.500"` OD × `~0.031"` thk) | 5 | 1 pk (10) | McMaster **`95630A470`** | Hillman `1/4"` nylon flat washer *(FIT-UP ONLY!)* | \$10.17 |
| **B3** | `304/304L` SS Seamless Sleeve Tube (`1/4"` OD × `0.028"` wall = `0.194"` ID; cut `5× 7/32"` + `1× 3/8"`) | 6 cuts | 1 ft | McMaster **`11116N211`** *(6061 alt: **`9390N114`** \$5.57)* | Not stocked in `0.028"` wall SS tube — order McMaster | \$5.93 |
| **B4** | `#10-32 × 5/8"` `100°` Flush Countersunk Screw (`18-8 SS`, `MS24693-C273` — 4 guides + pivot) | 5 | 1 pk (25) | McMaster **`93085A830`** | Hillman `#10-32 × 5/8"` `82°` SS flat-head *(fit-up only)* | \$16.85 |
| **B5** | `#10-32 × 3/4"` Hex Head Bolt (`316 SS` — Scotch-yoke drive pin on `M6`) | 1 | 1 pk (10) | McMaster **`91720A831`** *(18-8 alt: `92314A831`)* | Hillman `#10-32 × 3/4"` SS hex cap screw | \$5.71 |
| **B6** | `#10` AN960-Size Narrow SS Flat Washer (`0.438"` OD × `0.032"` thk, `321 SS`) | 10 | 1 pk (50) | McMaster **`91877A117`** *(AN960-C10L pk 250: `98017A635`)* | Hillman `#10` SS flat washer *(slightly wider OD)* | \$12.80 |
| **B7** | `#10-32` Slotted / Castle Locknut (`18-8 SS`, `3/8"` hex, takes `3/64"` cotter) | 10 | 2 pks (10) | McMaster **`91853A510`** (`\$12.23`/pk 5) | Hillman `#10-32` SS Nyloc *(fit-up — castle rarely stocked)* | \$24.46 |
| **B8** | `450°F` Blue Fluorosilicone `1/4"` Loop Clamp (`304 SS`, `MS21919`, `#10` hole) | 1 | 1 pk (5) | McMaster **`4711N268`** *(silicone alt: **`3177T7`** \$6.78)* | Hillman `#881292` `1/4"` rubber clamp *(FIT-UP ONLY!)* | \$19.09 |
| **B9** | `#10` Aluminum Standoff Spacer (`3/8"` OD × `7/8"` lg — Adel + upper front spring) | 2 | 2 ea | McMaster **`92510A648`** (`\$1.74` ea) | Hillman `#10 × 7/8"` Al unthreaded spacer | \$3.48 |
| **B10** | `#10-32 × 1-1/2"` `100°` Flush Countersunk Screw (`18-8 SS`, `MS24693-C280` — Adel post) | 1 | 1 pk (10) | McMaster **`93085A837`** | Hillman `#10-32 × 1-1/2"` SS flat-head screw *(fit-up)* | \$9.26 |
| **B11** | Piper Cable Wire Swivel + `AN320-3` Shear Castle Nut *(aviation-specific)* | 1 | 1 ea | Aircraft Spruce **`05-15090`** (`MC70371-00`) | Aviation-only — order Aircraft Spruce / McFarlane | ~\$12.00 |
| **B12** | `1/4"` PTFE Push-Pull Vernier-Assist Cockpit Cable *(Ch3 firewall exit)* | 1 | 1 ea | McFarlane Vernier-Assist / Spruce **`A-790`** | Aviation-only — order McFarlane / Aircraft Spruce | ~\$95.00 |
| **B13** | `302 SS` Fail-Safe Extension Spring (`0.300"` OD, `1.25"→2.56"`, `2.5 lbf/in`, loop ends) | 2 | 1 pk (5) | McMaster **`7749N198`** *(2 installed + 3 spares)* | Century Spring `C-23` drawer *(fit-up — verify rate/SS)* | \$22.78 |
| **B14** | `#10` Aluminum Spacer (`3/8"` OD × `5/16"` lg — mid spacer between dual front springs) | 1 | 1 ea | McMaster **`92510A643`** | Hillman `#10 × 5/16"` Al unthreaded spacer | \$1.51 |
| **B15** | `#10` Aluminum Spacer (`3/8"` OD × `1/4"` lg — `2×` moving spring pins on `M5`) | 2 | 2 ea | McMaster **`92510A642`** (`\$1.51` ea) | Hillman `#10 × 1/4"` Al unthreaded spacer | \$3.02 |
| **B16** | `#10-32 × 2"` `100°` Flush Countersunk Screw (`18-8 SS`, `MS24693-C284` — front spring post) | 1 | 1 pk (10) | McMaster **`93085A856`** | Hillman `#10-32 × 2"` SS flat-head screw *(fit-up)* | \$8.49 |
| **B17** | `#10-32 × 1-1/4"` Hex Head Bolt (`316 SS` — `2×` moving spring pins on `M5`) | 2 | 1 pk (10) | McMaster **`91720A849`** *(18-8 alt: `92314A835`)* | Hillman `#10-32 × 1-1/4"` SS hex cap screw | \$6.06 |
| **B18** | `0.032"` `304 SS` Safety Lock Wire (`MS20995C32` equiv. — guides & moving spring nuts) | ~2 ft | 1 spool | McMaster **`8860K14`** *(1/4 lb 91-ft; 1-lb: `8860K63`)* | Hillman `0.032"` SS lock wire *(fastener/wire aisle)* | \$7.15 |
| **B19** | `3/64" × 1/2"` `18-8 SS` Cotter Pins *(exact fit for `91853A510` castle nut slots)* | 4 | 1 pk (100) | McMaster **`98401A910`** | Hillman `3/64" × 1/2"` SS cotter pin drawer | \$4.88 |

*(McMaster-Carr full-pack subtotal = **\$258.91** with generous spares; Aircraft Spruce/McFarlane cable & swivel = **~\$107.00**; Estimated full-pack total = **\$365.91**.)*

---

## Directory Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf` | **7-Page Rev S5 Engineering Drawing Package: 1-to-1 Individual-Part Exploded View (`M1`–`M6` & `B1`–`B19`), Mounted Views, Single-Sheet MR-1 Summary, Complete 20-Row 1-to-1 BOM w/ Live-Verified McMaster-Carr & MAC's Fargo Cross-References (`\$258.91` McMaster + `~\$107` Aviation), Tab-and-Slot Shop Drawings + Detail G (Sheets 5–6), & 3-File MR-1 + TIG Walkthrough (Sheet 7)** |
| `sliding_plate_restrictor_animation.mp4` / `.gif` | Synchronized Rev S5 dual-view animation (Left: 3/4 Mounted ISO w/ zero-rivet tab-slot TIG & `2×` springs, Right: Top-Down view showing `41.8%` open → `11.8%` min flow) |
| `solidcraft/` | **Native parametric SolidCraft CAD project (Rev S7)** — 5× `1.000"`-pitch airflow slots w/ `3×` `1/4"-20` Op-1 MR-1 hold-down holes on exact `2.000"` centers (`M1` & `M2`), `1.500"` filleted `M4`, unified 1-piece angle `M5_Bellcrank_Angle`, single high return spring (`Z = +0.50 mm`), live `11.50 mm` joints & motion study (0 collisions across 37 poses), bed-oriented STLs, GPU renders, & `build_solidcraft_project.py` |
| `mr1_cam/` | Single-sheet FreeCAD 1.1 CAM (`MR1_Sliding_SingleSheet_125_CAM.FCStd`), `build_sliding_mr1_cam.py`, `mr1_sliding_plate_nests.png`, & **ONLY 3 verified single-tool CutControl `.nc` files** (`vPlunge = 0`, `maxRamp <= 7.4°`, 3 cutters total!) |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.FCStd` / `.step` | Complete FreeCAD 1.1 parametric assembly & full STEP export |
| `Sliding_Plate_CNC_Assembly.step` | Restrictor-only STEP export |
| `stl_3d_print/` | **6 bed-oriented flat plate STLs** (`M1`–`M6`) + **3D-printable static fit-up bushings & washers** (`B1_B3_Combined_GuidePivot_5x.stl`, `B1_B3_Combined_YokeRoller_1x.stl`, `B2_Top_Flat_Washer_5x.stl`, and pre-arranged `FitUp_B1B3_B2_Full_Set_11pcs.stl`) for Bambu P1S cowling & slide fit-up testing |
| `build_sliding_plate_restrictor.py` | Parametric FreeCAD Rev S5 CAD generator, 9-position 0-clash audit & exact 3D airflow projection audit |
| `render_sliding_animation_and_views.py` | FreeCAD GUI script generating all 5 PDF views and the 44-frame dual-view animation |
| `generate_sliding_plate_pdf.py` | Script generating the 7-page Rev S5 engineering PDF package |
