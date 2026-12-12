# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 9 bed-oriented fit-up STLs, Langmuir MR-1 CNC fabrication guide, **8-page engineering drawing & verified BOM package** (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for a **Rev V7 riveted corner-angle, safety-wired, zero-clash verified, MR-1 machinable 2-vane, cockpit cable-actuated, fail-safe-open oil cooler airflow restrictor** mounted directly to the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store fit-up substitutes (e.g., pop rivets, zinc collars, rubber clamps, Nyloc nuts, 6063 bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4-9` / `AN426AD4-9` solid rivets, `AN3` drilled-shank bolts, `AN310`/`AN320` castle safety nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042-08` all-metal locknuts, `MS21919WCJ4` CRES/fluorosilicone Adel clamp, `303 SS` clamp-on shaft collars, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V7 — Riveted Corner-Angle Aviation Frame & Verified BOM)
- **Classic Aviation Riveted `6061-T6` Corner-Angle Frame (`ZERO` Mortises, Tenons, T-Slots, or `#6-32` Frame Bolts!):**
  - All 4 frame plates (`M1` `Shutter_TopRail`, `M2` `Shutter_BottomRail`, `M3` `Shutter_LeftSidePlate`, `M4` `Shutter_RightSidePlate`) are dead-simple flat 2.5D rectangles/profiles cut **100% with a `1/4"` endmill** on a single `1/4" × 12" × 12"` `6061-T6` plate (`McMaster 9246K13`).
  - Joined by **4× identical `3/4" × 3/4" × 1/8"` `6061-T6` extruded corner angles** (`M10`, `38.0 mm` / `1.50"` long, Aircraft Spruce `03-47900-1`) and **16× solid `MS20426AD4-9` / `AN426AD4-9` (`1/8" × 9/16"`) `100°` flush `2117-T4` aluminum rivets** (`B1`).
  - **`AC 43.13-1B` Riveting Verified:** Flush `100°` heads sit on the **inner faces** of `M1`–`M4` (`0.042"` deep in `0.250"` plate → **zero protrusion inside the louver box**), bucked shop heads (`1.5D × 0.5D`) on the outer angle faces, **`2.02D–2.04D` edge distance (`≥ 2D`)**, **`6.0D` pitch (`19.0 mm`)**, **`3.0D` end distance (`9.5 mm`)**, and exact `3/8"` grip + `1.5D` = `9/16"` (`-9`) rivet length.
- **Exhaustive All-Pairs 3D Boolean Interference Audit Passed (`CLASHES = 0` Across `0°–90°`):**
  - Audited every solid-to-solid pair across all 22 restrictor/rivet/fastener solids and 7 cooler/baffle solids at 9 angles (`0°, 15°, 30°, 45°, 60°, 75°, 78°, 82°, 90°`) with `common().Volume <= 0.05 mm³`: min vane-to-vane `1.90 mm`, vane-to-frame `0.67 mm`, spring-to-bellcrank `5.16 mm`, tie-bar-to-collar `3.51 mm`, swinging `AN3`-heads-to-rivets `4.76 mm` (via `1/2"` bronze crank spacers `McMaster 6391K132`), and **`7.54 mm` (`0.30"`) headroom** below the `105 mm` top baffle deck.
- **100% Positive Aviation Safetying (`AC 43.13-1B`):**
  - **Rotating & mounted `AN3` joints (`B5a`, `B6`, `B7b`, `B9b`, `B10`):** Drilled-shank `AN3` bolts (`AN3-11/13/14/17/23`) + **`AN310-3` / `AN320-3`** (or **`McMaster 91853A510`** 18-8 SS `#10-32`) **castle safety nuts** + `MS20995C32` (`0.032"`, Spruce `05-02685`) SS safety wire / `MS24665-132` cotter pins.
  - **Vane blades (`B3`, 4×):** `#8-32 × 1/2"` **wire-locking drilled-head 18-8 SS SHCS** (`McMaster 90152A218`; Mil-Spec `AN500` alt `90350A270`) safety-wired in pairs across each vane + `MS21042-08` all-metal locknuts.
  - **Shaft axial retention (`B4a`, 4×):** **1-piece split clamp-on `303 SS` shaft collars** (`McMaster 6435K32`, `1/4" ID × 11/16" OD × 5/16" W`; `316 SS` alt `9421T3`) clearing the `3/4"` corner angles by `1.75 mm` in Z, clamp SHCS safety-wired in vertical pairs.
- **Positive Mechanical `0°` & `90°` Hard-Stop Pins (`B10`) & True MR-1 Tolerances (`±0.003"`):**
  - Two `AN3-14` bolts with `3/4"` Al sleeves (`McMaster 92510A647`) + castle nuts on `M3` rear wing (`2.05 mm` behind the `1.50"` corner angles → zero clash).
  - Only `M5`/`M6` `1/4"` D-bores need a `1/8"` endmill (with real `Ø3.40 mm` dogbones modeled in CAD); both identical `1/4"` `303 SS` pivot shafts (`261.2 mm` / `10.28"` long) cut from ONE `24"` rod (`McMaster 8984K974`, `3.4"` spare).
- **Prior Revisions Preserved in Git:** `v3-cnc-baseline` (Rev V3 3-vane), `v4-3dprint-m3m4` (3D-printed shafts/M3-M4), and `6aa5029` (Rev V6 mortise-and-tenon frame).

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **8-page Rev V7 Engineering Drawing Package: Exploded View (`M1`–`M10` / `B1`–`B11` Callouts + MR-1/Rivet Tolerances), 0-Clash Views, MR-1 CNC & Riveting Guide, Verified BOM + MAC's Hardware (Fargo, ND), & Dimensioned Shop Drawings for ALL 10 Machined Parts (`M1`–`M10`, Sheets 5–8)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler + Rev V7 Riveted MR-1 2-Vane Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export (`106` valid solids) |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import (`99` valid solids) |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **9 bed-oriented flat STLs** for optional Bambu P1S cowling fit-up testing (includes `Corner_Angle_Bracket_x4.stl`) |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V7 generator & exhaustive 9-angle all-pairs 3D boolean interference verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 8-page Rev V7 engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized Rev V7 dual-view actuation animation (`0°` Hard Stop ↔ `90°` Hard Stop, `1.00"` stroke) |
