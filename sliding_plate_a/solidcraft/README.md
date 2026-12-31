# Native Parametric SolidCraft CAD Project — `sliding_plate_a` (Rev S6)

Complete native parametric **SolidCraft** design for the **1977 Piper Turbo Arrow III (`PA-28R-201T` / `TSIO-360`) Rev S6 Compact-Ch3 `+X` Sliding-Gate Oil Cooler Restrictor**:
- **Unified Single-Piece Angle Bellcrank (`M5_Bellcrank_Angle`):** Combines the former `M5` drop tab and `M6` `90°` bellcrank into **ONE solid part** cut from standard **`1-1/2" × 1-1/2" × 1/8"` (`38.1 × 38.1 × 3.175 mm`) angle stock** (`6061-T6` aluminum angle such as McMaster `8982K22`, or mild/stainless angle iron) — eliminates the bellcrank mortise/tenon and TIG weld completely.
- **Single High-Mounted Fail-Safe Return Spring (`1×` `302 SS`, McMaster `7749N198`):** Dropped from 2 springs to 1 and raised `14.6 mm` up to **`Z = +0.50 mm`** (coil top at `+4.31 mm`, just `5.8 mm` beneath `M1`'s underside on a short `5/16"` spacer, `L = 1.37" → 2.36" < 2.56"` rated).
- **Minimized Outer-Chamber (Chamber 3) Footprint:**
  - **`M1_Fixed_Base_Plate` (`214.10 × 106.00 × 3.18 mm`):** Main body ends cleanly at `X = 154.0 mm` (right beside `Baffle_Divider2`), extending into Chamber 3 with **only two slim arms** (`14 mm` front spring finger + sleek angled rear Pivot/Adel arm), leaving the center and rear corners of Chamber 3 completely open.
  - **`M2_Sliding_Gate_Plate` (`179.60 × 98.00 × 3.18 mm`):** Right guide posts pulled inboard to `X = 142.0 mm` (`115.5 mm` wheelbase, `>75×` anti-bind margin) eliminating all Chamber 3 guide ears; compact `18 mm` Scotch-yoke drive tab ends at `X = 178.0 mm` (`7.0 mm` shorter overall).

![SolidCraft Rev S6 Animated Stroke](renders/solidcraft_stroke_animation.gif)

---

## Files

| File | Description |
| :--- | :--- |
| `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc` | **Master Rev S6 Assembly** — links `M1`–`M5` & `TSIO360_Oil_Cooler_Ref`, includes hardware + single high spring, grounded frame, live `Gate_X_Slide` slider (`0–16.0 mm`), live `Bellcrank_Pivot` revolute (`0–42.65°`), kinematic `motion_link`, and built-in `Restrictor_Stroke` motion study (**0 collisions across all 37 poses**). |
| `parts/M1_Fixed_Base_Plate.sc` | Native parametric `M1` (`214.10 × 106.00 × 3.18 mm`) — compact Ch1+Ch2 base + 2 slim Ch3 arms, 4 air slots, 4 mortise slots (`3.35 mm`), `7×` `100°` countersunk `#9` holes, `0.40 mm` bevels, print face set. |
| `parts/M2_Sliding_Gate_Plate.sc` | Native parametric `M2` (`179.60 × 98.00 × 3.18 mm`) — zero Ch3 guide ears, compact `18 mm` Scotch-yoke tab, 4 air slots, 4 horizontal X-guide slots (`9.72 / 10.50 mm`), vertical Scotch-yoke slot, print face set. |
| `parts/M3_Front_Mount_Plate.sc` | Native parametric `M3` (`132.00 × 3.18 × 40.92 mm`) — exact `3.000"` (`76.20 mm`) bolt pitch slots, Div1 notch, `2×` `13.0 × 2.80 mm` top tenons, print face set. |
| `parts/M4_Rear_CoreSupport_Plate.sc` | Native parametric `M4` (`127.20 × 3.17 × 61.69 mm`) — centered **`2.000"` (`50.80 mm`) wide legs in Ch1 & Ch2** resting flush at `Z = -48.76 mm`, wide `25.6 mm` Div1 arch w/ CNC **`R4.0` inner arch fillets**, **`R1.60` tenon root fillets** (`1/8"` EM friendly, `0` interference with `M1`), **`R2.0` outer fillets**, & **`R0.80` tenon tip fillets**, print face set. |
| `parts/M5_Bellcrank_Angle.sc` | Native parametric **unified 1-piece `M5`** (`38.10 × 35.70 × 30.44 mm`) cut from `1-1/2" × 1-1/2" × 1/8"` angle stock — `Ø9.625 mm` PTFE pivot bore, `#9` drive hole (`R = 22.0`), `#9` cable swivel hole (`Z = -14.10`), and `#9` single high spring hole (`Z = +0.50`), print face set. |
| `parts/FitUp_B1B3_B2_Hardware.sc` | Native parametric 3D-printable static fit-up combined `B1+B3` guide/pivot (`5×`), combined `B1+B3` Scotch-yoke roller (`1×`), and `B2` top flat washer (`5×`), all with print faces set. |
| `parts/TSIO360_Oil_Cooler_Ref.sc` | Native parametric caliper-verified 3-chamber `TSIO-360` oil cooler & baffle reference (`48.76 mm` Div1, `58.23 mm` Div2, `3.000"` front bolt holes, semi-transparent firewall w/ Ch3 cable exit). |
| `stl_3d_print/` | Bed-oriented (`lay_on_print_faces=true`) 3D-print STLs exported directly from SolidCraft for `M1`–`M5` and `FitUp_B1B3_B2_Hardware`. |
| `renders/` | High-res GPU renders (`solidcraft_iso_mounted.png`, `solidcraft_ch3_closeup.png`, `solidcraft_top_open.png`, `solidcraft_top_closed.png`) & `solidcraft_stroke_animation.gif`. |
| `build_solidcraft_project.py` | Reproducible Python generator + automated SolidCraft verification suite (bounding boxes, DOF/conflicts, `0 → 8 → 16 mm` drive check, 37-pose `motion.interference` audit, STL exports, & GPU renders). |

---

## Using in SolidCraft Desktop
1. **Open / Reload Assembly:** Open `Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc` in SolidCraft Desktop (if it was already open from Rev S5, close and reopen it to load Rev S6).
2. **Actuate the Mechanism:** Drive **`Bellcrank_Pivot`** (`0°` Full Open → `42.65°` Min Flow) or play the **`Restrictor_Stroke`** motion study.
3. **Rebuild & Re-Verify from CLI:**
   ```bash
   python3 build_solidcraft_project.py
   ```
