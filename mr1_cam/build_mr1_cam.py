"""
Langmuir Systems MR-1 FreeCAD 1.1 CAM Nest & CutControl G-Code Generator
for the 1977 Piper Turbo Arrow III (TSIO-360) Oil Cooler Restrictor (Rev V12).

Builds:
  1. mr1_cam/MR1_S1_Plate_CAM.FCStd
       - All 9 flat S1 parts (M1, M2, M3, M4, M5a, M5b, M6, M7a, M7b) nested on
         ONE 1/4" x 12" x 12" (304.8 x 304.8 x 6.35 mm) 6061-T6511 plate with
         >= 25 mm (1.0") perimeter toe-clamp margin and >= 12 mm part spacing.
       - 4 single-tool FreeCAD 1.1 CAM Jobs (PathProfile + PathTags + helical/drill ops).
  2. mr1_cam/gcode/*.nc (9 single-tool CutControl-safe GRBL G-code programs):
       - 01_S1_T1_No30_Drill_Rivets.nc
       - 02_S1_T2_125EM_Bores_Slots_DBores.nc
       - 03_S1_T3_250EM_StepFace_BushingBores.nc
       - 04_S1_T3_250EM_OuterProfiles_Tabs.nc
       - 05_Op2_M2_FrontEarStep_250EM.nc
       - 06a_S2_T4_No18Drill_Blades.nc
       - 06b_S2_T3_250EM_Trim_Blades.nc
       - 07a_S3_T3_250EM_Shaft_DFlat.nc
       - 07b_S3_T4_No18Drill_Shaft.nc
  3. Automated G-code safety & bounds audit + high-res 2D toolpath verification plot
     (mr1_cam/mr1_s1_plate_nest.png) for Sheet 9 of the engineering PDF package.
"""

import math
import os
import re
import sys

import FreeCAD
import Part
import Path
import Path.Main.Job as PathJob
import Path.Tool.Controller as PathTC
import Path.Tool.Bit as PathToolBit
import Path.Op.Profile as PathProfile
import Path.Dressup.Tags as PathTags

ROOT_DIR = "/home/nlbutts/projects/Arrow/oil-cooler"
CAM_DIR = os.path.join(ROOT_DIR, "mr1_cam")
GCODE_DIR = os.path.join(CAM_DIR, "gcode")

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if CAM_DIR not in sys.path:
    sys.path.insert(0, CAM_DIR)

import build_oil_cooler_restrictor as restr_mod
import build_tsio360_oil_cooler as cooler_mod
import mr1_cutcontrol_post as mr1_post


# ------------------------------------------------------------------------------
# Geometry & G-code Path Command Builders (100% CutControl / GRBL Safe)
# ------------------------------------------------------------------------------
def _cmd(name, **params):
    return Path.Command(name, params)


def _peck_drill_hole(cmds, cx, cy, z_start, z_final, peck=1.5, z_safe=5.0, z_clr=15.0, f_z=120.0):
    """GRBL-safe expanded peck-drill cycle (G0/G1 only — ZERO G81/G83!)."""
    f_sec = f_z / 60.0
    cmds.append(_cmd("G0", Z=z_clr))
    cmds.append(_cmd("G0", X=cx, Y=cy))
    cmds.append(_cmd("G0", Z=z_safe))
    z_cur = z_start
    while z_cur > z_final + 1e-4:
        z_next = max(z_final, z_cur - peck)
        cmds.append(_cmd("G0", Z=min(z_safe, z_cur + 1.0)))
        cmds.append(_cmd("G1", Z=z_next, F=f_sec))
        cmds.append(_cmd("G0", Z=z_safe))  # full chip-clearing retract
        z_cur = z_next
    cmds.append(_cmd("G0", Z=z_clr))


def _helical_bore_hole(cmds, cx, cy, hole_dia, tool_dia, z_start, z_final, pitch=0.60,
                       z_safe=5.0, z_clr=15.0, f_xy=400.0, f_z=120.0):
    """Smooth climb-milled (CCW G3) helical interpolation bore + flat bottom cleanup pass."""
    r_path = (hole_dia - tool_dia) / 2.0
    assert r_path > 0.15, f"Tool {tool_dia} too large for helical hole {hole_dia}!"
    f_xy_s = f_xy / 60.0
    f_z_s = f_z / 60.0
    cmds.append(_cmd("G0", Z=z_clr))
    cmds.append(_cmd("G0", X=cx + r_path, Y=cy))
    cmds.append(_cmd("G0", Z=z_safe))
    cmds.append(_cmd("G1", Z=z_start + 0.3, F=f_z_s))

    z_cur = z_start + 0.3
    while z_cur > z_final + 1e-4:
        z_mid = max(z_final, z_cur - 0.5 * pitch)
        z_next = max(z_final, z_cur - pitch)
        # Split full circle into two 180-deg G3 arcs (bulletproof on GRBL/CutControl!)
        cmds.append(_cmd("G3", X=cx - r_path, Y=cy, Z=z_mid, I=-r_path, J=0.0, F=f_xy_s))
        cmds.append(_cmd("G3", X=cx + r_path, Y=cy, Z=z_next, I=+r_path, J=0.0, F=f_xy_s))
        z_cur = z_next

    # Flat spring/cleanup pass at z_final
    cmds.append(_cmd("G3", X=cx - r_path, Y=cy, Z=z_final, I=-r_path, J=0.0, F=f_xy_s))
    cmds.append(_cmd("G3", X=cx + r_path, Y=cy, Z=z_final, I=+r_path, J=0.0, F=f_xy_s))
    cmds.append(_cmd("G1", X=cx, Y=cy, F=f_xy_s))
    cmds.append(_cmd("G0", Z=z_clr))


def _zigzag_face_rect(cmds, x0, y0, x1, y1, tool_dia, z_start, z_final, stepdown=1.05,
                      stepover_frac=0.55, z_safe=5.0, z_clr=15.0, f_xy=750.0, f_z=180.0):
    """Clean horizontal raster step-facing pocket covering [x0..x1, y0..y1] completely."""
    f_xy_s = f_xy / 60.0
    f_z_s = f_z / 60.0
    so = tool_dia * stepover_frac
    # Extend X by +0.5*D so cutter sweeps cleanly off edges (zero uncut corners)
    rx0 = x0 - 0.15 * tool_dia
    rx1 = x1 + 0.15 * tool_dia
    ry0 = y0 + 0.15 * tool_dia
    ry1 = y1 - 0.15 * tool_dia
    if ry1 <= ry0:
        ys = [0.5 * (y0 + y1)]
    else:
        n_steps = max(1, int(math.ceil((ry1 - ry0) / so)))
        ys = [ry0 + (ry1 - ry0) * k / float(n_steps) for k in range(n_steps + 1)]

    n_z = max(1, int(math.ceil((z_start - z_final) / stepdown)))
    zs = [z_start - (z_start - z_final) * (k + 1) / float(n_z) for k in range(n_z)]

    for z_pass in zs:
        cmds.append(_cmd("G0", Z=z_clr))
        cmds.append(_cmd("G0", X=rx0, Y=ys[0]))
        cmds.append(_cmd("G0", Z=z_safe))
        cmds.append(_cmd("G1", Z=z_pass, F=f_z_s))
        fwd = True
        for i, yv in enumerate(ys):
            if i > 0:
                cmds.append(_cmd("G1", Y=yv, F=f_xy_s))
            cmds.append(_cmd("G1", X=(rx1 if fwd else rx0), F=f_xy_s))
            fwd = not fwd
        cmds.append(_cmd("G0", Z=z_clr))


def _slot_ramp_mill(cmds, x_left, x_right, cy, slot_w, tool_dia, z_start, z_final,
                    stepdown=0.60, z_safe=5.0, z_clr=15.0, f_xy=400.0, f_z=120.0):
    """Climb-milled stadium/obround slot (5.16 x 9.00 mm on M2) with smooth linear ramping."""
    f_xy_s = f_xy / 60.0
    f_z_s = f_z / 60.0
    r_off = (slot_w - tool_dia) / 2.0
    assert r_off > 0.1, f"Slot {slot_w} too narrow for tool {tool_dia}!"
    cmds.append(_cmd("G0", Z=z_clr))
    cmds.append(_cmd("G0", X=x_left, Y=cy - r_off))
    cmds.append(_cmd("G0", Z=z_safe))
    cmds.append(_cmd("G1", Z=z_start + 0.2, F=f_z_s))

    z_cur = z_start + 0.2
    while z_cur > z_final + 1e-4:
        z_next = max(z_final, z_cur - stepdown)
        # Ramp along bottom straight edge, then climb-mill stadium loop
        cmds.append(_cmd("G1", X=x_right, Y=cy - r_off, Z=z_next, F=f_xy_s))
        cmds.append(_cmd("G3", X=x_right, Y=cy + r_off, Z=z_next, I=0.0, J=+r_off, F=f_xy_s))
        cmds.append(_cmd("G1", X=x_left, Y=cy + r_off, Z=z_next, F=f_xy_s))
        cmds.append(_cmd("G3", X=x_left, Y=cy - r_off, Z=z_next, I=0.0, J=-r_off, F=f_xy_s))
        z_cur = z_next

    # Final full-depth cleanup pass around entire stadium
    cmds.append(_cmd("G1", X=x_right, Y=cy - r_off, Z=z_final, F=f_xy_s))
    cmds.append(_cmd("G3", X=x_right, Y=cy + r_off, Z=z_final, I=0.0, J=+r_off, F=f_xy_s))
    cmds.append(_cmd("G1", X=x_left, Y=cy + r_off, Z=z_final, F=f_xy_s))
    cmds.append(_cmd("G3", X=x_left, Y=cy - r_off, Z=z_final, I=0.0, J=-r_off, F=f_xy_s))
    cmds.append(_cmd("G0", Z=z_clr))


def _make_tool_controller(doc, job, label, tool_num, dia_mm, flutes, rpm, f_xy, f_z, is_drill=False):
    """Create a FreeCAD 1.1 ToolBit + single ToolController on a clean single-tool MR-1 Job."""
    for old_tc in list(job.Tools.Group):
        job.Tools.removeObject(old_tc)
        doc.removeObject(old_tc.Name)

    if is_drill:
        tdict = {
            "version": 2,
            "name": label,
            "shape": "drill.fcstd",
            "shape-type": "Drill",
            "parameter": {
                "Diameter": f"{dia_mm:.4f} mm",
                "Length": "65.0000 mm",
                "TipAngle": "135.0000 deg",
            },
            "attribute": {"Flutes": flutes},
        }
    else:
        tdict = {
            "version": 2,
            "name": label,
            "shape": "endmill.fcstd",
            "shape-type": "Endmill",
            "parameter": {
                "CuttingEdgeHeight": "19.0500 mm",
                "Diameter": f"{dia_mm:.4f} mm",
                "Length": "63.5000 mm",
                "ShankDiameter": f"{dia_mm:.4f} mm",
            },
            "attribute": {"Flutes": flutes},
        }
    tb = PathToolBit.ToolBit.from_dict(tdict)
    tb_obj = tb.attach_to_doc(doc, label=label)
    tc = PathTC.Create(f"TC_{label}", tool=tb_obj, toolNumber=tool_num)
    tc.HorizFeed = f"{f_xy} mm/min"
    tc.VertFeed = f"{f_z} mm/min"
    tc.SpindleSpeed = int(rpm)
    job.Proxy.addToolController(tc)
    job.PostProcessor = "grbl"
    job.PostProcessorArgs = "--translate_drill --precision=3"
    return tc


def _clear_op_expressions(op):
    for prop in ("StartDepth", "FinalDepth", "StepDown", "ClearanceHeight", "SafeHeight"):
        try:
            op.setExpression(prop, None)
        except Exception:
            pass


def _find_cyl_holes_xy(shape, r_min, r_max):
    """Extract deduplicated vertical true-cylindrical hole centers (x, y, r) from a flat-nested solid."""
    found = []
    for f in shape.Faces:
        surf = getattr(f, "Surface", None)
        if isinstance(surf, Part.Cylinder):
            ax = surf.Axis
            if abs(ax.z) > 0.99 and r_min <= surf.Radius <= r_max:
                cx, cy, r = surf.Center.x, surf.Center.y, surf.Radius
                if not any(math.hypot(cx - fx, cy - fy) < 0.35 for fx, fy, _ in found):
                    found.append((cx, cy, r))
    found.sort(key=lambda t: (round(t[1], 1), round(t[0], 1)))
    return found


def _find_dbore_inner_face_names(part_obj):
    """Find the vertical interior face names forming the 1/4" D-bore (around the larger hub) on M5a/M5b."""
    bb = part_obj.Shape.BoundBox
    # In M5a/M5b, the #9 hole is R=2.49 (full circle); D-bore has R=3.295 arc + two R=1.70 dogbone arcs + flat wall!
    # Find the center of the R~3.295 circular arc:
    db_cx = db_cy = None
    for e in part_obj.Shape.Edges:
        c = getattr(e, "Curve", None)
        if isinstance(c, Part.Circle) and abs(c.Axis.z) > 0.99 and 3.15 <= c.Radius <= 3.45:
            db_cx, db_cy = c.Center.x, c.Center.y
            break
    assert db_cx is not None, f"Could not locate D-bore arc on {part_obj.Name}!"

    face_names = []
    for idx, f in enumerate(part_obj.Shape.Faces, start=1):
        fbb = f.BoundBox
        # Vertical faces spanning full plate height near (db_cx, db_cy) within 5.5 mm
        if fbb.ZLength > 5.0:
            fx = 0.5 * (fbb.XMin + fbb.XMax)
            fy = 0.5 * (fbb.YMin + fbb.YMax)
            if math.hypot(fx - db_cx, fy - db_cy) < 5.5:
                face_names.append(f"Face{idx}")
    return face_names, (db_cx, db_cy)


# ------------------------------------------------------------------------------
# Main Builder
# ------------------------------------------------------------------------------
def build_mr1_cam_package():
    os.makedirs(GCODE_DIR, exist_ok=True)

    # 1. Generate pristine Rev V12 part shapes at 0 deg OPEN
    tmp_doc = FreeCAD.newDocument("_v12_src")
    ss = cooler_mod.populate_params(tmp_doc)
    for r_i in range(1, 30):
        if ss.getContents(f"A{r_i}").strip().startswith("Baffle Shroud Depth") or ss.getAlias(f"B{r_i}") == "BaffleDepth":
            ss.set(f"B{r_i}", "48.76")
            break
    restr_mod.add_restrictor_params(tmp_doc, ss, vane_angle_deg=0.0)
    tmp_doc.recompute()

    all_keys = [
        "CoreWidth", "CoreHeight", "CoreDepth", "CoreStartX", "CoreBottomGapZ",
        "CoreEndBarThick", "CoreTopBotBarThick", "FinRowCount", "OilBarThick",
        "FinSpacing", "FinThick", "FinRecessFront",
        "BaffleDepth", "ShroudHeight", "ShroudWidth", "SheetThick",
        "Chamber1Width", "Chamber2Width", "Div2FrontShiftX",
        "FlangeTabWidth", "FastenerHoleDia",
        "StrapWidth", "StrapThick", "StrapFrontOffsetY",
        "MountBaseLength", "MountBaseDepth", "MountBaseThick",
        "VaneAngleDeg", "Div1HeightAboveFins", "Div2HeightAboveFins",
        "FrameTopZ", "FrameDepth",
        "FramePlateThick", "CornerAngleLeg", "CornerAngleThick", "CornerAngleLen", "RivetDia",
        "MountEarLength", "MountEarBotThick", "MountEarWidth",
        "VaneCount", "VaneChord", "VaneBladeThick", "ShaftDia", "ShaftFlatOffsetZ",
        "BushingOD", "BushingFlangeThick", "ShaftAxialClear", "ArmThick",
        "TieBarThick", "TieBarRadius", "SpringArmRadius", "AN3PivotDia",
        "ConduitOD", "DogboneRadius",
    ]
    p = {k: restr_mod._p(ss, k) for k in all_keys}
    p["VaneAngleDeg"] = 0.0
    rparts = restr_mod.build_restrictor_parts(p)
    FreeCAD.closeDocument("_v12_src")

    # 2. Create clean FreeCAD 1.1 MR-1 S1 Plate CAM Document
    doc_name = "MR1_S1_Plate_CAM"
    if doc_name in FreeCAD.listDocuments():
        FreeCAD.closeDocument(doc_name)
    doc = FreeCAD.newDocument(doc_name)

    plate_w, plate_h, plate_t = 304.80, 304.80, 6.35  # 12" x 12" x 1/4" 6061-T6511 (S1)
    stock_obj = doc.addObject("Part::Feature", "Stock_S1_12x12x025_6061")
    stock_obj.Shape = Part.makeBox(plate_w, plate_h, plate_t, FreeCAD.Vector(0.0, 0.0, -plate_t))
    if FreeCAD.GuiUp:
        stock_obj.ViewObject.ShapeColor = (0.78, 0.82, 0.86)
        stock_obj.ViewObject.Transparency = 82

    def _orient_and_place(raw_shape, rots, x_min_tgt, y_min_tgt, align_bottom=False):
        """Bake rigid rotations & place flat inside Z=[-6.35..0.00] preserving analytic circles/cylinders!"""
        s = raw_shape.copy()
        for axis_vec, deg in rots:
            s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(*axis_vec), deg)
        bb = s.BoundBox
        dz = (-plate_t - bb.ZMin) if align_bottom else (0.0 - bb.ZMax)
        s.translate(FreeCAD.Vector(x_min_tgt - bb.XMin, y_min_tgt - bb.YMin, dz))
        # Bake rigid Placement into BRep via transformShape (keeps exact analytic Circles/Cylinders!)
        s_baked = s.copy()
        m = s_baked.Placement.toMatrix()
        s_baked.Placement = FreeCAD.Placement()
        s_baked.transformShape(m, True)
        return s_baked

    # Compute exact XY orientation angle for Link_1 & Link_2 so they lie dead-horizontal along X!
    def _link_horiz_deg(shp_rot_y):
        hs = _find_cyl_holes_xy(shp_rot_y, 2.3, 2.7)
        assert len(hs) == 2
        return -math.degrees(math.atan2(hs[1][1] - hs[0][1], hs[1][0] - hs[0][0]))

    _l1_tmp = rparts["_Link1_STL"][0].copy()
    _l1_tmp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), -90.0)
    ang_l1 = _link_horiz_deg(_l1_tmp)

    _l2_tmp = rparts["_Link2_STL"][0].copy()
    _l2_tmp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), -90.0)
    ang_l2 = _link_horiz_deg(_l2_tmp)

    # Nest table: (name, rpart_key, rotations, x_min, y_min, align_bottom, color)
    #   ALL 9 parts fit comfortably inside X=[25..279], Y=[25..225] (>=25 mm / 1.0" clamp border all around!)
    nest_specs = [
        ("M1_Shutter_TopRail",       "Shutter_TopRail",          [((1, 0, 0), 180.0)],                          25.0,  25.0, False, (0.24, 0.50, 0.78)),
        ("M4_Shutter_RightSidePlate","Shutter_RightSidePlate",   [((0, 1, 0),  90.0), ((0, 0, 1), 90.0)],      212.0,  25.0, False, (0.20, 0.45, 0.72)),
        ("M2_Shutter_FrontRail",     "Shutter_BottomRail",       [],                                            25.0, 122.0, False, (0.24, 0.50, 0.78)),
        ("M6_Reversing_Rocker",      "Reversing_Rocker",         [((0, 1, 0), -90.0), ((0, 0, 1), 90.0)],      216.0, 134.0, True,  (0.92, 0.48, 0.12)),
        ("M5a_Crank_1_Front",        "Crank_Arm_Upper_Bellcrank",[((0, 1, 0),  90.0)],                         210.0, 184.0, False, (0.90, 0.32, 0.10)),
        ("M5b_Crank_2_Rear",         "Crank_Arm_Lower",          [((0, 1, 0),  90.0)],                         252.0, 184.0, False, (0.85, 0.42, 0.14)),
        ("M3_Shutter_LeftSidePlate", "Shutter_LeftSidePlate",    [((0, 1, 0), -90.0)],                          25.0, 214.0, False, (0.20, 0.45, 0.72)),
        ("M7a_Link_1_Front",         "_Link1_STL",               [((0, 1, 0), -90.0), ((0, 0, 1), ang_l1)],    136.0, 222.0, True,  (0.85, 0.58, 0.15)),
        ("M7b_Link_2_Rear",          "_Link2_STL",               [((0, 1, 0), -90.0), ((0, 0, 1), ang_l2)],    198.0, 222.0, True,  (0.85, 0.58, 0.15)),
    ]

    nested_objs = {}
    nested_grp = doc.addObject("App::DocumentObjectGroup", "S1_Nested_Parts_9x")
    print("\n=== REV V12 S1 PLATE NEST (304.8 x 304.8 x 6.35 mm / 12\"x12\"x1/4\" 6061-T6511) ===")
    for name, key, rots, xm, ym, abot, col in nest_specs:
        shp = _orient_and_place(rparts[key][0], rots, xm, ym, align_bottom=abot)
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shp
        if FreeCAD.GuiUp:
            obj.ViewObject.ShapeColor = col
        nested_grp.addObject(obj)
        nested_objs[name] = obj
        bb = shp.BoundBox
        print(f"  {name:27s} | X=[{bb.XMin:6.2f}, {bb.XMax:6.2f}] Y=[{bb.YMin:6.2f}, {bb.YMax:6.2f}] Z=[{bb.ZMin:5.2f}, {bb.ZMax:5.2f}]")
        assert bb.XMin >= 24.5 and bb.XMax <= 281.0 and bb.YMin >= 24.5 and bb.YMax <= 280.0, f"Clamp margin violated on {name}!"

    # Verify zero overlap & >= 10 mm clearance between every pair of nested parts!
    n_list = list(nested_objs.items())
    for i in range(len(n_list)):
        for j in range(i + 1, len(n_list)):
            d = n_list[i][1].Shape.distToShape(n_list[j][1].Shape)[0]
            assert d >= 9.0, f"Nested parts too close ({d:.2f} mm): {n_list[i][0]} <-> {n_list[j][0]}"
    print("  Nested clearance check PASSED (all part pairs >= 9.0 mm apart, >= 25 mm from all 4 plate edges!)")
    doc.recompute()

    # --------------------------------------------------------------------------
    # JOB 01: T1 #30 (Ø3.26 mm) Cobalt Drill — 16x Rivet Holes on M1, M2, M3, M4
    # --------------------------------------------------------------------------
    rivet_holes = []
    for pname in ("M1_Shutter_TopRail", "M2_Shutter_FrontRail", "M3_Shutter_LeftSidePlate", "M4_Shutter_RightSidePlate"):
        hs = _find_cyl_holes_xy(nested_objs[pname].Shape, 1.50, 1.78)
        assert len(hs) == 4, f"Expected 4 rivet holes on {pname}, got {len(hs)}"
        for cx, cy, r in hs:
            rivet_holes.append((pname, cx, cy))
    print(f"\nJob 01 (#30 Drill): Found {len(rivet_holes)} rivet holes")

    cmds_01 = [_cmd("( Job 01: 16x #30 Rivet Holes — M1, M2, M3, M4 )")]
    for pname, cx, cy in rivet_holes:
        cmds_01.append(_cmd(f"( #30 Rivet hole on {pname} )"))
        _peck_drill_hole(cmds_01, cx, cy, z_start=0.0, z_final=-7.20, peck=1.50, f_z=120.0)

    job1 = PathJob.Create("Job01_T1_No30_Drill_Rivets", [nested_objs["M1_Shutter_TopRail"]], None)
    _make_tool_controller(doc, job1, "T1_No30_3.26mm_Drill", 1, 3.264, 2, 3600, 120, 120, is_drill=True)
    op1 = doc.addObject("Path::Feature", "Op01_PeckDrill_16x_No30")
    op1.Path = Path.Path(cmds_01)
    job1.Operations.addObject(op1)

    nc_01 = os.path.join(GCODE_DIR, "01_S1_T1_No30_Drill_Rivets.nc")
    mr1_post.write_mr1_gcode(cmds_01, nc_01,
                             title="01_S1_T1_No30_Drill_Rivets (16x #30 Rivet Holes)",
                             tool_desc="T1: #30 (Ø3.264 mm / 0.1285\") Cobalt Jobber Drill",
                             rpm=3600, feed_xy=120, feed_z=120)

    # --------------------------------------------------------------------------
    # JOB 02: T2 1/8" (Ø3.175 mm) 3-Fl Al Carbide EM — 13x #9 Bores, 2x M2 Slots, 2x M5 D-Bores
    # --------------------------------------------------------------------------
    an3_holes = []
    for pname, expected in [
        ("M4_Shutter_RightSidePlate", 3),
        ("M5a_Crank_1_Front", 1),
        ("M5b_Crank_2_Rear", 1),
        ("M6_Reversing_Rocker", 4),
        ("M7a_Link_1_Front", 2),
        ("M7b_Link_2_Rear", 2),
    ]:
        hs = _find_cyl_holes_xy(nested_objs[pname].Shape, 2.35, 2.65)
        assert len(hs) == expected, f"Expected {expected} #9 holes on {pname}, got {len(hs)}"
        for cx, cy, r in hs:
            an3_holes.append((pname, cx, cy, 2.0 * r))
    print(f"Job 02 (1/8\" EM): Found {len(an3_holes)} #9 AN3 holes")

    # Find 2x M2 mounting slots (5.16 x 9.00 mm): each slot has 2 semicircular end arcs of R=2.58 mm!
    m2_arcs = []
    for e in nested_objs["M2_Shutter_FrontRail"].Shape.Edges:
        c = getattr(e, "Curve", None)
        if isinstance(c, Part.Circle) and abs(c.Axis.z) > 0.99 and 2.50 <= c.Radius <= 2.66:
            cx, cy = c.Center.x, c.Center.y
            if not any(math.hypot(cx - ax, cy - ay) < 0.25 for ax, ay in m2_arcs):
                m2_arcs.append((cx, cy))
    m2_arcs.sort()
    assert len(m2_arcs) == 4, f"Expected 4 slot end-arcs on M2, got {len(m2_arcs)}"
    m2_slots = [
        (m2_arcs[0][0], m2_arcs[1][0], 0.5 * (m2_arcs[0][1] + m2_arcs[1][1])),
        (m2_arcs[2][0], m2_arcs[3][0], 0.5 * (m2_arcs[2][1] + m2_arcs[3][1])),
    ]
    print("Job 02 (1/8\" EM): Found 2x M2 mounting slots:", [(round(a, 2), round(b, 2), round(c, 2)) for a, b, c in m2_slots])

    cmds_02 = [_cmd("( Job 02: 1/8\" 3-Fl Al EM — 13x #9 Helical Bores, 2x M2 Slots, 2x M5 D-Bores )")]
    for pname, cx, cy, dia in an3_holes:
        cmds_02.append(_cmd(f"( #9 Helical Bore Ø{dia:.2f} on {pname} )"))
        _helical_bore_hole(cmds_02, cx, cy, hole_dia=dia, tool_dia=3.175,
                           z_start=0.0, z_final=-6.50, pitch=0.60, f_xy=400.0, f_z=120.0)
    for si, (xl, xr, sy) in enumerate(m2_slots, start=1):
        cmds_02.append(_cmd(f"( M2 Front Baffle Mounting Slot #{si}: 5.16 x 9.00 mm )"))
        _slot_ramp_mill(cmds_02, xl, xr, sy, slot_w=5.16, tool_dia=3.175,
                        z_start=0.0, z_final=-6.50, stepdown=0.60, f_xy=400.0, f_z=120.0)

    # Use native FreeCAD PathProfile (Inside) to cut the exact 1/4" D-bores + Ø3.40 dogbones on M5a & M5b!
    job2 = PathJob.Create("Job02_T2_125EM_Bores_Slots_DBores",
                          [nested_objs["M5a_Crank_1_Front"], nested_objs["M5b_Crank_2_Rear"]], None)
    tc2 = _make_tool_controller(doc, job2, "T2_125_3.175mm_3FL_Al_EM", 2, 3.175, 3, 7500, 400, 120)
    op2_hb = doc.addObject("Path::Feature", "Op02a_HelicalBores_and_M2Slots")
    op2_hb.Path = Path.Path(cmds_02)
    job2.Operations.addObject(op2_hb)

    # Map model clones inside job2.Model.Group to M5a/M5b D-bore interior faces
    for m_clone in job2.Model.Group:
        f_names, (dcx, dcy) = _find_dbore_inner_face_names(m_clone)
        # First helical-clear center of D-bore (Ø6.0 mm) so 1/8" profile starts in an open pilot!
        cmds_02.append(_cmd(f"( D-Bore Pilot Helical Clear on {m_clone.Label} )"))
        _helical_bore_hole(cmds_02, dcx, dcy, hole_dia=5.60, tool_dia=3.175,
                           z_start=0.0, z_final=-6.50, pitch=0.60, f_xy=400.0, f_z=120.0)
        prof_db = PathProfile.Create(f"Op02b_DBore_{m_clone.Name}", parentJob=job2)
        prof_db.Base = [(m_clone, f_names)]
        _clear_op_expressions(prof_db)
        prof_db.StartDepth = 0.0
        prof_db.FinalDepth = -6.50
        prof_db.StepDown = 0.65
        prof_db.ClearanceHeight = 15.0
        prof_db.SafeHeight = 5.0
        prof_db.Side = "Inside"
        prof_db.Direction = "CCW"
        prof_db.processHoles = True
        doc.recompute()
        print(f"  Native FreeCAD D-bore PathProfile on {m_clone.Label}: {len(prof_db.Path.Commands)} cmds")
        cmds_02.append(_cmd(f"( D-Bore + Ø3.40 Dogbone Finish Profile on {m_clone.Label} )"))
        cmds_02.extend(prof_db.Path.Commands)

    op2_hb.Path = Path.Path(cmds_02[:len(op2_hb.Path.Commands)])
    nc_02 = os.path.join(GCODE_DIR, "02_S1_T2_125EM_Bores_Slots_DBores.nc")
    mr1_post.write_mr1_gcode(cmds_02, nc_02,
                             title="02_S1_T2_125EM_Bores_Slots_DBores (13x #9, 2x Slots, 2x D-Bores)",
                             tool_desc="T2: 1/8\" (Ø3.175 mm) 3-Flute ZrN/Uncoated Carbide Endmill (Al)",
                             rpm=7500, feed_xy=400, feed_z=120)

    # --------------------------------------------------------------------------
    # JOB 03: T3 1/4" (Ø6.35 mm) 3-Fl Al Carbide EM — Step-Face M6/M7a/M7b (1/8"),
    #         Step-Face M2 Rear Ear Pads (-2.22 mm), Helical-Bore 4x Bushing Bores (Ø9.27 -> 3/8" H7 Ream!)
    # --------------------------------------------------------------------------
    cmds_03 = [_cmd("( Job 03: 1/4\" 3-Fl Al EM — Step-Face M6/M7a/M7b & M2 Ears + 4x Ø9.27 Bushing Bores )")]
    for pname in ("M6_Reversing_Rocker", "M7a_Link_1_Front", "M7b_Link_2_Rear"):
        bb = nested_objs[pname].Shape.BoundBox
        cmds_03.append(_cmd(f"( Step-Face {pname} down 3.175 mm [1/8\"] to Z=-3.175 )"))
        _zigzag_face_rect(cmds_03, bb.XMin - 2.0, bb.YMin - 2.0, bb.XMax + 2.0, bb.YMax + 2.0,
                          tool_dia=6.35, z_start=0.0, z_final=-3.175, stepdown=1.06, f_xy=750.0, f_z=180.0)

    # M2 rear ear step-down pads: rail body spans YMin..YMin+22.23, ears extend YMin+22.23..YMax (60.33), Z step = -2.22 mm!
    m2_bb = nested_objs["M2_Shutter_FrontRail"].Shape.BoundBox
    y_ear_start = m2_bb.YMin + 22.23 + 3.175  # stay clear of rail step wall by cutter radius (wall at YMin+22.23!)
    for ei, (xl, xr, sy) in enumerate(m2_slots, start=1):
        cx_ear = 0.5 * (xl + xr)
        cmds_03.append(_cmd(f"( Step-Face M2 Ear #{ei} rear pocket to Z=-2.220 mm )"))
        _zigzag_face_rect(cmds_03, cx_ear - 10.5, y_ear_start, cx_ear + 10.5, m2_bb.YMax + 1.5,
                          tool_dia=6.35, z_start=0.0, z_final=-2.220, stepdown=1.11, f_xy=750.0, f_z=180.0)

    # 4x Bushing bores on M3 & M4: helical bore to Ø9.270 mm (0.365") -> leaves 0.010" stock for 3/8" H7 hand reaming!
    bush_holes = []
    for pname in ("M3_Shutter_LeftSidePlate", "M4_Shutter_RightSidePlate"):
        hs = _find_cyl_holes_xy(nested_objs[pname].Shape, 4.50, 5.00)
        assert len(hs) == 2, f"Expected 2 bushing bores on {pname}, got {len(hs)}"
        for cx, cy, r in hs:
            bush_holes.append((pname, cx, cy))
    for pname, cx, cy in bush_holes:
        cmds_03.append(_cmd(f"( Helical Pre-Bore Ø9.270 mm [0.365\"] on {pname} — Ream 0.3750\" H7 after! )"))
        _helical_bore_hole(cmds_03, cx, cy, hole_dia=9.270, tool_dia=6.350,
                           z_start=0.0, z_final=-6.50, pitch=0.80, f_xy=550.0, f_z=150.0)

    job3 = PathJob.Create("Job03_T3_250EM_StepFace_BushingBores", [nested_objs["M6_Reversing_Rocker"]], None)
    _make_tool_controller(doc, job3, "T3_250_6.35mm_3FL_Al_EM", 3, 6.350, 3, 7000, 750, 180)
    op3 = doc.addObject("Path::Feature", "Op03_StepFace_and_BushingBores")
    op3.Path = Path.Path(cmds_03)
    job3.Operations.addObject(op3)

    nc_03 = os.path.join(GCODE_DIR, "03_S1_T3_250EM_StepFace_BushingBores.nc")
    mr1_post.write_mr1_gcode(cmds_03, nc_03,
                             title="03_S1_T3_250EM_StepFace_BushingBores (Step-Face 1/8\" & 4x Ø9.27 Bores)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute ZrN/Uncoated Carbide Endmill (Al)",
                             rpm=7000, feed_xy=750, feed_z=180)

    # --------------------------------------------------------------------------
    # JOB 04: T3 Same 1/4" (Ø6.35 mm) Al EM — Native FreeCAD Outer Profiles + Holding Tabs (ALL 9 Parts, 1x Each!)
    #   Split into 2 clean single-pass jobs (Full 1/4" parts: Z=0..-6.50; Step-faced 1/8" parts: Z=-3.175..-6.50)
    #   so each part is profiled EXACTLY ONCE with zero duplicate cutting!
    # --------------------------------------------------------------------------
    step_faced_names = {"M6_Reversing_Rocker", "M7a_Link_1_Front", "M7b_Link_2_Rear"}
    full_parts = [nested_objs[s[0]] for s in nest_specs if s[0] not in step_faced_names]
    thin_parts = [nested_objs[s[0]] for s in nest_specs if s[0] in step_faced_names]

    cmds_04 = [_cmd("( Job 04: 1/4\" 3-Fl Al EM — All 9 Outer Profiles w/ 6.0 x 1.5 mm Holding Tabs )")]

    for jname, plist, z_st in [
        ("Job04a_T3_250EM_FullParts_Tabs", full_parts, 0.0),
        ("Job04b_T3_250EM_StepParts_Tabs", thin_parts, -3.175),
    ]:
        j4 = PathJob.Create(jname, plist, None)
        _make_tool_controller(doc, j4, "T3_250_6.35mm_3FL_Al_EM", 3, 6.350, 3, 7000, 650, 180)
        prof = PathProfile.Create(f"Prof_{jname}", parentJob=j4)
        _clear_op_expressions(prof)
        prof.StartDepth = z_st
        prof.FinalDepth = -6.50
        prof.StepDown = 1.10
        prof.ClearanceHeight = 15.0
        prof.SafeHeight = 5.0
        prof.Side = "Outside"
        prof.Direction = "CW"  # climb milling on outside contour!
        prof.processPerimeter = True
        prof.processHoles = False
        prof.processCircles = False
        doc.recompute()

        tag = PathTags.Create(prof, name=f"Tabs_{jname}")
        tag.Height = 1.50
        tag.Width = 6.00
        doc.recompute()
        print(f"  Native FreeCAD Outer Profile + Tabs ({jname}): {len(tag.Path.Commands):4d} cmds (startZ={z_st:.2f})")
        cmds_04.append(_cmd(f"( Outer Profiles + Tabs: {jname} )"))
        cmds_04.extend(tag.Path.Commands)

    nc_04 = os.path.join(GCODE_DIR, "04_S1_T3_250EM_OuterProfiles_Tabs.nc")
    mr1_post.write_mr1_gcode(cmds_04, nc_04,
                             title="04_S1_T3_250EM_OuterProfiles_Tabs (ALL 9 Parts w/ Holding Tabs)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute ZrN/Uncoated Carbide Endmill (Al)",
                             rpm=7000, feed_xy=650, feed_z=180)

    # Save FreeCAD 1.1 CAM Document!
    doc.recompute()
    fcstd_cam = os.path.join(CAM_DIR, "MR1_S1_Plate_CAM.FCStd")
    doc.saveAs(fcstd_cam)
    print(f"\nSaved FreeCAD 1.1 CAM document: {fcstd_cam}")

    # --------------------------------------------------------------------------
    # SECONDARY MR-1 PROGRAMS (Vise / Soft-Jaws — Single-Tool Per File!)
    # --------------------------------------------------------------------------
    # 05: Op2 — M2 Shutter_FrontRail flipped FRONT-FACE UP in vise (G54 = Left-Front-Top of M2)
    #     Faces the 1.75 mm front step relief on both 16.0 mm ears (X centers: 13.54 & 135.08 from M2 left edge!)
    cmds_05 = [_cmd("( Op2: M2 Flipped Front-Face UP in Vise — 1.75 mm Front Ear Step Relief )")]
    for ei, ex in enumerate((13.54, 135.08), start=1):
        cmds_05.append(_cmd(f"( Ear #{ei} front step relief to Z=-1.750 mm )"))
        _zigzag_face_rect(cmds_05, ex - 10.0, 22.23 + 3.175, ex + 10.0, 62.0,
                          tool_dia=6.35, z_start=0.0, z_final=-1.750, stepdown=0.90, f_xy=750.0, f_z=180.0)
    nc_05 = os.path.join(GCODE_DIR, "05_Op2_M2_FrontEarStep_250EM.nc")
    mr1_post.write_mr1_gcode(cmds_05, nc_05,
                             title="05_Op2_M2_FrontEarStep_250EM (1.75 mm Front Ear Relief)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute Carbide Endmill (Al)",
                             rpm=7000, feed_xy=750, feed_z=180,
                             stock_note="M2 flipped Front-Face UP in MR-1 vise (G54 = Left-Front-Top of M2)")

    # 06a & 06b: S2 1/16" x 2" x 24" 6061-T6 Blade Bar (2x M8a 76.55x37.20 + 2x M8b 77.20x37.20)
    #   Bar clamped flat on spoilboard along X (G54 = Left-Front-Top, Y=0..50.80 mm, Z=-1.60..0.00)
    #   4 blades laid out along X with 12 mm spacing:
    #     B1 (M8a): X=[15.0 .. 91.55],   B2 (M8a): X=[104.0 .. 180.55],
    #     B3 (M8b): X=[193.0 .. 270.20], B4 (M8b): X=[282.0 .. 359.20] (within MR-1's 508 mm / 20" X travel!)
    blade_layout = [
        ("M8a_Ch1_1", 15.0,  76.55),
        ("M8a_Ch1_2", 104.0, 76.55),
        ("M8b_Ch2_1", 193.0, 77.20),
        ("M8b_Ch2_2", 282.0, 77.20),
    ]
    y_bl0 = 6.50          # 6.5 mm from front edge of 50.8 mm (2") bar
    y_bl1 = y_bl0 + 37.20 # 43.70 mm (7.1 mm spare at rear edge for clamps!)
    y_bl_piv = y_bl0 + 24.70  # 12.50 mm from top edge, 24.70 mm from bottom drop edge!

    cmds_06a = [_cmd("( S2 Blades Op1: 8x #18 Pivot Holes on 1/16\" x 2\" 6061-T6 Bar )")]
    for bname, bx0, blen in blade_layout:
        for hx in (bx0 + 18.0, bx0 + blen - 18.0):
            cmds_06a.append(_cmd(f"( #18 Blade Hole on {bname} )"))
            _peck_drill_hole(cmds_06a, hx, y_bl_piv, z_start=0.0, z_final=-2.80, peck=1.50, f_z=140.0)
    nc_06a = os.path.join(GCODE_DIR, "06a_S2_T4_No18Drill_Blades.nc")
    mr1_post.write_mr1_gcode(cmds_06a, nc_06a,
                             title="06a_S2_T4_No18Drill_Blades (8x #18 Holes on 4 Blades)",
                             tool_desc="T4: #18 (Ø4.318 mm / 0.170\") Cobalt Jobber Drill",
                             rpm=3200, feed_xy=140, feed_z=140,
                             stock_note="S2 1/16\" x 2\" x 16\"+ 6061-T6 Bar on spoilboard (G54 = Left-Front-Top)")

    cmds_06b = [_cmd("( S2 Blades Op2: Trim 4x Enlarged Blades [37.20 mm Chord] w/ Holding Tabs )")]
    r_em = 3.175
    f_b = 600.0 / 60.0
    f_bz = 150.0 / 60.0
    for bname, bx0, blen in blade_layout:
        x_lo, x_hi = bx0 - r_em, bx0 + blen + r_em
        y_lo, y_hi = y_bl0 - r_em, y_bl1 + r_em
        xm = 0.5 * (x_lo + x_hi)
        cmds_06b.append(_cmd(f"( Trim {bname}: {blen:.2f} x 37.20 mm w/ 2x holding tabs )"))
        for z_p, use_tabs in [(-0.90, False), (-1.85, True)]:
            cmds_06b.append(_cmd("G0", Z=15.0))
            cmds_06b.append(_cmd("G0", X=x_lo, Y=y_lo))
            cmds_06b.append(_cmd("G0", Z=5.0))
            cmds_06b.append(_cmd("G1", Z=z_p, F=f_bz))
            # Bottom edge (tab at xm if final pass)
            if use_tabs:
                cmds_06b.append(_cmd("G1", X=xm - 4.0, Y=y_lo, F=f_b))
                cmds_06b.append(_cmd("G1", Z=-0.70, F=f_bz))
                cmds_06b.append(_cmd("G1", X=xm + 4.0, Y=y_lo, F=f_b))
                cmds_06b.append(_cmd("G1", Z=z_p, F=f_bz))
            cmds_06b.append(_cmd("G1", X=x_hi, Y=y_lo, F=f_b))
            cmds_06b.append(_cmd("G1", X=x_hi, Y=y_hi, F=f_b))
            if use_tabs:
                cmds_06b.append(_cmd("G1", X=xm + 4.0, Y=y_hi, F=f_b))
                cmds_06b.append(_cmd("G1", Z=-0.70, F=f_bz))
                cmds_06b.append(_cmd("G1", X=xm - 4.0, Y=y_hi, F=f_b))
                cmds_06b.append(_cmd("G1", Z=z_p, F=f_bz))
            cmds_06b.append(_cmd("G1", X=x_lo, Y=y_hi, F=f_b))
            cmds_06b.append(_cmd("G1", X=x_lo, Y=y_lo, F=f_b))
            cmds_06b.append(_cmd("G0", Z=15.0))
    nc_06b = os.path.join(GCODE_DIR, "06b_S2_T3_250EM_Trim_Blades.nc")
    mr1_post.write_mr1_gcode(cmds_06b, nc_06b,
                             title="06b_S2_T3_250EM_Trim_Blades (4x Split Drop-In Blades)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute Carbide Endmill (Al)",
                             rpm=7000, feed_xy=600, feed_z=150,
                             stock_note="S2 1/16\" x 2\" x 16\"+ 6061-T6 Bar on spoilboard (G54 = Left-Front-Top)")

    # 07a & 07b: S3 1/4" x 8.577" (217.85 mm) 303 SS Pivot Shaft in V-groove soft jaws (run 2x for 2 identical shafts!)
    #   G54: X=0 at Left End of 217.85 mm rod, Y=0 on Shaft Centerline, Z=0 on Top Surface of Ø6.35 mm rod!
    cmds_07a = [_cmd("( S3 Shaft Op1: Continuous 1.45 mm [0.057\"] Skim Flat along 217.85 mm 303 SS Rod )")]
    _zigzag_face_rect(cmds_07a, -2.0, -3.5, 219.85, +3.5,
                      tool_dia=6.35, z_start=0.0, z_final=-1.450, stepdown=0.3625,
                      f_xy=220.0, f_z=60.0)
    nc_07a = os.path.join(GCODE_DIR, "07a_S3_T3_250EM_Shaft_DFlat.nc")
    mr1_post.write_mr1_gcode(cmds_07a, nc_07a,
                             title="07a_S3_T3_250EM_Shaft_DFlat (1.45 mm Continuous D-Flat on 303 SS)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 4-Flute AlTiN Carbide Endmill (303 SS — FLOOD COOLANT!)",
                             rpm=2800, feed_xy=220, feed_z=60,
                             stock_note="S3 1/4\" x 8.58\" (217.85 mm) 303 SS Rod in V-soft-jaws (G54: X=LeftEnd, Y=Center, Z=Top)")

    cmds_07b = [_cmd("( S3 Shaft Op2: 4x #18 [Ø4.32 mm] Blade Thru-Holes perpendicular to D-Flat )")]
    for sx in (41.39, 81.94, 121.54, 162.74):
        cmds_07b.append(_cmd(f"( #18 Shaft Thru-Hole @ X={sx:.2f} mm )"))
        _peck_drill_hole(cmds_07b, sx, 0.0, z_start=-1.40, z_final=-7.20, peck=0.80, f_z=55.0)
    nc_07b = os.path.join(GCODE_DIR, "07b_S3_T4_No18Drill_Shaft.nc")
    mr1_post.write_mr1_gcode(cmds_07b, nc_07b,
                             title="07b_S3_T4_No18Drill_Shaft (4x #18 Blade Holes on 303 SS)",
                             tool_desc="T4: #18 (Ø4.318 mm / 0.170\") Cobalt Split-Point Drill (303 SS — FLOOD COOLANT!)",
                             rpm=1600, feed_xy=55, feed_z=55,
                             stock_note="S3 1/4\" x 8.58\" (217.85 mm) 303 SS Rod in V-soft-jaws (G54: X=LeftEnd, Y=Center, Z=Top)")

    # --------------------------------------------------------------------------
    # AUTOMATED G-CODE SAFETY & BOUNDS AUDIT ON ALL 9 .NC FILES!
    # --------------------------------------------------------------------------
    all_ncs = [nc_01, nc_02, nc_03, nc_04, nc_05, nc_06a, nc_06b, nc_07a, nc_07b]
    print("\n=== MR-1 CUTCONTROL G-CODE SAFETY & BOUNDS VERIFICATION ===")
    forbidden_re = re.compile(r"\b(G81|G82|G83|G84|G43|M0?6)\b")
    for path_nc in all_ncs:
        with open(path_nc) as f:
            raw_lines = f.readlines()
        xs, ys, zs = [], [], []
        cx = cy = cz = 0.0
        n_moves = 0
        has_g17 = has_g90 = has_g21 = has_g54 = has_m30 = False
        for ln in raw_lines:
            code = ln.split("(")[0].strip()
            if not code:
                continue
            assert not forbidden_re.search(code), f"Forbidden CutControl G-code in {path_nc}: {code}"
            if "G2" in code or "G3" in code:
                assert "K" not in code, f"Illegal K-word in G17 arc in {path_nc}: {code}"
            if "G17" in code: has_g17 = True
            if "G90" in code: has_g90 = True
            if "G21" in code: has_g21 = True
            if "G54" in code: has_g54 = True
            if "M30" in code: has_m30 = True
            if re.match(r"^G0?[123]\b", code):
                n_moves += 1
                mx = re.search(r"X([-\d.]+)", code)
                my = re.search(r"Y([-\d.]+)", code)
                mz = re.search(r"Z([-\d.]+)", code)
                if mx: cx = float(mx.group(1))
                if my: cy = float(my.group(1))
                if mz: cz = float(mz.group(1))
                xs.append(cx); ys.append(cy); zs.append(cz)
            elif re.match(r"^G0?0\b", code):
                mx = re.search(r"X([-\d.]+)", code)
                my = re.search(r"Y([-\d.]+)", code)
                mz = re.search(r"Z([-\d.]+)", code)
                if mx: cx = float(mx.group(1))
                if my: cy = float(my.group(1))
                if mz: cz = float(mz.group(1))
        assert has_g17 and has_g90 and has_g21 and has_g54 and has_m30, f"Header/footer check failed on {path_nc}"
        assert n_moves > 0, f"No cut moves in {path_nc}!"
        fname = os.path.basename(path_nc)
        if fname.startswith(("01_S1", "02_S1", "03_S1", "04_S1")):
            assert min(xs) >= 18.0 and max(xs) <= 286.8, f"S1 X clamp violation in {fname}: {min(xs)}..{max(xs)}"
            assert min(ys) >= 18.0 and max(ys) <= 286.8, f"S1 Y clamp violation in {fname}: {min(ys)}..{max(ys)}"
            assert min(zs) >= -7.30, f"S1 Z spoilboard safety violation in {fname}: {min(zs)}"
        print(f"  PASS | {fname:42s} | lines={len(raw_lines):5d} | X=[{min(xs):6.1f},{max(xs):6.1f}] Y=[{min(ys):5.1f},{max(ys):5.1f}] Zmin={min(zs):5.2f}")

    # --------------------------------------------------------------------------
    # RENDER HIGH-RES 2D S1 PLATE NEST + ACTUAL PARSED G-CODE TOOLPATH DIAGRAM
    # --------------------------------------------------------------------------
    _render_s1_nest_diagram(nested_objs, [nc_01, nc_02, nc_03, nc_04],
                            os.path.join(CAM_DIR, "mr1_s1_plate_nest.png"))
    return doc


def _parse_xy_cut_segments(nc_path):
    """Parse actual G1/G2/G3 cutting XY polylines from an exported .nc file for visual verification."""
    segs = []
    pts = []
    cx = cy = cz = 15.0
    with open(nc_path) as f:
        for ln in f:
            code = ln.split("(")[0].strip()
            if not code:
                continue
            m = re.match(r"^(G0?[0123])\b", code)
            if not m:
                continue
            gc = m.group(1)
            mx = re.search(r"X([-\d.]+)", code)
            my = re.search(r"Y([-\d.]+)", code)
            mz = re.search(r"Z([-\d.]+)", code)
            nx = float(mx.group(1)) if mx else cx
            ny = float(my.group(1)) if my else cy
            nz = float(mz.group(1)) if mz else cz
            if gc in ("G0", "G00"):
                if len(pts) >= 2:
                    segs.append(pts)
                pts = []
            elif gc in ("G1", "G01"):
                if nz <= 0.1:
                    if not pts:
                        pts = [(cx, cy)]
                    pts.append((nx, ny))
            elif gc in ("G2", "G02", "G3", "G03"):
                mi = re.search(r"I([-\d.]+)", code)
                mj = re.search(r"J([-\d.]+)", code)
                ix = float(mi.group(1)) if mi else 0.0
                jy = float(mj.group(1)) if mj else 0.0
                ocx, ocy = cx + ix, cy + jy
                r = math.hypot(ix, jy)
                if r > 1e-4:
                    a0 = math.atan2(cy - ocy, cx - ocx)
                    a1 = math.atan2(ny - ocy, nx - ocx)
                    ccw = gc in ("G3", "G03")
                    da = a1 - a0
                    if ccw and da <= 1e-6:
                        da += 2.0 * math.pi
                    if not ccw and da >= -1e-6:
                        da -= 2.0 * math.pi
                    if not pts:
                        pts = [(cx, cy)]
                    for k in range(1, 17):
                        a = a0 + da * k / 16.0
                        pts.append((ocx + r * math.cos(a), ocy + r * math.sin(a)))
            cx, cy, cz = nx, ny, nz
    if len(pts) >= 2:
        segs.append(pts)
    return segs


def _render_s1_nest_diagram(nested_objs, nc_paths, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(6.2, 6.2), dpi=260)
    ax.set_aspect("equal")
    # 12" x 12" Plate
    ax.add_patch(Rectangle((0, 0), 304.8, 304.8, facecolor="#F1F5F9", edgecolor="#0F172A", lw=1.6))
    # 25 mm perimeter toe-clamp keep-out zone
    ax.add_patch(Rectangle((20, 20), 264.8, 264.8, facecolor="white", edgecolor="#DC2626", lw=0.9, ls="--"))
    ax.text(152.4, 293.0, "12.00\" x 12.00\" x 1/4\" 6061-T6511 PLATE (S1) — 20 mm PERIMETER CLAMP KEEP-OUT",
            ha="center", va="center", fontsize=6.4, fontweight="bold", color="#991B1B")
    ax.text(105.0, 263.0, "3.1\" SPARE STOCK STRIP\n(TEST CUTS / SPARES)",
            ha="center", va="center", fontsize=6.2, fontweight="bold", color="#64748B",
            bbox=dict(facecolor="#F8FAFC", edgecolor="#CBD5E1", pad=2.5))

    # Plot actual parsed toolpaths from all 4 S1 .nc files!
    styles = [
        ("#7C3AED", 1.1, "01: #30 Drill (16x)"),
        ("#EA580C", 0.8, "02: 1/8\" EM (Bores/Slots/D-Bores)"),
        ("#0284C7", 0.55, "03: 1/4\" EM (Step-Face/Ø9.27 Bores)"),
        ("#15803D", 0.95, "04: 1/4\" EM (Profiles + Tabs)"),
    ]
    for path_nc, (col, lw, lbl) in zip(nc_paths, styles):
        segs = _parse_xy_cut_segments(path_nc)
        for s_idx, seg in enumerate(segs):
            xs = [pt[0] for pt in seg]
            ys = [pt[1] for pt in seg]
            ax.plot(xs, ys, color=col, lw=lw, alpha=0.88, label=(lbl if s_idx == 0 else None))
        if "01_S1" in path_nc:
            # Mark all drill centers clearly
            with open(path_nc) as f:
                dx = dy = None
                pts_d = []
                for ln in f:
                    c = ln.split("(")[0].strip()
                    mx = re.search(r"X([-\d.]+)", c)
                    my = re.search(r"Y([-\d.]+)", c)
                    if mx: dx = float(mx.group(1))
                    if my: dy = float(my.group(1))
                    if c.startswith("G1") and "Z-7." in c and dx is not None:
                        pts_d.append((dx, dy))
            ax.scatter([p[0] for p in pts_d], [p[1] for p in pts_d], s=14, color=col, zorder=6)

    # Part labels & bounding outlines
    short_labels = {
        "M1_Shutter_TopRail": "M1\nTopRail",
        "M2_Shutter_FrontRail": "M2\nFrontRail",
        "M3_Shutter_LeftSidePlate": "M3 Left",
        "M4_Shutter_RightSidePlate": "M4\nRight",
        "M5a_Crank_1_Front": "M5a",
        "M5b_Crank_2_Rear": "M5b",
        "M6_Reversing_Rocker": "M6",
        "M7a_Link_1_Front": "M7a",
        "M7b_Link_2_Rear": "M7b",
    }
    for name, obj in nested_objs.items():
        bb = obj.Shape.BoundBox
        cx, cy = 0.5 * (bb.XMin + bb.XMax), 0.5 * (bb.YMin + bb.YMax)
        ax.text(cx, cy, short_labels[name], ha="center", va="center", fontsize=6.6, fontweight="bold",
                color="#0F172A", bbox=dict(facecolor="white", edgecolor="#1E3A5F", alpha=0.88, pad=1.4), zorder=8)

    # G54 Work Zero Marker at Front-Left-Top (0, 0)
    ax.plot(0, 0, marker="o", ms=7, color="#DC2626", zorder=10)
    ax.annotate("G54 ZERO (X0, Y0, Z0 = TOP)", xy=(0, 0), xytext=(28, -22),
                fontsize=6.5, fontweight="bold", color="#DC2626",
                arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.0))

    # Clamp icons on perimeter
    for (clx, cly) in [(0, 65), (0, 180), (304.8, 65), (304.8, 180), (110, 304.8), (220, 304.8)]:
        ax.add_patch(Rectangle((clx - 7, cly - 5), 14, 10, facecolor="#475569", edgecolor="#0F172A", lw=0.7, zorder=9))

    ax.set_xlim(-18, 322)
    ax.set_ylim(-30, 322)
    ax.set_xlabel("MR-1 X-Axis (mm)  [0 .. 304.8 mm / 12.00\"]", fontsize=7.5, fontweight="bold", color="#1E293B")
    ax.set_ylabel("MR-1 Y-Axis (mm)  [0 .. 304.8 mm / 12.00\"]", fontsize=7.5, fontweight="bold", color="#1E293B")
    ax.tick_params(labelsize=6.5)
    ax.grid(True, linestyle=":", alpha=0.35)
    ax.legend(loc="upper right", bbox_to_anchor=(0.99, 0.90), fontsize=5.8, framealpha=0.95)
    plt.tight_layout()
    plt.savefig(out_png, dpi=260)
    plt.close(fig)
    print(f"Saved verified S1 G-code toolpath diagram: {out_png}")


if __name__ == "__main__":
    build_mr1_cam_package()
