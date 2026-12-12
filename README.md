# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 10 bed-oriented fit-up STLs, Langmuir MR-1 CNC fabrication guide, **8-page engineering drawing & verified BOM package** (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for a **Rev V10 simplified ultra-low-profile zero-protrusion 2-chamber drop-in, riveted corner-angle, safety-wired, zero-clash verified, MR-1 machinable, cockpit cable-actuated, fail-safe-open oil cooler airflow restrictor** engineered directly from engine-bay caliper measurements on the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store fit-up substitutes (e.g., pop rivets, zinc collars, rubber clamps, Nyloc nuts, 6063 bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4-9` / `AN426AD4-9` solid rivets, `AN3` drilled-shank bolts, `AN310`/`AN320` castle safety nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042-08` all-metal locknuts, `MS21919WCJ4` CRES/fluorosilicone Adel clamp, `303 SS` clamp-on shaft collars, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V10 — Simplified Compact Actuator & Raised Cable Exit)
- **Cable Exit Raised 1.00 Inch (`~1"` Below Div2 Rim) & ZERO Upper Protrusion:**
  - Raised the `MS21919WCJ4` Adel clamp (`B7a`) and Ch3 firewall exit hole **1.00 inch higher** (`Y = +14.10 mm`, `0.93"` below the `58.23 mm` Div2 rim, `1.36"` above the oil cooler fins).
  - Keeps the razor-flat **`7/8"` (`22.23 mm`)** riveted frame (`YMin = -32.33 mm`, **ONLY `0.90"` above Div2 rim**, **ZERO upper ears or high bolts**).
- **Dramatically Simplified Louver Actuation (Half the Hardware, Zero Drop-Leg Truss!):**
  - Replaced the 4-strut drop-leg truss with ONE **compact solid `50.8 × 30.3 × 3.18 mm` (`2.00" × 1.19"`) flat tie-plate (`M7`)** driven by **2× 100% identical D-bore cranks (`M5`)** (`+1.00"` / `+25.46 mm` monotonic pull stroke).
  - Eliminated BOTH separate hard-stop bolts/sleeves/castle nuts (6 pieces of hardware removed!): `Shutter_RightSidePlate` (`M4`) shrank to `42.3 mm` (`1.67"`) tall with **ONLY 2 fixed `AN3` holes** (`H1` front spring post = dual-duty `0°` open hard stop; `H2` Adel clamp standoff).
  - The `302 SS` fail-safe return spring (`McMaster 7749N198`) pulls forward inline opposite the cable pull on `M7`'s compact tab with zero twisting torque.
- **Covers ONLY Innermost (Ch1) & Middle (Ch2) Chambers + Off-Center Drop-In Louvers:**
  - Leaves Outermost **Ch3 uncovered** for the orange spark plug wires.
  - Split blades (`M8a` Ch1 `74.71 mm` ×2, `M8b` Ch2 `62.00 mm` ×2) pivot off-center (`12.50 mm` upper / `25.60 mm` drop-in), never rising above the `-32.33 mm` top plane while keeping **`42.49 mm` (`1.67"`) clearance above the oil cooler fins**.
  - `M2` `Shutter_FrontRail` drops **2× stepped `3/32"` mounting ears** (`5.16 × 9.00 mm` slots) onto the two accessible front cylinder-side baffle bolts in Ch1 & Ch2.
- **Exhaustive All-Pairs 3D Boolean Audit Passed (`CLASHES = 0` Across `0°–90°`):**
  - Audited every solid-to-solid pair across all 23 restrictor/rivet/hardware solids and 7 cooler/baffle solids at 9 angles (`0°, 15°, 30°, 45°, 60°, 75°, 78°, 82°, 90°`): min vane-to-vane `1.90 mm`, vane-to-frame `0.84 mm`, spring-to-crank `2.70 mm`, link-to-collar `4.51 mm`, link-to-rivet `5.80 mm`, fin clearance `42.49 mm`, and verified `YMin = -32.33 mm` (`0.00 mm` protrusion!).
- **Prior Revisions Preserved in Git:** `v3-cnc-baseline`, `v4-3dprint-m3m4`, `6aa5029` (Rev V6), `be0290f` (Rev V7), `6b5618c` (Rev V8), and `9227355` (Rev V9).

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **8-page Rev V10 Engineering Drawing Package: Exploded View (`M1`–`M10` / `B1`–`B10` Callouts + MR-1/Rivet Tolerances), Simplified Low-Profile Mounted Views, MR-1 CNC & Riveting Guide, Verified BOM + MAC's Hardware (Fargo, ND), & Dimensioned Shop Drawings (Sheets 5–8)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler w/ Caliper-Measured `48.76`/`58.23 mm` Baffles + Rev V10 Simplified Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **10 bed-oriented flat STLs** for optional Bambu P1S cowling fit-up testing |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V10 generator & exhaustive 9-angle all-pairs 3D boolean interference + zero-protrusion verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 8-page Rev V10 engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized Rev V10 dual-view actuation animation (`0°` Drop-In Open ↔ `90°` Closed Flat, `+1.00"` Ch3 firewall pull stroke ~1" below Div2) |
