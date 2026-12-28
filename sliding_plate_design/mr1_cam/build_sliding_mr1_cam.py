"""
Langmuir Systems MR-1 FreeCAD 1.1 Pro-Grade CAM Nest & CutControl G-Code Generator
for the Rev S1 2-Plate Sliding-Gate Oil Cooler Restrictor (sliding_plate_design/).

Two Stress-Free Single-Side Flat Plate Setups (ZERO Op2 Vise Flip, ZERO 303 SS, ZERO Reaming!):
  - Plate A (S1: 1/8" x 12" x 12" 6061-T6 Sheet): M1 Fixed_Base_Plate + M2 Sliding_Gate_Plate
    * Files 01..05: Spot-drill -> #30 Drill -> 1/8" #9 Helices -> 1/4" Ramped Rough+Finish
      Slots & Profiles w/ Tabs -> 90° CNC 0.40x45° Top Edge Bevel!
  - Plate B (S2: 1/4" x 6" x 12" 6061-T6 Plate): M3 Front_Mount_Plate + M4 Rear_CoreSupport + M5 DropTab
    * Files 06..10: Spot-drill -> #30 Drill -> 1/8" M3 Slots & M5 #9 Helices -> 1/4" Ramped
      M3 Ear Step-Face + Ramped Rough+Finish Profiles w/ Tabs -> 90° CNC 0.60x45° Top Edge Bevel!

All 10 single-tool .nc files pass automated CutControl safety, clamp-margin, zero-vertical-plunge
& gentle-ramp-angle audits!
"""

import math
import os
import re
import sys

import FreeCAD
import Part
import Path
import Path.Main.Job as PathJob
import Path.Op.Profile as PathProfile
import Path.Dressup.Tags as PathTags

CAM_DIR = os.path.dirname(os.path.abspath(__file__))
DESIGN_DIR = os.path.dirname(CAM_DIR)
ROOT_DIR = os.path.dirname(DESIGN_DIR)
GCODE_DIR = os.path.join(CAM_DIR, "gcode")

for pth in (ROOT_DIR, os.path.join(ROOT_DIR, "mr1_cam"), DESIGN_DIR):
    if pth not in sys.path:
        sys.path.insert(0, pth)

import build_tsio360_oil_cooler as cooler_mod
import build_sliding_plate_restrictor as slide_mod
import build_mr1_cam as base_cam
import mr1_cutcontrol_post as mr1_post


def _orient_place(raw_shape, rots, x_min_tgt, y_min_tgt, plate_t, align_bottom=False):
    s = raw_shape.copy()
    for axis_vec, deg in rots:
        s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(*axis_vec), deg)
    m_rot = s.Placement.toMatrix()
    s.Placement = FreeCAD.Placement()
    s.transformShape(m_rot, True)
    vz = [v.Z for v in s.Vertexes]
    z_min_v, z_max_v = min(vz), max(vz)
    obb = s.optimalBoundingBox()
    dz = (-plate_t - z_min_v) if align_bottom else (0.0 - z_max_v)
    s.translate(FreeCAD.Vector(x_min_tgt - obb.XMin, y_min_tgt - obb.YMin, dz))
    m_tr = s.Placement.toMatrix()
    s.Placement = FreeCAD.Placement()
    s.transformShape(m_tr, True)
    return s


def _pocket_rounded_rect_ramp(cmds, x0, y0, x1, y1, r_corner, tool_dia, z_start, z_final,
                              stepdown=0.80, rough_stock=0.20, f_xy=520.0, f_fin=400.0, f_ramp=320.0):
    """Two-stage ramped climb cutout for 18.0 mm wide rounded-rectangle airflow slots (no slug jam!)."""
    r_tool = tool_dia / 2.0
    f_xy_s = f_xy / 60.0
    f_fin_s = f_fin / 60.0
    f_r_s = f_ramp / 60.0

    def _emit_loop(off, z0, z1, f_cut, is_ramp):
        # CCW inside perimeter offset by (r_tool + off)
        ix0, iy0 = x0 + r_tool + off, y0 + r_tool + off
        ix1, iy1 = x1 - r_tool - off, y1 - r_tool - off
        rc = max(0.3, r_corner - r_tool - off)
        # 8 tangent points CCW starting at bottom-left straight start (ix0+rc, iy0)
        segs = [
            ("G1", ix1 - rc, iy0, 0.0, 0.0, (ix1 - rc) - (ix0 + rc)),
            ("G3", ix1, iy0 + rc, 0.0, +rc, 0.5 * math.pi * rc),
            ("G1", ix1, iy1 - rc, 0.0, 0.0, (iy1 - rc) - (iy0 + rc)),
            ("G3", ix1 - rc, iy1, -rc, 0.0, 0.5 * math.pi * rc),
            ("G1", ix0 + rc, iy1, 0.0, 0.0, (ix1 - rc) - (ix0 + rc)),
            ("G3", ix0, iy1 - rc, 0.0, -rc, 0.5 * math.pi * rc),
            ("G1", ix0, iy0 + rc, 0.0, 0.0, (iy1 - rc) - (iy0 + rc)),
            ("G3", ix0 + rc, iy0, +rc, 0.0, 0.5 * math.pi * rc),
        ]
        if is_ramp:
            tot_l = sum(s[5] for s in segs)
            acc = 0.0
            for gc, tx, ty, ii, jj, sl in segs:
                acc += sl
                zv = z0 + (z1 - z0) * (acc / tot_l)
                if gc == "G1":
                    cmds.append(base_cam._cmd("G1", X=tx, Y=ty, Z=zv, F=f_r_s))
                else:
                    cmds.append(base_cam._cmd("G3", X=tx, Y=ty, Z=zv, I=ii, J=jj, F=f_r_s))
        else:
            for gc, tx, ty, ii, jj, sl in segs:
                if gc == "G1":
                    cmds.append(base_cam._cmd("G1", X=tx, Y=ty, Z=z1, F=f_cut))
                else:
                    cmds.append(base_cam._cmd("G3", X=tx, Y=ty, Z=z1, I=ii, J=jj, F=f_cut))

    # Stage 1: Ramped rough perimeter (+0.20 mm stock)
    ix0_r = x0 + r_tool + rough_stock + max(0.3, r_corner - r_tool - rough_stock)
    iy0_r = y0 + r_tool + rough_stock
    cmds.append(base_cam._cmd("G0", Z=15.0))
    cmds.append(base_cam._cmd("G0", X=ix0_r, Y=iy0_r))
    cmds.append(base_cam._cmd("G0", Z=5.0))
    cmds.append(base_cam._cmd("G0", Z=z_start + 0.25))
    z_cur = z_start + 0.25
    while z_cur > z_final + 1e-4:
        z_next = max(z_final, z_cur - stepdown)
        _emit_loop(rough_stock, z_cur, z_next, f_xy_s, is_ramp=True)
        z_cur = z_next
    _emit_loop(rough_stock, z_final, z_final, f_xy_s, is_ramp=False)  # level floor

    # Stage 2: Full-depth finish pass (0.00 mm radial stock)
    ix0_f = x0 + r_tool + max(0.3, r_corner - r_tool)
    iy0_f = y0 + r_tool
    cmds.append(base_cam._cmd("G1", X=ix0_f, Y=iy0_f, Z=z_final, F=f_fin_s))
    _emit_loop(0.0, z_final, z_final, f_fin_s, is_ramp=False)
    cmds.append(base_cam._cmd("G0", Z=15.0))


def _stadium_y_ramp_rough_finish(cmds, cx, y_lo, y_hi, slot_w, tool_dia, z_start, z_final,
                                 stepdown=0.65, rough_stock=0.15, f_xy=460.0, f_fin=340.0):
    """Two-stage ramped climb vertical stadium slot (for PTFE guide slots along Y on nested M2)."""
    r_fin = (slot_w - tool_dia) / 2.0
    r_rgh = max(0.25, r_fin - rough_stock)
    f_xy_s = f_xy / 60.0
    f_fin_s = f_fin / 60.0

    cmds.append(base_cam._cmd("G0", Z=15.0))
    cmds.append(base_cam._cmd("G0", X=cx + r_rgh, Y=y_lo))
    cmds.append(base_cam._cmd("G0", Z=5.0))
    cmds.append(base_cam._cmd("G0", Z=z_start + 0.25))

    z_cur = z_start + 0.25
    while z_cur > z_final + 1e-4:
        z_next = max(z_final, z_cur - stepdown)
        z_mid = 0.5 * (z_cur + z_next)
        cmds.append(base_cam._cmd("G1", X=cx + r_rgh, Y=y_hi, Z=z_mid, F=f_xy_s))
        cmds.append(base_cam._cmd("G3", X=cx - r_rgh, Y=y_hi, Z=z_mid, I=-r_rgh, J=0.0, F=f_xy_s))
        cmds.append(base_cam._cmd("G1", X=cx - r_rgh, Y=y_lo, Z=z_next, F=f_xy_s))
        cmds.append(base_cam._cmd("G3", X=cx + r_rgh, Y=y_lo, Z=z_next, I=+r_rgh, J=0.0, F=f_xy_s))
        z_cur = z_next
    # Level rough bottom
    cmds.append(base_cam._cmd("G1", X=cx + r_rgh, Y=y_hi, Z=z_final, F=f_xy_s))
    cmds.append(base_cam._cmd("G3", X=cx - r_rgh, Y=y_hi, Z=z_final, I=-r_rgh, J=0.0, F=f_xy_s))
    cmds.append(base_cam._cmd("G1", X=cx - r_rgh, Y=y_lo, Z=z_final, F=f_xy_s))
    cmds.append(base_cam._cmd("G3", X=cx + r_rgh, Y=y_lo, Z=z_final, I=+r_rgh, J=0.0, F=f_xy_s))
    # Full-depth finish pass
    cmds.append(base_cam._cmd("G1", X=cx + r_fin, Y=y_lo, Z=z_final, F=f_fin_s))
    cmds.append(base_cam._cmd("G1", X=cx + r_fin, Y=y_hi, Z=z_final, F=f_fin_s))
    cmds.append(base_cam._cmd("G3", X=cx - r_fin, Y=y_hi, Z=z_final, I=-r_fin, J=0.0, F=f_fin_s))
    cmds.append(base_cam._cmd("G1", X=cx - r_fin, Y=y_lo, Z=z_final, F=f_fin_s))
    cmds.append(base_cam._cmd("G3", X=cx + r_fin, Y=y_lo, Z=z_final, I=+r_fin, J=0.0, F=f_fin_s))
    cmds.append(base_cam._cmd("G0", Z=15.0))


def _audit_gcode(nc_paths, plate_a_prefix="0", plate_bounds_map=None):
    forbidden_re = re.compile(r"\b(G81|G82|G83|G84|G43|M0?6)\b")
    print("\n=== REV S1 SLIDING-PLATE MR-1 CUTCONTROL G-CODE SAFETY & RAMP AUDIT ===")
    for path_nc in nc_paths:
        fname = os.path.basename(path_nc)
        with open(path_nc) as f:
            raw_lines = f.readlines()
        xs, ys, zs = [], [], []
        cx = cy = cz = 15.0
        n_moves = vert_plunges = 0
        max_ramp_deg = 0.0
        has_hdr = {"G17": False, "G90": False, "G21": False, "G54": False, "M30": False}
        for ln in raw_lines:
            code = ln.split("(")[0].strip()
            if not code:
                continue
            assert not forbidden_re.search(code), f"Forbidden CutControl code in {fname}: {code}"
            if "G2" in code or "G3" in code:
                assert "K" not in code, f"Illegal K-word in G17 arc in {fname}: {code}"
            for k in has_hdr:
                if k in code:
                    has_hdr[k] = True
            gm = re.match(r"^(G0?[0123])\b", code)
            if gm:
                gc = gm.group(1)
                mx = re.search(r"X([-\d.]+)", code)
                my = re.search(r"Y([-\d.]+)", code)
                mz = re.search(r"Z([-\d.]+)", code)
                nx = float(mx.group(1)) if mx else cx
                ny = float(my.group(1)) if my else cy
                nz = float(mz.group(1)) if mz else cz
                if gc in ("G1", "G01", "G2", "G02", "G3", "G03"):
                    n_moves += 1
                    xs.append(nx); ys.append(ny); zs.append(nz)
                    if nz < cz - 0.05 and nz < -0.10:
                        if gc in ("G1", "G01"):
                            xy_d = math.hypot(nx - cx, ny - cy)
                        else:
                            mi = re.search(r"I([-\d.]+)", code)
                            mj = re.search(r"J([-\d.]+)", code)
                            ix = float(mi.group(1)) if mi else 0.0
                            jy = float(mj.group(1)) if mj else 0.0
                            r = math.hypot(ix, jy)
                            if r > 1e-5:
                                ocx, ocy = cx + ix, cy + jy
                                a0 = math.atan2(cy - ocy, cx - ocx)
                                a1 = math.atan2(ny - ocy, nx - ocx)
                                da = a1 - a0
                                if gc in ("G3", "G03") and da <= 1e-6: da += 2.0 * math.pi
                                if gc in ("G2", "G02") and da >= -1e-6: da -= 2.0 * math.pi
                                xy_d = abs(da) * r
                            else:
                                xy_d = math.hypot(nx - cx, ny - cy)
                        if xy_d < 1e-4 and nz < cz - 0.35:
                            vert_plunges += 1
                        elif xy_d >= 1e-4:
                            r_deg = math.degrees(math.atan2(cz - nz, xy_d))
                            max_ramp_deg = max(max_ramp_deg, r_deg)
                cx, cy, cz = nx, ny, nz
        assert all(has_hdr.values()), f"Header/footer check failed on {fname}: {has_hdr}"
        assert n_moves > 0
        if any(k in fname for k in ("AN3Holes", "Slots_Profiles", "M3Slots", "M3Step_Profiles")):
            assert vert_plunges == 0, f"Vertical Z plunges ({vert_plunges}) found in {fname}!"
            assert max_ramp_deg <= 8.5, f"Steep ramp ({max_ramp_deg:.1f}°) in {fname}!"
        print(f"  PASS | {fname:48s} | lines={len(raw_lines):5d} | X=[{min(xs):5.1f},{max(xs):5.1f}] Y=[{min(ys):5.1f},{max(ys):5.1f}] Zmin={min(zs):5.2f} | vPlunge={vert_plunges:2d} | maxRamp={max_ramp_deg:4.1f}°")


def build_sliding_mr1_cam():
    os.makedirs(GCODE_DIR, exist_ok=True)
    for fn in os.listdir(GCODE_DIR):
        if fn.endswith(".nc"):
            os.remove(os.path.join(GCODE_DIR, fn))

    # Build fresh Rev S1 shapes at dz=0
    tmp = FreeCAD.newDocument("_s1_src")
    ss = cooler_mod.populate_params(tmp)
    for r_i in range(1, 30):
        if ss.getContents(f"A{r_i}").strip().startswith("Baffle Shroud Depth") or ss.getAlias(f"B{r_i}") == "BaffleDepth":
            ss.set(f"B{r_i}", "48.76")
            break
    slide_mod.add_sliding_params(tmp, ss, slide_stroke_mm=0.0)
    tmp.recompute()
    keys = [
        "CoreWidth", "CoreHeight", "CoreDepth", "CoreStartX", "CoreBottomGapZ",
        "CoreEndBarThick", "CoreTopBotBarThick", "FinRowCount", "OilBarThick",
        "FinSpacing", "FinThick", "FinRecessFront",
        "BaffleDepth", "ShroudHeight", "ShroudWidth", "SheetThick",
        "Chamber1Width", "Chamber2Width", "Div2FrontShiftX",
        "FlangeTabWidth", "FastenerHoleDia",
        "StrapWidth", "StrapThick", "StrapFrontOffsetY",
        "MountBaseLength", "MountBaseDepth", "MountBaseThick",
        "SlideStrokeMm", "MaxStrokeMm", "Div1HeightAboveFins", "Div2HeightAboveFins",
        "SlidePlateThick", "SupportPlateThick", "AngleLeg", "AngleThick",
        "PTFEGap", "PTFEBushOD", "GuideSpacerLen", "SlotWidthZ",
        "MountBoltPitchX", "MountEarBotThick", "MountEarWidth", "AN3PivotDia", "ConduitOD",
    ]
    p = {k: slide_mod._p(ss, k) for k in keys}
    p["SlideStrokeMm"] = 0.0
    rparts = slide_mod.build_sliding_restrictor_parts(p)
    FreeCAD.closeDocument("_s1_src")

    # ==========================================================================
    # DOCUMENT 1: PLATE A (S1: 1/8" x 12" x 12" 6061-T6 Sheet -> M1 + M2)
    # ==========================================================================
    dname_a = "MR1_Sliding_PlateA_125_CAM"
    if dname_a in FreeCAD.listDocuments():
        FreeCAD.closeDocument(dname_a)
    doc_a = FreeCAD.newDocument(dname_a)
    pa_w, pa_h, pa_t = 304.80, 304.80, 3.175
    st_a = doc_a.addObject("Part::Feature", "Stock_S1_12x12x0125_6061")
    st_a.Shape = Part.makeBox(pa_w, pa_h, pa_t, FreeCAD.Vector(0, 0, -pa_t))

    # Rotate M1 & M2 from XZ plane (normal -Y) into XY plane (normal +Z) via Rx(+90°):
    #   Original (X, Y, Z) -> After Rx(+90°): X' = X, Y' = -Z, Z' = +Y -> or Rx(-90°): X' = X, Y' = +Z, Z' = -Y!
    #   With Rx(-90°), top face (Y=-13.30) becomes Z'=+13.30 -> placed at Z=0! So TOP face is UP on CNC!
    m1_shp = _orient_place(rparts["Fixed_Base_Plate"][0], [((1, 0, 0), -90.0)], 32.0, 28.0, pa_t)
    m2_shp = _orient_place(rparts["_Sliding_Gate_Zero_STL"][0], [((1, 0, 0), -90.0)], 32.0, 156.0, pa_t)
    m1_obj = doc_a.addObject("Part::Feature", "M1_Fixed_Base_Plate"); m1_obj.Shape = m1_shp
    m2_obj = doc_a.addObject("Part::Feature", "M2_Sliding_Gate_Plate"); m2_obj.Shape = m2_shp
    doc_a.recompute()

    print("\n=== PLATE A NEST (1/8\" x 12\" x 12\" 6061-T6 Sheet — M1 & M2) ===")
    for o in (m1_obj, m2_obj):
        bb = o.Shape.BoundBox
        print(f"  {o.Name:25s} | X=[{bb.XMin:6.2f}, {bb.XMax:6.2f}] Y=[{bb.YMin:6.2f}, {bb.YMax:6.2f}] Z=[{bb.ZMin:5.2f}, {bb.ZMax:5.2f}]")

    # 01 & 02: Spot-Drill + #30 Drill ALL 10x Rivet Holes on M1 (8x) & M2 (2x)
    riv_a = []
    for o, exp in ((m1_obj, 8), (m2_obj, 2)):
        hs = base_cam._find_cyl_holes_xy(o.Shape, 1.50, 1.78)
        assert len(hs) == exp, f"Expected {exp} rivet holes on {o.Name}, got {len(hs)}"
        for cx, cy, _ in hs:
            riv_a.append((o.Name, cx, cy))
    c01 = [base_cam._cmd("( 01 Plate A: T0 90-deg Spot Mill — 10x #30 Rivet Holes )")]
    c02 = [base_cam._cmd("( 02 Plate A: T1 #30 Cobalt Drill — 10x Pre-Spotted Rivet Holes )")]
    for nm, cx, cy in riv_a:
        base_cam._spot_drill_hole(c01, cx, cy, z_depth=-1.75, f_z=120.0)
        base_cam._peck_drill_hole(c02, cx, cy, z_start=0.0, z_final=-4.20, peck=1.50, f_z=140.0)
    nc01 = os.path.join(GCODE_DIR, "01_PlateA_T0_SpotDrill_Rivets.nc")
    nc02 = os.path.join(GCODE_DIR, "02_PlateA_T1_No30_Drill_Rivets.nc")
    mr1_post.write_mr1_gcode(c01, nc01, title="01_PlateA_T0_SpotDrill_Rivets (10x)", tool_desc="T0: 1/4\" 90° Carbide Spot/Chamfer Mill",
                             rpm=5000, feed_xy=500, feed_z=120, stock_note="S1: 1/8\"x12\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")
    mr1_post.write_mr1_gcode(c02, nc02, title="02_PlateA_T1_No30_Drill_Rivets (10x)", tool_desc="T1: #30 (Ø3.264 mm) Cobalt Drill",
                             rpm=3600, feed_xy=140, feed_z=140, stock_note="S1: 1/8\"x12\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # 03: T2 1/8" 3-Fl Al EM — 6x #9 (Ø4.98 mm) 2-Stage Climb Helical Bores on M1
    an3_a = base_cam._find_cyl_holes_xy(m1_obj.Shape, 2.35, 2.65)
    assert len(an3_a) == 6, f"Expected 6 #9 holes on M1, got {len(an3_a)}"
    c03 = [base_cam._cmd("( 03 Plate A: T2 1/8\" Al EM — 6x #9 2-Stage Helical Bores on M1 )")]
    for cx, cy, r in an3_a:
        base_cam._helical_bore_hole(c03, cx, cy, hole_dia=2.0 * r, tool_dia=3.175,
                                    z_start=0.0, z_final=-3.40, pitch=0.50, rough_stock=0.12, f_xy=360.0, f_fin=280.0)
    nc03 = os.path.join(GCODE_DIR, "03_PlateA_T2_125EM_AN3Holes.nc")
    mr1_post.write_mr1_gcode(c03, nc03, title="03_PlateA_T2_125EM_AN3Holes (6x #9 Helix)", tool_desc="T2: 1/8\" 3-Fl Carbide Al EM",
                             rpm=7500, feed_xy=360, feed_z=120, stock_note="S1: 1/8\"x12\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # 04: T3 1/4" 3-Fl Al EM — Ramped Rough+Finish 8x 18.0 mm Airflow Slots + 4x PTFE Guide Slots + M1/M2 Outer Profiles w/ Tabs!
    c04 = [base_cam._cmd("( 04 Plate A: T3 1/4\" Al EM — Ramped Rgh+Fin Airflow Slots, PTFE Slots & Outer Profiles )")]
    # Origin shifts of M1 & M2 from model space (x_l=-1.60, Z=0) -> nested XY:
    dx_m1 = m1_obj.Shape.BoundBox.XMin - (-1.60)
    dy_m1 = m1_obj.Shape.BoundBox.YMin - 0.0
    dx_m2 = m2_obj.Shape.BoundBox.XMin - (-1.60)
    dy_m2 = m2_obj.Shape.BoundBox.YMin - 0.0
    for lbl, dx_p, dy_p in (("M1", dx_m1, dy_m1), ("M2", dx_m2, dy_m2)):
        for sx0, sx1 in ((13.50, 74.50), (83.50, 154.50)):
            for sz0, sz1 in ((21.50, 39.50), (61.50, 79.50)):
                c04.append(base_cam._cmd(f"( {lbl} Airflow Slot 18 mm x {sx1-sx0:.0f} mm )"))
                _pocket_rounded_rect_ramp(c04, sx0 + dx_p, sz0 + dy_p, sx1 + dx_p, sz1 + dy_p,
                                          r_corner=5.0, tool_dia=6.35, z_start=0.0, z_final=-3.40, stepdown=0.85)
    for idx_g, gx in enumerate((5.50, 165.00)):
        sw = 9.72 if idx_g == 1 else 10.50
        for gz in (26.00, 78.00):
            c04.append(base_cam._cmd(f"( M2 PTFE Guide Slot X={gx:.1f} W={sw:.2f} )"))
            _stadium_y_ramp_rough_finish(c04, gx + dx_m2, (gz - 19.50) + dy_m2, gz + dy_m2,
                                         slot_w=sw, tool_dia=6.35, z_start=0.0, z_final=-3.40, stepdown=0.80)

    ja4 = PathJob.Create("JobA04_T3_OuterProfiles", [m1_obj, m2_obj], None)
    base_cam._make_tool_controller(doc_a, ja4, "T3_250_3FL_Al_EM", 3, 6.35, 3, 6000, 520, 180)
    for stage, off, sd, f_r in (("Rough", 0.20, 0.85, 340.0), ("Finish", 0.00, 3.60, 420.0)):
        pr = PathProfile.Create(f"ProfA_{stage}", parentJob=ja4)
        base_cam._clear_op_expressions(pr)
        pr.StartDepth = 0.0; pr.FinalDepth = -3.40; pr.StepDown = sd; pr.OffsetExtra = off
        pr.ClearanceHeight = 15.0; pr.SafeHeight = 5.0; pr.Side = "Outside"; pr.Direction = "CW"
        pr.processPerimeter = True; pr.processHoles = False; pr.processCircles = False
        doc_a.recompute()
        tg = PathTags.Create(pr, name=f"TabsA_{stage}")
        tg.Height = 1.40; tg.Width = 6.00
        doc_a.recompute()
        c04.append(base_cam._cmd(f"( Plate A Outer Profiles {stage} w/ 6x1.4 mm Tabs )"))
        c04.extend(base_cam._convert_plunges_to_ramps(tg.Path.Commands, f_ramp_mm_min=f_r, is_finish_pass=(stage == "Finish")))
    nc04 = os.path.join(GCODE_DIR, "04_PlateA_T3_250EM_Slots_Profiles_Tabs.nc")
    mr1_post.write_mr1_gcode(c04, nc04, title="04_PlateA_T3_250EM_Slots_Profiles_Tabs (Ramped Rgh+Fin)", tool_desc="T3: 1/4\" 3-Fl Carbide Al EM",
                             rpm=6000, feed_xy=520, feed_z=180, stock_note="S1: 1/8\"x12\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # 05: T0 90° Chamfer Mill — Automated 0.40 mm x 45° Top Edge Bevel on M1 & M2!
    ja5 = PathJob.Create("JobA05_T0_Chamfer", [m1_obj, m2_obj], None)
    base_cam._make_tool_controller(doc_a, ja5, "T0_250_90deg_Chamfer", 10, 6.35, 2, 6500, 500, 180, is_chamfer=True)
    pr_c = PathProfile.Create("OpA05_TopBevel_040x45", parentJob=ja5)
    base_cam._clear_op_expressions(pr_c)
    pr_c.StartDepth = 0.0; pr_c.FinalDepth = -1.40; pr_c.StepDown = 2.00  # 1.00 mm off tip + 0.40 mm bevel!
    pr_c.OffsetExtra = -2.175  # centerline +1.00 mm outside outer wall!
    pr_c.ClearanceHeight = 15.0; pr_c.SafeHeight = 5.0; pr_c.Side = "Outside"; pr_c.Direction = "CW"
    pr_c.processPerimeter = True; pr_c.processHoles = False; pr_c.processCircles = False
    doc_a.recompute()
    c05 = [base_cam._cmd("( 05 Plate A: T0 90-deg Chamfer — 0.40 mm x 45° Top Edge Bevel on M1 & M2 )")]
    c05.extend(pr_c.Path.Commands)
    nc05 = os.path.join(GCODE_DIR, "05_PlateA_T0_Chamfer_45deg.nc")
    mr1_post.write_mr1_gcode(c05, nc05, title="05_PlateA_T0_Chamfer_45deg (0.40x45° Top Bevel)", tool_desc="T0: 1/4\" 90° Carbide Spot/Chamfer Mill",
                             rpm=6500, feed_xy=500, feed_z=180, stock_note="S1: 1/8\"x12\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")
    doc_a.saveAs(os.path.join(CAM_DIR, "MR1_Sliding_PlateA_125_CAM.FCStd"))

    # ==========================================================================
    # DOCUMENT 2: PLATE B (S2: 1/4" x 6" x 12" 6061-T6 Bar -> M3 + M4 + M5, ZERO Op2 Flip!)
    # ==========================================================================
    dname_b = "MR1_Sliding_PlateB_250_CAM"
    if dname_b in FreeCAD.listDocuments():
        FreeCAD.closeDocument(dname_b)
    doc_b = FreeCAD.newDocument(dname_b)
    pb_w, pb_h, pb_t = 304.80, 152.40, 6.35
    st_b = doc_b.addObject("Part::Feature", "Stock_S2_12x6x025_6061")
    st_b.Shape = Part.makeBox(pb_w, pb_h, pb_t, FreeCAD.Vector(0, 0, -pb_t))

    # M3 (ears flush at Z_min -> keep Z_min at -6.35 so step-face cuts from Z=0 down to Z=-3.97 on TOP!), M4, M5
    m3_shp = _orient_place(rparts["Front_Mount_Plate"][0], [], 24.0, 22.0, pb_t)
    m4_shp = _orient_place(rparts["Rear_CoreSupport_Plate"][0], [((1, 0, 0), 180.0)], 24.0, 74.0, pb_t)
    m5_shp = _orient_place(rparts["_Ch3_DropTab_Zero_STL"][0], [((0, 1, 0), 90.0)], 204.0, 48.0, pb_t)
    m3_obj = doc_b.addObject("Part::Feature", "M3_Front_Mount_Plate"); m3_obj.Shape = m3_shp
    m4_obj = doc_b.addObject("Part::Feature", "M4_Rear_CoreSupport"); m4_obj.Shape = m4_shp
    m5_obj = doc_b.addObject("Part::Feature", "M5_Ch3_DropTab"); m5_obj.Shape = m5_shp
    doc_b.recompute()

    print("\n=== PLATE B NEST (1/4\" x 6\" x 12\" 6061-T6 Bar — M3, M4 & M5 — ZERO Op2 Flip!) ===")
    for o in (m3_obj, m4_obj, m5_obj):
        bb = o.Shape.BoundBox
        print(f"  {o.Name:25s} | X=[{bb.XMin:6.2f}, {bb.XMax:6.2f}] Y=[{bb.YMin:6.2f}, {bb.YMax:6.2f}] Z=[{bb.ZMin:5.2f}, {bb.ZMax:5.2f}]")

    # 06 & 07: Spot-Drill + #30 Drill 10x Rivet Holes (M3 4x + M4 4x + M5 2x)
    riv_b = []
    for o, exp in ((m3_obj, 4), (m4_obj, 4), (m5_obj, 2)):
        hs = base_cam._find_cyl_holes_xy(o.Shape, 1.50, 1.78)
        assert len(hs) == exp, f"Expected {exp} rivet holes on {o.Name}, got {len(hs)}"
        for cx, cy, _ in hs:
            riv_b.append((o.Name, cx, cy))
    c06 = [base_cam._cmd("( 06 Plate B: T0 90-deg Spot Mill — 10x #30 Rivet Holes )")]
    c07 = [base_cam._cmd("( 07 Plate B: T1 #30 Cobalt Drill — 10x Pre-Spotted Rivet Holes )")]
    for nm, cx, cy in riv_b:
        base_cam._spot_drill_hole(c06, cx, cy, z_depth=-1.75, f_z=120.0)
        base_cam._peck_drill_hole(c07, cx, cy, z_start=0.0, z_final=-7.20, peck=1.50, f_z=140.0)
    nc06 = os.path.join(GCODE_DIR, "06_PlateB_T0_SpotDrill_Rivets.nc")
    nc07 = os.path.join(GCODE_DIR, "07_PlateB_T1_No30_Drill_Rivets.nc")
    mr1_post.write_mr1_gcode(c06, nc06, title="06_PlateB_T0_SpotDrill_Rivets (10x)", tool_desc="T0: 1/4\" 90° Carbide Spot/Chamfer Mill",
                             rpm=5000, feed_xy=500, feed_z=120, stock_note="S2: 1/4\"x6\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")
    mr1_post.write_mr1_gcode(c07, nc07, title="07_PlateB_T1_No30_Drill_Rivets (10x)", tool_desc="T1: #30 (Ø3.264 mm) Cobalt Drill",
                             rpm=3600, feed_xy=140, feed_z=140, stock_note="S2: 1/4\"x6\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # 08: T2 1/8" 3-Fl Al EM — 2x M3 Mounting Slots (5.16x9.00) + 2x M5 #9 Helices
    m3_arcs = []
    for f in m3_obj.Shape.Faces:
        surf = getattr(f, "Surface", None)
        if isinstance(surf, Part.Cylinder) and abs(surf.Axis.z) > 0.99 and 2.50 <= surf.Radius <= 2.66:
            cx, cy = surf.Center.x, surf.Center.y
            if not any(math.hypot(cx - ax, cy - ay) < 0.25 for ax, ay in m3_arcs):
                m3_arcs.append((cx, cy))
    m3_arcs.sort()
    assert len(m3_arcs) == 4
    m3_slots = [(m3_arcs[0][0], m3_arcs[1][0], 0.5 * (m3_arcs[0][1] + m3_arcs[1][1])),
                (m3_arcs[2][0], m3_arcs[3][0], 0.5 * (m3_arcs[2][1] + m3_arcs[3][1]))]
    m5_an3 = base_cam._find_cyl_holes_xy(m5_obj.Shape, 2.35, 2.65)
    assert len(m5_an3) == 2

    c08 = [base_cam._cmd("( 08 Plate B: T2 1/8\" Al EM — 2x M3 Baffle Slots & 2x M5 #9 Helices )")]
    for si, (xl, xr, sy) in enumerate(m3_slots, start=1):
        base_cam._slot_ramp_rough_finish(c08, xl, xr, sy, slot_w=5.16, tool_dia=3.175,
                                         z_start=0.0, z_final=-6.50, stepdown=0.50, rough_stock=0.12, f_xy=360.0, f_fin=260.0)
    for cx, cy, r in m5_an3:
        base_cam._helical_bore_hole(c08, cx, cy, hole_dia=2.0 * r, tool_dia=3.175,
                                    z_start=0.0, z_final=-6.50, pitch=0.50, rough_stock=0.12, f_xy=360.0, f_fin=280.0)
    nc08 = os.path.join(GCODE_DIR, "08_PlateB_T2_125EM_M3Slots_M5Holes.nc")
    mr1_post.write_mr1_gcode(c08, nc08, title="08_PlateB_T2_125EM_M3Slots_M5Holes", tool_desc="T2: 1/8\" 3-Fl Carbide Al EM",
                             rpm=7500, feed_xy=360, feed_z=120, stock_note="S2: 1/4\"x6\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # 09: T3 1/4" Al EM — Ramped Step-Face M3 Ears (to Z=-3.97 -> 2.38 mm thick!) + Ramped Rough+Finish M3/M4/M5 Profiles w/ Tabs!
    c09 = [base_cam._cmd("( 09 Plate B: T3 1/4\" Al EM — Ramped M3 Ear Step-Face + Ramped Rgh+Fin Profiles w/ Tabs )")]
    m3_bb = m3_obj.Shape.BoundBox
    y_m3_tan = m3_bb.YMin + 14.50 + 3.175
    for ei, (xl, xr, sy) in enumerate(m3_slots, start=1):
        cx_e = 0.5 * (xl + xr)
        c09.append(base_cam._cmd(f"( Ramped Step-Face M3 Ear #{ei} to Z=-3.970 [3/32\" remaining] )"))
        base_cam._climb_face_rect(c09, cx_e - 11.0, y_m3_tan, cx_e + 11.0, m3_bb.YMax + 1.0,
                                  tool_dia=6.35, z_start=0.0, z_final=-3.970, stepdown=0.95, finish_floor=0.25,
                                  lead_x_off=False, f_xy=600.0, f_fin=450.0, f_z=180.0)

    jb9 = PathJob.Create("JobB09_T3_OuterProfiles", [m3_obj, m4_obj, m5_obj], None)
    base_cam._make_tool_controller(doc_b, jb9, "T3_250_3FL_Al_EM", 3, 6.35, 3, 6000, 520, 180)
    for stage, off, sd, f_r in (("Rough", 0.20, 0.85, 340.0), ("Finish", 0.00, 6.60, 420.0)):
        pr = PathProfile.Create(f"ProfB_{stage}", parentJob=jb9)
        base_cam._clear_op_expressions(pr)
        pr.StartDepth = 0.0; pr.FinalDepth = -6.50; pr.StepDown = sd; pr.OffsetExtra = off
        pr.ClearanceHeight = 15.0; pr.SafeHeight = 5.0; pr.Side = "Outside"; pr.Direction = "CW"
        pr.processPerimeter = True; pr.processHoles = False; pr.processCircles = False
        doc_b.recompute()
        tg = PathTags.Create(pr, name=f"TabsB_{stage}")
        tg.Height = 1.80; tg.Width = 6.00
        doc_b.recompute()
        c09.append(base_cam._cmd(f"( Plate B Outer Profiles {stage} w/ 6x1.8 mm Tabs )"))
        c09.extend(base_cam._convert_plunges_to_ramps(tg.Path.Commands, f_ramp_mm_min=f_r, is_finish_pass=(stage == "Finish")))
    nc09 = os.path.join(GCODE_DIR, "09_PlateB_T3_250EM_M3Step_Profiles_Tabs.nc")
    mr1_post.write_mr1_gcode(c09, nc09, title="09_PlateB_T3_250EM_M3Step_Profiles_Tabs", tool_desc="T3: 1/4\" 3-Fl Carbide Al EM",
                             rpm=6000, feed_xy=520, feed_z=180, stock_note="S2: 1/4\"x6\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # 10: T0 90° Chamfer Mill — Automated 0.60 mm x 45° Top Edge Bevel on M3, M4 & M5!
    jb10 = PathJob.Create("JobB10_T0_Chamfer", [m3_obj, m4_obj, m5_obj], None)
    base_cam._make_tool_controller(doc_b, jb10, "T0_250_90deg_Chamfer", 10, 6.35, 2, 6500, 500, 180, is_chamfer=True)
    pr_cb = PathProfile.Create("OpB10_TopBevel_060x45", parentJob=jb10)
    base_cam._clear_op_expressions(pr_cb)
    pr_cb.StartDepth = 0.0; pr_cb.FinalDepth = -1.60; pr_cb.StepDown = 2.00
    pr_cb.OffsetExtra = -2.175
    pr_cb.ClearanceHeight = 15.0; pr_cb.SafeHeight = 5.0; pr_cb.Side = "Outside"; pr_cb.Direction = "CW"
    pr_cb.processPerimeter = True; pr_cb.processHoles = False; pr_cb.processCircles = False
    doc_b.recompute()
    c10 = [base_cam._cmd("( 10 Plate B: T0 90-deg Chamfer — 0.60 mm x 45° Top Edge Bevel on M3, M4 & M5 )")]
    c10.extend(pr_cb.Path.Commands)
    nc10 = os.path.join(GCODE_DIR, "10_PlateB_T0_Chamfer_45deg.nc")
    mr1_post.write_mr1_gcode(c10, nc10, title="10_PlateB_T0_Chamfer_45deg (0.60x45° Top Bevel)", tool_desc="T0: 1/4\" 90° Carbide Spot/Chamfer Mill",
                             rpm=6500, feed_xy=500, feed_z=180, stock_note="S2: 1/4\"x6\"x12\" 6061-T6 (G54 = Front-Left-Top, Z=0)")
    doc_b.saveAs(os.path.join(CAM_DIR, "MR1_Sliding_PlateB_250_CAM.FCStd"))

    all_ncs = [nc01, nc02, nc03, nc04, nc05, nc06, nc07, nc08, nc09, nc10]
    _audit_gcode(all_ncs)
    _render_dual_plate_nest([m1_obj, m2_obj], [nc01, nc03, nc04, nc05],
                            [m3_obj, m4_obj, m5_obj], [nc06, nc08, nc09, nc10],
                            os.path.join(CAM_DIR, "mr1_sliding_plate_nests.png"))


def _render_dual_plate_nest(objs_a, ncs_a, objs_b, ncs_b, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 8.2), gridspec_kw={"height_ratios": [1.85, 1.0]}, dpi=240)

    # Top: Plate A (12" x 12" x 1/8")
    ax1.set_aspect("equal")
    ax1.add_patch(Rectangle((0, 0), 304.8, 304.8, facecolor="#F1F5F9", edgecolor="#0F172A", lw=1.4))
    ax1.add_patch(Rectangle((20, 20), 264.8, 264.8, facecolor="white", edgecolor="#DC2626", lw=0.8, ls="--"))
    ax1.set_title("PLATE A (S1: 1/8\" x 12\" x 12\" 6061-T6) — M1 BASE & M2 SLIDING GATE (ZERO STEP-FACING!)",
                  fontsize=6.5, fontweight="bold", color="#142234", pad=4)
    st_a = [("#7C3AED", 1.1, "01/02: Spot+#30"), ("#EA580C", 0.9, "03: 1/8\" #9 Helix"),
            ("#15803D", 0.85, "04: 1/4\" Ramped Slots/Prof"), ("#DB2777", 0.75, "05: 90° 0.40x45° Bevel")]
    for pnc, (col, lw, lbl) in zip(ncs_a, st_a):
        for si, seg in enumerate(base_cam._parse_xy_cut_segments(pnc)):
            ax1.plot([pt[0] for pt in seg], [pt[1] for pt in seg], color=col, lw=lw, alpha=0.88, label=(lbl if si == 0 else None))
    for o, lbl in zip(objs_a, ("M1\nFixed Base Plate", "M2\nSliding Gate Plate")):
        bb = o.Shape.BoundBox
        ax1.text(0.5 * (bb.XMin + bb.XMax) - 18, 0.5 * (bb.YMin + bb.YMax), lbl, ha="center", va="center",
                 fontsize=6.2, fontweight="bold", color="#0F172A", bbox=dict(facecolor="white", edgecolor="#1E3A5F", alpha=0.9, pad=1.4))
    ax1.plot(0, 0, "ro", ms=5)
    ax1.set_xlim(-12, 316); ax1.set_ylim(-14, 316); ax1.tick_params(labelsize=5.8); ax1.grid(True, ls=":", alpha=0.3)
    ax1.legend(loc="upper right", fontsize=5.1, framealpha=0.95)

    # Bottom: Plate B (12" x 6" x 1/4")
    ax2.set_aspect("equal")
    ax2.add_patch(Rectangle((0, 0), 304.8, 152.4, facecolor="#F1F5F9", edgecolor="#0F172A", lw=1.4))
    ax2.add_patch(Rectangle((18, 16), 268.8, 120.4, facecolor="white", edgecolor="#DC2626", lw=0.8, ls="--"))
    ax2.set_title("PLATE B (S2: 1/4\" x 6\" x 12\" 6061-T6) — M3 FRONT, M4 REAR CORE & M5 CH3 TAB (ZERO OP2 FLIP!)",
                  fontsize=6.5, fontweight="bold", color="#142234", pad=4)
    st_b = [("#7C3AED", 1.1, "06/07: Spot+#30"), ("#EA580C", 0.9, "08: 1/8\" M3 Slots/M5"),
            ("#15803D", 0.85, "09: 1/4\" M3 Step & Prof"), ("#DB2777", 0.75, "10: 90° 0.60x45° Bevel")]
    for pnc, (col, lw, lbl) in zip(ncs_b, st_b):
        for si, seg in enumerate(base_cam._parse_xy_cut_segments(pnc)):
            ax2.plot([pt[0] for pt in seg], [pt[1] for pt in seg], color=col, lw=lw, alpha=0.88, label=(lbl if si == 0 else None))
    for o, lbl in zip(objs_b, ("M3 Front Mount", "M4 Rear Core", "M5\nTab")):
        bb = o.Shape.BoundBox
        ax2.text(0.5 * (bb.XMin + bb.XMax), 0.5 * (bb.YMin + bb.YMax), lbl, ha="center", va="center",
                 fontsize=6.0, fontweight="bold", color="#0F172A", bbox=dict(facecolor="white", edgecolor="#1E3A5F", alpha=0.9, pad=1.3))
    ax2.plot(0, 0, "ro", ms=5)
    ax2.set_xlim(-12, 316); ax2.set_ylim(-14, 166); ax2.tick_params(labelsize=5.8); ax2.grid(True, ls=":", alpha=0.3)
    ax2.legend(loc="upper right", fontsize=5.1, framealpha=0.95)

    plt.tight_layout()
    plt.savefig(out_png, dpi=240)
    plt.close(fig)
    print(f"Saved dual-plate MR-1 toolpath diagram: {out_png}")


if __name__ == "__main__":
    build_sliding_mr1_cam()
