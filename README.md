# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 10 bed-oriented fit-up STLs, Langmuir MR-1 CNC fabrication guide, **8-page engineering drawing & verified BOM package** (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for a **Rev V11 ultra-low-profile zero-protrusion 2-chamber drop-in (93.2% blockage), no-spacer, riveted corner-angle, safety-wired, zero-clash verified, MR-1 machinable, cockpit cable-actuated, fail-safe-open oil cooler airflow restrictor** engineered directly from engine-bay caliper measurements on the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store fit-up substitutes (e.g., pop rivets, zinc collars, rubber clamps, Nyloc nuts, 6063 bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4-9` / `AN426AD4-9` solid rivets, `AN3` drilled-shank bolts, `MS24694-S` `100°` flush screws, `AN310`/`AN320` castle safety nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042-08` all-metal locknuts, `MS21919WCJ4` CRES/fluorosilicone Adel clamp, `303 SS` clamp-on shaft collars, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V11 — Removed 1/2" Sleeve Spacer, 93% Blockage Louvers & Top-Down Animation)
- **Eliminated the `1/2"` Bronze Sleeve Spacer (`B2b`) Completely:**
  - Switched the two tie-bar bolts (`B5a`) to **`100°` flush countersunk `MS24694-S` (`#10-32 × 1-3/8"`)** screws on the inboard face of `M5` (`0.00 mm` head protrusion behind `M5`), replacing the `1/2"` bronze sleeve with just **`3×` narrow `1/4"` SS washers (`7/16"` OD × `0.063"` = `3/16"` / `4.76 mm` stack, `McMaster 98019A115` / `AN960C416`)** per shaft to clear the `1/8"` `M10` corner angle leg.
  - Pulls the entire Ch3 linkage **`8.0 mm` closer** to `M4` (dead-centering the cable axis at `X = 207.0 mm` in Ch3 `165–225 mm`), trims the Adel standoff to a single **`1-1/4"`** Al spacer (`McMaster 92510A650`), and shortens both identical `M9` shafts to `214.65 mm` (`8.451"`).
- **Enlarged Split Drop-In Louvers (`77.2%` → `93.2%` Ch1+Ch2 Airflow Blockage):**
  - Widened `M8b` (Ch2, Qty 2) by **`+25%`** (`62.00` → **`77.20 mm`**, `3.039"`) right up to the canted `Baffle_Divider2` clearance envelope, widened `M8a` (Ch1, Qty 2) to **`76.55 mm`** (`3.014"`), and increased blade chord from `38.10` (`1.50"`) → **`40.90 mm`** (`1.610"`) on `42.00 mm` shaft pitch (`Z = 21.50 / 63.50 mm`).
  - Off-center drop-in pivot (`12.50 mm` upper / `28.40 mm` lower) maintains **ZERO protrusion above the `-32.33 mm` top plane (`0.90"` above Div2 rim)** while preserving **`39.69 mm` (`1.56"`) clearance above the oil cooler fins**.
- **Simplified Compact Actuator & Raised Cable Exit (`~1"` Below Div2 Rim):**
  - Single compact `52.8 × 30.3 × 3.18 mm` (`2.08" × 1.19"`) flat tie-plate (`M7`) driven by **2× 100% identical D-bore cranks (`M5`)** (`+1.00"` / `+25.46 mm` pull stroke) with inline `302 SS` fail-safe return spring (`McMaster 7749N198`) and **ONLY 2 fixed `AN3` holes** on `M4` (`H1` front spring post = dual-duty `0°` open hard stop; `H2` Adel clamp standoff at `Y = +14.10 mm`, `0.93"` below Div2 rim).
  - Leaves Outermost **Ch3 uncovered** for the orange spark plug wires; `M2` `Shutter_FrontRail` bolts directly onto the two accessible front cylinder-side baffle bolts in Ch1 & Ch2.
- **Exhaustive All-Pairs 3D Boolean Audit Passed (`CLASHES = 0` Across `0°–90°`):**
  - Audited every solid-to-solid pair across all 23 restrictor/rivet/hardware solids and 7 cooler/baffle solids at 9 angles (`0°, 15°, 30°, 45°, 60°, 75°, 78°, 82°, 90°`): min vane-to-vane `1.10 mm` at `90°`, vane-to-frame `0.56 mm`, spring-to-crank `3.65 mm`, link-to-collar `4.51 mm`, link-to-rivet `2.79 mm`, fin clearance `39.69 mm` (`1.56"`), and verified `YMin = -32.33 mm` (`0.00 mm` protrusion!).
- **Dual-View Animation (3/4 Mounted ISO + Top-Down Plan View):**
  - Right panel looks straight down into the oil cooler & restrictor so the `0°` full-open vs `90°` `93.2%`-closed Ch1+Ch2 coverage is directly visible.
- **Prior Revisions Preserved in Git:** `v3-cnc-baseline`, `v4-3dprint-m3m4`, `6aa5029` (Rev V6), `be0290f` (Rev V7), `6b5618c` (Rev V8), `9227355` (Rev V9), and `fcbc553` (Rev V10).

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **8-page Rev V11 Engineering Drawing Package: Exploded View (`M1`–`M10` / `B1`–`B10` Callouts + MR-1/Rivet Tolerances), Simplified Low-Profile Mounted & Top-Down Views, MR-1 CNC & Riveting Guide, Verified BOM + MAC's Hardware (Fargo, ND), & Dimensioned Shop Drawings (Sheets 5–8)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler w/ Caliper-Measured `48.76`/`58.23 mm` Baffles + Rev V11 Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **10 bed-oriented flat STLs** for optional Bambu P1S cowling fit-up testing |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V11 generator & exhaustive 9-angle all-pairs 3D boolean interference + zero-protrusion verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 8-page Rev V11 engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized Rev V11 dual-view animation (Left: 3/4 Mounted ISO, Right: Top-Down Into Restrictor — `0°` Open ↔ `90°` `93.2%` Closed) |
