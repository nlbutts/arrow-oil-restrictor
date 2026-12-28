# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictors

Parametric FreeCAD 1.1 CAD, STEP exports, 3D-printable Bambu P1S fit-up STLs, turnkey **Langmuir MR-1 CNC CAM + CutControl `.nc` G-code suites**, dimensioned engineering drawing packages (with **McMaster-Carr**, **Aircraft Spruce**, and **MAC's Hardware — Fargo, ND** cross-references), and synchronized dual-view animations for **two interchangeable cockpit cable-actuated oil cooler airflow restrictor architectures** engineered directly from engine-bay caliper measurements on the Continental `TSIO-360` 3-chamber oil cooler shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store substitutes (pop rivets, nylon bushings, zinc collars, rubber clamps, 6063 angle/bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4` solid rivets, `500°F` virgin PTFE, `AN3`/`MS24694-S` fasteners, `AN310`/`AN320` castle nuts, `MS20995C32` `0.032"` SS safety wire, `MS21919WCJ4` Adel clamp, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

---

## Two Top-Level Designs — Side-by-Side Comparison

Both designs bolt directly to the exact **`3.000"` (`76.20 mm`) `Baffle_FrontCylinderWall` mounting holes**, rest flush on `OilCooler_Core`'s solid aluminum header (`Y = +48.76 mm`), cover Chambers 1 & 2 while leaving Chamber 3 clear of the orange spark-plug harness, use the **exact same `PTFE_Bowden_Cable_Ref` Ch3 firewall exit** (`X = 210.20, Y = +14.10, Z = 92.50 → 105.0 mm`), and pass exhaustive all-pairs 3D boolean interference audits (`CLASHES = 0`).

| Feature | [`lourve_a/`](lourve_a/) (Rev V12+ Counter-Rotating Louvers) | [`sliding_plate_a/`](sliding_plate_a/) (Rev S5 Flat `1/8"` `6061` Tab-Slot + TIG) |
| :--- | :--- | :--- |
| **Best Use Case** | **Year-round installation** (maximum summer airflow) | **Fewest parts / easiest single-sheet MR-1 build** (fall/winter/spring seasonal) |
| **Custom CNC Parts** | 12 custom parts (`6061-T6` + `303 SS` shafts + `H7` reaming) | **6 flat `1/8"` `6061-T6` plates from ONE single sheet** (**0 rivets**, 0 angles, 0 brake, 0 `1/4"` bar, 0 Op2 flips!) |
| **MR-1 CAM Suite** | 13 verified CutControl `.nc` files (`S1`, `S2`, `S3` setups) | **ONLY 3 verified CutControl `.nc` files** (1 single `1/8"×12"×16"` sheet, 3 cutters!) |
| **Mechanism & Kinematics** | Counter-rotating twin bomb-bay vanes (`0° ↔ ±90°`) via reversing rocker | **`+X`-axis sliding gate (`0 ↔ 16.0 mm`)** on `125.5 mm` PTFE guides + `90°` Scotch-yoke bellcrank tucked under `M1` (**`> 85×` anti-bind margin!**) |
| **Open / Closed Airflow** | **~85% total cooler open** (`83%` Ch1+Ch2) / **~28% total closed** (`~6%` Ch1+Ch2) | **41.8% total cooler open** (`40.8%` Ch1+Ch2 + `44.4%` Skel Ch3) / **11.8% total min floor** (`2.5 mm` uniform bleed + `29.4%` Skel Ch3 — **`>= 10%` guaranteed!**) |
| **Peak Height Above Div 2** | `22.9 mm` (`0.90"`) (`YMin = -32.33 mm`) | **`16.0 mm` (`0.63"`) (`YMin = -25.46 mm` — 30% slimmer!)** |
| **Fail-Safe Mode** | Dual-redundant aerodynamic self-opening + `302 SS` spring (`7749N198`) | **True N+1 Dual Parallel `302 SS` Return Springs (`2× 7749N198`)** — either spring alone snaps gate to `0.0 mm` FULL OPEN! |
| **Estimated Total Cost** | ~\$319 (incl. aviation Bowden cable) | **~\$236** (incl. aviation Bowden cable — single `1/8"` sheet, 0 rivets, 0 angles!) |
| **Engineering PDF** | [`lourve_a/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf`](lourve_a/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf) (9 pages) | [`sliding_plate_a/Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf`](sliding_plate_a/Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf) (7 pages) |
| **Animation** | [`lourve_a/oil_cooler_restrictor_animation.mp4`](lourve_a/oil_cooler_restrictor_animation.mp4) | [`sliding_plate_a/sliding_plate_restrictor_animation.mp4`](sliding_plate_a/sliding_plate_restrictor_animation.mp4) |

### Visual Previews

| [`lourve_a/`](lourve_a/) — Counter-Rotating Louvers (Rev V12+) | [`sliding_plate_a/`](sliding_plate_a/) — Zero-Rivet Flat `1/8"` `6061` Gate (Rev S5) |
| :---: | :---: |
| ![Louver Oil Cooler Restrictor Animation](lourve_a/oil_cooler_restrictor_animation.gif) | ![Sliding-Plate Oil Cooler Restrictor Animation](sliding_plate_a/sliding_plate_restrictor_animation.gif) |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`lourve_a/`](lourve_a/) | **Design A — Counter-Rotating Louver Restrictor (Rev V12+):** CAD, STEP, 12 fit-up STLs, 13-file MR-1 CAM suite, 9-page engineering PDF, and dual-view animation. |
| [`sliding_plate_a/`](sliding_plate_a/) | **Design B — Zero-Rivet Flat `1/8"` `6061-T6` Tab-and-Slot + TIG Sliding-Gate Restrictor (Rev S5):** Single-sheet 3-file MR-1 CAM, CAD, STEP, 6 fit-up STLs, 7-page PDF, and dual-view animation. |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Shared standalone reference model of the Continental `TSIO-360` oil cooler & caliper-measured 3-chamber baffle shroud (`3.000"` / `76.20 mm` front mounting bolt pitch). |
| `build_tsio360_oil_cooler.py` | Shared parametric FreeCAD generator for the `TSIO-360` oil cooler & baffle shroud. |
| `context/` | Engine-bay caliper reference photos used to establish exact baffle, divider, spark-plug-wire, and bolt-pitch geometry. |
