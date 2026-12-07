# 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360) Oil Cooler Airflow Restrictor

Parametric FreeCAD CAD, STEP, 3D-print fit-up STLs, Langmuir MR-1 CNC fabrication guide, BOM, and animation for a **cockpit cable-actuated, fail-safe-open 3-vane louver oil cooler airflow restrictor** mounted directly to the Continental TSIO-360 3-chamber oil cooler baffle shroud.

> **Airworthiness Notice:** 3D-printed STLs are strictly for static cowling fit-up testing—never for engine-run or flight. Installing a metal flight article on a certificated aircraft requires appropriate FAA approval (e.g., Form 337 Field Approval with DER data / STC / PMA) through your A&P/IA.

![Oil Cooler Restrictor Animation](oil_cooler_restrictor_animation.gif)

---

## Key Design Highlights (Rev V3)
- **Low-Profile Vertical Envelope:** `91.35 mm` (`3.60"`) total height—flush with the top of the Continental `646880` / Aero-Classics `8000934` oil cooler core, leaving **`13.65 mm` (`0.54"`) headroom** below the `105 mm` top baffle deck.
- **Compact Forward Projection:** `28.0 mm` (`1.10"`) ahead of the existing 3-chamber baffle shroud front lip (`Y = 0`), with all 3 louver vanes staying 100% inside the housing across `0°–90°`.
- **Langmuir MR-1 Friendly (100% Flat 2.5D XY Frame):** Interlocking mortise-and-tenon + T-slot captive-nut joints at all 4 corners using horizontal `#6-32` SS SHCS into flush `MS21042-06` all-metal locknuts (zero edge-tapping, zero vertical bolt clearance).
- **Throttle-Body Flat Louver Vanes:** Standard `1.00" × 0.063"` `6061-T6` or `304 SS` flat bar riveted (`3/32"` `MS20426` flush SS rivets) onto milled flats on `3/16"` `304 SS` shafts—zero 3D CNC surfacing.
- **Positive Mechanical Retention:**
  - Right shaft ends: `AN960-10L` thin SS washers + `MS24665-132` SS cotter pins (`< 5 mm` protrusion clear of ignition leads).
  - Crank arms & master bellcrank: `1/4"` `6061-T6` keyed split pinch-clamp hubs (`#4-40` tangent pinch screw + `MS21042-04` locknut).
  - Fail-safe return spring: COTS `302 SS` crossover-loop extension spring mounted over `#8-32` SS bolts (`MS21042-08` locknuts)—snaps all 3 vanes to **`0°` FULL OPEN** if the cable breaks.
  - PTFE-lined control cable: 2-piece CNC split saddle pinch-clamp (`0.8 mm` crush-relief gap so the PTFE liner is never pinched).

---

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf` | **4-page Engineering Drawing & BOM Package** (19-balloon Exploded View, Detail Views, MR-1 CNC Feedstock Guide, full 21-line BOM & Vendor Directory) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd` | Complete FreeCAD 1.1 parametric assembly (Oil Cooler + V3 Restrictor + `Params` spreadsheet) |
| `Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step` | Full assembly STEP export (82 valid solids) |
| `Restrictor_CNC_Assembly.step` | Restrictor-only STEP export for MR-1 CAM import (75 valid solids) |
| `Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler.FCStd` / `.step` | Standalone reference model of the Continental TSIO-360 oil cooler & 3-chamber baffle shroud |
| `stl_3d_print/` | **10 bed-oriented STLs** ready for zero-support 3D-printed fit-up testing |
| `build_oil_cooler_restrictor.py` | Parametric FreeCAD generator & `0°/45°/90°` kinematic clearance verifier |
| `build_tsio360_oil_cooler.py` | Parametric FreeCAD generator for the TSIO-360 oil cooler & 3-chamber shroud |
| `generate_engineering_pdf.py` | Script used to generate the 4-page engineering PDF package |
| `oil_cooler_restrictor_animation.mp4` / `.gif` | Synchronized dual-view actuation animation (`0°` Full Open ↔ `90°` Closed) |
