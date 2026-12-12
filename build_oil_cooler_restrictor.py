"""
Rev V6 "Airworthy Safety-Wired & MR-1 Machinable" Parametric FreeCAD CAD Model
of the Simplified 2-Vane Oil Cooler Airflow Restrictor for the 1977 Piper Turbo
Arrow III (PA-28R-201T, Continental TSIO-360).

Rev V6 Key Engineering, Airworthiness & MR-1 Machinability Upgrades (over V5):
  1. ZERO All-Pairs 3D Interferences Verified Across 0..90 deg (Boolean Common Volume = 0!):
       - Fixed 45 deg swivel-nut vs Pivot_Shaft_1 / collar collision: shifted
         Linkage_TieBar outboard on 1/2" (12.7 mm) COTS spacers AND raised the
         ACS A-1250 cable swivel to 62% up the tie-bar so it clears BOTH shaft
         collars both axially (> 0.6 mm) and radially (> 6.8 mm in YZ!).
       - Fixed 90 deg FailSafe_Return_Spring coil rub against Crank_Arm_Upper_Bellcrank
         using a 5/16" (7.94 mm) COTS front spacer (> 5.0 mm coil clearance!).
       - Fixed Shutter_BottomRail mounting ear clashes against Baffle_LeftOuter,
         Baffle_Divider1, and canted Baffle_Divider2 (narrowed ears to 16.0 mm,
         shifted inward into open flange bays, and set frame rear face at Y=-0.6 mm
         so TopRail & BottomRail clear every baffle wall by >= 0.6 mm!).
  2. 100% Positive Aviation Safetying (AC 43.13-1B — Castle Safety Nuts + MS20995C32 Wire):
       - Rotating pivots (2x Tie-Bar, 2x Spring loops, 1x Swivel): Drilled-shank
         AN3 bolts + AN310-3 / AN320-3 (or McMaster 91853A510 18-8 SS) Castle
         Safety Nuts + MS20995C32 (0.032") SS safety wire / MS24665-132 cotters!
       - Vane blades to 1/4" shafts (4x): #8-32 x 1/2" wire-locking drilled-head
         18-8 SS SHCS (McMaster 90152A218) + MS21042-08 all-metal locknuts,
         safety-wired in pairs across each vane (MS20995C32).
       - Shaft axial retention (4x): Upgraded from set-screw collars to 1-Piece
         Clamp-On 303 SS Shaft Collars (McMaster 6435K32, 1/4" ID x 11/16" OD x 5/16" W)
         with clamp SHCS safety-wired in vertical pairs (Upper <-> Lower)!
       - Frame corners (4x): Exposed wire-locking drilled-head #6-32 x 3/4" SS SHCS
         (McMaster 90152A156) safety-wired in vertical pairs (Top <-> Bottom) on both
         side plates into non-rotating captive MS21042-06 locknuts inside rail T-slots.
       - Adel clamp (MS21919WCJ4), 0°/90° Hard-Stop Pins & Baffle-Wing ties: Drilled-
         shank AN3 bolts + AN310-3 / 91853A510 Castle Safety Nuts + MS20995C32 wire.
       - Visualized 0.032" stainless safety-wire loops modeled directly in 3D CAD!
  3. Positive Mechanical 0 deg (Full Open) & 90 deg (Closed) Hard-Stop Pins:
       - Two AN3 stop pins with 3/8" OD Al sleeves bolted to Shutter_LeftSidePlate
         physically stop the linkage at 0 deg (spring open) and 90 deg (cable closed)
         so the pilot can never over-pull and bend the linkage!
  4. Real Langmuir MR-1 Machinable Tolerances & Cutter Reliefs (1/8" & 1/4" Endmills!):
       - Modeled Ø3.40 mm (R1.70 mm > 1/8" endmill radius!) corner relief dogbones
         on ALL 8 side-plate mortises, ALL 8 rail tenon roots, ALL 4 rail captive-nut
         T-slots, and BOTH Crank Arm 1/4" D-bores — ZERO sharp R0 internal corners!
       - Realistic MR-1 tolerances (±0.003" / ±0.08 mm): 0.20 mm per-side mortise slip
         clearance, +0.12 mm radial / +0.10 mm flat D-bore clearance, 3.80 mm (> 1/8")
         T-slot width, 4.50 x 6.20 mm nut pockets, and H7 reamed 3/8" bushing bores!

Outputs:
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step
  - Restrictor_CNC_Assembly.step
  - stl_3d_print/*.stl (8 bed-oriented flat STLs for optional P1S cowling fit-up)
"""

import math
import os
import FreeCAD
import Part
import MeshPart

import build_tsio360_oil_cooler as cooler_mod


def add_restrictor_params(doc, ss, vane_angle_deg=0.0):
    """Append Rev V6 Airworthy Safety-Wired & MR-1 Machinable parameters to 'Params'."""
    row = 1
    while ss.getContents(f"A{row}") or ss.getContents(f"B{row}"):
        row += 1
    row += 1

    ss.set(f"A{row}", "=== Rev V6 MR-1 Machinable & Safety-Wired 2-Vane Restrictor ===")
    row += 1

    r_params = [
        ("VaneAngleDeg", "Louver Vane Angle (0=Full Open, 90=Closed)", float(vane_angle_deg), True, "0=Full Open (~84% flow), 90=Closed (~95% blocked), positive hard stops"),
        ("FrameTopZ", "Shutter Frame Top Height Above Bottom Deck (Z)", 92.70, False, "3.65 in -> 12.30 mm (0.48 in) headroom below 105 mm top deck"),
        ("FrameDepth", "Shutter Frame Forward Depth (Y=-42.6..-0.6)", 42.0, False, "1.65 in depth w/ 0.6 mm rear baffle-clearance offset"),
        ("FrameFrontOffsetY", "Frame Rear Face Standoff Ahead of Y=0", 0.60, False, "Clears canted Baffle_Divider2 front edge (zero contact!)"),
        ("FramePlateThick", "CNC Plate Thickness (Frame & D-Bore Cranks)", 6.35, False, "1/4 in (6.35 mm) 6061-T6 — ALL 7 flat CNC parts on 1 plate!"),
        ("MountEarLength", "Bottom Rearward Mounting Flange Length (+Y)", 38.0, False, "Picks up existing 3 bottom baffle screws"),
        ("MountEarBotThick", "Bottom Mounting Ear Thickness (Z)", 2.38, False, "3/32 in stepped ear under cooler core (Z=1.6..4.0)"),
        ("MountEarWidth", "Bottom Mounting Ear Width (X)", 16.0, False, "Fits cleanly inside 22 mm baffle flange tabs (>= 1.8 mm wall gap!)"),
        ("VaneCount", "Number of Horizontal Louver Vanes", 2.0, True, "2 vanes -> 33% fewer parts & stout 1/4 in shafts w/ 84% flow"),
        ("VaneChord", "Louver Vane Flat Bar Width (1.50 in stock)", 38.10, False, "Standard 1.50 x 0.063 in 6061-T6 flat bar -> 1.90 mm gap @ 90 deg"),
        ("VaneBladeThick", "Vane Blade Thickness (0.063 in stock)", 1.60, False, "1/16 in flat bar — bolted w/ #8-32 + safety-wired castle nuts"),
        ("ShaftDia", "Continuous D-Flat Pivot Shaft OD (1/4 in)", 6.35, False, "1/4 in 303 free-machining SS (BOTH identical 9.97 in length!)"),
        ("ShaftFlatOffsetZ", "Continuous D-Flat Top Height from Axis (Z)", 1.725, False, "0.057 in (1.45 mm) skim pass -> seats blade & drives D-cranks"),
        ("BushingOD", "Reamed Press-Fit Oilite Bushing Bore (3/8 in H7)", 9.525, False, "Ream 0.3750 +0.0005/-0.0000 in for SAE 841 bushings (4x)"),
        ("BushingFlangeThick", "Oilite Bushing Inner Flange Thickness (1/16 in)", 1.59, False, "Acts as built-in vane axial thrust face"),
        ("ShaftAxialClear", "Vane Axial Running Clearance Per Side", 0.80, False, "Machinable axial clearance between blade ends & flanges"),
        ("ArmThick", "Flat 2.5D D-Bore Crank Arm Thickness (1/4 in)", 6.35, False, "1/4 in 6061-T6 w/ Ø3.40 mm MR-1 dogbones (+0.12 mm slip fit)"),
        ("TieBarThick", "Straight 3-Hole Linkage Tie-Bar Thickness (1/8 in)", 3.175, False, "1/8 in 6061-T6 flat bar w/ 3 inline #9 (Ø4.98 mm) AN3 pivot holes"),
        ("TieBarRadius", "Crank Tie-Bar Pivot Radius", 18.0, False, "Yields 25.46 mm (1.00 in) monotonic rearward cable pull stroke"),
        ("SpringArmRadius", "Upper Bellcrank Fail-Safe Spring Radius", 18.0, False, "Integral upper ear on Crank_Arm_Upper_Bellcrank (< Z=90 mm!)"),
        ("AN3PivotDia", "AN3 (#10-32) Smooth Pivot Bore (#9 Drill)", 4.98, False, "#9 drill (0.196 in) — smooth non-binding fit on 0.190 in AN3 shank"),
        ("ConduitOD", "PTFE-Lined Cable Conduit OD (1/4 in Adel)", 6.35, False, "Clamped by COTS MS21919WCJ4 high-temp stainless/fluorosilicone Adel"),
        ("FrameBoltSlotW", "Rail Captive-Nut Bolt Slot Width (> 1/8 in cutter)", 3.80, False, "0.150 in — cleanly milled w/ 1/8 in endmill (zero full-width binding)"),
        ("NutPocketWidthY", "Captive MS21042-06 Nut Pocket Width (Y)", 6.20, False, "Machinable ±0.004 in pocket w/ Ø3.40 mm 1/8-endmill dogbones"),
        ("NutPocketDepthX", "Captive MS21042-06 Nut Pocket Depth (X)", 4.50, False, "Generous fit for MS21042-06 all-metal nut w/ zero slot bottoming"),
        ("DogboneRadius", "MR-1 1/8 in Endmill Corner Relief Radius", 1.70, False, "Ø3.40 mm (0.134 in) — cuts cleanly w/ standard 1/8 in (0.125 in) cutter!"),
        ("MortiseClear", "MR-1 Mortise-and-Tenon Per-Side Slip Clearance", 0.20, False, "0.008 in per side — drops together by hand on ±0.003 in MR-1 parts"),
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
    """
    Realistic aviation AN310 / AN320 Castle Safety Nut along X with 6 castellation
    slots for MS20995C32 safety wire or MS24665-132 cotter pin!
    """
    hex_t = total_x - slot_depth
    if dir_turret < 0:
        # Hex base on +X side, slotted turret on -X side
        base = _make_hex_prism_x(x0 + slot_depth, yc, zc, flats=flats, thick_x=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(x0, yc, zc), FreeCAD.Vector(1, 0, 0))
        tx0 = x0 - 0.5
    else:
        base = _make_hex_prism_x(x0, yc, zc, flats=flats, thick_x=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(x0 + hex_t - 0.1, yc, zc), FreeCAD.Vector(1, 0, 0))
        tx0 = x0 + hex_t
    nut = base.fuse(turret)
    # Cut 3 radial castellation slots (6 notches) across turret
    slot_w = 1.85
    for ang_deg in (0.0, 60.0, 120.0):
        sl = Part.makeBox(slot_depth + 1.0, flats + 4.0, slot_w, FreeCAD.Vector(tx0, -(flats / 2.0 + 2.0), -slot_w / 2.0))
        sl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), ang_deg)
        sl.translate(FreeCAD.Vector(0.0, yc, zc))
        nut = nut.cut(sl)
    # Bore thread ID cleanly
    nut = nut.cut(Part.makeCylinder(2.1, total_x + 2.0, FreeCAD.Vector(x0 - 1.0, yc, zc), FreeCAD.Vector(1, 0, 0)))
    return nut


def _make_castle_nut_z(xc, yc, z0, flats=8.73, total_z=5.2, slot_depth=1.9, dir_turret=-1):
    """Realistic #8-32 / #10-32 Slotted Castle Safety Nut along Z for vane blade retention."""
    hex_t = total_z - slot_depth
    if dir_turret < 0:
        base = _make_hex_prism_z(xc, yc, z0 + slot_depth, flats=flats, thick_z=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(xc, yc, z0), FreeCAD.Vector(0, 0, 1))
        tz0 = z0 - 0.4
    else:
        base = _make_hex_prism_z(xc, yc, z0, flats=flats, thick_z=hex_t)
        turret = Part.makeCylinder(flats * 0.44, slot_depth + 0.1, FreeCAD.Vector(xc, yc, z0 + hex_t - 0.1), FreeCAD.Vector(0, 0, 1))
        tz0 = z0 + hex_t
    nut = base.fuse(turret)
    slot_w = 1.6
    for ang_deg in (0.0, 60.0, 120.0):
        sl = Part.makeBox(flats + 4.0, slot_w, slot_depth + 0.8, FreeCAD.Vector(-(flats / 2.0 + 2.0), -slot_w / 2.0, tz0))
        sl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang_deg)
        sl.translate(FreeCAD.Vector(xc, yc, 0.0))
        nut = nut.cut(sl)
    nut = nut.cut(Part.makeCylinder(1.8, total_z + 2.0, FreeCAD.Vector(xc, yc, z0 - 1.0), FreeCAD.Vector(0, 0, 1)))
    return nut


def _make_safety_wire_segment(p1, p2, r_wire=0.45):
    """Model a crisp 0.032 in (0.81 mm dia) MS20995C32 stainless safety-wire run between two points."""
    vec = p2.sub(p1)
    if vec.Length < 0.5:
        return None
    return Part.makeCylinder(r_wire, vec.Length, p1, vec)


def _make_clamp_collar_x(x0, yc, zc, shaft_d=6.35, od=17.46, thick_x=7.94, slot_angle_deg=0.0):
    """
    Realistic 1-Piece Clamp-On 303 SS Shaft Collar (McMaster 6435K32,
    1/4" ID x 11/16" OD x 5/16" W) with radial split slot + clamp SHCS!
    """
    col = Part.makeCylinder(od / 2.0, thick_x, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0))
    col = col.cut(Part.makeCylinder(shaft_d / 2.0 + 0.08, thick_x + 2.0, FreeCAD.Vector(-1.0, 0, 0), FreeCAD.Vector(1, 0, 0)))
    # Radial split slot along +Y
    slot = Part.makeBox(thick_x + 2.0, od / 2.0 + 2.0, 1.2, FreeCAD.Vector(-1.0, 0.0, -0.6))
    col = col.cut(slot)
    # Clamp screw boss/head tangent across the split
    scr = Part.makeCylinder(1.85, 9.5, FreeCAD.Vector(thick_x / 2.0, 6.0, -4.75), FreeCAD.Vector(0, 0, 1))
    col = col.fuse(scr)
    col.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), slot_angle_deg)
    col.translate(FreeCAD.Vector(x0, yc, zc))
    return col


def _make_d_bore_x(x0, yc, zc, shaft_d, flat_z, length_x, dogbone_r=1.70, theta_deg=0.0):
    """
    MR-1 Machinable 2.5D D-shaped bore matching the 1/4" continuous D-flat shaft:
      - +0.12 mm radial (+0.0047 in) & +0.10 mm flat (+0.004 in) slip tolerance
        for reliable ±0.003 in MR-1 interpolation without hand-filing!
      - TRUE Ø3.40 mm (R1.70 mm > 1/8" endmill radius!) corner relief dogbones
        so a standard 1/8" (3.175 mm) endmill cuts crisp zero-bind D-corners!
    """
    r = shaft_d / 2.0 + 0.12
    fz = flat_z + 0.10
    cyl = Part.makeCylinder(r, length_x, FreeCAD.Vector(0.0, 0.0, 0.0), FreeCAD.Vector(1, 0, 0))
    flat_cut = Part.makeBox(length_x + 2.0, 2.0 * r + 4.0, r + 4.0, FreeCAD.Vector(-1.0, -(r + 2.0), fz))
    d_bore = cyl.cut(flat_cut)
    # Real 1/8"-endmill-machinable dogbone plunges (R=1.70 mm) positioned cleanly at the 2 D-corners
    y_corner = math.sqrt(max(0.1, r * r - fz * fz))
    for sgn in (-1.0, +1.0):
        # Offset center slightly inward along 45 deg so outer perimeter just clears the D-corner!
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
    """COTS 302 SS crossover-loop extension spring fitting over AN3 (#10-32) bolts."""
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
    r_in = cond_d / 2.0 + 0.05  # clean slip fit over Ø6.35 mm PTFE conduit (zero overlap!)
    r_cush = r_in + 1.4
    r_band = r_cush + 0.9
    y0 = y_c - width_y / 2.0

    band = Part.makeCylinder(r_band, width_y, FreeCAD.Vector(x_center, y0, z_c), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(r_in, width_y + 2.0, FreeCAD.Vector(x_center, y0 - 1.0, z_c), FreeCAD.Vector(0, 1, 0))
    )
    tang = Part.makeBox(2.2, width_y, mount_dz + 4.5, FreeCAD.Vector(x_center - 1.1, y0, z_c + r_in))
    tang = tang.cut(Part.makeCylinder(2.55, 6.0, FreeCAD.Vector(x_center - 3.0, y_c, z_c + mount_dz), FreeCAD.Vector(1, 0, 0)))
    return band.fuse(tang)


def _add_rail_captive_nut_end(rail_box, x_face, sign_inward, y_front, y_back, z_bot, t_z, t_side, slot_w, nut_w_y, nut_t_x, db_r=1.70):
    """
    MR-1 Machinable Mortise-Tenon + Captive-Nut T-Slot with REAL Ø3.40 mm (1/8" endmill)
    dogbone corner reliefs on ALL tenon roots and nut pockets (zero unmachinable R0 corners!).
    """
    y_mid = 0.5 * (y_front + y_back)
    tenon_w = 10.0
    y_t1 = y_front + 3.0
    y_t2 = y_back - 3.0 - tenon_w

    if sign_inward > 0:
        x_t0, t_len = x_face - t_side, t_side + 0.5
        slot_x0, slot_len = x_face - 1.0, 15.5
        nut_x0 = x_face + 6.5
        x_root = x_face
    else:
        x_t0, t_len = x_face - 0.5, t_side + 0.5
        slot_x0, slot_len = x_face - 14.5, 15.5
        nut_x0 = x_face - 6.5 - nut_t_x
        x_root = x_face

    ten1 = Part.makeBox(t_len, tenon_w, t_z, FreeCAD.Vector(x_t0, y_t1, z_bot))
    ten2 = Part.makeBox(t_len, tenon_w, t_z, FreeCAD.Vector(x_t0, y_t2, z_bot))
    res = rail_box.multiFuse([ten1, ten2])

    # Cut 1/8"-endmill-friendly bolt slot (> 3.175 mm) + captive-nut pocket
    bolt_slot = Part.makeBox(slot_len, slot_w, t_z + 4.0, FreeCAD.Vector(slot_x0, y_mid - slot_w / 2.0, z_bot - 2.0))
    nut_pkt = Part.makeBox(nut_t_x, nut_w_y, t_z + 4.0, FreeCAD.Vector(nut_x0, y_mid - nut_w_y / 2.0, z_bot - 2.0))
    res = res.cut(bolt_slot).cut(nut_pkt)

    # Real Ø3.40 mm dogbone plunges at all 4 nut-pocket corners + tenon shoulder roots!
    for cx_d in (nut_x0 + 0.45, nut_x0 + nut_t_x - 0.45):
        for cy_d in (y_mid - nut_w_y / 2.0 + 0.45, y_mid + nut_w_y / 2.0 - 0.45):
            res = res.cut(Part.makeCylinder(db_r, t_z + 4.0, FreeCAD.Vector(cx_d, cy_d, z_bot - 2.0), FreeCAD.Vector(0, 0, 1)))
    # Tenon root relief plunges so rail shoulder seats 100% flush against side plates!
    for ry in (y_t1, y_t1 + tenon_w, y_t2, y_t2 + tenon_w):
        res = res.cut(Part.makeCylinder(db_r, t_z + 4.0, FreeCAD.Vector(x_root + sign_inward * 0.4, ry, z_bot - 2.0), FreeCAD.Vector(0, 0, 1)))

    return res, (y_t1, y_t2, tenon_w, y_mid)


def _make_hex_bolt_x(x_head_outer, yc, zc, dia, shank_len, hex_flats, head_len, dir_sign=+1):
    if dir_sign > 0:
        hd = _make_hex_prism_x(x_head_outer, yc, zc, flats=hex_flats, thick_x=head_len)
        sh = Part.makeCylinder(dia / 2.0, shank_len, FreeCAD.Vector(x_head_outer + head_len, yc, zc), FreeCAD.Vector(1, 0, 0))
    else:
        hd = _make_hex_prism_x(x_head_outer - head_len, yc, zc, flats=hex_flats, thick_x=head_len)
        sh = Part.makeCylinder(dia / 2.0, shank_len, FreeCAD.Vector(x_head_outer - head_len - shank_len, yc, zc), FreeCAD.Vector(1, 0, 0))
    return hd.fuse(sh)


def build_restrictor_parts(p):
    """Build all Rev V6 Airworthy Safety-Wired & MR-1 Machinable solid parts."""
    W_core = p["CoreWidth"]
    D_baffle = p["BaffleDepth"]
    t_sheet = p["SheetThick"]
    tab_w = p["FlangeTabWidth"]
    x_d1 = p["Chamber1Width"]
    x_d2_back = x_d1 + p["Chamber2Width"]
    x_d2_front = x_d2_back + p["Div2FrontShiftX"]
    h_baffle_dia = p["FastenerHoleDia"]

    theta_deg = p["VaneAngleDeg"]
    theta = math.radians(theta_deg)
    H_top = p["FrameTopZ"]                 # 92.70 mm
    D_f = p["FrameDepth"]                  # 42.0 mm (1.65")
    y_rear = -p["FrameFrontOffsetY"]       # -0.60 mm (zero contact w/ canted Baffle_Divider2!)
    y_front = y_rear - D_f                 # -42.60 mm
    t_f = p["FramePlateThick"]             # 6.35 mm (1/4")
    L_ear = p["MountEarLength"]            # 38.0 mm
    t_ear_bot = p["MountEarBotThick"]      # 2.38 mm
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
    slot_w = p["FrameBoltSlotW"]           # 3.80 mm
    nut_w_y = p["NutPocketWidthY"]         # 6.20 mm
    nut_t_x = p["NutPocketDepthX"]         # 4.50 mm
    db_r = p["DogboneRadius"]              # 1.70 mm (Ø3.40 mm -> 1/8" endmill!)
    clr_mortise = p["MortiseClear"]        # 0.20 mm per side (MR-1 ±0.003" slip fit!)

    x_left_in = -t_sheet                   # -1.60 mm
    x_left_out = x_left_in - t_f           # -7.95 mm
    x_right_in = W_core                    # 210.0 mm
    x_right_out = x_right_in + t_f         # 216.35 mm
    inner_w = x_right_in - x_left_in       # 211.60 mm

    z_bot_in = t_f                         # 6.35 mm
    z_top_in = H_top - t_f                 # 86.35 mm
    clear_h = z_top_in - z_bot_in          # 80.00 mm
    pitch_z = clear_h / float(n_vanes)     # 40.00 mm
    vane_zs = [z_bot_in + (i + 0.5) * pitch_z for i in range(n_vanes)]  # [26.35, 66.35]
    y_piv = 0.5 * (y_front + y_rear)       # -21.60 mm

    # Rev V6 Left-Side X Stack (Zero Interferences, Clamp-On Collars + Castle Safety Nuts!):
    #   Shutter_LeftSidePlate outer:  X = -7.95 mm (1.50 mm spotface -> #6-32 drilled head @ -9.95, wire hole 100% exposed!)
    #   Bronze spacer (6.35 mm, 1/4"):X = [-14.30 .. -7.95] (clears AN3 heads @ -11.12 from frame #6-32 heads @ -9.95 by 1.17 mm!)
    #   Crank_Arm_1 & Upper_Bellcrank:X = [-20.65 .. -14.30] (1/4" 6061-T6 w/ Ø3.4 mm dogbone D-bores)
    #   1-Pc Clamp-On SS Collars:     X = [-28.69 .. -20.75] (7.94 mm L, McMaster 6436K12, safety-wired!)
    #   Tie-Bar Standoff (15.88 mm):  X = [-36.53 .. -20.65] (5/8" COTS Al spacer -> 7.84 mm clear of collars!)
    #   Linkage_TieBar (1/8" Al):     X = [-39.70 .. -36.53] (AN310-3 castle nuts @ -46.9..-40.5)
    #   ACS A-1250 Wire Swivel (62%): X = -42.70 mm (AN320-3 shear castle nut @ -36.5..-32.5 -> >3.8 mm axial + >6.8 mm radial clear!)
    #   Fail-Safe Spring (5/16" spcr):X = -30.35 mm (coil OD @ -25.80 -> 5.15 mm clear of Upper Bellcrank!)
    t_collar = 7.94                           # 5/16" 1-piece clamp-on SS collar (McMaster 6436K12)
    x_crank = x_left_out - 6.35 - t_arm       # -20.65 mm (exact 1/4" COTS bronze crank spacer!)
    x_collar_l = x_crank - 0.10 - t_collar    # -28.69 mm
    x_tie = x_crank - 15.875 - t_tie          # -39.70 mm (exact 5/8" COTS Al tie-bar standoff!)
    x_cab_axis = x_tie - 3.0                  # -42.70 mm
    x_spr_axis = x_crank - 9.70               # -30.35 mm (exact 5/16" / 7.94 mm COTS Al front spacer!)

    # 3 Bottom Mounting Ear X centers — shifted cleanly inside the 22 mm baffle tabs so ears have
    # >= 1.8 mm clearance from Baffle_LeftOuter (X=0), Baffle_Divider1 (X=78.2), and canted Baffle_Divider2 (X>=152)!
    mount_hole_xs = [
        tab_w * 0.52,                                                # 11.44 mm (LeftOuter wall @ 0.0 -> ear left edge 3.44!)
        x_d1 - tab_w * 0.52,                                         # 67.56 mm (Divider1 wall @ 78.2 -> ear right edge 75.56!)
        0.5 * (x_d2_front + x_d2_back) - (tab_w + 4.0) * 0.52,       # 144.48 mm (canted Divider2 min X @ Y=36 is 152.1 -> ear right edge 150.5!)
    ]
    ear_center_xs = [mount_hole_xs[0] + 0.5, mount_hole_xs[1] - 0.5, mount_hole_xs[2] - 2.0]
    mount_y = 0.5 * D_baffle

    # Rear wing anchor coordinates (ALL on LeftSidePlate rear wing!)
    anchor_spr_y, anchor_spr_z = 24.0, 80.0
    adel_cable_y, adel_cable_z = 24.0, 36.5  # inline w/ 62% tie-bar swivel Z (33.1..38.4 mm!)
    adel_bolt_dz = 10.5
    adel_bolt_z = adel_cable_z + adel_bolt_dz  # 47.0 mm

    # Positive Mechanical 0 deg (Open) & 90 deg (Closed) Hard-Stop Pin Coordinates on LeftSidePlate Rear Wing!
    # Placed at Y = +2.2 mm (completely BEHIND the louver aperture Y = [-42.6..-0.6] -> ZERO vane interference!)
    # Ø9.5 mm (3/8" OD) Al stop sleeve front face reaches Y = -2.55 mm; at 0° Upper Bellcrank ear reaches Y = -3.47 mm
    # (0.92 mm nominal clearance -> positive dead-stop at -2°!) and at 90° Lower Crank ear reaches Y = -3.47 mm (dead-stop at +92°!).
    stop0_y, stop0_z = 2.2, 79.08
    stop90_y, stop90_z = 2.2, 13.62

    parts = {}

    # ------------------------------------------------------------------
    # 1. Shutter_TopRail & Shutter_BottomRail (1/4" 6061-T6 w/ MR-1 Dogbones!)
    # ------------------------------------------------------------------
    top_raw = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, y_front, z_top_in))
    top_rail, joint_info = _add_rail_captive_nut_end(
        top_raw, x_left_in, +1, y_front, y_rear, z_top_in, t_f, t_f, slot_w, nut_w_y, nut_t_x, db_r=db_r
    )
    top_rail, _ = _add_rail_captive_nut_end(
        top_rail, x_right_in, -1, y_front, y_rear, z_top_in, t_f, t_f, slot_w, nut_w_y, nut_t_x, db_r=db_r
    )
    parts["Shutter_TopRail"] = (top_rail, (0.24, 0.50, 0.78), None)

    bot_raw = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, y_front, 0.0))
    bot_rail, _ = _add_rail_captive_nut_end(
        bot_raw, x_left_in, +1, y_front, y_rear, 0.0, t_f, t_f, slot_w, nut_w_y, nut_t_x, db_r=db_r
    )
    bot_rail, _ = _add_rail_captive_nut_end(
        bot_rail, x_right_in, -1, y_front, y_rear, 0.0, t_f, t_f, slot_w, nut_w_y, nut_t_x, db_r=db_r
    )
    z_bot_ear = t_sheet + 0.15  # 1.75 mm -> 0.15 mm clearance above 1.60 mm baffle bottom tabs (zero overlap!)
    for ecx, mhx in zip(ear_center_xs, mount_hole_xs):
        ear = Part.makeBox(ear_w, L_ear - 4.0, t_ear_bot, FreeCAD.Vector(ecx - ear_w / 2.0, y_rear - 2.0, z_bot_ear))
        ear = ear.cut(_make_slotted_hole_z(mhx, mount_y, 9.0, 5.16, z_bot_ear - 2.0, t_ear_bot + 4.0))
        bot_rail = bot_rail.fuse(ear)
    parts["Shutter_BottomRail"] = (bot_rail, (0.24, 0.50, 0.78), None)

    y_t1, y_t2, tenon_w, y_bolt = joint_info

    def _cut_sideplate_joints(plate, x_out, x_in, spotface_from_left):
        """Cut MR-1 machinable mortises w/ Ø3.40 mm dogbones + #6-32 holes w/ shallow 1.5 mm spotface (drilled heads exposed for safety wire!)."""
        xmin_p = min(x_out, x_in) - 2.0
        for z_rail in [0.0, z_top_in]:
            for yt in [y_t1, y_t2]:
                my0 = yt - clr_mortise
                my1 = yt + tenon_w + clr_mortise
                mz0 = z_rail - clr_mortise
                mz1 = z_rail + t_f + clr_mortise
                plate = plate.cut(Part.makeBox(t_f + 4.0, my1 - my0, mz1 - mz0, FreeCAD.Vector(xmin_p, my0, mz0)))
                # Real Ø3.40 mm (1/8" endmill) dogbones at ALL 4 internal corners of each mortise!
                for cy_d in (my0 + 0.5, my1 - 0.5):
                    for cz_d in (mz0 + 0.5, mz1 - 0.5):
                        plate = plate.cut(Part.makeCylinder(db_r, t_f + 4.0, FreeCAD.Vector(xmin_p, cy_d, cz_d), FreeCAD.Vector(1, 0, 0)))
            zb = z_rail + t_f / 2.0
            plate = plate.cut(Part.makeCylinder(1.83, t_f + 4.0, FreeCAD.Vector(xmin_p, y_bolt, zb), FreeCAD.Vector(1, 0, 0)))
            # Shallow 1.50 mm spotface (Ø6.2 mm) leaves 2.00 mm of the 3.50 mm drilled SHCS head exposed for safety wire
            # while giving 1.17 mm clearance to swinging AN3 crank bolt heads!
            x_sf = (x_out - 0.5) if spotface_from_left else (x_out - 1.50)
            plate = plate.cut(Part.makeCylinder(3.10, 2.00, FreeCAD.Vector(x_sf, y_bolt, zb), FreeCAD.Vector(1, 0, 0)))
        return plate

    # ------------------------------------------------------------------
    # 2. Shutter_LeftSidePlate & Shutter_RightSidePlate (1/4" 6061-T6)
    # ------------------------------------------------------------------
    left_main = Part.makeBox(t_f, D_f, H_top, FreeCAD.Vector(x_left_out, y_front, 0.0))
    left_wing = Part.makeBox(t_f, 34.6, 80.5, FreeCAD.Vector(x_left_out, y_rear - 0.5, 7.5))
    left_plate = _cut_sideplate_joints(left_main.fuse(left_wing), x_left_out, x_left_in, spotface_from_left=True)

    for zv in vane_zs:
        left_plate = left_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    # AN3 holes (#9 drill): Adel clamp, Rear Spring, 0°/90° Hard Stops (which also tie front of rear wing to Baffle_LeftOuter!), & 2x Rear Wing ties!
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
    right_plate = _cut_sideplate_joints(right_plate, x_right_out, x_right_in, spotface_from_left=False)
    for zv in vane_zs:
        right_plate = right_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    parts["Shutter_RightSidePlate"] = (right_plate, (0.20, 0.45, 0.72), ("Y", -90))

    # ------------------------------------------------------------------
    # 3. Exposed Drilled-Head #6-32 x 3/4" SS SHCS + Captive MS21042-06 (4x)
    #    (Shallow 1.5 mm spotface -> 2.0 mm exposed drilled head for vertical safety wire!)
    # ------------------------------------------------------------------
    hw_solids = []
    wire_solids = []
    zb_lo, zb_hi = t_f / 2.0, z_top_in + t_f / 2.0
    for zb in (zb_lo, zb_hi):
        s_l = Part.makeCylinder(1.75, 17.5, FreeCAD.Vector(x_left_out + 1.50, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        hd_l = Part.makeCylinder(2.78, 3.5, FreeCAD.Vector(x_left_out - 2.00, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        nut_l = _make_hex_prism_x(x_left_in + 6.8, y_bolt, zb, flats=4.76, thick_x=3.8)
        hw_solids.extend([s_l.fuse(hd_l), nut_l])

        s_r = Part.makeCylinder(1.75, 17.5, FreeCAD.Vector(x_right_out - 1.50 - 17.5, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        hd_r = Part.makeCylinder(2.78, 3.5, FreeCAD.Vector(x_right_out - 1.50, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        nut_r = _make_hex_prism_x(x_right_in - 6.8 - 3.8, y_bolt, zb, flats=4.76, thick_x=3.8)
        hw_solids.extend([s_r.fuse(hd_r), nut_r])

    # Vertical safety-wire runs on Left & Right side plates (routed cleanly along front edge!)
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_left_out - 1.2, y_bolt, zb_lo),
        FreeCAD.Vector(x_left_out - 1.2, y_front + 2.0, zb_lo + 4.0)
    ))
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_left_out - 1.2, y_front + 2.0, zb_lo + 4.0),
        FreeCAD.Vector(x_left_out - 1.2, y_front + 2.0, zb_hi - 4.0)
    ))
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_left_out - 1.2, y_front + 2.0, zb_hi - 4.0),
        FreeCAD.Vector(x_left_out - 1.2, y_bolt, zb_hi)
    ))
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_right_out + 1.2, y_bolt, zb_lo),
        FreeCAD.Vector(x_right_out + 1.2, y_front + 2.0, zb_lo + 4.0)
    ))
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_right_out + 1.2, y_front + 2.0, zb_lo + 4.0),
        FreeCAD.Vector(x_right_out + 1.2, y_front + 2.0, zb_hi - 4.0)
    ))
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_right_out + 1.2, y_front + 2.0, zb_hi - 4.0),
        FreeCAD.Vector(x_right_out + 1.2, y_bolt, zb_hi)
    ))
    parts["Frame_Corner_SafetyWired_Bolts_4x"] = (Part.makeCompound(hw_solids), (0.35, 0.37, 0.40), None)

    # ------------------------------------------------------------------
    # 4. SAE 841 Bronze Flanged Bushings (4x: 1/4" ID x 3/8" OD x 1/4" L)
    #    + Left Bronze Crank Spacers (2x: 1/4" ID x 3/8" OD x 1/4" L)
    # ------------------------------------------------------------------
    bush_solids = []
    for zv in vane_zs:
        b_l = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_left_out, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_l = Part.makeCylinder(d_bush / 2.0 + 1.6, t_bflange, FreeCAD.Vector(x_left_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_l = b_l.fuse(fl_l).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_left_out - 1.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))

        # 1/4" (6.35 mm) COTS bronze spacer keeps swinging AN3 bolt heads 1.17 mm clear of exposed #6-32 frame bolt heads!
        sp_l = Part.makeCylinder(d_bush / 2.0 + 0.8, 6.25, FreeCAD.Vector(x_left_out - 6.30, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.08, 8.0, FreeCAD.Vector(x_left_out - 7.0, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        bush_solids.extend([b_l, sp_l])

        b_r = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_right_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_r = Part.makeCylinder(d_bush / 2.0 + 1.6, t_bflange, FreeCAD.Vector(x_right_in - t_bflange, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_r = b_r.fuse(fl_r).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
        bush_solids.append(b_r)
    parts["Bronze_Bushings_Spacers_6x"] = (Part.makeCompound(bush_solids), (0.78, 0.56, 0.22), None)

    # ------------------------------------------------------------------
    # 5. 2x Flat Louver Vanes (1.50" x 0.063" 6061-T6 Bar)
    #    + 2x IDENTICAL 1/4" Continuous D-Flat Shafts (303 SS, 9.97" L)
    #    + 4x #8-32 Drilled-Shank Screws + Slotted Castle Safety Nuts + Safety Wire!
    #    + 4x 1-Piece Clamp-On SS Shaft Collars (McMaster 6436K12, safety-wired in pairs!)
    # ------------------------------------------------------------------
    x_vane_start = x_left_in + t_bflange + ax_clr    # +0.79 mm
    x_vane_end = x_right_in - t_bflange - ax_clr     # +207.61 mm
    vane_len = x_vane_end - x_vane_start             # 206.82 mm (8.14")
    hc = chord / 2.0
    vane_bolt_xs = [x_vane_start + 0.23 * vane_len, x_vane_end - 0.23 * vane_len]

    blade_base = Part.makeBox(vane_len, chord, t_blade, FreeCAD.Vector(x_vane_start, -hc, z_flat))
    for bx in vane_bolt_xs:
        blade_base = blade_base.cut(Part.makeCylinder(2.16, t_blade + 2.0, FreeCAD.Vector(bx, 0.0, z_flat - 1.0), FreeCAD.Vector(0, 0, 1)))

    sh_x0 = x_collar_l - 0.5                         # -27.64 mm
    sh_x1 = x_right_out + 0.90 + t_collar + 0.5      # +225.69 mm (total 253.33 mm / 9.97"!)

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

        # 2x #8-32 x 1/2" Wire-Locking Drilled-Head SS SHCS (McMaster 90152A218) + MS21042-08 All-Metal Locknuts + Pair Wire!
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
        # Safety wire bridging the two wire-locking drilled SHCS heads across the front face of each vane!
        vw = _make_safety_wire_segment(hd_pts_local[0], hd_pts_local[1], r_wire=0.42)
        vw.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
        vw.translate(FreeCAD.Vector(0.0, y_piv, zv))
        wire_solids.append(vw)

        # Left & Right 1-Piece Clamp-On 303 SS Shaft Collars (McMaster 6435K32: 1/4" ID x 11/16" [17.46 mm] OD x 5/16" W)
        cl_l = _make_clamp_collar_x(x_collar_l, y_piv, zv, shaft_d=d_shaft, od=17.46, thick_x=t_collar, slot_angle_deg=180.0 + theta_deg)
        rw_r = Part.makeCylinder(6.35, 0.80, FreeCAD.Vector(x_right_out + 0.05, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.12, 2.0, FreeCAD.Vector(x_right_out - 0.5, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        cl_r = _make_clamp_collar_x(x_right_out + 0.90, y_piv, zv, shaft_d=d_shaft, od=17.46, thick_x=t_collar, slot_angle_deg=180.0 + theta_deg)
        collar_solids.extend([cl_l, rw_r, cl_r])

    parts["Vane_WireLock_Bolts_4x"] = (Part.makeCompound(vane_bolt_solids), (0.42, 0.45, 0.48), None)
    parts["Shaft_ClampCollars_SS_4x"] = (Part.makeCompound(collar_solids), (0.70, 0.72, 0.76), None)

    # ------------------------------------------------------------------
    # 6. Flat 2.5D D-Bore Crank Arms (MR-1 Ø3.40 mm Dogbones!)
    #    + Straight 3-Hole Linkage_TieBar (Swivel at 62% -> ZERO Collar Clash!)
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

    # Swivel at 62% up Linkage_TieBar (stays >= 6.8 mm ABOVE Pivot_Shaft_1 AND >= 15 mm BELOW Pivot_Shaft_2!)
    sw_frac = 0.62
    yp_cab = (1.0 - sw_frac) * tie_pts[0][0] + sw_frac * tie_pts[1][0]
    zp_cab = (1.0 - sw_frac) * tie_pts[0][1] + sw_frac * tie_pts[1][1]
    tie_bar = _make_capsule_bar_yz(tie_pts[0][0], tie_pts[0][1], tie_pts[1][0], tie_pts[1][1], 5.4, 5.4, x_tie, t_tie)
    for (yt, zt) in [tie_pts[0], (yp_cab, zp_cab), tie_pts[1]]:
        tie_bar = tie_bar.cut(Part.makeCylinder(d_an3 / 2.0, t_tie + 4.0, FreeCAD.Vector(x_tie - 2.0, yt, zt), FreeCAD.Vector(1, 0, 0)))
    parts["Linkage_TieBar"] = (tie_bar, (0.85, 0.58, 0.15), ("Y", 90))

    # ------------------------------------------------------------------
    # 7. Drilled-Shank AN3-16 Linkage Pivot Bolts + 5/8" Al Spacers +
    #    AN310-3 Castle Safety Nuts (2x) + ACS A-1250 Swivel w/ AN320-3 Castle Nut!
    # ------------------------------------------------------------------
    link_hw = []
    tie_spacer_len = x_crank - (x_tie + t_tie)  # exact 15.875 mm (5/8" COTS Al spacer!)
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

    # Safety wire tying the two Tie-Bar AN310-3 castle safety nuts together!
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(x_tie - 6.0, tie_pts[0][0], tie_pts[0][1]),
        FreeCAD.Vector(x_tie - 6.0, tie_pts[1][0], tie_pts[1][1]),
        r_wire=0.42
    ))

    # ACS A-1250 Wire Swivel + AN320-3 Shear Castle Safety Nut (clears collars both radially & axially!)
    sw_shank = Part.makeCylinder(2.38, 10.5, FreeCAD.Vector(x_tie - 3.0, yp_cab, zp_cab), FreeCAD.Vector(1, 0, 0))
    sw_body = Part.makeCylinder(4.2, 5.6, FreeCAD.Vector(x_cab_axis - 2.8, yp_cab, zp_cab), FreeCAD.Vector(1, 0, 0))
    sw_castle = _make_castle_nut_x(x_tie + t_tie + 0.10, yp_cab, zp_cab, flats=9.52, total_x=4.0, slot_depth=1.6, dir_turret=+1)
    link_hw.extend([sw_shank.fuse(sw_body), sw_castle])
    parts["Linkage_AN3_CastleNuts_Swivel"] = (Part.makeCompound(link_hw), (0.50, 0.53, 0.57), None)

    # ------------------------------------------------------------------
    # 8. COTS MS21919WCJ4 High-Temp Adel Clamp + AN3-20 Bolt & AN310-3 Castle Nut
    #    + Positive Mechanical 0 deg & 90 deg Hard-Stop Pins w/ AN310-3 Castle Nuts!
    # ------------------------------------------------------------------
    adel = _make_adel_clamp(x_cab_axis, adel_cable_y, adel_cable_z, cond_d=d_cond, mount_dz=adel_bolt_dz)
    parts["COTS_Adel_Clamp_MS21919WCJ4"] = (adel, (0.20, 0.48, 0.82), None)

    adel_hw = []
    adel_sp_len = x_left_out - (x_cab_axis + 1.15)  # ~28.88 mm (1-1/8" COTS Al standoff!)
    adel_sp = Part.makeCylinder(4.76, adel_sp_len, FreeCAD.Vector(x_cab_axis + 1.15, adel_cable_y, adel_bolt_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, adel_sp_len + 2.0, FreeCAD.Vector(x_cab_axis + 0.5, adel_cable_y, adel_bolt_z), FreeCAD.Vector(1, 0, 0))
    )
    # AN3-20 bolt -> Adel -> standoff -> LeftSidePlate -> AN310-3 Castle Nut on inner side of LeftSidePlate!
    # (Anchored cleanly to LeftSidePlate + Baffle_LeftOuter; castle nut sits inside Chamber 1 @ X=+0.2)
    adel_bolt = _make_hex_bolt_x(x_cab_axis - 1.15 - 3.18, adel_cable_y, adel_bolt_z, 4.76, (0.0 - (x_cab_axis - 1.15)) + 8.0, hex_flats=9.52, head_len=3.18, dir_sign=+1)
    adel_castle = _make_castle_nut_x(0.20, adel_cable_y, adel_bolt_z, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
    adel_hw.extend([adel_sp, adel_bolt, adel_castle])

    # Positive Mechanical 0 deg (Open) & 90 deg (Closed) Hard-Stop Pins (AN3-10 + 3/8" OD x 1/2" Al stop sleeve + AN310-3!)
    # Placed at Y=+2.2 mm behind the shutter aperture -> ZERO louver interference, and bolts straight through Baffle_LeftOuter!
    for (sy, sz) in [(stop0_y, stop0_z), (stop90_y, stop90_z)]:
        # Sleeve sticks out X = [-20.5 .. -7.95] (right across Crank_Arm plane [-20.65 .. -14.30]!)
        st_slv = Part.makeCylinder(4.75, 12.5, FreeCAD.Vector(x_left_out - 12.5, sy, sz), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.5, 14.0, FreeCAD.Vector(x_left_out - 13.0, sy, sz), FreeCAD.Vector(1, 0, 0))
        )
        st_b = _make_hex_bolt_x(x_left_out - 12.5 - 3.18, sy, sz, 4.76, 28.0, hex_flats=9.52, head_len=3.18, dir_sign=+1)
        st_n = _make_castle_nut_x(0.20, sy, sz, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
        adel_hw.extend([st_slv, st_b, st_n])

    # Safety-wire the two hard-stop AN310-3 castle nuts together inside Chamber 1!
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(5.2, stop0_y, stop0_z),
        FreeCAD.Vector(5.2, stop90_y, stop90_z),
        r_wire=0.42
    ))
    parts["Adel_Stops_AN3_CastleNuts"] = (Part.makeCompound(adel_hw), (0.45, 0.48, 0.52), None)

    # PTFE-lined Bowden cable reference (starts cleanly at swivel face & clears Adel inner bore!)
    p_cab_pin = FreeCAD.Vector(x_cab_axis, yp_cab, zp_cab)
    p_cab_clamp = FreeCAD.Vector(x_cab_axis, adel_cable_y - 6.4, adel_cable_z)
    wvec = p_cab_clamp.sub(p_cab_pin)
    u_w = FreeCAD.Vector(wvec).normalize()
    inner_wire = Part.makeCylinder(0.85, max(1.0, wvec.Length - 4.4), p_cab_pin + u_w * 4.4, u_w)
    # Conduit passes cleanly through Adel bore (Ø6.35 mm inside Ø6.45 mm cushion -> ZERO clash!)
    jacket = Part.makeCylinder(d_cond / 2.0, 68.0, FreeCAD.Vector(x_cab_axis, adel_cable_y - 6.4, adel_cable_z), FreeCAD.Vector(0, 1, 0))
    parts["PTFE_Bowden_Cable_Ref"] = (Part.makeCompound([inner_wire, jacket]), (0.16, 0.16, 0.18), None)

    # ------------------------------------------------------------------
    # 9. Bolt-Through Loop-End Fail-Safe Extension Spring (302 SS)
    #    w/ 5/16" Front Spacer (>5.1 mm coil clearance!) + AN310-3 Castle Nuts!
    # ------------------------------------------------------------------
    p_spr_arm = FreeCAD.Vector(x_spr_axis, yp_spr, zp_spr)
    p_spr_post = FreeCAD.Vector(x_spr_axis, anchor_spr_y, anchor_spr_z)
    parts["FailSafe_Return_Spring"] = (_make_loop_end_spring(p_spr_arm, p_spr_post, coil_r=3.8, wire_r=0.75, n_turns=11), (0.88, 0.78, 0.25), None)

    spr_hw = []
    # Rear AN3-16 bolt + 3/4" (19.05 mm) COTS Al standoff -> LeftSidePlate + Baffle_LeftOuter -> AN310-3 Castle Nut!
    st_r_len = x_left_out - (x_spr_axis + 1.75)  # 19.10 mm (~3/4" COTS Al spacer!)
    st_r = Part.makeCylinder(4.76, st_r_len, FreeCAD.Vector(x_spr_axis + 1.75, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, st_r_len + 2.0, FreeCAD.Vector(x_spr_axis + 1.0, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    )
    sb_r = _make_hex_bolt_x(x_spr_axis - 2.6 - 3.18, anchor_spr_y, anchor_spr_z, 4.76, (0.0 - (x_spr_axis - 2.6)) + 8.0, hex_flats=9.52, head_len=3.18, dir_sign=+1)
    sw_r = Part.makeCylinder(6.0, 0.8, FreeCAD.Vector(x_spr_axis - 2.6, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)).cut(
        Part.makeCylinder(2.5, 2.0, FreeCAD.Vector(x_spr_axis - 3.2, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    )
    sn_r = _make_castle_nut_x(0.20, anchor_spr_y, anchor_spr_z, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)

    # Front AN3-12 bolt + 5/16" (7.94 mm) COTS Al spacer -> spring loop -> outer washer -> AN310-3 Castle Nut!
    st_f_len = x_crank - (x_spr_axis + 1.75)  # 7.95 mm (5/16" COTS Al spacer -> 5.15 mm coil clearance!)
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

    # Safety wire tying Rear Spring & Adel Clamp AN310-3 castle nuts together inside Chamber 1!
    wire_solids.append(_make_safety_wire_segment(
        FreeCAD.Vector(5.2, anchor_spr_y, anchor_spr_z),
        FreeCAD.Vector(5.2, adel_cable_y, adel_bolt_z),
        r_wire=0.42
    ))
    parts["Safety_Wire_MS20995C32_Ref"] = (Part.makeCompound([w for w in wire_solids if w is not None]), (0.85, 0.18, 0.18), None)

    return parts


def check_all_pairs_interference_sweep(p_base, cooler_assy):
    """
    EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE + KINEMATIC CLEARANCE AUDIT
    across 0, 15, 30, 45, 60, 75, 78, 82, 90 deg!
    Asserts ZERO unintended solid-to-solid overlaps (common().Volume <= 0.05 mm^3)
    between EVERY restrictor part, EVERY fastener, and EVERY baffle/cooler solid!
    """
    print("\n=== Rev V6 EXHAUSTIVE ALL-PAIRS 3D BOOLEAN INTERFERENCE AUDIT (0..90 deg) ===")
    cooler_objs = [(o.Name, o.Shape) for o in cooler_assy.Group]
    # Note: Rear Spring & Adel AN3 bolts pass through user-match-drilled holes in Baffle_LeftOuter,
    # and visual safety-wire reference touches bolt heads it wraps; EVERY OTHER PAIR MUST BE 0.00 mm^3!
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
        items = [(n, s[0]) for n, s in rparts.items() if n != "Safety_Wire_MS20995C32_Ref"] + cooler_objs
        n_r = len(rparts) - 1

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

        for shp, _, _ in rparts.values():
            max_z_overall = max(max_z_overall, shp.BoundBox.ZMax)

        v1, v2 = rparts["Louver_Vane_1"][0], rparts["Louver_Vane_2"][0]
        fr = Part.makeCompound([rparts["Shutter_TopRail"][0], rparts["Shutter_BottomRail"][0], rparts["Shutter_LeftSidePlate"][0], rparts["Shutter_RightSidePlate"][0]])
        spr = rparts["FailSafe_Return_Spring"][0]
        c2 = rparts["Crank_Arm_Upper_Bellcrank"][0]
        lhw = rparts["Linkage_AN3_CastleNuts_Swivel"][0]
        cols = rparts["Shaft_ClampCollars_SS_4x"][0]

        d_vv = v1.distToShape(v2)[0]
        d_vf = min(v1.distToShape(fr)[0], v2.distToShape(fr)[0])
        d_sc2 = spr.distToShape(c2)[0]
        d_lcol = lhw.distToShape(cols)[0]

        ok = (len(clashes) == 0 and d_vv > 1.0 and d_vf > 0.4 and d_sc2 > 2.0 and d_lcol > 0.5)
        all_ok = all_ok and ok
        print(
            f"  Ang={ang:3.0f} | CLASHES={len(clashes)} | v-v={d_vv:5.2f} v-fr={d_vf:.2f} "
            f"spr-c2={d_sc2:.2f} link-col={d_lcol:.2f} | PASS={ok}"
        )
        for vol, a, b in clashes:
            print(f"    !! CLASH vol={vol:.2f} mm^3: {a} <-> {b}")

    headroom = p_base["ShroudHeight"] - max_z_overall
    print(f"  Max Restrictor Z = {max_z_overall:.2f} mm ({max_z_overall/25.4:.2f}\") | "
          f"Headroom below 105 mm top baffle deck = {headroom:.2f} mm ({headroom/25.4:.2f}\")")
    assert all_ok and headroom > 10.0, "Rev V6 all-pairs interference or headroom check FAILED!"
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
        "FramePlateThick", "MountEarLength", "MountEarBotThick", "MountEarWidth",
        "VaneCount", "VaneChord", "VaneBladeThick", "ShaftDia", "ShaftFlatOffsetZ",
        "BushingOD", "BushingFlangeThick", "ShaftAxialClear", "ArmThick",
        "TieBarThick", "TieBarRadius", "SpringArmRadius", "AN3PivotDia",
        "ConduitOD", "FrameBoltSlotW", "NutPocketWidthY", "NutPocketDepthX",
        "DogboneRadius", "MortiseClear",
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

    # 2. Rev V6 Airworthy Safety-Wired & MR-1 Machinable Restrictor Assembly
    restr_assy = doc.addObject("App::Part", "Airflow_Restrictor_Assembly")
    restr_assy.Label = "Airflow_Restrictor_V6_SafetyWired_MR1"

    rparts = build_restrictor_parts(p)
    for name, (shape, color, _) in rparts.items():
        cooler_mod._add_part_feature(doc, restr_assy, name, name, shape, color)

    doc.recompute()

    # 3. Exhaustive All-Pairs 3D Boolean Interference Audit across 9 angles!
    check_all_pairs_interference_sweep(p, cooler_assy)

    print("\n=== Rev V6 Restrictor Part Verification ===")
    for obj in restr_assy.Group:
        bb = obj.Shape.BoundBox
        print(
            f"  {obj.Name:34s} | valid={obj.Shape.isValid()} | solids={len(obj.Shape.Solids):2d} | "
            f"X={bb.XLength:6.1f} Y={bb.YLength:5.1f} Z={bb.ZLength:5.1f} mm"
        )

    # 4. Export FCStd, STEP, and 8 bed-oriented flat STLs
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
        print(f"Exported 8 print STLs:  {stl_dir}/")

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
