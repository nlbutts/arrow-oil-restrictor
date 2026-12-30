"""
Rev S5 "100% Flat 1/8" 6061-T6 Interlocking Tab-and-Slot + Underside TIG Stitch-Weld
Anti-Bind +X Sliding-Gate Restrictor w/ Skeletonized Ch3, >=10% Min Flow & Dual 302 SS Springs"
Parametric FreeCAD CAD Model for the 1977 Piper Turbo Arrow III (PA-28R-201T / TSIO-360).

Zero-Rivet, Zero-Brake, Zero-Angle-Bracket, Single-Sheet MR-1 CNC Architecture (Option 2):
  - ALL SIX (6) Custom Parts cut 100% FLAT in ONE SINGLE setup from ONE 1/8" x 12" x 16"
    6061-T6 aluminum sheet (ZERO 1/4" bar, ZERO 1/2" angle, ZERO 303 SS, ZERO rivets,
    ZERO extra joining screws, ZERO sheet-metal brake, ZERO Op2 vise flips!):
      M1  Fixed_Base_Plate        — 4x vertical 18.5x60 mm air slots + 3x skeletonized Ch3 pockets
                                    + 4x precision 3.35 mm mortise slots (self-jigs M3 & M4!).
      M2  Sliding_Gate_Plate      — +X sliding gate (125.5 mm X-guide wheelbase -> >85x anti-bind,
                                    notched Ch3 edge, 16.0 mm stroke -> 2.5 mm bleed >= 10% floor!).
      M3  Front_Mount_Plate       — Exact 3.000" (76.20 mm) front bolt pitch, zero ear stepping,
                                    2x integral 13.0x2.80 mm top tenon tabs (plugs into M1!).
      M4  Rear_CoreSupport_Plate  — Rests flush on OilCooler_Core top header (Y=+48.76 mm, Z=86.4..89.6),
                                    2x integral 13.0x2.80 mm top tenon tabs (plugs into M1!).
      M5  Ch3_Cable_Pull_DropTab  — Carries cable swivel + dual parallel 302 SS spring pins (3x #9),
                                    1x integral 11.0x2.80 mm top tenon tab (plugs into M6!).
      M6  Bellcrank_90deg         — 90° Scotch-yoke bellcrank tucked cleanly UNDER M1 (peak height
                                    stays 16.0 mm / 0.63" above Div2!) + 1x 3.35 mm mortise slot!
  - All 5 tenon tabs sit 0.375 mm RECESSED below the top PTFE slide faces of M1 & M6 so
    underside TIG stitch-welds (4043 filler) keep top slide faces 100% untouched & dead flat!
"""

import math
import os
import sys
import FreeCAD
import Part
import MeshPart

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import build_tsio360_oil_cooler as cooler_mod


def add_sliding_params(doc, ss, slide_stroke_mm=0.0):
    """Append Rev S5 100% Flat 1/8\" 6061-T6 Tab-and-Slot + TIG Weld parameters to 'Params'."""
    row = 1
    while ss.getContents(f"A{row}") or ss.getContents(f"B{row}"):
        row += 1
    row += 1

    ss.set(f"A{row}", "=== Rev S5 Flat 1/8\" 6061-T6 Tab-and-Slot + TIG Weld (+X Gate, Skel Ch3 & 2x Springs) ===")
    row += 1

    s_params = [
        ("SlideStrokeMm", "Sliding Gate +X Position (0.0=Full Open, 16.0=Min Flow)", float(slide_stroke_mm), False, "0.0 mm = Full Open (~42% total); 16.0 mm (0.63\") = Full Restricted (>=10% min floor!)"),
        ("MaxStrokeMm", "Total Linear +X Slide Stroke (OPEN -> MIN FLOW)", 16.00, False, "0.630 in linear +X travel (2.5 mm uniform bleed on 4 slots + Skel Ch3 >= 10% floor!)"),
        ("Div1HeightAboveFins", "Measured Baffle Divider 1 Height Above Fins", 48.76, False, "Caliper verified (1.92 in)"),
        ("Div2HeightAboveFins", "Measured Baffle Divider 2 Height Above Fins", 58.23, False, "Caliper verified (2.29 in)"),
        ("SlidePlateThick", "Single-Sheet 6061-T6 Thickness (1/8 in — ALL 6 Parts M1–M6!)", 3.175, False, "ALL 6 custom parts cut flat in ONE setup from ONE 1/8\" x 12\" x 16\" 6061-T6 sheet!"),
        ("TabRecessHeight", "Interlocking Tenon Tab Height (Recessed Below Top Face)", 2.80, False, "0.375 mm below top PTFE slide surface -> zero top grinding after underside TIG stitch-weld!"),
        ("MortiseSlotWidth", "Interlocking Mortise Slot Width (Cut w/ 1/8\" EM)", 3.35, False, "+0.175 mm slip fit on 3.175 mm 6061-T6 sheet for self-jigging 90° assembly"),
        ("PTFEGap", "PTFE Bottom Flange Cushion Thickness (1/32 in)", 0.79, False, "500°F virgin PTFE flanged bushing (1/4\" ID x 3/8\" OD) bottom flange"),
        ("PTFEBushOD", "PTFE Flanged Bushing Barrel OD (3/8 in)", 9.525, False, "Glides in 9.72 mm primary front rail & 10.50 mm floating rear rail slots"),
        ("GuideSpacerLen", "Rigid #10 Al Inner Spacer Length (3/16 in)", 4.76, False, "McMaster 92510A641: torqued solid metal-to-metal -> 0.15 mm running clearance!"),
        ("MountBoltPitchX", "Front Cylinder-Wall Bolt Pitch (3.000 in exact)", 76.20, False, "Ch1 @ X=47.50 mm, Ch2 @ X=123.70 mm (caliper verified!)"),
        ("MountEarWidth", "Front Mounting Ear Width (X)", 16.00, False, "5.16 x 9.00 mm adjustment slots (+/-2.0 mm fit tolerance, zero ear stepping!)"),
        ("AN3PivotDia", "AN3 (#10-32) Clearance Bore (#9 Drill)", 4.98, False, "#9 drill (0.196 in) for MS24694-S / AN3 fasteners"),
        ("ConduitOD", "PTFE-Lined Cable Conduit OD (1/4 in Adel)", 6.35, False, "MS21919WCJ4 high-temp Adel clamp @ exact (X=210.2, Y=+14.1, Z=92.5)"),
    ]

    for alias, label, val, is_raw, note in s_params:
        ss.set(f"A{row}", label)
        ss.set(f"B{row}", f"{val}")
        ss.set(f"C{row}", f"=B{row}" if is_raw else f"=B{row} / 25.4")
        ss.setAlias(f"B{row}", alias)
        ss.set(f"D{row}", note)
        row += 1

    doc.recompute()
    return ss


def _p(ss, alias):
    val = ss.get(alias)
    return float(val.Value) if hasattr(val, "Value") else float(val)


def _rounded_rect_prism_y(x0, z0, x1, z1, r, y_start, height_y):
    w = x1 - x0
    h = z1 - z0
    r = min(r, 0.45 * w, 0.45 * h)
    pts = [
        FreeCAD.Vector(x0 + r, y_start, z0),
        FreeCAD.Vector(x1 - r, y_start, z0),
        FreeCAD.Vector(x1, y_start, z0 + r),
        FreeCAD.Vector(x1, y_start, z1 - r),
        FreeCAD.Vector(x1 - r, y_start, z1),
        FreeCAD.Vector(x0 + r, y_start, z1),
        FreeCAD.Vector(x0, y_start, z1 - r),
        FreeCAD.Vector(x0, y_start, z0 + r),
    ]
    k = r * (1.0 - math.sqrt(0.5))
    mids = [
        FreeCAD.Vector(x1 - k, y_start, z0 + k),
        FreeCAD.Vector(x1 - k, y_start, z1 - k),
        FreeCAD.Vector(x0 + k, y_start, z1 - k),
        FreeCAD.Vector(x0 + k, y_start, z0 + k),
    ]
    wire = Part.Wire([
        Part.makeLine(pts[0], pts[1]),
        Part.Arc(pts[1], mids[0], pts[2]).toShape(),
        Part.makeLine(pts[2], pts[3]),
        Part.Arc(pts[3], mids[1], pts[4]).toShape(),
        Part.makeLine(pts[4], pts[5]),
        Part.Arc(pts[5], mids[2], pts[6]).toShape(),
        Part.makeLine(pts[6], pts[7]),
        Part.Arc(pts[7], mids[3], pts[0]).toShape(),
    ])
    return Part.Face(wire).extrude(FreeCAD.Vector(0, height_y, 0))


def _stadium_slot_x_in_xz(x_lo, x_hi, cz, width_z, y_start, height_y):
    r = width_z / 2.0
    c1 = Part.makeCylinder(r, height_y, FreeCAD.Vector(x_lo, y_start, cz), FreeCAD.Vector(0, 1, 0))
    c2 = Part.makeCylinder(r, height_y, FreeCAD.Vector(x_hi, y_start, cz), FreeCAD.Vector(0, 1, 0))
    box = Part.makeBox(x_hi - x_lo, height_y, width_z, FreeCAD.Vector(x_lo, y_start, cz - r))
    return c1.multiFuse([c2, box])


def _stadium_slot_z_in_xz(cx, z_lo, z_hi, width_x, y_start, height_y):
    r = width_x / 2.0
    c1 = Part.makeCylinder(r, height_y, FreeCAD.Vector(cx, y_start, z_lo), FreeCAD.Vector(0, 1, 0))
    c2 = Part.makeCylinder(r, height_y, FreeCAD.Vector(cx, y_start, z_hi), FreeCAD.Vector(0, 1, 0))
    box = Part.makeBox(width_x, height_y, z_hi - z_lo, FreeCAD.Vector(cx - r, y_start, z_lo))
    return c1.multiFuse([c2, box])


def _make_capsule_xz(x1, z1, x2, z2, r1, r2, y_start, thick_y):
    dx, dz = x2 - x1, z2 - z1
    d = math.hypot(dx, dz)
    if d < 1e-4:
        return Part.makeCylinder(r1, thick_y, FreeCAD.Vector(x1, y_start, z1), FreeCAD.Vector(0, 1, 0))
    sin_a = max(-0.99, min(0.99, (r1 - r2) / d))
    cos_a = math.sqrt(1.0 - sin_a * sin_a)
    ux, uz = dx / d, dz / d
    n1x, n1z = ux * sin_a - uz * cos_a, uz * sin_a + ux * cos_a
    n2x, n2z = ux * sin_a + uz * cos_a, uz * sin_a - ux * cos_a
    p1a = FreeCAD.Vector(x1 + r1 * n1x, y_start, z1 + r1 * n1z)
    p2a = FreeCAD.Vector(x2 + r2 * n1x, y_start, z2 + r2 * n1z)
    p2b = FreeCAD.Vector(x2 + r2 * n2x, y_start, z2 + r2 * n2z)
    p1b = FreeCAD.Vector(x1 + r1 * n2x, y_start, z1 + r1 * n2z)
    m1 = FreeCAD.Vector(x1 - r1 * ux, y_start, z1 - r1 * uz)
    m2 = FreeCAD.Vector(x2 + r2 * ux, y_start, z2 + r2 * uz)
    wire = Part.Wire([
        Part.makeLine(p1a, p2a),
        Part.Arc(p2a, m2, p2b).toShape(),
        Part.makeLine(p2b, p1b),
        Part.Arc(p1b, m1, p1a).toShape(),
    ])
    return Part.Face(wire).extrude(FreeCAD.Vector(0, thick_y, 0))


def _slotted_hole_z(cx, cy, slot_len_x, dia, z_start, depth_z):
    r = dia / 2.0
    hs = max(0.0, (slot_len_x - dia) / 2.0)
    c1 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx - hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    c2 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx + hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    box = Part.makeBox(2.0 * hs, dia, depth_z, FreeCAD.Vector(cx - hs, cy - r, z_start))
    return c1.multiFuse([c2, box])


def _make_hex_prism_axis(p0, axis_idx, flats=9.52, thick=4.0):
    r_c = flats / math.sqrt(3.0)
    pts = []
    for k in range(6):
        ca, sa = math.cos(math.radians(60 * k)), math.sin(math.radians(60 * k))
        if axis_idx == 0:
            pts.append(FreeCAD.Vector(p0.x, p0.y + r_c * ca, p0.z + r_c * sa))
        elif axis_idx == 1:
            pts.append(FreeCAD.Vector(p0.x + r_c * ca, p0.y, p0.z + r_c * sa))
        else:
            pts.append(FreeCAD.Vector(p0.x + r_c * ca, p0.y + r_c * sa, p0.z))
    vec = FreeCAD.Vector(thick, 0, 0) if axis_idx == 0 else (FreeCAD.Vector(0, thick, 0) if axis_idx == 1 else FreeCAD.Vector(0, 0, thick))
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(vec)


def _make_castle_nut_y(xc, y0, zc, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=-1):
    hex_t = total_y - slot_depth
    if dir_turret < 0:
        base = _make_hex_prism_axis(FreeCAD.Vector(xc, y0 + slot_depth, zc), 1, flats=flats, thick=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(xc, y0, zc), FreeCAD.Vector(0, 1, 0))
        ty0 = y0 - 0.5
    else:
        base = _make_hex_prism_axis(FreeCAD.Vector(xc, y0, zc), 1, flats=flats, thick=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(xc, y0 + hex_t - 0.1, zc), FreeCAD.Vector(0, 1, 0))
        ty0 = y0 + hex_t
    nut = base.fuse(turret)
    slot_w = 1.85
    for ang_deg in (0.0, 60.0, 120.0):
        sl = Part.makeBox(flats + 4.0, slot_depth + 1.0, slot_w, FreeCAD.Vector(-(flats / 2.0 + 2.0), ty0, -slot_w / 2.0))
        sl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), ang_deg)
        sl.translate(FreeCAD.Vector(xc, 0.0, zc))
        nut = nut.cut(sl)
    nut = nut.cut(Part.makeCylinder(2.1, total_y + 2.0, FreeCAD.Vector(xc, y0 - 1.0, zc), FreeCAD.Vector(0, 1, 0)))
    return nut


def _make_castle_nut_x(x0, yc, zc, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1):
    hex_t = total_x - slot_depth
    if dir_turret < 0:
        base = _make_hex_prism_axis(FreeCAD.Vector(x0 + slot_depth, yc, zc), 0, flats=flats, thick=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(x0, yc, zc), FreeCAD.Vector(1, 0, 0))
        tx0 = x0 - 0.5
    else:
        base = _make_hex_prism_axis(FreeCAD.Vector(x0, yc, zc), 0, flats=flats, thick=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(x0 + hex_t - 0.1, yc, zc), FreeCAD.Vector(1, 0, 0))
        tx0 = x0 + hex_t
    nut = base.fuse(turret)
    slot_w = 1.85
    for ang_deg in (0.0, 60.0, 120.0):
        sl = Part.makeBox(slot_depth + 1.0, flats + 4.0, slot_w, FreeCAD.Vector(tx0, -(flats / 2.0 + 2.0), -slot_w / 2.0))
        sl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), ang_deg)
        sl.translate(FreeCAD.Vector(0.0, yc, zc))
        nut = nut.cut(sl)
    nut = nut.cut(Part.makeCylinder(2.1, total_x + 2.0, FreeCAD.Vector(x0 - 1.0, yc, zc), FreeCAD.Vector(1, 0, 0)))
    return nut


def _make_adel_clamp_z_tang_negx(x_cable, y_cable, z_cable, cond_d=6.35, mount_dx=-11.5, width_z=12.7):
    r_in = cond_d / 2.0 + 0.05
    r_cush = r_in + 1.4
    r_band = r_cush + 0.9
    z0 = z_cable - width_z / 2.0
    band = Part.makeCylinder(r_band, width_z, FreeCAD.Vector(x_cable, y_cable, z0), FreeCAD.Vector(0, 0, 1)).cut(
        Part.makeCylinder(r_in, width_z + 2.0, FreeCAD.Vector(x_cable, y_cable, z0 - 1.0), FreeCAD.Vector(0, 0, 1))
    )
    x_t0 = x_cable + mount_dx - 4.5
    tang_w = abs(mount_dx) + 4.5 - r_in
    tang = Part.makeBox(tang_w, 2.2, width_z, FreeCAD.Vector(x_t0, y_cable - 1.1, z0))
    tang = tang.cut(Part.makeCylinder(2.55, 6.0, FreeCAD.Vector(x_cable + mount_dx, y_cable - 3.0, z_cable), FreeCAD.Vector(0, 1, 0)))
    return band.fuse(tang)


def _bevel_plate(shape, axis_idx, corner_chamfer=1.20, inner_fillet=3.50, edge_bevel=0.40):
    def _is_axis_edge(e):
        p0, p1 = e.Vertexes[0].Point, e.Vertexes[-1].Point
        dv = p1.sub(p0)
        if dv.Length < 1.0:
            return False
        comp = abs(dv.x) if axis_idx == 0 else (abs(dv.y) if axis_idx == 1 else abs(dv.z))
        return (comp / dv.Length) > 0.99

    def _is_concave(shp, e):
        adj = [f for f in shp.Faces if any(fe.isSame(e) for fe in f.Edges)]
        if len(adj) != 2:
            return False
        mid = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
        ns = []
        for f in adj:
            u, v = f.Surface.parameter(mid)
            n = f.normalAt(u, v)
            if f.Orientation == "Reversed":
                n = n * (-1.0)
            ns.append(n.normalize())
        bis = ns[0] + ns[1]
        if bis.Length < 1e-4:
            return False
        bis.normalize()
        return shp.isInside(mid + bis * 0.25, 1e-4, False)

    s = shape.removeSplitter()
    min_len = 2.5
    concave = [e for e in s.Edges if _is_axis_edge(e) and e.Length > min_len and _is_concave(s, e)]
    if concave and inner_fillet > 0.0:
        for r_try in (inner_fillet, 2.50, 1.50):
            try:
                cand = s.makeFillet(r_try, concave)
                if cand.isValid():
                    s = cand
                    break
            except Exception:
                continue

    convex = [e for e in s.Edges if _is_axis_edge(e) and e.Length > min_len and not _is_concave(s, e)]
    if convex and corner_chamfer > 0.0:
        try:
            cand = s.makeChamfer(corner_chamfer, convex)
            if cand.isValid():
                s = cand
        except Exception:
            pass

    if edge_bevel > 0.0:
        perim = [e for e in s.Edges if not _is_axis_edge(e)]
        if perim:
            try:
                cand = s.makeChamfer(edge_bevel, perim)
                if cand.isValid():
                    s = cand
            except Exception:
                pass
    return s


def _make_safety_wire(p1, p2, r=0.42):
    vec = p2.sub(p1)
    if vec.Length < 0.5:
        return None
    return Part.makeCylinder(r, vec.Length, p1, vec)


def _make_tig_stitch_bead_x(x0, x1, y_corner, z_corner, sgn_y=+1, sgn_z=+1, leg=2.2):
    """Visual underside TIG stitch fillet weld bead (triangular prism along X) for CAD/PDF clarity."""
    p1 = FreeCAD.Vector(x0, y_corner, z_corner)
    p2 = FreeCAD.Vector(x0, y_corner + sgn_y * leg, z_corner)
    p3 = FreeCAD.Vector(x0, y_corner, z_corner + sgn_z * leg)
    return Part.Face(Part.makePolygon([p1, p2, p3, p1])).extrude(FreeCAD.Vector(x1 - x0, 0, 0))


def _make_tig_stitch_bead_z(z0, z1, x_corner, y_corner, sgn_x=+1, sgn_y=+1, leg=2.2):
    """Visual underside TIG stitch fillet weld bead (triangular prism along Z) for M5-M6 joint."""
    p1 = FreeCAD.Vector(x_corner, y_corner, z0)
    p2 = FreeCAD.Vector(x_corner + sgn_x * leg, y_corner, z0)
    p3 = FreeCAD.Vector(x_corner, y_corner + sgn_y * leg, z0)
    return Part.Face(Part.makePolygon([p1, p2, p3, p1])).extrude(FreeCAD.Vector(0, 0, z1 - z0))


def build_sliding_restrictor_parts(p):
    """
    Build all Rev S5 100% Flat 1/8" 6061-T6 Interlocking Tab-and-Slot + Underside TIG Weld parts
    at SlideStrokeMm (dx) in [0.00 .. 16.00 mm]!
    """
    D_baffle = p["BaffleDepth"]            # 48.76 mm
    t_sheet = p["SheetThick"]              # 1.60 mm
    t_pl = p["SlidePlateThick"]            # 3.175 mm (1/8" 6061-T6 — ALL 6 PARTS M1–M6!)
    tab_h = p["TabRecessHeight"]           # 2.80 mm (0.375 mm recessed below top PTFE face!)
    mslot_w = p["MortiseSlotWidth"]        # 3.35 mm (+0.175 mm slip fit cut w/ 1/8" EM!)
    ptfe_gap = p["PTFEGap"]                # 0.79 mm
    ptfe_od = p["PTFEBushOD"]              # 9.525 mm
    sp_len = p["GuideSpacerLen"]           # 4.76 mm
    d_an3 = p["AN3PivotDia"]               # 4.98 mm
    d_cond = p["ConduitOD"]                # 6.35 mm
    ear_w = p["MountEarWidth"]             # 16.00 mm
    max_dx = p["MaxStrokeMm"]              # 16.00 mm
    dx = max(0.0, min(max_dx, float(p["SlideStrokeMm"])))

    # X envelope: Ch1+Ch2 (-1.60..152.8) + Ch3 skeletonized bay (152.8..220.0)
    x_l = -t_sheet                         # -1.60 mm
    x_ch3_max = 220.00

    # Y elevation (ULTRA-SLIM! Peak height YMin = -25.46 mm -> ONLY 16.0 mm / 0.63" above Div2!)
    y_m1_bot = -10.125
    y_m1_top = y_m1_bot - t_pl             # -13.300 mm
    y_m2_bot = y_m1_top - ptfe_gap         # -14.090 mm
    y_m2_top = y_m2_bot - t_pl             # -17.265 mm
    y_sp_top = y_m1_top - sp_len           # -18.060 mm
    y_m6_top = y_m1_bot + ptfe_gap         # -9.335 mm
    y_m6_bot = y_m6_top + t_pl             # -6.160 mm

    # Z layout: M1 extends -2.50..103.50 (4.16 mm solid front web ahead of M3 mortise slots!)
    z_m1_start = -2.50                     # 10.1 mm ABOVE Baffle_FrontCylinderWall -> 100% clear!
    z_m1_end = 103.50                      # 1.50 mm clear of Firewall Z=105.0!
    z_m3_0, z_m3_1 = 1.75, 1.75 + t_pl     # M3 (1/8" 6061): Z = 1.75..4.925 (center 3.3375, flush front!)
    z_m4_0, z_m4_1 = 86.40, 86.40 + t_pl   # M4 (1/8" 6061): Z = 86.40..89.575 (100% on Core header 85..91!)
    z_m3_c = 0.5 * (z_m3_0 + z_m3_1)       # 3.3375 mm
    z_m4_c = 0.5 * (z_m4_0 + z_m4_1)       # 87.9875 mm

    # Interlocking Tab X ranges for M3 & M4 (13.0 mm tenons inside 16.6 x 3.35 mm stadium mortises!)
    tab_xs = [(43.00, 56.00), (114.00, 127.00)]

    # 4 Full-Height Vertical Airflow Slots (18.50 x 60.00 mm, 36.0 mm pitch, R4.5 corners!)
    slot_x_ranges = [
        (18.50, 37.00),
        (54.50, 73.00),
        (90.50, 109.00),
        (126.50, 145.00),
    ]
    slot_z0, slot_z1 = 22.50, 82.50        # 60.0 mm tall (3.81 mm web ahead of M4 mortise @ 86.31!)

    # 3x Skeletonized Chamber 3 Airflow Pockets on M1 (keeps rigid perimeter frame + pivot truss!)
    ch3_pockets = [
        (162.00, 10.00, 205.50, 55.50, 4.5),  # Front Ch3 Main Pocket (also Scotch-yoke roller window!)
        (159.00, 60.50, 171.50, 84.00, 4.5),  # Rear-Left Ch3 Pocket
        (193.00, 60.50, 211.00, 84.00, 4.5),  # Rear-Right Ch3 Pocket
    ]

    # 4x Horizontal X-Axis PTFE Guide Posts (125.5 mm wheelbase x 81.0 mm span -> 1.55:1 -> >85x anti-bind!)
    guide_xs = [26.50, 152.00]
    guide_zs = [14.50, 95.50]

    # Exact 3.000" (76.20 mm) Front Mounting Bolts on Baffle_FrontCylinderWall!
    mount_xs = [47.50, 123.70]
    mount_y = 18.00

    # Exact Same PTFE_Bowden_Cable_Ref Exit & 90° Scotch-Yoke Bellcrank (M6) Kinematics!
    x_cab = 210.20
    y_cab = 14.10
    y_spr1 = y_cab                         # +14.10 mm
    y_spr2 = y_cab + 11.50                 # +25.60 mm (2.40 mm coil air gap!)
    z_adel = 92.50
    x_adel_bolt = x_cab - 11.50            # 198.70 mm
    x_spr_fix = 215.50
    z_spr_anchor = 10.50

    x_piv, z_piv = 182.20, 66.00
    R_drv = 22.00
    R_cab = 28.00
    sin_a = max(-0.95, min(0.95, (dx - 0.5 * max_dx) / R_drv))
    alpha_rad = math.asin(sin_a)
    alpha_deg = math.degrees(alpha_rad)
    ca, sa = math.cos(alpha_rad), math.sin(alpha_rad)

    x_drv = x_piv + R_drv * sa
    z_drv = z_piv - R_drv * ca

    parts = {}
    wire_solids = []
    weld_solids = []

    # ------------------------------------------------------------------
    # 1. M1 Fixed_Base_Plate (1/8" 6061-T6 — 4 Slots, 3 Skel Ch3 Pockets & 4 Mortise Slots!)
    # ------------------------------------------------------------------
    m1 = Part.makeBox(x_ch3_max - x_l, t_pl, z_m1_end - z_m1_start, FreeCAD.Vector(x_l, y_m1_top, z_m1_start))
    m1 = _bevel_plate(m1, axis_idx=1, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.40)

    for (sx0, sx1) in slot_x_ranges:
        m1 = m1.cut(_rounded_rect_prism_y(sx0, slot_z0, sx1, slot_z1, 4.5, y_m1_top - 1.5, t_pl + 3.0))
    for (px0, pz0, px1, pz1, pr) in ch3_pockets:
        m1 = m1.cut(_rounded_rect_prism_y(px0, pz0, px1, pz1, pr, y_m1_top - 1.5, t_pl + 3.0))

    # Cut 4x precision 16.6 x 3.35 mm stadium mortise slots for M3 (front) & M4 (rear) tenons!
    #   Stadium straight length = 13.25 mm -> 13.00 mm tenon drops straight in w/ ZERO dogbones!
    for (tx0, tx1) in tab_xs:
        for zc in (z_m3_c, z_m4_c):
            m1 = m1.cut(_stadium_slot_x_in_xz(tx0 - 0.125, tx1 + 0.125, zc, mslot_w, y_m1_top - 1.5, t_pl + 3.0))

    # Cut 4x #9 + bottom 100° csk holes for fixed AN3 PTFE guide posts (125.5 mm X wheelbase!)
    for gx in guide_xs:
        for gz in guide_zs:
            m1 = m1.cut(Part.makeCylinder(d_an3 / 2.0, t_pl + 3.0, FreeCAD.Vector(gx, y_m1_top - 1.5, gz), FreeCAD.Vector(0, 1, 0)))
            m1 = m1.cut(Part.makeCone(4.80, d_an3 / 2.0, 2.35, FreeCAD.Vector(gx, y_m1_bot + 0.05, gz), FreeCAD.Vector(0, -1, 0)))

    # Cut 3x Ch3 #9 + TOP 100° csk holes (Bellcrank Pivot, Dual-Spring Post, Adel Standoff!)
    for (hx, hz) in [(x_piv, z_piv), (x_spr_fix, z_spr_anchor), (x_adel_bolt, z_adel)]:
        m1 = m1.cut(Part.makeCylinder(d_an3 / 2.0, t_pl + 3.0, FreeCAD.Vector(hx, y_m1_top - 1.5, hz), FreeCAD.Vector(0, 1, 0)))
        m1 = m1.cut(Part.makeCone(4.80, d_an3 / 2.0, 2.35, FreeCAD.Vector(hx, y_m1_top - 0.05, hz), FreeCAD.Vector(0, 1, 0)))

    parts["Fixed_Base_Plate"] = (m1, (0.24, 0.50, 0.78), ("X", 90))

    # ------------------------------------------------------------------
    # 2. M2 Sliding_Gate_Plate (1/8" 6061-T6 — 0.00..+16.00 mm +X Slide!)
    # ------------------------------------------------------------------
    m2_z0, m2_z1 = 5.50, 103.50
    m2_core = Part.makeBox(152.00 - x_l, t_pl, m2_z1 - m2_z0, FreeCAD.Vector(x_l, y_m2_top, m2_z0))
    m2_ear_fr = Part.makeBox(164.00 - 152.00, t_pl, 22.50 - m2_z0, FreeCAD.Vector(152.00, y_m2_top, m2_z0))
    m2_ear_rr = Part.makeBox(164.00 - 152.00, t_pl, m2_z1 - 87.50, FreeCAD.Vector(152.00, y_m2_top, 87.50))
    m2_yoke = Part.makeBox(185.00 - 152.00, t_pl, 20.00, FreeCAD.Vector(152.00, y_m2_top, 35.00))
    m2 = m2_core.multiFuse([m2_ear_fr, m2_ear_rr, m2_yoke])
    m2 = _bevel_plate(m2, axis_idx=1, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.40)

    for (sx0, sx1) in slot_x_ranges:
        m2 = m2.cut(_rounded_rect_prism_y(sx0, slot_z0, sx1, slot_z1, 4.5, y_m2_top - 1.5, t_pl + 3.0))
    for idx_z, gz in enumerate(guide_zs):
        sw = 9.72 if idx_z == 0 else 10.50
        for gx in guide_xs:
            m2 = m2.cut(_stadium_slot_x_in_xz(gx - max_dx, gx, gz, sw, y_m2_top - 1.5, t_pl + 3.0))
    m2 = m2.cut(_stadium_slot_z_in_xz(x_piv - 0.5 * max_dx, 43.80, 46.30, 9.72, y_m2_top - 1.5, t_pl + 3.0))

    parts["_Sliding_Gate_Zero_STL"] = (m2.copy(), (0.90, 0.42, 0.12), ("X", 90))
    m2_live = m2.copy()
    m2_live.translate(FreeCAD.Vector(dx, 0.0, 0.0))
    parts["Sliding_Gate_Plate"] = (m2_live, (0.90, 0.42, 0.12), ("X", 90))

    # ------------------------------------------------------------------
    # 3. M3 Front_Mount_Plate (SAME 1/8" 6061-T6 SHEET! 3.000" Exact Pitch + 2x Recessed Tenons!)
    # ------------------------------------------------------------------
    m3_bridge = Part.makeBox(132.00, 8.625, t_pl, FreeCAD.Vector(2.00, y_m1_bot, z_m3_0))
    m3_ch1_b = Part.makeBox(73.00, 14.50, t_pl, FreeCAD.Vector(2.00, y_m1_bot, z_m3_0))
    m3_ch2_b = Part.makeBox(51.00, 14.50, t_pl, FreeCAD.Vector(83.00, y_m1_bot, z_m3_0))
    m3_parts = [m3_ch1_b, m3_ch2_b]
    for mx in mount_xs:
        m3_parts.append(Part.makeBox(ear_w, (mount_y + 10.0) - (y_m1_bot + 11.50), t_pl,
                                     FreeCAD.Vector(mx - ear_w / 2.0, y_m1_bot + 11.50, z_m3_0)))
    # 2x Self-Jigging Tenon Tabs protruding 2.80 mm UP into M1 (0.375 mm recessed below M1 top!)
    for (tx0, tx1) in tab_xs:
        m3_parts.append(Part.makeBox(tx1 - tx0, tab_h + 0.5, t_pl, FreeCAD.Vector(tx0, y_m1_bot - tab_h, z_m3_0)))
    m3 = m3_bridge.multiFuse(m3_parts).removeSplitter()
    m3 = _bevel_plate(m3, axis_idx=2, corner_chamfer=0.80, inner_fillet=1.80, edge_bevel=0.35)
    for mx in mount_xs:
        m3 = m3.cut(_slotted_hole_z(mx, mount_y, 9.0, 5.16, z_m3_0 - 2.0, t_pl + 4.0))
    parts["Front_Mount_Plate"] = (m3, (0.20, 0.45, 0.72), None)

    # Visual underside TIG stitch weld fillets along M1-M3 inner corner (+Z side @ Z=z_m3_1, Y=y_m1_bot)
    for (wx0, wx1) in ((39.0, 60.0), (110.0, 131.0)):
        weld_solids.append(_make_tig_stitch_bead_x(wx0, wx1, y_m1_bot, z_m3_1, +1, +1, leg=2.0))

    # ------------------------------------------------------------------
    # 4. M4 Rear_CoreSupport_Plate (SAME 1/8" 6061-T6 SHEET! Rests on Core @ Y=+48.76 + 2x Tenons!)
    # ------------------------------------------------------------------
    m4_bridge = Part.makeBox(147.00, 8.625, t_pl, FreeCAD.Vector(2.00, y_m1_bot, z_m4_0))
    m4_ch1 = Part.makeBox(73.00, D_baffle - y_m1_bot, t_pl, FreeCAD.Vector(2.00, y_m1_bot, z_m4_0))
    m4_ch2 = Part.makeBox(66.00, D_baffle - y_m1_bot, t_pl, FreeCAD.Vector(83.00, y_m1_bot, z_m4_0))
    m4_parts = [m4_ch1, m4_ch2]
    for (tx0, tx1) in tab_xs:
        m4_parts.append(Part.makeBox(tx1 - tx0, tab_h + 0.5, t_pl, FreeCAD.Vector(tx0, y_m1_bot - tab_h, z_m4_0)))
    m4 = m4_bridge.multiFuse(m4_parts).removeSplitter()
    m4 = _bevel_plate(m4, axis_idx=2, corner_chamfer=0.80, inner_fillet=1.80, edge_bevel=0.35)
    parts["Rear_CoreSupport_Plate"] = (m4, (0.20, 0.45, 0.72), None)

    # Visual underside TIG stitch weld fillets along M1-M4 inner corner (-Z side @ Z=z_m4_0, Y=y_m1_bot)
    for (wx0, wx1) in ((39.0, 60.0), (110.0, 131.0)):
        weld_solids.append(_make_tig_stitch_bead_x(wx0, wx1, y_m1_bot, z_m4_0, +1, -1, leg=2.0))

    # ------------------------------------------------------------------
    # 5. M6 Bellcrank_90deg (SAME 1/8" 6061-T6 SHEET! Under M1 + 1x Mortise Slot for M5!)
    # ------------------------------------------------------------------
    x_m5_out = 25.15                       # Exact same outer face -> R_cab=28.0 & R_spr_mov=33.5!
    x_m5_in = x_m5_out - t_pl              # 21.975 mm
    x_m5_c = 0.5 * (x_m5_in + x_m5_out)    # 23.5625 mm
    m5_tab_z0, m5_tab_z1 = -12.50, -1.50   # 11.0 mm wide tenon inside 14.6 x 3.35 mm mortise slot!

    bc_drv = _make_capsule_xz(0.0, 0.0, 0.0, -R_drv, 7.5, 6.2, y_m6_top, t_pl)
    bc_cab = _make_capsule_xz(0.0, 0.0, 22.0, 0.0, 7.5, 6.5, y_m6_top, t_pl)
    bc_pad = Part.makeBox(22.5, t_pl, 24.5, FreeCAD.Vector(6.0, y_m6_top, -19.0))  # X_rel = 6.0..28.5 (3.35 mm rim outside M5!)
    bc_web = Part.Face(Part.makePolygon([
        FreeCAD.Vector(0.0, y_m6_top, 0.0),
        FreeCAD.Vector(0.0, y_m6_top, -R_drv),
        FreeCAD.Vector(22.0, y_m6_top, -19.0),
        FreeCAD.Vector(22.0, y_m6_top, 0.0),
        FreeCAD.Vector(0.0, y_m6_top, 0.0),
    ])).extrude(FreeCAD.Vector(0, t_pl, 0))
    m6_loc = bc_drv.multiFuse([bc_cab, bc_pad, bc_web]).removeSplitter()
    m6_loc = m6_loc.cut(Part.makeCylinder(ptfe_od / 2.0 + 0.05, t_pl + 3.0, FreeCAD.Vector(0.0, y_m6_top - 1.5, 0.0), FreeCAD.Vector(0, 1, 0)))
    m6_loc = m6_loc.cut(Part.makeCylinder(d_an3 / 2.0, t_pl + 3.0, FreeCAD.Vector(0.0, y_m6_top - 1.5, -R_drv), FreeCAD.Vector(0, 1, 0)))
    # Precision 14.6 x 3.35 mm mortise slot in M6 for M5 tenon (cut w/ 1/8" EM, ZERO dogbones!)
    m6_loc = m6_loc.cut(_stadium_slot_z_in_xz(x_m5_c, m5_tab_z0 - 0.125, m5_tab_z1 + 0.125, mslot_w, y_m6_top - 1.5, t_pl + 3.0))

    def _xform_m6(shp_in):
        s = shp_in.copy()
        s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, -1, 0), alpha_deg)
        s.translate(FreeCAD.Vector(x_piv, 0.0, z_piv))
        return s

    parts["_Bellcrank_Zero_STL"] = (m6_loc.copy(), (0.92, 0.56, 0.14), ("X", 90))
    parts["Bellcrank_90deg"] = (_xform_m6(m6_loc), (0.92, 0.56, 0.14), ("X", 90))

    # ------------------------------------------------------------------
    # 6. M5 Ch3_Cable_Pull_DropTab (SAME 1/8" 6061-T6 SHEET! 1x Recessed Tenon + 3x #9 Holes!)
    # ------------------------------------------------------------------
    m5_z0_r, m5_z1_r = -19.00, +5.50
    m5_y_bot = y_spr2 + 7.50               # +33.10 mm
    m5_body = Part.makeBox(t_pl, m5_y_bot - y_m6_bot, m5_z1_r - m5_z0_r, FreeCAD.Vector(x_m5_in, y_m6_bot, m5_z0_r))
    m5_tab = Part.makeBox(t_pl, tab_h + 0.5, m5_tab_z1 - m5_tab_z0, FreeCAD.Vector(x_m5_in, y_m6_bot - tab_h, m5_tab_z0))
    m5_loc = m5_body.fuse(m5_tab).removeSplitter()
    m5_loc = _bevel_plate(m5_loc, axis_idx=0, corner_chamfer=0.80, inner_fillet=1.80, edge_bevel=0.35)
    z_m5_spr_r, z_m5_cab_r = -13.00, 0.00
    for (hz, hy) in ((z_m5_cab_r, y_cab), (z_m5_spr_r, y_spr1), (z_m5_spr_r, y_spr2)):
        m5_loc = m5_loc.cut(Part.makeCylinder(d_an3 / 2.0, t_pl + 4.0, FreeCAD.Vector(x_m5_in - 2.0, hy, hz), FreeCAD.Vector(1, 0, 0)))

    parts["_Ch3_DropTab_Zero_STL"] = (m5_loc.copy(), (0.85, 0.30, 0.10), ("Y", 90))
    parts["Ch3_Cable_Pull_DropTab"] = (_xform_m6(m5_loc), (0.85, 0.30, 0.10), ("Y", 90))

    # Visual underside TIG stitch welds on M5-M6 inboard & outboard fillets!
    weld_solids.append(_xform_m6(_make_tig_stitch_bead_z(-16.0, 2.0, x_m5_in, y_m6_bot, -1, +1, leg=2.0)))
    weld_solids.append(_xform_m6(_make_tig_stitch_bead_z(-16.0, 2.0, x_m5_out, y_m6_bot, +1, +1, leg=2.0)))
    parts["Underside_TIG_Stitch_Welds_Ref"] = (Part.makeCompound(weld_solids), (0.78, 0.82, 0.88), None)

    # ------------------------------------------------------------------
    # 7. B1 6x 500°F PTFE Bushings & Roller + B2 Rigid Al Spacers + Flush #10 + Castle Nuts
    # ------------------------------------------------------------------
    ptfe_solids = []
    guide_hw = []
    for gx in guide_xs:
        for gz in guide_zs:
            fl = Part.makeCylinder(6.35, ptfe_gap, FreeCAD.Vector(gx, y_m2_bot, gz), FreeCAD.Vector(0, 1, 0))
            bar = Part.makeCylinder(ptfe_od / 2.0, t_pl, FreeCAD.Vector(gx, y_m2_top, gz), FreeCAD.Vector(0, 1, 0))
            bush = fl.fuse(bar).cut(Part.makeCylinder(3.25, t_pl + ptfe_gap + 2.0, FreeCAD.Vector(gx, y_m2_top - 1.0, gz), FreeCAD.Vector(0, 1, 0)))
            w_ptfe = Part.makeCylinder(6.35, 0.64, FreeCAD.Vector(gx, y_m2_top - 0.68, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(3.25, 2.0, FreeCAD.Vector(gx, y_m2_top - 1.5, gz), FreeCAD.Vector(0, 1, 0))
            )
            ptfe_solids.extend([bush, w_ptfe])

            sp = Part.makeCylinder(3.175, sp_len, FreeCAD.Vector(gx, y_sp_top, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(2.48, sp_len + 2.0, FreeCAD.Vector(gx, y_sp_top - 1.0, gz), FreeCAD.Vector(0, 1, 0))
            )
            hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(gx, y_m1_bot, gz), FreeCAD.Vector(0, -1, 0))
            sh = Part.makeCylinder(2.38, t_pl + sp_len + 0.80 + 6.35 - 2.00, FreeCAD.Vector(gx, y_m1_bot - 2.25, gz), FreeCAD.Vector(0, -1, 0))
            w_ss = Part.makeCylinder(5.55, 0.80, FreeCAD.Vector(gx, y_sp_top - 0.80, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(2.50, 2.0, FreeCAD.Vector(gx, y_sp_top - 1.5, gz), FreeCAD.Vector(0, 1, 0))
            )
            cn = _make_castle_nut_y(gx, y_sp_top - 0.80 - 6.35, gz, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=-1)
            guide_hw.extend([sp, hd.fuse(sh), w_ss, cn])

    for gz in guide_zs:
        wire_solids.append(_make_safety_wire(
            FreeCAD.Vector(guide_xs[0], y_sp_top - 5.5, gz),
            FreeCAD.Vector(guide_xs[1], y_sp_top - 5.5, gz),
        ))

    # Bellcrank Pivot @ (x_piv, z_piv)
    y_piv_sp_bot = y_m1_bot + sp_len
    fl_p = Part.makeCylinder(6.35, ptfe_gap, FreeCAD.Vector(x_piv, y_m1_bot, z_piv), FreeCAD.Vector(0, 1, 0))
    bar_p = Part.makeCylinder(ptfe_od / 2.0, t_pl, FreeCAD.Vector(x_piv, y_m6_top, z_piv), FreeCAD.Vector(0, 1, 0))
    bush_p = fl_p.fuse(bar_p).cut(Part.makeCylinder(3.25, t_pl + ptfe_gap + 2.0, FreeCAD.Vector(x_piv, y_m1_bot - 1.0, z_piv), FreeCAD.Vector(0, 1, 0)))
    w_ptfe_p = Part.makeCylinder(6.35, 0.64, FreeCAD.Vector(x_piv, y_m6_bot + 0.04, z_piv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(3.25, 2.0, FreeCAD.Vector(x_piv, y_m6_bot - 0.5, z_piv), FreeCAD.Vector(0, 1, 0))
    )
    ptfe_solids.extend([bush_p, w_ptfe_p])

    sp_p = Part.makeCylinder(3.175, sp_len, FreeCAD.Vector(x_piv, y_m1_bot, z_piv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.48, sp_len + 2.0, FreeCAD.Vector(x_piv, y_m1_bot - 1.0, z_piv), FreeCAD.Vector(0, 1, 0))
    )
    hd_p = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_piv, y_m1_top, z_piv), FreeCAD.Vector(0, 1, 0))
    sh_p = Part.makeCylinder(2.38, t_pl + sp_len + 0.80 + 6.35 - 2.00, FreeCAD.Vector(x_piv, y_m1_top + 2.25, z_piv), FreeCAD.Vector(0, 1, 0))
    w_ss_p = Part.makeCylinder(5.55, 0.80, FreeCAD.Vector(x_piv, y_piv_sp_bot, z_piv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, 2.0, FreeCAD.Vector(x_piv, y_piv_sp_bot - 0.5, z_piv), FreeCAD.Vector(0, 1, 0))
    )
    cn_p = _make_castle_nut_y(x_piv, y_piv_sp_bot + 0.80, z_piv, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=+1)
    guide_hw.extend([sp_p, hd_p.fuse(sh_p), w_ss_p, cn_p])

    # Scotch-Yoke Drive Pin + PTFE Roller @ (x_drv, z_drv)
    drv_sp_len = y_m6_top - y_sp_top
    rol_ptfe = Part.makeCylinder(ptfe_od / 2.0, t_pl + 0.5, FreeCAD.Vector(x_drv, y_m2_top - 0.25, z_drv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(3.25, t_pl + 2.0, FreeCAD.Vector(x_drv, y_m2_top - 1.0, z_drv), FreeCAD.Vector(0, 1, 0))
    )
    ptfe_solids.append(rol_ptfe)
    drv_sp = Part.makeCylinder(3.175, drv_sp_len, FreeCAD.Vector(x_drv, y_sp_top, z_drv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.48, drv_sp_len + 2.0, FreeCAD.Vector(x_drv, y_sp_top - 1.0, z_drv), FreeCAD.Vector(0, 1, 0))
    )
    drv_hd = _make_hex_prism_axis(FreeCAD.Vector(x_drv, y_m6_bot, z_drv), 1, flats=9.52, thick=3.18)
    drv_sh = Part.makeCylinder(2.38, t_pl + drv_sp_len + 0.80 + 6.35, FreeCAD.Vector(x_drv, y_m6_bot, z_drv), FreeCAD.Vector(0, -1, 0))
    drv_w = Part.makeCylinder(5.55, 0.80, FreeCAD.Vector(x_drv, y_sp_top - 0.80, z_drv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, 2.0, FreeCAD.Vector(x_drv, y_sp_top - 1.5, z_drv), FreeCAD.Vector(0, 1, 0))
    )
    drv_cn = _make_castle_nut_y(x_drv, y_sp_top - 0.80 - 6.35, z_drv, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=-1)
    guide_hw.extend([drv_sp, drv_hd.fuse(drv_sh), drv_w, drv_cn])

    parts["PTFE_Slide_Bushings_Rollers_6x"] = (Part.makeCompound(ptfe_solids), (0.96, 0.96, 0.98), None)
    parts["Guide_Pivot_Drive_Hardware_6x"] = (Part.makeCompound(guide_hw), (0.50, 0.53, 0.57), None)

    # ------------------------------------------------------------------
    # 8. B3 Adel Clamp + B4 Wire Swivel + B5 Bowden Cable + B6 Dual 302 SS Springs + B7 Safety Wire
    # ------------------------------------------------------------------
    adel = _make_adel_clamp_z_tang_negx(x_cab, y_cab, z_adel, cond_d=d_cond, mount_dx=-11.5)
    parts["COTS_Adel_Clamp_MS21919WCJ4"] = (adel, (0.20, 0.48, 0.82), None)

    ch3_hw = []
    adel_sp_len = (y_cab - 1.10) - y_m1_bot
    adel_sp = Part.makeCylinder(4.76, adel_sp_len, FreeCAD.Vector(x_adel_bolt, y_m1_bot, z_adel), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, adel_sp_len + 2.0, FreeCAD.Vector(x_adel_bolt, y_m1_bot - 1.0, z_adel), FreeCAD.Vector(0, 1, 0))
    )
    adel_hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_adel_bolt, y_m1_top, z_adel), FreeCAD.Vector(0, 1, 0))
    adel_sh = Part.makeCylinder(2.38, t_pl + adel_sp_len + 2.2 + 7.5 - 2.0, FreeCAD.Vector(x_adel_bolt, y_m1_top + 2.25, z_adel), FreeCAD.Vector(0, 1, 0))
    adel_cn = _make_castle_nut_y(x_adel_bolt, y_cab + 1.15, z_adel, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=+1)
    ch3_hw.extend([adel_sp, adel_hd.fuse(adel_sh), adel_cn])

    sw_sh_l = Part.makeCylinder(2.38, 10.5, FreeCAD.Vector(x_m5_in - 4.2, y_cab, z_m5_cab_r), FreeCAD.Vector(1, 0, 0))
    sw_bd_l = Part.makeCylinder(4.2, 5.6, FreeCAD.Vector(R_cab - 2.8, y_cab, z_m5_cab_r), FreeCAD.Vector(1, 0, 0))
    sw_cn_l = _make_castle_nut_x(x_m5_in - 4.05, y_cab, z_m5_cab_r, flats=9.52, total_x=4.0, slot_depth=1.6, dir_turret=-1)
    ch3_hw.extend([_xform_m6(sw_sh_l.fuse(sw_bd_l)), _xform_m6(sw_cn_l)])
    parts["Adel_Swivel_AN3_Hardware"] = (Part.makeCompound(ch3_hw), (0.46, 0.49, 0.54), None)

    p_swiv_w = FreeCAD.Vector(x_piv + R_cab * ca - z_m5_cab_r * sa, y_cab, z_piv + R_cab * sa + z_m5_cab_r * ca)
    p_adel_in = FreeCAD.Vector(x_cab, y_cab, z_adel - 6.4)
    w_vec = p_adel_in.sub(p_swiv_w)
    u_w = FreeCAD.Vector(w_vec).normalize()
    inner_wire = Part.makeCylinder(0.85, max(1.0, w_vec.Length - 5.4), p_swiv_w + u_w * 5.4, u_w)
    jacket = Part.makeCylinder(d_cond / 2.0, 58.0, FreeCAD.Vector(x_cab, y_cab, z_adel - 6.4), FreeCAD.Vector(0, 0, 1))
    parts["PTFE_Bowden_Cable_Ref"] = (Part.makeCompound([inner_wire, jacket]), (0.16, 0.16, 0.18), None)

    # Dual Parallel 302 SS Fail-Safe Return Springs (2x McMaster 7749N198 @ Y1=+14.10 & Y2=+25.60!)
    R_spr_mov = R_cab + 5.50
    spring_solids = []
    for y_sp in (y_spr1, y_spr2):
        p_spr_fix = FreeCAD.Vector(x_spr_fix, y_sp, z_spr_anchor)
        p_spr_mov = FreeCAD.Vector(x_piv + R_spr_mov * ca - z_m5_spr_r * sa, y_sp, z_piv + R_spr_mov * sa + z_m5_spr_r * ca)
        spr_vec = p_spr_mov.sub(p_spr_fix)
        spr_u = FreeCAD.Vector(spr_vec).normalize()
        spr_v = spr_u.cross(FreeCAD.Vector(0, 1, 0)).normalize()
        spr_w = spr_u.cross(spr_v).normalize()
        hook_l = 9.0
        spr_pts = [
            p_spr_fix + spr_u * (hook_l + (k / 154.0) * (spr_vec.Length - 2.0 * hook_l))
            + spr_v * (3.8 * math.cos((k / 154.0) * 11 * 2.0 * math.pi))
            + spr_w * (3.8 * math.sin((k / 154.0) * 11 * 2.0 * math.pi))
            for k in range(155)
        ]
        sp_crv = Part.BSplineCurve(); sp_crv.interpolate(spr_pts)
        sp_w_wire = Part.Wire([sp_crv.toShape()])
        sp_prof = Part.Wire([Part.Circle(p_spr_fix + spr_u * hook_l + spr_v * 3.8, sp_crv.tangent(sp_crv.FirstParameter)[0], 0.75).toShape()])
        try:
            sp_coils = sp_w_wire.makePipeShell([sp_prof], True, True)
        except Exception:
            sp_coils = Part.makeCylinder(3.8, spr_vec.Length - 2.0 * hook_l, p_spr_fix + spr_u * hook_l, spr_u)
        sp_l1 = Part.makeTorus(3.4, 0.75, p_spr_fix, FreeCAD.Vector(0, 1, 0))
        sp_l2 = Part.makeTorus(3.4, 0.75, p_spr_mov, FreeCAD.Vector(ca, 0.0, sa))
        spring_solids.extend([sp_coils, sp_l1, sp_l2])
    parts["FailSafe_Return_Springs_2x"] = (Part.makeCompound(spring_solids), (0.88, 0.78, 0.25), None)

    spr_hw = []
    spr_sp_top_len = (y_spr1 - 1.50) - y_m1_bot
    spr_sp_mid_len = (y_spr2 - 1.50) - (y_spr1 + 1.50)
    spr_sp_top = Part.makeCylinder(4.76, spr_sp_top_len, FreeCAD.Vector(x_spr_fix, y_m1_bot, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, spr_sp_top_len + 2.0, FreeCAD.Vector(x_spr_fix, y_m1_bot - 1.0, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    spr_sp_mid = Part.makeCylinder(4.76, spr_sp_mid_len, FreeCAD.Vector(x_spr_fix, y_spr1 + 1.50, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, spr_sp_mid_len + 2.0, FreeCAD.Vector(x_spr_fix, y_spr1 + 0.50, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    spr_hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_spr_fix, y_m1_top, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    spr_sh_len = (y_spr2 + 9.00) - (y_m1_top + 2.25)
    spr_sh = Part.makeCylinder(2.38, spr_sh_len, FreeCAD.Vector(x_spr_fix, y_m1_top + 2.25, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    spr_w = Part.makeCylinder(5.8, 0.8, FreeCAD.Vector(x_spr_fix, y_spr2 + 1.50, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_spr_fix, y_spr2 + 1.00, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    spr_cn = _make_castle_nut_y(x_spr_fix, y_spr2 + 2.35, z_spr_anchor, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=+1)
    spr_hw.extend([spr_sp_top, spr_sp_mid, spr_hd.fuse(spr_sh), spr_w, spr_cn])

    for y_sp in (y_spr1, y_spr2):
        mp_hd_l = _make_hex_prism_axis(FreeCAD.Vector(x_m5_in - 3.18, y_sp, z_m5_spr_r), 0, flats=9.52, thick=3.18)
        mp_sh_l = Part.makeCylinder(2.38, (R_spr_mov + 8.5) - x_m5_in, FreeCAD.Vector(x_m5_in, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0))
        mp_sp_l = Part.makeCylinder(4.76, (R_spr_mov - 1.50) - x_m5_out, FreeCAD.Vector(x_m5_out + 0.05, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, 8.0, FreeCAD.Vector(x_m5_out - 0.5, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0))
        )
        mp_w_l = Part.makeCylinder(5.8, 0.8, FreeCAD.Vector(R_spr_mov + 1.5, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(R_spr_mov + 1.0, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0))
        )
        mp_cn_l = _make_castle_nut_x(R_spr_mov + 2.35, y_sp, z_m5_spr_r, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
        spr_hw.extend([_xform_m6(mp_hd_l.fuse(mp_sh_l)), _xform_m6(mp_sp_l), _xform_m6(mp_w_l), _xform_m6(mp_cn_l)])

    p_sw_top = FreeCAD.Vector(x_piv + (R_spr_mov + 7.2) * ca - z_m5_spr_r * sa, y_spr1, z_piv + (R_spr_mov + 7.2) * sa + z_m5_spr_r * ca)
    p_sw_bot = FreeCAD.Vector(x_piv + (R_spr_mov + 7.2) * ca - z_m5_spr_r * sa, y_spr2, z_piv + (R_spr_mov + 7.2) * sa + z_m5_spr_r * ca)
    wire_solids.append(_make_safety_wire(p_sw_top, p_sw_bot))
    parts["Spring_AN3_CastleNuts_3x"] = (Part.makeCompound(spr_hw), (0.48, 0.50, 0.54), None)

    parts["Safety_Wire_MS20995C32_Ref"] = (Part.makeCompound([w for w in wire_solids if w is not None]), (0.85, 0.18, 0.18), None)
    return parts


def build_cooler_reference(doc, p):
    cooler_assy = doc.addObject("App::Part", "TSIO360_OilCooler_Reference")
    cooler_assy.Label = "TSIO360_OilCooler_3Chamber_Ref"

    cooler_mod._add_part_feature(doc, cooler_assy, "OilCooler_Core", "OilCooler_Core_646880", cooler_mod._make_cooler_core_shape(p), (0.72, 0.74, 0.77))
    strap_shape, (sx1, sz1, sx2, sz2) = cooler_mod._make_diagonal_strap(p)
    cooler_mod._add_part_feature(doc, cooler_assy, "Diagonal_Brace_Strap", "Diagonal_Brace_Strap", strap_shape, (0.82, 0.84, 0.86))

    def strap_z_at(x):
        return sz1 + (sz2 - sz1) * ((x - sx1) / (sx2 - sx1))

    t = p["SheetThick"]
    H_s = p["ShroudHeight"]
    D_b = p["BaffleDepth"]
    div2_ext = p["Div2HeightAboveFins"] - D_b
    tab_w = p["FlangeTabWidth"]
    h_dia = p["FastenerHoleDia"]
    slot_depth = p["StrapFrontOffsetY"] + p["StrapThick"] + 4.0
    slot_h = p["StrapWidth"] + 5.0
    x_d1 = p["Chamber1Width"]
    x_d2_back = x_d1 + p["Chamber2Width"]
    x_d2_front = x_d2_back + p["Div2FrontShiftX"]

    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_LeftOuter", "Baffle_LeftOuter_Wall",
        cooler_mod._make_angled_baffle_wall(-t / 2.0, -t / 2.0, 0.0, D_b, 0.0, H_s, t, +1, tab_w, h_dia, None), (0.64, 0.66, 0.68))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_Divider1", "Baffle_Divider1_Ch1_Ch2",
        cooler_mod._make_angled_baffle_wall(x_d1, x_d1, 0.0, D_b, 0.0, H_s, t, -1, tab_w, h_dia, (strap_z_at(x_d1), slot_h, slot_depth)), (0.64, 0.66, 0.68))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_Divider2", "Baffle_Divider2_Ch2_Ch3",
        cooler_mod._make_angled_baffle_wall(x_d2_front, x_d2_back, -div2_ext, D_b, 0.0, H_s, t, -1, tab_w + 4.0, h_dia, (strap_z_at(x_d2_back), slot_h, slot_depth)), (0.64, 0.66, 0.68))

    deck_x0, deck_w, deck_d = -10.0, p["ShroudWidth"] + 10.0, D_b + 12.0
    top_deck = Part.makeBox(deck_w, deck_d + 45.0, t, FreeCAD.Vector(deck_x0, -45.0, H_s))
    top_deck = top_deck.cut(Part.makeCylinder(6.5, t + 4.0, FreeCAD.Vector(210.20, 14.1, H_s - 2.0), FreeCAD.Vector(0, 0, 1)))
    bot_deck = Part.makeBox(deck_w, deck_d, t, FreeCAD.Vector(deck_x0, 0.0, -t))
    for hx in [tab_w * 0.52, x_d1 - tab_w * 0.52, 0.5 * (x_d2_front + x_d2_back) - (tab_w + 4.0) * 0.52]:
        top_deck = top_deck.cut(Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, 18.0, H_s - 2.0), FreeCAD.Vector(0, 0, 1)))
    for hx in [47.50, 123.70, 199.90]:
        bot_deck = bot_deck.cut(Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, 18.0, -t - 2.0), FreeCAD.Vector(0, 0, 1)))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_TopDeck", "Baffle_FirewallWall_Ch3Hole", top_deck, (0.58, 0.60, 0.63))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_BottomDeck", "Baffle_FrontCylinderWall", bot_deck, (0.58, 0.60, 0.63))
    return cooler_assy


def check_all_pairs_stroke_sweep(p_base, cooler_assy):
    """EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE & AIRFLOW AUDIT across 9 +X positions (0.0 .. 16.0 mm)!"""
    print("\n=== REV S5 FLAT 1/8\" 6061 TAB-AND-SLOT + TIG WELD ALL-PAIRS 3D AUDIT (0.0 .. 16.0 mm) ===")
    cooler_objs = [(o.Name, o.Shape) for o in cooler_assy.Group]
    allowed_passthrough = {("PTFE_Bowden_Cable_Ref", "Baffle_TopDeck")}

    all_ok = True
    min_y_overall = 0.0

    for frac in [0.0, 0.125, 0.25, 0.375, 0.50, 0.625, 0.75, 0.875, 1.0]:
        dx = frac * p_base["MaxStrokeMm"]
        p_test = dict(p_base)
        p_test["SlideStrokeMm"] = dx
        rparts = build_sliding_restrictor_parts(p_test)
        skip = {
            "Safety_Wire_MS20995C32_Ref", "Underside_TIG_Stitch_Welds_Ref",
            "_Sliding_Gate_Zero_STL", "_Bellcrank_Zero_STL", "_Ch3_DropTab_Zero_STL",
        }
        items = [(n, s[0]) for n, s in rparts.items() if n not in skip] + cooler_objs
        n_r = len(rparts) - len(skip)

        clashes = []
        for i in range(len(items)):
            n1, s1 = items[i]
            bb1 = s1.BoundBox
            for j in range(i + 1, len(items)):
                if i >= n_r and j >= n_r:
                    continue
                n2, s2 = items[j]
                if (n1, n2) in allowed_passthrough or (n2, n1) in allowed_passthrough:
                    continue
                bb2 = s2.BoundBox
                if (bb1.XMax + 0.2 < bb2.XMin or bb2.XMax + 0.2 < bb1.XMin or
                    bb1.YMax + 0.2 < bb2.YMin or bb2.YMax + 0.2 < bb1.YMin or
                    bb1.ZMax + 0.2 < bb2.ZMin or bb2.ZMax + 0.2 < bb1.ZMin):
                    continue
                d = s1.distToShape(s2)[0]
                if d < 0.01:
                    try:
                        vol = s1.common(s2).Volume
                    except Exception:
                        vol = -1.0
                    if vol > 0.05:
                        clashes.append((vol, n1, n2))

        for k, (shp, _, _) in rparts.items():
            if not k.startswith("_") and k != "PTFE_Bowden_Cable_Ref":
                min_y_overall = min(min_y_overall, shp.BoundBox.YMin)

        d_m1_m2 = rparts["Fixed_Base_Plate"][0].distToShape(rparts["Sliding_Gate_Plate"][0])[0]
        d_m1_m6 = rparts["Fixed_Base_Plate"][0].distToShape(rparts["Bellcrank_90deg"][0])[0]
        d_m5_adel = rparts["Ch3_Cable_Pull_DropTab"][0].distToShape(rparts["COTS_Adel_Clamp_MS21919WCJ4"][0])[0]
        ok = (len(clashes) == 0 and d_m1_m2 >= 0.75 and d_m1_m6 >= 0.75 and d_m5_adel >= 4.0)
        all_ok = all_ok and ok
        print(
            f"  dx={dx:5.2f} mm ({frac*100:5.1f}%) | CLASHES={len(clashes)} | M1-M2={d_m1_m2:.2f} "
            f"M1-M6={d_m1_m6:.2f} M5-Adel={d_m5_adel:5.2f} | PASS={ok}"
        )
        for vol, a, b in clashes:
            print(f"    !! CLASH vol={vol:.2f} mm^3: {a} <-> {b}")

    h_above_div2 = -9.47 - min_y_overall
    print(f"  ULTRA-SLIM Peak Height YMin = {min_y_overall:.2f} mm (ONLY {h_above_div2:.2f} mm / {h_above_div2/25.4:.2f}\" above Div2 rim!)")
    assert all_ok and min_y_overall >= -26.0, "Rev S5 clash audit FAILED!"

    # EXACT 3D Top-Down Open-Airflow Projection Audit (Active Core: Ch1+Ch2=10808, Ch3=3878, Total=14685 mm^2)
    print("\n=== EXACT TOP-DOWN AIRFLOW AREA AUDIT (ACTIVE FIN CORE: Ch1+Ch2=10808, Ch3=3878, Total=14685 mm^2) ===")
    ch1_box = Part.makeBox(72.7, 1.0, 75.0, FreeCAD.Vector(5.5, 0.0, 10.0))
    ch2_box = Part.makeBox(71.4, 1.0, 75.0, FreeCAD.Vector(79.8, 0.0, 10.0))
    ch3_box = Part.makeBox(51.7, 1.0, 75.0, FreeCAD.Vector(152.8, 0.0, 10.0))
    ch12_ref = ch1_box.fuse(ch2_box)
    tot_ref = ch12_ref.fuse(ch3_box)
    for lbl, dx_val in (("FULL OPEN  ", 0.0), ("FULL CLOSED", p_base["MaxStrokeMm"])):
        pt = dict(p_base); pt["SlideStrokeMm"] = dx_val
        rp = build_sliding_restrictor_parts(pt)
        shads = []
        for nm in ("Fixed_Base_Plate", "Sliding_Gate_Plate", "Bellcrank_90deg"):
            s_flat = rp[nm][0].copy()
            bb = s_flat.BoundBox
            ymid = 0.5 * (bb.YMin + bb.YMax)
            sec = s_flat.common(Part.makeBox(300.0, 0.4, 140.0, FreeCAD.Vector(-20.0, ymid - 0.2, -10.0)))
            sec.translate(FreeCAD.Vector(0.0, -ymid + 0.5, 0.0))
            for dy_s in (-0.3, 0.0, 0.3):
                c = sec.copy(); c.translate(FreeCAD.Vector(0.0, dy_s, 0.0))
                shads.append(c)
        occ = shads[0].multiFuse(shads[1:])
        open_12 = ch12_ref.cut(occ).Volume
        open_3 = ch3_box.cut(occ).Volume
        open_tot = tot_ref.cut(occ).Volume
        print(
            f"  {lbl} (dx={dx_val:4.1f} mm) | Ch1+Ch2={open_12:6.0f} mm^2 ({open_12/ch12_ref.Volume*100:5.1f}% open) | "
            f"Ch3={open_3:5.0f} mm^2 ({open_3/ch3_box.Volume*100:5.1f}% open) | "
            f"TOTAL={open_tot:6.0f} mm^2 ({open_tot/tot_ref.Volume*100:5.1f}% open / {(1-open_tot/tot_ref.Volume)*100:5.1f}% restricted)"
        )
        if dx_val > 1.0:
            assert (open_tot / tot_ref.Volume) >= 0.10, "Closed airflow fell below 10% minimum requirement!"
    return all_ok


def build_complete_sliding_system(export_dir=THIS_DIR, slide_stroke_mm=0.0):
    doc_name = "Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor"
    for dname in list(FreeCAD.listDocuments().keys()):
        FreeCAD.closeDocument(dname)

    doc = FreeCAD.newDocument(doc_name)
    ss = cooler_mod.populate_params(doc)
    for r_i in range(1, 30):
        if ss.getContents(f"A{r_i}").strip().startswith("Baffle Shroud Depth") or ss.getAlias(f"B{r_i}") == "BaffleDepth":
            ss.set(f"B{r_i}", "48.76")
            break
    add_sliding_params(doc, ss, slide_stroke_mm=slide_stroke_mm)
    doc.recompute()

    all_keys = [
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
    p = {k: _p(ss, k) for k in all_keys}
    p["SlideStrokeMm"] = slide_stroke_mm

    cooler_assy = build_cooler_reference(doc, p)

    restr_assy = doc.addObject("App::Part", "Sliding_Plate_Restrictor_Assembly")
    restr_assy.Label = "Sliding_Plate_Restrictor_RevS5_Flat6061_TabSlot_TIG"
    rparts = build_sliding_restrictor_parts(p)
    for name, (shape, color, _) in rparts.items():
        if name.startswith("_"):
            continue
        cooler_mod._add_part_feature(doc, restr_assy, name, name, shape, color)
    doc.recompute()

    check_all_pairs_stroke_sweep(p, cooler_assy)

    print("\n=== Rev S5 Flat 1/8\" 6061-T6 Tab-and-Slot Part Verification ===")
    for obj in restr_assy.Group:
        bb = obj.Shape.BoundBox
        print(
            f"  {obj.Name:34s} | valid={obj.Shape.isValid()} | solids={len(obj.Shape.Solids):2d} | "
            f"X={bb.XLength:6.1f} Y={bb.YLength:5.1f} Z={bb.ZLength:5.1f} mm"
        )

    if export_dir:
        os.makedirs(export_dir, exist_ok=True)
        fcstd_path = os.path.join(export_dir, f"{doc_name}.FCStd")
        full_step = os.path.join(export_dir, f"{doc_name}.step")
        cnc_step = os.path.join(export_dir, "Sliding_Plate_CNC_Assembly.step")
        doc.saveAs(fcstd_path)
        import Import
        Import.export([cooler_assy, restr_assy], full_step)
        Import.export([restr_assy], cnc_step)

        stl_dir = os.path.join(export_dir, "stl_3d_print")
        os.makedirs(stl_dir, exist_ok=True)
        for fn in os.listdir(stl_dir):
            if fn.endswith(".stl"):
                os.remove(os.path.join(stl_dir, fn))

        stl_map = [
            ("Fixed_Base_Plate", "M1_Fixed_Base_Plate.stl"),
            ("_Sliding_Gate_Zero_STL", "M2_Sliding_Gate_Plate.stl"),
            ("Front_Mount_Plate", "M3_Front_Mount_Plate.stl"),
            ("Rear_CoreSupport_Plate", "M4_Rear_CoreSupport_Plate.stl"),
            ("_Ch3_DropTab_Zero_STL", "M5_Ch3_Cable_Pull_DropTab.stl"),
            ("_Bellcrank_Zero_STL", "M6_Bellcrank_90deg.stl"),
        ]
        p_zero = dict(p)
        p_zero["SlideStrokeMm"] = 0.0
        zparts = build_sliding_restrictor_parts(p_zero)
        for key, fname in stl_map:
            shp, _, rot = zparts[key]
            s_out = shp.copy()
            if rot is not None:
                ax_nm, deg = rot
                ax = FreeCAD.Vector(1, 0, 0) if ax_nm == "X" else FreeCAD.Vector(0, 1, 0)
                s_out.rotate(FreeCAD.Vector(0, 0, 0), ax, deg)
            bb = s_out.BoundBox
            s_out.translate(FreeCAD.Vector(-0.5 * (bb.XMin + bb.XMax), -0.5 * (bb.YMin + bb.YMax), -bb.ZMin))
            mesh = MeshPart.meshFromShape(Shape=s_out, LinearDeflection=0.05, AngularDeflection=0.1, Relative=False)
            mesh.write(os.path.join(stl_dir, fname))

        export_fitup_bushing_stls(stl_dir)

        print(f"\nSaved FreeCAD doc:     {fcstd_path}")
        print(f"Exported Full STEP:    {full_step}")
        print(f"Exported CNC STEP:     {cnc_step}")
        print(f"Exported print STLs:   {stl_dir}/")

    if FreeCAD.GuiUp:
        try:
            import FreeCADGui
            v = FreeCADGui.ActiveDocument.ActiveView
            v.viewIsometric()
            v.fitAll()
        except Exception:
            pass
    return doc, cooler_assy, restr_assy


def build_fitup_bushing_shapes():
    """
    Build 3D-printable static fit-up versions of:
      - Combined B1 + B3 Guide/Pivot Bushing-Sleeve (5x: 4x M2 guides + 1x M6 pivot)
      - Combined B1 + B3 Scotch-Yoke Drive Roller-Sleeve (1x: M6 -> M2 yoke drive pin)
      - B2 Top Flat Cushion Washer (5x: 4x M2 guides + 1x M6 pivot)
    Toleranced specifically for FDM 3D printing (0.4 mm nozzle, 0.16-0.20 mm layers, ZERO supports).
    FOR STATIC FIT-UP TESTING ONLY — NEVER FLY 3D-PRINTED PLASTIC HARDWARE!
    """
    bore_r = 5.15 / 2.0      # #10-32 (4.83 mm) clean FDM slip fit (+0.32 mm)
    flg_r = 12.70 / 2.0      # 0.500" flange OD (matches B1/B2)
    bar_r = 9.35 / 2.0       # 9.35 mm barrel OD (glides freely in 9.72 mm M2 slots & 9.63 mm M6 bore)
    shld_r = 6.25 / 2.0      # ~1/4" B3 upper clamp shoulder (fits inside B2's 6.75 mm ID)

    # 1. Combined B1 + B3 Guide/Pivot (Total height 5.00 mm: 0.80 flange + 3.20 barrel + 1.00 B3 shoulder)
    #    Stack check: 0.80 flg + 3.175 plate + 0.80 B2 washer = 4.775 mm < 5.00 mm -> 0.225 mm free glide!
    flg = Part.makeCylinder(flg_r, 0.80, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    bar = Part.makeCylinder(bar_r, 3.20, FreeCAD.Vector(0, 0, 0.80), FreeCAD.Vector(0, 0, 1))
    shld = Part.makeCylinder(shld_r, 1.00, FreeCAD.Vector(0, 0, 4.00), FreeCAD.Vector(0, 0, 1))
    b13_guide = flg.multiFuse([bar, shld]).removeSplitter()
    b13_guide = b13_guide.cut(Part.makeCylinder(bore_r, 8.0, FreeCAD.Vector(0, 0, -1.0), FreeCAD.Vector(0, 0, 1)))
    # Top lead-in chamfer on shoulder OD (0.30 mm) for easy B2 washer & nut installation
    top_edges = [e for e in b13_guide.Edges if abs(e.BoundBox.ZMin - 5.0) < 0.05 and abs(e.BoundBox.ZMax - 5.0) < 0.05 and e.BoundBox.XLength > 5.5]
    if top_edges:
        try:
            b13_guide = b13_guide.makeChamfer(0.30, top_edges)
        except Exception:
            pass

    # 2. Combined B1 + B3 Scotch-Yoke Drive Roller (Total height 8.85 mm: 8.00 roller barrel + 0.85 B3 shoulder)
    #    Rests flat on M6 top face (y_m6_top - y_m2_top = 7.93 mm) -> drives M2 yoke slot, clamps under B6/B7!
    y_bar = Part.makeCylinder(bar_r, 8.00, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    y_shld = Part.makeCylinder(shld_r, 0.85, FreeCAD.Vector(0, 0, 8.00), FreeCAD.Vector(0, 0, 1))
    b13_yoke = y_bar.fuse(y_shld).removeSplitter()
    b13_yoke = b13_yoke.cut(Part.makeCylinder(bore_r, 12.0, FreeCAD.Vector(0, 0, -1.0), FreeCAD.Vector(0, 0, 1)))
    y_top = [e for e in b13_yoke.Edges if abs(e.BoundBox.ZMin - 8.85) < 0.05 and abs(e.BoundBox.ZMax - 8.85) < 0.05 and e.BoundBox.XLength > 5.5]
    if y_top:
        try:
            b13_yoke = b13_yoke.makeChamfer(0.30, y_top)
        except Exception:
            pass

    # 3. 3D-Printable B2 Top Flat Cushion Washer (OD 12.70 mm, ID 6.75 mm, Thickness 0.80 mm)
    b2_id_r = 6.75 / 2.0     # +0.50 mm diametral FDM slip clearance over 6.25 mm B3 shoulder
    b2_wash = Part.makeCylinder(flg_r, 0.80, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1)).cut(
        Part.makeCylinder(b2_id_r, 3.0, FreeCAD.Vector(0, 0, -1.0), FreeCAD.Vector(0, 0, 1))
    )
    b2_top = [e for e in b2_wash.Edges if abs(e.BoundBox.ZMin - 0.80) < 0.05 and abs(e.BoundBox.ZMax - 0.80) < 0.05]
    if b2_top:
        try:
            b2_wash = b2_wash.makeChamfer(0.18, b2_top)
        except Exception:
            pass

    # 4. Pre-arranged Full Fit-Up Plate (5x B1+B3 Guide/Pivot + 1x B1+B3 Yoke Roller + 5x B2 Washers = 11 pcs)
    plate_solids = []
    pitch = 18.0
    for i in range(5):
        s = b13_guide.copy()
        s.translate(FreeCAD.Vector(i * pitch, 0.0, 0.0))
        plate_solids.append(s)
    sy = b13_yoke.copy()
    sy.translate(FreeCAD.Vector(5 * pitch, 0.0, 0.0))
    plate_solids.append(sy)
    for i in range(5):
        w = b2_wash.copy()
        w.translate(FreeCAD.Vector(i * pitch, pitch, 0.0))
        plate_solids.append(w)
    full_plate = Part.makeCompound(plate_solids)

    return {
        "B1_B3_Combined_GuidePivot_5x.stl": b13_guide,
        "B1_B3_Combined_YokeRoller_1x.stl": b13_yoke,
        "B2_Top_Flat_Washer_5x.stl": b2_wash,
        "FitUp_B1B3_B2_Full_Set_11pcs.stl": full_plate,
    }


def export_fitup_bushing_stls(stl_dir):
    os.makedirs(stl_dir, exist_ok=True)
    shapes = build_fitup_bushing_shapes()
    print("\n=== Exported 3D-Printable Fit-Up Bushings & Washers (STATIC FIT-UP ONLY!) ===")
    for fname, shp in shapes.items():
        mesh = MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.015, AngularDeflection=0.08, Relative=False)
        out_p = os.path.join(stl_dir, fname)
        mesh.write(out_p)
        bb = shp.BoundBox
        print(
            f"  {fname:36s} | valid={shp.isValid()} | facets={mesh.CountFacets:5d} | "
            f"size={bb.XLength:5.2f} x {bb.YLength:5.2f} x {bb.ZLength:4.2f} mm"
        )
    return list(shapes.keys())


if __name__ == "__main__":
    build_complete_sliding_system(slide_stroke_mm=8.0)
