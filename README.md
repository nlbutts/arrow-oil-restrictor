# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictors

Parametric FreeCAD 1.1 CAD, STEP exports, 3D-printable Bambu P1S fit-up STLs, turnkey **Langmuir MR-1 CNC CAM + CutControl `.nc` G-code suites**, dimensioned engineering drawing packages (with **McMaster-Carr**, **Aircraft Spruce**, and **MAC's Hardware — Fargo, ND** cross-references), and synchronized dual-view animations for **two interchangeable cockpit cable-actuated oil cooler airflow restrictor architectures** engineered directly from engine-bay caliper measurements on the Continental `TSIO-360` 3-chamber oil cooler shroud.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store substitutes (pop rivets, nylon bushings, zinc collars, rubber clamps, 6063 angle/bar) are strictly for static cowling clearance testing—never for engine-run or flight. Installing a machined metal flight article on a certificated aircraft requires aviation-spec hardware (`MS20426AD4` solid rivets, `500°F` virgin PTFE, `AN3`/`MS24694-S` fasteners, `AN310`/`AN320` castle nuts, `MS20995C32` `0.032"` SS safety wire, `MS21919WCJ4` Adel clamp, Alodined `6061-T6`) and appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

---

## Two Top-Level Designs — Side-by-Side Comparison

Both designs bolt directly to the exact **`3.000"` (`76.20 mm`) `Baffle_FrontCylinderWall` mounting holes**, rest flush on `OilCooler_Core`'s solid aluminum header (`Y = +48.76 mm`), cover Chambers 1 & 2 while leaving Chamber 3 clear of the orange spark-plug harness, use the **exact same `PTFE_Bowden_Cable_Ref` Ch3 firewall exit** (`X = 210.20, Y = +14.10, Z = 92.50 → 105.0 mm`), and pass exhaustive all-pairs 3D boolean interference audits (`CLASHES = 0`).

| Feature | [`lourve_a/`](lourve_a/) (Rev V12+ Counter-Rotating Louvers) | [`sliding_plate_a/`](sliding_plate_a/) (Rev S4 Anti-Bind `+X` Gate: Skel Ch3 + 2× Springs) |
| :--- | :--- | :--- |
| **Best Use Case** | **Year-round installation** (maximum summer airflow) | **Fewest parts / easiest MR-1 build** (fall/winter/spring seasonal) |
| **Custom CNC Parts** | 12 custom parts (`6061-T6` + `303 SS` shafts + `H7` reaming) | **ONLY 6 flat 2.5D `6061-T6` plates** (`0` `303 SS`, `0` shafts, `0` Op2 flips!) |
| **MR-1 CAM Suite** | 13 verified CutControl `.nc` files (`S1`, `S2`, `S3` setups) | **10 verified CutControl `.nc` files** (only 2 flat plate setups, 4 cutters!) |
| **Mechanism & Kinematics** | Counter-rotating twin bomb-bay vanes (`0° ↔ ±90°`) via reversing rocker | **`+X`-axis sliding gate (`0 ↔ 16.0 mm`)** on `125.5 mm` PTFE guides + `90°` Scotch-yoke bellcrank tucked under `M1` (**`> 85×` anti-bind margin!**) |
| **Open / Closed Airflow** | **~85% total cooler open** (`83%` Ch1+Ch2) / **~28% total closed** (`~6%` Ch1+Ch2) | **42.9% total cooler open** (`42.2%` Ch1+Ch2 + `44.7%` Skel Ch3) / **12.1% total min floor** (`2.5 mm` uniform bleed + `29.6%` Skel Ch3 — **`>= 10%` guaranteed!**) |
| **Peak Height Above Div 2** | `22.9 mm` (`0.90"`) (`YMin = -32.33 mm`) | **`16.0 mm` (`0.63"`) (`YMin = -25.46 mm` — 30% slimmer!)** |
| **Fail-Safe Mode** | Dual-redundant aerodynamic self-opening + `302 SS` spring (`7749N198`) | **True N+1 Dual Parallel `302 SS` Return Springs (`2× 7749N198`)** — either spring alone snaps gate to `0.0 mm` FULL OPEN! |
| **Estimated Total Cost** | ~\$319 (incl. aviation Bowden cable) | **~\$255** (incl. aviation Bowden cable; `7749N198` 5-pack covers both springs + 3 spares!) |
| **Engineering PDF** | [`lourve_a/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf`](lourve_a/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf) (9 pages) | [`sliding_plate_a/Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf`](sliding_plate_a/Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf) (7 pages) |
| **Animation** | [`lourve_a/oil_cooler_restrictor_animation.mp4`](lourve_a/oil_cooler_restrictor_animation.mp4) | [`sliding_plate_a/sliding_plate_restrictor_animation.mp4`](sliding_plate_a/sliding_plate_restrictor_animation.mp4) |

### Visual Previews

| [`lourve_a/`](lourve_a/) — Counter-Rotating Louvers (Rev V12+) | [`sliding_plate_a/`](sliding_plate_a/) — Anti-Bind `+X` Gate (Rev S4: Skel Ch3 + 2× Springs) |
| :---: | :---: |
| ![Louver Oil Cooler Restrictor Animation](lourve_a/oil_cooler_restrictor_animation.gif) | ![Sliding-Plate Oil Cooler Restrictor Animation](sliding_plate_a/sliding_plate_restrictor_animation.gif) |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`lourve_a/`](lourve_a/) | **Design A — Counter-Rotating Louver Restrictor (Rev V12+):** CAD, STEP, 12 fit-up STLs, 13-file MR-1 CAM suite, 9-page engineering PDF, and dual-view animation. |
| [`sliding_plate_a/`](sliding_plate_a/) | **Design B — Anti-Bind `+X` Sliding-Gate Restrictor (Rev S4: Skeletonized Ch3, `>= 10%` Min Flow & Dual Springs):** CAD, STEP, 6 fit-up STLs, 10-file MR-1 CAM suite, 7-page engineering PDF, and dual-view animation. |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Shared standalone reference model of the Continental `TSIO-360` oil cooler & caliper-measured 3-chamber baffle shroud (`3.000"` / `76.20 mm` front mounting bolt pitch). |
| `build_tsio360_oil_cooler.py` | Shared parametric FreeCAD generator for the `TSIO-360` oil cooler & baffle shroud. |
| `context/` | Engine-bay caliper reference photos used to establish exact baffle, divider, spark-plug-wire, and bolt-pitch geometry. |
