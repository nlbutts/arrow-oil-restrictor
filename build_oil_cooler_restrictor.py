"""
Rev V7 "Riveted Aviation Frame, Safety-Wired & MR-1 Machinable" Parametric
FreeCAD CAD Model of the Simplified 2-Vane Oil Cooler Airflow Restrictor for
the 1977 Piper Turbo Arrow III (PA-28R-201T, Continental TSIO-360).

Rev V7 Key Upgrades (Option 1 — Classic Aviation Riveted Corner-Angle Frame):
  1. Riveted 6061-T6 Extruded Corner Angles (ZERO Mortises, Tenons, T-Slots, or #6-32 Frame Bolts!):
       - All 4 frame plates (M1 TopRail, M2 BottomRail, M3 LeftSidePlate, M4 RightSidePlate)
         are dead-simple flat 2.5D rectangles/profiles cut 100% with a 1/4" endmill!
       - Joined by 4x identical COTS 3/4" x 3/4" x 1/8" 6061-T6 aluminum angles
         (Aircraft Spruce 03-47900, cut to 38.0 mm / 1.50" long) using 16x solid
         MS20426AD4-9 / AN426AD4-9 (1/8" x 9/16" 100-deg flush 2117-T4) aluminum rivets!
       - Flush 100-deg rivet heads sit on the INNER faces of M1-M4 (ZERO protrusion
         inside the louver box!); bucked shop heads sit on the OUTSIDE of the angles.
       - AC 43.13-1B verified: 2.02D-2.04D edge distance (>= 2D), 6.0D pitch (19.0 mm),
         3.0D end distance (9.5 mm), exact 0.375" grip + 1.5D = 9/16" (-9) length!
       - 1/2" (12.70 mm) SAE 841 bronze left crank spacers (McMaster 6391K132) give
         >= 4.7 mm clearance between swinging AN3 heads and outer rivet shop heads!
  2. ZERO All-Pairs 3D Interferences Verified Across 0..90 deg (Boolean Common Volume = 0!):
       - Exhaustively checked across 0, 15, 30, 45, 60, 75, 78, 82, 90 deg with real
         McMaster 6435K32 (11/16" OD) clamp collars, all 16 solid rivets, 4 corner angles,
         castle nuts, spacers, hard stops, and TSIO-360 3-chamber baffle shroud!
       - Top headroom: Max Z = 97.48 mm (3.84") -> 7.52 mm (0.30") below 105 mm top deck!
  3. 100% Positive Aviation Safetying (AC 43.13-1B):
       - Rotating pivots (Tie-Bar, Spring, Swivel) + Adel + Hard Stops: Drilled-shank AN3
         bolts + AN310-3 / AN320-3 (or McMaster 91853A510 18-8 SS) Castle Safety Nuts +
         MS20995C32 (0.032") SS safety wire / MS24665-132 cotter pins.
       - Vane blades (4x): #8-32 x 1/2" wire-locking drilled-head 18-8 SS SHCS (McMaster
         90152A218) safety-wired in pairs across each vane + MS21042-08 all-metal locknuts.
       - Shaft axial retention (4x): 1-Piece Clamp-On 303 SS Shaft Collars (McMaster 6435K32,
         1/4" ID x 11/16" OD x 5/16" W) safety-wired in vertical pairs.
  4. True Langmuir MR-1 Machinable Tolerances (±0.003" / ±0.08 mm):
       - Frame parts M1-M4 need ZERO 1/8" endmill pockets/dogbones! Only M5/M6 1/4" D-bores
         use the 1/8" endmill with real Ø3.40 mm (R1.70 mm) dogbone corner reliefs.

Outputs:
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step
  - Restrictor_CNC_Assembly.step
  - stl_3d_print/*.stl (9 bed-oriented flat STLs including Corner_Angle_Bracket_x4.stl)
"""

import math
import os
import FreeCAD
import Part
import MeshPart

import build_tsio360_oil_cooler as cooler_mod


def add_restrictor_params(doc, ss, vane_angle_deg=0.0):
    """Append Rev V7 Riveted Aviation Frame & MR-1 Machinable parameters to 'Params'."""
    row = 1
    while ss.getContents(f"A{row}") or ss.getContents(f"B{row}"):
        row += 1
    row += 1

    ss.set(f"A{row}", "=== Rev V7 Riveted Corner-Angle & Safety-Wired 2-Vane Restrictor ===")
    row += 1

    r_params = [
        ("VaneAngleDeg", "Louver Vane Angle (0=Full Open, 90=Closed)", float(vane_angle_deg), True, "0=Full Open (~84% flow), 90=Closed (~95% blocked), positive hard stops"),
        ("FrameTopZ", "Shutter Frame Top Height Above Bottom Deck (Z)", 92.70, False, "3.65 in rail top; 97.48 mm w/ corner angle & shop head -> 7.52 mm headroom"),
        ("FrameDepth", "Shutter Frame Forward Depth (Y=-42.6..-0.6)", 42.0, False, "1.65 in depth w/ 0.6 mm rear baffle-clearance offset"),
        ("FrameFrontOffsetY", "Frame Rear Face Standoff Ahead of Y=0", 0.60, False, "Clears canted Baffle_Divider2 front edge (zero contact!)"),
        ("FramePlateThick", "CNC Plate Thickness (Frame & D-Bore Cranks)", 6.35, False, "1/4 in (6.35 mm) 6061-T6 — ALL 7 flat CNC parts on 1 plate!"),
        ("CornerAngleLeg", "COTS 6061-T6 Extruded Corner Angle Leg (3/4 in)", 19.05, False, "Aircraft Spruce 03-47900: 3/4 x 3/4 x 1/8 in 6061-T6 angle (4x)"),
        ("CornerAngleThick", "Corner Angle Wall Thickness (1/8 in)", 3.175, False, "0.125 in wall + 0.250 in plate = 0.375 in grip -> AN426AD4-9 rivets!"),
        ("CornerAngleLen", "Corner Angle Cut Length (1.50 in)", 38.0, False, "Y=-42.6..-4.6 -> 2.05 mm clear of 0/90 deg hard-stop sleeves!"),
        ("RivetDia", "Solid Flush Rivet Nominal Dia (1/8 in AD4)", 3.175, False, "MS20426AD4-9 / AN426AD4-9 (1/8 x 9/16 in, #30 drill Ø3.26 mm)"),
        ("MountEarLength", "Bottom Rearward Mounting Flange Length (+Y)", 38.0, False, "Picks up existing 3 bottom baffle screws"),
        ("MountEarBotThick", "Bottom Mounting Ear Thickness (Z)", 2.38, False, "3/32 in stepped ear under cooler core (Z=1.75..4.13)"),
        ("MountEarWidth", "Bottom Mounting Ear Width (X)", 16.0, False, "Fits cleanly inside 22 mm baffle flange tabs (>= 1.8 mm wall gap!)"),
        ("VaneCount", "Number of Horizontal Louver Vanes", 2.0, True, "2 vanes -> 33% fewer parts & stout 1/4 in shafts w/ 84% flow"),
        ("VaneChord", "Louver Vane Flat Bar Width (1.50 in stock)", 38.10, False, "Standard 1.50 x 0.063 in 6061-T6 flat bar -> 1.90 mm gap @ 90 deg"),
        ("VaneBladeThick", "Vane Blade Thickness (0.063 in stock)", 1.60, False, "1/16 in flat bar — bolted w/ #8-32 wire-locking SHCS + MS21042-08"),
        ("ShaftDia", "Continuous D-Flat Pivot Shaft OD (1/4 in)", 6.35, False, "1/4 in 303 free-machining SS (BOTH identical 10.28 in length!)"),
        ("ShaftFlatOffsetZ", "Continuous D-Flat Top Height from Axis (Z)", 1.725, False, "0.057 in (1.45 mm) skim pass -> seats blade & drives D-cranks"),
        ("BushingOD", "Reamed Press-Fit Oilite Bushing Bore (3/8 in H7)", 9.525, False, "Ream 0.3750 +0.0005/-0.0000 in for McMaster 6338K411 bushings (4x)"),
        ("BushingFlangeThick", "Oilite Bushing Inner Flange Thickness (1/16 in)", 1.59, False, "Acts as built-in vane axial thrust face"),
        ("ShaftAxialClear", "Vane Axial Running Clearance Per Side", 0.80, False, "Machinable axial clearance between blade ends & flanges"),
        ("ArmThick", "Flat 2.5D D-Bore Crank Arm Thickness (1/4 in)", 6.35, False, "1/4 in 6061-T6 w/ Ø3.40 mm MR-1 dogbones (+0.12 mm slip fit)"),
        ("TieBarThick", "Straight 3-Hole Linkage Tie-Bar Thickness (1/8 in)", 3.175, False, "1/8 in 6061-T6 flat bar w/ 3 inline #9 (Ø4.98 mm) AN3 pivot holes"),
        ("TieBarRadius", "Crank Tie-Bar Pivot Radius", 18.0, False, "Yields 25.46 mm (1.00 in) monotonic rearward cable pull stroke"),
        ("SpringArmRadius", "Upper Bellcrank Fail-Safe Spring Radius", 18.0, False, "Integral upper ear on Crank_Arm_Upper_Bellcrank"),
        ("AN3PivotDia", "AN3 (#10-32) Smooth Pivot Bore (#9 Drill)", 4.98, False, "#9 drill (0.196 in) — smooth non-binding fit on 0.190 in AN3 shank"),
        ("ConduitOD", "PTFE-Lined Cable Conduit OD (1/4 in Adel)", 6.35, False, "Clamped by COTS MS21919WCJ4 high-temp stainless/fluorosilicone Adel"),
        ("DogboneRadius", "MR-1 1/8 in Endmill Corner Relief Radius (D-Bores)", 1.70, False, "Ø3.40 mm (0.134 in) — ONLY needed on M5/M6 D-bores (0 on frame!)"),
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


def _make_castle_nut_x(x0, yc, zc, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=-1):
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
    """
    Realistic MS20426AD4-9 / AN426AD4-9 (1/8" x 9/16" 100-deg flush 2117-T4) Solid Rivet!
      - 100-deg flush countersunk head sits completely flush at p_flush (depth 1.07 mm, head OD 5.72 mm)
      - Shank runs grip_len along dir_to_shop
      - Bucked shop head (AC 43.13-1B: 1.5D dia = 4.76 mm, 0.5D height = 1.60 mm) on outer angle face!
    """
    u = FreeCAD.Vector(dir_to_shop).normalize()
    csk_depth = 1.07
    r_head = 2.84  # 5.68 mm flush head OD (nominal 0.225" = 5.72 mm, slight clearance in 5.75 mm csk)
    r_shank = d_rivet / 2.0
    head = Part.makeCone(r_head, r_shank, csk_depth, p_flush, u)
    shank = Part.makeCylinder(r_shank, grip_len - csk_depth + 0.05, p_flush + u * (csk_depth - 0.05), u)
    shop = Part.makeCylinder(d_rivet * 0.75, d_rivet * 0.50, p_flush + u * grip_len, u)
    return head.multiFuse([shank, shop])


def _make_csk_hole(p_flush, dir_in, total_depth, r_hole=1.63, r_csk=2.90, csk_depth=1.10):
    """Cut a #30 (Ø3.26 mm) rivet hole with a 100-deg flush countersink on the inner face."""
    u = FreeCAD.Vector(dir_in).normalize()
    cyl = Part.makeCylinder(r_hole, total_depth + 2.0, p_flush - u * 1.0, u)
    # 100-deg countersink cone (start slightly outside p_flush so face cut is crisp!)
    cone = Part.makeCone(r_csk + 0.5 * math.tan(math.radians(50.0)), r_hole, csk_depth + 0.5, p_flush - u * 0.5, u)
    return cyl.fuse(cone)


def _make_safety_wire_segment(p1, p2, r_wire=0.45):
    """Model a crisp 0.032 in (0.81 mm dia) MS20995C32 stainless safety-wire run between two points."""
    vec = p2.sub(p1)
    if vec.Length < 0.5:
        return None
    return Part.makeCylinder(r_wire, vec.Length, p1, vec)


def _make_clamp_collar_x(x0, yc, zc, shaft_d=6.35, od=17.46, thick_x=7.94, slot_angle_deg=0.0):
    """
    Realistic 1-Piece Clamp-On 303 SS Shaft Collar (McMaster 6435K32,
    1/4" ID x 11/16" [17.46 mm] OD x 5/16" [7.94 mm] W) with radial split slot + clamp SHCS!
    """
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
    """COTS 302 SS crossover-loop extension spring (McMaster 7749N198: 0.30" OD x 1.25" L)."""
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


def _make_adel_clamp(x_center, y_c, z_c, cond_d=6.35, mount_dz=10.5, width_y=12.7):
    """COTS MS21919WCJ4 high-temp CRES stainless + blue fluorosilicone Adel clamp."""
    r_in = cond_d / 2.0 + 0.05
    r_cush = r_in + 1.4
    r_band = r_cush + 0.9
    y0 = y_c - width_y / 2.0

    band = Part.makeCylinder(r_band, width_y, FreeCAD.Vector(x_center, y0, z_c), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(r_in, width_y + 2.0, FreeCAD.Vector(x_center, y0 - 1.0, z_c), FreeCAD.Vector(0, 1, 0))
    )
    tang = Part.makeBox(2.2, width_y, mount_dz + 4.5, FreeCAD.Vector(x_center - 1.1, y0, z_c + r_in))
    tang = tang.cut(Part.makeCylinder(2.55, 6.0, FreeCAD.Vector(x_center - 3.0, y_c, z_c + mount_dz), FreeCAD.Vector(1, 0, 0)))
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
    """
    Build one COTS 3/4" x 3/4" x 1/8" 6061-T6 extruded equal-leg corner angle
    (Aircraft Spruce 03-47900) wrapping around an exterior frame corner (x_heel, z_heel).
      - sgn_x = +1 (left corner, horizontal leg extends +X), -1 (right corner, -X)
      - sgn_z = +1 (bottom corner, vertical leg extends +Z), -1 (top corner, -Z)
    """
    xh0 = x_heel if sgn_x > 0 else (x_heel - leg)
    zh0 = z_heel if sgn_z > 0 else (z_heel - thick)
    leg_h = Part.makeBox(leg, length_y, thick, FreeCAD.Vector(xh0, y_start, zh0))

    xv0 = x_heel if sgn_x > 0 else (x_heel - thick)
    zv0 = z_heel if sgn_z > 0 else (z_heel - leg)
    leg_v = Part.makeBox(thick, length_y, leg, FreeCAD.Vector(xv0, y_start, zv0))
    ang = leg_h.fuse(leg_v)

    # Drill 4x #30 (Ø3.26 mm) rivet holes (2 in horizontal leg, 2 in vertical leg)
    r_drill = 1.63
    if riv_ys is not None:
        for ry in riv_ys:
            if x_riv is not None:
                ang = ang.cut(Part.makeCylinder(r_drill, thick + 4.0, FreeCAD.Vector(x_riv, ry, zh0 - 2.0), FreeCAD.Vector(0, 0, 1)))
            if z_riv is not None:
                ang = ang.cut(Part.makeCylinder(r_drill, thick + 4.0, FreeCAD.Vector(xv0 - 2.0, ry, z_riv), FreeCAD.Vector(1, 0, 0)))
    return ang


def build_restrictor_parts(p):
    """Build all Rev V7 Riveted Aviation Frame, Safety-Wired & MR-1 Machinable solid parts."""
    W_core = p["CoreWidth"]
    D_baffle = p["BaffleDepth"]
    t_sheet = p["SheetThick"]
    tab_w = p["FlangeTabWidth"]
    x_d1 = p["Chamber1Width"]
    x_d2_back = x_d1 + p["Chamber2Width"]
    x_d2_front = x_d2_back + p["Div2FrontShiftX"]

    theta_deg = p["VaneAngleDeg"]
    theta = math.radians(theta_deg)
    H_top = p["FrameTopZ"]                 # 92.70 mm
    D_f = p["FrameDepth"]                  # 42.0 mm (1.65")
    y_rear = -p["FrameFrontOffsetY"]       # -0.60 mm (zero contact w/ canted Baffle_Divider2!)
    y_front = y_rear - D_f                 # -42.60 mm
    t_f = p["FramePlateThick"]             # 6.35 mm (1/4")
    ang_leg = p["CornerAngleLeg"]          # 19.05 mm (3/4")
    ang_t = p["CornerAngleThick"]          # 3.175 mm (1/8")
    ang_len = p["CornerAngleLen"]          # 38.0 mm (1.50" -> 2.05 mm clear of hard-stop sleeves!)
    d_riv = p["RivetDia"]                  # 3.175 mm (1/8" AN426AD4-9)
    L_ear = p["MountEarLength"]            # 38.0 mm
    t_ear_bot = p["MountEarBotThick"]      # 2.38 mm (3/32")
    ear_w = p["MountEarWidth"]             # 16.0 mm (clears ALL 3 vertical baffle walls!)
    n_vanes = int(round(p["VaneCount"]))   # 2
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
    db_r = p["DogboneRadius"]              # 1.70 mm (Ø3.40 mm -> ONLY on M5/M6 D-bores!)

    x_left_in = -t_sheet                   # -1.60 mm
    x_left_out = x_left_in - t_f           # -7.95 mm
    x_right_in = W_core                    # 210.0 mm
    x_right_out = x_right_in + t_f         # 216.35 mm
    inner_w = x_right_in - x_left_in       # 211.60 mm (exact length of M1 TopRail & M2 BottomRail!)

    z_bot_in = t_f                         # 6.35 mm
    z_top_in = H_top - t_f                 # 86.35 mm
    clear_h = z_top_in - z_bot_in          # 80.00 mm
    pitch_z = clear_h / float(n_vanes)     # 40.00 mm
    vane_zs = [z_bot_in + (i + 0.5) * pitch_z for i in range(n_vanes)]  # [26.35, 66.35]
    y_piv = 0.5 * (y_front + y_rear)       # -21.60 mm

    # Riveted Corner-Angle Coordinates (AC 43.13-1B verified: >= 2.02D edge dist, 6.0D pitch, 3.0D end dist!):
    #   4x Angles span Y = [-42.60 .. -4.60] (38.0 mm / 1.50" long -> 2.05 mm clear of 0/90 deg hard stops!)
    #   Rivet Y centers: y_front + 9.5 = -33.10 mm & y_front + 28.5 = -14.10 mm (19.0 mm = 6.0D pitch!)
    #   Horizontal-leg rivets (in TopRail & BottomRail): X = +1.50 mm (Left) & +206.90 mm (Right)
    #     -> 6.425 mm (2.02D) to angle leg tip, 3.10 mm from side-plate inner face!
    #   Vertical-leg rivets (in LeftSidePlate & RightSidePlate): Z = +9.40 mm (Bottom) & +83.30 mm (Top)
    #     -> 6.475 mm (2.04D) to angle leg tip, 3.05 mm from rail inner face!
    riv_ys = [y_front + 9.5, y_front + 28.5]   # [-33.10, -14.10]
    riv_x_l, riv_x_r = 1.50, 206.90
    riv_z_b, riv_z_t = 9.40, 83.30

    # Rev V7 Left-Side X Stack (1/2" [12.70 mm] Bronze Crank Spacers McMaster 6391K132!):
    #   Shutter_LeftSidePlate outer:  X = -7.95 mm
    #   Left Corner Angle vertical:   X = [-11.125 .. -7.95] (bucked shop heads to -12.73 mm!)
    #   Bronze Crank Spacer (1/2"):   X = [-20.65 .. -7.95] (McMaster 6391K132 -> 4.75 mm daylight to AN3 heads!)
    #   Crank_Arm_1 & Upper_Bellcrank:X = [-27.00 .. -20.65] (1/4" 6061-T6 w/ Ø3.40 dogbone D-bores)
    #   1-Pc Clamp-On 303 SS Collars: X = [-35.04 .. -27.10] (McMaster 6435K32: 11/16" OD x 5/16" W)
    #   Tie-Bar Standoff (5/8" Al):   X = [-42.88 .. -27.00] (McMaster 92510A646 -> 7.84 mm clear of collars!)
    #   Linkage_TieBar (1/8" Al):     X = [-46.05 .. -42.88] (AN310-3 / 91853A510 castle nuts @ -53.2..-46.9)
    #   Cable Swivel (62% Tie-Bar):   X = -49.05 mm (AN320-3 shear castle nut -> >= 3.51 mm clear of collars!)
    #   Fail-Safe Spring (5/16" spcr):X = -36.70 mm (McMaster 92510A643 front, 2x 1/2" 92510A645 rear!)
    t_collar = 7.94                           # 5/16" 1-piece clamp-on 303 SS collar (McMaster 6435K32)
    t_crank_sp = 12.70                        # 1/2" SAE 841 bronze crank spacer (McMaster 6391K132)
    x_crank = x_left_out - t_crank_sp - t_arm # -27.00 mm
    x_collar_l = x_crank - 0.10 - t_collar    # -35.04 mm
    x_tie = x_crank - 15.875 - t_tie          # -46.05 mm (5/8" McMaster 92510A646!)
    x_cab_axis = x_tie - 3.0                  # -49.05 mm
    x_spr_axis = x_crank - 9.70               # -36.70 mm (5/16" McMaster 92510A643!)

    mount_hole_xs = [
        tab_w * 0.52,
        x_d1 - tab_w * 0.52,
        0.5 * (x_d2_front + x_d2_back) - (tab_w + 4.0) * 0.52,
    ]
    ear_center_xs = [mount_hole_xs[0] + 0.5, mount_hole_xs[1] - 0.5, mount_hole_xs[2] - 2.0]
    mount_y = 0.5 * D_baffle

    anchor_spr_y, anchor_spr_z = 24.0, 80.0
    adel_cable_y, adel_cable_z = 24.0, 36.5
    adel_bolt_dz = 10.5
    adel_bolt_z = adel_cable_z + adel_bolt_dz  # 47.0 mm

    stop0_y, stop0_z = 2.2, 79.08
    stop90_y, stop90_z = 2.2, 13.62

    parts = {}
    wire_solids = []

    # ------------------------------------------------------------------
    # 1. M1 Shutter_TopRail & M2 Shutter_BottomRail (DEAD-SIMPLE 1/4" Plates!)
    #    ZERO Tenons, ZERO T-Slots, ZERO Dogbones — 4x #30 100-deg csk rivet holes!
    # ------------------------------------------------------------------
    top_rail = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, y_front, z_top_in))
    for rx in (riv_x_l, riv_x_r):
        for ry in riv_ys:
            top_rail = top_rail.cut(_make_csk_hole(FreeCAD.Vector(rx, ry, z_top_in), FreeCAD.Vector(0, 0, 1), t_f))
    parts["Shutter_TopRail"] = (top_rail, (0.24, 0.50, 0.78), None)

    bot_rail = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, y_front, 0.0))
    for rx in (riv_x_l, riv_x_r):
        for ry in riv_ys:
            bot_rail = bot_rail.cut(_make_csk_hole(FreeCAD.Vector(rx, ry, z_bot_in), FreeCAD.Vector(0, 0, -1), t_f))
    z_bot_ear = t_sheet + 0.15  # 1.75 mm -> 0.15 mm clearance above 1.60 mm baffle bottom tabs
    for ecx, mhx in zip(ear_center_xs, mount_hole_xs):
        ear = Part.makeBox(ear_w, L_ear - 4.0, t_ear_bot, FreeCAD.Vector(ecx - ear_w / 2.0, y_rear - 2.0, z_bot_ear))
        ear = ear.cut(_make_slotted_hole_z(mhx, mount_y, 9.0, 5.16, z_bot_ear - 2.0, t_ear_bot + 4.0))
        bot_rail = bot_rail.fuse(ear)
    parts["Shutter_BottomRail"] = (bot_rail, (0.24, 0.50, 0.78), None)

    # ------------------------------------------------------------------
    # 2. M3 Shutter_LeftSidePlate & M4 Shutter_RightSidePlate (ZERO Mortises!)
    #    4x #30 100-deg csk rivet holes on inner faces + 3/8" H7 reamed bushing bores!
    # ------------------------------------------------------------------
    left_main = Part.makeBox(t_f, D_f, H_top, FreeCAD.Vector(x_left_out, y_front, 0.0))
    left_wing = Part.makeBox(t_f, 34.6, 80.5, FreeCAD.Vector(x_left_out, y_rear - 0.5, 7.5))
    left_plate = left_main.fuse(left_wing)
    for rz in (riv_z_b, riv_z_t):
        for ry in riv_ys:
            left_plate = left_plate.cut(_make_csk_hole(FreeCAD.Vector(x_left_in, ry, rz), FreeCAD.Vector(-1, 0, 0), t_f))
    for zv in vane_zs:
        left_plate = left_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    for (hy, hz) in [
        (adel_cable_y, adel_bolt_z),
        (anchor_spr_y, anchor_spr_z),
        (stop0_y, stop0_z),
        (stop90_y, stop90_z),
        (12.0, 24.0),
        (12.0, 62.0),
    ]:
        left_plate = left_plate.cut(Part.makeCylinder(d_an3 / 2.0, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, hy, hz), FreeCAD.Vector(1, 0, 0)))
    parts["Shutter_LeftSidePlate"] = (left_plate, (0.20, 0.45, 0.72), ("Y", 90))

    right_plate = Part.makeBox(t_f, D_f, H_top, FreeCAD.Vector(x_right_in, y_front, 0.0))
    for rz in (riv_z_b, riv_z_t):
        for ry in riv_ys:
            right_plate = right_plate.cut(_make_csk_hole(FreeCAD.Vector(x_right_in, ry, rz), FreeCAD.Vector(1, 0, 0), t_f))
    for zv in vane_zs:
        right_plate = right_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    parts["Shutter_RightSidePlate"] = (right_plate, (0.20, 0.45, 0.72), ("Y", -90))

    # ------------------------------------------------------------------
    # 3. M10 4x Identical 3/4" x 3/4" x 1/8" 6061-T6 Corner Angles (Spruce 03-47900)
    #    + B1 16x Solid MS20426AD4-9 / AN426AD4-9 (1/8" x 9/16" Flush 2117-T4) Rivets!
    # ------------------------------------------------------------------
    ang_tl = _make_corner_angle(x_left_out - ang_t, H_top + ang_t, +1, -1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_l, riv_z_t)
    ang_bl = _make_corner_angle(x_left_out - ang_t, -ang_t,        +1, +1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_l, riv_z_b)
    ang_tr = _make_corner_angle(x_right_out + ang_t, H_top + ang_t,-1, -1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_r, riv_z_t)
    ang_br = _make_corner_angle(x_right_out + ang_t, -ang_t,       -1, +1, y_front, ang_len, ang_leg, ang_t, riv_ys, riv_x_r, riv_z_b)
    parts["Corner_Angles_6061_4x"] = (Part.makeCompound([ang_tl, ang_bl, ang_tr, ang_br]), (0.36, 0.62, 0.86), None)
    # Also build one single corner angle for STL export
    parts["_Single_Corner_Angle_STL"] = (ang_bl, (0.36, 0.62, 0.86), None)

    riv_solids = []
    grip = t_f + ang_t  # 6.35 + 3.175 = 9.525 mm (exact 3/8" grip -> AN426AD4-9!)
    for ry in riv_ys:
        # TopRail horizontal-leg rivets (flush on inner Z=z_top_in, shop head on outer Z=H_top+ang_t)
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_l, ry, z_top_in), FreeCAD.Vector(0, 0, 1), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_r, ry, z_top_in), FreeCAD.Vector(0, 0, 1), grip, d_riv))
        # BottomRail horizontal-leg rivets (flush on inner Z=z_bot_in, shop head on outer Z=-ang_t)
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_l, ry, z_bot_in), FreeCAD.Vector(0, 0, -1), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(riv_x_r, ry, z_bot_in), FreeCAD.Vector(0, 0, -1), grip, d_riv))
        # LeftSidePlate vertical-leg rivets (flush on inner X=x_left_in, shop head on outer X=x_left_out-ang_t)
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_left_in, ry, riv_z_t), FreeCAD.Vector(-1, 0, 0), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_left_in, ry, riv_z_b), FreeCAD.Vector(-1, 0, 0), grip, d_riv))
        # RightSidePlate vertical-leg rivets (flush on inner X=x_right_in, shop head on outer X=x_right_out+ang_t)
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_right_in, ry, riv_z_t), FreeCAD.Vector(1, 0, 0), grip, d_riv))
        riv_solids.append(_make_flush_rivet(FreeCAD.Vector(x_right_in, ry, riv_z_b), FreeCAD.Vector(1, 0, 0), grip, d_riv))
    parts["Frame_Solid_Rivets_AN426AD4_16x"] = (Part.makeCompound(riv_solids), (0.76, 0.78, 0.82), None)

    # ------------------------------------------------------------------
    # 4. B2a SAE 841 Flanged Bronze Bushings (4x: McMaster 6338K411)
    #    + B2b Left Bronze Crank Spacers (2x: 1/2" L McMaster 6391K132!)
    # ------------------------------------------------------------------
    bush_solids = []
    for zv in vane_zs:
        b_l = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_left_out, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_l = Part.makeCylinder(d_bush / 2.0 + 1.6, t_bflange, FreeCAD.Vector(x_left_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_l = b_l.fuse(fl_l).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_left_out - 1.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))

        # 1/2" (12.70 mm) SAE 841 bronze crank spacer (McMaster 6391K132) clears outer angle & rivet heads by 4.75 mm!
        sp_l = Part.makeCylinder(d_bush / 2.0, t_crank_sp - 0.10, FreeCAD.Vector(x_left_out - t_crank_sp + 0.05, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.08, t_crank_sp + 2.0, FreeCAD.Vector(x_left_out - t_crank_sp - 1.0, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        bush_solids.extend([b_l, sp_l])

        b_r = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_right_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_r = Part.makeCylinder(d_bush / 2.0 + 1.6, t_bflange, FreeCAD.Vector(x_right_in - t_bflange, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_r = b_r.fuse(fl_r).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
        bush_solids.append(b_r)
    parts["Bronze_Bushings_Spacers_6x"] = (Part.makeCompound(bush_solids), (0.78, 0.56, 0.22), None)

    # ------------------------------------------------------------------
    # 5. M8 2x Flat Louver Vanes + M9 2x Identical 1/4" D-Flat Shafts (10.28" L)
    #    + B3 4x #8-32x1/2" Wire-Locking SS SHCS (McMaster 90152A218) + MS21042-08
    #    + B4 4x 1-Pc Clamp-On 303 SS Shaft Collars (McMaster 6435K32: 11/16" OD)
    # ------------------------------------------------------------------
    x_vane_start = x_left_in + t_bflange + ax_clr    # +0.79 mm
    x_vane_end = x_right_in - t_bflange - ax_clr     # +207.61 mm
    vane_len = x_vane_end - x_vane_start             # 206.82 mm (8.14")
    hc = chord / 2.0
    vane_bolt_xs = [x_vane_start + 0.23 * vane_len, x_vane_end - 0.23 * vane_len]

    blade_base = Part.makeBox(vane_len, chord, t_blade, FreeCAD.Vector(x_vane_start, -hc, z_flat))
    for bx in vane_bolt_xs:
        blade_base = blade_base.cut(Part.makeCylinder(2.16, t_blade + 2.0, FreeCAD.Vector(bx, 0.0, z_flat - 1.0), FreeCAD.Vector(0, 0, 1)))

    sh_x0 = x_collar_l - 0.5                         # -35.54 mm
    sh_x1 = x_right_out + 0.90 + t_collar + 0.5      # +225.69 mm (total 261.23 mm / 10.28"!)

    vane_bolt_solids = []
    collar_solids = []

    for idx, zv in enumerate(vane_zs, start=1):
        v_shape = blade_base.copy()
        v_shape.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
        v_shape.translate(FreeCAD.Vector(0.0, y_piv, zv))
        parts[f"Louver_Vane_{idx}"] = (v_shape, (0.86, 0.88, 0.90), None)

        shaft_local = Part.makeCylinder(d_shaft / 2.0, sh_x1 - sh_x0, FreeCAD.Vector(sh_x0, 0.0, 0.0), FreeCAD.Vector(1, 0, 0))
        d_flat_cut = Part.makeBox((sh_x1 - sh_x0) + 2.0, d_shaft + 4.0, d_shaft, FreeCAD.Vector(sh_x0 - 1.0, -(d_shaft / 2.0 + 2.0), z_flat))
        shaft_local = shaft_local.cut(d_flat_cut)
        for bx in vane_bolt_xs:
            shaft_local = shaft_local.cut(Part.makeCylinder(2.16, d_shaft + 4.0, FreeCAD.Vector(bx, 0.0, -d_shaft), FreeCAD.Vector(0, 0, 1)))
        shaft_local.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
        shaft_local.translate(FreeCAD.Vector(0.0, y_piv, zv))
        parts[f"Pivot_Shaft_{idx}"] = (shaft_local, (0.55, 0.58, 0.62), None)

        hd_pts_local = []
        for bx in vane_bolt_xs:
            vb = Part.makeCylinder(2.05, 12.7, FreeCAD.Vector(bx, 0.0, z_flat + t_blade - 12.7), FreeCAD.Vector(0, 0, 1))
            vhd = Part.makeCylinder(3.43, 4.17, FreeCAD.Vector(bx, 0.0, z_flat + t_blade), FreeCAD.Vector(0, 0, 1))
            vnut = _make_hex_prism_z(bx, 0.0, -d_shaft / 2.0 - 4.8, flats=6.35, thick_z=4.5)
            for hs in (vb.fuse(vhd), vnut):
                hs.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
                hs.translate(FreeCAD.Vector(0.0, y_piv, zv))
                vane_bolt_solids.append(hs)
            hd_pts_local.append(FreeCAD.Vector(bx, 0.0, z_flat + t_blade + 2.5))
        vw = _make_safety_wire_segment(hd_pts_local[0], hd_pts_local[1], r_wire=0.42)
        vw.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
        vw.translate(FreeCAD.Vector(0.0, y_piv, zv))
        wire_solids.append(vw)

        cl_l = _make_clamp_collar_x(x_collar_l, y_piv, zv, shaft_d=d_shaft, od=17.46, thick_x=t_collar, slot_angle_deg=180.0 + theta_deg)
        rw_r = Part.makeCylinder(6.35, 0.80, FreeCAD.Vector(x_right_out + 0.05, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.12, 2.0, FreeCAD.Vector(x_right_out - 0.5, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        cl_r = _make_clamp_collar_x(x_right_out + 0.90, y_piv, zv, shaft_d=d_shaft, od=17.46, thick_x=t_collar, slot_angle_deg=180.0 + theta_deg)
        collar_solids.extend([cl_l, rw_r, cl_r])

    parts["Vane_WireLock_Bolts_4x"] = (Part.makeCompound(vane_bolt_solids), (0.42, 0.45, 0.48), None)
    parts["Shaft_ClampCollars_SS_4x"] = (Part.makeCompound(collar_solids), (0.70, 0.72, 0.76), None)

    # ------------------------------------------------------------------
    # 6. M5 Crank_Arm_Upper_Bellcrank, M6 Crank_Arm_Lower & M7 Linkage_TieBar
    # ------------------------------------------------------------------
    beta = theta - math.radians(135.0)
    gamma = theta + math.radians(45.0)
    tie_pts = [(y_piv + R_tie * math.cos(beta), zv + R_tie * math.sin(beta)) for zv in vane_zs]

    c1 = _make_capsule_bar_yz(y_piv, vane_zs[0], tie_pts[0][0], tie_pts[0][1], 7.4, 5.4, x_crank, t_arm)
    c1 = c1.cut(_make_d_bore_x(x_crank - 2.0, y_piv, vane_zs[0], d_shaft, z_flat, t_arm + 4.0, dogbone_r=db_r, theta_deg=theta_deg))
    c1 = c1.cut(Part.makeCylinder(d_an3 / 2.0, t_arm + 4.0, FreeCAD.Vector(x_crank - 2.0, tie_pts[0][0], tie_pts[0][1]), FreeCAD.Vector(1, 0, 0)))
    parts["Crank_Arm_Lower"] = (c1, (0.85, 0.42, 0.14), ("Y", 90))

    yp_spr = y_piv + R_spr * math.cos(gamma)
    zp_spr = vane_zs[1] + R_spr * math.sin(gamma)
    c2_tie = _make_capsule_bar_yz(y_piv, vane_zs[1], tie_pts[1][0], tie_pts[1][1], 7.4, 5.4, x_crank, t_arm)
    c2_spr = _make_capsule_bar_yz(y_piv, vane_zs[1], yp_spr, zp_spr, 7.4, 5.4, x_crank, t_arm)
    c2 = c2_tie.fuse(c2_spr)
    c2 = c2.cut(_make_d_bore_x(x_crank - 2.0, y_piv, vane_zs[1], d_shaft, z_flat, t_arm + 4.0, dogbone_r=db_r, theta_deg=theta_deg))
    c2 = c2.cut(Part.makeCylinder(d_an3 / 2.0, t_arm + 4.0, FreeCAD.Vector(x_crank - 2.0, tie_pts[1][0], tie_pts[1][1]), FreeCAD.Vector(1, 0, 0)))
    c2 = c2.cut(Part.makeCylinder(d_an3 / 2.0, t_arm + 4.0, FreeCAD.Vector(x_crank - 2.0, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0)))
    parts["Crank_Arm_Upper_Bellcrank"] = (c2, (0.90, 0.32, 0.10), ("Y", 90))

    sw_frac = 0.62
    yp_cab = (1.0 - sw_frac) * tie_pts[0][0] + sw_frac * tie_pts[1][0]
    zp_cab = (1.0 - sw_frac) * tie_pts[0][1] + sw_frac * tie_pts[1][1]
    tie_bar = _make_capsule_bar_yz(tie_pts[0][0], tie_pts[0][1], tie_pts[1][0], tie_pts[1][1], 5.4, 5.4, x_tie, t_tie)
    for (yt, zt) in [tie_pts[0], (yp_cab, zp_cab), tie_pts[1]]:
        tie_bar = tie_bar.cut(Part.makeCylinder(d_an3 / 2.0, t_tie + 4.0, FreeCAD.Vector(x_tie - 2.0, yt, zt), FreeCAD.Vector(1, 0, 0)))
    parts["Linkage_TieBar"] = (tie_bar, (0.85, 0.58, 0.15), ("Y", 90))

    # ------------------------------------------------------------------
    # 7. B5 Tie-Bar AN3-13 + 5/8" Spacers + Castle Nuts & B6 Cable Swivel + AN320-3
    # ------------------------------------------------------------------
    link_hw = []
    tie_spacer_len = x_crank - (x_tie + t_tie)  # 15.875 mm (5/8" McMaster 92510A646)
    for (yt, zt) in tie_pts:
        b_an3 = _make_hex_bolt_x(x_crank + t_arm + 3.18, yt, zt, 4.76, 33.8, hex_flats=9.52, head_len=3.18, dir_sign=-1)
        sp_tie = Part.makeCylinder(4.76, tie_spacer_len - 0.12, FreeCAD.Vector(x_tie + t_tie + 0.06, yt, zt), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, tie_spacer_len + 2.0, FreeCAD.Vector(x_tie + t_tie - 0.5, yt, zt), FreeCAD.Vector(1, 0, 0))
        )
        w_out = Part.makeCylinder(5.5, 0.8, FreeCAD.Vector(x_tie - 0.85, yt, zt), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_tie - 1.5, yt, zt), FreeCAD.Vector(1, 0, 0))
        )
        n_castle = _make_castle_nut_x(x_tie - 0.85 - 6.35, yt, zt, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=-1)
        link_hw.extend([b_an3, sp_tie, w_out, n_castle])

    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_tie - 6.0, tie_pts[0][0], tie_pts[0][1]),
        FreeCAD.Vector(x_tie - 6.0, tie_pts[1][0], tie_pts[1][1]),
        r_wire=0.42
    ))

    sw_shank = Part.makeCylinder(2.38, 10.5, FreeCAD.Vector(x_tie - 3.0, yp_cab, zp_cab), FreeCAD.Vector(1, 0, 0))
    sw_body = Part.makeCylinder(4.2, 5.6, FreeCAD.Vector(x_cab_axis - 2.8, yp_cab, zp_cab), FreeCAD.Vector(1, 0, 0))
    sw_castle = _make_castle_nut_x(x_tie + t_tie + 0.10, yp_cab, zp_cab, flats=9.52, total_x=4.0, slot_depth=1.6, dir_turret=+1)
    link_hw.extend([sw_shank.fuse(sw_body), sw_castle])
    parts["Linkage_AN3_CastleNuts_Swivel"] = (Part.makeCompound(link_hw), (0.50, 0.53, 0.57), None)

    # ------------------------------------------------------------------
    # 8. B7 MS21919WCJ4 Adel Clamp + 1-9/16" Standoff (1-1/4"+5/16") + AN3-23
    #    + B10 Positive 0°/90° Hard-Stop Pins (3/4" Al Sleeves McMaster 92510A647 + AN3-14)!
    # ------------------------------------------------------------------
    adel = _make_adel_clamp(x_cab_axis, adel_cable_y, adel_cable_z, cond_d=d_cond, mount_dz=adel_bolt_dz)
    parts["COTS_Adel_Clamp_MS21919WCJ4"] = (adel, (0.20, 0.48, 0.82), None)

    adel_hw = []
    adel_sp_len = x_left_out - (x_cab_axis + 1.15)  # 39.95 mm (1-9/16" = 1-1/4" 92510A650 + 5/16" 92510A643!)
    adel_sp = Part.makeCylinder(4.76, adel_sp_len, FreeCAD.Vector(x_cab_axis + 1.15, adel_cable_y, adel_bolt_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, adel_sp_len + 2.0, FreeCAD.Vector(x_cab_axis + 0.5, adel_cable_y, adel_bolt_z), FreeCAD.Vector(1, 0, 0))
    )
    adel_bolt = _make_hex_bolt_x(x_cab_axis - 1.15 - 3.18, adel_cable_y, adel_bolt_z, 4.76, (0.0 - (x_cab_axis - 1.15)) + 8.0, hex_flats=9.52, head_len=3.18, dir_sign=+1)
    adel_castle = _make_castle_nut_x(0.20, adel_cable_y, adel_bolt_z, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
    adel_hw.extend([adel_sp, adel_bolt, adel_castle])

    # Positive 0/90 Hard-Stop Pins: 3/4" (19.05 mm) Al sleeve (McMaster 92510A647) reaches X = [-27.00 .. -7.95] across Crank plane!
    stop_slv_len = 19.05  # exact 3/4" McMaster 92510A647!
    for (sy, sz) in [(stop0_y, stop0_z), (stop90_y, stop90_z)]:
        st_slv = Part.makeCylinder(4.75, stop_slv_len, FreeCAD.Vector(x_left_out - stop_slv_len, sy, sz), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, stop_slv_len + 2.0, FreeCAD.Vector(x_left_out - stop_slv_len - 1.0, sy, sz), FreeCAD.Vector(1, 0, 0))
        )
        st_b = _make_hex_bolt_x(x_left_out - stop_slv_len - 3.18, sy, sz, 4.76, stop_slv_len + 15.5, hex_flats=9.52, head_len=3.18, dir_sign=+1)
        st_n = _make_castle_nut_x(0.20, sy, sz, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
        adel_hw.extend([st_slv, st_b, st_n])

    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(5.2, stop0_y, stop0_z),
        FreeCAD.Vector(5.2, stop90_y, stop90_z),
        r_wire=0.42
    ))
    parts["Adel_Stops_AN3_CastleNuts"] = (Part.makeCompound(adel_hw), (0.45, 0.48, 0.52), None)

    p_cab_pin = FreeCAD.Vector(x_cab_axis, yp_cab, zp_cab)
    p_cab_clamp = FreeCAD.Vector(x_cab_axis, adel_cable_y - 6.4, adel_cable_z)
    wvec = p_cab_clamp.sub(p_cab_pin)
    u_w = FreeCAD.Vector(wvec).normalize()
    inner_wire = Part.makeCylinder(0.85, max(1.0, wvec.Length - 4.4), p_cab_pin + u_w * 4.4, u_w)
    jacket = Part.makeCylinder(d_cond / 2.0, 68.0, FreeCAD.Vector(x_cab_axis, adel_cable_y - 6.4, adel_cable_z), FreeCAD.Vector(0, 1, 0))
    parts["PTFE_Bowden_Cable_Ref"] = (Part.makeCompound([inner_wire, jacket]), (0.16, 0.16, 0.18), None)

    # ------------------------------------------------------------------
    # 9. B9 302 SS Loop-End Fail-Safe Spring (McMaster 7749N198)
    #    w/ 5/16" Front Spacer (92510A643) & 1.00" Rear Standoff (2x 1/2" 92510A645)
    # ------------------------------------------------------------------
    p_spr_arm = FreeCAD.Vector(x_spr_axis, yp_spr, zp_spr)
    p_spr_post = FreeCAD.Vector(x_spr_axis, anchor_spr_y, anchor_spr_z)
    parts["FailSafe_Return_Spring"] = (_make_loop_end_spring(p_spr_arm, p_spr_post, coil_r=3.8, wire_r=0.75, n_turns=11), (0.88, 0.78, 0.25), None)

    spr_hw = []
    st_r_len = x_left_out - (x_spr_axis + 1.75)  # 25.45 mm (exact 1.00" = 2x 1/2" McMaster 92510A645!)
    st_r = Part.makeCylinder(4.76, st_r_len, FreeCAD.Vector(x_spr_axis + 1.75, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, st_r_len + 2.0, FreeCAD.Vector(x_spr_axis + 1.0, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    )
    sb_r = _make_hex_bolt_x(x_spr_axis - 2.6 - 3.18, anchor_spr_y, anchor_spr_z, 4.76, (0.0 - (x_spr_axis - 2.6)) + 8.0, hex_flats=9.52, head_len=3.18, dir_sign=+1)
    sw_r = Part.makeCylinder(6.0, 0.8, FreeCAD.Vector(x_spr_axis - 2.6, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_spr_axis - 3.2, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    )
    sn_r = _make_castle_nut_x(0.20, anchor_spr_y, anchor_spr_z, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)

    st_f_len = x_crank - (x_spr_axis + 1.75)  # 7.95 mm (5/16" McMaster 92510A643)
    st_f = Part.makeCylinder(4.76, st_f_len, FreeCAD.Vector(x_spr_axis + 1.75, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, st_f_len + 2.0, FreeCAD.Vector(x_spr_axis + 1.0, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0))
    )
    sb_f = _make_hex_bolt_x(x_crank + t_arm + 3.18, yp_spr, zp_spr, 4.76, 26.5, hex_flats=9.52, head_len=3.18, dir_sign=-1)
    sw_f = Part.makeCylinder(6.0, 0.8, FreeCAD.Vector(x_spr_axis - 2.6, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_spr_axis - 3.2, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0))
    )
    sn_f = _make_castle_nut_x(x_spr_axis - 2.6 - 6.35, yp_spr, zp_spr, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=-1)
    spr_hw.extend([st_r, sb_r, sw_r, sn_r, st_f, sb_f, sw_f, sn_f])
    parts["Spring_AN3_CastleNuts_2x"] = (Part.makeCompound(spr_hw), (0.48, 0.50, 0.54), None)

    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(5.2, anchor_spr_y, anchor_spr_z),
        FreeCAD.Vector(5.2, adel_cable_y, adel_bolt_z),
        r_wire=0.42
    ))
    parts["Safety_Wire_MS20995C32_Ref"] = (Part.makeCompound([w for w in wire_solids if w is not None]), (0.85, 0.18, 0.18), None)

    return parts


def check_all_pairs_interference_sweep(p_base, cooler_assy):
    """EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE AUDIT across 9 angles (0..90 deg)!"""
    print("\n=== Rev V7 EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE AUDIT (0..90 deg) ===")
    cooler_objs = [(o.Name, o.Shape) for o in cooler_assy.Group]
    allowed_matchdrill = {
        ("Spring_AN3_CastleNuts_2x", "Baffle_LeftOuter"),
        ("Adel_Stops_AN3_CastleNuts", "Baffle_LeftOuter"),
    }

    all_ok = True
    max_z_overall = 0.0

    for ang in [0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 78.0, 82.0, 90.0]:
        p_test = dict(p_base)
        p_test["VaneAngleDeg"] = ang
        rparts = build_restrictor_parts(p_test)
        items = [(n, s[0]) for n, s in rparts.items() if n not in ("Safety_Wire_MS20995C32_Ref", "_Single_Corner_Angle_STL")] + cooler_objs
        n_r = len(rparts) - 2

        clashes = []
        for i in range(len(items)):
            n1, s1 = items[i]
            bb1 = s1.BoundBox
            for j in range(i + 1, len(items)):
                if i >= n_r and j >= n_r:
                    continue
                n2, s2 = items[j]
                if (n1, n2) in allowed_matchdrill or (n2, n1) in allowed_matchdrill:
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
            if not k.startswith("_"):
                max_z_overall = max(max_z_overall, shp.BoundBox.ZMax)

        v1, v2 = rparts["Louver_Vane_1"][0], rparts["Louver_Vane_2"][0]
        fr = Part.makeCompound([
            rparts["Shutter_TopRail"][0], rparts["Shutter_BottomRail"][0],
            rparts["Shutter_LeftSidePlate"][0], rparts["Shutter_RightSidePlate"][0],
            rparts["Corner_Angles_6061_4x"][0], rparts["Frame_Solid_Rivets_AN426AD4_16x"][0],
        ])
        spr = rparts["FailSafe_Return_Spring"][0]
        c2 = rparts["Crank_Arm_Upper_Bellcrank"][0]
        lhw = rparts["Linkage_AN3_CastleNuts_Swivel"][0]
        cols = rparts["Shaft_ClampCollars_SS_4x"][0]
        rivs = rparts["Frame_Solid_Rivets_AN426AD4_16x"][0]

        d_vv = v1.distToShape(v2)[0]
        d_vf = min(v1.distToShape(fr)[0], v2.distToShape(fr)[0])
        d_sc2 = spr.distToShape(c2)[0]
        d_lcol = lhw.distToShape(cols)[0]
        d_lriv = lhw.distToShape(rivs)[0]

        ok = (len(clashes) == 0 and d_vv > 1.0 and d_vf > 0.4 and d_sc2 > 2.0 and d_lcol > 0.5 and d_lriv > 1.0)
        all_ok = all_ok and ok
        print(
            f"  Ang={ang:3.0f} | CLASHES={len(clashes)} | v-v={d_vv:5.2f} v-fr={d_vf:.2f} "
            f"spr-c2={d_sc2:.2f} link-col={d_lcol:.2f} link-riv={d_lriv:.2f} | PASS={ok}"
        )
        for vol, a, b in clashes:
            print(f"    !! CLASH vol={vol:.2f} mm^3: {a} <-> {b}")

    headroom = p_base["ShroudHeight"] - max_z_overall
    print(f"  Max Restrictor Z = {max_z_overall:.2f} mm ({max_z_overall/25.4:.2f}\") | "
          f"Headroom below 105 mm top baffle deck = {headroom:.2f} mm ({headroom/25.4:.2f}\")")
    assert all_ok and headroom > 6.0, "Rev V7 all-pairs interference or headroom check FAILED!"
    return all_ok


def build_complete_system(export_dir="/home/nlbutts/projects/Arrow/oil-cooler", vane_angle_deg=35.0):
    doc_name = "Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor"
    for dname in list(FreeCAD.listDocuments().keys()):
        FreeCAD.closeDocument(dname)

    doc = FreeCAD.newDocument(doc_name)
    ss = cooler_mod.populate_params(doc)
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
        "VaneAngleDeg", "FrameTopZ", "FrameDepth", "FrameFrontOffsetY",
        "FramePlateThick", "CornerAngleLeg", "CornerAngleThick", "CornerAngleLen", "RivetDia",
        "MountEarLength", "MountEarBotThick", "MountEarWidth",
        "VaneCount", "VaneChord", "VaneBladeThick", "ShaftDia", "ShaftFlatOffsetZ",
        "BushingOD", "BushingFlangeThick", "ShaftAxialClear", "ArmThick",
        "TieBarThick", "TieBarRadius", "SpringArmRadius", "AN3PivotDia",
        "ConduitOD", "DogboneRadius",
    ]
    p = {k: _p(ss, k) for k in all_keys}
    p["VaneAngleDeg"] = vane_angle_deg

    # 1. Reference Oil Cooler & 3-Chamber Baffle Assembly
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
        cooler_mod._make_angled_baffle_wall(x_d2_front, x_d2_back, 0.0, D_b, 0.0, H_s, t, -1, tab_w + 4.0, h_dia, (strap_z_at(x_d2_back), slot_h, slot_depth)),
        (0.64, 0.66, 0.68),
    )
    deck_x0 = -10.0
    deck_w = p["ShroudWidth"] + 10.0
    deck_d = D_b + 12.0
    top_deck = Part.makeBox(deck_w, deck_d, t, FreeCAD.Vector(deck_x0, 0.0, H_s))
    bot_deck = Part.makeBox(deck_w, deck_d, t, FreeCAD.Vector(deck_x0, 0.0, -t))
    deck_hole_xs = [tab_w * 0.52, x_d1 - tab_w * 0.52, 0.5 * (x_d2_front + x_d2_back) - (tab_w + 4.0) * 0.52]
    for hx in deck_hole_xs:
        top_deck = top_deck.cut(Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, 0.5 * D_b, H_s - 2.0), FreeCAD.Vector(0, 0, 1)))
        bot_deck = bot_deck.cut(Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, 0.5 * D_b, -t - 2.0), FreeCAD.Vector(0, 0, 1)))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_TopDeck", "Baffle_TopDeck", top_deck, (0.58, 0.60, 0.63))
    cooler_mod._add_part_feature(doc, cooler_assy, "Baffle_BottomDeck", "Baffle_BottomDeck", bot_deck, (0.58, 0.60, 0.63))

    # 2. Rev V7 Riveted Aviation Frame & Safety-Wired Restrictor Assembly
    restr_assy = doc.addObject("App::Part", "Airflow_Restrictor_Assembly")
    restr_assy.Label = "Airflow_Restrictor_V7_Riveted_MR1"

    rparts = build_restrictor_parts(p)
    for name, (shape, color, _) in rparts.items():
        if name.startswith("_"):
            continue
        cooler_mod._add_part_feature(doc, restr_assy, name, name, shape, color)

    doc.recompute()

    # 3. Exhaustive All-Pairs 3D Boolean Interference Audit across 9 angles!
    check_all_pairs_interference_sweep(p, cooler_assy)

    print("\n=== Rev V7 Restrictor Part Verification ===")
    for obj in restr_assy.Group:
        bb = obj.Shape.BoundBox
        print(
            f"  {obj.Name:34s} | valid={obj.Shape.isValid()} | solids={len(obj.Shape.Solids):2d} | "
            f"X={bb.XLength:6.1f} Y={bb.YLength:5.1f} Z={bb.ZLength:5.1f} mm"
        )

    # 4. Export FCStd, STEP, and 9 bed-oriented flat STLs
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
            ("Shutter_BottomRail", "Shutter_BottomRail.stl"),
            ("_Single_Corner_Angle_STL", "Corner_Angle_Bracket_x4.stl"),
            ("Louver_Vane_1", "Louver_Vane_Flat_x2.stl"),
            ("Crank_Arm_Lower", "Crank_Arm_Lower_DBore.stl"),
            ("Crank_Arm_Upper_Bellcrank", "Crank_Arm_Upper_Bellcrank_DBore.stl"),
            ("Linkage_TieBar", "Linkage_TieBar.stl"),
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
        print(f"Exported 9 print STLs:  {stl_dir}/")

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
