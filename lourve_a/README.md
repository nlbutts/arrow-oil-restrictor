# Counter-Rotating Louver Oil Cooler Restrictor — `lourve_a` (Rev V12+)

Parametric FreeCAD CAD, STEP, 12 bed-oriented fit-up STLs, **Langmuir MR-1 FreeCAD 1.1 CAM nest + 13 pro-grade CutControl `.nc` G-code programs** (spot-drilling, ramped entry, rough+finish passes, automated `0.75 mm × 45°` CNC chamfer bevels), **9-page engineering drawing, verified BOM & MR-1 CNC walkthrough PDF** (with **MAC's Hardware — Fargo, ND** cross-reference), and animation for the **Rev V12+ beveled-frame, counter-rotating self-opening (bomb-bay aerodynamic fail-safe + return spring), drop-down core-supported TopRail, ultra-low-profile 2-chamber, riveted corner-angle, safety-wired, zero-clash verified, cockpit cable-actuated louver restrictor** for the **1977 Piper Turbo Arrow III (`PA-28R-201T` / Continental `TSIO-360`)**.

> **Airworthiness Notice:** Any 3D-printed fit-up STLs or commercial hardware-store substitutes are strictly for static cowling clearance testing—never for engine-run or flight. Flight installation requires aviation-spec hardware (`MS20426AD4-9` solid rivets, `AN3` bolts, `MS24694-S` `100°` flush screws, `AN310`/`AN320` castle nuts, `MS20995C32` `0.032"` SS safety wire, `MS21042-08` locknuts, `MS21919WCJ4` Adel clamp, `303 SS` shaft collars, Alodined `6061-T6`) and FAA approval (Form 337 / DER) via your A&P/IA.

![Louver Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V12+)
- **Reversed `Louver_Vane_2` (`0° → -90°`) — Twin Bomb-Bay Aerodynamic Self-Opening + Fail-Safe Spring:**
  - Mirror-symmetric shafts (`Z = 21.40` & `72.60 mm`) carry opposing off-center drop-in blades covering **100% of cooling fin height (`Z = 10–85 mm`, ~94% Ch1+Ch2 closed / ~90% Ch1+Ch2 open year-round)**.
  - Downward ram air pushes both long (`24.70 mm`) inner flaps straight open (`0°`) if the cable breaks, backed by a `McMaster 7749N198` `302 SS` return spring.
- **Drop-Down Core-Supported `Shutter_TopRail` (`M1`), Exact `3.000"` (`76.20 mm`) `M2` Front Bolt Pitch & Beveled `M1`–`M4` Plates:**
  - `M1` curtains bear squarely across `139.0 mm` (`5.47"`) of `OilCooler_Core`'s solid top header (`Y = +48.76 mm`).
  - Every `M1`–`M4` plate carries `0.75 mm × 45°` edge bevels (`0.40 mm` on `M2` ears), `1.50 mm × 45°` corner chamfers, and `R3.50 mm` internal fillets.
- **Compact Reversing Rocker (`M6`) + Straight Non-Crossing Links (`M7a`/`M7b`) + Zero-Clash Verified:**
  - `YMin = -32.33 mm` (`0.90"` above Divider 2), exact Ch3 firewall cable exit (`X = 210.20, Y = +14.10, Z = 92.50 → 105.0 mm`), and `CLASHES = 0` across all 9 audited angles (`0°–90°`).

---

## Directory Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **9-page Rev V12+ Engineering Drawing Package, Verified BOM + MAC's Hardware (Fargo, ND), Shop Drawings (Sheets 5–8), & MR-1 Walkthrough (Sheet 9)** |
| `mr1_cam/` | FreeCAD 1.1 nested CAM (`MR1_S1_Plate_CAM.FCStd`), `mr1_cutcontrol_post.py`, `build_mr1_cam.py`, `mr1_s1_plate_nest.png`, and **13 verified CutControl `.nc` programs (`gcode/`)** |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` / `.step` | Complete FreeCAD 1.1 parametric assembly & full STEP export |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for CAM import |
| `stl_3d_print/` | **12 bed-oriented flat STLs** for Bambu P1S cowling fit-up testing |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD Rev V12+ generator & 9-angle all-pairs 3D boolean audit |
| `generate_engineering_pdf.py` | Script generating the 9-page engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized dual-view animation (3/4 Mounted ISO + Top-Down view) |
