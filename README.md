# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 10 bed-oriented fit-up STLs, Langmuir MR-1 CNC fabrication guide, **8-page engineering drawing & verified BOM package** (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for a **Rev V8 2-chamber drop-in, riveted corner-angle, safety-wired, zero-clash verified, MR-1 machinable, cockpit cable-actuated, fail-safe-open oil cooler airflow restrictor** engineered directly from engine-bay caliper measurements on the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store fit-up substitutes (e.g., pop rivets, zinc collars, rubber clamps, Nyloc nuts, 6063 bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4-9` / `AN426AD4-9` solid rivets, `AN3` drilled-shank bolts, `AN310`/`AN320` castle safety nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042-08` all-metal locknuts, `MS21919WCJ4` CRES/fluorosilicone Adel clamp, `303 SS` clamp-on shaft collars, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V8 — 2-Chamber Drop-In Riveted Shutter & Ch3 Actuator)
- **Covers ONLY Innermost (Ch1) & Middle (Ch2) Chambers — Clears Orange Spark Plug Wires in Ch3:**
  - Shutter frame (`169.1 mm` / `6.66"` clear span) covers **Ch1 & Ch2 only**, leaving Outermost **Ch3 uncovered** so the orange Slick/Champion spark plug leads have unobstructed clearance.
  - All actuation hardware (bellcranks, tie-bar, `302 SS` fail-safe return spring, `0°`/`90°` hard-stop pins, and `MS21919WCJ4` Adel clamp) sits compactly over the **Ch3 (`+X`) side**, with the `1/4"` PTFE push-pull cable routing **straight in `+Z` through the existing round hole in the middle of the Ch3 firewall wall** (`+25.46 mm` / `+1.00"` pull stroke).
- **Off-Center "Drop-In" Split Louvers & Ultra-Slim `1.00"` (`25.4 mm`) Frame:**
  - Caliper-measured engine-bay baffle depths (`48.76 mm` Div1 Ch1/Ch2, `58.23 mm` Div2 Ch2/Ch3) allow the riveted frame to sit **only `25.4 mm` (`1.00"`) tall** (`0.63 mm` above the taller `58.23 mm` Div2 rim).
  - Split blades (`M8a` Ch1 `74.71 mm` ×2, `M8b` Ch2 `62.00 mm` ×2) clear `Baffle_Divider1` and pivot off-center (`15.50 mm` upper / `22.60 mm` lower drop-in) so at **`0°` Full Open** they stay flush with the frame top and swing down into the empty baffle cavity with **`46.07 mm` (`1.81"`) clearance above the oil cooler fins**.
- **2-Bolt Front Cylinder-Side Mounting (`Ch1` & `Ch2` Accessible Baffle Screws):**
  - `M2` `Shutter_FrontRail` includes **2× stepped `3/32"` mounting ears** with `5.16 × 9.00 mm` slots dropping down to bolt onto the two accessible front baffle bolts in Ch1 (`X = 11.4 mm`) and Ch2 (`X = 140.5 mm`).
- **Classic Riveted `6061-T6` Corner-Angle Frame (`ZERO` Mortises, Tenons, T-Slots, or `#6-32` Frame Bolts):**
  - All 4 frame plates (`M1`–`M4`) are cut **100% with a `1/4"` endmill** on a single `1/4" × 12" × 12"` `6061-T6` plate (`McMaster 9246K13`) and joined by **4× `3/4" × 3/4" × 1/8" × 1.00"` `6061-T6` corner angles** (`M10`, Aircraft Spruce `03-47900-1`) + **16× solid `MS20426AD4-9` / `AN426AD4-9` `100°` flush rivets** (`B1`, `≥ 2.02D` edge, `4.0D` pitch).
- **Exhaustive All-Pairs 3D Boolean Interference Audit Passed (`CLASHES = 0` Across `0°–90°`):**
  - Audited every solid-to-solid pair across all 23 restrictor/rivet/fastener solids and 7 cooler/baffle solids at 9 angles (`0°, 15°, 30°, 45°, 60°, 75°, 78°, 82°, 90°`) with `common().Volume <= 0.05 mm³`: min vane-to-vane `1.90 mm`, vane-to-frame `2.39 mm`, spring-to-bellcrank `5.15 mm`, tie-bar-to-collar `3.74 mm`, link-to-rivet `4.76 mm`, and **`46.07 mm` (`1.81"`) fin clearance**.
- **100% Positive Aviation Safetying (`AC 43.13-1B`):**
  - Rotating & mounted `AN3` joints use drilled-shank `AN3` bolts + `AN310-3`/`AN320-3` (or `McMaster 91853A510` 18-8 SS) castle nuts + `MS20995C32` (`0.032"`) SS safety wire (`B11`).
  - Split vanes (`B3`, **8×**) use `#8-32 × 1/2"` wire-locking drilled-head SS SHCS (`McMaster 90152A218`) + `MS21042-08` locknuts; shafts (`M9`, `2× 218.7 mm` / `8.61"` L from ONE `24"` `303 SS` rod `8984K974`) use `4×` 1-piece `303 SS` clamp-on collars (`McMaster 6435K32`).
- **Prior Revisions Preserved in Git:** `v3-cnc-baseline` (Rev V3 3-vane), `v4-3dprint-m3m4` (3D-printed shafts/M3-M4), `6aa5029` (Rev V6 mortise-and-tenon), and `be0290f` (Rev V7 3-chamber riveted).

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **8-page Rev V8 Engineering Drawing Package: Exploded View (`M1`–`M10` / `B1`–`B11` Callouts + MR-1/Rivet Tolerances), Engine-Bay Mounted Views, MR-1 CNC & Riveting Guide, Verified BOM + MAC's Hardware (Fargo, ND), & Dimensioned Shop Drawings for ALL 10 Machined Parts (`M1`–`M10`, Sheets 5–8)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler w/ Caliper-Measured `48.76`/`58.23 mm` Baffles + Rev V8 2-Chamber Drop-In Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **10 bed-oriented flat STLs** for optional Bambu P1S cowling fit-up testing (includes `Louver_Vane_Ch1_x2.stl`, `Louver_Vane_Ch2_x2.stl`, and `Corner_Angle_Bracket_x4.stl`) |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V8 generator & exhaustive 9-angle all-pairs 3D boolean interference verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 8-page Rev V8 engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized Rev V8 dual-view actuation animation (`0°` Drop-In Open ↔ `90°` Closed Flat, `+1.00"` Ch3 firewall pull stroke) |
