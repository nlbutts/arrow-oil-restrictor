# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 10 bed-oriented fit-up STLs, Langmuir MR-1 CNC fabrication guide, **8-page engineering drawing & verified BOM package** (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for a **Rev V9 ultra-low-profile zero-protrusion 2-chamber drop-in, riveted corner-angle, safety-wired, zero-clash verified, MR-1 machinable, cockpit cable-actuated, fail-safe-open oil cooler airflow restrictor** engineered directly from engine-bay caliper measurements on the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store fit-up substitutes (e.g., pop rivets, zinc collars, rubber clamps, Nyloc nuts, 6063 bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4-9` / `AN426AD4-9` solid rivets, `AN3` drilled-shank bolts, `AN310`/`AN320` castle safety nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042-08` all-metal locknuts, `MS21919WCJ4` CRES/fluorosilicone Adel clamp, `303 SS` clamp-on shaft collars, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V9 — Ultra-Low-Profile Zero-Protrusion & Low Ch3 Cable)
- **Absolute Minimum Height (`0.90"` Above Div2 Rim) — ZERO Upper Ears or High Bolts:**
  - Removed all upper ears and protruding top bolts from `Shutter_RightSidePlate` (`M4`).
  - Slimmed the riveted `6061-T6` frame to **`7/8"` (`22.23 mm`) tall** (`Y = -32.33 .. -10.10 mm`), sitting `0.63 mm` above the taller `58.23 mm` Div2 rim. **Every solid in the entire assembly stays at or below `Y = -32.33 mm`** (peak height slashed nearly in half from `1.73"` in Rev V8 down to **`0.90"`** above Div2!).
- **All-Downward Ch3 Actuator & Low Firewall Cable Exit (`~2"` Below Div2 Rim):**
  - Covers **ONLY Innermost (Ch1) & Middle (Ch2)** chambers, leaving Outermost **Ch3 uncovered** for the orange spark plug wires.
  - **2× 100% identical D-bore cranks (`M5`)** hang downward into empty Ch3 space, driving a triangulated **drop-leg tie-bar (`M7`)** that keeps the monotonic pull stroke at an exact **`+25.46 mm` (`+1.00"`)** while placing the `B6` cable swivel and `MS21919WCJ4` Adel clamp (`B7a`) down at **`Y = +39.0 mm` (`1.91"` / `~2"` below the Div2 top rim)** — aimed straight in `+Z` through the existing Ch3 firewall hole!
  - Both compact `0°`/`90°` hard-stop pins (`B10`) and the `302 SS` fail-safe return spring (`B9a`, `McMaster 7749N198`) tuck neatly onto `M4`'s two downward tabs, leaving Ch3 center wide open and keeping all castle nuts facing the open `+X` side for easy wrenching and safety-wiring.
- **Off-Center "Drop-In" Split Louvers & 2-Bolt Front Cylinder-Side Mounting:**
  - Split blades (`M8a` Ch1 `74.71 mm` ×2, `M8b` Ch2 `62.00 mm` ×2) pivot off-center (`12.50 mm` upper / `25.60 mm` drop-in) so even through the full `0°–90°` corner arc they never rise above the `-32.33 mm` frame top plane while maintaining **`42.49 mm` (`1.67"`) clearance above the oil cooler fins**.
  - `M2` `Shutter_FrontRail` drops **2× stepped `3/32"` mounting ears** (`5.16 × 9.00 mm` slots) onto the two accessible front cylinder-side baffle bolts in Ch1 & Ch2.
- **Classic Riveted `6061-T6` Corner-Angle Frame (`ZERO` Mortises/Tenons) & 0-Clash Audit:**
  - 4× `3/4" × 3/4" × 1/8" × 7/8"` `6061-T6` corner angles (`M10`, Aircraft Spruce `03-47900-1`) + **16× solid `MS20426AD4-9` / `AN426AD4-9` flush rivets** (`B1`, `2.00D` edge, `3.00D` pitch).
  - **Exhaustive All-Pairs 3D Boolean Audit Passed (`CLASHES = 0` Across `0°–90°`):** min vane-to-vane `1.90 mm`, vane-to-frame `0.84 mm`, spring-to-crank `12.38 mm`, link-to-collar `4.51 mm`, link-to-rivet `5.80 mm`, fin clearance `42.49 mm`, and verified `YMin = -32.33 mm` (`0.00 mm` protrusion above frame top!).
- **Prior Revisions Preserved in Git:** `v3-cnc-baseline`, `v4-3dprint-m3m4`, `6aa5029` (Rev V6), `be0290f` (Rev V7), and `6b5618c` (Rev V8).

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **8-page Rev V9 Engineering Drawing Package: Exploded View (`M1`–`M10` / `B1`–`B11` Callouts + MR-1/Rivet Tolerances), Ultra-Low-Profile Mounted Views, MR-1 CNC & Riveting Guide, Verified BOM + MAC's Hardware (Fargo, ND), & Dimensioned Shop Drawings (Sheets 5–8)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler w/ Caliper-Measured `48.76`/`58.23 mm` Baffles + Rev V9 Zero-Protrusion Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **10 bed-oriented flat STLs** for optional Bambu P1S cowling fit-up testing |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V9 generator & exhaustive 9-angle all-pairs 3D boolean interference + zero-protrusion verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 8-page Rev V9 engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized Rev V9 dual-view actuation animation (`0°` Drop-In Open ↔ `90°` Closed Flat, `+1.00"` low Ch3 firewall pull stroke) |
