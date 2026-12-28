"""
Pro-Grade Langmuir MR-1 Single-Sheet CAM Suite (Rev S5 — Option 2: 100% Flat 1/8" 6061-T6
Interlocking Tab-and-Slot + Underside TIG Stitch-Weld!) for sliding_plate_a/.

ONE SINGLE FLAT SHEET SETUP — ZERO PLATE B, ZERO OP2 FLIPS, ZERO #30 DRILL, ONLY 3 CUTTERS!
  Stock S1: 1/8" x 12" x 16" (304.8 x 406.4 x 3.175 mm) 6061-T6 Aluminum Sheet (~$28 total!)
  Cuts ALL SIX (6) parts (M1, M2, M3, M4, M5, M6) completely flat in ONE setup:
    01_Sheet_T1_125EM_Holes_Mortises_M3M4M5.nc  — T1: 1/8" 3-Fl Al EM (11x #9 helices, 2x M3 baffle
                                                  slots, 5x 3.35 mm interlocking mortise slots, &
                                                  ramped M3/M4/M5 profiles w/ R1.59 tenon roots!)
    02_Sheet_T2_250EM_Slots_SkelCh3_M1M2M6.nc   — T2: 1/4" 3-Fl Al EM (8x 18.5x60 air slots, 3x Skel
                                                  Ch3 pockets, 4x X PTFE guides, Scotch-yoke slot,
                                                  M6 Ø9.625 pivot bore & ramped M1/M2/M6 profiles!)
    03_Sheet_T0_Chamfer_45deg.nc                — T0: 1/4" 90° Chamfer Mill (CNC 0.40x45° top bevel
                                                  on ALL 6 parts M1–M6 while held rigidly by tabs!)

Outputs:
  - sliding_plate_a/mr1_cam/MR1_Sliding_SingleSheet_125_CAM.FCStd
  - sliding_plate_a/mr1_cam/gcode/01..03*.nc (3 CutControl-audited single-tool programs!)
  - sliding_plate_a/mr1_cam/mr1_sliding_plate_nests.png
"""

import math
import os
import re
import sys

import FreeCAD
import Part
import Path
from Path.Main import Job as PathJob
from Path.Op import Profile as PathProfile
from Path.Dressup import Tags as PathTags

CAM_DIR = os.path.dirname(os.path.abspath(__file__))
SLIDE_DIR = os.path.dirname(CAM_DIR)
ROOT_DIR = os.path.dirname(SLIDE_DIR)
GCODE_DIR = os.path.join(CAM_DIR, "gcode")
LOUVER_CAM_DIR = os.path.join(ROOT_DIR, "lourve_a", "mr1_cam")

for pth in (ROOT_DIR, SLIDE_DIR, LOUVER_CAM_DIR):
    if pth not in sys.path:
        sys.path.insert(0, pth)

import build_tsio360_oil_cooler as cooler_mod
import build_sliding_plate_restrictor as slide_mod
import mr1_cutcontrol_post as mr1_post
import build_mr1_cam as base_cam


def _orient_place(shape, rotations, x_tgt, y_tgt, stock_t):
    s = shape.copy()
    for axis, deg in rotations:
        s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(*axis), deg)
    bb = s.BoundBox
    s.translate(FreeCAD.Vector(x_tgt - bb.XMin, y_tgt - bb.YMin, -bb.ZMax))
    return s


def _pocket_rounded_rect_ramp(cmds, x0, y0, x1, y1, r_corner, tool_dia, z_start, z_final,
                              stepdown=0.85, rough_stock=0.18, f_xy=500.0, f_fin=360.0):
    """Pro 2-stage ramped rough + full-depth climb finish rounded-rectangle pocket (always ramps on LONG edge!)."""
    tr = tool_dia / 2.0
    max_step = tool_dia * 0.52

    def _trace_rrect_ccw(ax0, ay0, ax1, ay1, ar, z_d, f_feed, ramp_z=False):
        if ax1 - ax0 < 0.05 or ay1 - ay0 < 0.05:
            return
        ar = max(0.05, min(ar, 0.49 * (ax1 - ax0), 0.49 * (ay1 - ay0)))
        if (ay1 - ay0) >= (ax1 - ax0):
            # Tall pocket -> ramp along LONG right vertical edge!
            if ramp_z:
                cmds.append(base_cam._cmd("G1", X=ax1, Y=ay1 - ar, Z=z_d, F=min(f_feed, 300.0)))
            else:
                cmds.append(base_cam._cmd("G1", X=ax1, Y=ay1 - ar, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax1 - ar, Y=ay1, I=-ar, J=0.0, F=f_feed))
            cmds.append(base_cam._cmd("G1", X=ax0 + ar, Y=ay1, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax0, Y=ay1 - ar, I=0.0, J=-ar, F=f_feed))
            cmds.append(base_cam._cmd("G1", X=ax0, Y=ay0 + ar, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax0 + ar, Y=ay0, I=ar, J=0.0, F=f_feed))
            cmds.append(base_cam._cmd("G1", X=ax1 - ar, Y=ay0, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax1, Y=ay0 + ar, I=0.0, J=ar, F=f_feed))
            if ramp_z:
                cmds.append(base_cam._cmd("G1", X=ax1, Y=ay1 - ar, F=f_feed))
        else:
            # Wide pocket -> ramp along LONG bottom horizontal edge!
            if ramp_z:
                cmds.append(base_cam._cmd("G1", X=ax1 - ar, Y=ay0, Z=z_d, F=min(f_feed, 300.0)))
            else:
                cmds.append(base_cam._cmd("G1", X=ax1 - ar, Y=ay0, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax1, Y=ay0 + ar, I=0.0, J=ar, F=f_feed))
            cmds.append(base_cam._cmd("G1", X=ax1, Y=ay1 - ar, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax1 - ar, Y=ay1, I=-ar, J=0.0, F=f_feed))
            cmds.append(base_cam._cmd("G1", X=ax0 + ar, Y=ay1, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax0, Y=ay1 - ar, I=0.0, J=-ar, F=f_feed))
            cmds.append(base_cam._cmd("G1", X=ax0, Y=ay0 + ar, F=f_feed))
            cmds.append(base_cam._cmd("G3", X=ax0 + ar, Y=ay0, I=ar, J=0.0, F=f_feed))
            if ramp_z:
                cmds.append(base_cam._cmd("G1", X=ax1 - ar, Y=ay0, F=f_feed))

    def _start_pt(ax0, ay0, ax1, ay1, ar):
        ar = max(0.05, min(ar, 0.49 * (ax1 - ax0), 0.49 * (ay1 - ay0)))
        return (ax1, ay0 + ar) if (ay1 - ay0) >= (ax1 - ax0) else (ax0 + ar, ay0)

    rx0, ry0 = x0 + tr + rough_stock, y0 + tr + rough_stock
    rx1, ry1 = x1 - tr - rough_stock, y1 - tr - rough_stock
    rr = max(0.2, r_corner - tr - rough_stock)

    layers = []
    min_w = min(rx1 - rx0, ry1 - ry0)
    n_in = max(0, int(math.floor((min_w / 2.0) / max_step)))
    for k in range(n_in, -1, -1):
        ins = k * max_step
        lx0, ly0, lx1, ly1 = rx0 + ins, ry0 + ins, rx1 - ins, ry1 - ins
        if lx1 - lx0 > 0.3 and ly1 - ly0 > 0.3:
            layers.append((lx0, ly0, lx1, ly1, max(0.15, rr - ins)))

    zs = []
    zc = z_start
    while zc > z_final + 1e-4:
        zc = max(z_final, zc - stepdown)
        zs.append(zc)

    ix0, iy0, ix1, iy1, ir = layers[0]
    sx0, sy0 = _start_pt(ix0, iy0, ix1, iy1, ir)
    cmds.append(base_cam._cmd("G0", Z=15.0))
    cmds.append(base_cam._cmd("G0", X=sx0, Y=sy0))
    cmds.append(base_cam._cmd("G0", Z=1.5))
    cmds.append(base_cam._cmd("G1", Z=0.0, F=180.0))
    for zd in zs:
        for li, (lx0, ly0, lx1, ly1, lr) in enumerate(layers):
            px, py = _start_pt(lx0, ly0, lx1, ly1, lr)
            cmds.append(base_cam._cmd("G1", X=px, Y=py, F=f_xy))
            _trace_rrect_ccw(lx0, ly0, lx1, ly1, lr, zd, f_xy, ramp_z=(li == 0))
        cmds.append(base_cam._cmd("G1", X=sx0, Y=sy0, F=f_xy))

    # Full-depth climb finish pass (already at z_final inside pocket -> zero Z re-plunge!)
    fx0, fy0 = x0 + tr, y0 + tr
    fx1, fy1 = x1 - tr, y1 - tr
    fr = max(0.2, r_corner - tr)
    fpx, fpy = _start_pt(fx0, fy0, fx1, fy1, fr)
    cmds.append(base_cam._cmd("G1", X=fpx, Y=fpy, F=f_fin))
    _trace_rrect_ccw(fx0, fy0, fx1, fy1, fr, z_final, f_fin, ramp_z=False)
    cmds.append(base_cam._cmd("G0", Z=15.0))


def _stadium_y_ramp_rough_finish(cmds, cx, y_lo, y_hi, slot_w, tool_dia, z_start, z_final,
                                 stepdown=0.45, rough_stock=0.14, f_xy=440.0, f_fin=320.0):
    """Vertical stadium slot along Y with ramped climb entry (ZERO vertical plunge)."""
    r_tot = slot_w / 2.0 - tool_dia / 2.0
    for is_fin, off, sd, feed in ((False, rough_stock, stepdown, f_xy), (True, 0.0, stepdown, f_fin)):
        r = max(0.05, r_tot - off)
        cmds.append(base_cam._cmd("G0", Z=15.0))
        cmds.append(base_cam._cmd("G0", X=cx + r, Y=y_lo))
        cmds.append(base_cam._cmd("G0", Z=1.5))
        cmds.append(base_cam._cmd("G1", Z=0.0, F=180.0))
        zc = z_start
        while zc > z_final + 1e-4:
            zn = max(z_final, zc - sd)
            dz_half = 0.5 * (zn - zc)
            cmds.append(base_cam._cmd("G1", X=cx + r, Y=y_hi, Z=zc + dz_half, F=min(feed, 260.0)))
            cmds.append(base_cam._cmd("G3", X=cx - r, Y=y_hi, I=-r, J=0.0, F=feed))
            cmds.append(base_cam._cmd("G1", X=cx - r, Y=y_lo, Z=zn, F=min(feed, 260.0)))
            cmds.append(base_cam._cmd("G3", X=cx + r, Y=y_lo, I=r, J=0.0, F=feed))
            if is_fin and zn <= z_final + 1e-4:
                cmds.append(base_cam._cmd("G1", X=cx + r, Y=y_hi, F=feed))
                cmds.append(base_cam._cmd("G3", X=cx - r, Y=y_hi, I=-r, J=0.0, F=feed))
                cmds.append(base_cam._cmd("G1", X=cx - r, Y=y_lo, F=feed))
                cmds.append(base_cam._cmd("G3", X=cx + r, Y=y_lo, I=r, J=0.0, F=feed))
            zc = zn
        cmds.append(base_cam._cmd("G0", Z=15.0))


def _audit_gcode(nc_paths):
    forbidden_re = re.compile(r"\b(G81|G82|G83|G84|G43|M0?6)\b")
    print("\n=== REV S5 SINGLE-SHEET 1/8\" 6061 MR-1 CUTCONTROL G-CODE SAFETY & RAMP AUDIT ===")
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
                            max_ramp_deg = max(max_ramp_deg, math.degrees(math.atan2(cz - nz, xy_d)))
                cx, cy, cz = nx, ny, nz
        assert all(has_hdr.values()), f"Header/footer failed on {fname}: {has_hdr}"
        assert n_moves > 0
        if "Chamfer" not in fname:
            assert vert_plunges == 0, f"Vertical Z plunges ({vert_plunges}) found in {fname}!"
            assert max_ramp_deg <= 8.5, f"Steep ramp ({max_ramp_deg:.1f}°) in {fname}!"
        print(f"  PASS | {fname:48s} | lines={len(raw_lines):5d} | X=[{min(xs):5.1f},{max(xs):5.1f}] Y=[{min(ys):5.1f},{max(ys):5.1f}] Zmin={min(zs):5.2f} | vPlunge={vert_plunges:2d} | maxRamp={max_ramp_deg:4.1f}°")


def _parse_gcode_xy(path_nc):
    segs = []
    cx = cy = cz = 15.0
    for ln in open(path_nc):
        code = ln.split("(")[0].strip()
        gm = re.match(r"^(G0?[0123])\b", code)
        if not gm:
            continue
        gc = gm.group(1)
        mx = re.search(r"X([-\d.]+)", code); my = re.search(r"Y([-\d.]+)", code); mz = re.search(r"Z([-\d.]+)", code)
        nx = float(mx.group(1)) if mx else cx
        ny = float(my.group(1)) if my else cy
        nz = float(mz.group(1)) if mz else cz
        if gc in ("G1", "G01", "G2", "G02", "G3", "G03") and nz <= 0.05:
            if math.hypot(nx - cx, ny - cy) > 0.02:
                segs.append(((cx, cy), (nx, ny)))
        cx, cy, cz = nx, ny, nz
    return segs


def _render_single_sheet_nest(objs, nc_list, out_png, sw=304.8, sh=406.4):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(1, 1, figsize=(6.8, 9.2), dpi=220)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), sw, sh, facecolor="#F1F5F9", edgecolor="#0F172A", lw=1.6))
    ax.add_patch(Rectangle((18, 18), sw - 36, sh - 36, fill=False, edgecolor="#DC2626", lw=0.85, ls="--"))

    styles = [("#EA580C", 0.90, "01: 1/8\" #9, Mortises & M3/M4/M5"),
              ("#16A34A", 0.90, "02: 1/4\" Slots, SkelCh3 & M1/M2/M6"),
              ("#DB2777", 0.72, "03: 90° 0.40x45° Top Bevel (All 6!)")]
    for idx_nc, pnc in enumerate(nc_list):
        col, lw, lbl = styles[idx_nc]
        segs = _parse_gcode_xy(pnc)
        for si, ((x0, y0), (x1, y1)) in enumerate(segs):
            ax.plot([x0, x1], [y0, y1], color=col, lw=lw, label=lbl if si == 0 else None)

    labels = {
        "M1_Fixed_Base_Plate":   "M1 Base\n(4 Slots + Skel Ch3\n+ 4x Mortises)",
        "M2_Sliding_Gate_Plate": "M2 +X Gate",
        "M3_Front_Mount_Plate":  "M3 Front (3.00\" + 2x Tabs)",
        "M4_Rear_CoreSupport":   "M4 Rear Core (+ 2x Tabs)",
        "M5_Ch3_DropTab":        "M5 Tab\n(+1 Tab)",
        "M6_Bellcrank_90deg":    "M6 90°\n(+1 Mort)",
    }
    for o in objs:
        bb = o.Shape.BoundBox
        ax.text(0.5 * (bb.XMin + bb.XMax), 0.5 * (bb.YMin + bb.YMax), labels.get(o.Name, o.Name),
                ha="center", va="center", fontsize=6.8, fontweight="bold", color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#142234", lw=0.8, alpha=0.92))
    ax.plot(0, 0, "ro", ms=6.5, zorder=10)
    ax.set_title("SINGLE SHEET S1: 1/8\" x 12\" x 16\" 6061-T6 — ALL 6 PARTS (M1–M6) IN ONE SETUP!",
                 fontsize=8.2, fontweight="bold", color="#142234", pad=6)
    ax.set_xlim(-12, sw + 12); ax.set_ylim(-12, sh + 12)
    ax.tick_params(labelsize=6.8)
    ax.grid(True, lw=0.25, alpha=0.45)
    ax.legend(loc="upper right", fontsize=6.4, framealpha=0.95)
    plt.tight_layout()
    plt.savefig(out_png, dpi=220)
    plt.close(fig)
    print(f"Saved Rev S5 single-sheet MR-1 toolpath diagram: {out_png}")


def build_sliding_mr1_cam():
    os.makedirs(GCODE_DIR, exist_ok=True)
    for fn in os.listdir(GCODE_DIR):
        if fn.endswith(".nc"):
            os.remove(os.path.join(GCODE_DIR, fn))
    # Clean legacy two-plate FCStd files if present
    for old_fc in ("MR1_Sliding_PlateA_125_CAM.FCStd", "MR1_Sliding_PlateB_250_CAM.FCStd"):
        p_old = os.path.join(CAM_DIR, old_fc)
        if os.path.exists(p_old):
            os.remove(p_old)

    tmp = FreeCAD.newDocument("_s5_src")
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
        "SlidePlateThick", "TabRecessHeight", "MortiseSlotWidth",
        "PTFEGap", "PTFEBushOD", "GuideSpacerLen",
        "MountBoltPitchX", "MountEarWidth", "AN3PivotDia", "ConduitOD",
    ]
    p = {k: slide_mod._p(ss, k) for k in keys}
    p["SlideStrokeMm"] = 0.0
    rparts = slide_mod.build_sliding_restrictor_parts(p)
    FreeCAD.closeDocument("_s5_src")

    # ==========================================================================
    # SINGLE SHEET S1: 1/8" x 12" x 16" (304.8 x 406.4 x 3.175 mm) 6061-T6 Sheet
    # ALL SIX (6) PARTS (M1–M6) CUT COMPLETELY FLAT IN ONE SETUP — ZERO PLATE B!
    # ==========================================================================
    dname = "MR1_Sliding_SingleSheet_125_CAM"
    if dname in FreeCAD.listDocuments():
        FreeCAD.closeDocument(dname)
    doc = FreeCAD.newDocument(dname)
    sw, sh, st_t = 304.80, 406.40, 3.175
    st = doc.addObject("Part::Feature", "Stock_S1_12x16x0125_6061")
    st.Shape = Part.makeBox(sw, sh, st_t, FreeCAD.Vector(0, 0, -st_t))

    m1_shp = _orient_place(rparts["Fixed_Base_Plate"][0],       [((1, 0, 0), -90.0)], 24.0,  24.0, st_t)
    m2_shp = _orient_place(rparts["_Sliding_Gate_Zero_STL"][0], [((1, 0, 0), -90.0)], 24.0, 146.0, st_t)
    m4_shp = _orient_place(rparts["Rear_CoreSupport_Plate"][0], [((1, 0, 0), 180.0)], 24.0, 260.0, st_t)
    m3_shp = _orient_place(rparts["Front_Mount_Plate"][0],      [],                   24.0, 336.0, st_t)
    m6_shp = _orient_place(rparts["_Bellcrank_Zero_STL"][0],    [((1, 0, 0), -90.0)], 232.0, 168.0, st_t)
    m5_shp = _orient_place(rparts["_Ch3_DropTab_Zero_STL"][0],  [((0, 1, 0),  90.0)], 232.0, 268.0, st_t)

    m1_obj = doc.addObject("Part::Feature", "M1_Fixed_Base_Plate");   m1_obj.Shape = m1_shp
    m2_obj = doc.addObject("Part::Feature", "M2_Sliding_Gate_Plate"); m2_obj.Shape = m2_shp
    m3_obj = doc.addObject("Part::Feature", "M3_Front_Mount_Plate");  m3_obj.Shape = m3_shp
    m4_obj = doc.addObject("Part::Feature", "M4_Rear_CoreSupport");   m4_obj.Shape = m4_shp
    m5_obj = doc.addObject("Part::Feature", "M5_Ch3_DropTab");        m5_obj.Shape = m5_shp
    m6_obj = doc.addObject("Part::Feature", "M6_Bellcrank_90deg");    m6_obj.Shape = m6_shp
    all_objs = [m1_obj, m2_obj, m3_obj, m4_obj, m5_obj, m6_obj]
    doc.recompute()

    print("\n=== REV S5 SINGLE-SHEET NEST (1/8\" x 12\" x 16\" 6061-T6 — ALL 6 PARTS M1–M6!) ===")
    for o in all_objs:
        bb = o.Shape.BoundBox
        print(f"  {o.Name:25s} | X=[{bb.XMin:6.2f}, {bb.XMax:6.2f}] Y=[{bb.YMin:6.2f}, {bb.YMax:6.2f}] Z=[{bb.ZMin:5.2f}, {bb.ZMax:5.2f}]")

    dx_m1, dy_m1 = m1_obj.Shape.BoundBox.XMin - (-1.60), m1_obj.Shape.BoundBox.YMin - (-2.50)
    dx_m2, dy_m2 = m2_obj.Shape.BoundBox.XMin - (-1.60), m2_obj.Shape.BoundBox.YMin - 5.50
    dx_m6 = m6_obj.Shape.BoundBox.XMin - (-7.50)
    dy_m6 = m6_obj.Shape.BoundBox.YMin - (-28.20)

    # ------------------------------------------------------------------
    # 01: T1 1/8" 3-Fl Al EM — 11x #9 Helices, 2x M3 Baffle Slots, 5x Precision 3.35 mm
    #     Interlocking Mortise Slots (M1 4x + M6 1x), & Ramped M3/M4/M5 Profiles (R1.59 Tenon Roots!)
    # ------------------------------------------------------------------
    c01 = [base_cam._cmd("( 01 Sheet S1: T1 1/8\" Al EM — 11x #9 Helices, 2x M3 Slots, 5x Mortises & M3/M4/M5 Prof )")]
    an3_holes = []
    for o, exp in ((m1_obj, 7), (m6_obj, 1), (m5_obj, 3)):
        hs = base_cam._find_cyl_holes_xy(o.Shape, 2.35, 2.65)
        assert len(hs) == exp, f"Expected {exp} #9 holes on {o.Name}, got {len(hs)}"
        an3_holes.extend(hs)
    for cx, cy, r in an3_holes:
        base_cam._helical_bore_hole(c01, cx, cy, hole_dia=2.0 * r, tool_dia=3.175,
                                    z_start=0.0, z_final=-3.40, pitch=0.50, rough_stock=0.12, f_xy=360.0, f_fin=280.0)

    # 2x M3 baffle adjustment slots (5.16 x 9.0 mm)
    m3_arcs = []
    for f in m3_obj.Shape.Faces:
        surf = getattr(f, "Surface", None)
        if isinstance(surf, Part.Cylinder) and abs(surf.Axis.z) > 0.99 and 2.50 <= surf.Radius <= 2.66:
            cx, cy = surf.Center.x, surf.Center.y
            if not any(math.hypot(cx - ax, cy - ay) < 0.25 for ax, ay in m3_arcs):
                m3_arcs.append((cx, cy))
    m3_arcs.sort()
    assert len(m3_arcs) == 4
    for xl, xr, sy in ((m3_arcs[0][0], m3_arcs[1][0], 0.5 * (m3_arcs[0][1] + m3_arcs[1][1])),
                       (m3_arcs[2][0], m3_arcs[3][0], 0.5 * (m3_arcs[2][1] + m3_arcs[3][1]))):
        base_cam._slot_ramp_rough_finish(c01, xl, xr, sy, slot_w=5.16, tool_dia=3.175,
                                         z_start=0.0, z_final=-3.40, stepdown=0.50, rough_stock=0.10, f_xy=360.0, f_fin=260.0)

    # 4x M1 Horizontal Mortise Slots (16.6 x 3.35 mm -> straight 13.25 mm for 13.00 mm tenons!)
    for (tx0, tx1) in ((43.00, 56.00), (114.00, 127.00)):
        for zc in (3.3375, 87.9875):
            c01.append(base_cam._cmd(f"( M1 Interlocking Mortise Slot X={tx0:.0f}..{tx1:.0f} Z={zc:.2f} W=3.35 )"))
            base_cam._slot_ramp_rough_finish(c01, (tx0 - 0.125) + dx_m1, (tx1 + 0.125) + dx_m1, zc + dy_m1,
                                             slot_w=3.35, tool_dia=3.175, z_start=0.0, z_final=-3.40,
                                             stepdown=0.50, rough_stock=0.05, f_xy=340.0, f_fin=260.0)

    # 1x M6 Vertical Mortise Slot (14.6 x 3.35 mm for M5 tenon!)
    piv_m6 = base_cam._find_cyl_holes_xy(m6_obj.Shape, 4.5, 5.1)
    assert len(piv_m6) == 1
    m6_px, m6_py = piv_m6[0][0], piv_m6[0][1]
    c01.append(base_cam._cmd("( M6 Interlocking Mortise Slot for M5 Tenon W=3.35 )"))
    _stadium_y_ramp_rough_finish(c01, m6_px + 23.5625, m6_py - 12.625, m6_py - 1.375,
                                 slot_w=3.35, tool_dia=3.175, z_start=0.0, z_final=-3.40,
                                 stepdown=0.50, rough_stock=0.05, f_xy=340.0, f_fin=260.0)

    # Ramped Rough + Finish Outer Profiles on M3, M4 & M5 w/ T1 1/8" EM so tenon root fillets are crisp R1.59!
    j1 = PathJob.Create("Job01_T1_M3M4M5_Profiles", [m3_obj, m4_obj, m5_obj], None)
    base_cam._make_tool_controller(doc, j1, "T1_125_3FL_Al_EM", 1, 3.175, 3, 7500, 380, 120)
    for stage, off, sd, f_r in (("Rough", 0.15, 0.70, 260.0), ("Finish", 0.00, 1.15, 300.0)):
        pr = PathProfile.Create(f"Prof01_{stage}", parentJob=j1)
        base_cam._clear_op_expressions(pr)
        pr.StartDepth = 0.0; pr.FinalDepth = -3.40; pr.StepDown = sd; pr.OffsetExtra = off
        pr.ClearanceHeight = 15.0; pr.SafeHeight = 5.0; pr.Side = "Outside"; pr.Direction = "CW"
        pr.processPerimeter = True; pr.processHoles = False; pr.processCircles = False
        doc.recompute()
        tg = PathTags.Create(pr, name=f"Tabs01_{stage}")
        tg.Height = 1.40; tg.Width = 5.50
        doc.recompute()
        c01.append(base_cam._cmd(f"( M3/M4/M5 Outer Profiles {stage} w/ 5.5x1.4 mm Tabs — Crisp R1.59 Tenon Roots! )"))
        c01.extend(base_cam._convert_plunges_to_ramps(tg.Path.Commands, f_ramp_mm_min=f_r, is_finish_pass=(stage == "Finish")))

    nc01 = os.path.join(GCODE_DIR, "01_Sheet_T1_125EM_Holes_Mortises_M3M4M5.nc")
    mr1_post.write_mr1_gcode(c01, nc01, title="01_Sheet_T1_125EM_Holes_Mortises_M3M4M5", tool_desc="T1: 1/8\" 3-Fl Carbide Al EM",
                             rpm=7500, feed_xy=360, feed_z=120, stock_note="S1: 1/8\"x12\"x16\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # ------------------------------------------------------------------
    # 02: T2 1/4" 3-Fl Al EM — 8x Vertical Air Slots, 3x Skel Ch3 Pockets, 4x X PTFE Guides,
    #     M2 Scotch-Yoke Slot, M6 Ø9.625 Pivot Bore & Ramped M1/M2/M6 Outer Profiles w/ Tabs!
    # ------------------------------------------------------------------
    c02 = [base_cam._cmd("( 02 Sheet S1: T2 1/4\" Al EM — Ramped Slots, Skel Ch3, X-Guides & M1/M2/M6 Prof )")]
    for lbl, dx_p, dy_p in (("M1", dx_m1, dy_m1), ("M2", dx_m2, dy_m2)):
        for sx0, sx1 in ((18.5, 37.0), (54.5, 73.0), (90.5, 109.0), (126.5, 145.0)):
            c02.append(base_cam._cmd(f"( {lbl} Vertical Air Slot 18.5 x 60.0 mm )"))
            _pocket_rounded_rect_ramp(c02, sx0 + dx_p, 22.50 + dy_p, sx1 + dx_p, 82.50 + dy_p,
                                      r_corner=4.5, tool_dia=6.35, z_start=0.0, z_final=-3.40, stepdown=0.85)
    for pi, (px0, pz0, px1, pz1, pr) in enumerate((
        (162.0, 10.0, 205.5, 55.5, 4.5),
        (159.0, 60.5, 171.5, 84.0, 4.5),
        (193.0, 60.5, 211.0, 84.0, 4.5),
    ), start=1):
        c02.append(base_cam._cmd(f"( M1 Skeletonized Ch3 Airflow Pocket #{pi} )"))
        _pocket_rounded_rect_ramp(c02, px0 + dx_m1, pz0 + dy_m1, px1 + dx_m1, pz1 + dy_m1,
                                  r_corner=pr, tool_dia=6.35, z_start=0.0, z_final=-3.40, stepdown=0.55)

    for idx_z, gz in enumerate((14.50, 95.50)):
        sw_sl = 9.72 if idx_z == 0 else 10.50
        for gx in (26.50, 152.00):
            c02.append(base_cam._cmd(f"( M2 Horizontal X PTFE Guide Slot Z={gz:.1f} W={sw_sl:.2f} )"))
            base_cam._slot_ramp_rough_finish(c02, (gx - 16.0) + dx_m2, gx + dx_m2, gz + dy_m2,
                                             slot_w=sw_sl, tool_dia=6.35, z_start=0.0, z_final=-3.40,
                                             stepdown=0.75, rough_stock=0.15, f_xy=460.0, f_fin=340.0)

    c02.append(base_cam._cmd("( M2 Vertical Scotch-Yoke PTFE Roller Slot )"))
    _stadium_y_ramp_rough_finish(c02, 174.20 + dx_m2, 43.80 + dy_m2, 46.30 + dy_m2,
                                 slot_w=9.72, tool_dia=6.35, z_start=0.0, z_final=-3.40, stepdown=0.45)

    base_cam._helical_bore_hole(c02, m6_px, m6_py, hole_dia=2.0 * piv_m6[0][2], tool_dia=6.35,
                                z_start=0.0, z_final=-3.40, pitch=0.55, rough_stock=0.18, f_xy=480.0, f_fin=360.0)

    j2 = PathJob.Create("Job02_T2_M1M2M6_Profiles", [m1_obj, m2_obj, m6_obj], None)
    base_cam._make_tool_controller(doc, j2, "T2_250_3FL_Al_EM", 2, 6.35, 3, 6000, 520, 180)
    for stage, off, sd, f_r in (("Rough", 0.20, 0.85, 340.0), ("Finish", 0.00, 3.60, 420.0)):
        pr = PathProfile.Create(f"Prof02_{stage}", parentJob=j2)
        base_cam._clear_op_expressions(pr)
        pr.StartDepth = 0.0; pr.FinalDepth = -3.40; pr.StepDown = sd; pr.OffsetExtra = off
        pr.ClearanceHeight = 15.0; pr.SafeHeight = 5.0; pr.Side = "Outside"; pr.Direction = "CW"
        pr.processPerimeter = True; pr.processHoles = False; pr.processCircles = False
        doc.recompute()
        tg = PathTags.Create(pr, name=f"Tabs02_{stage}")
        tg.Height = 1.40; tg.Width = 6.00
        doc.recompute()
        c02.append(base_cam._cmd(f"( M1/M2/M6 Outer Profiles {stage} w/ 6x1.4 mm Tabs )"))
        c02.extend(base_cam._convert_plunges_to_ramps(tg.Path.Commands, f_ramp_mm_min=f_r, is_finish_pass=(stage == "Finish")))

    nc02 = os.path.join(GCODE_DIR, "02_Sheet_T2_250EM_Slots_SkelCh3_M1M2M6.nc")
    mr1_post.write_mr1_gcode(c02, nc02, title="02_Sheet_T2_250EM_Slots_SkelCh3_M1M2M6", tool_desc="T2: 1/4\" 3-Fl Carbide Al EM",
                             rpm=6000, feed_xy=520, feed_z=180, stock_note="S1: 1/8\"x12\"x16\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    # ------------------------------------------------------------------
    # 03: T0 1/4" 90° Chamfer Mill — Automated CNC 0.40x45° Top Edge Bevel on ALL 6 Parts (M1–M6)!
    # ------------------------------------------------------------------
    j3 = PathJob.Create("Job03_T0_Chamfer_All6", all_objs, None)
    base_cam._make_tool_controller(doc, j3, "T0_250_90deg_Chamfer", 10, 6.35, 2, 6500, 500, 180, is_chamfer=True)
    pr_c = PathProfile.Create("Op03_TopBevel_040x45", parentJob=j3)
    base_cam._clear_op_expressions(pr_c)
    pr_c.StartDepth = 0.0; pr_c.FinalDepth = -1.40; pr_c.StepDown = 2.00; pr_c.OffsetExtra = -2.175
    pr_c.ClearanceHeight = 15.0; pr_c.SafeHeight = 5.0; pr_c.Side = "Outside"; pr_c.Direction = "CW"
    pr_c.processPerimeter = True; pr_c.processHoles = False; pr_c.processCircles = False
    doc.recompute()
    c03 = [base_cam._cmd("( 03 Sheet S1: T0 90-deg Chamfer — 0.40 mm x 45° Top Edge Bevel on ALL 6 Parts! )")]
    c03.extend(pr_c.Path.Commands)
    nc03 = os.path.join(GCODE_DIR, "03_Sheet_T0_Chamfer_45deg.nc")
    mr1_post.write_mr1_gcode(c03, nc03, title="03_Sheet_T0_Chamfer_45deg (All 6 Parts 0.40x45°)", tool_desc="T0: 1/4\" 90° Carbide Chamfer Mill",
                             rpm=6500, feed_xy=500, feed_z=180, stock_note="S1: 1/8\"x12\"x16\" 6061-T6 (G54 = Front-Left-Top, Z=0)")

    doc.saveAs(os.path.join(CAM_DIR, "MR1_Sliding_SingleSheet_125_CAM.FCStd"))

    all_ncs = [nc01, nc02, nc03]
    _audit_gcode(all_ncs)
    _render_single_sheet_nest(all_objs, all_ncs, os.path.join(CAM_DIR, "mr1_sliding_plate_nests.png"), sw=sw, sh=sh)


if __name__ == "__main__":
    build_sliding_mr1_cam()
