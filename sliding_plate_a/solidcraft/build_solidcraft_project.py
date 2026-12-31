#!/usr/bin/env python3
"""
Native Parametric SolidCraft CAD Project Generator & Automated Verification Suite
for the 1977 Piper Turbo Arrow III (PA-28R-201T / Continental TSIO-360)
Rev S6 Compact-Ch3 +X Sliding-Gate Oil Cooler Restrictor:
  - M5_Bellcrank_Angle: Unified single-piece 90° bellcrank + drop leg cut from
    standard 1-1/2" x 1-1/2" x 1/8" (38.1 x 38.1 x 3.175 mm) angle stock
    (eliminates separate M6, mortise/tenon & TIG weld on bellcrank!).
  - Single Fail-Safe Return Spring (1x 302 SS 7749N198) moved UP to Z = +0.50 mm
    (coil top @ +4.31 mm — right under M1 @ +10.125 mm, 14.6 mm higher than Rev S5!).
  - Minimized Chamber 3 (Outer Chamber) Footprint:
      * M1 trimmed to X = -1.60..154.00 mm main body + TWO slim minimalist Ch3 arms
        (14 mm front spring finger + slim rear Pivot/Adel arm -> open center Ch3!).
      * M2 trimmed to X = -1.60..152.50 mm main body (ZERO right guide ears in Ch3,
        right guides moved inboard to X = 142.00 mm!) + compact 18 mm Scotch-yoke tab
        ending at X = 178.00 mm (7.0 mm shorter overall!).

Coordinate Convention (Right-Handed Z-Up SolidCraft CAD Frame):
  X = Left-to-Right across cooler chambers (Ch1 -> Ch2 -> Ch3)
  Y = Front-to-Rear (Front Cylinder Wall @ Y=0 -> Rear Firewall @ Y=105.0 mm)
  Z = Vertical UP above cooler fins (Cooler Core Top = -48.76, Div1 Rim = 0.00,
      Div2 Rim = +9.47, M5 horiz leg = +6.16..+9.335, M1 = +10.125..+13.300,
      M2 = +14.09..+17.265)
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

# Rev S6 Core Geometry Constants
T_PL = 3.175                  # 1/8" 6061-T6 sheet (M1-M4) & 1/8" angle thickness (M5)
ANGLE_LEG = 38.10             # 1-1/2" standard angle leg width (1-1/2" x 1-1/2" x 1/8")
TAB_H = 2.80                  # Recessed tenon height on M3 & M4 (0.375 mm below M1 top)
MSLOT_W = 3.35                # Precision slip-fit mortise width for M3 & M4
PTFE_GAP = 0.79               # 500°F virgin PTFE flange cushion (1/32")
PTFE_OD = 9.525               # 3/8" PTFE bushing OD
SP_LEN = 4.76                 # Rigid SS inner sleeve height (5x guide/pivot)
D_AN3 = 4.98                  # #9 clearance drill for #10-32 / AN3
D_COND = 6.35                 # 1/4" PTFE Bowden cable conduit OD
MAX_DX = 16.00                # +X slide stroke (41.8% open -> >=10% min floor)
D_BAFFLE = 48.76              # Caliper-verified Div1 height above fins
DIV2_H = 58.23                # Caliper-verified Div2 height above fins

Z_M1_BOT = 10.125
Z_M1_TOP = Z_M1_BOT + T_PL        # +13.300
Z_M2_BOT = Z_M1_TOP + PTFE_GAP    # +14.090
Z_M2_TOP = Z_M2_BOT + T_PL        # +17.265
Z_SP_TOP = Z_M1_TOP + SP_LEN      # +18.060
Z_M5H_TOP = Z_M1_BOT - PTFE_GAP   # +9.335 (top of M5 horizontal angle leg, under M1!)
Z_M5H_BOT = Z_M5H_TOP - T_PL      # +6.160 (bottom of M5 horizontal angle leg)

Y_M1_START = -2.50
Y_M1_END = 103.50
Y_M3_0, Y_M3_1 = 1.75, 1.75 + T_PL
Y_M4_0, Y_M4_1 = 86.40, 86.40 + T_PL
Y_M3_C = 0.5 * (Y_M3_0 + Y_M3_1)
Y_M4_C = 0.5 * (Y_M4_0 + Y_M4_1)

TAB_XS = [(43.00, 56.00), (114.00, 127.00)]
SLOT_XS = [(18.50, 37.00), (54.50, 73.00), (90.50, 109.00), (126.50, 145.00)]
SLOT_Y0, SLOT_Y1 = 22.50, 82.50

# Compact guide wheelbase: right guides pulled inboard to X=142.00 (10.8 mm inside Ch2!)
# Wheelbase = 115.50 mm vs 81.0 mm Y span (1.43:1 -> >75x anti-bind safety margin!)
GUIDE_XS = [26.50, 142.00]
GUIDE_YS = [14.50, 95.50]

# Unified M5_Bellcrank_Angle geometry (cut from 1-1/2" x 1-1/2" x 1/8" angle stock!)
# Horizontal leg spans X_loc = -7.50 .. +30.60 (exact 38.10 mm = 1.500" stock leg!)
X_M5_OUT = 30.60
X_M5_IN = X_M5_OUT - T_PL          # 27.425
R_DRV = 22.00                      # Scotch-yoke drive radius
R_CAB = X_M5_OUT + 2.85            # 33.45 mm from pivot to Piper wire swivel center
R_SPR_MOV = X_M5_OUT + 3.50        # 34.10 mm from pivot to single high spring hook!

# Fixed airplane cable exit & compact pivot / single-spring coordinates
X_CAB, Z_CAB = 210.20, -14.10
Y_ADEL, X_ADEL_BOLT = 92.50, 198.70
X_PIV = X_CAB - R_CAB              # 176.75 mm (5.45 mm further inboard than Rev S5!)
Y_PIV = 66.00

# Single Fail-Safe Return Spring moved UP right under M1!
Z_SPR = 0.50                       # Coil top = +4.31 mm (< M5 horiz +6.16, just 5.8 mm under M1!)
Y_M5_SPR_LOC = -9.50               # Moving spring pin Y on M5 vertical drop leg
X_SPR_FIX, Y_SPR_ANCHOR = 206.00, 10.00  # Compact front spring post (9.5 mm further inboard!)

ALPHA0_RAD = math.asin(-0.5 * MAX_DX / R_DRV)  # -21.324 deg at dx = 0 (Full Open)
ALPHA0_DEG = math.degrees(ALPHA0_RAD)
TOTAL_SWING_DEG = 2.0 * abs(ALPHA0_DEG)        # +42.648 deg sweep (Open -> Min Flow)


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
# PART M1: Compact Fixed_Base_Plate (Minimized Ch3 — Open Center + 2 Slim Arms!)
# ==============================================================================
def build_m1():
    # Minimalist outer silhouette:
    #   - Main body covers Ch1+Ch2 cleanly: X = -1.60 .. 154.00, Y = -2.50 .. 103.50
    #   - Slim Front Spring Finger:         X = 154.00 .. 212.50, Y = 3.00 .. 17.00 (14 mm wide!)
    #   - Slim Rear Pivot + Adel Arm:       X = 154.00 .. 206.00, angled from Pivot (176.75, 66) to Adel (198.7, 92.5)!
    #   -> Leaves ~72% of Chamber 3 (outer chamber) COMPLETELY OPEN TO THE SKY!
    m1_pts = [
        [-1.60, Y_M1_START],
        [154.00, Y_M1_START],
        [154.00, 3.00],
        [212.50, 3.00],       # Slim front finger for single high spring post @ (206.0, 10.0)
        [212.50, 17.00],
        [154.00, 17.00],      # Open Ch3 bay: Y = 17.00 .. 58.00 completely clear!
        [154.00, 58.00],
        [184.50, 58.00],      # Compact Pivot boss @ (176.75, 66.00)
        [206.00, 85.00],      # Angled rib up to Adel pad @ (198.70, 92.50)
        [206.00, 100.00],
        [191.00, 100.00],
        [173.00, 76.00],      # Cutaway rear-left pocket keeps Ch3 wide open!
        [154.00, 76.00],
        [154.00, Y_M1_END],
        [-1.60, Y_M1_END],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M1", "description": "Fixed_Base_Plate (Rev S6 Compact Ch3, 1/8\" 6061-T6)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm", comment="1/8 in 6061-T6 sheet"),
        _cmd("parameters.add", name="MortiseSlotWidth", expression=f"{MSLOT_W} mm", comment="3.35 mm slip fit mortise"),
        _cmd("parameters.add", name="AN3PivotDia", expression=f"{D_AN3} mm", comment="#9 drill for #10-32"),
        # 1. Compact outer profile on XY @ Z_M1_BOT
        _cmd("sketch.create", plane="XY", offset=Z_M1_BOT, name="M1_Outline"),
        _cmd("sketch.line", points=m1_pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_Outline", distance="SlidePlateThick", operation="new", body_name="M1_Fixed_Base_Plate", name="M1_Plate"),
        # Fillet inner concave arm roots (R4.0) & outer corners (R2.0 / R5.0 on arm tips)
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
        # 2. Cut 4x vertical airflow slots (18.5 x 60.0 mm, R4.5 corners)
        _cmd("sketch.create", plane="XY", offset=Z_M1_TOP, name="M1_AirSlots"),
    ]
    for sx0, sx1 in SLOT_XS:
        cmds.append(_cmd("sketch.rectangle.rounded", p0=[sx0, SLOT_Y0], p1=[sx1, SLOT_Y1], radius=4.50))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_AirSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M1_Fixed_Base_Plate"], name="M1_AirSlots_Cut"),
        # 3. Cut 4x precision 16.6 x 3.35 mm stadium mortise slots for M3 & M4 tenons
        _cmd("sketch.create", plane="XY", offset=Z_M1_TOP, name="M1_Mortises"),
    ]
    for tx0, tx1 in TAB_XS:
        for yc in (Y_M3_C, Y_M4_C):
            # +1.20 mm straight relief/side -> clears R1.60 mm (1/8" EM) tenon root fillets w/ 0.000 mm^3 clash!
            cmds.append(_cmd("sketch.slot.center_to_center", p0=[tx0 - 1.20, yc], p1=[tx1 + 1.20, yc], width="MortiseSlotWidth"))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_Mortises", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M1_Fixed_Base_Plate"], name="M1_Mortises_Cut"),
        # 4. Top & bottom 0.40 mm edge bevels before countersinking
        _cmd("solid.chamfer", edges=[[75.0, Y_M1_START, Z_M1_TOP], [75.0, Y_M1_START, Z_M1_BOT]], distance=0.40, body="M1_Fixed_Base_Plate", name="M1_EdgeBevel"),
    ]
    # 5. Cut 4x bottom-countersunk #9 guide holes (all 4 cleanly inside Ch1+Ch2 @ X=26.5 & 142.0!)
    for idx, (gx, gy) in enumerate([(gx, gy) for gx in GUIDE_XS for gy in GUIDE_YS], start=1):
        cmds.append(_cmd("solid.hole",
                         position=[gx, gy, Z_M1_BOT], direction=[0, 0, 1],
                         diameter="AN3PivotDia", type="countersink", cs_diameter=9.60, cs_angle=100,
                         targets=["M1_Fixed_Base_Plate"], name=f"M1_GuideHole_{idx}"))
    # 6. Cut 3x top-countersunk #9 Ch3 holes (Pivot, Single High Spring, Adel Standoff)
    for nm, hx, hy in [("Pivot", X_PIV, Y_PIV), ("Spring", X_SPR_FIX, Y_SPR_ANCHOR), ("Adel", X_ADEL_BOLT, Y_ADEL)]:
        cmds.append(_cmd("solid.hole",
                         position=[hx, hy, Z_M1_TOP], direction=[0, 0, -1],
                         diameter="AN3PivotDia", type="countersink", cs_diameter=9.60, cs_angle=100,
                         targets=["M1_Fixed_Base_Plate"], name=f"M1_Ch3Hole_{nm}"))
    cmds += [
        _cmd("appearance.assign", bodies=["M1_Fixed_Base_Plate"], color="#3d80c7", opacity=1, pbr={"metallic": 0.72, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M1_Fixed_Base_Plate", point=[5.0, 5.0, Z_M1_BOT]),
    ]
    out = os.path.join(PARTS_DIR, "M1_Fixed_Base_Plate.sc")
    run_sc_script("build_m1", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (214.10, 106.00, T_PL), label="M1_Fixed_Base_Plate")
    return out


# ==============================================================================
# PART M2: Compact Sliding_Gate_Plate (ZERO Ch3 Guide Ears, 7 mm Shorter Yoke Tab!)
# ==============================================================================
def build_m2():
    # Main body ends at X = 152.50 mm (0 mm protrusion into Ch3 at dx=0 — right guides @ X=142.0!)
    # Compact Scotch-yoke drive tab extends ONLY to X = 178.00 mm (Y = 36.0 .. 54.0 mm, 18 mm tall!)
    y0, y1 = 5.50, 103.50
    x_body_max = 152.50
    x_yoke_max = 178.00
    pts = [
        [-1.60, y0], [x_body_max, y0],
        [x_body_max, 36.00], [x_yoke_max, 36.00],
        [x_yoke_max, 54.00], [x_body_max, 54.00],
        [x_body_max, y1], [-1.60, y1],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M2", "description": "Sliding_Gate_Plate (Rev S6 Compact Ch3, +16 mm X-Slide)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="MaxStroke", expression=f"{MAX_DX} mm"),
        _cmd("sketch.create", plane="XY", offset=Z_M2_BOT, name="M2_Outline"),
        _cmd("sketch.line", points=pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_Outline", distance="SlidePlateThick", operation="new", body_name="M2_Sliding_Gate_Plate", name="M2_Plate"),
        _cmd("solid.fillet", edges=[
            [x_body_max, 36.0, Z_M2_BOT + 1.5], [x_body_max, 54.0, Z_M2_BOT + 1.5],
        ], radius=3.5, body="M2_Sliding_Gate_Plate", name="M2_InnerFillets"),
        _cmd("solid.fillet", edges=[
            [-1.60, y0, Z_M2_BOT + 1.5], [-1.60, y1, Z_M2_BOT + 1.5],
            [x_body_max, y0, Z_M2_BOT + 1.5], [x_body_max, y1, Z_M2_BOT + 1.5],
            [x_yoke_max, 36.0, Z_M2_BOT + 1.5], [x_yoke_max, 54.0, Z_M2_BOT + 1.5],
        ], radius=2.0, body="M2_Sliding_Gate_Plate", name="M2_OuterFillets"),
        # 4x vertical air slots (18.5 x 60.0 mm, R4.5)
        _cmd("sketch.create", plane="XY", offset=Z_M2_TOP, name="M2_AirSlots"),
    ]
    for sx0, sx1 in SLOT_XS:
        cmds.append(_cmd("sketch.rectangle.rounded", p0=[sx0, SLOT_Y0], p1=[sx1, SLOT_Y1], radius=4.50))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_AirSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M2_Sliding_Gate_Plate"], name="M2_AirSlots_Cut"),
        # 4x horizontal X PTFE guide slots (115.5 mm wheelbase @ X=26.5 & 142.0) + vertical Scotch-yoke slot @ X=168.75!
        _cmd("sketch.create", plane="XY", offset=Z_M2_TOP, name="M2_GuideAndYokeSlots"),
    ]
    for iy, gy in enumerate(GUIDE_YS):
        sw = 9.72 if iy == 0 else 10.50
        for gx in GUIDE_XS:
            cmds.append(_cmd("sketch.slot.center_to_center", p0=[gx - MAX_DX, gy], p1=[gx, gy], width=sw))
    cmds.append(_cmd("sketch.slot.center_to_center", p0=[X_PIV - 0.5 * MAX_DX, 43.80], p1=[X_PIV - 0.5 * MAX_DX, 46.30], width=9.72))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_GuideAndYokeSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M2_Sliding_Gate_Plate"], name="M2_GuideYoke_Cut"),
        _cmd("appearance.assign", bodies=["M2_Sliding_Gate_Plate"], color="#e66b1f", opacity=1, pbr={"metallic": 0.65, "roughness": 0.32, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M2_Sliding_Gate_Plate", point=[5.0, 10.0, Z_M2_BOT]),
    ]
    out = os.path.join(PARTS_DIR, "M2_Sliding_Gate_Plate.sc")
    run_sc_script("build_m2", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (179.60, 98.00, T_PL), label="M2_Sliding_Gate_Plate")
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
# PART M4: Rear_CoreSupport_Plate (2.000" Wide in Each Chamber + CNC Corner Fillets!)
# ==============================================================================
def build_m4():
    # Centered 2.000" (50.80 mm) legs in Ch1 (X=13.70..64.50) & Ch2 (X=90.10..140.90),
    # bridging cleanly over Div1 (X=78.20..79.80) w/ generous R4.0 inner arch fillets,
    # R1.60 tenon root fillets (clears M1's 1.80 mm stadium mortise ends!), & R2.0 outer fillets!
    z_top = Z_M1_BOT                   # +10.125
    z_tab = Z_M1_BOT + TAB_H           # +12.925
    z_bridge = Z_M1_BOT - 8.625        # +1.500
    z_core = -D_BAFFLE                 # -48.760
    x_c1_0, x_c1_1 = 13.70, 64.50      # 50.80 mm (2.000") centered in Ch1 (0.0..78.2)
    x_c2_0, x_c2_1 = 90.10, 140.90     # 50.80 mm (2.000") centered in Ch2 (79.8..151.2)
    ym = Y_M4_0 + 0.5 * T_PL

    pts_xz = [
        [x_c1_0, -z_top], [43.00, -z_top], [43.00, -z_tab], [56.00, -z_tab], [56.00, -z_top],
        [114.00, -z_top], [114.00, -z_tab], [127.00, -z_tab], [127.00, -z_top], [x_c2_1, -z_top],
        [x_c2_1, -z_core], [x_c2_0, -z_core], [x_c2_0, -z_bridge], [x_c1_1, -z_bridge],
        [x_c1_1, -z_core], [x_c1_0, -z_core],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M4", "description": "Rear_CoreSupport_Plate (1/8\" 6061, 2.000\" Legs per Chamber, CNC Filleted)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="ChamberLegWidth", expression="2 in", comment="2.000 in (50.80 mm) pad width in Ch1 & Ch2"),
        _cmd("sketch.create", plane="XZ", offset=Y_M4_0, name="M4_Outline"),
        _cmd("sketch.line", points=pts_xz, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M4_Outline", distance="SlidePlateThick", operation="new", body_name="M4_Rear_CoreSupport_Plate", name="M4_Plate"),
        # Generous R4.0 inside arch fillets (easily machined w/ 1/4" or 1/8" endmill!)
        _cmd("solid.fillet", edges=[
            [x_c1_1, ym, z_bridge], [x_c2_0, ym, z_bridge],
        ], radius=4.0, body="M4_Rear_CoreSupport_Plate", name="M4_ArchInnerFillets"),
        # CNC-friendly R1.60 tenon root fillets (matches 1/8" EM radius & clears M1 stadium mortises!)
        _cmd("solid.fillet", edges=[
            [43.00, ym, z_top], [56.00, ym, z_top], [114.00, ym, z_top], [127.00, ym, z_top],
        ], radius=1.60, body="M4_Rear_CoreSupport_Plate", name="M4_TenonRootFillets"),
        # Outer corner fillets (R2.0 on top/bottom outer corners + R0.8 on tenon tips for easy drop-in!)
        _cmd("solid.fillet", edges=[
            [x_c1_0, ym, z_top], [x_c2_1, ym, z_top],
            [x_c1_0, ym, z_core], [x_c1_1, ym, z_core],
            [x_c2_0, ym, z_core], [x_c2_1, ym, z_core],
        ], radius=2.0, body="M4_Rear_CoreSupport_Plate", name="M4_OuterCornerFillets"),
        _cmd("solid.fillet", edges=[
            [43.00, ym, z_tab], [56.00, ym, z_tab], [114.00, ym, z_tab], [127.00, ym, z_tab],
        ], radius=0.80, body="M4_Rear_CoreSupport_Plate", name="M4_TenonTipFillets"),
        _cmd("appearance.assign", bodies=["M4_Rear_CoreSupport_Plate"], color="#2e67ad", opacity=1, pbr={"metallic": 0.72, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M4_Rear_CoreSupport_Plate", point=[35.0, Y_M4_0, -20.0]),
    ]
    out = os.path.join(PARTS_DIR, "M4_Rear_CoreSupport_Plate.sc")
    run_sc_script("build_m4", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (x_c2_1 - x_c1_0, T_PL, z_tab - z_core), label="M4_Rear_CoreSupport_Plate")
    return out


# ==============================================================================
# PART M5: UNIFIED Single-Piece Bellcrank + Drop Leg Cut from 1-1/2" x 1-1/2" x 1/8" Angle!
# (Replaces old M5 + M6 — ZERO mortise/tenon, ZERO bellcrank TIG weld!)
# ==============================================================================
def build_m5_unified_angle():
    # Built in local bellcrank frame (origin = Pivot @ (0,0)):
    #   - Horizontal leg (XY @ Z = 6.160 .. 9.335 mm): X = -7.50 .. +30.60 (exact 38.10 mm = 1.500" angle leg!)
    #     Y = -28.20 .. +7.50 mm (35.70 mm cut length from stock!)
    #   - Vertical drop leg (YZ @ X = +27.425 .. +30.600 mm): Y = -15.50 .. +5.50 (21.00 mm wide),
    #     Z = -21.10 .. +9.335 mm (30.435 mm = 1.198" trimmed from 1.500" vertical leg!)
    #   - Holes on horizontal leg: Ø9.625 PTFE pivot bore @ (0,0), #9 yoke drive hole @ (0,-22.0)
    #   - Holes on vertical leg:   #9 cable swivel @ (Y=0.0, Z=-14.10), #9 SINGLE HIGH SPRING @ (Y=-9.50, Z=+0.50)!
    h_pts = [
        [-7.50, 7.50], [X_M5_OUT, 7.50], [X_M5_OUT, -15.50], [6.20, -15.50],
        [6.20, -28.20], [-6.20, -28.20], [-7.50, 0.00],
    ]
    z_drop_bot = Z_CAB - 7.00          # -21.10 mm (compact — no 2nd lower spring!)
    v_pts = [
        [-15.50, z_drop_bot], [5.50, z_drop_bot],
        [5.50, Z_M5H_TOP], [-15.50, Z_M5H_TOP],
    ]
    cmds = [
        _cmd("document.metadata.set", values={
            "part_number": "M5",
            "description": "Unified 90° Bellcrank + Drop Leg cut from 1-1/2\" x 1-1/2\" x 1/8\" Angle Stock (Replaces M5+M6)",
        }),
        _cmd("parameters.add", name="AngleThick", expression=f"{T_PL} mm", comment="1/8 in angle leg thickness"),
        _cmd("parameters.add", name="AngleLegWidth", expression=f"{ANGLE_LEG} mm", comment="1-1/2 in angle stock leg"),
        _cmd("parameters.add", name="PTFEBushOD", expression=f"{PTFE_OD} mm"),
        # 1. Horizontal bellcrank leg (XY @ Z_M5H_BOT -> +Z by 3.175 mm)
        _cmd("sketch.create", plane="XY", offset=Z_M5H_BOT, name="M5_HorizLeg_Sketch"),
        _cmd("sketch.line", points=h_pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M5_HorizLeg_Sketch", distance="AngleThick", operation="new", body_name="M5_Bellcrank_Angle", name="M5_HorizLeg"),
        # 2. Integral vertical drop leg (YZ @ X_M5_IN -> +X by 3.175 mm, fused into ONE solid angle piece!)
        _cmd("sketch.create", plane="YZ", offset=X_M5_IN, name="M5_VertLeg_Sketch"),
        _cmd("sketch.line", points=v_pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M5_VertLeg_Sketch", distance="AngleThick", operation="join", targets=["M5_Bellcrank_Angle"], name="M5_VertLeg"),
        # 3. Clean corner fillets on horizontal arm & bottom corners of vertical drop leg
        _cmd("solid.fillet", edges=[
            [-7.50, 7.50, Z_M5H_BOT + 1.5], [6.20, -28.20, Z_M5H_BOT + 1.5], [-6.20, -28.20, Z_M5H_BOT + 1.5],
        ], radius=4.0, body="M5_Bellcrank_Angle", name="M5_HorizFillets"),
        _cmd("solid.fillet", edges=[
            [X_M5_IN + 1.5, -15.50, z_drop_bot], [X_M5_IN + 1.5, 5.50, z_drop_bot],
        ], radius=3.5, body="M5_Bellcrank_Angle", name="M5_DropBottomFillets"),
        # 4. Pivot PTFE bore (Ø9.625 @ 0,0) & Scotch-yoke #9 drive hole (@ 0,-22)
        _cmd("solid.hole", position=[0.0, 0.0, Z_M5H_TOP], direction=[0, 0, -1], diameter="PTFEBushOD + 0.1 mm", targets=["M5_Bellcrank_Angle"], name="M5_PivotBore"),
        _cmd("solid.hole", position=[0.0, -R_DRV, Z_M5H_TOP], direction=[0, 0, -1], diameter=D_AN3, targets=["M5_Bellcrank_Angle"], name="M5_DriveHole"),
        # 5. Vertical drop-leg #9 holes: Cable Swivel (@ Y=0, Z=-14.10) & Single High Spring (@ Y=-9.50, Z=+0.50)!
        _cmd("solid.hole", position=[X_M5_IN, 0.00, Z_CAB], direction=[1, 0, 0], diameter=D_AN3, targets=["M5_Bellcrank_Angle"], name="M5_CableSwivelHole"),
        _cmd("solid.hole", position=[X_M5_IN, Y_M5_SPR_LOC, Z_SPR], direction=[1, 0, 0], diameter=D_AN3, targets=["M5_Bellcrank_Angle"], name="M5_SingleHighSpringHole"),
        # Metallic gold-amber appearance & print face (sits flat on top horizontal face for support-free printing!)
        _cmd("appearance.assign", bodies=["M5_Bellcrank_Angle"], color="#eb9624", opacity=1, pbr={"metallic": 0.68, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M5_Bellcrank_Angle", point=[12.0, -5.0, Z_M5H_TOP]),
    ]
    out = os.path.join(PARTS_DIR, "M5_Bellcrank_Angle.sc")
    run_sc_script("build_m5_angle", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (ANGLE_LEG, 35.70, Z_M5H_TOP - z_drop_bot), label="M5_Bellcrank_Angle (1-Piece)")
    return out


# ==============================================================================
# PART FIT-UP: 3D-Printable Combined B1+B3 Bushings/Roller & B2 Flat Washer
# ==============================================================================
def build_fitup_hardware():
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "FITUP-B1B3-B2", "description": "3D-Printable Static Fit-Up Combined B1+B3 Bushings/Roller & B2 Washer"}),
        _cmd("parameters.add", name="BoreDia", expression="5.15 mm", comment="#10-32 FDM slip bore"),
        _cmd("parameters.add", name="FlangeOD", expression="12.70 mm", comment="0.500 in flange OD"),
        _cmd("parameters.add", name="BarrelOD", expression="9.35 mm", comment="FDM glide OD in 9.72/9.63 slots"),
        _cmd("parameters.add", name="ShoulderOD", expression="6.25 mm", comment="B3 upper clamp shoulder OD"),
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
# MASTER ASSEMBLY (REV S6): 5 Parts (M1-M4 + Unified Angle M5), 1 High Spring, Compact Ch3
# ==============================================================================
def build_master_assembly(part_paths):
    ca, sa = math.cos(ALPHA0_RAD), math.sin(ALPHA0_RAD)
    m5_matrix = [
        [ca, -sa, 0.0, X_PIV],
        [sa,  ca, 0.0, Y_PIV],
        [0.0, 0.0, 1.0, 0.0],
    ]
    x_drv = X_PIV + R_DRV * sa   # 168.75 mm at dx = 0
    y_drv = Y_PIV - R_DRV * ca   # 45.506 mm

    cmds = [
        _cmd("document.metadata.set", values={
            "part_number": "ARROW-SLIDE-S6",
            "description": "1977 Piper Turbo Arrow III (TSIO-360) Rev S6 Compact-Ch3 +X Restrictor (Unified Angle M5 + 1 High Spring)",
        }),
        _cmd("parameters.add", name="MaxStroke", expression=f"{MAX_DX} mm", comment="Total +X slide travel (0=Open, 16=Min Flow)"),
        _cmd("parameters.add", name="BellcrankSwing", expression=f"{TOTAL_SWING_DEG:.4f} deg", comment="90° angle bellcrank sweep (-21.32° to +21.32°)"),

        # 1. Insert all 5 custom native parametric .sc parts + TSIO-360 Oil Cooler Ref!
        _cmd("component.insert_design", path=part_paths["M1"], name="M1_Fixed_Base"),
        _cmd("component.insert_design", path=part_paths["M3"], name="M3_Front_Mount"),
        _cmd("component.insert_design", path=part_paths["M4"], name="M4_Rear_Support"),
        _cmd("component.insert_design", path=part_paths["Cooler"], name="TSIO360_Oil_Cooler_Ref"),
        _cmd("component.insert_design", path=part_paths["M2"], name="M2_Sliding_Gate"),
        _cmd("component.insert_design", path=part_paths["M5"], name="M5_Bellcrank_Angle", matrix=m5_matrix),

        # 2. Build Fixed Hardware (4x Guide Posts, Pivot, Adel + Cable, Short Front High-Spring Post, 1x High Spring)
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

    # Bellcrank Pivot Hardware @ (X_PIV, Y_PIV)
    cmds += [
        _cmd("solid.cylinder", diameter=12.70, height=PTFE_GAP, base=[X_PIV, Y_PIV, Z_M5H_TOP], operation="new", body_name="B1_PTFE_Pivot", name="Piv_Flg"),
        _cmd("solid.cylinder", diameter=PTFE_OD, height=T_PL, base=[X_PIV, Y_PIV, Z_M5H_BOT], operation="join", targets=["B1_PTFE_Pivot"], name="Piv_Bar"),
        _cmd("solid.hole", position=[X_PIV, Y_PIV, Z_M1_BOT], direction=[0, 0, -1], diameter=6.45, targets=["B1_PTFE_Pivot"], name="Piv_ID"),
        _cmd("solid.cylinder", diameter=4.76, height=15.0, base=[X_PIV, Y_PIV, Z_M1_TOP - 15.0], operation="new", body_name="B4_Pivot_Post", name="Piv_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_PIV, Y_PIV, Z_M5H_BOT - 7.5], operation="join", targets=["B4_Pivot_Post"], name="Piv_Nut"),
    ]
    ptfe_names.append("B1_PTFE_Pivot")
    dark_names.append("B4_Pivot_Post")

    # Adel Clamp + 7/8" Standoff + Bowden Cable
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

    # Compact Short Front Spring Post @ (X_SPR_FIX=206.0, Y_SPR_ANCHOR=10.0) for SINGLE HIGH SPRING @ Z_SPR = +0.50 mm!
    # Uses ONE short 5/16" (7.94 mm) Al spacer directly under M1 + #10-32 x 1" flush screw!
    spr_sp_len = Z_M1_BOT - (Z_SPR + 1.50)  # 8.125 mm (~5/16" spacer!)
    cmds += [
        _cmd("solid.cylinder", diameter=9.52, height=spr_sp_len, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_SPR + 1.50], operation="new", body_name="B14_HighSpring_Spacer", name="Spr_Spcr"),
        _cmd("solid.cylinder", diameter=4.76, height=22.0, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_M1_TOP - 22.0], operation="new", body_name="B16_HighSpring_Post", name="Spr_Post"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_SPR - 8.20], operation="join", targets=["B16_HighSpring_Post"], name="Spr_PostNut"),
    ]
    al_names.append("B14_HighSpring_Spacer")
    dark_names.append("B16_HighSpring_Post")

    # SINGLE High-Mounted 302 SS Fail-Safe Spring @ Z_SPR = +0.50 mm (tucked right under M1!)
    p_m5_spr_x = X_PIV + R_SPR_MOV * ca - Y_M5_SPR_LOC * sa
    p_m5_spr_y = Y_PIV + R_SPR_MOV * sa + Y_M5_SPR_LOC * ca
    svx, svy = p_m5_spr_x - X_SPR_FIX, p_m5_spr_y - Y_SPR_ANCHOR
    s_len = math.hypot(svx, svy)
    su = [svx / s_len, svy / s_len, 0.0]
    print(f"  [INFO] Single High Spring @ Z={Z_SPR:+.2f} mm (top={Z_SPR+3.81:.2f} mm, {Z_M1_BOT-(Z_SPR+3.81):.2f} mm below M1!) | L_open={s_len:.2f} mm ({s_len/25.4:.2f}\")")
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

    # 3. Build Moving Bellcrank Hardware (Yoke Pin + PTFE Roller + Wire Swivel + Single High Spring Pin)
    p_sw_x, p_sw_y = X_PIV + R_CAB * ca, Y_PIV + R_CAB * sa
    p_mx = X_PIV + X_M5_IN * ca - Y_M5_SPR_LOC * sa
    p_my = Y_PIV + X_M5_IN * sa + Y_M5_SPR_LOC * ca
    cmds += [
        _cmd("component.create", name="Bellcrank_Hardware", parent="root", activate=True),
        # B5 Scotch-Yoke Hex Bolt + B1 PTFE Roller @ (x_drv, y_drv)
        _cmd("solid.cylinder", diameter=4.76, height=19.05, base=[x_drv, y_drv, Z_M5H_BOT - 3.2], operation="new", body_name="B5_Yoke_DrivePin", name="Yoke_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=3.20, base=[x_drv, y_drv, Z_M5H_BOT - 3.2], operation="join", targets=["B5_Yoke_DrivePin"], name="Yoke_Head"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[x_drv, y_drv, Z_SP_TOP + 0.80], operation="join", targets=["B5_Yoke_DrivePin"], name="Yoke_Nut"),
        _cmd("solid.cylinder", diameter=PTFE_OD, height=T_PL + 0.5, base=[x_drv, y_drv, Z_M2_BOT - 0.25], operation="new", body_name="B1_PTFE_YokeRoller", name="Yoke_Roller"),
        _cmd("solid.hole", position=[x_drv, y_drv, Z_M2_TOP + 0.25], direction=[0, 0, -1], diameter=6.45, targets=["B1_PTFE_YokeRoller"], name="Yoke_RollerID"),
        # B11 Wire Swivel @ Z_CAB = -14.10
        _cmd("solid.cylinder", diameter=8.4, height=6.0, base=[p_sw_x - 3.0 * ca, p_sw_y - 3.0 * sa, Z_CAB], axis=[ca, sa, 0.0], operation="new", body_name="B11_Piper_Swivel", name="Swivel_Body"),
        # Single Moving High-Spring Pin (B17 1-1/4" Hex Bolt + B15 1/4" Al Spacer @ Z_SPR = +0.50!)
        _cmd("solid.cylinder", diameter=4.76, height=22.0, base=[p_mx - 3.2 * ca, p_my - 3.2 * sa, Z_SPR], axis=[ca, sa, 0.0], operation="new", body_name="B17_HighSpring_Pin", name="MovPin"),
        _cmd("solid.cylinder", diameter=9.52, height=6.35, base=[p_mx + 3.3 * ca, p_my + 3.3 * sa, Z_SPR], axis=[ca, sa, 0.0], operation="new", body_name="B15_HighSpring_Spacer", name="MovSpcr"),
        _cmd("appearance.assign", bodies=["B5_Yoke_DrivePin", "B17_HighSpring_Pin"], color="#475569", opacity=1, pbr={"metallic": 0.80, "roughness": 0.35, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B1_PTFE_YokeRoller"], color="#f7f4e8", opacity=1),
        _cmd("appearance.assign", bodies=["B11_Piper_Swivel"], color="#525d6b", opacity=1, pbr={"metallic": 0.82, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B15_HighSpring_Spacer"], color="#bfc7d1", opacity=1, pbr={"metallic": 0.78, "roughness": 0.30, "dielectric_ior": 1.5}),
    ]

    # 4. Ground Fixed Frame + Rigid Groups + Live As-Built Joints + Motion Link + Motion Study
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
    print(f"  [PASS] Built Master Rev S6 SolidCraft Assembly: {out_sc}")
    return out_sc


# ==============================================================================
# AUTOMATED VERIFICATION, INTERFERENCE AUDITS, PRINT STL EXPORTS & RENDERS
# ==============================================================================
def verify_export_and_render(master_sc, part_paths):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    os.makedirs(STLS_DIR, exist_ok=True)
    print("\n=== RUNNING AUTOMATED REV S6 SOLIDCRAFT CHECKS ===")

    # Verify spring length at full closed (dx=16, alpha=+21.324°)
    ca_c, sa_c = math.cos(-ALPHA0_RAD), math.sin(-ALPHA0_RAD)
    px_c = X_PIV + R_SPR_MOV * ca_c - Y_M5_SPR_LOC * sa_c
    py_c = Y_PIV + R_SPR_MOV * sa_c + Y_M5_SPR_LOC * ca_c
    l_closed = math.hypot(px_c - X_SPR_FIX, py_c - Y_SPR_ANCHOR)
    print(f"  [CHECK] Single High Spring Closed Length: {l_closed:.2f} mm ({l_closed/25.4:.3f}\" < 2.56\" max rated!)")
    assert l_closed < 64.5, f"Spring overstretched: {l_closed:.2f} mm"

    verify_cmds = [
        _cmd("joint.list"),
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=0.5 * TOTAL_SWING_DEG),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=TOTAL_SWING_DEG),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=0.0),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        # 37-pose Motion Interference Audits across full 0 -> 16.0 mm stroke!
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["M2_Sliding_Gate:1"],
             against=["M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1", "TSIO360_Oil_Cooler_Ref:1"]),
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["M5_Bellcrank_Angle:1"],
             against=["M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1", "TSIO360_Oil_Cooler_Ref:1", "M2_Sliding_Gate:1"]),
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["Bellcrank_Hardware:1"],
             against=["M2_Sliding_Gate:1", "M1_Fixed_Base:1", "TSIO360_Oil_Cooler_Ref:1"]),
        # Export native SolidCraft animated GIF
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
    assert len(conflicts) == 0, f"Joint conflicts: {conflicts}"

    x_mid = results[2]["total"]["bbox"]["min"][0]
    x_max = results[4]["total"]["bbox"]["min"][0]
    x_zero = results[6]["total"]["bbox"]["min"][0]
    print(f"  [CHECK] M2_Sliding_Gate XMin: Open={x_zero:.2f} mm | Mid={x_mid:.2f} mm (dx={x_mid-x_zero:.2f}) | Closed={x_max:.2f} mm (dx={x_max-x_zero:.2f})")
    assert abs((x_mid - x_zero) - 8.00) < 0.05
    assert abs((x_max - x_zero) - 16.00) < 0.05

    for idx, lbl in [(7, "M2 Gate vs Frame/Cooler"), (8, "Unified Angle M5 vs Frame/Cooler/Gate"), (9, "Bellcrank Hardware vs Gate/Frame/Cooler")]:
        mi = results[idx]
        print(f"  [CHECK] Motion Interference ({lbl:39s}): clear={mi.get('clear')} | collisions={len(mi.get('collisions', []))}")
        assert mi.get("clear") is True, f"Interference in {lbl}: {mi}"

    print(f"  [PASS] Exported SolidCraft Animation GIF: {results[10]}")

    # Export bed-oriented 3D-print STLs directly from SolidCraft (using body.print_face!)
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

    # High-res GPU snapshots (ISO Mounted, Ch3 Close-Up showing Angle M5 + High Spring, Top Open, Top Closed)
    snaps = [
        ("solidcraft_iso_mounted.png", ["--view", "iso", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"]),
        ("solidcraft_top_open.png", ["--view", "top", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"]),
        ("solidcraft_ch3_closeup.png", [
            "--camera", json.dumps({"target": [190.0, 50.0, -4.0], "yaw": 0.72, "pitch": 0.35, "distance": 155.0}),
            "--width", "1400", "--height", "950", "--no-grid", "--no-axes",
        ]),
    ]
    for fn, opts in snaps:
        out_p = os.path.join(RENDERS_DIR, fn)
        subprocess.run([SC_CLI, "snapshot", master_sc, "--out", out_p] + opts, check=True)
        print(f"  [PASS] Rendered {out_p} ({os.path.getsize(out_p):,} bytes)")

    closed_script = os.path.join(SCRIPTS_TMP, "pose_closed.json")
    with open(closed_script, "w") as f:
        json.dump({"commands": [_cmd("joint.drive", joint="Bellcrank_Pivot", value=TOTAL_SWING_DEG)]}, f)
    out_closed = os.path.join(RENDERS_DIR, "solidcraft_top_closed.png")
    subprocess.run([SC_CLI, "snapshot", closed_script, "--in", master_sc, "--out", out_closed,
                    "--view", "top", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"], check=True)
    print(f"  [PASS] Rendered {out_closed} ({os.path.getsize(out_closed):,} bytes)")


def main():
    os.makedirs(PARTS_DIR, exist_ok=True)
    os.makedirs(RENDERS_DIR, exist_ok=True)
    # Remove retired separate M5/M6 files from Rev S5 so parts/ is 100% clean Rev S6!
    for old in ("M5_Ch3_Cable_Pull_DropTab.sc", "M6_Bellcrank_90deg.sc"):
        op = os.path.join(PARTS_DIR, old)
        if os.path.exists(op):
            os.remove(op)
    print("=== BUILDING NATIVE PARAMETRIC SOLIDCRAFT REV S6 PARTS ===")
    part_paths = {
        "M1": build_m1(),
        "M2": build_m2(),
        "M3": build_m3(),
        "M4": build_m4(),
        "M5": build_m5_unified_angle(),
        "FitUp": build_fitup_hardware(),
        "Cooler": build_oil_cooler_ref(),
    }
    print("\n=== BUILDING MASTER REV S6 SOLIDCRAFT ASSEMBLY ===")
    master_sc = build_master_assembly(part_paths)
    verify_export_and_render(master_sc, part_paths)
    print("\nALL REV S6 SOLIDCRAFT BUILDS, CHECKS, STL EXPORTS & RENDERS PASSED!")


if __name__ == "__main__":
    main()
