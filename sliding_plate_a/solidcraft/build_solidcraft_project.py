#!/usr/bin/env python3
"""
Native Parametric SolidCraft CAD Project Generator & Automated Verification Suite
for the 1977 Piper Turbo Arrow III (PA-28R-201T / Continental TSIO-360)
Rev S7 MR-1 2-Op Workholding + Compact-Ch3 +X Sliding-Gate Restrictor:
  - 5x Airflow Slots on exact 1.000" (25.40 mm) X-pitch (factor of 2.000" MR-1 grid!):
      * Slot width = 13.50 mm (0.531"), height = 60.00 mm (2.362"), R3.50 corners.
      * 3x 1/4"-20 (Ø6.76 mm / 0.266") MR-1 Op-1 hold-down holes on EXACT 2.000" (50.80 mm)
        X-centers (X = 27.55, 78.35, 129.15 mm @ Y = 52.50 mm) inside Slots 1, 3 & 5!
      * Identical hold-down hole coordinates on BOTH M1 & M2 — Op 1 bolts inside future slots
        to machine entire outer profile/mortises/guides with ZERO tabs; Op 2 toe-clamps outside
        edges and cuts out the 5 airflow slots cleanly!
      * Compact +11.50 mm (0.453") stroke (2.0 mm uniform bleed on all 5 slots + open Ch3 >= 10% floor!)
        minimizes M2 intrusion into Chamber 3 even further!
  - M4_Rear_CoreSupport_Plate: 1.500" (38.10 mm) legs centered in Ch1 & Ch2 with symmetrically
    centered tenons (matching M1 rear mortises) + full CNC corner fillets (R4.0 arch, R1.60 tenon
    roots, R2.0 outer corners, R0.80 tenon tips) -> 0.000 mm^3 clash!
  - M5_Bellcrank_Angle: Unified single-piece 90° bellcrank + drop leg cut from 1-1/2" x 1-1/2" x 1/8"
    angle stock (R_drv = 20.0 mm, ±16.71° sweep).
  - Single High-Mounted 302 SS Return Spring (McMaster 7749N198) at Z = +0.50 mm (just 5.8 mm under M1!).
"""

import json
import math
import os
import subprocess
import sys

SC_CLI = "/home/nlbutts/.local/bin/solidcraft-cli"
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PARTS_DIR = os.path.join(THIS_DIR, "parts")
RENDERS_DIR = os.path.join(THIS_DIR, "renders")
STLS_DIR = os.path.join(THIS_DIR, "stl_3d_print")
SCRIPTS_TMP = os.path.join(THIS_DIR, "_scripts_tmp")

# Rev S7 Core Geometry Constants
T_PL = 3.175                  # 1/8" 6061-T6 sheet (M1-M4) & 1/8" angle thickness (M5)
ANGLE_LEG = 38.10             # 1-1/2" standard angle leg width (1-1/2" x 1-1/2" x 1/8")
TAB_H = 2.80                  # Recessed tenon height on M3 & M4 (0.375 mm below M1 top)
MSLOT_W = 3.35                # Precision slip-fit mortise width for M3 & M4
PTFE_GAP = 0.79               # 500°F virgin PTFE flange cushion (1/32")
PTFE_OD = 9.525               # 3/8" PTFE bushing OD
SP_LEN = 4.76                 # Rigid SS inner sleeve height (5x guide/pivot)
D_AN3 = 4.98                  # #9 clearance drill for #10-32 / AN3
D_HOLD_1420 = 6.76            # 0.266" (Letter H) clearance hole for 1/4"-20 MR-1 hold-down bolts
D_COND = 6.35                 # 1/4" PTFE Bowden cable conduit OD
D_BAFFLE = 48.76              # Caliper-verified Div1 height above fins
DIV2_H = 58.23                # Caliper-verified Div2 height above fins

# 5 Airflow Slots on EXACT 1.000" (25.40 mm) X-pitch (Slots 1, 3, 5 = exact 2.000" = 50.80 mm hold-down grid!)
SLOT_PITCH = 25.40            # 1.000" exact (factor of 2.000" MR-1 fixture grid!)
SLOT_W = 13.50                # 0.531" wide (easily clears 1/4"-20 SHCS & washer; 11.90 mm solid bar btw slots)
SLOT_Y0, SLOT_Y1 = 22.50, 82.50  # 60.00 mm (2.362") tall
HOLD_Y = 0.5 * (SLOT_Y0 + SLOT_Y1)  # 52.50 mm (single centered Y row for 3x 1/4"-20 bolts!)
SLOT_CENTERS_X = [78.35 + k * SLOT_PITCH for k in (-2, -1, 0, 1, 2)]  # [27.55, 52.95, 78.35, 103.75, 129.15]
HOLD_XS = [SLOT_CENTERS_X[0], SLOT_CENTERS_X[2], SLOT_CENTERS_X[4]]   # [27.55, 78.35, 129.15] -> EXACT 50.80 mm (2.000") pitch!
SLOT_XS = [(xc - 0.5 * SLOT_W, xc + 0.5 * SLOT_W) for xc in SLOT_CENTERS_X]
MAX_DX = 11.50                # 0.453" +X stroke -> leaves exact 2.00 mm uniform bleed on all 5 slots + open Ch3!

Z_M1_BOT = 10.125
Z_M1_TOP = Z_M1_BOT + T_PL        # +13.300
Z_M2_BOT = Z_M1_TOP + PTFE_GAP    # +14.090
Z_M2_TOP = Z_M2_BOT + T_PL        # +17.265
Z_SP_TOP = Z_M1_TOP + SP_LEN      # +18.060
Z_M5H_TOP = Z_M1_BOT - PTFE_GAP   # +9.335
Z_M5H_BOT = Z_M5H_TOP - T_PL      # +6.160

Y_M1_START = -2.50
Y_M1_END = 103.50
Y_M3_0, Y_M3_1 = 1.75, 1.75 + T_PL
Y_M4_0, Y_M4_1 = 86.40, 86.40 + T_PL
Y_M3_C = 0.5 * (Y_M3_0 + Y_M3_1)
Y_M4_C = 0.5 * (Y_M4_0 + Y_M4_1)

# M3 front tenons (aligned w/ 3.000" ears) & M4 rear tenons (symmetrically centered on 1.500" M4 legs!)
M3_TAB_XS = [(43.00, 56.00), (114.00, 127.00)]
M4_LEG_W = 38.10                  # 1.500" exact leg width in Ch1 & Ch2!
M4_CH1_C = 39.10                  # Center of Ch1 (0.00..78.20)
M4_CH2_C = 115.50                 # Center of Ch2 (79.80..151.20)
M4_CH1_X = (M4_CH1_C - 0.5 * M4_LEG_W, M4_CH1_C + 0.5 * M4_LEG_W)  # (20.05, 58.15)
M4_CH2_X = (M4_CH2_C - 0.5 * M4_LEG_W, M4_CH2_C + 0.5 * M4_LEG_W)  # (96.45, 134.55)
M4_TAB_XS = [(M4_CH1_C - 6.50, M4_CH1_C + 6.50), (M4_CH2_C - 6.50, M4_CH2_C + 6.50)]  # (32.60, 45.60) & (109.00, 122.00)

# Compact guide wheelbase: right guides @ X=140.00 -> M2 main body ends at X=150.50 (0 mm Ch3 protrusion when open!)
GUIDE_XS = [26.50, 140.00]        # 113.50 mm wheelbase vs 81.0 mm Y span (1.40:1 -> >75x anti-bind!)
GUIDE_YS = [14.50, 95.50]

# Unified M5_Bellcrank_Angle geometry (cut from 1-1/2" x 1-1/2" x 1/8" angle stock!)
X_M5_OUT = 30.60
X_M5_IN = X_M5_OUT - T_PL          # 27.425
R_DRV = 20.00                      # Compact Scotch-yoke drive radius (pairs cleanly w/ 11.50 mm stroke!)
R_CAB = X_M5_OUT + 2.85            # 33.45 mm from pivot to Piper wire swivel center
R_SPR_MOV = X_M5_OUT + 3.50        # 34.10 mm from pivot to single high spring hook!

# Fixed airplane cable exit & compact pivot / single-spring coordinates
X_CAB, Z_CAB = 210.20, -14.10
Y_ADEL, X_ADEL_BOLT = 92.50, 198.70
X_PIV = X_CAB - R_CAB              # 176.75 mm
Y_PIV = 66.00

# Single Fail-Safe Return Spring tucked right under M1!
Z_SPR = 0.50                       # Coil top = +4.31 mm (just 5.81 mm under M1!)
Y_M5_SPR_LOC = -9.50
X_SPR_FIX, Y_SPR_ANCHOR = 206.00, 10.00

ALPHA0_RAD = math.asin(-0.5 * MAX_DX / R_DRV)  # -16.709 deg at dx = 0 (Full Open)
ALPHA0_DEG = math.degrees(ALPHA0_RAD)
TOTAL_SWING_DEG = 2.0 * abs(ALPHA0_DEG)        # +33.418 deg sweep (Open -> Min Flow)


def _cmd(cid, **params):
    return {"command": cid, "params": params}


def run_sc_script(script_name, commands, save_path=None, extra_args=None):
    os.makedirs(SCRIPTS_TMP, exist_ok=True)
    sp = os.path.join(SCRIPTS_TMP, f"{script_name}.json")
    jp = os.path.join(SCRIPTS_TMP, f"{script_name}_out.json")
    with open(sp, "w") as f:
        json.dump({"commands": commands}, f, indent=2)
    args = [SC_CLI, "run", sp, "--results", "--json-out", jp]
    if save_path:
        args += ["--save", save_path]
    if extra_args:
        args += extra_args
    proc = subprocess.run(args, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"!! SolidCraft FAILED on {script_name} (rc={proc.returncode}):")
        print("STDOUT:", proc.stdout[-2500:])
        print("STDERR:", proc.stderr[-2500:])
        sys.exit(1)
    if proc.stderr.strip():
        for ln in proc.stderr.splitlines():
            if "warn" in ln.lower() or "error" in ln.lower() or "fail" in ln.lower():
                print(f"  [stderr:{script_name}] {ln}")
    with open(jp) as f:
        return json.load(f)


def eval_sc_design(sc_path):
    proc = subprocess.run([SC_CLI, "eval", sc_path], capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"!! SolidCraft eval FAILED on {sc_path}:\n{proc.stderr}")
        sys.exit(1)
    return json.loads(proc.stdout)


def _check_bbox(measured_body, expected_size, tol=0.25, label=""):
    bb = measured_body["bbox"]
    sx = bb["max"][0] - bb["min"][0]
    sy = bb["max"][1] - bb["min"][1]
    sz = bb["max"][2] - bb["min"][2]
    ex, ey, ez = expected_size
    ok = (abs(sx - ex) <= tol and abs(sy - ey) <= tol and abs(sz - ez) <= tol)
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {label:32s} | bbox=({sx:6.2f}, {sy:6.2f}, {sz:5.2f}) vs exp=({ex:6.2f}, {ey:6.2f}, {ez:5.2f}) mm | faces={measured_body['faces']}")
    if not ok:
        raise AssertionError(f"BBox mismatch on {label}: got ({sx:.2f},{sy:.2f},{sz:.2f}), expected ({ex:.2f},{ey:.2f},{ez:.2f})")


# ==============================================================================
# PART M1: Compact Fixed_Base_Plate (5 Slots @ 1" Pitch + 2" Op-1 Hold-Down Grid!)
# ==============================================================================
def build_m1():
    m1_pts = [
        [-1.60, Y_M1_START],
        [154.00, Y_M1_START],
        [154.00, 3.00],
        [212.50, 3.00],       # Slim front finger for single high spring post @ (206.0, 10.0)
        [212.50, 17.00],
        [154.00, 17.00],
        [154.00, 58.00],
        [184.50, 58.00],      # Compact Pivot boss @ (176.75, 66.00)
        [206.00, 85.00],      # Angled rib up to Adel pad @ (198.70, 92.50)
        [206.00, 100.00],
        [191.00, 100.00],
        [173.00, 76.00],
        [154.00, 76.00],
        [154.00, Y_M1_END],
        [-1.60, Y_M1_END],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M1", "description": "Fixed_Base_Plate (Rev S7: 5x 1\"-Pitch Slots + 2\" MR-1 Op-1 Hold-Downs)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm", comment="1/8 in 6061-T6 sheet"),
        _cmd("parameters.add", name="SlotPitchX", expression="1 in", comment="1.000 in (25.40 mm) slot pitch = 1/2 of 2.000 in MR-1 grid"),
        _cmd("parameters.add", name="HoldDownPitchX", expression="2 in", comment="2.000 in (50.80 mm) MR-1 fixture hold-down pitch (Slots 1, 3, 5)"),
        _cmd("parameters.add", name="HoldDownDia", expression=f"{D_HOLD_1420} mm", comment="1/4-20 clearance hole (0.266 in) for MR-1 Op-1"),
        _cmd("parameters.add", name="MortiseSlotWidth", expression=f"{MSLOT_W} mm", comment="3.35 mm slip fit mortise"),
        _cmd("parameters.add", name="AN3PivotDia", expression=f"{D_AN3} mm", comment="#9 drill for #10-32"),
        # 1. Compact outer profile (Op-1 perimeter)
        _cmd("sketch.create", plane="XY", offset=Z_M1_BOT, name="M1_Outline"),
        _cmd("sketch.line", points=m1_pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_Outline", distance="SlidePlateThick", operation="new", body_name="M1_Fixed_Base_Plate", name="M1_Plate"),
        _cmd("solid.fillet", edges=[
            [154.0, 17.0, Z_M1_BOT + 1.5], [154.0, 58.0, Z_M1_BOT + 1.5], [154.0, 76.0, Z_M1_BOT + 1.5],
        ], radius=4.0, body="M1_Fixed_Base_Plate", name="M1_InnerFillets"),
        _cmd("solid.fillet", edges=[
            [212.5, 3.0, Z_M1_BOT + 1.5], [212.5, 17.0, Z_M1_BOT + 1.5],
            [206.0, 100.0, Z_M1_BOT + 1.5], [191.0, 100.0, Z_M1_BOT + 1.5],
        ], radius=5.0, body="M1_Fixed_Base_Plate", name="M1_ArmTipFillets"),
        _cmd("solid.fillet", edges=[
            [-1.60, Y_M1_START, Z_M1_BOT + 1.5], [-1.60, Y_M1_END, Z_M1_BOT + 1.5],
            [154.0, Y_M1_START, Z_M1_BOT + 1.5], [154.0, Y_M1_END, Z_M1_BOT + 1.5],
        ], radius=1.5, body="M1_Fixed_Base_Plate", name="M1_CornerFillets"),
        # 2. Cut 4x relieved mortise slots (front M3 @ 43..56 & 114..127; rear M4 symmetrically centered @ 32.6..45.6 & 109..122!)
        _cmd("sketch.create", plane="XY", offset=Z_M1_TOP, name="M1_Mortises"),
    ]
    for tx0, tx1 in M3_TAB_XS:
        cmds.append(_cmd("sketch.slot.center_to_center", p0=[tx0 - 1.20, Y_M3_C], p1=[tx1 + 1.20, Y_M3_C], width="MortiseSlotWidth"))
    for tx0, tx1 in M4_TAB_XS:
        cmds.append(_cmd("sketch.slot.center_to_center", p0=[tx0 - 1.20, Y_M4_C], p1=[tx1 + 1.20, Y_M4_C], width="MortiseSlotWidth"))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_Mortises", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M1_Fixed_Base_Plate"], name="M1_Mortises_Cut"),
        _cmd("solid.chamfer", edges=[[75.0, Y_M1_START, Z_M1_TOP], [75.0, Y_M1_START, Z_M1_BOT]], distance=0.40, body="M1_Fixed_Base_Plate", name="M1_EdgeBevel"),
    ]
    # 3. Cut 4x bottom-countersunk #9 guide holes (X = 26.5 & 140.0) & 3x top-countersunk Ch3 holes
    for idx, (gx, gy) in enumerate([(gx, gy) for gx in GUIDE_XS for gy in GUIDE_YS], start=1):
        cmds.append(_cmd("solid.hole",
                         position=[gx, gy, Z_M1_BOT], direction=[0, 0, 1],
                         diameter="AN3PivotDia", type="countersink", cs_diameter=9.60, cs_angle=100,
                         targets=["M1_Fixed_Base_Plate"], name=f"M1_GuideHole_{idx}"))
    for nm, hx, hy in [("Pivot", X_PIV, Y_PIV), ("Spring", X_SPR_FIX, Y_SPR_ANCHOR), ("Adel", X_ADEL_BOLT, Y_ADEL)]:
        cmds.append(_cmd("solid.hole",
                         position=[hx, hy, Z_M1_TOP], direction=[0, 0, -1],
                         diameter="AN3PivotDia", type="countersink", cs_diameter=9.60, cs_angle=100,
                         targets=["M1_Fixed_Base_Plate"], name=f"M1_Ch3Hole_{nm}"))
    # 4. OP-1 MR-1 HOLD-DOWN HOLES (3x 1/4"-20 @ exact 2.000" centers inside future Slots 1, 3, 5!)
    #    Suppress "M1_AirSlots_Cut" (or roll timeline here) to export/inspect the exact Op-1 blank!
    for hi, hx in enumerate(HOLD_XS, start=1):
        cmds.append(_cmd("solid.hole",
                         position=[hx, HOLD_Y, Z_M1_TOP], direction=[0, 0, -1],
                         diameter="HoldDownDia", targets=["M1_Fixed_Base_Plate"],
                         name=f"M1_Op1_HoldDown_{hi}"))
    # 5. OP-2 AIRFLOW SLOTS (5x 13.50 x 60.00 mm @ exact 1.000" X-pitch -> cleanly removes Op-1 hold-down holes!)
    cmds.append(_cmd("sketch.create", plane="XY", offset=Z_M1_TOP, name="M1_Op2_AirSlots"))
    for sx0, sx1 in SLOT_XS:
        cmds.append(_cmd("sketch.rectangle.rounded", p0=[sx0, SLOT_Y0], p1=[sx1, SLOT_Y1], radius=3.50))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_Op2_AirSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M1_Fixed_Base_Plate"], name="M1_Op2_AirSlots_Cut"),
        _cmd("appearance.assign", bodies=["M1_Fixed_Base_Plate"], color="#3d80c7", opacity=1, pbr={"metallic": 0.72, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M1_Fixed_Base_Plate", point=[5.0, 5.0, Z_M1_BOT]),
    ]
    out = os.path.join(PARTS_DIR, "M1_Fixed_Base_Plate.sc")
    run_sc_script("build_m1", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (214.10, 106.00, T_PL), label="M1_Fixed_Base_Plate")
    return out


# ==============================================================================
# PART M2: Compact Sliding_Gate_Plate (5 Slots @ 1" Pitch + Same 2" Hold-Downs + 11.5 mm Stroke!)
# ==============================================================================
def build_m2():
    # Main body ends at X = 150.50 mm (0 mm protrusion past Div2 @ 151.20 when open!)
    # Compact Scotch-yoke drive tab ends at X = 180.00 mm (centered on yoke slot @ X = 171.00, Y = 45.1..47.1!)
    y0, y1 = 5.50, 103.50
    x_body_max = 150.50
    x_yoke_max = 180.00
    y_drv_open = Y_PIV - R_DRV * math.cos(ALPHA0_RAD)   # 46.844 mm at dx=0 (moves down to 46.00 at mid-stroke!)
    y_drv_mid = Y_PIV - R_DRV                           # 46.000 mm at dx=5.75
    x_yoke_slot = X_PIV - 0.5 * MAX_DX                  # 171.000 mm

    pts = [
        [-1.60, y0], [x_body_max, y0],
        [x_body_max, 37.00], [x_yoke_max, 37.00],
        [x_yoke_max, 55.00], [x_body_max, 55.00],
        [x_body_max, y1], [-1.60, y1],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M2", "description": "Sliding_Gate_Plate (Rev S7: 5x 1\"-Pitch Slots, 11.5 mm Stroke, 2\" Hold-Downs)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="MaxStroke", expression=f"{MAX_DX} mm", comment="11.50 mm (0.453 in) +X stroke -> 2.0 mm bleed"),
        _cmd("parameters.add", name="SlotPitchX", expression="1 in", comment="1.000 in (25.40 mm) slot pitch"),
        _cmd("parameters.add", name="HoldDownPitchX", expression="2 in", comment="2.000 in (50.80 mm) MR-1 fixture hold-down pitch (matches M1!)"),
        _cmd("parameters.add", name="HoldDownDia", expression=f"{D_HOLD_1420} mm", comment="1/4-20 clearance hole (0.266 in) for MR-1 Op-1"),
        # 1. Compact outer profile (Op-1 perimeter)
        _cmd("sketch.create", plane="XY", offset=Z_M2_BOT, name="M2_Outline"),
        _cmd("sketch.line", points=pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_Outline", distance="SlidePlateThick", operation="new", body_name="M2_Sliding_Gate_Plate", name="M2_Plate"),
        _cmd("solid.fillet", edges=[
            [x_body_max, 37.0, Z_M2_BOT + 1.5], [x_body_max, 55.0, Z_M2_BOT + 1.5],
        ], radius=3.5, body="M2_Sliding_Gate_Plate", name="M2_InnerFillets"),
        _cmd("solid.fillet", edges=[
            [-1.60, y0, Z_M2_BOT + 1.5], [-1.60, y1, Z_M2_BOT + 1.5],
            [x_body_max, y0, Z_M2_BOT + 1.5], [x_body_max, y1, Z_M2_BOT + 1.5],
            [x_yoke_max, 37.0, Z_M2_BOT + 1.5], [x_yoke_max, 55.0, Z_M2_BOT + 1.5],
        ], radius=2.0, body="M2_Sliding_Gate_Plate", name="M2_OuterFillets"),
        # 2. 4x horizontal X PTFE guide slots (11.50 mm travel @ X=26.5 & 140.0) + vertical Scotch-yoke slot!
        _cmd("sketch.create", plane="XY", offset=Z_M2_TOP, name="M2_GuideAndYokeSlots"),
    ]
    for iy, gy in enumerate(GUIDE_YS):
        sw = 9.72 if iy == 0 else 10.50
        for gx in GUIDE_XS:
            cmds.append(_cmd("sketch.slot.center_to_center", p0=[gx - MAX_DX, gy], p1=[gx, gy], width=sw))
    cmds.append(_cmd("sketch.slot.center_to_center", p0=[x_yoke_slot, y_drv_mid - 0.60], p1=[x_yoke_slot, y_drv_open + 0.60], width=9.72))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_GuideAndYokeSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M2_Sliding_Gate_Plate"], name="M2_GuideYoke_Cut"),
    ]
    # 3. OP-1 MR-1 HOLD-DOWN HOLES (IDENTICAL 2.000" coordinates to M1: X = 27.55, 78.35, 129.15 @ Y = 52.50!)
    for hi, hx in enumerate(HOLD_XS, start=1):
        cmds.append(_cmd("solid.hole",
                         position=[hx, HOLD_Y, Z_M2_TOP], direction=[0, 0, -1],
                         diameter="HoldDownDia", targets=["M2_Sliding_Gate_Plate"],
                         name=f"M2_Op1_HoldDown_{hi}"))
    # 4. OP-2 AIRFLOW SLOTS (5x 13.50 x 60.00 mm @ exact 1.000" X-pitch -> cleanly removes Op-1 hold-down holes!)
    cmds.append(_cmd("sketch.create", plane="XY", offset=Z_M2_TOP, name="M2_Op2_AirSlots"))
    for sx0, sx1 in SLOT_XS:
        cmds.append(_cmd("sketch.rectangle.rounded", p0=[sx0, SLOT_Y0], p1=[sx1, SLOT_Y1], radius=3.50))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_Op2_AirSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M2_Sliding_Gate_Plate"], name="M2_Op2_AirSlots_Cut"),
        _cmd("appearance.assign", bodies=["M2_Sliding_Gate_Plate"], color="#e66b1f", opacity=1, pbr={"metallic": 0.65, "roughness": 0.32, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M2_Sliding_Gate_Plate", point=[5.0, 10.0, Z_M2_BOT]),
    ]
    out = os.path.join(PARTS_DIR, "M2_Sliding_Gate_Plate.sc")
    run_sc_script("build_m2", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (x_yoke_max - (-1.60), 98.00, T_PL), label="M2_Sliding_Gate_Plate")
    return out


# ==============================================================================
# PART M3: Front_Mount_Plate (Exact 3.000" Ears + 2 Recessed Tenons)
# ==============================================================================
def build_m3():
    z_top = Z_M1_BOT
    z_tab = Z_M1_BOT + TAB_H
    z_bridge = Z_M1_BOT - 8.625
    z_body = Z_M1_BOT - 14.50
    z_ear_bot = -28.00
    pts_xz = [
        [2.00, -z_top], [43.00, -z_top], [43.00, -z_tab], [56.00, -z_tab], [56.00, -z_top],
        [114.00, -z_top], [114.00, -z_tab], [127.00, -z_tab], [127.00, -z_top], [134.00, -z_top],
        [134.00, -z_body], [131.70, -z_body], [131.70, -z_ear_bot], [115.70, -z_ear_bot],
        [115.70, -z_body], [83.00, -z_body], [83.00, -z_bridge], [75.00, -z_bridge],
        [75.00, -z_body], [55.50, -z_body], [55.50, -z_ear_bot], [39.50, -z_ear_bot],
        [39.50, -z_body], [2.00, -z_body],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M3", "description": "Front_Mount_Plate (1/8\" 6061, Exact 3.000\" Pitch + 2 Tenons)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="MountBoltPitchX", expression="76.20 mm", comment="Exact 3.000 in caliper pitch"),
        _cmd("sketch.create", plane="XZ", offset=Y_M3_0, name="M3_Outline"),
        _cmd("sketch.line", points=pts_xz, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M3_Outline", distance="SlidePlateThick", operation="new", body_name="M3_Front_Mount_Plate", name="M3_Plate"),
        _cmd("sketch.create", plane="XZ", offset=Y_M3_0, name="M3_MountSlots"),
        _cmd("sketch.slot.center_to_center", p0=[47.50 - 1.92, 18.00], p1=[47.50 + 1.92, 18.00], width=5.16),
        _cmd("sketch.slot.center_to_center", p0=[123.70 - 1.92, 18.00], p1=[123.70 + 1.92, 18.00], width=5.16),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M3_MountSlots", distance="SlidePlateThick + 2 mm", operation="cut", targets=["M3_Front_Mount_Plate"], name="M3_Slots_Cut"),
        _cmd("appearance.assign", bodies=["M3_Front_Mount_Plate"], color="#2e67ad", opacity=1, pbr={"metallic": 0.72, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M3_Front_Mount_Plate", point=[20.0, Y_M3_0, 5.0]),
    ]
    out = os.path.join(PARTS_DIR, "M3_Front_Mount_Plate.sc")
    run_sc_script("build_m3", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (132.00, T_PL, 40.925), label="M3_Front_Mount_Plate")
    return out


# ==============================================================================
# PART M4: Rear_CoreSupport_Plate (1.500" Wide in Each Chamber + Symmetrical Tenons + CNC Fillets!)
# ==============================================================================
def build_m4():
    z_top = Z_M1_BOT                   # +10.125
    z_tab = Z_M1_BOT + TAB_H           # +12.925
    z_bridge = Z_M1_BOT - 8.625        # +1.500
    z_core = -D_BAFFLE                 # -48.760
    x_c1_0, x_c1_1 = M4_CH1_X          # 20.05 .. 58.15 (38.10 mm = 1.500" centered in Ch1)
    x_c2_0, x_c2_1 = M4_CH2_X          # 96.45 .. 134.55 (38.10 mm = 1.500" centered in Ch2)
    t1_0, t1_1 = M4_TAB_XS[0]          # 32.60 .. 45.60 (symmetrically centered on Ch1 1.5" leg!)
    t2_0, t2_1 = M4_TAB_XS[1]          # 109.00 .. 122.00 (symmetrically centered on Ch2 1.5" leg!)
    ym = Y_M4_0 + 0.5 * T_PL

    pts_xz = [
        [x_c1_0, -z_top], [t1_0, -z_top], [t1_0, -z_tab], [t1_1, -z_tab], [t1_1, -z_top],
        [t2_0, -z_top], [t2_0, -z_tab], [t2_1, -z_tab], [t2_1, -z_top], [x_c2_1, -z_top],
        [x_c2_1, -z_core], [x_c2_0, -z_core], [x_c2_0, -z_bridge], [x_c1_1, -z_bridge],
        [x_c1_1, -z_core], [x_c1_0, -z_core],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M4", "description": "Rear_CoreSupport_Plate (1/8\" 6061, 1.500\" Legs/Chamber, Symmetrical Tenons, CNC Filleted)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="ChamberLegWidth", expression="1.5 in", comment="1.500 in (38.10 mm) pad width in Ch1 & Ch2"),
        _cmd("sketch.create", plane="XZ", offset=Y_M4_0, name="M4_Outline"),
        _cmd("sketch.line", points=pts_xz, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M4_Outline", distance="SlidePlateThick", operation="new", body_name="M4_Rear_CoreSupport_Plate", name="M4_Plate"),
        _cmd("solid.fillet", edges=[
            [x_c1_1, ym, z_bridge], [x_c2_0, ym, z_bridge],
        ], radius=4.0, body="M4_Rear_CoreSupport_Plate", name="M4_ArchInnerFillets"),
        _cmd("solid.fillet", edges=[
            [t1_0, ym, z_top], [t1_1, ym, z_top], [t2_0, ym, z_top], [t2_1, ym, z_top],
        ], radius=1.60, body="M4_Rear_CoreSupport_Plate", name="M4_TenonRootFillets"),
        _cmd("solid.fillet", edges=[
            [x_c1_0, ym, z_top], [x_c2_1, ym, z_top],
            [x_c1_0, ym, z_core], [x_c1_1, ym, z_core],
            [x_c2_0, ym, z_core], [x_c2_1, ym, z_core],
        ], radius=2.0, body="M4_Rear_CoreSupport_Plate", name="M4_OuterCornerFillets"),
        _cmd("solid.fillet", edges=[
            [t1_0, ym, z_tab], [t1_1, ym, z_tab], [t2_0, ym, z_tab], [t2_1, ym, z_tab],
        ], radius=0.80, body="M4_Rear_CoreSupport_Plate", name="M4_TenonTipFillets"),
        _cmd("appearance.assign", bodies=["M4_Rear_CoreSupport_Plate"], color="#2e67ad", opacity=1, pbr={"metallic": 0.72, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M4_Rear_CoreSupport_Plate", point=[39.0, Y_M4_0, -20.0]),
    ]
    out = os.path.join(PARTS_DIR, "M4_Rear_CoreSupport_Plate.sc")
    run_sc_script("build_m4", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (x_c2_1 - x_c1_0, T_PL, z_tab - z_core), label="M4_Rear_CoreSupport_Plate")
    return out


# ==============================================================================
# PART M5: UNIFIED Single-Piece Bellcrank + Drop Leg Cut from 1-1/2" x 1-1/2" x 1/8" Angle!
# ==============================================================================
def build_m5_unified_angle():
    h_pts = [
        [-7.50, 7.50], [X_M5_OUT, 7.50], [X_M5_OUT, -15.50], [6.20, -15.50],
        [6.20, -(R_DRV + 6.20)], [-6.20, -(R_DRV + 6.20)], [-7.50, 0.00],
    ]
    z_drop_bot = Z_CAB - 7.00
    v_pts = [
        [-15.50, z_drop_bot], [5.50, z_drop_bot],
        [5.50, Z_M5H_TOP], [-15.50, Z_M5H_TOP],
    ]
    cmds = [
        _cmd("document.metadata.set", values={
            "part_number": "M5",
            "description": "Unified 90° Bellcrank + Drop Leg cut from 1-1/2\" x 1-1/2\" x 1/8\" Angle Stock",
        }),
        _cmd("parameters.add", name="AngleThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="AngleLegWidth", expression=f"{ANGLE_LEG} mm"),
        _cmd("parameters.add", name="PTFEBushOD", expression=f"{PTFE_OD} mm"),
        _cmd("sketch.create", plane="XY", offset=Z_M5H_BOT, name="M5_HorizLeg_Sketch"),
        _cmd("sketch.line", points=h_pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M5_HorizLeg_Sketch", distance="AngleThick", operation="new", body_name="M5_Bellcrank_Angle", name="M5_HorizLeg"),
        _cmd("sketch.create", plane="YZ", offset=X_M5_IN, name="M5_VertLeg_Sketch"),
        _cmd("sketch.line", points=v_pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M5_VertLeg_Sketch", distance="AngleThick", operation="join", targets=["M5_Bellcrank_Angle"], name="M5_VertLeg"),
        _cmd("solid.fillet", edges=[
            [-7.50, 7.50, Z_M5H_BOT + 1.5], [6.20, -(R_DRV + 6.20), Z_M5H_BOT + 1.5], [-6.20, -(R_DRV + 6.20), Z_M5H_BOT + 1.5],
        ], radius=4.0, body="M5_Bellcrank_Angle", name="M5_HorizFillets"),
        _cmd("solid.fillet", edges=[
            [X_M5_IN + 1.5, -15.50, z_drop_bot], [X_M5_IN + 1.5, 5.50, z_drop_bot],
        ], radius=3.5, body="M5_Bellcrank_Angle", name="M5_DropBottomFillets"),
        _cmd("solid.hole", position=[0.0, 0.0, Z_M5H_TOP], direction=[0, 0, -1], diameter="PTFEBushOD + 0.1 mm", targets=["M5_Bellcrank_Angle"], name="M5_PivotBore"),
        _cmd("solid.hole", position=[0.0, -R_DRV, Z_M5H_TOP], direction=[0, 0, -1], diameter=D_AN3, targets=["M5_Bellcrank_Angle"], name="M5_DriveHole"),
        _cmd("solid.hole", position=[X_M5_IN, 0.00, Z_CAB], direction=[1, 0, 0], diameter=D_AN3, targets=["M5_Bellcrank_Angle"], name="M5_CableSwivelHole"),
        _cmd("solid.hole", position=[X_M5_IN, Y_M5_SPR_LOC, Z_SPR], direction=[1, 0, 0], diameter=D_AN3, targets=["M5_Bellcrank_Angle"], name="M5_SingleHighSpringHole"),
        _cmd("appearance.assign", bodies=["M5_Bellcrank_Angle"], color="#eb9624", opacity=1, pbr={"metallic": 0.68, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M5_Bellcrank_Angle", point=[12.0, -5.0, Z_M5H_TOP]),
    ]
    out = os.path.join(PARTS_DIR, "M5_Bellcrank_Angle.sc")
    run_sc_script("build_m5_angle", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (ANGLE_LEG, R_DRV + 6.20 + 7.50, Z_M5H_TOP - z_drop_bot), label="M5_Bellcrank_Angle (1-Piece)")
    return out


# ==============================================================================
# PART FIT-UP: 3D-Printable Combined B1+B3 Bushings/Roller & B2 Flat Washer
# ==============================================================================
def build_fitup_hardware():
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "FITUP-B1B3-B2", "description": "3D-Printable Static Fit-Up Combined B1+B3 Bushings/Roller & B2 Washer"}),
        _cmd("parameters.add", name="BoreDia", expression="5.15 mm"),
        _cmd("parameters.add", name="FlangeOD", expression="12.70 mm"),
        _cmd("parameters.add", name="BarrelOD", expression="9.35 mm"),
        _cmd("parameters.add", name="ShoulderOD", expression="6.25 mm"),
        _cmd("solid.cylinder", diameter="FlangeOD", height=0.80, base=[0, 0, 0], operation="new", body_name="B1_B3_GuidePivot_5x", name="GP_Flange"),
        _cmd("solid.cylinder", diameter="BarrelOD", height=3.20, base=[0, 0, 0.80], operation="join", targets=["B1_B3_GuidePivot_5x"], name="GP_Barrel"),
        _cmd("solid.cylinder", diameter="ShoulderOD", height=1.00, base=[0, 0, 4.00], operation="join", targets=["B1_B3_GuidePivot_5x"], name="GP_Shoulder"),
        _cmd("solid.hole", position=[0, 0, 5.00], direction=[0, 0, -1], diameter="BoreDia", targets=["B1_B3_GuidePivot_5x"], name="GP_Bore"),
        _cmd("solid.cylinder", diameter="BarrelOD", height=8.00, base=[20, 0, 0], operation="new", body_name="B1_B3_YokeRoller_1x", name="YR_Barrel"),
        _cmd("solid.cylinder", diameter="ShoulderOD", height=0.85, base=[20, 0, 8.00], operation="join", targets=["B1_B3_YokeRoller_1x"], name="YR_Shoulder"),
        _cmd("solid.hole", position=[20, 0, 8.85], direction=[0, 0, -1], diameter="BoreDia", targets=["B1_B3_YokeRoller_1x"], name="YR_Bore"),
        _cmd("solid.cylinder", diameter="FlangeOD", height=0.80, base=[40, 0, 0], operation="new", body_name="B2_TopWasher_5x", name="B2_Disc"),
        _cmd("solid.hole", position=[40, 0, 0.80], direction=[0, 0, -1], diameter=6.75, targets=["B2_TopWasher_5x"], name="B2_Bore"),
        _cmd("appearance.assign", bodies=["B1_B3_GuidePivot_5x", "B1_B3_YokeRoller_1x"], color="#f5f0dc", opacity=1),
        _cmd("appearance.assign", bodies=["B2_TopWasher_5x"], color="#e8dfc0", opacity=1),
        _cmd("body.print_face", body="B1_B3_GuidePivot_5x", point=[4.5, 0.0, 0.0]),
        _cmd("body.print_face", body="B1_B3_YokeRoller_1x", point=[23.8, 0.0, 0.0]),
        _cmd("body.print_face", body="B2_TopWasher_5x", point=[44.8, 0.0, 0.0]),
    ]
    out = os.path.join(PARTS_DIR, "FitUp_B1B3_B2_Hardware.sc")
    run_sc_script("build_fitup_hw", cmds, save_path=out)
    res = eval_sc_design(out)
    by_name = {b["name"]: b for b in res["bodies"]}
    _check_bbox(by_name["B1_B3_GuidePivot_5x"], (12.70, 12.70, 5.00), label="FitUp B1+B3 GuidePivot")
    _check_bbox(by_name["B1_B3_YokeRoller_1x"], (9.35, 9.35, 8.85), label="FitUp B1+B3 YokeRoller")
    _check_bbox(by_name["B2_TopWasher_5x"], (12.70, 12.70, 0.80), label="FitUp B2 TopWasher")
    return out


# ==============================================================================
# REFERENCE: Caliper-Verified 3-Chamber TSIO-360 Oil Cooler + Baffles
# ==============================================================================
def build_oil_cooler_ref():
    t_sh = 1.60
    h_sh = 105.00
    w_sh = 206.00
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "TSIO360-REF", "description": "1977 Piper Turbo Arrow III TSIO-360 3-Chamber Oil Cooler Reference"}),
        _cmd("solid.box", length=199.0, width=75.0, height=45.0, corner=[5.5, 10.0, -105.76], operation="new", body_name="OilCooler_Core", name="Core_FinBlock"),
        _cmd("solid.box", length=210.0, width=6.5, height=57.0, corner=[0.0, 4.0, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_FrontHeader"),
        _cmd("solid.box", length=210.0, width=6.5, height=57.0, corner=[0.0, 84.5, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_RearHeader"),
        _cmd("solid.box", length=6.0, width=76.0, height=57.0, corner=[0.0, 9.5, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_LeftBar"),
        _cmd("solid.box", length=6.0, width=76.0, height=57.0, corner=[204.0, 9.5, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_RightBar"),
    ]
    for row_i in range(8):
        ry = 11.5 + row_i * 9.2
        cmds.append(_cmd("solid.box", length=199.0, width=4.8, height=12.0, corner=[5.5, ry, -60.76], operation="join", targets=["OilCooler_Core"], name=f"Core_FinRow_{row_i+1}"))

    cmds += [
        _cmd("solid.box", length=t_sh, width=h_sh, height=D_BAFFLE, corner=[-t_sh, 0.0, -D_BAFFLE], operation="new", body_name="Baffle_LeftOuter", name="Baffle_LeftWall"),
        _cmd("solid.box", length=t_sh, width=h_sh, height=D_BAFFLE, corner=[78.20, 0.0, -D_BAFFLE], operation="new", body_name="Baffle_Divider1", name="Baffle_Div1Wall"),
        _cmd("solid.box", length=t_sh, width=h_sh, height=DIV2_H, corner=[151.20, 0.0, -D_BAFFLE], operation="new", body_name="Baffle_Divider2", name="Baffle_Div2Wall"),
        _cmd("solid.box", length=w_sh + 16.0, width=t_sh, height=D_BAFFLE, corner=[-10.0, -t_sh, -D_BAFFLE], operation="new", body_name="Baffle_FrontCylinderWall", name="Baffle_FrontWall"),
        _cmd("solid.hole", position=[47.50, -t_sh, -18.0], direction=[0, 1, 0], diameter=5.16, targets=["Baffle_FrontCylinderWall"], name="FrontBolt_Ch1"),
        _cmd("solid.hole", position=[123.70, -t_sh, -18.0], direction=[0, 1, 0], diameter=5.16, targets=["Baffle_FrontCylinderWall"], name="FrontBolt_Ch2"),
        _cmd("solid.hole", position=[199.90, -t_sh, -18.0], direction=[0, 1, 0], diameter=5.16, targets=["Baffle_FrontCylinderWall"], name="FrontBolt_Ch3"),
        _cmd("solid.box", length=w_sh + 24.0, width=t_sh, height=105.0, corner=[-10.0, h_sh, -60.0], operation="new", body_name="Baffle_FirewallWall", name="Baffle_Firewall"),
        _cmd("solid.hole", position=[X_CAB, h_sh, Z_CAB], direction=[0, 1, 0], diameter=13.0, targets=["Baffle_FirewallWall"], name="Firewall_CableHole"),
        _cmd("appearance.assign", bodies=["OilCooler_Core"], color="#9aa3ad", opacity=1, pbr={"metallic": 0.78, "roughness": 0.42, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["Baffle_LeftOuter", "Baffle_Divider1", "Baffle_Divider2", "Baffle_FrontCylinderWall"], color="#828a94", opacity=1, pbr={"metallic": 0.70, "roughness": 0.38, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["Baffle_FirewallWall"], color="#707882", opacity=0.32),
    ]
    out = os.path.join(PARTS_DIR, "TSIO360_Oil_Cooler_Ref.sc")
    run_sc_script("build_cooler_ref", cmds, save_path=out)
    res = eval_sc_design(out)
    print(f"  [PASS] {'TSIO360_Oil_Cooler_Ref':32s} | bodies={len(res['bodies'])} (core + 5 baffle walls)")
    return out


# ==============================================================================
# MASTER ASSEMBLY (REV S7): 5x 1"-Pitch Slots (2" Op-1 Grid), 1.5" M4, Angle M5, 1 High Spring
# ==============================================================================
def build_master_assembly(part_paths):
    ca, sa = math.cos(ALPHA0_RAD), math.sin(ALPHA0_RAD)
    m5_matrix = [
        [ca, -sa, 0.0, X_PIV],
        [sa,  ca, 0.0, Y_PIV],
        [0.0, 0.0, 1.0, 0.0],
    ]
    x_drv = X_PIV + R_DRV * sa   # 171.000 mm at dx = 0
    y_drv = Y_PIV - R_DRV * ca   # 46.844 mm

    cmds = [
        _cmd("document.metadata.set", values={
            "part_number": "ARROW-SLIDE-S7",
            "description": "1977 Piper Turbo Arrow III (TSIO-360) Rev S7 MR-1 2\"-Grid 5-Slot +X Restrictor",
        }),
        _cmd("parameters.add", name="MaxStroke", expression=f"{MAX_DX} mm", comment="11.50 mm (0.453 in) +X slide travel"),
        _cmd("parameters.add", name="BellcrankSwing", expression=f"{TOTAL_SWING_DEG:.4f} deg", comment="90° angle bellcrank sweep (-16.71° to +16.71°)"),

        _cmd("component.insert_design", path=part_paths["M1"], name="M1_Fixed_Base"),
        _cmd("component.insert_design", path=part_paths["M3"], name="M3_Front_Mount"),
        _cmd("component.insert_design", path=part_paths["M4"], name="M4_Rear_Support"),
        _cmd("component.insert_design", path=part_paths["Cooler"], name="TSIO360_Oil_Cooler_Ref"),
        _cmd("component.insert_design", path=part_paths["M2"], name="M2_Sliding_Gate"),
        _cmd("component.insert_design", path=part_paths["M5"], name="M5_Bellcrank_Angle", matrix=m5_matrix),

        _cmd("component.create", name="Fixed_Hardware", parent="root", activate=True),
    ]

    ptfe_names, ss_names, dark_names, al_names = [], [], [], []
    for idx, (gx, gy) in enumerate([(gx, gy) for gx in GUIDE_XS for gy in GUIDE_YS], start=1):
        bn = f"B1_PTFE_Guide_{idx}"
        cmds += [
            _cmd("solid.cylinder", diameter=12.70, height=PTFE_GAP, base=[gx, gy, Z_M1_TOP], operation="new", body_name=bn, name=f"G{idx}_Flg"),
            _cmd("solid.cylinder", diameter=PTFE_OD, height=T_PL, base=[gx, gy, Z_M2_BOT], operation="join", targets=[bn], name=f"G{idx}_Bar"),
            _cmd("solid.hole", position=[gx, gy, Z_M2_TOP], direction=[0, 0, -1], diameter=6.45, targets=[bn], name=f"G{idx}_ID"),
        ]
        ptfe_names.append(bn)
        wn = f"B2_PTFE_Washer_{idx}"
        cmds += [
            _cmd("solid.cylinder", diameter=12.70, height=0.64, base=[gx, gy, Z_M2_TOP + 0.04], operation="new", body_name=wn, name=f"G{idx}_W"),
            _cmd("solid.hole", position=[gx, gy, Z_M2_TOP + 0.68], direction=[0, 0, -1], diameter=6.45, targets=[wn], name=f"G{idx}_WID"),
        ]
        ptfe_names.append(wn)
        sn = f"B3_SS_Sleeve_{idx}"
        cmds += [
            _cmd("solid.cylinder", diameter=6.35, height=SP_LEN, base=[gx, gy, Z_M1_TOP], operation="new", body_name=sn, name=f"G{idx}_Slv"),
            _cmd("solid.hole", position=[gx, gy, Z_SP_TOP], direction=[0, 0, -1], diameter=4.95, targets=[sn], name=f"G{idx}_SlvID"),
        ]
        ss_names.append(sn)
        fn = f"B4_B6_B7_GuidePost_{idx}"
        cmds += [
            _cmd("solid.cylinder", diameter=4.76, height=T_PL + SP_LEN + 7.2, base=[gx, gy, Z_M1_BOT], operation="new", body_name=fn, name=f"G{idx}_Bolt"),
            _cmd("solid.cylinder", diameter=11.10, height=0.80, base=[gx, gy, Z_SP_TOP], operation="join", targets=[fn], name=f"G{idx}_SSW"),
            _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[gx, gy, Z_SP_TOP + 0.80], operation="join", targets=[fn], name=f"G{idx}_Nut"),
        ]
        dark_names.append(fn)

    # Bellcrank Pivot Hardware
    cmds += [
        _cmd("solid.cylinder", diameter=12.70, height=PTFE_GAP, base=[X_PIV, Y_PIV, Z_M5H_TOP], operation="new", body_name="B1_PTFE_Pivot", name="Piv_Flg"),
        _cmd("solid.cylinder", diameter=PTFE_OD, height=T_PL, base=[X_PIV, Y_PIV, Z_M5H_BOT], operation="join", targets=["B1_PTFE_Pivot"], name="Piv_Bar"),
        _cmd("solid.hole", position=[X_PIV, Y_PIV, Z_M1_BOT], direction=[0, 0, -1], diameter=6.45, targets=["B1_PTFE_Pivot"], name="Piv_ID"),
        _cmd("solid.cylinder", diameter=4.76, height=15.0, base=[X_PIV, Y_PIV, Z_M1_TOP - 15.0], operation="new", body_name="B4_Pivot_Post", name="Piv_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_PIV, Y_PIV, Z_M5H_BOT - 7.5], operation="join", targets=["B4_Pivot_Post"], name="Piv_Nut"),
    ]
    ptfe_names.append("B1_PTFE_Pivot")
    dark_names.append("B4_Pivot_Post")

    # Adel Clamp + Standoff + Cable
    adel_sp_len = Z_M1_BOT - (Z_CAB + 1.10)
    cmds += [
        _cmd("solid.cylinder", diameter=9.52, height=adel_sp_len, base=[X_ADEL_BOLT, Y_ADEL, Z_CAB + 1.10], operation="new", body_name="B9_Adel_Standoff", name="Adel_Spcr"),
        _cmd("solid.cylinder", diameter=4.76, height=38.0, base=[X_ADEL_BOLT, Y_ADEL, Z_M1_TOP - 38.0], operation="new", body_name="B10_Adel_Bolt", name="Adel_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_ADEL_BOLT, Y_ADEL, Z_CAB - 7.50], operation="join", targets=["B10_Adel_Bolt"], name="Adel_Nut"),
        _cmd("solid.cylinder", diameter=11.0, height=12.7, base=[X_CAB, Y_ADEL - 6.35, Z_CAB], axis=[0, 1, 0], operation="new", body_name="B8_Adel_Clamp", name="Adel_Loop"),
        _cmd("solid.box", length=14.5, width=12.7, height=2.2, corner=[X_ADEL_BOLT - 4.5, Y_ADEL - 6.35, Z_CAB - 1.1], operation="join", targets=["B8_Adel_Clamp"], name="Adel_Tang"),
        _cmd("solid.hole", position=[X_CAB, Y_ADEL - 6.35, Z_CAB], direction=[0, 1, 0], diameter=6.45, targets=["B8_Adel_Clamp"], name="Adel_CableBore"),
        _cmd("solid.cylinder", diameter=D_COND, height=58.0, base=[X_CAB, Y_ADEL - 6.4, Z_CAB], axis=[0, 1, 0], operation="new", body_name="B12_Bowden_Cable", name="Cable_Jacket"),
    ]
    al_names.append("B9_Adel_Standoff")
    dark_names.append("B10_Adel_Bolt")

    # Compact Short Front Spring Post + Single High Spring @ Z_SPR = +0.50 mm
    spr_sp_len = Z_M1_BOT - (Z_SPR + 1.50)
    cmds += [
        _cmd("solid.cylinder", diameter=9.52, height=spr_sp_len, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_SPR + 1.50], operation="new", body_name="B14_HighSpring_Spacer", name="Spr_Spcr"),
        _cmd("solid.cylinder", diameter=4.76, height=22.0, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_M1_TOP - 22.0], operation="new", body_name="B16_HighSpring_Post", name="Spr_Post"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_SPR - 8.20], operation="join", targets=["B16_HighSpring_Post"], name="Spr_PostNut"),
    ]
    al_names.append("B14_HighSpring_Spacer")
    dark_names.append("B16_HighSpring_Post")

    p_m5_spr_x = X_PIV + R_SPR_MOV * ca - Y_M5_SPR_LOC * sa
    p_m5_spr_y = Y_PIV + R_SPR_MOV * sa + Y_M5_SPR_LOC * ca
    svx, svy = p_m5_spr_x - X_SPR_FIX, p_m5_spr_y - Y_SPR_ANCHOR
    s_len = math.hypot(svx, svy)
    su = [svx / s_len, svy / s_len, 0.0]
    print(f"  [INFO] Single High Spring @ Z={Z_SPR:+.2f} mm | L_open={s_len:.2f} mm ({s_len/25.4:.3f}\")")
    cmds += [
        _cmd("solid.cylinder", diameter=7.62, height=s_len - 8.0,
             base=[X_SPR_FIX + 4.0 * su[0], Y_SPR_ANCHOR + 4.0 * su[1], Z_SPR],
             axis=su, operation="new", body_name="B13_SingleHighSpring", name="Single_HighSpring"),
        _cmd("appearance.assign", bodies=ptfe_names, color="#f7f4e8", opacity=1),
        _cmd("appearance.assign", bodies=ss_names, color="#cfd8e3", opacity=1, pbr={"metallic": 0.85, "roughness": 0.25, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=al_names, color="#bfc7d1", opacity=1, pbr={"metallic": 0.78, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=dark_names, color="#475569", opacity=1, pbr={"metallic": 0.80, "roughness": 0.35, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B8_Adel_Clamp"], color="#1e6bd6", opacity=1),
        _cmd("appearance.assign", bodies=["B12_Bowden_Cable"], color="#1f242b", opacity=1),
        _cmd("appearance.assign", bodies=["B13_SingleHighSpring"], color="#e3bd26", opacity=1, pbr={"metallic": 0.85, "roughness": 0.25, "dielectric_ior": 1.5}),
    ]

    # Moving Bellcrank Hardware
    p_sw_x, p_sw_y = X_PIV + R_CAB * ca, Y_PIV + R_CAB * sa
    p_mx = X_PIV + X_M5_IN * ca - Y_M5_SPR_LOC * sa
    p_my = Y_PIV + X_M5_IN * sa + Y_M5_SPR_LOC * ca
    cmds += [
        _cmd("component.create", name="Bellcrank_Hardware", parent="root", activate=True),
        _cmd("solid.cylinder", diameter=4.76, height=19.05, base=[x_drv, y_drv, Z_M5H_BOT - 3.2], operation="new", body_name="B5_Yoke_DrivePin", name="Yoke_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=3.20, base=[x_drv, y_drv, Z_M5H_BOT - 3.2], operation="join", targets=["B5_Yoke_DrivePin"], name="Yoke_Head"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[x_drv, y_drv, Z_SP_TOP + 0.80], operation="join", targets=["B5_Yoke_DrivePin"], name="Yoke_Nut"),
        _cmd("solid.cylinder", diameter=PTFE_OD, height=T_PL + 0.5, base=[x_drv, y_drv, Z_M2_BOT - 0.25], operation="new", body_name="B1_PTFE_YokeRoller", name="Yoke_Roller"),
        _cmd("solid.hole", position=[x_drv, y_drv, Z_M2_TOP + 0.25], direction=[0, 0, -1], diameter=6.45, targets=["B1_PTFE_YokeRoller"], name="Yoke_RollerID"),
        _cmd("solid.cylinder", diameter=8.4, height=6.0, base=[p_sw_x - 3.0 * ca, p_sw_y - 3.0 * sa, Z_CAB], axis=[ca, sa, 0.0], operation="new", body_name="B11_Piper_Swivel", name="Swivel_Body"),
        _cmd("solid.cylinder", diameter=4.76, height=22.0, base=[p_mx - 3.2 * ca, p_my - 3.2 * sa, Z_SPR], axis=[ca, sa, 0.0], operation="new", body_name="B17_HighSpring_Pin", name="MovPin"),
        _cmd("solid.cylinder", diameter=9.52, height=6.35, base=[p_mx + 3.3 * ca, p_my + 3.3 * sa, Z_SPR], axis=[ca, sa, 0.0], operation="new", body_name="B15_HighSpring_Spacer", name="MovSpcr"),
        _cmd("appearance.assign", bodies=["B5_Yoke_DrivePin", "B17_HighSpring_Pin"], color="#475569", opacity=1, pbr={"metallic": 0.80, "roughness": 0.35, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B1_PTFE_YokeRoller"], color="#f7f4e8", opacity=1),
        _cmd("appearance.assign", bodies=["B11_Piper_Swivel"], color="#525d6b", opacity=1, pbr={"metallic": 0.82, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B15_HighSpring_Spacer"], color="#bfc7d1", opacity=1, pbr={"metallic": 0.78, "roughness": 0.30, "dielectric_ior": 1.5}),
    ]

    # Grounding, Rigid Groups, Live As-Built Joints & Motion Study
    cmds += [
        _cmd("component.activate", component="root"),
        _cmd("occurrence.ground", occurrence="M1_Fixed_Base:1", grounded=True),
        _cmd("joint.rigid_group", occurrences=[
            "M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1",
            "TSIO360_Oil_Cooler_Ref:1", "Fixed_Hardware:1",
        ]),
        _cmd("joint.rigid_group", occurrences=[
            "M5_Bellcrank_Angle:1", "Bellcrank_Hardware:1",
        ]),
        _cmd("joint.as_built", type="slider", name="Gate_X_Slide", limits=[[0.0, MAX_DX]],
             a="M1_Fixed_Base", b="M2_Sliding_Gate",
             at={"occurrence": "M1_Fixed_Base", "point": [GUIDE_XS[0], GUIDE_YS[0], Z_M2_BOT], "z": [1, 0, 0]}),
        _cmd("joint.as_built", type="revolute", name="Bellcrank_Pivot", limits=[[0.0, TOTAL_SWING_DEG]],
             a="M1_Fixed_Base", b="M5_Bellcrank_Angle",
             at={"occurrence": "M1_Fixed_Base", "point": [X_PIV, Y_PIV, Z_M5H_TOP], "z": [0, 0, 1]}),
        _cmd("joint.motion_link", a="Bellcrank_Pivot", b="Gate_X_Slide", ratio=MAX_DX / TOTAL_SWING_DEG),
        _cmd("motion.study", name="Restrictor_Stroke", steps=36, keys=[
            {"joint": "Bellcrank_Pivot", "points": [[0, 0.0], [3, 0.0], [16, TOTAL_SWING_DEG], [21, TOTAL_SWING_DEG], [34, 0.0], [36, 0.0]]},
        ]),
    ]

    out_sc = os.path.join(THIS_DIR, "Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc")
    run_sc_script("build_master_assembly", cmds, save_path=out_sc)
    print(f"  [PASS] Built Master Rev S7 SolidCraft Assembly: {out_sc}")
    return out_sc


# ==============================================================================
# AUTOMATED VERIFICATION, INTERFERENCE AUDITS, PRINT STL EXPORTS & RENDERS
# ==============================================================================
def verify_export_and_render(master_sc, part_paths):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    os.makedirs(STLS_DIR, exist_ok=True)
    print("\n=== RUNNING AUTOMATED REV S7 SOLIDCRAFT CHECKS ===")

    # Verify exact 2.000" MR-1 hold-down grid spacing & spring length
    assert abs((HOLD_XS[1] - HOLD_XS[0]) - 50.80) < 1e-6 and abs((HOLD_XS[2] - HOLD_XS[1]) - 50.80) < 1e-6
    print(f"  [CHECK] MR-1 Op-1 Hold-Down Grid (1/4\"-20): X={HOLD_XS} @ Y={HOLD_Y:.2f} -> EXACT 50.80 mm (2.000\") pitch!")

    ca_c, sa_c = math.cos(-ALPHA0_RAD), math.sin(-ALPHA0_RAD)
    px_c = X_PIV + R_SPR_MOV * ca_c - Y_M5_SPR_LOC * sa_c
    py_c = Y_PIV + R_SPR_MOV * sa_c + Y_M5_SPR_LOC * ca_c
    l_closed = math.hypot(px_c - X_SPR_FIX, py_c - Y_SPR_ANCHOR)
    print(f"  [CHECK] Single High Spring Closed Length: {l_closed:.2f} mm ({l_closed/25.4:.3f}\" < 2.56\" max rated!)")
    assert l_closed < 64.5

    verify_cmds = [
        _cmd("joint.list"),
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=0.5 * TOTAL_SWING_DEG),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=TOTAL_SWING_DEG),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=0.0),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        # Static fit check: M4 (1.5" legs + R1.60 tenon roots) vs M1 & OilCooler
        _cmd("inspect.interference",
             bodies=["M4_Rear_CoreSupport_Plate"],
             against=["M1_Fixed_Base_Plate", "OilCooler_Core", "Baffle_Divider1", "Baffle_Divider2", "Baffle_LeftOuter"]),
        # 37-pose Motion Interference Audits across full 0 -> 11.50 mm stroke!
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["M2_Sliding_Gate:1"],
             against=["M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1", "TSIO360_Oil_Cooler_Ref:1"]),
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["M5_Bellcrank_Angle:1"],
             against=["M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1", "TSIO360_Oil_Cooler_Ref:1", "M2_Sliding_Gate:1"]),
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["Bellcrank_Hardware:1"],
             against=["M2_Sliding_Gate:1", "M1_Fixed_Base:1", "TSIO360_Oil_Cooler_Ref:1"]),
        _cmd("motion.export_animation", study="Restrictor_Stroke",
             path=os.path.join(RENDERS_DIR, "solidcraft_stroke_animation.gif"),
             camera={"target": [110.0, 52.0, -6.0], "yaw": 0.62, "pitch": 0.62, "distance": 325.0},
             width=960, height=600, samples=37, fps=14, grid=False, axes=False),
    ]
    res = run_sc_script("verify_assembly", verify_cmds, extra_args=["--in", master_sc])
    results = res if isinstance(res, list) else res["results"]

    jlist = results[0]
    conflicts = jlist.get("conflicts", [])
    print(f"  [CHECK] Joints={len(jlist.get('joints', []))} | Links={len(jlist.get('links', []))} | Conflicts={len(conflicts)}")
    assert len(conflicts) == 0

    x_mid = results[2]["total"]["bbox"]["min"][0]
    x_max = results[4]["total"]["bbox"]["min"][0]
    x_zero = results[6]["total"]["bbox"]["min"][0]
    print(f"  [CHECK] M2_Sliding_Gate XMin: Open={x_zero:.2f} mm | Mid={x_mid:.2f} mm (dx={x_mid-x_zero:.2f}) | Closed={x_max:.2f} mm (dx={x_max-x_zero:.2f})")
    assert abs((x_mid - x_zero) - 0.5 * MAX_DX) < 0.05
    assert abs((x_max - x_zero) - MAX_DX) < 0.05

    m4_int = results[7]
    print(f"  [CHECK] Static Interference (M4 1.5\" vs M1 & Cooler):        count={m4_int.get('count')}")
    assert m4_int.get("count") == 0, f"M4 interference: {m4_int}"

    for idx, lbl in [(8, "M2 Gate vs Frame/Cooler"), (9, "Unified Angle M5 vs Frame/Cooler/Gate"), (10, "Bellcrank Hardware vs Gate/Frame/Cooler")]:
        mi = results[idx]
        print(f"  [CHECK] Motion Interference ({lbl:39s}): clear={mi.get('clear')} | collisions={len(mi.get('collisions', []))}")
        assert mi.get("clear") is True, f"Interference in {lbl}: {mi}"

    print(f"  [PASS] Exported SolidCraft Animation GIF: {results[11]}")

    # Export bed-oriented 3D-print STLs directly from SolidCraft
    print("\n=== EXPORTING BED-ORIENTED 3D-PRINT STLS FROM SOLIDCRAFT (lay_on_print_faces=true) ===")
    for nm in ("M1", "M2", "M3", "M4", "M5", "FitUp"):
        sc_p = part_paths[nm]
        stl_name = os.path.splitext(os.path.basename(sc_p))[0] + ".stl"
        out_stl = os.path.join(STLS_DIR, stl_name)
        run_sc_script(f"export_stl_{nm}", [
            _cmd("body.print_faces"),
            _cmd("file.export", path=out_stl, lay_on_print_faces=True, quality="fine"),
        ], extra_args=["--in", sc_p])
        print(f"  [PASS] Exported {out_stl} ({os.path.getsize(out_stl):,} bytes)")

    # High-res GPU snapshots: ISO, Top Open, Top Closed, Ch3 Close-Up, M4 Front, & M1 Op-1 Hold-Down Blank!
    snaps = [
        (master_sc, "solidcraft_iso_mounted.png", ["--view", "iso", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"]),
        (master_sc, "solidcraft_top_open.png", ["--view", "top", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"]),
        (master_sc, "solidcraft_ch3_closeup.png", [
            "--camera", json.dumps({"target": [190.0, 50.0, -4.0], "yaw": 0.72, "pitch": 0.35, "distance": 155.0}),
            "--width", "1400", "--height", "950", "--no-grid", "--no-axes",
        ]),
        (part_paths["M4"], "solidcraft_m4_front.png", ["--view", "front", "--width", "1200", "--height", "750", "--no-grid", "--no-axes"]),
    ]
    for src, fn, opts in snaps:
        out_p = os.path.join(RENDERS_DIR, fn)
        subprocess.run([SC_CLI, "snapshot", src, "--out", out_p] + opts, check=True)
        print(f"  [PASS] Rendered {out_p} ({os.path.getsize(out_p):,} bytes)")

    # Top-Down CLOSED (dx = 11.50 mm)
    closed_script = os.path.join(SCRIPTS_TMP, "pose_closed.json")
    with open(closed_script, "w") as f:
        json.dump({"commands": [_cmd("joint.drive", joint="Bellcrank_Pivot", value=TOTAL_SWING_DEG)]}, f)
    out_closed = os.path.join(RENDERS_DIR, "solidcraft_top_closed.png")
    subprocess.run([SC_CLI, "snapshot", closed_script, "--in", master_sc, "--out", out_closed,
                    "--view", "top", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"], check=True)
    print(f"  [PASS] Rendered {out_closed} ({os.path.getsize(out_closed):,} bytes)")

    # M1 Op-1 Hold-Down Blank View (suppress M1_Op2_AirSlots_Cut to show the 3x 1/4"-20 2.000"-grid hold-down holes!)
    op1_script = os.path.join(SCRIPTS_TMP, "m1_op1_view.json")
    with open(op1_script, "w") as f:
        json.dump({"commands": [_cmd("timeline.suppress", feature="M1_Op2_AirSlots_Cut", suppressed=True)]}, f)
    out_op1 = os.path.join(RENDERS_DIR, "solidcraft_m1_op1_holddowns.png")
    subprocess.run([SC_CLI, "snapshot", op1_script, "--in", part_paths["M1"], "--out", out_op1,
                    "--view", "top", "--width", "1200", "--height", "750", "--no-grid", "--no-axes"], check=True)
    print(f"  [PASS] Rendered {out_op1} ({os.path.getsize(out_op1):,} bytes)")


def main():
    os.makedirs(PARTS_DIR, exist_ok=True)
    os.makedirs(RENDERS_DIR, exist_ok=True)
    print("=== BUILDING NATIVE PARAMETRIC SOLIDCRAFT REV S7 PARTS ===")
    part_paths = {
        "M1": build_m1(),
        "M2": build_m2(),
        "M3": build_m3(),
        "M4": build_m4(),
        "M5": build_m5_unified_angle(),
        "FitUp": build_fitup_hardware(),
        "Cooler": build_oil_cooler_ref(),
    }
    print("\n=== BUILDING MASTER REV S7 SOLIDCRAFT ASSEMBLY ===")
    master_sc = build_master_assembly(part_paths)
    verify_export_and_render(master_sc, part_paths)
    print("\nALL REV S7 SOLIDCRAFT BUILDS, CHECKS, STL EXPORTS & RENDERS PASSED!")


if __name__ == "__main__":
    main()
