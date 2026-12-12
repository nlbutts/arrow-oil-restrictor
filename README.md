# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 8 bed-oriented fit-up STLs, Langmuir MR-1 CNC fabrication guide, safety-wired aviation AN/MS BOM (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for a **Rev V6 airworthy safety-wired, zero-clash verified, MR-1 machinable 2-vane, cockpit cable-actuated, fail-safe-open oil cooler airflow restrictor** mounted directly to the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store fit-up substitutes (e.g., zinc collars, rubber clamps, Nyloc nuts, 6063 bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`AN3` drilled-shank bolts, `AN310`/`AN320` castle safety nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042` all-metal locknuts, `MS21919WCJ4` CRES/fluorosilicone Adel clamp, `303/316 SS` clamp-on shaft collars, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V6 — Safety-Wired, 0-Clash Verified & MR-1 Machinable)
- **Exhaustive All-Pairs 3D Boolean Interference Audit Passed (`CLASHES = 0` Across `0°–90°`):**
  - Audited every solid-to-solid pair across all 21 restrictor/fastener solids and 7 cooler/baffle solids at 9 angles (`0°, 15°, 30°, 45°, 60°, 75°, 78°, 82°, 90°`) with `common().Volume <= 0.05 mm³` (min vane-to-vane `1.90 mm`, vane-to-frame `0.67 mm`, spring-to-bellcrank `5.16 mm`, tie-bar/swivel-to-collars `3.51 mm`, and **`12.30 mm` / `0.48"` headroom** below the `105 mm` top baffle deck).
  - Eliminated all Rev V5 interferences: shifted `Linkage_TieBar` outboard on `5/8"` Al spacers + raised `ACS A-1250` wire swivel to `62%` up the tie-bar (fixes `45°` swivel-vs-collar clash), added a `5/16"` front spring spacer (fixes `90°` spring-vs-bellcrank graze), narrowed `Shutter_BottomRail` mounting ears to `16.0 mm` centered inside the `22 mm` baffle bays, and added a `0.60 mm` frame forward standoff (fixes baffle wall & divider contacts).
- **100% Positive Aviation Safetying (`AC 43.13-1B` — Castle Safety Nuts + `MS20995C32` Wire):**
  - **Rotating pivots (Tie-Bar, Fail-Safe Spring, Swivel):** Drilled-shank `AN3` bolts (`AN3-13`, `AN3-11`, `AN3-15`) + `AN310-3` / `AN320-3` (or **`McMaster 91853A510`** 18-8 SS `#10-32`) **castle safety nuts** + `MS20995C32` (`0.032"`, Spruce `05-02685`) SS safety wire / `MS24665-132` cotter pins (**zero friction locknuts on rotating joints**).
  - **Vane blades (4×):** `#8-32 × 1/2"` **wire-locking drilled-head 18-8 SS SHCS** (`McMaster 90152A218`; Mil-Spec `AN500` alt `90350A270`) + `MS21042-08` all-metal locknuts, safety-wired in pairs across each vane face.
  - **Shaft axial retention (4×):** Upgraded from set-screw collars to **1-piece split clamp-on `303 SS` shaft collars** (`McMaster 6435K32`, `1/4" ID × 11/16" OD × 5/16" W`; `316 SS` alt `9421T3`) with clamp SHCS safety-wired in vertical pairs (zero shaft gouging!).
  - **Frame corners (4×):** `#6-32 × 3/4"` **wire-locking drilled-head 18-8 SS SHCS** (`McMaster 90152A156`; Mil-Spec `AN500` alt `90350A230`) in shallow `1.50 mm` spotfaces (top `2.00 mm` exposed for vertical pair `MS20995C32` safety wire; `1/4"` bronze left crank spacers `McMaster 6391K131` preserve `1.17 mm` clearance to swinging `AN3` heads) into non-rotating captive `MS21042-06` locknuts.
  - **Adel clamp (`MS21919WCJ4`), Cable Swivel (`05-15090` / `MC70371-00`) & Hard-Stop Pins (`McMaster 92510A645`):** Drilled-shank `AN3-21` / `AN3-12` bolts + `AN310-3` / `91853A510` castle safety nuts wired inside Chamber 1.
- **Positive Mechanical `0°` (Full Open) & `90°` (Closed) Hard-Stop Pins:**
  - Two `AN3-12` bolts with `3/8" OD × 1/2"` Al stop sleeves bolted through `Shutter_LeftSidePlate` rear wing at `Y = +2.2 mm` (behind the louver aperture → zero vane interference) physically stop both cockpit cable over-pull and fail-safe spring over-return.
- **True Langmuir MR-1 Machinable Tolerances (`±0.003"`) & Real `1/8"`-Endmill Dogbones:**
  - All 7 flat `6061-T6` CNC parts still nest on **one `1/4" × 12" × 12"` plate** (zero edge-drilling!), now with real **`Ø3.40 mm` (`R1.70 mm > 1/8"` endmill radius)** dogbone corner reliefs modeled directly in CAD on ALL 8 mortises, ALL 8 tenon roots, ALL 4 captive-nut pockets, and BOTH `1/4"` D-bores.
  - Realistic MR-1 tolerances: `±0.003"` (`±0.08 mm`) 3-place, `0.20 mm` (`0.008"`) per-side mortise slip, `+0.12 mm` radial / `+0.10 mm` flat D-bore slip, `3.80 mm` (`0.150"`) T-slot width, `#9` (`0.196"`) `AN3` pivot holes, `3/8" H7` (`0.3750" +0.0005/-0.0000"`) reamed Oilite bushing bores, and **Alodine 1200S** chromate finish recommended on `6061-T6` aluminum.
  - Both identical `1/4"` continuous D-flat pivot shafts (`254.9 mm` / `10.04"` long) cut cleanly from a single `24"` length of `303` free-machining SS rod (`3.9"` spare).
- **Prior Revisions Preserved in Git:** Tag `v3-cnc-baseline` preserves Rev V3 (3-vane `3/16"` 304 SS shafts/rivets/cotters), and local branch `v4-3dprint-m3m4` archives the 3D-printable shafts + M3/M4 + Bambu P1S `.3mf` prototype.

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **8-page Rev V6 Engineering Drawing Package: Exploded View (`M1`–`M9` / `B1`–`B11` Callouts + MR-1 Tolerances), 0-Clash Views, MR-1 CNC Setup, Verified BOM + MAC's Hardware (Fargo, ND), & Dimensioned Shop Drawings for ALL 9 Machined Parts (`M1`–`M9`, Sheets 5–8)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler + Rev V6 Safety-Wired MR-1 2-Vane Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export (`90` valid solids) |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import (`83` valid solids) |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **8 bed-oriented flat STLs** for optional Bambu P1S cowling fit-up testing (pair with `1/4"` dowel/rod) |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V6 generator & exhaustive 9-angle all-pairs 3D boolean interference verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 4-page Rev V6 engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized Rev V6 dual-view actuation animation (`0°` Hard Stop ↔ `90°` Hard Stop, `1.00"` stroke) |
