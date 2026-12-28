"""
Rev S1 "Ultra-Low-Part-Count 2-Plate Sliding Gate, PTFE Anti-Galling Guides &
Direct +Z Ch3 Cable Pull" Parametric FreeCAD CAD Model for the
1977 Piper Turbo Arrow III (PA-28R-201T, Continental TSIO-360) Oil Cooler.

Subdirectory Design (Keeps Root Louver Design 100% Untouched):
  1. Absolute Fewest Parts (ONLY 5 Flat 2.5D 6061-T6 CNC Parts + 1 COTS 1/2" Angle Stock):
       - M1 Fixed_Base_Plate (1/8" 6061-T6): 4 wide 18.0 mm air slots + Ch3 spring & Adel ears.
       - M2 Sliding_Gate_Plate (1/8" 6061-T6): matching 4 slots, 19.5 mm (0.77") linear stroke!
         * FULL OPEN (0.0 mm): ~50% Ch1+Ch2 open (~64% total cooler open w/ Ch3 uncovered).
         * FULL CLOSED (+19.5 mm): 100% Ch1+Ch2 closed w/ >= 1.5 mm seal overlap on every edge!
       - M3 Front_Mount_Plate (1/4" 6061-T6): exact 3.000" (76.20 mm) spaced front baffle ears.
       - M4 Rear_CoreSupport_Plate (1/4" 6061-T6): Ch1/Ch2 curtains resting flush on OilCooler_Core.
       - M5 Ch3_Cable_Pull_DropTab (1/4" 6061-T6): direct +Z cable swivel & colinear spring lug!
       - M6 COTS 1/2"x1/2"x1/8" 6061-T6 Angle Brackets (3 straight chop-saw lengths, AN426AD4 rivets).
  2. ZERO Cranks, ZERO Pivot Shafts, ZERO Collars, ZERO Reaming, ZERO 303 SS Machining!
  3. ZERO Aluminum-on-Aluminum Galling & Kinematic Anti-Bind Guidance:
       - 4x 500°F PTFE flanged slide bushings (1/4" ID x 3/8" OD) + 4x PTFE top washers
         riding on 4x rigid 3/16" (4.76 mm) #10 Al spacers (torqued solid metal-to-metal under
         AN310-3 castle nuts -> 0.15 mm guaranteed running clearance, zero cold-flow loosening!).
       - Precision right-side primary guide rail (X=165.0, 52.0 mm wheelbase -> >7x anti-bind
         margin against PTFE friction mu=0.08!) + floating left hold-down slots (+0.8 mm float).
  4. Exact Same PTFE_Bowden_Cable_Ref Exit & Colinear 302 SS Fail-Safe Return Spring:
       - Cable exits straight +Z at (X=210.20, Y=+14.10, Z=87.50) through existing Ch3 firewall hole.
       - 302 SS return spring (McMaster 7749N198, L=1.30"..2.07" < 2.56") pulls colinearly in -Z
         straight back to FULL OPEN if the cable breaks!
  5. Ultra-Slim Profile: Peak height YMin = -24.5 mm — ONLY 15.0 mm (0.59") above Div2 rim!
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
    """Append Rev S1 Sliding-Plate Restrictor parameters to the 'Params' spreadsheet."""
    row = 1
    while ss.getContents(f"A{row}") or ss.getContents(f"B{row}"):
        row += 1
    row += 1

    ss.set(f"A{row}", "=== Rev S1 2-Plate Sliding Gate Restrictor (PTFE Guides, Direct +Z Ch3 Pull) ===")
    row += 1

    s_params = [
        ("SlideStrokeMm", "Sliding Gate Position (0.0=Full Open, 19.5=Full Closed)", float(slide_stroke_mm), False, "0.0 mm = Full Open (~50% Ch1+Ch2 / ~64% Total); 19.5 mm (0.77\") = Full Closed"),
        ("MaxStrokeMm", "Total Linear Slide Stroke (OPEN -> CLOSED)", 19.50, False, "0.768 in linear pull along +Z (colinear w/ Ch3 firewall cable exit!)"),
        ("Div1HeightAboveFins", "Measured Baffle Divider 1 Height Above Fins", 48.76, False, "Caliper verified (1.92 in)"),
        ("Div2HeightAboveFins", "Measured Baffle Divider 2 Height Above Fins", 58.23, False, "Caliper verified (2.29 in)"),
        ("SlidePlateThick", "M1 Base & M2 Sliding Gate Thickness (1/8 in)", 3.175, False, "Stress-free flat 1/8\" 6061-T6 sheet — zero step-facing warp!"),
        ("SupportPlateThick", "M3 Front, M4 Rear Core & M5 DropTab Thickness (1/4 in)", 6.35, False, "1/4\" 6061-T6 flat bar/plate — bevels & R3.50 internal fillets!"),
        ("AngleLeg", "COTS 6061-T6 Extruded Angle Leg (1/2 in)", 12.70, False, "1/2\" x 1/2\" x 1/8\" 6061-T6 angle (3 straight cuts from 1-ft stick!)"),
        ("AngleThick", "COTS Extruded Angle Wall Thickness (1/8 in)", 3.175, False, "0.125\" wall + 0.125\"/0.250\" plates -> AN426AD4 flush solid rivets"),
        ("PTFEGap", "PTFE Bottom Flange Cushion Thickness (1/32 in)", 0.79, False, "500°F PTFE flanged sleeve bearing (1/4\" ID x 3/8\" OD) bottom flange"),
        ("PTFEBushOD", "PTFE Flanged Bushing Barrel OD (3/8 in)", 9.525, False, "Glides in 9.72 mm primary right slots & 10.50 mm floating left slots"),
        ("GuideSpacerLen", "Rigid #10 Al Inner Spacer Length (3/16 in)", 4.76, False, "McMaster 92510A641: torqued metal-to-metal -> 0.15 mm running clearance!"),
        ("SlotWidthZ", "Airflow Slot Opening Width (Z)", 18.00, False, "2 wide 18.0 mm rows (36.0 mm total open Z; >=1.5 mm seal overlap closed!)"),
        ("MountBoltPitchX", "Front Cylinder-Wall Bolt Pitch (3.000 in exact)", 76.20, False, "Ch1 @ X=47.50 mm, Ch2 @ X=123.70 mm (caliper verified!)"),
        ("MountEarBotThick", "Front Mounting Ear Stepped Thickness (3/32 in)", 2.38, False, "Clears 1.60 mm baffle tabs w/ 0.15 mm Z gap"),
        ("MountEarWidth", "Front Mounting Ear Width (X)", 16.00, False, "5.16 x 9.00 mm adjustment slots (+/-2.0 mm fit tolerance)"),
        ("AN3PivotDia", "AN3 (#10-32) Clearance Bore (#9 Drill)", 4.98, False, "#9 drill (0.196 in) for MS24694-S / AN3 fasteners"),
        ("ConduitOD", "PTFE-Lined Cable Conduit OD (1/4 in Adel)", 6.35, False, "MS21919WCJ4 high-temp Adel clamp @ exact (X=210.2, Y=+14.1, Z=87.5)"),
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
    """Extrude a rounded rectangle in the XZ plane along +Y (for crisp MR-1 airflow slots!)."""
    w = x1 - x0
    h = z1 - z0
    r = min(r, 0.45 * w, 0.45 * h)
    # 8 tangent points + 4 corner arcs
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


def _stadium_slot_y(cx, z_lo, z_hi, width_x, y_start, height_y):
    """Stadium slot along Z (for PTFE guide bushings riding in M2 Sliding_Gate_Plate)."""
    r = width_x / 2.0
    c1 = Part.makeCylinder(r, height_y, FreeCAD.Vector(cx, y_start, z_lo), FreeCAD.Vector(0, 1, 0))
    c2 = Part.makeCylinder(r, height_y, FreeCAD.Vector(cx, y_start, z_hi), FreeCAD.Vector(0, 1, 0))
    box = Part.makeBox(width_x, height_y, z_hi - z_lo, FreeCAD.Vector(cx - r, y_start, z_lo))
    return c1.multiFuse([c2, box])


def _slotted_hole_z(cx, cy, slot_len_x, dia, z_start, depth_z):
    r = dia / 2.0
    hs = max(0.0, (slot_len_x - dia) / 2.0)
    c1 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx - hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    c2 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx + hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    box = Part.makeBox(2.0 * hs, dia, depth_z, FreeCAD.Vector(cx - hs, cy - r, z_start))
    return c1.multiFuse([c2, box])


def _make_csk_hole(p_flush, dir_in, total_depth, r_hole=1.63, r_csk=2.90, csk_depth=1.10):
    u = FreeCAD.Vector(dir_in).normalize()
    cyl = Part.makeCylinder(r_hole, total_depth + 2.0, p_flush - u * 1.0, u)
    cone = Part.makeCone(r_csk + 0.5 * math.tan(math.radians(50.0)), r_hole, csk_depth + 0.5, p_flush - u * 0.5, u)
    return cyl.fuse(cone)


def _make_flush_rivet(p_flush, dir_to_shop, grip_len, d_rivet=3.175):
    u = FreeCAD.Vector(dir_to_shop).normalize()
    csk_depth = 1.07
    r_head = 2.84
    r_shank = d_rivet / 2.0
    head = Part.makeCone(r_head, r_shank, csk_depth, p_flush, u)
    shank = Part.makeCylinder(r_shank, grip_len - csk_depth + 0.05, p_flush + u * (csk_depth - 0.05), u)
    shop = Part.makeCylinder(d_rivet * 0.75, d_rivet * 0.50, p_flush + u * grip_len, u)
    return head.multiFuse([shank, shop])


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
    """Aviation AN310-3 / McMaster 91853A510 Castle Nut along Y (dir_turret=-1 points UP -Y)."""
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


def _make_loop_end_spring(p_start, p_end, coil_r=3.8, wire_r=0.75, n_turns=11):
    """McMaster 7749N198: 302 SS crossover-loop extension spring (0.30" OD x 1.25" L)."""
    vec = p_end.sub(p_start)
    L = vec.Length
    if L < 10.0:
        return Part.makeCylinder(coil_r, max(L, 1.0), p_start, vec)
    u = FreeCAD.Vector(vec).normalize()
    ref = FreeCAD.Vector(1, 0, 0) if abs(u.x) < 0.8 else FreeCAD.Vector(0, 1, 0)
    v = u.cross(ref).normalize()
    w = u.cross(v).normalize()
    loop_r = 3.4
    hook_len = 6.0
    body_len = L - 2.0 * hook_len
    n_pts = n_turns * 14 + 1
    pts = [
        p_start + u * (hook_len + (k / float(n_pts - 1)) * body_len)
        + v * (coil_r * math.cos((k / float(n_pts - 1)) * n_turns * 2.0 * math.pi))
        + w * (coil_r * math.sin((k / float(n_pts - 1)) * n_turns * 2.0 * math.pi))
        for k in range(n_pts)
    ]
    spine = Part.BSplineCurve()
    spine.interpolate(pts)
    wire = Part.Wire([spine.toShape()])
    t0 = spine.tangent(spine.FirstParameter)[0]
    prof = Part.Wire([Part.Circle(p_start + u * hook_len + v * coil_r, t0, wire_r).toShape()])
    try:
        coils = wire.makePipeShell([prof], True, True)
    except Exception:
        coils = Part.makeCylinder(coil_r, body_len, p_start + u * hook_len, u)
    # Front loop sits horizontally (around Y post); rear loop sits vertically (around X pin)
    loop1 = Part.makeTorus(loop_r, wire_r, p_start, FreeCAD.Vector(0, 1, 0))
    loop2 = Part.makeTorus(loop_r, wire_r, p_end, FreeCAD.Vector(1, 0, 0))
    return Part.makeCompound([coils, loop1, loop2])


def _make_adel_clamp_z_tang_negx(x_cable, y_cable, z_cable, cond_d=6.35, mount_dx=-11.5, width_z=12.7):
    """MS21919WCJ4 high-temp Adel clamp wrapping +Z cable with mounting tang extending -X (vertical Y bolt!)."""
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


def _bevel_plate(shape, axis_idx, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.50):
    """Apply clean MR-1 edge breaks, outer corner chamfers & R3.50 concave fillets before cutting holes."""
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
    min_len = 2.5 if axis_idx == 1 else 4.5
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


def build_sliding_restrictor_parts(p):
    """
    Build all Rev S1 2-Plate Sliding-Gate Restrictor solid parts at SlideStrokeMm in [0.0 .. 19.50 mm].
      - 0.00 mm = FULL OPEN (~50% Ch1+Ch2 open, ~64% total cooler w/ Ch3 open)
      - 19.50 mm = FULL CLOSED (100% Ch1+Ch2 closed w/ >= 1.5 mm seal overlap on every edge)
    """
    D_baffle = p["BaffleDepth"]            # 48.76 mm
    t_sheet = p["SheetThick"]              # 1.60 mm
    t_pl = p["SlidePlateThick"]            # 3.175 mm (1/8" M1 & M2)
    t_sup = p["SupportPlateThick"]         # 6.35 mm (1/4" M3, M4, M5)
    ang_leg = p["AngleLeg"]                # 12.70 mm (1/2")
    ang_t = p["AngleThick"]                # 3.175 mm (1/8")
    ptfe_gap = p["PTFEGap"]                # 0.79 mm (1/32" PTFE bottom flange)
    ptfe_od = p["PTFEBushOD"]              # 9.525 mm (3/8" PTFE barrel OD)
    sp_len = p["GuideSpacerLen"]           # 4.76 mm (3/16" rigid Al inner spacer)
    d_an3 = p["AN3PivotDia"]               # 4.98 mm (#9 drill)
    d_cond = p["ConduitOD"]                # 6.35 mm
    ear_w = p["MountEarWidth"]             # 16.00 mm
    t_ear_bot = p["MountEarBotThick"]      # 2.38 mm (3/32")
    dz = max(0.0, min(p["MaxStrokeMm"], float(p["SlideStrokeMm"])))

    # Key X envelope (covers Ch1 + Ch2; Ch3 holds ONLY the compact colinear cable + spring!)
    x_l = -t_sheet                         # -1.60 mm
    x_r = 173.85                           # +173.85 mm (clears canted Div2 @ 164.8 mm by 9.0 mm!)
    span_w = x_r - x_l                     # 175.45 mm (6.91")
    x_ch3_max = 220.00                     # Ch3 actuator ear right edge

    # Key Y elevation (sits cleanly 0.65 mm ABOVE 58.23 mm Divider 2 rim @ Y = -9.47 mm!)
    y_m1_bot = -10.125                     # Underside of M1 Fixed_Base_Plate
    y_m1_top = y_m1_bot - t_pl             # -13.300 mm (Top face of M1)
    y_m2_bot = y_m1_top - ptfe_gap         # -14.090 mm (Underside of M2 — rides on PTFE flanges!)
    y_m2_top = y_m2_bot - t_pl             # -17.265 mm (Top face of M2 — ONLY 7.8 mm above Div2!)
    y_sp_top = y_m1_top - sp_len           # -18.060 mm (Top of rigid 3/16" Al spacer -> 0.795 mm above M2 for 0.64 mm PTFE washer + 0.15 mm clearance!)

    # Key Z layout (between Baffle_FrontCylinderWall Z=0 and Baffle_FirewallWall Z=105.0):
    #   M3 Front_Mount_Plate starts at Z=1.75 mm -> clears all 1.60 mm baffle flange tabs by 0.15 mm AND needs ZERO Op2 vise flip!
    z_m3_0, z_m3_1 = 1.75, 1.75 + t_sup    # Front Mount Plate M3: Z = 1.75..8.10
    z_m4_0, z_m4_1 = 85.00, 85.00 + t_sup  # Rear Core Support M4: Z = 85.00..91.35 (centered dead on OilCooler_Core header 85..91!)
    z_m1_end = z_m4_1 + ang_leg - 0.55     # 103.50 mm (1.50 mm clear of Firewall Z=105.0!)

    # Airflow slots (2 wide 18.0 mm rows x 2 chambers = 4 big slots, R5.0 corners!)
    #   Row 1: Z = 21.50 .. 39.50 (18.0 mm — 0.70 mm clear of A1 @ 20.80!)
    #   Row 2: Z = 61.50 .. 79.50 (18.0 mm — 5.50 mm clear of M4 @ 85.00!)
    slot_x_ranges = [(13.50, 74.50), (83.50, 154.50)]  # Ch1 (61.0 mm) & Ch2 (71.0 mm), bridges Div1 @ 79.0!
    slot_z_ranges = [(21.50, 39.50), (61.50, 79.50)]

    # 4x AN3 + PTFE Guide Posts (Right Primary Rail @ X=165.0, Left Floating Rail @ X=5.5, Wheelbase = 52.0 mm!)
    guide_xs = [5.50, 165.00]
    guide_zs = [26.00, 78.00]

    # Exact Same PTFE_Bowden_Cable_Ref Exit & Colinear Return Spring Axis!
    x_cab = 210.20
    y_cab = 14.10
    z_adel = 92.50                         # Adel wraps +Z cable @ exact (X=210.20, Y=+14.10), Z=86.15..98.85 (6.15 mm clear of firewall!)
    x_adel_bolt = x_cab - 11.50            # 198.70 mm (Adel tang -X, vertical Y bolt!)
    z_spr_anchor = 7.50                    # Front fixed spring post on M1 Ch3 front ear (1.7 mm clear of Baffle_FrontCylinderWall!)

    # Rivet X locations along M3 front angles (A1a/A1b) & M4 rear angles (A2a/A2b) — 100% clear of all 3 baffles & tabs!
    riv_xs = [20.00, 62.00, 96.00, 124.00]
    z_a1_riv = z_m3_1 + 7.20               # 15.30 mm (center of A1 flat leg 8.10..20.80)
    z_a2_riv = z_m4_1 + 7.60               # 98.95 mm (center of A2 flat leg 91.35..104.05)

    # Exact 3.000" (76.20 mm) Front Mounting Bolts on Baffle_FrontCylinderWall!
    mount_xs = [47.50, 123.70]
    mount_y = 18.00

    parts = {}
    wire_solids = []

    # ------------------------------------------------------------------
    # 1. M1 Fixed_Base_Plate (1/8" 6061-T6, XZ plane @ Y = -13.30..-10.125)
    # ------------------------------------------------------------------
    m1_main = Part.makeBox(span_w, t_pl, z_m1_end, FreeCAD.Vector(x_l, y_m1_top, 0.0))
    # Ch3 front spring-anchor ear (Z=0..18) & rear Adel-clamp ear (Z=82..103.5) w/ wide-open 64 mm Ch3 slot between!
    m1_ch3_f = Part.makeBox(x_ch3_max - x_r, t_pl, 18.00, FreeCAD.Vector(x_r, y_m1_top, 0.0))
    m1_ch3_r = Part.makeBox(x_ch3_max - x_r, t_pl, z_m1_end - 82.00, FreeCAD.Vector(x_r, y_m1_top, 82.00))
    m1 = m1_main.multiFuse([m1_ch3_f, m1_ch3_r])
    m1 = _bevel_plate(m1, axis_idx=1, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.40)

    # Cut 4 wide airflow slots
    for (sx0, sx1) in slot_x_ranges:
        for (sz0, sz1) in slot_z_ranges:
            m1 = m1.cut(_rounded_rect_prism_y(sx0, sz0, sx1, sz1, 5.0, y_m1_top - 1.5, t_pl + 3.0))

    # Cut 4x #9 + bottom 100° csk holes for fixed AN3 PTFE guide posts (flush underside clears A1/M4!)
    for gx in guide_xs:
        for gz in guide_zs:
            m1 = m1.cut(Part.makeCylinder(d_an3 / 2.0, t_pl + 3.0, FreeCAD.Vector(gx, y_m1_top - 1.5, gz), FreeCAD.Vector(0, 1, 0)))
            m1 = m1.cut(Part.makeCone(4.80, d_an3 / 2.0, 2.35, FreeCAD.Vector(gx, y_m1_bot + 0.05, gz), FreeCAD.Vector(0, -1, 0)))

    # Cut 2x #9 holes on Ch3 ears (Front Spring Post @ (210.2, 5.5) & Rear Adel Standoff @ (198.7, 87.5))
    for (hx, hz) in [(x_cab, z_spr_anchor), (x_adel_bolt, z_adel)]:
        m1 = m1.cut(Part.makeCylinder(d_an3 / 2.0, t_pl + 3.0, FreeCAD.Vector(hx, y_m1_top - 1.5, hz), FreeCAD.Vector(0, 1, 0)))

    # Cut 8x #30 top-flush 100° csk rivet holes for A1 (front) & A2 (rear) angles (top flush so M2 glides cleanly over!)
    for rx in riv_xs:
        for rz in (z_a1_riv, z_a2_riv):
            m1 = m1.cut(_make_csk_hole(FreeCAD.Vector(rx, y_m1_top, rz), FreeCAD.Vector(0, 1, 0), t_pl))
    parts["Fixed_Base_Plate"] = (m1, (0.24, 0.50, 0.78), ("X", 90))

    # ------------------------------------------------------------------
    # 2. M2 Sliding_Gate_Plate (1/8" 6061-T6, XZ plane @ Y = -17.265..-14.090)
    # ------------------------------------------------------------------
    m2_z0_loc, m2_z1_loc = 0.00, 83.50
    m2_main = Part.makeBox(span_w, t_pl, m2_z1_loc - m2_z0_loc, FreeCAD.Vector(x_l, y_m2_top, m2_z0_loc))
    # Ch3 actuator tab extending to X=214.0 over Z_local = 34.0..59.5 (25.5 mm wide, always inside M1's 64 mm Ch3 cutout!)
    m2_ch3_ear = Part.makeBox(214.00 - x_r, t_pl, 25.50, FreeCAD.Vector(x_r, y_m2_top, 34.00))
    m2 = m2_main.fuse(m2_ch3_ear)
    m2 = _bevel_plate(m2, axis_idx=1, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.40)

    # Cut 4 matching airflow slots (100% aligned w/ M1 at dz=0!)
    for (sx0, sx1) in slot_x_ranges:
        for (sz0, sz1) in slot_z_ranges:
            m2 = m2.cut(_rounded_rect_prism_y(sx0, sz0, sx1, sz1, 5.0, y_m2_top - 1.5, t_pl + 3.0))

    # Cut 4x PTFE guide slots along Z:
    #   Right primary rail (X=165.0): precision 9.72 mm width (+0.10 mm/side on Ø9.525 PTFE bushing -> zero rack!)
    #   Left floating rail (X=5.5):   10.50 mm width (+0.49 mm/side lateral float -> zero thermal over-constraint!)
    for idx_g, gx in enumerate(guide_xs):
        sw = 9.72 if idx_g == 1 else 10.50
        for gz in guide_zs:
            m2 = m2.cut(_stadium_slot_y(gx, gz - p["MaxStrokeMm"], gz, sw, y_m2_top - 1.5, t_pl + 3.0))

    # Cut 2x #30 top-flush 100° csk rivet holes on M2 Ch3 ear for A3 angle holding M5 DropTab!
    x_m5_in = 201.00
    x_m5_out = x_m5_in + t_sup             # 207.35 mm
    x_a3_riv = x_m5_in - 8.00              # 193.00 mm (center of A3 horizontal leg 188.3..201.0!)
    z_a3_rivs = [40.00, 53.50]             # 13.5 mm pitch (4.25D), 6.0 mm edge dist!
    for rz in z_a3_rivs:
        m2 = m2.cut(_make_csk_hole(FreeCAD.Vector(x_a3_riv, y_m2_top, rz), FreeCAD.Vector(0, 1, 0), t_pl))

    # Save unshifted M2 copy for flat STL/CAM, then translate live M2 by +dz along +Z!
    parts["_Sliding_Gate_Zero_STL"] = (m2.copy(), (0.90, 0.42, 0.12), ("X", 90))
    m2_live = m2.copy()
    m2_live.translate(FreeCAD.Vector(0.0, 0.0, dz))
    parts["Sliding_Gate_Plate"] = (m2_live, (0.90, 0.42, 0.12), ("X", 90))

    # ------------------------------------------------------------------
    # 3. M3 Front_Mount_Plate (1/4" 6061-T6, XY plane @ Z=1.75..8.10)
    #    Sits flush at Z=1.75 (0.15 mm clear of all 1.60 mm baffle tabs -> ZERO Op2 vise flip!),
    #    ends at X=134.0 (clear of canted Divider 2), & bolts to exact 3.000" (76.20 mm) front baffle holes!
    # ------------------------------------------------------------------
    m3_bridge = Part.makeBox(132.00, 8.625, t_sup, FreeCAD.Vector(2.00, y_m1_bot, z_m3_0))  # X=2..134, Y=-10.125..-1.50
    m3_ch1_b = Part.makeBox(73.00, 14.50, t_sup, FreeCAD.Vector(2.00, y_m1_bot, z_m3_0))    # X=2..75 inside Ch1
    m3_ch2_b = Part.makeBox(51.00, 14.50, t_sup, FreeCAD.Vector(83.00, y_m1_bot, z_m3_0))   # X=83..134 inside Ch2
    m3 = m3_bridge.multiFuse([m3_ch1_b, m3_ch2_b])
    m3 = _bevel_plate(m3, axis_idx=2, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.60)
    # 2 stepped 2.38 mm (3/32") mounting ears flush on front Z=1.75..4.13 (1-side step-face only!) @ X=47.50 & 123.70!
    z_bot_ear = z_m3_0                     # 1.75 mm -> flush front face, ZERO Op2 flip!
    for mx in mount_xs:
        ear = Part.makeBox(ear_w, (mount_y + 10.0) - (y_m1_bot + 11.50), t_ear_bot,
                           FreeCAD.Vector(mx - ear_w / 2.0, y_m1_bot + 11.50, z_bot_ear))
        ear = _bevel_plate(ear, axis_idx=2, corner_chamfer=1.50, inner_fillet=0.0, edge_bevel=0.40)
        ear = ear.cut(_slotted_hole_z(mx, mount_y, 9.0, 5.16, z_bot_ear - 2.0, t_ear_bot + 4.0))
        m3 = m3.fuse(ear)
    y_a1_riv = y_m1_bot + 8.00             # -2.125 mm (center of A1 vertical leg -10.125..+2.575)
    for rx in riv_xs:
        m3 = m3.cut(_make_csk_hole(FreeCAD.Vector(rx, y_a1_riv, z_m3_0), FreeCAD.Vector(0, 0, 1), t_sup))
    parts["Front_Mount_Plate"] = (m3, (0.20, 0.45, 0.72), None)

    # ------------------------------------------------------------------
    # 4. M4 Rear_CoreSupport_Plate (1/4" 6061-T6, XY plane @ Z=85.00..91.35)
    #    Clears LeftOuter (X>=2.0), Divider1 (8.0 mm notch below Y=-1.5) & Divider2 (X<=149.0),
    #    and drops down to rest flush on OilCooler_Core @ Y=+48.76 mm!
    # ------------------------------------------------------------------
    m4_bridge = Part.makeBox(147.00, 8.625, t_sup, FreeCAD.Vector(2.00, y_m1_bot, z_m4_0))
    m4_ch1 = Part.makeBox(73.00, D_baffle - y_m1_bot, t_sup, FreeCAD.Vector(2.00, y_m1_bot, z_m4_0))
    m4_ch2 = Part.makeBox(66.00, D_baffle - y_m1_bot, t_sup, FreeCAD.Vector(83.00, y_m1_bot, z_m4_0))
    m4 = m4_bridge.multiFuse([m4_ch1, m4_ch2])
    m4 = _bevel_plate(m4, axis_idx=2, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.60)
    for rx in riv_xs:
        m4 = m4.cut(_make_csk_hole(FreeCAD.Vector(rx, y_a1_riv, z_m4_0), FreeCAD.Vector(0, 0, 1), t_sup))
    parts["Rear_CoreSupport_Plate"] = (m4, (0.20, 0.45, 0.72), None)

    # ------------------------------------------------------------------
    # 5. M5 Ch3_Cable_Pull_DropTab (1/4" 6061-T6, YZ plane @ X=201.00..207.35)
    #    Hangs from M2 Ch3 ear down to Y=+14.10 mm for DIRECT colinear cable swivel + return spring!
    # ------------------------------------------------------------------
    m5_z0_loc, m5_z1_loc = 34.00, 59.50    # 25.5 mm wide in Z (13.0 mm hole spacing -> generous nut clearance!)
    m5_y_bot = y_cab + 7.50                # +21.60 mm (7.5 mm below cable axis)
    m5 = Part.makeBox(t_sup, m5_y_bot - y_m2_bot, m5_z1_loc - m5_z0_loc, FreeCAD.Vector(x_m5_in, y_m2_bot, m5_z0_loc))
    m5 = _bevel_plate(m5, axis_idx=0, corner_chamfer=1.50, inner_fillet=0.0, edge_bevel=0.60)
    # 2x #30 rivet holes on +X face for A3 angle (y = y_m2_bot + 8.0 = -6.09 mm)
    y_a3_riv = y_m2_bot + 8.00
    for rz in z_a3_rivs:
        m5 = m5.cut(_make_csk_hole(FreeCAD.Vector(x_m5_out, y_a3_riv, rz), FreeCAD.Vector(-1, 0, 0), t_sup))
    # 2x #9 holes @ Y=+14.10: Front Spring Pin (Z_loc=40.50) & Rear Cable Swivel B6 (Z_loc=53.50)!
    z_m5_spr_loc = 40.50
    z_m5_cab_loc = 53.50
    for hz in (z_m5_spr_loc, z_m5_cab_loc):
        m5 = m5.cut(Part.makeCylinder(d_an3 / 2.0, t_sup + 4.0, FreeCAD.Vector(x_m5_in - 2.0, y_cab, hz), FreeCAD.Vector(1, 0, 0)))

    parts["_Ch3_DropTab_Zero_STL"] = (m5.copy(), (0.85, 0.30, 0.10), ("Y", 90))
    m5_live = m5.copy()
    m5_live.translate(FreeCAD.Vector(0.0, 0.0, dz))
    parts["Ch3_Cable_Pull_DropTab"] = (m5_live, (0.85, 0.30, 0.10), ("Y", 90))

    # ------------------------------------------------------------------
    # 6. M6 COTS 1/2" x 1/2" x 1/8" 6061-T6 Angle Brackets (5 Short Cuts from 1-ft Stick!) + 20x AN426AD4 Rivets!
    #    Split cleanly into Ch1 (X=10..72) & Ch2 (X=86..146) segments so ZERO angle touches Divider 1 or Divider 2!
    # ------------------------------------------------------------------
    def _make_angle_x(x0, length_x, y_top, z_heel, sgn_z, r_xs, y_rv, z_rv):
        zh0 = z_heel if sgn_z > 0 else (z_heel - ang_leg)
        zv0 = z_heel if sgn_z > 0 else (z_heel - ang_t)
        lh = Part.makeBox(length_x, ang_t, ang_leg, FreeCAD.Vector(x0, y_top, zh0))
        lv = Part.makeBox(length_x, ang_leg, ang_t, FreeCAD.Vector(x0, y_top, zv0))
        a = lh.fuse(lv)
        for rx in r_xs:
            if x0 < rx < x0 + length_x:
                a = a.cut(Part.makeCylinder(1.63, ang_t + 4.0, FreeCAD.Vector(rx, y_top - 2.0, z_rv), FreeCAD.Vector(0, 1, 0)))
                a = a.cut(Part.makeCylinder(1.63, ang_t + 4.0, FreeCAD.Vector(rx, y_rv, zv0 - 2.0), FreeCAD.Vector(0, 0, 1)))
        return a

    a1_ch1 = _make_angle_x(10.0, 62.0, y_m1_bot, z_m3_1, +1, riv_xs, y_a1_riv, z_a1_riv)
    a1_ch2 = _make_angle_x(86.0, 46.0, y_m1_bot, z_m3_1, +1, riv_xs, y_a1_riv, z_a1_riv)
    a2_ch1 = _make_angle_x(10.0, 62.0, y_m1_bot, z_m4_1, +1, riv_xs, y_a1_riv, z_a2_riv)
    a2_ch2 = _make_angle_x(86.0, 46.0, y_m1_bot, z_m4_1, +1, riv_xs, y_a1_riv, z_a2_riv)

    # A3: 25.5 mm length of same 1/2" angle joining M2 underside to M5 inboard (-X) face!
    a3_h = Part.makeBox(ang_leg, ang_t, m5_z1_loc - m5_z0_loc, FreeCAD.Vector(x_m5_in - ang_leg, y_m2_bot, m5_z0_loc))
    a3_v = Part.makeBox(ang_t, ang_leg, m5_z1_loc - m5_z0_loc, FreeCAD.Vector(x_m5_in - ang_t, y_m2_bot, m5_z0_loc))
    a3 = a3_h.fuse(a3_v)
    for rz in z_a3_rivs:
        a3 = a3.cut(Part.makeCylinder(1.63, ang_t + 4.0, FreeCAD.Vector(x_a3_riv, y_m2_bot - 2.0, rz), FreeCAD.Vector(0, 1, 0)))
        a3 = a3.cut(Part.makeCylinder(1.63, ang_t + 4.0, FreeCAD.Vector(x_m5_in - ang_t - 2.0, y_a3_riv, rz), FreeCAD.Vector(1, 0, 0)))
    a3_live = a3.copy()
    a3_live.translate(FreeCAD.Vector(0.0, 0.0, dz))
    parts["Angle_Brackets_6061_5x"] = (Part.makeCompound([a1_ch1, a1_ch2, a2_ch1, a2_ch2, a3_live]), (0.36, 0.62, 0.86), None)

    rivs = []
    for rx in riv_xs:
        # M1-to-A1 & M1-to-A2 (grip = 1/8" + 1/8" = 6.35 mm -> AN426AD4-7!)
        rivs.append(_make_flush_rivet(FreeCAD.Vector(rx, y_m1_top, z_a1_riv), FreeCAD.Vector(0, 1, 0), t_pl + ang_t))
        rivs.append(_make_flush_rivet(FreeCAD.Vector(rx, y_m1_top, z_a2_riv), FreeCAD.Vector(0, 1, 0), t_pl + ang_t))
        # M3-to-A1 & M4-to-A2 (grip = 1/4" + 1/8" = 9.525 mm -> AN426AD4-9!)
        rivs.append(_make_flush_rivet(FreeCAD.Vector(rx, y_a1_riv, z_m3_0), FreeCAD.Vector(0, 0, 1), t_sup + ang_t))
        rivs.append(_make_flush_rivet(FreeCAD.Vector(rx, y_a1_riv, z_m4_0), FreeCAD.Vector(0, 0, 1), t_sup + ang_t))
    for rz in z_a3_rivs:
        rivs.append(_make_flush_rivet(FreeCAD.Vector(x_a3_riv, y_m2_top, rz + dz), FreeCAD.Vector(0, 1, 0), t_pl + ang_t))
        rivs.append(_make_flush_rivet(FreeCAD.Vector(x_m5_out, y_a3_riv, rz + dz), FreeCAD.Vector(-1, 0, 0), t_sup + ang_t))
    parts["Solid_Rivets_AN426AD4_20x"] = (Part.makeCompound(rivs), (0.76, 0.78, 0.82), None)

    # ------------------------------------------------------------------
    # 7. B2 4x 500°F PTFE Flanged Slide Bushings + 4x PTFE Top Washers (ZERO Galling!)
    #    + B3 4x Rigid 3/16" Al Spacers + Flush MS24694-S Screws + AN310-3 Castle Nuts!
    # ------------------------------------------------------------------
    ptfe_solids = []
    guide_hw = []
    for gx in guide_xs:
        for gz in guide_zs:
            # PTFE flanged bushing (1/4" ID x 3/8" OD barrel + 1/2" OD x 1/32" flange under M2!)
            fl = Part.makeCylinder(6.35, ptfe_gap, FreeCAD.Vector(gx, y_m2_bot, gz), FreeCAD.Vector(0, 1, 0))
            bar = Part.makeCylinder(ptfe_od / 2.0, t_pl, FreeCAD.Vector(gx, y_m2_top, gz), FreeCAD.Vector(0, 1, 0))
            bush = fl.fuse(bar).cut(Part.makeCylinder(3.25, t_pl + ptfe_gap + 2.0, FreeCAD.Vector(gx, y_m2_top - 1.0, gz), FreeCAD.Vector(0, 1, 0)))
            # Top 0.64 mm (0.025") PTFE washer between M2 top and SS washer
            w_ptfe = Part.makeCylinder(6.35, 0.64, FreeCAD.Vector(gx, y_m2_top - 0.68, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(3.25, 2.0, FreeCAD.Vector(gx, y_m2_top - 1.5, gz), FreeCAD.Vector(0, 1, 0))
            )
            ptfe_solids.extend([bush, w_ptfe])

            # Rigid 3/16" (4.76 mm) #10 Al inner spacer (1/4" OD = 3.175 R) torqued solid between M1 & top SS washer!
            sp = Part.makeCylinder(3.175, sp_len, FreeCAD.Vector(gx, y_sp_top, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(2.48, sp_len + 2.0, FreeCAD.Vector(gx, y_sp_top - 1.0, gz), FreeCAD.Vector(0, 1, 0))
            )
            # Flush 100° MS24694-S #10-32 screw from underside (+Y) of M1 going UP (-Y) flush w/ castle nut turret!
            hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(gx, y_m1_bot, gz), FreeCAD.Vector(0, -1, 0))
            sh = Part.makeCylinder(2.38, t_pl + sp_len + 0.80 + 6.35 - 2.00, FreeCAD.Vector(gx, y_m1_bot - 2.25, gz), FreeCAD.Vector(0, -1, 0))
            # Top AN960C10 SS flat washer + AN310-3 Castle Nut (turret UP -Y)!
            w_ss = Part.makeCylinder(5.55, 0.80, FreeCAD.Vector(gx, y_sp_top - 0.80, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(2.50, 2.0, FreeCAD.Vector(gx, y_sp_top - 1.5, gz), FreeCAD.Vector(0, 1, 0))
            )
            cn = _make_castle_nut_y(gx, y_sp_top - 0.80 - 6.35, gz, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=-1)
            guide_hw.extend([sp, hd.fuse(sh), w_ss, cn])

    # Pair-wire left two castle nuts & right two castle nuts!
    for gx in guide_xs:
        wire_solids.append(_make_safety_wire(
            FreeCAD.Vector(gx, y_sp_top - 5.5, guide_zs[0]),
            FreeCAD.Vector(gx, y_sp_top - 5.5, guide_zs[1]),
        ))

    parts["PTFE_Slide_Bushings_Washers_4x"] = (Part.makeCompound(ptfe_solids), (0.96, 0.96, 0.98), None)
    parts["Guide_Posts_Spacers_CastleNuts_4x"] = (Part.makeCompound(guide_hw), (0.50, 0.53, 0.57), None)

    # ------------------------------------------------------------------
    # 8. B4 Adel Clamp (EXACT Same Exit: X=210.20, Y=+14.10, Z=87.50) + B5 Wire Swivel + B6 Bowden Cable!
    # ------------------------------------------------------------------
    adel = _make_adel_clamp_z_tang_negx(x_cab, y_cab, z_adel, cond_d=d_cond, mount_dx=-11.5)
    parts["COTS_Adel_Clamp_MS21919WCJ4"] = (adel, (0.20, 0.48, 0.82), None)

    ch3_hw = []
    # Vertical Adel standoff from M1 rear Ch3 ear (Y=-10.125) down to Adel tang (Y=+13.00): 23.1 mm (~15/16" Al standoff!)
    adel_sp_len = (y_cab - 1.10) - y_m1_bot
    adel_sp = Part.makeCylinder(4.76, adel_sp_len, FreeCAD.Vector(x_adel_bolt, y_m1_bot, z_adel), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, adel_sp_len + 2.0, FreeCAD.Vector(x_adel_bolt, y_m1_bot - 1.0, z_adel), FreeCAD.Vector(0, 1, 0))
    )
    adel_b_hd = _make_hex_prism_axis(FreeCAD.Vector(x_adel_bolt, y_m1_top - 3.18, z_adel), 1, flats=9.52, thick=3.18)
    adel_b_sh = Part.makeCylinder(2.38, t_pl + adel_sp_len + 2.2 + 7.5, FreeCAD.Vector(x_adel_bolt, y_m1_top, z_adel), FreeCAD.Vector(0, 1, 0))
    adel_cn = _make_castle_nut_y(x_adel_bolt, y_cab + 1.15, z_adel, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=+1)
    ch3_hw.extend([adel_sp, adel_b_hd.fuse(adel_b_sh), adel_cn])

    # B5 Piper Cable Wire Swivel (05-15090) on M5 DropTab rear hole (wire center dead at X=210.20, Y=+14.10!)
    z_swiv = z_m5_cab_loc + dz
    sw_sh = Part.makeCylinder(2.38, 12.0, FreeCAD.Vector(x_m5_in - 4.3, y_cab, z_swiv), FreeCAD.Vector(1, 0, 0))
    sw_body = Part.makeCylinder(4.2, 5.6, FreeCAD.Vector(x_cab - 2.8, y_cab, z_swiv), FreeCAD.Vector(1, 0, 0))
    sw_cn = _make_castle_nut_x(x_m5_in - 4.10, y_cab, z_swiv, flats=9.52, total_x=4.0, slot_depth=1.6, dir_turret=-1)
    ch3_hw.extend([sw_sh.fuse(sw_body), sw_cn])
    parts["Adel_Swivel_AN3_Hardware"] = (Part.makeCompound(ch3_hw), (0.46, 0.49, 0.54), None)

    # B6 PTFE_Bowden_Cable_Ref (100% IDENTICAL exit location & straight +Z path through Ch3 firewall hole!)
    inner_wire = Part.makeCylinder(0.85, max(1.0, (z_adel - 6.4) - (z_swiv + 4.4)),
                                   FreeCAD.Vector(x_cab, y_cab, z_swiv + 4.4), FreeCAD.Vector(0, 0, 1))
    jacket = Part.makeCylinder(d_cond / 2.0, 58.0, FreeCAD.Vector(x_cab, y_cab, z_adel - 6.4), FreeCAD.Vector(0, 0, 1))
    parts["PTFE_Bowden_Cable_Ref"] = (Part.makeCompound([inner_wire, jacket]), (0.16, 0.16, 0.18), None)

    # ------------------------------------------------------------------
    # 9. B7 302 SS Colinear Fail-Safe Return Spring (McMaster 7749N198)
    #    Pulls straight in -Z along (X=210.20, Y=+14.10): L = 33.0 mm (1.30") OPEN -> 52.5 mm (2.07") CLOSED!
    # ------------------------------------------------------------------
    z_spr_mov = z_m5_spr_loc + dz
    p_spr_fix = FreeCAD.Vector(x_cab, y_cab, z_spr_anchor)
    p_spr_mov = FreeCAD.Vector(x_cab, y_cab, z_spr_mov)
    parts["FailSafe_Return_Spring"] = (_make_loop_end_spring(p_spr_fix, p_spr_mov, coil_r=3.8, wire_r=0.75, n_turns=11), (0.88, 0.78, 0.25), None)

    spr_hw = []
    # Front fixed spring post dropping vertically from M1 Ch3 front ear (Y=-10.125) down to Y=+14.10!
    spr_sp_len = (y_cab - 1.50) - y_m1_bot  # 22.7 mm (~7/8" Al standoff!)
    spr_sp = Part.makeCylinder(4.76, spr_sp_len, FreeCAD.Vector(x_cab, y_m1_bot, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, spr_sp_len + 2.0, FreeCAD.Vector(x_cab, y_m1_bot - 1.0, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    spr_hd = _make_hex_prism_axis(FreeCAD.Vector(x_cab, y_m1_top - 3.18, z_spr_anchor), 1, flats=9.52, thick=3.18)
    spr_sh = Part.makeCylinder(2.38, t_pl + spr_sp_len + 10.5, FreeCAD.Vector(x_cab, y_m1_top, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    spr_w = Part.makeCylinder(5.8, 0.8, FreeCAD.Vector(x_cab, y_cab + 1.5, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_cab, y_cab + 1.0, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    spr_cn = _make_castle_nut_y(x_cab, y_cab + 2.35, z_spr_anchor, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=+1)

    # Moving spring pin on M5 DropTab front hole (extends +X to X=210.20, Y=+14.10!)
    mp_hd = _make_hex_prism_axis(FreeCAD.Vector(x_m5_in - 3.18, y_cab, z_spr_mov), 0, flats=9.52, thick=3.18)
    mp_sh = Part.makeCylinder(2.38, t_sup + 11.5, FreeCAD.Vector(x_m5_in, y_cab, z_spr_mov), FreeCAD.Vector(1, 0, 0))
    mp_sp = Part.makeCylinder(4.76, 1.35, FreeCAD.Vector(x_m5_out + 0.05, y_cab, z_spr_mov), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 3.0, FreeCAD.Vector(x_m5_out - 0.5, y_cab, z_spr_mov), FreeCAD.Vector(1, 0, 0))
    )
    mp_w = Part.makeCylinder(5.8, 0.8, FreeCAD.Vector(x_cab + 1.5, y_cab, z_spr_mov), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_cab + 1.0, y_cab, z_spr_mov), FreeCAD.Vector(1, 0, 0))
    )
    mp_cn = _make_castle_nut_x(x_cab + 2.35, y_cab, z_spr_mov, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
    spr_hw.extend([spr_sp, spr_hd.fuse(spr_sh), spr_w, spr_cn, mp_hd.fuse(mp_sh), mp_sp, mp_w, mp_cn])
    parts["Spring_AN3_CastleNuts_2x"] = (Part.makeCompound(spr_hw), (0.48, 0.50, 0.54), None)

    parts["Safety_Wire_MS20995C32_Ref"] = (Part.makeCompound([w for w in wire_solids if w is not None]), (0.85, 0.18, 0.18), None)
    return parts


def build_cooler_reference(doc, p):
    """Build identical caliper-calibrated TSIO-360 Oil Cooler & 3-Chamber Baffle reference (3.000" bolt pitch!)."""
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
    """EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE AUDIT across 9 stroke positions (0.0 .. 19.5 mm)!"""
    print("\n=== Rev S1 SLIDING-PLATE EXHAUSTIVE ALL-PAIRS 3D BOOLEAN AUDIT (0.0 .. 19.5 mm) ===")
    cooler_objs = [(o.Name, o.Shape) for o in cooler_assy.Group]
    allowed_passthrough = {("PTFE_Bowden_Cable_Ref", "Baffle_TopDeck")}

    all_ok = True
    min_y_overall = 0.0
    max_z_gate = 0.0

    for frac in [0.0, 0.125, 0.25, 0.375, 0.50, 0.625, 0.75, 0.875, 1.0]:
        dz = frac * p_base["MaxStrokeMm"]
        p_test = dict(p_base)
        p_test["SlideStrokeMm"] = dz
        rparts = build_sliding_restrictor_parts(p_test)
        skip = {"Safety_Wire_MS20995C32_Ref", "_Sliding_Gate_Zero_STL", "_Ch3_DropTab_Zero_STL"}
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
        max_z_gate = max(max_z_gate, rparts["Sliding_Gate_Plate"][0].BoundBox.ZMax)

        d_m1_m2 = rparts["Fixed_Base_Plate"][0].distToShape(rparts["Sliding_Gate_Plate"][0])[0]
        d_m5_m1 = rparts["Ch3_Cable_Pull_DropTab"][0].distToShape(rparts["Fixed_Base_Plate"][0])[0]
        d_m5_adel = rparts["Ch3_Cable_Pull_DropTab"][0].distToShape(rparts["COTS_Adel_Clamp_MS21919WCJ4"][0])[0]
        ok = (len(clashes) == 0 and d_m1_m2 >= 0.75 and d_m5_m1 >= 2.5 and d_m5_adel >= 6.0)
        all_ok = all_ok and ok
        print(
            f"  dz={dz:5.2f} mm ({frac*100:5.1f}%) | CLASHES={len(clashes)} | M1-M2_PTFE_gap={d_m1_m2:.2f} "
            f"M5-M1={d_m5_m1:5.2f} M5-Adel={d_m5_adel:5.2f} | PASS={ok}"
        )
        for vol, a, b in clashes:
            print(f"    !! CLASH vol={vol:.2f} mm^3: {a} <-> {b}")

    fw_clr = 105.0 - max_z_gate
    h_above_div2 = -9.47 - min_y_overall
    print(f"  Max Sliding Gate Z = {max_z_gate:.2f} mm -> Clearance to Firewall (105.0 mm) = {fw_clr:.2f} mm")
    print(f"  ULTRA-SLIM Peak Height YMin = {min_y_overall:.2f} mm (ONLY {h_above_div2:.2f} mm / {h_above_div2/25.4:.2f}\" above Div2 rim!)")
    assert all_ok and fw_clr >= 1.5 and min_y_overall >= -26.0, f"Rev S1 audit FAILED! clashes/clearance!"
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
        "SlidePlateThick", "SupportPlateThick", "AngleLeg", "AngleThick",
        "PTFEGap", "PTFEBushOD", "GuideSpacerLen", "SlotWidthZ",
        "MountBoltPitchX", "MountEarBotThick", "MountEarWidth", "AN3PivotDia", "ConduitOD",
    ]
    p = {k: _p(ss, k) for k in all_keys}
    p["SlideStrokeMm"] = slide_stroke_mm

    cooler_assy = build_cooler_reference(doc, p)

    restr_assy = doc.addObject("App::Part", "Sliding_Plate_Restrictor_Assembly")
    restr_assy.Label = "Sliding_Plate_Restrictor_RevS1"
    rparts = build_sliding_restrictor_parts(p)
    for name, (shape, color, _) in rparts.items():
        if name.startswith("_"):
            continue
        cooler_mod._add_part_feature(doc, restr_assy, name, name, shape, color)
    doc.recompute()

    check_all_pairs_stroke_sweep(p, cooler_assy)

    print("\n=== Rev S1 Sliding-Plate Part Verification ===")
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

        print(f"\nSaved FreeCAD doc:     {fcstd_path}")
        print(f"Exported Full STEP:    {full_step}")
        print(f"Exported CNC STEP:     {cnc_step}")
        print(f"Exported 5 print STLs: {stl_dir}/")

    if FreeCAD.GuiUp:
        try:
            import FreeCADGui
            v = FreeCADGui.ActiveDocument.ActiveView
            v.viewIsometric()
            v.fitAll()
        except Exception:
            pass
    return doc, cooler_assy, restr_assy


if __name__ == "__main__":
    build_complete_sliding_system(slide_stroke_mm=9.75)
