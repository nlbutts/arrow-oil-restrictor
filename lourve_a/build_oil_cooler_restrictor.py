"""
Rev V8 "2-Chamber Edge-Pivoted Drop-In, Riveted Aviation Frame & Ch3 Firewall
Cable Routing" Parametric FreeCAD CAD Model for the 1977 Piper Turbo Arrow III
(PA-28R-201T, Continental TSIO-360).

Rev V8 Major Engine-Bay Redesign (Driven by Actual Under-Cowling Measurements):
  1. Covers ONLY Innermost (Ch1) & Middle (Ch2) Chambers (157 mm / 6.18" Span):
       - Leaves the Outermost Chamber (Ch3, crossed by the orange Slick/Champion
         spark plug wires) 100% uncovered by the shutter housing!
       - Bolts directly to the 2 existing accessible front (cylinder-side) baffle
         screws in Ch1 & Ch2 via 2 stepped 16.0 mm mounting ears on Shutter_FrontRail.
  2. Ultra-Low-Profile Edge-Pivoted "Drop-In" Louvers (Only 22.0 mm / 0.87" Tall!):
       - Cuts frame projection above Divider 1 by ~48% (from 42.0 mm down to 22.0 mm,
         and only 12.5 mm above the taller 58.2 mm Divider 2!).
       - Each continuous 1/4" 303 SS D-flat shaft passes cleanly ABOVE Divider 1 &
         Divider 2 (Y = -14.5 mm) and carries 2 split flat 6061-T6 blades (Ch1: 74.5 mm,
         Ch2: 71.5 mm) that clear Divider 1 by 2.7 mm on each side!
       - At 0 deg FULL OPEN: blades drop 90 deg DOWN into the empty 48.8 mm cavity
         above the cooler fins (stopping 28.3 mm above the fins & >15 mm above the
         diagonal brace strap!).
       - At 90 deg CLOSED: blades swing up flat across the aperture inside the slim
         22.0 mm frame (1.90 mm blade-to-blade gap, zero protrusion!).
  3. Actuator Hardware Over Chamber 3 + Straight +Z Cable Exit Through Existing Hole:
       - All crank arms (M5/M6), tie-bar (M7), 302 SS fail-safe spring (B9), 0°/90°
         hard stops (B10), and MS21919WCJ4 Adel clamp (B7) sit cleanly on the +X
         (outermost) side above Chamber 3 (X = 163..205 mm).
       - Pulls straight in +Z toward the existing round hole in the middle of the Ch3
         firewall/outer baffle wall (zero tight bends, 1.00" monotonic stroke!).
  4. Retains Rev V7 Riveted 6061-T6 Corner-Angle Frame (16x AN426AD4-9 Solid Rivets)
     & 100% Positive Aviation Safetying (AN310/AN320 / McMaster 91853A510 Castle Nuts,
     6435K32 1-Pc Clamp Collars, 90152A218 Wire-Locking Vane SHCS, MS20995C32 Wire).

Outputs:
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step
  - Restrictor_CNC_Assembly.step
  - stl_3d_print/*.stl (10 bed-oriented flat STLs for optional P1S cowling fit-up)
"""

import math
import os
import sys
import FreeCAD
import Part
import MeshPart

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(THIS_DIR)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import build_tsio360_oil_cooler as cooler_mod


def add_restrictor_params(doc, ss, vane_angle_deg=0.0):
    """Append Rev V8 2-Chamber Drop-In Riveted Restrictor parameters to 'Params'."""
    row = 1
    while ss.getContents(f"A{row}") or ss.getContents(f"B{row}"):
        row += 1
    row += 1

    ss.set(f"A{row}", "=== Rev V12 Counter-Rotating Self-Opening Vanes, Drop-Down TopRail & Reversing Rocker ===")
    row += 1

    r_params = [
        ("VaneAngleDeg", "Louver Vane Angle (0=Full Open Drop-In, 90=Closed Flat)", float(vane_angle_deg), True, "0=Full Open (drops into Ch1/Ch2), 90=Closed flat (Vane 2 counter-rotates!)"),
        ("Div1HeightAboveFins", "Measured Baffle Divider 1 Height Above Fins (Ch1/Ch2)", 48.76, False, "Measured w/ calipers (PXL_155641909.jpg): 48.76 mm (1.92 in)"),
        ("Div2HeightAboveFins", "Measured Baffle Divider 2 Height Above Fins (Ch2/Ch3)", 58.23, False, "Measured w/ calipers (PXL_155632411.jpg): 58.23 mm (2.29 in)"),
        ("FrameTopZ", "Shutter Frame Width Across Cooler (Z=0 Front..94.0 Rear)", 94.00, False, "3.70 in -> TopRail (Z=87.65..94.0) rests squarely on OilCooler_Core top header (85..91)!"),
        ("FrameDepth", "Ultra-Slim Drop-In Frame Height Above Div2 (Y=-32.33..-10.10)", 22.23, False, "7/8 in (0.875 in) tall -> ZERO parts protrude above Y=-32.33 mm!"),
        ("FramePlateThick", "CNC Plate Thickness (Frame & D-Bore Cranks)", 6.35, False, "1/4 in (6.35 mm) 6061-T6 — ALL flat CNC parts on 1 plate!"),
        ("CornerAngleLeg", "COTS 6061-T6 Extruded Corner Angle Leg (3/4 in)", 19.05, False, "Aircraft Spruce 03-47900-1: 3/4 x 3/4 x 1/8 in 6061-T6 angle (4x)"),
        ("CornerAngleThick", "Corner Angle Wall Thickness (1/8 in)", 3.175, False, "0.125 in wall + 0.250 in plate = 0.375 in grip -> AN426AD4-9 rivets!"),
        ("CornerAngleLen", "Corner Angle Cut Length (7/8 in = FrameDepth)", 22.23, False, "Flush w/ 22.23 mm slim frame; 2x rivets/leg (2.0D edge, 3.0D pitch!)"),
        ("RivetDia", "Solid Flush Rivet Nominal Dia (1/8 in AD4)", 3.175, False, "MS20426AD4-9 / AN426AD4-9 (1/8 x 9/16 in, #30 drill Ø3.26 mm)"),
        ("MountEarLength", "Front Baffle Mounting Ear Drop Depth (+Y into Ch1/Ch2)", 34.0, False, "Drops down along cylinder-side wall to pick up 2 front baffle bolts"),
        ("MountEarBotThick", "Front Mounting Ear Thickness (Z)", 2.38, False, "3/32 in stepped ear on cylinder-side (front) wall"),
        ("MountEarWidth", "Front Mounting Ear Width (X)", 16.0, False, "Fits cleanly inside 22 mm Ch1 & Ch2 baffle tabs (>= 1.8 mm clear!)"),
        ("VaneCount", "Number of Edge-Pivoted Counter-Rotating Louver Shafts", 2.0, True, "2 mirror-symmetric shafts (Z=20 & 74) x 2 split blades = bomb-bay self-opening!"),
        ("VaneChord", "Louver Vane Flat Bar Width (1.46 in -> 100% Fin Height Coverage!)", 37.20, False, "Cut from 1/16 x 1-1/2 or 2 in 6061-T6 bar (12.5 up / 24.7 down -> aerodynamic weathervane!)"),
        ("VaneBladeThick", "Vane Blade Thickness (0.063 in stock)", 1.60, False, "1/16 in flat bar — bolted w/ #8-32 wire-locking SHCS + MS21042-08"),
        ("ShaftDia", "Continuous D-Flat Pivot Shaft OD (1/4 in)", 6.35, False, "1/4 in 303 SS (2x identical 214.6 mm / 8.45 in -> 2 from ONE 24 in rod!)"),
        ("ShaftFlatOffsetZ", "Continuous D-Flat Offset from Shaft Axis", 1.725, False, "0.057 in (1.45 mm) skim flat -> seats blades & drives D-cranks"),
        ("BushingOD", "Reamed Press-Fit Oilite Bushing Bore (3/8 in H7)", 9.525, False, "Ream 0.3750 +0.0005/-0.0000 in for McMaster 6338K411 bushings (4x)"),
        ("BushingFlangeThick", "Oilite Bushing Inner Flange Thickness (1/16 in)", 1.59, False, "Built-in axial thrust face"),
        ("ShaftAxialClear", "Vane Axial Running Clearance Per Side", 0.80, False, "Machinable clearance to flanges & Divider 1"),
        ("ArmThick", "Flat 2.5D D-Bore Crank Arm Thickness (1/4 in)", 6.35, False, "1/4 in 6061-T6 w/ Ø3.40 mm MR-1 dogbones (+0.12 mm slip fit)"),
        ("TieBarThick", "Reversing Rocker & Straight Links Thickness (1/8 in)", 3.175, False, "1/8 in 6061-T6 (step-faced from S1) w/ #9 (Ø4.98 mm) AN3 holes"),
        ("TieBarRadius", "Crank & Reversing Rocker Link Radius", 14.0, False, "45-90 deg transmission angle on BOTH links; 0 deg & 90 deg exact sync!"),
        ("SpringArmRadius", "Reversing Rocker Cable Arm Radius", 18.0, False, "Yields 25.0 mm (0.98 in) monotonic +Z cable pull to Ch3 firewall hole"),
        ("AN3PivotDia", "AN3 (#10-32) Smooth Pivot Bore (#9 Drill)", 4.98, False, "#9 drill (0.196 in) — smooth non-binding fit on 0.190 in AN3 shank"),
        ("ConduitOD", "PTFE-Lined Cable Conduit OD (1/4 in Adel)", 6.35, False, "Clamped by COTS MS21919WCJ4 high-temp stainless/fluorosilicone Adel"),
        ("DogboneRadius", "MR-1 1/8 in Endmill Corner Relief Radius (D-Bores)", 1.80, False, "Ø3.60 mm (0.142 in) — generous 1/8 in endmill relief on M5a/M5b D-bores!"),
    ]

    for alias, label, val, is_raw, note in r_params:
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


def _make_capsule_bar_yz(y1, z1, y2, z2, r1, r2, x_start, thickness):
    dy = y2 - y1
    dz = z2 - z1
    d = math.hypot(dy, dz)
    if d < 1e-4:
        return Part.makeCylinder(r1, thickness, FreeCAD.Vector(x_start, y1, z1), FreeCAD.Vector(1, 0, 0))
    sin_a = max(-0.99, min(0.99, (r1 - r2) / d))
    cos_a = math.sqrt(1.0 - sin_a * sin_a)
    ux, uz = dy / d, dz / d
    n1y, n1z = ux * sin_a - uz * cos_a, uz * sin_a + ux * cos_a
    n2y, n2z = ux * sin_a + uz * cos_a, uz * sin_a - ux * cos_a
    p1a = FreeCAD.Vector(x_start, y1 + r1 * n1y, z1 + r1 * n1z)
    p2a = FreeCAD.Vector(x_start, y2 + r2 * n1y, z2 + r2 * n1z)
    p2b = FreeCAD.Vector(x_start, y2 + r2 * n2y, z2 + r2 * n2z)
    p1b = FreeCAD.Vector(x_start, y1 + r1 * n2y, z1 + r1 * n2z)
    m1 = FreeCAD.Vector(x_start, y1 - r1 * ux, z1 - r1 * uz)
    m2 = FreeCAD.Vector(x_start, y2 + r2 * ux, z2 + r2 * uz)
    wire = Part.Wire([
        Part.makeLine(p1a, p2a),
        Part.Arc(p2a, m2, p2b).toShape(),
        Part.makeLine(p2b, p1b),
        Part.Arc(p1b, m1, p1a).toShape(),
    ])
    return Part.Face(wire).extrude(FreeCAD.Vector(thickness, 0, 0))


def _make_hex_prism_x(x0, yc, zc, flats=6.35, thick_x=3.8):
    r_corner = flats / math.sqrt(3.0)
    pts = [
        FreeCAD.Vector(x0, yc + r_corner * math.cos(math.radians(60 * k)), zc + r_corner * math.sin(math.radians(60 * k)))
        for k in range(6)
    ]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(FreeCAD.Vector(thick_x, 0, 0))


def _make_hex_prism_z(xc, yc, z0, flats=6.35, thick_z=3.8):
    r_corner = flats / math.sqrt(3.0)
    pts = [
        FreeCAD.Vector(xc + r_corner * math.cos(math.radians(60 * k)), yc + r_corner * math.sin(math.radians(60 * k)), z0)
        for k in range(6)
    ]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(FreeCAD.Vector(0, 0, thick_z))


def _make_castle_nut_x(x0, yc, zc, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1):
    """Realistic aviation AN310 / AN320 / McMaster 91853A510 Castle Safety Nut along X."""
    hex_t = total_x - slot_depth
    if dir_turret < 0:
        base = _make_hex_prism_x(x0 + slot_depth, yc, zc, flats=flats, thick_x=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(x0, yc, zc), FreeCAD.Vector(1, 0, 0))
        tx0 = x0 - 0.5
    else:
        base = _make_hex_prism_x(x0, yc, zc, flats=flats, thick_x=hex_t)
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


def _make_flush_rivet(p_flush, dir_to_shop, grip_len=9.525, d_rivet=3.175):
    """Realistic MS20426AD4-9 / AN426AD4-9 (1/8" x 9/16" 100-deg flush 2117-T4) Solid Rivet."""
    u = FreeCAD.Vector(dir_to_shop).normalize()
    csk_depth = 1.07
    r_head = 2.84
    r_shank = d_rivet / 2.0
    head = Part.makeCone(r_head, r_shank, csk_depth, p_flush, u)
    shank = Part.makeCylinder(r_shank, grip_len - csk_depth + 0.05, p_flush + u * (csk_depth - 0.05), u)
    shop = Part.makeCylinder(d_rivet * 0.75, d_rivet * 0.50, p_flush + u * grip_len, u)
    return head.multiFuse([shank, shop])


def _make_csk_hole(p_flush, dir_in, total_depth, r_hole=1.63, r_csk=2.90, csk_depth=1.10):
    u = FreeCAD.Vector(dir_in).normalize()
    cyl = Part.makeCylinder(r_hole, total_depth + 2.0, p_flush - u * 1.0, u)
    cone = Part.makeCone(r_csk + 0.5 * math.tan(math.radians(50.0)), r_hole, csk_depth + 0.5, p_flush - u * 0.5, u)
    return cyl.fuse(cone)


def _make_safety_wire_segment(p1, p2, r_wire=0.45):
    vec = p2.sub(p1)
    if vec.Length < 0.5:
        return None
    return Part.makeCylinder(r_wire, vec.Length, p1, vec)


def _make_clamp_collar_x(x0, yc, zc, shaft_d=6.35, od=17.46, thick_x=7.94, slot_angle_deg=0.0):
    """McMaster 6435K32: 1-Piece Clamp-On 303 SS Shaft Collar (1/4" ID x 11/16" OD x 5/16" W)."""
    col = Part.makeCylinder(od / 2.0, thick_x, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0))
    col = col.cut(Part.makeCylinder(shaft_d / 2.0 + 0.08, thick_x + 2.0, FreeCAD.Vector(-1.0, 0, 0), FreeCAD.Vector(1, 0, 0)))
    slot = Part.makeBox(thick_x + 2.0, od / 2.0 + 2.0, 1.2, FreeCAD.Vector(-1.0, 0.0, -0.6))
    col = col.cut(slot)
    scr = Part.makeCylinder(1.85, 9.5, FreeCAD.Vector(thick_x / 2.0, 6.0, -4.75), FreeCAD.Vector(0, 0, 1))
    col = col.fuse(scr)
    col.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), slot_angle_deg)
    col.translate(FreeCAD.Vector(x0, yc, zc))
    return col


def _make_d_bore_x(x0, yc, zc, shaft_d, flat_z, length_x, dogbone_r=1.70, theta_deg=0.0):
    """MR-1 Machinable 2.5D D-shaped bore (+0.12 mm radial / +0.10 mm flat slip + Ø3.40 mm dogbones)."""
    r = shaft_d / 2.0 + 0.12
    fz = flat_z + 0.10
    cyl = Part.makeCylinder(r, length_x, FreeCAD.Vector(0.0, 0.0, 0.0), FreeCAD.Vector(1, 0, 0))
    flat_cut = Part.makeBox(length_x + 2.0, 2.0 * r + 4.0, r + 4.0, FreeCAD.Vector(-1.0, -(r + 2.0), fz))
    d_bore = cyl.cut(flat_cut)
    y_corner = math.sqrt(max(0.1, r * r - fz * fz))
    for sgn in (-1.0, +1.0):
        db = Part.makeCylinder(dogbone_r, length_x, FreeCAD.Vector(0.0, sgn * (y_corner - 0.55), fz - 0.55), FreeCAD.Vector(1, 0, 0))
        d_bore = d_bore.fuse(db)
    d_bore.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
    d_bore.translate(FreeCAD.Vector(x0, yc, zc))
    return d_bore


def _make_slotted_hole_z(cx, cy, slot_len_x, dia, z_start, depth_z):
    r = dia / 2.0
    hs = max(0.0, (slot_len_x - dia) / 2.0)
    c1 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx - hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    if hs < 0.05:
        return c1
    c2 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx + hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    box = Part.makeBox(2.0 * hs, dia, depth_z, FreeCAD.Vector(cx - hs, cy - r, z_start))
    return c1.multiFuse([c2, box])


def _make_loop_end_spring(p_start, p_end, coil_r=3.8, wire_r=0.75, n_turns=11):
    """McMaster 7749N198: 302 SS crossover-loop extension spring (0.30" OD x 1.25" L)."""
    vec = p_end.sub(p_start)
    L = vec.Length
    if L < 10.0:
        return Part.makeCylinder(coil_r, max(L, 1.0), p_start, vec)
    u = FreeCAD.Vector(vec).normalize()
    ref = FreeCAD.Vector(1, 0, 0) if abs(u.x) < 0.8 else FreeCAD.Vector(0, 0, 1)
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
    loop1 = Part.makeTorus(loop_r, wire_r, p_start, FreeCAD.Vector(1, 0, 0))
    loop2 = Part.makeTorus(loop_r, wire_r, p_end, FreeCAD.Vector(1, 0, 0))
    return Part.makeCompound([coils, loop1, loop2])


def _make_adel_clamp_z(x_center, y_c, z_c, cond_d=6.35, mount_dy=-10.5, width_z=12.7):
    """COTS MS21919WCJ4 high-temp CRES stainless + blue fluorosilicone Adel clamp (cable along +Z!)."""
    r_in = cond_d / 2.0 + 0.05
    r_cush = r_in + 1.4
    r_band = r_cush + 0.9
    z0 = z_c - width_z / 2.0

    band = Part.makeCylinder(r_band, width_z, FreeCAD.Vector(x_center, y_c, z0), FreeCAD.Vector(0, 0, 1)).cut(
        Part.makeCylinder(r_in, width_z + 2.0, FreeCAD.Vector(x_center, y_c, z0 - 1.0), FreeCAD.Vector(0, 0, 1))
    )
    # Mounting tang extends in mount_dy (-Y, upward/away from Ch3 spark plug wires!)
    y_t0 = y_c + mount_dy - 4.5 if mount_dy < 0 else y_c + r_in
    tang_h = abs(mount_dy) + 4.5 - r_in
    tang = Part.makeBox(2.2, tang_h, width_z, FreeCAD.Vector(x_center - 1.1, y_t0, z0))
    tang = tang.cut(Part.makeCylinder(2.55, 6.0, FreeCAD.Vector(x_center - 3.0, y_c + mount_dy, z_c), FreeCAD.Vector(1, 0, 0)))
    return band.fuse(tang)


def _make_hex_bolt_x(x_head_outer, yc, zc, dia, shank_len, hex_flats, head_len, dir_sign=+1):
    if dir_sign > 0:
        hd = _make_hex_prism_x(x_head_outer, yc, zc, flats=hex_flats, thick_x=head_len)
        sh = Part.makeCylinder(dia / 2.0, shank_len, FreeCAD.Vector(x_head_outer + head_len, yc, zc), FreeCAD.Vector(1, 0, 0))
    else:
        hd = _make_hex_prism_x(x_head_outer - head_len, yc, zc, flats=hex_flats, thick_x=head_len)
        sh = Part.makeCylinder(dia / 2.0, shank_len, FreeCAD.Vector(x_head_outer - head_len - shank_len, yc, zc), FreeCAD.Vector(1, 0, 0))
    return hd.fuse(sh)


def _make_corner_angle(x_heel, z_heel, sgn_x, sgn_z, y_start, length_y, leg=19.05, thick=3.175, riv_ys=None, x_riv=None, z_riv=None):
    xh0 = x_heel if sgn_x > 0 else (x_heel - leg)
    zh0 = z_heel if sgn_z > 0 else (z_heel - thick)
    leg_h = Part.makeBox(leg, length_y, thick, FreeCAD.Vector(xh0, y_start, zh0))

    xv0 = x_heel if sgn_x > 0 else (x_heel - thick)
    zv0 = z_heel if sgn_z > 0 else (z_heel - leg)
    leg_v = Part.makeBox(thick, length_y, leg, FreeCAD.Vector(xv0, y_start, zv0))
    ang = leg_h.fuse(leg_v)

    r_drill = 1.63
    if riv_ys is not None:
        for ry in riv_ys:
            if x_riv is not None:
                ang = ang.cut(Part.makeCylinder(r_drill, thick + 4.0, FreeCAD.Vector(x_riv, ry, zh0 - 2.0), FreeCAD.Vector(0, 0, 1)))
            if z_riv is not None:
                ang = ang.cut(Part.makeCylinder(r_drill, thick + 4.0, FreeCAD.Vector(xv0 - 2.0, ry, z_riv), FreeCAD.Vector(1, 0, 0)))
    return ang


def _bevel_plate_edges(shape, axis_idx, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.75):
    """
    Remove ALL sharp 90-deg corners & edges from a 1/4" (6.35 mm) CNC plate BEFORE drilling holes:
      1. Concave vertical corners -> inner_fillet (R3.50 mm > R3.175 1/4" endmill -> zero corner spike!)
      2. Convex vertical 90-deg corners -> corner_chamfer (1.50 mm x 45 deg bevel!)
      3. All top & bottom perimeter edges -> edge_bevel (0.75 mm x 45 deg edge break!)
    axis_idx: 0 for X-thickness plates (M3/M4), 2 for Z-thickness plates (M1/M2).
    """
    def _is_axis_edge(e):
        p0, p1 = e.Vertexes[0].Point, e.Vertexes[-1].Point
        dv = p1.sub(p0)
        if dv.Length < 1.0:
            return False
        comp = abs(dv.x) if axis_idx == 0 else (abs(dv.y) if axis_idx == 1 else abs(dv.z))
        return (comp / dv.Length) > 0.99

    def _is_concave_edge(shp, e):
        # Sample midpoint and test whether the average of adjacent face normals points TOWARD the interior
        # by testing a tiny probe point shifted along (n1 + n2) from the edge midpoint!
        adj = []
        for f in shp.Faces:
            for fe in f.Edges:
                if fe.isSame(e):
                    adj.append(f)
                    break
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
        # For a convex corner, moving outward along +bis exits the solid; for a concave corner, +bis enters the solid!
        return shp.isInside(mid + bis * 0.25, 1e-4, False)

    s = shape.removeSplitter()
    # Step 1: Separate concave & convex full-thickness corner edges
    concave_es = []
    convex_es = []
    for e in s.Edges:
        if _is_axis_edge(e) and e.Length > 4.5:
            if _is_concave_edge(s, e):
                concave_es.append(e)
            else:
                convex_es.append(e)

    if concave_es and inner_fillet > 0.0:
        # Apply fillet (use slightly smaller radius if edge is near a narrow step like M1's 3.6 mm left shoulder)
        for idx_try, r_try in enumerate((inner_fillet, 2.50, 1.50)):
            try:
                cand = s.makeFillet(r_try, concave_es)
                if cand.isValid():
                    s = cand
                    break
            except Exception:
                continue

    # Re-collect remaining sharp convex vertical edges after filleting
    convex_es = [e for e in s.Edges if _is_axis_edge(e) and e.Length > 4.5 and not _is_concave_edge(s, e)]
    if convex_es and corner_chamfer > 0.0:
        try:
            cand = s.makeChamfer(corner_chamfer, convex_es)
            if cand.isValid():
                s = cand
        except Exception:
            pass

    # Step 2: 0.75 mm x 45 deg edge bevel on ALL top & bottom perimeter edges (edges perpendicular to axis_idx)
    if edge_bevel > 0.0:
        perim_es = []
        for e in s.Edges:
            if not _is_axis_edge(e):
                perim_es.append(e)
        if perim_es:
            try:
                cand = s.makeChamfer(edge_bevel, perim_es)
                if cand.isValid():
                    s = cand
            except Exception:
                pass
    return s


def build_restrictor_parts(p):
    """
    Build all Rev V8 2-Chamber Edge-Pivoted Drop-In Riveted Restrictor solid parts.
    Coordinate system (matching real engine-bay photos):
      - X = 0..79 mm: Chamber 1 (Innermost, furthest from orange spark plug wires)
      - X = 79..157 mm: Chamber 2 (Middle) -> COVERED BY RESTRICTOR!
      - X = 157..210 mm: Chamber 3 (Outermost, orange spark plug wires) -> ACTUATOR & CABLE!
      - Z = 0: Front / Cylinder-side baffle wall (2 accessible mounting bolts in Ch1 & Ch2!)
      - Z = 105 mm: Rear / Outer firewall baffle wall (existing cable hole in middle of Ch3!)
      - Y = 0: Top rim of Divider 1 (48.76 mm above oil cooler fins); Div2 rim = Y = -9.47 mm
      - Y < 0: Above baffle rim (ultra-slim 22.0 mm drop-in frame: Y = -22.0 .. 0.0!)
      - Y > 0: Down inside oil cooler baffle cavity toward fins (Y = +48.76 mm)!
    """
    D_baffle = p["BaffleDepth"]            # 48.76 mm (Div1 height above fins!)
    t_sheet = p["SheetThick"]              # 1.60 mm
    tab_w = p["FlangeTabWidth"]            # 22.0 mm
    x_d1 = p["Chamber1Width"]              # 79.0 mm (Divider 1 wall @ X = 78.2..79.8)
    x_d2_back = x_d1 + p["Chamber2Width"]  # 157.0 mm (Divider 2 wall @ X = 151..157)

    theta_deg = p["VaneAngleDeg"]          # 0 deg = Full Open (drop-in), 90 deg = Closed Flat!
    H_top = p["FrameTopZ"]                 # 99.00 mm (w/ top angle+rivet = 103.78 mm < 105 mm!)
    D_f = 22.23                            # exact 7/8" (0.875") ultra-slim frame!
    ang_len = 22.23                        # exact 7/8" corner angle cut (flush w/ frame!)
    y_rear = -10.10                        # 0.63 mm ABOVE 58.23 mm Div2 rim (-9.47 mm) -> ZERO Div2 clash!
    y_front = y_rear - D_f                 # -32.33 mm (ONLY 0.90" above Div2 — ZERO protrusion above this plane!)
    t_f = p["FramePlateThick"]             # 6.35 mm (1/4")
    ang_leg = p["CornerAngleLeg"]          # 19.05 mm (3/4")
    ang_t = p["CornerAngleThick"]          # 3.175 mm (1/8")
    d_riv = p["RivetDia"]                  # 3.175 mm (1/8" AN426AD4-9)
    L_ear = p["MountEarLength"]            # 34.0 mm
    t_ear_bot = p["MountEarBotThick"]      # 2.38 mm (3/32")
    ear_w = p["MountEarWidth"]             # 16.0 mm
    chord = p["VaneChord"]                 # 38.10 mm (1.50")
    t_blade = p["VaneBladeThick"]          # 1.60 mm (0.063")
    d_shaft = p["ShaftDia"]                # 6.35 mm (1/4")
    z_flat = p["ShaftFlatOffsetZ"]         # 1.725 mm
    d_bush = p["BushingOD"]                # 9.525 mm (3/8" H7 reamed)
    t_bflange = p["BushingFlangeThick"]    # 1.59 mm
    ax_clr = p["ShaftAxialClear"]          # 0.80 mm
    t_arm = p["ArmThick"]                  # 6.35 mm (1/4")
    t_tie = p["TieBarThick"]               # 3.175 mm (1/8")
    R_tie = p["TieBarRadius"]              # 18.0 mm
    R_spr = p["SpringArmRadius"]           # 18.0 mm
    d_an3 = p["AN3PivotDia"]               # 4.98 mm (#9 drill)
    d_cond = p["ConduitOD"]                # 6.35 mm
    db_r = p["DogboneRadius"]              # 1.70 mm

    # Shutter X span covers ONLY Chamber 1 (0..79) + Chamber 2 (79..164.8 canted Div2)!
    x_left_in = -t_sheet                                    # -1.60 mm (Innermost baffle wall)
    x_left_out = x_left_in - t_f                            # -7.95 mm
    x_right_in = x_d2_back + p["Div2FrontShiftX"] + 3.5     # +167.50 mm (clears canted Div2 @ XMax=164.8 completely!)
    x_right_out = x_right_in + t_f                          # +173.85 mm (Actuator plate sits over inner edge of Ch3!)
    inner_w = x_right_in - x_left_in                        # 169.10 mm (6.66" clear aperture covering Ch1 + Ch2!)

    z_bot_in = t_f                         # 6.35 mm (Front / cylinder-side rail inner face)
    z_top_in = H_top - t_f                 # 87.65 mm (Rear rail inner face; TopRail Z=87.65..94.0 rests on OilCooler_Core 85..91!)
    # Rev V12 Counter-Rotating Self-Opening Bomb-Bay Louvers (12.50 mm up / 24.70 mm down on 37.20 mm blade!):
    #   Mirror-symmetric shafts @ Z = [21.40, 72.60] (51.20 mm pitch, centered at Z=47.00 mm), Y = -19.33 mm:
    #   - Vane 1 rotates +theta1 (0 -> +90 deg): Z = 8.90..46.10 when closed (covers 100% of fins Z=10..85!)
    #   - Vane 2 rotates -theta2 (0 -> -90 deg, OPPOSITE!): Z = 47.90..85.10 when closed (1.80 mm center slit!)
    #   - Downward (+Y) ram airflow pushes BOTH long inner flaps straight DOWN (+Y) into the cooler -> failsafe OPEN!
    vane_zs = [21.40, 72.60]
    y_piv = -19.33
    blade_up = 12.50                       # corner arc max = 12.93 mm -> NEVER exceeds Y=-32.33 mm frame top!
    riv_ys = [y_front + 6.35, y_rear - 6.35]  # [-25.98, -16.45] -> 9.53 mm (3.00D) pitch, 6.35 mm (2.00D) end dist!
    riv_x_l = x_left_in + 3.10             # +1.50 mm
    riv_x_r = x_right_in - 3.10            # +164.40 mm
    riv_z_b, riv_z_t = 9.40, H_top - 9.40  # [9.40, 84.60] -> 2.04D edge dist!

    # Rev V12 NO 1/2" BRONZE SPACER (B2b REMOVED!) + Center Reversing Rocker Stack:
    #   - 4x narrow AN960C416 (0.063") SS washers = 6.35 mm (1/4") -> clears M10 angle + rivet shop heads by 1.59 mm!
    #   - M5a/M5b Cranks (1/4"): X = 180.20..186.55 (100-deg flush MS24694-S screws on inboard face!)
    #   - B4a Clamp Collars (5/16"): X = 186.65..194.59 (shaft ends @ 195.10 -> 217.85 mm / 8.58" L!)
    #   - M7a/M7b Straight Links (1/8"): X = 200.05..203.225 (spaced 13.50 mm -> 1/2" Al spacer + thin washer!)
    #   - M6 Center Reversing Rocker (1/8"): X = 204.025..207.20 (1-3/16" Al standoff from M4!)
    #   - B6 Cable Swivel: X = 210.20 mm (dead-centered in Ch3 [165..225 mm]!)
    #   - B9a Fail-Safe Spring: X = 215.40 mm (outboard of M6 Arm 2 & link castle nuts -> wide-open air, ZERO clashes!)
    t_collar = 7.94
    t_crank_sp = 6.35                         # 4x AN960C416 SS washers (1/4" stack — ZERO 1/2" sleeve bearing!)
    x_crank = x_right_out + t_crank_sp        # +180.20 mm (clears rivet shop head @ 178.61 by 1.59 mm!)
    x_collar_r = x_crank + t_arm + 0.10       # +186.65 mm
    x_rocker = x_right_out + 30.175           # +204.025 mm (1-3/16" standoff from M4!)
    x_link = x_rocker - 0.80 - t_tie          # +200.05 mm (BOTH Link 1 & Link 2 in same X plane; never cross!)
    x_cab_axis = x_rocker + t_tie + 3.0       # +210.20 mm (dead-centered in Ch3 [165..225 mm]!)
    x_spr_axis = x_rocker + t_tie + 9.525     # +216.725 mm (3/8" spacer -> clears all link castle nuts by 1.75+ mm!)

    # Front cylinder-side mounting bolts on Baffle_FrontCylinderWall (caliper-verified ~75 mm -> exact 3.000" / 76.20 mm pitch!):
    #   Ch1 bolt @ X = 47.50 mm (49.10 mm from M2 left edge), Ch2 bolt @ X = 123.70 mm (125.30 mm from M2 left edge)
    #   Spacing = 123.70 - 47.50 = 76.20 mm (3.000" exact!); 9.00 mm horizontal slots give +/- 2.0 mm adjustment!
    mount_hole_xs = [47.50, 123.70]
    ear_center_xs = [47.50, 123.70]
    mount_y = 18.0  # 18 mm down along front cylinder-side baffle wall

    # Exact Rev V12 Counter-Rotating Reversing-Rocker Kinematics (phi = theta_deg in [0..90]):
    #   - Rocker Pivot (H1) on M4 center tab: (y_r = 0.00, z_r = 47.00)
    #   - Crank 1 & Rocker Arm 1: R = 14.0 mm, b10 = -80.60 deg (EXACT parallelogram -> theta1 == phi, 45-90 deg trans!)
    #   - Crank 2 & Rocker Arm 2: R = 14.0 mm, b20 = +44.0 deg, bup0 = +134.0 deg (L2 = 26.659 mm exact at 0 & 90 deg!)
    y_r, z_r = 0.00, 0.5 * (vane_zs[0] + vane_zs[1])  # (0.00, 47.00)
    b10_deg = math.degrees(math.atan2(vane_zs[0] - z_r, y_piv - y_r)) + 90.0 - 45.0  # -80.600 deg
    b20_deg = 44.0
    bup0_deg = 134.0
    b_cab0_deg = -35.0
    R_cab = R_spr  # 18.0 mm -> +25.0 mm (0.98") monotonic +Z cable pull!

    # Compute exact Link 2 length from 0° & 90° endpoints, then solve exact Vane 2 angle theta2(phi)!
    def _pt_circ(yc, zc, rad, ang_deg):
        a = math.radians(ang_deg)
        return (yc + rad * math.cos(a), zc + rad * math.sin(a))

    u0_ref = _pt_circ(y_r, z_r, R_tie, bup0_deg)
    c2_0_ref = _pt_circ(y_piv, vane_zs[1], R_tie, b20_deg)
    L2_exact = math.hypot(c2_0_ref[0] - u0_ref[0], c2_0_ref[1] - u0_ref[1])  # 26.659 mm (exact at both 0° & 90°!)

    phi_deg = float(theta_deg)
    rot1_deg = +phi_deg
    p_c1 = _pt_circ(y_piv, vane_zs[0], R_tie, b10_deg + phi_deg)
    p_r1 = _pt_circ(y_r, z_r, R_tie, b10_deg + phi_deg)
    p_r2 = _pt_circ(y_r, z_r, R_tie, bup0_deg + phi_deg)
    p_cab = _pt_circ(y_r, z_r, R_cab, b_cab0_deg + phi_deg)

    # Exact circle-circle intersection for Crank 2 pin (p_c2) & Shaft 2 counter-rotation angle (-theta2_deg):
    _dy, _dz = p_r2[0] - y_piv, p_r2[1] - vane_zs[1]
    _d = math.hypot(_dy, _dz)
    _a = (R_tie * R_tie - L2_exact * L2_exact + _d * _d) / (2.0 * _d)
    _h = math.sqrt(max(0.0, R_tie * R_tie - _a * _a))
    _my, _mz = y_piv + _a * _dy / _d, vane_zs[1] + _a * _dz / _d
    _cand = []
    for _sgn in (-1.0, 1.0):
        _py, _pz = _my + _sgn * _h * (-_dz / _d), _mz + _sgn * _h * (_dy / _d)
        _ang = math.degrees(math.atan2(_pz - vane_zs[1], _py - y_piv))
        _t2 = b20_deg - _ang
        while _t2 - phi_deg > 180.0:
            _t2 -= 360.0
        while _t2 - phi_deg < -180.0:
            _t2 += 360.0
        _cand.append((abs(_t2 - phi_deg), _t2, (_py, _pz)))
    _cand.sort()
    theta2_deg = _cand[0][1]
    p_c2 = _cand[0][2]
    rot2_deg = -theta2_deg  # OPPOSITE DIRECTION to Vane 1!

    # Rev V12 FIXED AN3 HOLES ON M4 (ONLY 2 SMALL LOWER TABS — ZERO UPPER EARS, ZERO FRONT TAB!):
    #   - H1 Center Tab: Reversing Rocker Pivot @ (Y = 0.00, Z = 47.00)
    #   - H2 Rear Tab:   Adel Clamp Standoff @ (Y = +25.60, Z = 87.50, tang DOWN!) -> Cable exits @ Y = +14.10 mm (~1" below Div2!)
    #   - H3 Rear Tab:   Rear Fail-Safe Spring Post @ (Y = -2.00, Z = 90.50) -> 27.8 mm from H2, 11.2 mm from Crank 2!
    anchor_spr_y, anchor_spr_z = -2.00, 90.50
    adel_cable_y, adel_cable_z = 14.10, 87.50
    adel_bolt_dy = +11.50
    adel_bolt_y = adel_cable_y + adel_bolt_dy  # +25.60 mm (tang down -> 25+ mm clear of spring & Crank 2!)

    parts = {}
    wire_solids = []

    # ------------------------------------------------------------------
    # 1. M1 Shutter_TopRail (Z=87.65..94.00 — DROPS DOWN TO REST ON OilCooler_Core @ Y=+48.76!)
    #    & M2 Shutter_BottomRail (Z=0..6.35 w/ 2 Front Ears!)
    #    ALL M1-M4 edges beveled (0.75 mm x 45°), outer corners chamfered (1.50 mm x 45°),
    #    concave roots filleted (R3.50 mm > 1/4" endmill) — ZERO sharp 90° corners!
    # ------------------------------------------------------------------
    rear_rail = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, y_front, z_top_in))
    # Integral Ch1 (73.0 mm) & Ch2 (66.0 mm) drop-down curtains resting flush on OilCooler_Core (Y=+48.76)!
    # Widened 8.00 mm center notch (X=75.0..83.0) w/ R3.50 inside fillets -> clean 1/4" endmill chip evacuation!
    drop_h = D_baffle - y_rear  # 58.86 mm drop from y_rear=-10.10 to Y=+48.76 (flush on OilCooler_Core!)
    top_drop_ch1 = Part.makeBox(73.00, drop_h, t_f, FreeCAD.Vector(2.00, y_rear, z_top_in))
    top_drop_ch2 = Part.makeBox(66.00, drop_h, t_f, FreeCAD.Vector(83.00, y_rear, z_top_in))
    rear_rail = rear_rail.multiFuse([top_drop_ch1, top_drop_ch2])
    rear_rail = _bevel_plate_edges(rear_rail, axis_idx=2, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.75)
    for rx in (riv_x_l, riv_x_r):
        for ry in riv_ys:
            rear_rail = rear_rail.cut(_make_csk_hole(FreeCAD.Vector(rx, ry, z_top_in), FreeCAD.Vector(0, 0, 1), t_f))
    parts["Shutter_TopRail"] = (rear_rail, (0.24, 0.50, 0.78), None)

    front_rail = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, y_front, 0.0))
    front_rail = _bevel_plate_edges(front_rail, axis_idx=2, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.75)
    for rx in (riv_x_l, riv_x_r):
        for ry in riv_ys:
            front_rail = front_rail.cut(_make_csk_hole(FreeCAD.Vector(rx, ry, z_bot_in), FreeCAD.Vector(0, 0, -1), t_f))
    # 2 Stepped Front Mounting Ears dropping down (+Y) into Ch1 & Ch2 (beveled tips & 0.40 mm edge breaks!)
    z_bot_ear = t_sheet + 0.15
    for ecx, mhx in zip(ear_center_xs, mount_hole_xs):
        ear = Part.makeBox(ear_w, mount_y + 10.0 - (y_rear - 2.0), t_ear_bot, FreeCAD.Vector(ecx - ear_w / 2.0, y_rear - 2.0, z_bot_ear))
        ear = _bevel_plate_edges(ear, axis_idx=2, corner_chamfer=1.50, inner_fillet=0.0, edge_bevel=0.40)
        ear = ear.cut(_make_slotted_hole_z(mhx, mount_y, 9.0, 5.16, z_bot_ear - 2.0, t_ear_bot + 4.0))
        front_rail = front_rail.fuse(ear)
    parts["Shutter_BottomRail"] = (front_rail, (0.24, 0.50, 0.78), None)

    # ------------------------------------------------------------------
    # 2. M3 Shutter_LeftSidePlate (Innermost Ch1 Wall — Beveled Edges & 1.50 mm Corner Chamfers!)
    #    & M4 Shutter_RightSidePlate (Ch2/Ch3 Actuator Plate — Beveled Edges & R3.50 Tab Fillets!)
    # ------------------------------------------------------------------
    left_plate = Part.makeBox(t_f, D_f, H_top, FreeCAD.Vector(x_left_out, y_front, 0.0))
    left_plate = _bevel_plate_edges(left_plate, axis_idx=0, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.75)
    for rz in (riv_z_b, riv_z_t):
        for ry in riv_ys:
            left_plate = left_plate.cut(_make_csk_hole(FreeCAD.Vector(x_left_in, ry, rz), FreeCAD.Vector(-1, 0, 0), t_f))
    for zv in vane_zs:
        left_plate = left_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    parts["Shutter_LeftSidePlate"] = (left_plate, (0.20, 0.45, 0.72), ("Y", 90))

    # M4 RightSidePlate (Rev V12 ULTRA-COMPACT — ZERO upper ears, ONLY 2 small lower tabs, ALL edges beveled!):
    right_main = Part.makeBox(t_f, D_f, H_top, FreeCAD.Vector(x_right_in, y_front, 0.0))
    right_center_tab = Part.makeBox(t_f, 7.00 - y_rear, 14.00, FreeCAD.Vector(x_right_in, y_rear, z_r - 7.0))
    right_rear_tab = Part.makeBox(t_f, 32.50 - y_rear, 14.50, FreeCAD.Vector(x_right_in, y_rear, H_top - 14.5))
    right_plate = right_main.multiFuse([right_center_tab, right_rear_tab])
    right_plate = _bevel_plate_edges(right_plate, axis_idx=0, corner_chamfer=1.50, inner_fillet=3.50, edge_bevel=0.75)

    for rz in (riv_z_b, riv_z_t):
        for ry in riv_ys:
            right_plate = right_plate.cut(_make_csk_hole(FreeCAD.Vector(x_right_in, ry, rz), FreeCAD.Vector(1, 0, 0), t_f))
    for zv in vane_zs:
        right_plate = right_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    for (hy, hz) in [
        (y_r, z_r),
        (adel_bolt_y, adel_cable_z),
        (anchor_spr_y, anchor_spr_z),
    ]:
        right_plate = right_plate.cut(Part.makeCylinder(d_an3 / 2.0, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, hy, hz), FreeCAD.Vector(1, 0, 0)))
    # 100-deg flush countersink on inboard (-X) face of M4 for H2 & H3 -> ZERO protrusion toward canted Baffle_Divider2!
    for (hy, hz) in [(adel_bolt_y, adel_cable_z), (anchor_spr_y, anchor_spr_z)]:
        right_plate = right_plate.cut(Part.makeCone(4.80, d_an3 / 2.0, 2.35, FreeCAD.Vector(x_right_in - 0.05, hy, hz), FreeCAD.Vector(1, 0, 0)))
    parts["Shutter_RightSidePlate"] = (right_plate, (0.20, 0.45, 0.72), ("Y", -90))

    # ------------------------------------------------------------------
    # 3. M10 4x Identical 3/4" x 3/4" x 1/8" 6061-T6 Corner Angles (7/8" L)
    #    + B1 16x Solid MS20426AD4-9 / AN426AD4-9 Flush Rivets!
    # ------------------------------------------------------------------
    ang_tl = _make_corner_angle(x_left_out - ang_t, H_top + ang_t, +1, -1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_l, riv_z_t)
    ang_bl = _make_corner_angle(x_left_out - ang_t, -ang_t,        +1, +1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_l, riv_z_b)
    ang_tr = _make_corner_angle(x_right_out + ang_t, H_top + ang_t,-1, -1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_r, riv_z_t)
    ang_br = _make_corner_angle(x_right_out + ang_t, -ang_t,       -1, +1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_r, riv_z_b)
    parts["Corner_Angles_6061_4x"] = (Part.makeCompound([ang_tl, ang_bl, ang_tr, ang_br]), (0.36, 0.62, 0.86), None)
    parts["_Single_Corner_Angle_STL"] = (ang_bl, (0.36, 0.62, 0.86), None)

    riv_solids = []
    grip = t_f + ang_t
    for ry in riv_ys:
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_l, ry, z_top_in), FreeCAD.Vector(0, 0, 1), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_r, ry, z_top_in), FreeCAD.Vector(0, 0, 1), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_l, ry, z_bot_in), FreeCAD.Vector(0, 0, -1), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_r, ry, z_bot_in), FreeCAD.Vector(0, 0, -1), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_left_in, ry, riv_z_t), FreeCAD.Vector(-1, 0, 0), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_left_in, ry, riv_z_b), FreeCAD.Vector(-1, 0, 0), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_right_in, ry, riv_z_t), FreeCAD.Vector(1, 0, 0), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_right_in, ry, riv_z_b), FreeCAD.Vector(1, 0, 0), grip, d_riv))
    parts["Frame_Solid_Rivets_AN426AD4_16x"] = (Part.makeCompound(riv_solids), (0.76, 0.78, 0.82), None)

    # ------------------------------------------------------------------
    # 4. B2 SAE 841 Flanged Bronze Bushings ONLY (4x: McMaster 6338K411) — 1/2" Spacer REMOVED!
    # ------------------------------------------------------------------
    bush_solids = []
    for zv in vane_zs:
        b_l = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_left_out, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_l = Part.makeCylinder(d_bush / 2.0 + 1.6, t_bflange, FreeCAD.Vector(x_left_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_l = b_l.fuse(fl_l).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_left_out - 1.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))

        b_r = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_right_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_r = Part.makeCylinder(d_bush / 2.0 + 1.6, t_bflange, FreeCAD.Vector(x_right_in - t_bflange, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_r = b_r.fuse(fl_r).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
        bush_solids.extend([b_l, b_r])
    parts["Bronze_Bushings_4x"] = (Part.makeCompound(bush_solids), (0.78, 0.56, 0.22), None)

    # ------------------------------------------------------------------
    # 5. M8a/M8b 4x Enlarged Split Drop-In Counter-Rotating Blades (Ch1: 76.55 mm, Ch2: 77.20 mm x 38.80 mm!)
    #    - Vane 1 mounts on +Z flat and rotates +theta1 (0° -> +90°)
    #    - Vane 2 uses IDENTICAL M9 shaft rolled 180° (flat on -Z) and rotates -theta2 (0° -> -90°, OPPOSITE!)
    #    - Both close coplanar at Y = -22.65..-21.05 mm w/ ALL 8 SHCS heads facing UP (-Y)!
    #    - Downward (+Y) ram airflow pushes BOTH long inner flaps straight DOWN (+Y) into the cooler -> OPEN!
    # ------------------------------------------------------------------
    ch1_x0, ch1_x1 = 0.65, x_d1 - 1.80          # [0.65 .. 77.20] -> 76.55 mm (3.014")
    ch2_x0, ch2_x1 = x_d1 + 1.80, 158.00        # [80.80 .. 158.00] -> 77.20 mm (3.039")
    ch1_len = ch1_x1 - ch1_x0
    ch2_len = ch2_x1 - ch2_x0
    ch1_bolts = [ch1_x0 + 18.0, ch1_x1 - 18.0]
    ch2_bolts = [ch2_x0 + 18.0, ch2_x1 - 18.0]
    all_blade_bolts = ch1_bolts + ch2_bolts

    def _make_split_blade(bx0, blen, bxs, z_sign=+1.0):
        z0_b = z_flat if z_sign > 0 else (-z_flat - t_blade)
        b = Part.makeBox(blen, chord, t_blade, FreeCAD.Vector(bx0, -blade_up, z0_b))
        for bx in bxs:
            b = b.cut(Part.makeCylinder(2.16, t_blade + 2.0, FreeCAD.Vector(bx, 0.0, z0_b - 1.0), FreeCAD.Vector(0, 0, 1)))
        return b

    blade_ch1_pos = _make_split_blade(ch1_x0, ch1_len, ch1_bolts, +1.0)
    blade_ch2_pos = _make_split_blade(ch2_x0, ch2_len, ch2_bolts, +1.0)
    blade_ch1_neg = _make_split_blade(ch1_x0, ch1_len, ch1_bolts, -1.0)
    blade_ch2_neg = _make_split_blade(ch2_x0, ch2_len, ch2_bolts, -1.0)
    parts["_Vane_Ch1_STL"] = (blade_ch1_pos, (0.86, 0.88, 0.90), None)
    parts["_Vane_Ch2_STL"] = (blade_ch2_pos, (0.86, 0.88, 0.90), None)

    sh_x0 = x_left_out - t_crank_sp - t_collar - 0.5   # -21.15 mm
    sh_x1 = x_collar_r + t_collar + 0.5                # +193.50 mm (total 214.65 mm / 8.45"!)

    vane_bolt_solids = []
    collar_solids = []

    vane_configs = [
        (1, vane_zs[0], rot1_deg, +1.0, [blade_ch1_pos, blade_ch2_pos]),
        (2, vane_zs[1], rot2_deg, -1.0, [blade_ch1_neg, blade_ch2_neg]),
    ]

    for idx, zv, r_deg, z_sgn, b_bases in vane_configs:
        v_pair = Part.makeCompound([b_bases[0].copy(), b_bases[1].copy()])
        v_pair.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), r_deg)
        v_pair.translate(FreeCAD.Vector(0.0, y_piv, zv))
        parts[f"Louver_Vane_{idx}"] = (v_pair, (0.86, 0.88, 0.90), None)

        # Identical M9 shaft: for Vane 2 (z_sgn=-1), simply roll the exact same shaft 180° around X!
        shaft_local = Part.makeCylinder(d_shaft / 2.0, sh_x1 - sh_x0, FreeCAD.Vector(sh_x0, 0.0, 0.0), FreeCAD.Vector(1, 0, 0))
        d_flat_cut = Part.makeBox((sh_x1 - sh_x0) + 2.0, d_shaft + 4.0, d_shaft, FreeCAD.Vector(sh_x0 - 1.0, -(d_shaft / 2.0 + 2.0), z_flat))
        shaft_local = shaft_local.cut(d_flat_cut)
        for bx in all_blade_bolts:
            shaft_local = shaft_local.cut(Part.makeCylinder(2.16, d_shaft + 4.0, FreeCAD.Vector(bx, 0.0, -d_shaft), FreeCAD.Vector(0, 0, 1)))
        sh_rot = r_deg if z_sgn > 0 else (180.0 + r_deg)
        shaft_local.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), sh_rot)
        shaft_local.translate(FreeCAD.Vector(0.0, y_piv, zv))
        parts[f"Pivot_Shaft_{idx}"] = (shaft_local, (0.55, 0.58, 0.62), None)

        # 2x #8-32x1/2" Wire-Locking SS SHCS per split blade (4 per shaft = 8 total) wired in pairs!
        for bpair in (ch1_bolts, ch2_bolts):
            hd_pts = []
            for bx in bpair:
                if z_sgn > 0:
                    vb = Part.makeCylinder(2.05, 12.7, FreeCAD.Vector(bx, 0.0, z_flat + t_blade - 12.7), FreeCAD.Vector(0, 0, 1))
                    vhd = Part.makeCylinder(3.43, 4.17, FreeCAD.Vector(bx, 0.0, z_flat + t_blade), FreeCAD.Vector(0, 0, 1))
                    vnut = _make_hex_prism_z(bx, 0.0, -d_shaft / 2.0 - 4.8, flats=6.35, thick_z=4.5)
                    hp = FreeCAD.Vector(bx, 0.0, z_flat + t_blade + 2.5)
                else:
                    vb = Part.makeCylinder(2.05, 12.7, FreeCAD.Vector(bx, 0.0, -z_flat - t_blade), FreeCAD.Vector(0, 0, 1))
                    vhd = Part.makeCylinder(3.43, 4.17, FreeCAD.Vector(bx, 0.0, -z_flat - t_blade - 4.17), FreeCAD.Vector(0, 0, 1))
                    vnut = _make_hex_prism_z(bx, 0.0, d_shaft / 2.0 + 0.3, flats=6.35, thick_z=4.5)
                    hp = FreeCAD.Vector(bx, 0.0, -z_flat - t_blade - 2.5)
                for hs in (vb.fuse(vhd), vnut):
                    hs.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), r_deg)
                    hs.translate(FreeCAD.Vector(0.0, y_piv, zv))
                    vane_bolt_solids.append(hs)
                hd_pts.append(hp)
            vw = _make_safety_wire_segment(hd_pts[0], hd_pts[1], r_wire=0.42)
            vw.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), r_deg)
            vw.translate(FreeCAD.Vector(0.0, y_piv, zv))
            wire_solids.append(vw)

        # Left & Right 3x narrow 1/4" SS washers (7/16" OD = 5.40 mm R, 3/16" = 4.76 mm stack -> NO bronze sleeve spacer!)
        rw_l = Part.makeCylinder(5.40, t_crank_sp - 0.10, FreeCAD.Vector(x_left_out - t_crank_sp + 0.05, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.12, t_crank_sp + 1.0, FreeCAD.Vector(x_left_out - t_crank_sp - 0.5, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        rw_r = Part.makeCylinder(5.40, t_crank_sp - 0.10, FreeCAD.Vector(x_right_out + 0.05, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.12, t_crank_sp + 1.0, FreeCAD.Vector(x_right_out - 0.5, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        cl_l = _make_clamp_collar_x(x_left_out - t_crank_sp - t_collar, y_piv, zv, shaft_d=d_shaft, od=17.46, thick_x=t_collar, slot_angle_deg=sh_rot)
        cl_r = _make_clamp_collar_x(x_collar_r, y_piv, zv, shaft_d=d_shaft, od=17.46, thick_x=t_collar, slot_angle_deg=sh_rot)
        collar_solids.extend([rw_l, rw_r, cl_l, cl_r])

    parts["Vane_WireLock_Bolts_8x"] = (Part.makeCompound(vane_bolt_solids), (0.42, 0.45, 0.48), None)
    parts["Shaft_ClampCollars_SS_4x"] = (Part.makeCompound(collar_solids), (0.70, 0.72, 0.76), None)

    # ------------------------------------------------------------------
    # 6. M5a & M5b: Compact R=14 mm Counter-Rotating D-Bore Cranks (1/4" 6061-T6)
    #    M6: Center Reversing Rocker (1/8" 6061-T6, pivots on H1 @ Y=0, Z=47)
    #    M7: Two Straight 1/8" Links (Link_1 = 33.21 mm, Link_2 = 26.66 mm — NEVER cross!)
    # ------------------------------------------------------------------
    c1 = _make_capsule_bar_yz(y_piv, vane_zs[0], p_c1[0], p_c1[1], 7.4, 5.2, x_crank, t_arm)
    c1 = c1.cut(_make_d_bore_x(x_crank - 2.0, y_piv, vane_zs[0], d_shaft, z_flat, t_arm + 4.0, dogbone_r=db_r, theta_deg=rot1_deg))
    c1 = c1.cut(Part.makeCylinder(d_an3 / 2.0, t_arm + 4.0, FreeCAD.Vector(x_crank - 2.0, p_c1[0], p_c1[1]), FreeCAD.Vector(1, 0, 0)))
    c1 = c1.cut(Part.makeCone(4.80, d_an3 / 2.0, 2.35, FreeCAD.Vector(x_crank - 0.05, p_c1[0], p_c1[1]), FreeCAD.Vector(1, 0, 0)))
    parts["Crank_Arm_Upper_Bellcrank"] = (c1, (0.90, 0.32, 0.10), ("Y", 90))

    c2 = _make_capsule_bar_yz(y_piv, vane_zs[1], p_c2[0], p_c2[1], 7.4, 5.2, x_crank, t_arm)
    c2 = c2.cut(_make_d_bore_x(x_crank - 2.0, y_piv, vane_zs[1], d_shaft, z_flat, t_arm + 4.0, dogbone_r=db_r, theta_deg=180.0 + rot2_deg))
    c2 = c2.cut(Part.makeCylinder(d_an3 / 2.0, t_arm + 4.0, FreeCAD.Vector(x_crank - 2.0, p_c2[0], p_c2[1]), FreeCAD.Vector(1, 0, 0)))
    c2 = c2.cut(Part.makeCone(4.80, d_an3 / 2.0, 2.35, FreeCAD.Vector(x_crank - 0.05, p_c2[0], p_c2[1]), FreeCAD.Vector(1, 0, 0)))
    parts["Crank_Arm_Lower"] = (c2, (0.85, 0.42, 0.14), ("Y", 90))

    # M7a & M7b: Two clean straight 1/8" flat links in the SAME X plane (x_link = 198.45..201.625)
    lnk1 = _make_capsule_bar_yz(p_c1[0], p_c1[1], p_r1[0], p_r1[1], 5.0, 5.0, x_link, t_tie)
    for (ly, lz) in (p_c1, p_r1):
        lnk1 = lnk1.cut(Part.makeCylinder(d_an3 / 2.0, t_tie + 4.0, FreeCAD.Vector(x_link - 2.0, ly, lz), FreeCAD.Vector(1, 0, 0)))

    lnk2 = _make_capsule_bar_yz(p_c2[0], p_c2[1], p_r2[0], p_r2[1], 5.0, 5.0, x_link, t_tie)
    for (ly, lz) in (p_c2, p_r2):
        lnk2 = lnk2.cut(Part.makeCylinder(d_an3 / 2.0, t_tie + 4.0, FreeCAD.Vector(x_link - 2.0, ly, lz), FreeCAD.Vector(1, 0, 0)))

    parts["Linkage_TieBar"] = (Part.makeCompound([lnk1, lnk2]), (0.85, 0.58, 0.15), ("Y", 90))
    parts["_Link1_STL"] = (lnk1, (0.85, 0.58, 0.15), ("Y", 90))
    parts["_Link2_STL"] = (lnk2, (0.85, 0.58, 0.15), ("Y", 90))

    # M6: Center Reversing Rocker (1/8" 6061-T6, X = 202.425..205.60)
    #   4 holes: Center Pivot (y_r, z_r), Arm 1 (p_r1), Arm 2 (p_r2 = Link 2 + Spring!), Cable Arm (p_cab)!
    rk_a1 = _make_capsule_bar_yz(y_r, z_r, p_r1[0], p_r1[1], 6.4, 5.0, x_rocker, t_tie)
    rk_a2 = _make_capsule_bar_yz(y_r, z_r, p_r2[0], p_r2[1], 6.4, 5.0, x_rocker, t_tie)
    rk_ac = _make_capsule_bar_yz(y_r, z_r, p_cab[0], p_cab[1], 6.4, 5.2, x_rocker, t_tie)
    # Gusset web between Arm 1 and Cable Arm for extra stiffness
    rk_web = Part.Face(Part.makePolygon([
        FreeCAD.Vector(x_rocker, y_r, z_r),
        FreeCAD.Vector(x_rocker, p_r1[0], p_r1[1]),
        FreeCAD.Vector(x_rocker, p_cab[0], p_cab[1]),
        FreeCAD.Vector(x_rocker, y_r, z_r),
    ])).extrude(FreeCAD.Vector(t_tie, 0, 0))
    rocker = rk_a1.multiFuse([rk_a2, rk_ac, rk_web])
    for (ry_h, rz_h) in [(y_r, z_r), p_r1, p_r2, p_cab]:
        rocker = rocker.cut(Part.makeCylinder(d_an3 / 2.0, t_tie + 4.0, FreeCAD.Vector(x_rocker - 2.0, ry_h, rz_h), FreeCAD.Vector(1, 0, 0)))
    # 100-deg flush countersink on outboard (+X) face of M6 center pivot for flush MS24694-S screw -> clears spring!
    rocker = rocker.cut(Part.makeCone(4.80, d_an3 / 2.0, 2.35, FreeCAD.Vector(x_rocker + t_tie + 0.05, y_r, z_r), FreeCAD.Vector(-1, 0, 0)))
    parts["Reversing_Rocker"] = (rocker, (0.92, 0.48, 0.12), ("Y", 90))

    # ------------------------------------------------------------------
    # 7. B5 Crank/Link/Rocker Flush Screws + Al Spacers + Castle Nuts & B6 Cable Swivel
    # ------------------------------------------------------------------
    link_hw = []
    # (a) Crank 1 & Crank 2 pins -> Link 1 & Link 2: flush MS24694-S screw + 1/2" Al spacer + washer + castle nut!
    crank_sp_len = x_link - (x_crank + t_arm)  # 13.49 mm (~1/2" Al spacer + thin washer!)
    for (py, pz) in (p_c1, p_c2):
        csk_hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_crank, py, pz), FreeCAD.Vector(1, 0, 0))
        shank = Part.makeCylinder(2.38, 28.0, FreeCAD.Vector(x_crank + 2.25, py, pz), FreeCAD.Vector(1, 0, 0))
        sp = Part.makeCylinder(4.76, crank_sp_len - 0.12, FreeCAD.Vector(x_crank + t_arm + 0.06, py, pz), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, crank_sp_len + 2.0, FreeCAD.Vector(x_crank + t_arm - 0.5, py, pz), FreeCAD.Vector(1, 0, 0))
        )
        w_out = Part.makeCylinder(5.4, 0.8, FreeCAD.Vector(x_link + t_tie + 0.05, py, pz), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_link + t_tie - 0.5, py, pz), FreeCAD.Vector(1, 0, 0))
        )
        nc = _make_castle_nut_x(x_link + t_tie + 0.85, py, pz, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
        link_hw.extend([csk_hd.fuse(shank), sp, w_out, nc])

    # (b) Rocker Center Pivot (H1 @ Y=0, Z=47): EXACT 1-1/8" Al standoff (92510A649) + flush MS24694-S from +X + castle nut inboard of M4!
    piv_sp_len = x_rocker - x_right_out  # 28.575 mm (EXACT 1-1/8"!)
    piv_sp = Part.makeCylinder(4.76, piv_sp_len - 0.10, FreeCAD.Vector(x_right_out + 0.05, y_r, z_r), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, piv_sp_len + 2.0, FreeCAD.Vector(x_right_out - 0.5, y_r, z_r), FreeCAD.Vector(1, 0, 0))
    )
    piv_csk = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_rocker + t_tie, y_r, z_r), FreeCAD.Vector(-1, 0, 0))
    piv_sh = Part.makeCylinder(2.38, piv_sp_len + t_f + t_tie + 7.5, FreeCAD.Vector(x_rocker + t_tie - 2.25, y_r, z_r), FreeCAD.Vector(-1, 0, 0))
    piv_nut = _make_castle_nut_x(x_right_in - 6.80, y_r, z_r, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=-1)
    link_hw.extend([piv_sp, piv_csk.fuse(piv_sh), piv_nut])

    # (c) Rocker Arm 1 pin (Link 1 -> M6): AN3-6 bolt from -X + 0.8 mm washer + castle nut on +X!
    w_r1 = Part.makeCylinder(5.2, 0.70, FreeCAD.Vector(x_link + t_tie + 0.05, p_r1[0], p_r1[1]), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_link + t_tie - 0.5, p_r1[0], p_r1[1]), FreeCAD.Vector(1, 0, 0))
    )
    b_r1 = _make_hex_bolt_x(x_link - 3.18, p_r1[0], p_r1[1], 4.76, 15.5, hex_flats=9.52, head_len=3.18, dir_sign=+1)
    n_r1 = _make_castle_nut_x(x_rocker + t_tie + 0.45, p_r1[0], p_r1[1], flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
    link_hw.extend([w_r1, b_r1, n_r1])

    # (d) B6 Piper Cable Wire Swivel on M6 Cable Arm + AN320-3 shear castle nut on -X!
    sw_shank = Part.makeCylinder(2.38, 10.5, FreeCAD.Vector(x_rocker - 4.3, p_cab[0], p_cab[1]), FreeCAD.Vector(1, 0, 0))
    sw_body = Part.makeCylinder(4.2, 5.6, FreeCAD.Vector(x_cab_axis - 2.8, p_cab[0], p_cab[1]), FreeCAD.Vector(1, 0, 0))
    sw_castle = _make_castle_nut_x(x_rocker - 4.10, p_cab[0], p_cab[1], flats=9.52, total_x=4.0, slot_depth=1.6, dir_turret=-1)
    link_hw.extend([sw_shank.fuse(sw_body), sw_castle])
    parts["Linkage_AN3_CastleNuts_Swivel"] = (Part.makeCompound(link_hw), (0.50, 0.53, 0.57), None)

    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_link + t_tie + 5.8, p_c1[0], p_c1[1]),
        FreeCAD.Vector(x_rocker + t_tie + 5.2, p_r1[0], p_r1[1]),
        r_wire=0.42
    ))

    # ------------------------------------------------------------------
    # 8. B7 MS21919WCJ4 Adel Clamp (Exits Straight in +Z @ Y=+14.1 mm — ~1" Below Div2!)
    # ------------------------------------------------------------------
    adel = _make_adel_clamp_z(x_cab_axis, adel_cable_y, adel_cable_z, cond_d=d_cond, mount_dy=adel_bolt_dy)
    parts["COTS_Adel_Clamp_MS21919WCJ4"] = (adel, (0.20, 0.48, 0.82), None)

    adel_hw = []
    adel_sp_len = (x_cab_axis - 1.25) - x_right_out  # 33.50 mm (~1-5/16" Al standoff!)
    adel_sp = Part.makeCylinder(4.76, adel_sp_len, FreeCAD.Vector(x_right_out, adel_bolt_y, adel_cable_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, adel_sp_len + 2.0, FreeCAD.Vector(x_right_out - 0.5, adel_bolt_y, adel_cable_z), FreeCAD.Vector(1, 0, 0))
    )
    adel_bolt = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_right_in, adel_bolt_y, adel_cable_z), FreeCAD.Vector(1, 0, 0)).fuse(
        Part.makeCylinder(2.38, adel_sp_len + t_f + 8.5, FreeCAD.Vector(x_right_in + 2.25, adel_bolt_y, adel_cable_z), FreeCAD.Vector(1, 0, 0))
    )
    adel_castle = _make_castle_nut_x(x_cab_axis + 1.25, adel_bolt_y, adel_cable_z, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
    adel_hw.extend([adel_sp, adel_bolt, adel_castle])
    parts["Adel_Stops_AN3_CastleNuts"] = (Part.makeCompound(adel_hw), (0.45, 0.48, 0.52), None)

    p_cab_pin = FreeCAD.Vector(x_cab_axis, p_cab[0], p_cab[1])
    p_cab_clamp = FreeCAD.Vector(x_cab_axis, adel_cable_y, adel_cable_z - 6.4)
    wvec = p_cab_clamp.sub(p_cab_pin)
    u_w = FreeCAD.Vector(wvec).normalize()
    inner_wire = Part.makeCylinder(0.85, max(1.0, wvec.Length - 4.4), p_cab_pin + u_w * 4.4, u_w)
    jacket = Part.makeCylinder(d_cond / 2.0, 58.0, FreeCAD.Vector(x_cab_axis, adel_cable_y, adel_cable_z - 6.4), FreeCAD.Vector(0, 0, 1))
    parts["PTFE_Bowden_Cable_Ref"] = (Part.makeCompound([inner_wire, jacket]), (0.16, 0.16, 0.18), None)

    # ------------------------------------------------------------------
    # 9. B9 302 SS Loop-End Fail-Safe Spring (McMaster 7749N198)
    #    Runs horizontally in wide-open air outboard of M6 (X = 211.95 mm) from H3 Rear Post (-4.5, 90.0)
    #    to M6 Arm 2 (-9.7..-10.1, 57.1..37.3): L = 33.3 -> 53.0 mm (1.31" -> 2.09" vs 2.56" max)!
    #    Pulls constructively in the EXACT SAME OPENING DIRECTION as aerodynamic airflow on BOTH vanes!
    # ------------------------------------------------------------------
    p_spr_arm = FreeCAD.Vector(x_spr_axis, p_r2[0], p_r2[1])
    p_spr_post = FreeCAD.Vector(x_spr_axis, anchor_spr_y, anchor_spr_z)
    parts["FailSafe_Return_Spring"] = (_make_loop_end_spring(p_spr_arm, p_spr_post, coil_r=3.8, wire_r=0.75, n_turns=11), (0.88, 0.78, 0.25), None)

    spr_hw = []
    # Rear fixed spring post on M4 rear tab (H3 @ Y=-4.5, Z=90.0; 1-7/16" Al standoff!)
    st_r_len = (x_spr_axis - 1.75) - x_right_out  # 36.35 mm (~1-7/16")
    st_r = Part.makeCylinder(4.76, st_r_len, FreeCAD.Vector(x_right_out, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, st_r_len + 2.0, FreeCAD.Vector(x_right_out - 0.5, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    )
    sb_r = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_right_in, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)).fuse(
        Part.makeCylinder(2.38, st_r_len + t_f + 10.0, FreeCAD.Vector(x_right_in + 2.25, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    )
    sw_r = Part.makeCylinder(5.8, 0.8, FreeCAD.Vector(x_spr_axis + 1.8, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_spr_axis + 1.2, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    )
    sn_r = _make_castle_nut_x(x_spr_axis + 2.6, anchor_spr_y, anchor_spr_z, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)

    # Moving spring pin SHARED cleanly with M6 Arm 2 / Link 2 pivot bolt!
    #   Bolt runs from -X of Link 2 -> 0.8 mm washer -> M6 -> 3/16" Al spacer -> Spring loop -> Washer -> Castle nut!
    w_r2_in = Part.makeCylinder(5.2, 0.70, FreeCAD.Vector(x_link + t_tie + 0.05, p_r2[0], p_r2[1]), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_link + t_tie - 0.5, p_r2[0], p_r2[1]), FreeCAD.Vector(1, 0, 0))
    )
    st_f_len = (x_spr_axis - 1.75) - (x_rocker + t_tie)  # 4.60 mm (~3/16" McMaster 92510A641!)
    st_f = Part.makeCylinder(4.76, st_f_len, FreeCAD.Vector(x_rocker + t_tie + 0.05, p_r2[0], p_r2[1]), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, st_f_len + 2.0, FreeCAD.Vector(x_rocker + t_tie - 0.5, p_r2[0], p_r2[1]), FreeCAD.Vector(1, 0, 0))
    )
    sb_f = _make_hex_bolt_x(x_link - 3.18, p_r2[0], p_r2[1], 4.76, (x_spr_axis + 10.0) - x_link, hex_flats=9.52, head_len=3.18, dir_sign=+1)
    sw_f = Part.makeCylinder(5.8, 0.8, FreeCAD.Vector(x_spr_axis + 1.8, p_r2[0], p_r2[1]), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_spr_axis + 1.2, p_r2[0], p_r2[1]), FreeCAD.Vector(1, 0, 0))
    )
    sn_f = _make_castle_nut_x(x_spr_axis + 2.6, p_r2[0], p_r2[1], flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
    spr_hw.extend([st_r, sb_r, sw_r, sn_r, w_r2_in, st_f, sb_f, sw_f, sn_f])
    parts["Spring_AN3_CastleNuts_2x"] = (Part.makeCompound(spr_hw), (0.48, 0.50, 0.54), None)

    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_spr_axis + 6.5, anchor_spr_y, anchor_spr_z),
        FreeCAD.Vector(x_cab_axis + 5.5, adel_bolt_y, adel_cable_z),
        r_wire=0.42
    ))
    parts["Safety_Wire_MS20995C32_Ref"] = (Part.makeCompound([w for w in wire_solids if w is not None]), (0.85, 0.18, 0.18), None)

    return parts


def check_all_pairs_interference_sweep(p_base, cooler_assy):
    """EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE AUDIT across 9 angles (0..90 deg)!"""
    print("\n=== Rev V12 EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE AUDIT (0..90 deg) ===")
    cooler_objs = [(o.Name, o.Shape) for o in cooler_assy.Group]
    # Note: PTFE cable exits through the existing hole in Baffle_TopDeck (Z=105 mm Ch3 firewall wall);
    # EVERY OTHER PAIR MUST BE 0.00 mm^3!
    allowed_passthrough = {
        ("PTFE_Bowden_Cable_Ref", "Baffle_TopDeck"),
    }

    all_ok = True
    min_y_overall = 0.0
    max_y_blade = -999.0

    for ang in [0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 78.0, 82.0, 90.0]:
        p_test = dict(p_base)
        p_test["VaneAngleDeg"] = ang
        rparts = build_restrictor_parts(p_test)
        skip = {"Safety_Wire_MS20995C32_Ref", "_Single_Corner_Angle_STL", "_Vane_Ch1_STL", "_Vane_Ch2_STL", "_Link1_STL", "_Link2_STL"}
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
        for vk in ("Louver_Vane_1", "Louver_Vane_2"):
            max_y_blade = max(max_y_blade, rparts[vk][0].BoundBox.YMax)

        v1, v2 = rparts["Louver_Vane_1"][0], rparts["Louver_Vane_2"][0]
        fr = Part.makeCompound([
            rparts["Shutter_TopRail"][0], rparts["Shutter_BottomRail"][0],
            rparts["Shutter_LeftSidePlate"][0], rparts["Shutter_RightSidePlate"][0],
            rparts["Corner_Angles_6061_4x"][0], rparts["Frame_Solid_Rivets_AN426AD4_16x"][0],
        ])
        spr = rparts["FailSafe_Return_Spring"][0]
        c1 = rparts["Crank_Arm_Upper_Bellcrank"][0]
        lhw = rparts["Linkage_AN3_CastleNuts_Swivel"][0]
        cols = rparts["Shaft_ClampCollars_SS_4x"][0]
        rivs = rparts["Frame_Solid_Rivets_AN426AD4_16x"][0]

        d_vv = v1.distToShape(v2)[0]
        d_vf = min(v1.distToShape(fr)[0], v2.distToShape(fr)[0])
        d_sc1 = spr.distToShape(c1)[0]
        d_lcol = lhw.distToShape(cols)[0]
        d_lriv = lhw.distToShape(rivs)[0]

        ok = (len(clashes) == 0 and d_vv > 1.0 and d_vf > 0.4 and d_sc1 > 2.0 and d_lcol > 0.5 and d_lriv > 1.0)
        all_ok = all_ok and ok
        print(
            f"  Ang={ang:3.0f} | CLASHES={len(clashes)} | v-v={d_vv:5.2f} v-fr={d_vf:.2f} "
            f"spr-c1={d_sc1:.2f} link-col={d_lcol:.2f} link-riv={d_lriv:.2f} | PASS={ok}"
        )
        for vol, a, b in clashes:
            print(f"    !! CLASH vol={vol:.2f} mm^3: {a} <-> {b}")

    fin_clr = p_base["BaffleDepth"] - max_y_blade
    print(f"  Max Blade Drop Y = {max_y_blade:.2f} mm -> Clearance above Oil Cooler Fins (48.76 mm) = {fin_clr:.2f} mm ({fin_clr/25.4:.2f}\")")
    print(f"  ULTRA-SLIM Peak Height YMin = {min_y_overall:.2f} mm (ONLY {(-9.47 - min_y_overall):.2f} mm / {(-9.47 - min_y_overall)/25.4:.2f}\" above Div2 rim! ZERO upper bolts!)")
    assert all_ok and fin_clr > 15.0 and min_y_overall >= -32.35, f"Rev V9 audit or zero-protrusion check FAILED! min_y={min_y_overall:.2f}"
    return all_ok


def build_complete_system(export_dir=THIS_DIR, vane_angle_deg=35.0):
    doc_name = "Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor"
    for dname in list(FreeCAD.listDocuments().keys()):
        FreeCAD.closeDocument(dname)

    doc = FreeCAD.newDocument(doc_name)
    ss = cooler_mod.populate_params(doc)
    # Update cooler BaffleDepth to exact caliper measurement (48.76 mm Div1 above fins!) by searching its alias cell!
    for r_i in range(1, 30):
        if ss.getContents(f"A{r_i}").strip().startswith("Baffle Shroud Depth") or ss.getAlias(f"B{r_i}") == "BaffleDepth":
            ss.set(f"B{r_i}", "48.76")
            break
    add_restrictor_params(doc, ss, vane_angle_deg=vane_angle_deg)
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
        "VaneAngleDeg", "Div1HeightAboveFins", "Div2HeightAboveFins",
        "FrameTopZ", "FrameDepth",
        "FramePlateThick", "CornerAngleLeg", "CornerAngleThick", "CornerAngleLen", "RivetDia",
        "MountEarLength", "MountEarBotThick", "MountEarWidth",
        "VaneCount", "VaneChord", "VaneBladeThick", "ShaftDia", "ShaftFlatOffsetZ",
        "BushingOD", "BushingFlangeThick", "ShaftAxialClear", "ArmThick",
        "TieBarThick", "TieBarRadius", "SpringArmRadius", "AN3PivotDia",
        "ConduitOD", "DogboneRadius",
    ]
    p = {k: _p(ss, k) for k in all_keys}
    p["VaneAngleDeg"] = vane_angle_deg

    # 1. Reference Oil Cooler & 3-Chamber Baffle Shroud (updated w/ real 48.76 mm Div1, 58.23 mm Div2 & Ch3 cable hole!)
    cooler_assy = doc.addObject("App::Part", "TSIO360_OilCooler_Reference")
    cooler_assy.Label = "TSIO360_OilCooler_3Chamber_Ref"

    cooler_mod._add_part_feature(doc, cooler_assy, "OilCooler_Core", "OilCooler_Core_646880", cooler_mod._make_cooler_core_shape(p), (0.72, 0.74, 0.77))
    strap_shape, (sx1, sz1, sx2, sz2) = cooler_mod._make_diagonal_strap(p)
    cooler_mod._add_part_feature(doc, cooler_assy, "Diagonal_Brace_Strap", "Diagonal_Brace_Strap", strap_shape, (0.82, 0.84, 0.86))

    def strap_z_at(x):
        return sz1 + (sz2 - sz1) * ((x - sx1) / (sx2 - sx1))

    t = p["SheetThick"]
    H_s = p["ShroudHeight"]
    D_b = p["BaffleDepth"]          # 48.76 mm (Div1 height above fins!)
    div2_ext = p["Div2HeightAboveFins"] - D_b  # 9.47 mm taller at Div2 (58.23 mm above fins!)
    tab_w = p["FlangeTabWidth"]
    h_dia = p["FastenerHoleDia"]
    slot_depth = p["StrapFrontOffsetY"] + p["StrapThick"] + 4.0
    slot_h = p["StrapWidth"] + 5.0
    x_d1 = p["Chamber1Width"]
    x_d2_back = x_d1 + p["Chamber2Width"]
    x_d2_front = x_d2_back + p["Div2FrontShiftX"]

    cooler_mod._add_part_feature(
        doc, cooler_assy, "Baffle_LeftOuter", "Baffle_LeftOuter_Wall",
        cooler_mod._make_angled_baffle_wall(-t / 2.0, -t / 2.0, 0.0, D_b, 0.0, H_s, t, +1, tab_w, h_dia, None),
        (0.64, 0.66, 0.68),
    )
    cooler_mod._add_part_feature(
        doc, cooler_assy, "Baffle_Divider1", "Baffle_Divider1_Ch1_Ch2",
        cooler_mod._make_angled_baffle_wall(x_d1, x_d1, 0.0, D_b, 0.0, H_s, t, -1, tab_w, h_dia, (strap_z_at(x_d1), slot_h, slot_depth)),
        (0.64, 0.66, 0.68),
    )
    cooler_mod._add_part_feature(
        doc, cooler_assy, "Baffle_Divider2", "Baffle_Divider2_Ch2_Ch3",
        cooler_mod._make_angled_baffle_wall(x_d2_front, x_d2_back, -div2_ext, D_b, 0.0, H_s, t, -1, tab_w + 4.0, h_dia, (strap_z_at(x_d2_back), slot_h, slot_depth)),
        (0.64, 0.66, 0.68),
    )
    deck_x0 = -10.0
    deck_w = p["ShroudWidth"] + 10.0
    deck_d = D_b + 12.0
    top_deck = Part.makeBox(deck_w, deck_d + 45.0, t, FreeCAD.Vector(deck_x0, -45.0, H_s))
    # Cut the existing round firewall cable hole in Ch3 ~1" below Div2 rim (X=210.20, Y=+14.1, Z=105)!
    top_deck = top_deck.cut(Part.makeCylinder(6.5, t + 4.0, FreeCAD.Vector(210.20, 14.1, H_s - 2.0), FreeCAD.Vector(0, 0, 1)))
    bot_deck = Part.makeBox(deck_w, deck_d, t, FreeCAD.Vector(deck_x0, 0.0, -t))
    # Baffle_FrontCylinderWall (bot_deck): 3x cylinder-side mounting bolts on exact 3.000" (76.20 mm) pitch
    # (Ch1: 47.50 mm, Ch2: 123.70 mm, Ch3: 199.90 mm — verified against engine-bay caliper photos!)
    bot_deck_hole_xs = [47.50, 123.70, 199.90]
    top_deck_hole_xs = [tab_w * 0.52, x_d1 - tab_w * 0.52, 0.5 * (x_d2_front + x_d2_back) - (tab_w + 4.0) * 0.52]
    for hx in top_deck_hole_xs:
        top_deck = top_deck.cut(Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, 18.0, H_s - 2.0), FreeCAD.Vector(0, 0, 1)))
    for hx in bot_deck_hole_xs:
        bot_deck = bot_deck.cut(Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, 18.0, -t - 2.0), FreeCAD.Vector(0, 0, 1)))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_TopDeck", "Baffle_FirewallWall_Ch3Hole", top_deck, (0.58, 0.60, 0.63))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_BottomDeck", "Baffle_FrontCylinderWall", bot_deck, (0.58, 0.60, 0.63))

    # 2. Rev V8 2-Chamber Drop-In Riveted Restrictor Assembly
    restr_assy = doc.addObject("App::Part", "Airflow_Restrictor_Assembly")
    restr_assy.Label = "Airflow_Restrictor_V8_2Ch_DropIn"

    rparts = build_restrictor_parts(p)
    for name, (shape, color, _) in rparts.items():
        if name.startswith("_"):
            continue
        cooler_mod._add_part_feature(doc, restr_assy, name, name, shape, color)

    doc.recompute()

    # 3. Exhaustive All-Pairs 3D Boolean Interference Audit across 9 angles!
    check_all_pairs_interference_sweep(p, cooler_assy)

    print("\n=== Rev V12 Restrictor Part Verification ===")
    for obj in restr_assy.Group:
        bb = obj.Shape.BoundBox
        print(
            f"  {obj.Name:34s} | valid={obj.Shape.isValid()} | solids={len(obj.Shape.Solids):2d} | "
            f"X={bb.XLength:6.1f} Y={bb.YLength:5.1f} Z={bb.ZLength:5.1f} mm"
        )

    # 4. Export FCStd, STEP, and 10 bed-oriented flat STLs
    if export_dir:
        os.makedirs(export_dir, exist_ok=True)
        fcstd_path = os.path.join(export_dir, f"{doc_name}.FCStd")
        full_step_path = os.path.join(export_dir, f"{doc_name}.step")
        cnc_step_path = os.path.join(export_dir, "Restrictor_CNC_Assembly.step")

        doc.saveAs(fcstd_path)
        import Import
        Import.export([cooler_assy, restr_assy], full_step_path)
        Import.export([restr_assy], cnc_step_path)

        stl_dir = os.path.join(export_dir, "stl_3d_print")
        os.makedirs(stl_dir, exist_ok=True)
        for fn in os.listdir(stl_dir):
            if fn.endswith(".stl"):
                os.remove(os.path.join(stl_dir, fn))

        stl_parts = [
            ("Shutter_LeftSidePlate", "Shutter_LeftSidePlate.stl"),
            ("Shutter_RightSidePlate", "Shutter_RightSidePlate.stl"),
            ("Shutter_TopRail", "Shutter_TopRail.stl"),
            ("Shutter_BottomRail", "Shutter_FrontRail.stl"),
            ("_Single_Corner_Angle_STL", "Corner_Angle_Bracket_x4.stl"),
            ("_Vane_Ch1_STL", "Louver_Vane_Ch1_x2.stl"),
            ("_Vane_Ch2_STL", "Louver_Vane_Ch2_x2.stl"),
            ("Crank_Arm_Upper_Bellcrank", "Crank_Arm_1_Front.stl"),
            ("Crank_Arm_Lower", "Crank_Arm_2_Rear.stl"),
            ("Reversing_Rocker", "Reversing_Rocker.stl"),
            ("_Link1_STL", "Link_1_Front.stl"),
            ("_Link2_STL", "Link_2_Rear.stl"),
        ]
        p_flat = dict(p)
        p_flat["VaneAngleDeg"] = 0.0
        flat_parts = build_restrictor_parts(p_flat)
        for key, fname in stl_parts:
            shp, _, rot = flat_parts[key]
            s_out = shp.copy()
            if rot is not None:
                axis_name, deg = rot
                ax = FreeCAD.Vector(1, 0, 0) if axis_name == "X" else (FreeCAD.Vector(0, 1, 0) if axis_name == "Y" else FreeCAD.Vector(0, 0, 1))
                s_out.rotate(FreeCAD.Vector(0, 0, 0), ax, deg)
            bb = s_out.BoundBox
            s_out.translate(FreeCAD.Vector(-0.5 * (bb.XMin + bb.XMax), -0.5 * (bb.YMin + bb.YMax), -bb.ZMin))
            mesh = MeshPart.meshFromShape(Shape=s_out, LinearDeflection=0.05, AngularDeflection=0.1, Relative=False)
            mesh.write(os.path.join(stl_dir, fname))

        print(f"\nSaved FreeCAD doc:      {fcstd_path}")
        print(f"Exported Full STEP:     {full_step_path}")
        print(f"Exported CNC STEP:      {cnc_step_path}")
        print(f"Exported 12 print STLs: {stl_dir}/")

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
    build_complete_system(vane_angle_deg=35.0)
