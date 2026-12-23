# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 12 bed-oriented fit-up STLs, **Langmuir MR-1 FreeCAD 1.1 CAM nest + 9 CutControl `.nc` G-code programs**, **9-page engineering drawing, verified BOM & MR-1 CNC walkthrough PDF** (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for a **Rev V12 counter-rotating self-opening (bomb-bay aerodynamic fail-safe + return spring), drop-down core-supported TopRail, ultra-low-profile zero-protrusion 2-chamber, no-1/2"-spacer, riveted corner-angle, safety-wired, zero-clash verified, MR-1 machinable, cockpit cable-actuated oil cooler airflow restrictor** engineered directly from engine-bay caliper measurements on the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store fit-up substitutes (e.g., pop rivets, zinc collars, rubber clamps, Nyloc nuts, 6063 bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4-9` / `AN426AD4-9` solid rivets, `AN3` drilled-shank bolts, `MS24694-S` `100°` flush screws, `AN310`/`AN320` castle safety nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042-08` all-metal locknuts, `MS21919WCJ4` CRES/fluorosilicone Adel clamp, `303 SS` clamp-on shaft collars, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V12 — Counter-Rotating Self-Opening Vanes & Drop-Down Core-Supported TopRail)
- **Reversed `Louver_Vane_2` (`0° → -90°`) — Twin Bomb-Bay Aerodynamic Self-Opening + Fail-Safe Spring:**
  - Mirror-symmetric shafts (`Z = 21.40` & `72.60 mm`) carry opposing off-center drop-in blades (`M8a` Ch1 `76.55 mm` ×2, `M8b` Ch2 `77.20 mm` ×2, chord `37.20 mm`: `12.50 mm` short upper edge / `24.70 mm` long lower tail).
  - When closed (`90°`), both blades meet coplanar across the dead center (`1.80 mm` slit), covering **100% of the cooling fin height (`Z = 10–85 mm`, ~94% Ch1+Ch2 blockage)** with all 8 `#8-32` wire-locking SHCS heads facing straight UP.
  - **Dual-Redundant Fail-Safe Open:** Downward (`+Y`) ram airflow pushes BOTH long (`24.70 mm`) inner flaps straight DOWN (`+Y`) into the cooler (`0°` OPEN) if the cable breaks, and weathervanes both blades straight open with zero flutter; the `302 SS` return spring (`McMaster 7749N198`, `L = 1.36" → 2.13"`) pulls in the exact same opening direction for positive return force even at 0 knots on the ground.
  - Both `M9` pivot shafts (`217.85 mm` / `8.58"`) remain **100% identical**—Shaft 2 simply rolls `180°` around its axis so its D-flat faces `-Z`.
- **`Shutter_TopRail` (`M1`) Drops Down to Rest Directly on `OilCooler_Core`:**
  - Integral Ch1 (`73.70 mm`) & Ch2 (`66.70 mm`) drop-down support curtains (`58.86 mm` drop, separated by a `6.60 mm` `1/4"`-endmill notch for `Baffle_Divider1`) extend straight down to **`Y = +48.76 mm`**, bearing squarely across **`140.4 mm` (`5.53"`)** of `OilCooler_Core`'s solid `6.0 mm` aluminum top header (`Z = 85–91 mm`).
  - Eliminates rear cantilever vibration/sag, blocks **0.00 mm of cooling fins** (fins end at `Z = 85 mm`), and seals the rear air gap when closed—still machined in **1 flat XY op** from the `1/4"` `S1` plate.
- **Compact Center Reversing Rocker (`M6`) + Two Straight Non-Crossing Links (`M7a`/`M7b`):**
  - Pivoted at `(Y = 0, Z = 47)` on `M4`'s center tab (`H1`), `M6` drives `Crank 1` (`+theta`, exact parallelogram) via `Link 1` (`33.21 mm`) and `Crank 2` (`-theta`, `45°–90°` transmission angle) via `Link 2` (`25.26 mm`)—both links sit in the same X plane and never cross.
  - Keeps **ZERO `1/2"` bronze sleeve spacer** (`4×` narrow `1/4"` SS washers `B4b` = `1/4"` stack + `100°` flush `MS24694-S` screws), **ZERO upper protrusion (`YMin = -32.33 mm`, `0.90"` above Div2 rim)**, and `+0.98"` (`25.0 mm`) straight Ch3 cable pull ~1" below Div2 rim (`Y = +14.10 mm`, Adel tang down).
- **Exhaustive All-Pairs 3D Boolean Audit Passed (`CLASHES = 0` Across `0°–90°`):**
  - Audited every solid-to-solid pair across all 24 restrictor/rivet/hardware solids and 7 cooler/baffle solids at 9 angles (`0°, 15°, 30°, 45°, 60°, 75°, 78°, 82°, 90°`): min vane-to-vane `1.38 mm` (`1.80 mm` at `90°`), vane-to-frame `2.25 mm`, link-to-rivet `1.59 mm`, fin clearance **`43.39 mm` (`1.71"`)**, and verified `YMin = -32.33 mm` (`0.00 mm` protrusion!).
- **Prior Revisions Preserved in Git:** `v3-cnc-baseline`, `v4-3dprint-m3m4`, `6aa5029` (Rev V6), `be0290f` (Rev V7), `6b5618c` (Rev V8), `9227355` (Rev V9), `fcbc553` (Rev V10), and `18765a7` (Rev V11).

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **9-page Rev V12 Engineering Drawing Package: Exploded View (`M1`–`M10` / `B1`–`B10`), Mounted & Top-Down Views, MR-1 CNC Summary, Verified BOM + MAC's Hardware (Fargo, ND), Dimensioned Shop Drawings (Sheets 5–8), & Langmuir MR-1 CutControl Walkthrough (Sheet 9)** |
| `mr1_cam/` | **Turnkey Langmuir MR-1 CAM Package: `MR1_S1_Plate_CAM.FCStd` (FreeCAD 1.1 nested `12"×12"×1/4"` plate + CAM Jobs), `mr1_cutcontrol_post.py` post-processor, `build_mr1_cam.py`, `mr1_s1_plate_nest.png`, and 9 verified single-tool CutControl `.nc` G-code programs (`mr1_cam/gcode/`)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler w/ Caliper-Measured `48.76`/`58.23 mm` Baffles + Rev V12 Counter-Rotating Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **12 bed-oriented flat STLs** for optional Bambu P1S cowling fit-up testing (including `Shutter_TopRail.stl`, `Reversing_Rocker.stl`, `Link_1_Front.stl`, `Link_2_Rear.stl`) |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V12 generator & exhaustive 9-angle all-pairs 3D boolean interference + zero-protrusion verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 8-page Rev V12 engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized Rev V12 dual-view animation (Left: 3/4 Mounted ISO w/ Reversing Rocker, Right: Top-Down Into Restrictor showing bomb-bay counter-rotating vanes) |
