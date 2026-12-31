#!/usr/bin/env python3
"""
Native Parametric SolidCraft CAD Project Generator & Automated Verification Suite
for the 1977 Piper Turbo Arrow III (PA-28R-201T / Continental TSIO-360)
Rev S5 Flat 1/8" 6061-T6 Tab-and-Slot +X Sliding-Gate Oil Cooler Restrictor.

Coordinate Convention (Right-Handed Z-Up SolidCraft CAD Frame):
  X = Left-to-Right across cooler chambers (Ch1 -> Ch2 -> Ch3: -1.60 .. 220.00 mm)
  Y = Front-to-Rear (Front Cylinder Wall @ Y=0 -> Rear Firewall @ Y=105.0 mm)
  Z = Vertical UP above cooler fins (Cooler Core Top = -48.76, Div1 Rim = 0.00,
      Div2 Rim = +9.47, M6 = +6.16..+9.335, M1 = +10.125..+13.300, M2 = +14.09..+17.265)

Generates:
  parts/M1_Fixed_Base_Plate.sc
  parts/M2_Sliding_Gate_Plate.sc
  parts/M3_Front_Mount_Plate.sc
  parts/M4_Rear_CoreSupport_Plate.sc
  parts/M5_Ch3_Cable_Pull_DropTab.sc
  parts/M6_Bellcrank_90deg.sc
  parts/FitUp_B1B3_B2_Hardware.sc
  parts/TSIO360_Oil_Cooler_Ref.sc
  Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc   (Full Assembly w/ Live Joints & Motion Study)
  renders/*.png & renders/solidcraft_stroke_animation.gif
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
SCRIPTS_TMP = os.path.join(THIS_DIR, "_scripts_tmp")

# Shared Rev S5 geometry constants (exact 1-to-1 match with FreeCAD Rev S5)
T_PL = 3.175
TAB_H = 2.80
MSLOT_W = 3.35
PTFE_GAP = 0.79
PTFE_OD = 9.525
SP_LEN = 4.76
D_AN3 = 4.98
D_COND = 6.35
MAX_DX = 16.00
D_BAFFLE = 48.76
DIV2_H = 58.23
DIV2_EXT = DIV2_H - D_BAFFLE  # +9.47 mm

Z_M1_BOT = 10.125
Z_M1_TOP = Z_M1_BOT + T_PL    # 13.300
Z_M2_BOT = Z_M1_TOP + PTFE_GAP  # 14.090
Z_M2_TOP = Z_M2_BOT + T_PL    # 17.265
Z_SP_TOP = Z_M1_TOP + SP_LEN  # 18.060
Z_M6_TOP = Z_M1_BOT - PTFE_GAP  # 9.335
Z_M6_BOT = Z_M6_TOP - T_PL    # 6.160

Y_M1_START = -2.50
Y_M1_END = 103.50
Y_M3_0, Y_M3_1 = 1.75, 1.75 + T_PL
Y_M4_0, Y_M4_1 = 86.40, 86.40 + T_PL
Y_M3_C = 0.5 * (Y_M3_0 + Y_M3_1)
Y_M4_C = 0.5 * (Y_M4_0 + Y_M4_1)

TAB_XS = [(43.00, 56.00), (114.00, 127.00)]
SLOT_XS = [(18.50, 37.00), (54.50, 73.00), (90.50, 109.00), (126.50, 145.00)]
SLOT_Y0, SLOT_Y1 = 22.50, 82.50
CH3_POCKETS = [
    (162.00, 10.00, 205.50, 55.50, 4.5),
    (159.00, 60.50, 171.50, 84.00, 4.5),
    (193.00, 60.50, 211.00, 84.00, 4.5),
]
GUIDE_XS = [26.50, 152.00]
GUIDE_YS = [14.50, 95.50]

X_PIV, Y_PIV = 182.20, 66.00
R_DRV, R_CAB = 22.00, 28.00
R_SPR_MOV = R_CAB + 5.50  # 33.50
X_CAB, Z_CAB = 210.20, -14.10
Z_SPR1, Z_SPR2 = -14.10, -25.60
Y_ADEL, X_ADEL_BOLT = 92.50, 198.70
X_SPR_FIX, Y_SPR_ANCHOR = 215.50, 10.50

ALPHA0_RAD = math.asin(-0.5 * MAX_DX / R_DRV)  # -21.324 deg at dx = 0.0 (full open)
ALPHA0_DEG = math.degrees(ALPHA0_RAD)
TOTAL_SWING_DEG = 2.0 * abs(ALPHA0_DEG)        # +42.648 deg from full open to full closed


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
# PART M1: Fixed_Base_Plate (221.60 x 106.00 x 3.175 mm)
# ==============================================================================
def build_m1():
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M1", "description": "Fixed_Base_Plate (1/8\" 6061-T6, 4 Slots + Skel Ch3 + 4 Mortises)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm", comment="1/8 in 6061-T6 sheet"),
        _cmd("parameters.add", name="MortiseSlotWidth", expression=f"{MSLOT_W} mm", comment="3.35 mm slip fit mortise"),
        _cmd("parameters.add", name="AN3PivotDia", expression=f"{D_AN3} mm", comment="#9 drill for #10-32"),
        # 1. Base rectangular plate profile with R1.5 corner fillets on XY @ Z = Z_M1_BOT
        _cmd("sketch.create", plane="XY", offset=Z_M1_BOT, name="M1_Outline"),
        _cmd("sketch.rectangle.rounded", p0=[-1.60, Y_M1_START], p1=[220.00, Y_M1_END], radius=1.50),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_Outline", distance="SlidePlateThick", operation="new", body_name="M1_Fixed_Base_Plate", name="M1_Plate"),
        # 2. Cut 4x vertical airflow slots (18.5 x 60.0 mm, R4.5 corners) + 3x Skeletonized Ch3 pockets
        _cmd("sketch.create", plane="XY", offset=Z_M1_TOP, name="M1_AirSlots"),
    ]
    for sx0, sx1 in SLOT_XS:
        cmds.append(_cmd("sketch.rectangle.rounded", p0=[sx0, SLOT_Y0], p1=[sx1, SLOT_Y1], radius=4.50))
    for px0, py0, px1, py1, pr in CH3_POCKETS:
        cmds.append(_cmd("sketch.rectangle.rounded", p0=[px0, py0], p1=[px1, py1], radius=pr))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_AirSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M1_Fixed_Base_Plate"], name="M1_AirSlots_Cut"),
        # 3. Cut 4x precision 16.6 x 3.35 mm stadium mortise slots for M3 & M4 tenons
        _cmd("sketch.create", plane="XY", offset=Z_M1_TOP, name="M1_Mortises"),
    ]
    for tx0, tx1 in TAB_XS:
        for yc in (Y_M3_C, Y_M4_C):
            cmds.append(_cmd("sketch.slot.center_to_center", p0=[tx0 - 0.125, yc], p1=[tx1 + 0.125, yc], width="MortiseSlotWidth"))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M1_Mortises", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M1_Fixed_Base_Plate"], name="M1_Mortises_Cut"),
        # 4. Top & bottom 0.40 mm edge bevels BEFORE countersinking (matches MR-1 CNC order!)
        _cmd("solid.chamfer", edges=[[110.0, Y_M1_START, Z_M1_TOP], [110.0, Y_M1_START, Z_M1_BOT]], distance=0.40, body="M1_Fixed_Base_Plate", name="M1_EdgeBevel"),
    ]
    # 5. Cut 4x bottom-countersunk #9 guide holes (100° csk from Z_M1_BOT going +Z)
    for idx, (gx, gy) in enumerate([(gx, gy) for gx in GUIDE_XS for gy in GUIDE_YS], start=1):
        cmds.append(_cmd("solid.hole",
                         position=[gx, gy, Z_M1_BOT], direction=[0, 0, 1],
                         diameter="AN3PivotDia", type="countersink", cs_diameter=9.60, cs_angle=100,
                         targets=["M1_Fixed_Base_Plate"], name=f"M1_GuideHole_{idx}"))
    # 6. Cut 3x top-countersunk #9 Ch3 holes (Bellcrank Pivot, Front Spring Post, Adel Standoff: 100° csk from Z_M1_TOP going -Z)
    for nm, hx, hy in [("Pivot", X_PIV, Y_PIV), ("Spring", X_SPR_FIX, Y_SPR_ANCHOR), ("Adel", X_ADEL_BOLT, Y_ADEL)]:
        cmds.append(_cmd("solid.hole",
                         position=[hx, hy, Z_M1_TOP], direction=[0, 0, -1],
                         diameter="AN3PivotDia", type="countersink", cs_diameter=9.60, cs_angle=100,
                         targets=["M1_Fixed_Base_Plate"], name=f"M1_Ch3Hole_{nm}"))
    # 7. Metallic Alodine blue appearance & print face!
    cmds += [
        _cmd("appearance.assign", bodies=["M1_Fixed_Base_Plate"], color="#3d80c7", opacity=1, pbr={"metallic": 0.72, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M1_Fixed_Base_Plate", point=[5.0, 5.0, Z_M1_BOT]),
    ]
    out = os.path.join(PARTS_DIR, "M1_Fixed_Base_Plate.sc")
    run_sc_script("build_m1", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (221.60, 106.00, T_PL), label="M1_Fixed_Base_Plate")
    return out


# ==============================================================================
# PART M2: Sliding_Gate_Plate (186.60 x 98.00 x 3.175 mm @ dx = 0)
# ==============================================================================
def build_m2():
    y0, y1 = 5.50, 103.50
    pts = [
        [-1.60, y0], [164.00, y0], [164.00, 22.50], [152.00, 22.50],
        [152.00, 35.00], [185.00, 35.00], [185.00, 55.00], [152.00, 55.00],
        [152.00, 87.50], [164.00, 87.50], [164.00, y1], [-1.60, y1],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M2", "description": "Sliding_Gate_Plate (+16 mm X-Slide, Notched Ch3 Edge)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="MaxStroke", expression=f"{MAX_DX} mm"),
        _cmd("sketch.create", plane="XY", offset=Z_M2_BOT, name="M2_Outline"),
        _cmd("sketch.line", points=pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_Outline", distance="SlidePlateThick", operation="new", body_name="M2_Sliding_Gate_Plate", name="M2_Plate"),
        # Vertical corner fillets at inner concave roots (R3.5) and outer corners (R1.5)
        _cmd("solid.fillet", edges=[
            [152.0, 22.5, Z_M2_BOT + 1.5], [152.0, 35.0, Z_M2_BOT + 1.5],
            [152.0, 55.0, Z_M2_BOT + 1.5], [152.0, 87.5, Z_M2_BOT + 1.5],
        ], radius=3.0, body="M2_Sliding_Gate_Plate", name="M2_InnerFillets"),
        _cmd("solid.fillet", edges=[
            [-1.6, y0, Z_M2_BOT + 1.5], [-1.6, y1, Z_M2_BOT + 1.5],
            [185.0, 35.0, Z_M2_BOT + 1.5], [185.0, 55.0, Z_M2_BOT + 1.5],
        ], radius=1.5, body="M2_Sliding_Gate_Plate", name="M2_OuterFillets"),
        # 4x vertical air slots (18.5 x 60.0 mm, R4.5)
        _cmd("sketch.create", plane="XY", offset=Z_M2_TOP, name="M2_AirSlots"),
    ]
    for sx0, sx1 in SLOT_XS:
        cmds.append(_cmd("sketch.rectangle.rounded", p0=[sx0, SLOT_Y0], p1=[sx1, SLOT_Y1], radius=4.50))
    cmds += [
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M2_AirSlots", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M2_Sliding_Gate_Plate"], name="M2_AirSlots_Cut"),
        # 4x horizontal X PTFE guide slots + 1x vertical Scotch-yoke slot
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
    _check_bbox(res["bodies"][0], (186.60, 98.00, T_PL), label="M2_Sliding_Gate_Plate")
    return out


# ==============================================================================
# PART M3: Front_Mount_Plate (132.00 x 3.175 x 40.925 mm — Exact 3.000" Ears + 2 Tenons)
# ==============================================================================
def build_m3():
    # Drawn in XZ plane at Y = Y_M3_0, extruded +Y by T_PL!
    # REMEMBER SolidCraft XZ plane rule: sketch_x = +X, sketch_y = -Z, normal = +Y!
    z_top = Z_M1_BOT                   # +10.125
    z_tab = Z_M1_BOT + TAB_H           # +12.925
    z_bridge = Z_M1_BOT - 8.625        # +1.500
    z_body = Z_M1_BOT - 14.50          # -4.375
    z_ear_bot = -28.00                 # -(18.0 + 10.0)
    # Build clean continuous closed perimeter in (X, -Z) coordinates!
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
        # 2x slotted mounting holes (9.0 x 5.16 mm @ X=47.50 & 123.70, Z=-18.0 -> sketch_y = +18.0!)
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
# PART M4: Rear_CoreSupport_Plate (147.00 x 3.175 x 61.685 mm — Rests on Core @ Z=-48.76)
# ==============================================================================
def build_m4():
    z_top = Z_M1_BOT                   # +10.125
    z_tab = Z_M1_BOT + TAB_H           # +12.925
    z_bridge = Z_M1_BOT - 8.625        # +1.500
    z_core = -D_BAFFLE                 # -48.760
    pts_xz = [
        [2.00, -z_top], [43.00, -z_top], [43.00, -z_tab], [56.00, -z_tab], [56.00, -z_top],
        [114.00, -z_top], [114.00, -z_tab], [127.00, -z_tab], [127.00, -z_top], [149.00, -z_top],
        [149.00, -z_core], [83.00, -z_core], [83.00, -z_bridge], [75.00, -z_bridge],
        [75.00, -z_core], [2.00, -z_core],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M4", "description": "Rear_CoreSupport_Plate (1/8\" 6061, Core Header Pads + 2 Tenons)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("sketch.create", plane="XZ", offset=Y_M4_0, name="M4_Outline"),
        _cmd("sketch.line", points=pts_xz, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M4_Outline", distance="SlidePlateThick", operation="new", body_name="M4_Rear_CoreSupport_Plate", name="M4_Plate"),
        _cmd("appearance.assign", bodies=["M4_Rear_CoreSupport_Plate"], color="#2e67ad", opacity=1, pbr={"metallic": 0.72, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M4_Rear_CoreSupport_Plate", point=[30.0, Y_M4_0, -20.0]),
    ]
    out = os.path.join(PARTS_DIR, "M4_Rear_CoreSupport_Plate.sc")
    run_sc_script("build_m4", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (147.00, T_PL, 61.685), label="M4_Rear_CoreSupport_Plate")
    return out


# ==============================================================================
# PART M6: Bellcrank_90deg (Local Zero Frame — Pivot @ (0,0), Drive @ (0,-22), Mortise @ X=23.56)
# ==============================================================================
def build_m6():
    # Built in local bellcrank coords (origin = pivot, XY plane @ Z=Z_M6_BOT..Z_M6_TOP) so
    # assembly placement rotates it cleanly to ALPHA0_DEG (-21.324°) at (X_PIV, Y_PIV)!
    x_m5_out = 25.15
    x_m5_c = x_m5_out - 0.5 * T_PL     # 23.5625
    pts = [
        [-7.50, 7.50], [28.50, 7.50], [28.50, -19.00], [6.20, -19.00],
        [6.20, -28.20], [-6.20, -28.20], [-7.50, 0.00],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M6", "description": "Bellcrank_90deg (1/8\" 6061, Under M1 + 1 Mortise)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("parameters.add", name="PTFEBushOD", expression=f"{PTFE_OD} mm"),
        _cmd("parameters.add", name="MortiseSlotWidth", expression=f"{MSLOT_W} mm"),
        _cmd("sketch.create", plane="XY", offset=Z_M6_BOT, name="M6_Outline"),
        _cmd("sketch.line", points=pts, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M6_Outline", distance="SlidePlateThick", operation="new", body_name="M6_Bellcrank_90deg", name="M6_Plate"),
        _cmd("solid.fillet", edges=[
            [-7.50, 7.50, Z_M6_BOT + 1.5], [28.50, 7.50, Z_M6_BOT + 1.5],
            [28.50, -19.00, Z_M6_BOT + 1.5], [6.20, -28.20, Z_M6_BOT + 1.5], [-6.20, -28.20, Z_M6_BOT + 1.5],
        ], radius=4.0, body="M6_Bellcrank_90deg", name="M6_CornerFillets"),
        # Pivot PTFE bore (Ø9.625 @ 0,0) & Drive Pin #9 hole (Ø4.98 @ 0,-22)
        _cmd("solid.hole", position=[0.0, 0.0, Z_M6_TOP], direction=[0, 0, -1], diameter="PTFEBushOD + 0.1 mm", targets=["M6_Bellcrank_90deg"], name="M6_PivotBore"),
        _cmd("solid.hole", position=[0.0, -R_DRV, Z_M6_TOP], direction=[0, 0, -1], diameter=D_AN3, targets=["M6_Bellcrank_90deg"], name="M6_DriveHole"),
        # Precision 14.6 x 3.35 mm stadium mortise slot for M5 tenon
        _cmd("sketch.create", plane="XY", offset=Z_M6_TOP, name="M6_Mortise"),
        _cmd("sketch.slot.center_to_center", p0=[x_m5_c, -12.625], p1=[x_m5_c, -1.375], width="MortiseSlotWidth"),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M6_Mortise", distance="SlidePlateThick + 2 mm", direction="negative", operation="cut", targets=["M6_Bellcrank_90deg"], name="M6_Mortise_Cut"),
        _cmd("appearance.assign", bodies=["M6_Bellcrank_90deg"], color="#eb9624", opacity=1, pbr={"metallic": 0.65, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M6_Bellcrank_90deg", point=[12.0, -5.0, Z_M6_BOT]),
    ]
    out = os.path.join(PARTS_DIR, "M6_Bellcrank_90deg.sc")
    run_sc_script("build_m6", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (36.00, 35.70, T_PL), label="M6_Bellcrank_90deg")
    return out


# ==============================================================================
# PART M5: Ch3_Cable_Pull_DropTab (Built in M6 Local Frame so it plugs straight into M6!)
# ==============================================================================
def build_m5():
    # YZ plane at X = x_m5_in = 21.975, extruded +X by T_PL (= 25.15)!
    # SolidCraft YZ plane: sketch_x = +Y, sketch_y = +Z, normal = +X!
    x_m5_in = 25.15 - T_PL             # 21.975
    z_top = Z_M6_BOT                   # +6.160
    z_tab = Z_M6_BOT + TAB_H           # +8.960 (0.375 mm recessed below M6 top +9.335!)
    z_bot = Z_SPR2 - 7.50              # -33.100
    pts_yz = [
        [-19.00, z_bot], [5.50, z_bot], [5.50, z_top], [-1.50, z_top],
        [-1.50, z_tab], [-12.50, z_tab], [-12.50, z_top], [-19.00, z_top],
    ]
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "M5", "description": "Ch3_Cable_Pull_DropTab (1/8\" 6061, 1 Tenon + 3x #9 Holes)"}),
        _cmd("parameters.add", name="SlidePlateThick", expression=f"{T_PL} mm"),
        _cmd("sketch.create", plane="YZ", offset=x_m5_in, name="M5_Outline"),
        _cmd("sketch.line", points=pts_yz, closed=True),
        _cmd("sketch.finish"),
        _cmd("solid.extrude", sketch="M5_Outline", distance="SlidePlateThick", operation="new", body_name="M5_Ch3_Cable_Pull_DropTab", name="M5_Plate"),
        # 3x #9 holes: Cable Swivel @ (Y=0, Z=-14.10), Dual Springs @ (Y=-13.0, Z=-14.10 & -25.60)
        _cmd("solid.hole", position=[x_m5_in, 0.00, Z_CAB], direction=[1, 0, 0], diameter=D_AN3, targets=["M5_Ch3_Cable_Pull_DropTab"], name="M5_CableSwivelHole"),
        _cmd("solid.hole", position=[x_m5_in, -13.00, Z_SPR1], direction=[1, 0, 0], diameter=D_AN3, targets=["M5_Ch3_Cable_Pull_DropTab"], name="M5_SpringHole_Upper"),
        _cmd("solid.hole", position=[x_m5_in, -13.00, Z_SPR2], direction=[1, 0, 0], diameter=D_AN3, targets=["M5_Ch3_Cable_Pull_DropTab"], name="M5_SpringHole_Lower"),
        _cmd("appearance.assign", bodies=["M5_Ch3_Cable_Pull_DropTab"], color="#d94e1f", opacity=1, pbr={"metallic": 0.65, "roughness": 0.32, "dielectric_ior": 1.5}),
        _cmd("body.print_face", body="M5_Ch3_Cable_Pull_DropTab", point=[x_m5_in, -5.0, -5.0]),
    ]
    out = os.path.join(PARTS_DIR, "M5_Ch3_Cable_Pull_DropTab.sc")
    run_sc_script("build_m5", cmds, save_path=out)
    res = eval_sc_design(out)
    _check_bbox(res["bodies"][0], (T_PL, 24.50, 42.06), label="M5_Ch3_Cable_Pull_DropTab")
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
        # 1. Combined B1+B3 Guide/Pivot (at X=0, Y=0, Z=0..5.00)
        _cmd("solid.cylinder", diameter="FlangeOD", height=0.80, base=[0, 0, 0], operation="new", body_name="B1_B3_GuidePivot_5x", name="GP_Flange"),
        _cmd("solid.cylinder", diameter="BarrelOD", height=3.20, base=[0, 0, 0.80], operation="join", targets=["B1_B3_GuidePivot_5x"], name="GP_Barrel"),
        _cmd("solid.cylinder", diameter="ShoulderOD", height=1.00, base=[0, 0, 4.00], operation="join", targets=["B1_B3_GuidePivot_5x"], name="GP_Shoulder"),
        _cmd("solid.hole", position=[0, 0, 5.00], direction=[0, 0, -1], diameter="BoreDia", targets=["B1_B3_GuidePivot_5x"], name="GP_Bore"),
        # 2. Combined B1+B3 Scotch-Yoke Drive Roller (at X=20, Y=0, Z=0..8.85)
        _cmd("solid.cylinder", diameter="BarrelOD", height=8.00, base=[20, 0, 0], operation="new", body_name="B1_B3_YokeRoller_1x", name="YR_Barrel"),
        _cmd("solid.cylinder", diameter="ShoulderOD", height=0.85, base=[20, 0, 8.00], operation="join", targets=["B1_B3_YokeRoller_1x"], name="YR_Shoulder"),
        _cmd("solid.hole", position=[20, 0, 8.85], direction=[0, 0, -1], diameter="BoreDia", targets=["B1_B3_YokeRoller_1x"], name="YR_Bore"),
        # 3. B2 Top Flat Cushion Washer (at X=40, Y=0, Z=0..0.80)
        _cmd("solid.cylinder", diameter="FlangeOD", height=0.80, base=[40, 0, 0], operation="new", body_name="B2_TopWasher_5x", name="B2_Disc"),
        _cmd("solid.hole", position=[40, 0, 0.80], direction=[0, 0, -1], diameter=6.75, targets=["B2_TopWasher_5x"], name="B2_Bore"),
        # Appearances & Print Faces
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
# REFERENCE: Caliper-Verified 3-Chamber TSIO-360 Oil Cooler + Baffles (Native SolidCraft!)
# ==============================================================================
def build_oil_cooler_ref():
    t_sh = 1.60
    h_sh = 105.00
    w_sh = 206.00
    # Oil Cooler Core sits below Z = -48.76 (from Z=-48.76 down to Z=-105.76, X=0..210, Y=4..91)
    cmds = [
        _cmd("document.metadata.set", values={"part_number": "TSIO360-REF", "description": "1977 Piper Turbo Arrow III TSIO-360 3-Chamber Oil Cooler Reference"}),
        # Core perimeter headers & 8 oil bar rows (X=0..210, Y=4..91, Z=-105.76..-48.76)
        _cmd("solid.box", length=199.0, width=75.0, height=45.0, corner=[5.5, 10.0, -105.76], operation="new", body_name="OilCooler_Core", name="Core_FinBlock"),
        _cmd("solid.box", length=210.0, width=6.5, height=57.0, corner=[0.0, 4.0, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_FrontHeader"),
        _cmd("solid.box", length=210.0, width=6.5, height=57.0, corner=[0.0, 84.5, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_RearHeader"),
        _cmd("solid.box", length=6.0, width=76.0, height=57.0, corner=[0.0, 9.5, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_LeftBar"),
        _cmd("solid.box", length=6.0, width=76.0, height=57.0, corner=[204.0, 9.5, -105.76], operation="join", targets=["OilCooler_Core"], name="Core_RightBar"),
    ]
    # 8 visual oil fin channels recessed cleanly at Z = -60.76..-48.76
    for row_i in range(8):
        ry = 11.5 + row_i * 9.2
        cmds.append(_cmd("solid.box", length=199.0, width=4.8, height=12.0, corner=[5.5, ry, -60.76], operation="join", targets=["OilCooler_Core"], name=f"Core_FinRow_{row_i+1}"))

    # Baffle Left Outer Wall (X = -1.60..0.00, Y = 0..105, Z = -48.76..0.00)
    cmds += [
        _cmd("solid.box", length=t_sh, width=h_sh, height=D_BAFFLE, corner=[-t_sh, 0.0, -D_BAFFLE], operation="new", body_name="Baffle_LeftOuter", name="Baffle_LeftWall"),
        # Baffle Divider 1 (Ch1/Ch2 @ X = 78.20..79.80, Z = -48.76..0.00 -> Div1 rim @ Z = 0.00!)
        _cmd("solid.box", length=t_sh, width=h_sh, height=D_BAFFLE, corner=[78.20, 0.0, -D_BAFFLE], operation="new", body_name="Baffle_Divider1", name="Baffle_Div1Wall"),
        # Baffle Divider 2 (Ch2/Ch3 @ X = 151.20..152.80, Z = -48.76..+9.47 -> Caliper 58.23 mm above fins!)
        _cmd("solid.box", length=t_sh, width=h_sh, height=DIV2_H, corner=[151.20, 0.0, -D_BAFFLE], operation="new", body_name="Baffle_Divider2", name="Baffle_Div2Wall"),
        # Front Cylinder Wall (Y = -1.60..0.00, Z = -48.76..0.00, w/ exact 3.000" mount bolt holes @ X=47.50, 123.70, 199.90, Z=-18.0!)
        _cmd("solid.box", length=w_sh + 16.0, width=t_sh, height=D_BAFFLE, corner=[-10.0, -t_sh, -D_BAFFLE], operation="new", body_name="Baffle_FrontCylinderWall", name="Baffle_FrontWall"),
        _cmd("solid.hole", position=[47.50, -t_sh, -18.0], direction=[0, 1, 0], diameter=5.16, targets=["Baffle_FrontCylinderWall"], name="FrontBolt_Ch1"),
        _cmd("solid.hole", position=[123.70, -t_sh, -18.0], direction=[0, 1, 0], diameter=5.16, targets=["Baffle_FrontCylinderWall"], name="FrontBolt_Ch2"),
        _cmd("solid.hole", position=[199.90, -t_sh, -18.0], direction=[0, 1, 0], diameter=5.16, targets=["Baffle_FrontCylinderWall"], name="FrontBolt_Ch3"),
        # Rear Firewall Wall (Y = 105.00..106.60, Z = -60.0..+45.0, w/ exact Ch3 cable pass-through hole @ X=210.20, Z=-14.10!)
        _cmd("solid.box", length=w_sh + 24.0, width=t_sh, height=105.0, corner=[-10.0, h_sh, -60.0], operation="new", body_name="Baffle_FirewallWall", name="Baffle_Firewall"),
        _cmd("solid.hole", position=[X_CAB, h_sh, Z_CAB], direction=[0, 1, 0], diameter=13.0, targets=["Baffle_FirewallWall"], name="Firewall_CableHole"),
        # Clean metallic appearances (semi-transparent firewall so Ch3 cable exit is crystal clear!)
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
# MASTER ASSEMBLY: Complete Parametric Rev S5 Assembly w/ Live Joints & Motion Study
# ==============================================================================
def build_master_assembly(part_paths):
    ca, sa = math.cos(ALPHA0_RAD), math.sin(ALPHA0_RAD)
    # 3x4 rigid matrix placing M6/M5 local frame at (X_PIV, Y_PIV, 0) rotated by ALPHA0_DEG (-21.324°) about +Z!
    # Right-handed rotation about +Z: [ca, -sa, 0, X_PIV; sa, ca, 0, Y_PIV; 0, 0, 1, 0]
    m6_matrix = [
        [ca, -sa, 0.0, X_PIV],
        [sa,  ca, 0.0, Y_PIV],
        [0.0, 0.0, 1.0, 0.0],
    ]
    x_drv = X_PIV + R_DRV * sa   # 174.20 at dx = 0 (since local (0, -R_DRV) -> (R_DRV*sa, -R_DRV*ca)!)
    y_drv = Y_PIV - R_DRV * ca   # 45.506

    cmds = [
        _cmd("document.metadata.set", values={
            "part_number": "ARROW-SLIDE-S5",
            "description": "1977 Piper Turbo Arrow III (TSIO-360) Rev S5 +X Sliding-Gate Oil Cooler Restrictor",
        }),
        _cmd("parameters.add", name="MaxStroke", expression=f"{MAX_DX} mm", comment="Total +X slide travel (0=41.8% open, 16=11.8% min floor)"),
        _cmd("parameters.add", name="BellcrankSwing", expression=f"{TOTAL_SWING_DEG:.4f} deg", comment="90° bellcrank sweep from -21.32° to +21.32°"),

        # 1. Insert all native parametric .sc subparts cleanly as linked components!
        _cmd("component.insert_design", path=part_paths["M1"], name="M1_Fixed_Base"),
        _cmd("component.insert_design", path=part_paths["M3"], name="M3_Front_Mount"),
        _cmd("component.insert_design", path=part_paths["M4"], name="M4_Rear_Support"),
        _cmd("component.insert_design", path=part_paths["Cooler"], name="TSIO360_Oil_Cooler_Ref"),
        _cmd("component.insert_design", path=part_paths["M2"], name="M2_Sliding_Gate"),
        _cmd("component.insert_design", path=part_paths["M6"], name="M6_Bellcrank", matrix=m6_matrix),
        _cmd("component.insert_design", path=part_paths["M5"], name="M5_DropTab", matrix=m6_matrix),

        # 2. Build Fixed Hardware (B1/B2/B3/B4/B6/B7 guide posts + B8 Adel + B9/B10 + B12 Cable + Front Spring Post)
        _cmd("component.create", name="Fixed_Hardware_B1_B19", parent="root", activate=True),
    ]

    # 4x Guide Post Hardware stacks (B1 PTFE flanged bushing, B2 PTFE top washer, B3 SS sleeve, B4 screw, B6 washer, B7 castle nut)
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
        _cmd("solid.cylinder", diameter=12.70, height=PTFE_GAP, base=[X_PIV, Y_PIV, Z_M6_TOP], operation="new", body_name="B1_PTFE_Pivot", name="Piv_Flg"),
        _cmd("solid.cylinder", diameter=PTFE_OD, height=T_PL, base=[X_PIV, Y_PIV, Z_M6_BOT], operation="join", targets=["B1_PTFE_Pivot"], name="Piv_Bar"),
        _cmd("solid.hole", position=[X_PIV, Y_PIV, Z_M1_BOT], direction=[0, 0, -1], diameter=6.45, targets=["B1_PTFE_Pivot"], name="Piv_ID"),
        _cmd("solid.cylinder", diameter=4.76, height=15.0, base=[X_PIV, Y_PIV, Z_M1_TOP - 15.0], operation="new", body_name="B4_Pivot_Post", name="Piv_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_PIV, Y_PIV, Z_M6_BOT - 7.5], operation="join", targets=["B4_Pivot_Post"], name="Piv_Nut"),
    ]
    ptfe_names.append("B1_PTFE_Pivot")
    dark_names.append("B4_Pivot_Post")

    # B8 Blue Fluorosilicone 1/4" Adel Clamp + B9 7/8" Standoff + B10 1-1/2" Screw + B12 Bowden Cable
    adel_sp_len = Z_M1_BOT - (Z_CAB + 1.10)  # ~23.1 mm
    cmds += [
        _cmd("solid.cylinder", diameter=9.52, height=adel_sp_len, base=[X_ADEL_BOLT, Y_ADEL, Z_CAB + 1.10], operation="new", body_name="B9_Adel_Standoff", name="Adel_Spcr"),
        _cmd("solid.cylinder", diameter=4.76, height=38.0, base=[X_ADEL_BOLT, Y_ADEL, Z_M1_TOP - 38.0], operation="new", body_name="B10_Adel_Bolt", name="Adel_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_ADEL_BOLT, Y_ADEL, Z_CAB - 7.50], operation="join", targets=["B10_Adel_Bolt"], name="Adel_Nut"),
        # Blue Adel clamp body around cable @ (X_CAB, Y_ADEL, Z_CAB)
        _cmd("solid.cylinder", diameter=11.0, height=12.7, base=[X_CAB, Y_ADEL - 6.35, Z_CAB], axis=[0, 1, 0], operation="new", body_name="B8_Adel_Clamp", name="Adel_Loop"),
        _cmd("solid.box", length=14.5, width=12.7, height=2.2, corner=[X_ADEL_BOLT - 4.5, Y_ADEL - 6.35, Z_CAB - 1.1], operation="join", targets=["B8_Adel_Clamp"], name="Adel_Tang"),
        _cmd("solid.hole", position=[X_CAB, Y_ADEL - 6.35, Z_CAB], direction=[0, 1, 0], diameter=6.45, targets=["B8_Adel_Clamp"], name="Adel_CableBore"),
        # B12 1/4" PTFE Push-Pull Bowden Cable conduit exiting firewall
        _cmd("solid.cylinder", diameter=D_COND, height=58.0, base=[X_CAB, Y_ADEL - 6.4, Z_CAB], axis=[0, 1, 0], operation="new", body_name="B12_Bowden_Cable", name="Cable_Jacket"),
        # Front Dual-Spring Anchor Post (B16 2" Flush Screw + B9 7/8" Top Spacer + B14 5/16" Mid Spacer)
        _cmd("solid.cylinder", diameter=9.52, height=Z_M1_BOT - (Z_SPR1 + 1.50), base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_SPR1 + 1.50], operation="new", body_name="B9_Spring_TopSpacer", name="Spr_SpcrTop"),
        _cmd("solid.cylinder", diameter=9.52, height=8.50, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_SPR2 + 1.50], operation="new", body_name="B14_Spring_MidSpacer", name="Spr_SpcrMid"),
        _cmd("solid.cylinder", diameter=4.76, height=48.0, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_M1_TOP - 48.0], operation="new", body_name="B16_Spring_Post", name="Spr_Post"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[X_SPR_FIX, Y_SPR_ANCHOR, Z_SPR2 - 8.70], operation="join", targets=["B16_Spring_Post"], name="Spr_PostNut"),
    ]
    al_names += ["B9_Adel_Standoff", "B9_Spring_TopSpacer", "B14_Spring_MidSpacer"]
    dark_names += ["B10_Adel_Bolt", "B16_Spring_Post"]

    # Dual Parallel 302 SS Fail-Safe Springs (B13 visual cylinders connecting front post to M5 at dx=0!)
    p_m5_spr_x = X_PIV + R_SPR_MOV * ca - (-13.0) * sa
    p_m5_spr_y = Y_PIV + R_SPR_MOV * sa + (-13.0) * ca
    svx, svy = p_m5_spr_x - X_SPR_FIX, p_m5_spr_y - Y_SPR_ANCHOR
    s_len = math.hypot(svx, svy)
    su = [svx / s_len, svy / s_len, 0.0]
    for si, zs in enumerate((Z_SPR1, Z_SPR2), start=1):
        cmds.append(_cmd("solid.cylinder", diameter=7.62, height=s_len - 8.0,
                         base=[X_SPR_FIX + 4.0 * su[0], Y_SPR_ANCHOR + 4.0 * su[1], zs],
                         axis=su, operation="new", body_name=f"B13_ReturnSpring_{si}", name=f"Spring_{si}"))
    cmds += [
        _cmd("appearance.assign", bodies=ptfe_names, color="#f7f4e8", opacity=1),
        _cmd("appearance.assign", bodies=ss_names, color="#cfd8e3", opacity=1, pbr={"metallic": 0.85, "roughness": 0.25, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=al_names, color="#bfc7d1", opacity=1, pbr={"metallic": 0.78, "roughness": 0.30, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=dark_names, color="#475569", opacity=1, pbr={"metallic": 0.80, "roughness": 0.35, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B8_Adel_Clamp"], color="#1e6bd6", opacity=1),
        _cmd("appearance.assign", bodies=["B12_Bowden_Cable"], color="#1f242b", opacity=1),
        _cmd("appearance.assign", bodies=["B13_ReturnSpring_1", "B13_ReturnSpring_2"], color="#e3bd26", opacity=1, pbr={"metallic": 0.85, "roughness": 0.25, "dielectric_ior": 1.5}),
    ]

    # 3. Build Moving Bellcrank Hardware (B5 Scotch-Yoke Drive Pin + B1 PTFE Roller + B11 Wire Swivel + B15/B17 Moving Spring Pins)
    cmds += [
        _cmd("component.create", name="Bellcrank_Hardware_B5_B11_B17", parent="root", activate=True),
        # B5 Scotch-Yoke Hex Bolt + B1 PTFE Roller @ (x_drv, y_drv)
        _cmd("solid.cylinder", diameter=4.76, height=19.05, base=[x_drv, y_drv, Z_M6_BOT - 3.2], operation="new", body_name="B5_Yoke_DrivePin", name="Yoke_Bolt"),
        _cmd("solid.cylinder", diameter=9.60, height=3.20, base=[x_drv, y_drv, Z_M6_BOT - 3.2], operation="join", targets=["B5_Yoke_DrivePin"], name="Yoke_Head"),
        _cmd("solid.cylinder", diameter=9.60, height=6.35, base=[x_drv, y_drv, Z_SP_TOP + 0.80], operation="join", targets=["B5_Yoke_DrivePin"], name="Yoke_Nut"),
        _cmd("solid.cylinder", diameter=PTFE_OD, height=T_PL + 0.5, base=[x_drv, y_drv, Z_M2_BOT - 0.25], operation="new", body_name="B1_PTFE_YokeRoller", name="Yoke_Roller"),
        _cmd("solid.hole", position=[x_drv, y_drv, Z_M2_TOP + 0.25], direction=[0, 0, -1], diameter=6.45, targets=["B1_PTFE_YokeRoller"], name="Yoke_RollerID"),
        _cmd("appearance.assign", bodies=["B5_Yoke_DrivePin"], color="#475569", opacity=1, pbr={"metallic": 0.80, "roughness": 0.35, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B1_PTFE_YokeRoller"], color="#f7f4e8", opacity=1),
    ]
    # B11 Wire Swivel & B15/B17 Moving Spring Pins on M5
    p_sw_x, p_sw_y = X_PIV + R_CAB * ca, Y_PIV + R_CAB * sa
    cmds += [
        _cmd("solid.cylinder", diameter=8.4, height=6.0, base=[p_sw_x - 3.0 * ca, p_sw_y - 3.0 * sa, Z_CAB], axis=[ca, sa, 0.0], operation="new", body_name="B11_Piper_Swivel", name="Swivel_Body"),
        _cmd("appearance.assign", bodies=["B11_Piper_Swivel"], color="#525d6b", opacity=1, pbr={"metallic": 0.82, "roughness": 0.30, "dielectric_ior": 1.5}),
    ]
    for si, zs in enumerate((Z_SPR1, Z_SPR2), start=1):
        p_mx = X_PIV + 21.975 * ca - (-13.0) * sa
        p_my = Y_PIV + 21.975 * sa + (-13.0) * ca
        cmds += [
            _cmd("solid.cylinder", diameter=4.76, height=22.0, base=[p_mx - 3.2 * ca, p_my - 3.2 * sa, zs], axis=[ca, sa, 0.0], operation="new", body_name=f"B17_SpringPin_{si}", name=f"MovPin_{si}"),
            _cmd("solid.cylinder", diameter=9.52, height=6.35, base=[p_mx + 3.3 * ca, p_my + 3.3 * sa, zs], axis=[ca, sa, 0.0], operation="new", body_name=f"B15_SpringSpacer_{si}", name=f"MovSpcr_{si}"),
        ]
    cmds += [
        _cmd("appearance.assign", bodies=["B17_SpringPin_1", "B17_SpringPin_2"], color="#475569", opacity=1, pbr={"metallic": 0.80, "roughness": 0.35, "dielectric_ior": 1.5}),
        _cmd("appearance.assign", bodies=["B15_SpringSpacer_1", "B15_SpringSpacer_2"], color="#bfc7d1", opacity=1, pbr={"metallic": 0.78, "roughness": 0.30, "dielectric_ior": 1.5}),
    ]

    # 4. Ground Fixed Structure + Create Rigid Groups + Live Working Slider & Revolute Joints + Motion Link + Motion Study!
    cmds += [
        _cmd("component.activate", component="root"),
        _cmd("occurrence.ground", occurrence="M1_Fixed_Base:1", grounded=True),
        _cmd("joint.rigid_group", occurrences=[
            "M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1",
            "TSIO360_Oil_Cooler_Ref:1", "Fixed_Hardware_B1_B19:1",
        ]),
        _cmd("joint.rigid_group", occurrences=[
            "M6_Bellcrank:1", "M5_DropTab:1", "Bellcrank_Hardware_B5_B11_B17:1",
        ]),
        # Live +X Sliding Gate Joint (as_built keeps exact dx=0 starting pose, 0.0 .. 16.0 mm along +X!)
        _cmd("joint.as_built", type="slider", name="Gate_X_Slide", limits=[[0.0, MAX_DX]],
             a="M1_Fixed_Base", b="M2_Sliding_Gate",
             at={"occurrence": "M1_Fixed_Base", "point": [GUIDE_XS[0], GUIDE_YS[0], Z_M2_BOT], "z": [1, 0, 0]}),
        # Live 90° Bellcrank Pivot Joint (as_built keeps exact -21.324° open pose -> sweeps +42.648° to +21.324°!)
        _cmd("joint.as_built", type="revolute", name="Bellcrank_Pivot", limits=[[0.0, TOTAL_SWING_DEG]],
             a="M1_Fixed_Base", b="M6_Bellcrank",
             at={"occurrence": "M1_Fixed_Base", "point": [X_PIV, Y_PIV, Z_M6_TOP], "z": [0, 0, 1]}),
        # Kinematic Motion Link: Driving Bellcrank_Pivot (0..42.65°) smoothly drives Gate_X_Slide (0..16.0 mm)!
        _cmd("joint.motion_link", a="Bellcrank_Pivot", b="Gate_X_Slide", ratio=MAX_DX / TOTAL_SWING_DEG),
        # Built-In Motion Study (FULL OPEN -> FULL CLOSED -> HOLD -> FULL OPEN!)
        _cmd("motion.study", name="Restrictor_Stroke", steps=36, keys=[
            {"joint": "Bellcrank_Pivot", "points": [[0, 0.0], [3, 0.0], [16, TOTAL_SWING_DEG], [21, TOTAL_SWING_DEG], [34, 0.0], [36, 0.0]]},
        ]),
    ]

    out_sc = os.path.join(THIS_DIR, "Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor.sc")
    run_sc_script("build_master_assembly", cmds, save_path=out_sc)
    print(f"  [PASS] Built Master SolidCraft Assembly: {out_sc}")
    return out_sc


# ==============================================================================
# AUTOMATED VERIFICATION, KINEMATIC SWEEP, INTERFERENCE CHECK & RENDERS
# ==============================================================================
def verify_and_render_assembly(master_sc):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    print("\n=== RUNNING AUTOMATED SOLIDCRAFT CHECKS (DOF, DRIVE, INTERFERENCE, PRINT FACES) ===")
    verify_cmds = [
        _cmd("joint.list"),
        # Drive to Mid-Stroke (21.324° -> expect Gate_X_Slide = 8.00 mm!)
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=0.5 * TOTAL_SWING_DEG),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        # Drive to Full Restricted (42.648° -> expect Gate_X_Slide = 16.00 mm!)
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=TOTAL_SWING_DEG),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        # Return to Full Open (0.0° -> Gate_X_Slide = 0.00 mm)
        _cmd("joint.drive", joint="Bellcrank_Pivot", value=0.0),
        _cmd("occurrence.properties", occurrence="M2_Sliding_Gate:1"),
        # Full Motion Interference Audit: M2_Sliding_Gate vs M1/M3/M4/OilCooler across ALL 36 steps!
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["M2_Sliding_Gate:1"],
             against=["M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1", "TSIO360_Oil_Cooler_Ref:1"]),
        # Full Motion Interference Audit: M6_Bellcrank & M5_DropTab vs M1/M3/M4/OilCooler across ALL 36 steps!
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["M6_Bellcrank:1", "M5_DropTab:1"],
             against=["M1_Fixed_Base:1", "M3_Front_Mount:1", "M4_Rear_Support:1", "TSIO360_Oil_Cooler_Ref:1"]),
        # Full Motion Interference Audit: Yoke Roller & Drive Pin vs M2_Sliding_Gate across ALL 36 steps!
        _cmd("motion.interference", study="Restrictor_Stroke",
             occurrences=["Bellcrank_Hardware_B5_B11_B17:1"],
             against=["M2_Sliding_Gate:1"]),
        # Export native SolidCraft animated GIF driven by the live assembly joints!
        _cmd("motion.export_animation", study="Restrictor_Stroke",
             path=os.path.join(RENDERS_DIR, "solidcraft_stroke_animation.gif"),
             camera={"target": [110.0, 52.0, -8.0], "yaw": 0.65, "pitch": 0.65, "distance": 325.0},
             width=960, height=600, samples=37, fps=14, grid=False, axes=False),
    ]
    res = run_sc_script("verify_assembly", verify_cmds, extra_args=["--in", master_sc])
    results = res if isinstance(res, list) else res["results"]

    jlist = results[0]
    conflicts = jlist.get("conflicts", [])
    print(f"  [CHECK] Joints={len(jlist.get('joints', []))} | Links={len(jlist.get('links', []))} | Conflicts={len(conflicts)}")
    assert len(conflicts) == 0, f"Joint conflicts detected: {conflicts}"

    d_mid, prop_mid = results[1], results[2]
    d_max, prop_max = results[3], results[4]
    d_zero, prop_zero = results[5], results[6]
    x_zero = prop_zero["total"]["bbox"]["min"][0]
    x_mid = prop_mid["total"]["bbox"]["min"][0]
    x_max = prop_max["total"]["bbox"]["min"][0]
    print(f"  [CHECK] M2_Sliding_Gate XMin: Open={x_zero:.2f} mm | Mid={x_mid:.2f} mm (dx={x_mid-x_zero:.2f}) | Closed={x_max:.2f} mm (dx={x_max-x_zero:.2f})")
    assert abs((x_mid - x_zero) - 8.00) < 0.05, f"Mid stroke wrong: {x_mid - x_zero}"
    assert abs((x_max - x_zero) - 16.00) < 0.05, f"Full stroke wrong: {x_max - x_zero}"

    mi_gate = results[7]
    mi_bc = results[8]
    mi_yoke = results[9]
    print(f"  [CHECK] Motion Interference (M2 Gate vs Frame/Cooler):      clear={mi_gate.get('clear')} | collisions={len(mi_gate.get('collisions', []))}")
    print(f"  [CHECK] Motion Interference (M6+M5 vs Frame/Cooler):        clear={mi_bc.get('clear')} | collisions={len(mi_bc.get('collisions', []))}")
    print(f"  [CHECK] Motion Interference (Yoke Roller vs M2 Yoke Slot):  clear={mi_yoke.get('clear')} | collisions={len(mi_yoke.get('collisions', []))}")
    assert mi_gate.get("clear") is True, f"M2 Gate interference: {mi_gate}"
    assert mi_bc.get("clear") is True, f"M6+M5 interference: {mi_bc}"
    assert mi_yoke.get("clear") is True, f"Yoke roller interference: {mi_yoke}"

    anim_r = results[10]
    print(f"  [PASS] Exported SolidCraft Animation GIF: {anim_r}")

    # Render crisp high-res ISO + Top-Down Open + Top-Down Closed snapshots!
    snaps = [
        ("solidcraft_iso_mounted.png", ["--view", "iso", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"]),
        ("solidcraft_top_open.png", ["--view", "top", "--width", "1400", "--height", "950", "--no-grid", "--no-axes"]),
    ]
    for fn, opts in snaps:
        out_p = os.path.join(RENDERS_DIR, fn)
        subprocess.run([SC_CLI, "snapshot", master_sc, "--out", out_p] + opts, check=True)
        print(f"  [PASS] Rendered {out_p} ({os.path.getsize(out_p):,} bytes)")

    # Render Top-Down CLOSED (dx = 16.0 mm) via a 1-step drive script on top of master_sc!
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
    print("=== BUILDING NATIVE PARAMETRIC SOLIDCRAFT REV S5 PARTS ===")
    part_paths = {
        "M1": build_m1(),
        "M2": build_m2(),
        "M3": build_m3(),
        "M4": build_m4(),
        "M5": build_m5(),
        "M6": build_m6(),
        "FitUp": build_fitup_hardware(),
        "Cooler": build_oil_cooler_ref(),
    }
    print("\n=== BUILDING MASTER SOLIDCRAFT ASSEMBLY W/ LIVE JOINTS & MOTION STUDY ===")
    master_sc = build_master_assembly(part_paths)
    verify_and_render_assembly(master_sc)
    print("\nALL SOLIDCRAFT BUILDS, KINEMATIC DRIVES, INTERFERENCE AUDITS & RENDERS PASSED!")


if __name__ == "__main__":
    main()
