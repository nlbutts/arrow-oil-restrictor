"""
V3 Production-Ready Parametric FreeCAD CAD Model of the Low-Profile,
MR-1 CNC-Machinable & 3D-Printable 3-Vane Oil Cooler Airflow Restrictor
for the 1977 Piper Turbo Arrow III (PA-28R-201T, Continental TSIO-360).

V3 Production Mechanical & Fastening Architecture:
  1. Frame Assembly (100% Flat 2.5D XY MR-1 CNC from 1/4" 6061-T6 plate):
       - Interlocking mortise-and-tenon + T-slot captive-nut joints at all 4
         corners fastened with 4x #6-32 x 3/4" SS SHCS inserted horizontally
         from Left/Right into flush MS21042-06 all-metal locknuts.
       - Overall height = 91.35 mm (3.60") -> 13.65 mm (0.54") headroom below
         the 105 mm top baffle deck. Forward depth = 28.0 mm (1.10").
  2. Throttle-Body Flat Louver Vanes (ZERO 2-sided 3D CNC contouring!):
       - Cut from standard 1.00" x 0.063" (25.4 x 1.6 mm) 6061-T6 aluminum or
         304 SS flat bar stock.
       - Fastened onto a 0.8 mm milled flat along each 3/16" 304 SS pivot shaft
         with 3x 3/32" MS20426 flush stainless rivets (or #4-40 staked screws
         on 3D-printed prototype) — 9 rivets total.
  3. Pivot Shaft Axial Retention (Zero Lathe Required!):
       - Right side: AN960-10L thin SS washer + MS24665-132 (1/16"x1/2") SS
         cotter pin through a 5/64" cross-hole outboard of the right bushing
         (< 5 mm protrusion near red ignition leads).
       - Left side: SAE 841 bronze thrust washer + keyed split pinch-clamp
         crank hubs.
  4. Crank Arms & Master Bellcrank Retention:
       - Machined flat from 1/4" (6.35 mm) 6061-T6 plate (same stock as frame!)
         with an integral split pinch-clamp hub tightened by a #4-40 SS SHCS +
         MS21042-04 locknut engaging a shallow tangent keyway notch milled in
         the 3/16" SS shaft (positive mechanical lock against slip & walk!).
  5. Fail-Safe Return Spring Mounting (Bolt-Through Loop Ends!):
       - Standard 302 SS loop-end extension spring (McMaster 9664K / 9654K
         series) mounted over two #8-32 SS shoulder/SHCS bolts + aluminum
         standoff spacer + AN960-8 washers + MS21042-08 all-metal locknuts.
       - Pulls monotonically to 0 deg FULL OPEN across entire 0..90 deg sweep.
  6. PTFE-Lined Bowden Control Cable Clamping (2-Piece Split Saddle Clamp!):
       - 2-piece CNC split pinch-clamp (Cable_Clamp_Base + Cable_Clamp_Cap)
         machined from 3/4" 6061-T6 bar stock, clamped 360 deg around the
         PTFE-lined steel conduit with 2x #8-32 SS SHCS + MS21042-08 locknuts
         (controlled 0.8 mm gap -> zero crushing of PTFE liner!).
       - Inner solid SS wire terminates at a standard aircraft cable wire
         swivel (ACS A-1250 / 05-01400) on Master_Bellcrank's clevis hole.

Outputs:
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.FCStd
  - Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor.step
  - Restrictor_CNC_Assembly.step
  - stl_3d_print/*.stl (10 bed-oriented STLs ready for P1S fit-up print)
"""

import math
import os
import FreeCAD
import Part
import MeshPart

import build_tsio360_oil_cooler as cooler_mod


def add_restrictor_params(doc, ss, vane_angle_deg=0.0):
    """Append V3 Production Airflow Restrictor parameters to 'Params'."""
    row = 1
    while ss.getContents(f"A{row}") or ss.getContents(f"B{row}"):
        row += 1
    row += 1

    ss.set(f"A{row}", "=== V3 Production Airflow Restrictor (MR-1 CNC / 3D Print) ===")
    row += 1

    r_params = [
        ("VaneAngleDeg", "Louver Vane Angle (0=Full Open, 90=Closed)", float(vane_angle_deg), True, "0=Full Open (~94% effective flow), 90=Closed (~97% blocked)"),
        ("FrameTopZ", "Shutter Frame Top Height Above Bottom Deck (Z)", 91.35, False, "Flush w/ 91 mm cooler top -> 13.65 mm headroom below top deck"),
        ("FrameDepth", "Shutter Frame Forward Depth Ahead of Y=0", 28.0, False, "1.10 in — vanes stay 100% inside frame 0..90 deg"),
        ("FramePlateThick", "CNC Plate Thickness (Frame & Pinch-Clamp Arms)", 6.35, False, "1/4 in (6.35 mm) 6061-T6 plate stock (single stock thickness!)"),
        ("MountEarLength", "Bottom Rearward Mounting Flange Length (+Y)", 38.0, False, "Picks up existing 3 bottom baffle screws"),
        ("MountEarBotThick", "Bottom Mounting Ear Thickness (Z)", 2.38, False, "3/32 in stepped ear under oil cooler core (Z=1.6..4.0)"),
        ("VaneCount", "Number of Horizontal Louver Vanes", 3.0, True, "3 flat throttle-body vanes across 78.65 mm aperture"),
        ("VaneChord", "Louver Vane Flat Bar Width (1.00 in stock)", 25.4, False, "Standard 1.00 x 0.063 in 6061-T6 / 304 SS flat bar"),
        ("VaneBladeThick", "Vane Blade Thickness (0.063 in stock)", 1.6, False, "1/16 in flat bar — zero 3D contouring on MR-1!"),
        ("ShaftDia", "Vane Pivot Shaft Diameter (3/16 in 304 SS)", 4.7625, False, "3/16 in precision-ground 304 SS rod w/ 0.8 mm milled flat"),
        ("BushingOD", "Press-Fit Bronze Bushing Bore OD (5/16 in)", 7.9375, False, "SAE 841 Oilite flanged bushing 3/16 ID x 5/16 OD x 1/4 L"),
        ("ShaftAxialClear", "Axial Running Clearance Per Side", 0.6, False, "Clearance for bronze bushing flanges"),
        ("ArmThick", "Pinch-Clamp Crank & Bellcrank Thickness (1/4 in)", 6.35, False, "1/4 in 6061-T6 w/ tangent #4-40 keyed pinch-clamp hub"),
        ("TieBarThick", "Synchronizing Tie-Bar Thickness (1/8 in)", 3.175, False, "1/8 in 6061-T6 or 304 SS flat bar"),
        ("TieBarRadius", "Crank Tie-Bar Radius", 13.5, False, "Compact radius keeps entire linkage well below Z=91 mm"),
        ("CableArmRadius", "Master Bellcrank Bowden Cable Radius", 20.0, False, "Yields 28.3 mm (1.11 in) linear pull-to-close stroke"),
        ("SpringArmRadius", "Master Bellcrank Fail-Safe Spring Radius", 16.0, False, "Bolt-through #8-32 loop-end spring anchor"),
        ("ClevisPinDia", "Linkage / Cable Clevis Pin Dia (3/16 in)", 4.7625, False, "AN3 / 3/16 in SS clevis pin + MS24665 cotter pin"),
        ("ConduitOD", "PTFE-Lined Cable Conduit OD (1/4 in clamp)", 6.35, False, "Clamped 360 deg in 2-piece CNC split saddle block (no crush)"),
        ("FrameBoltDia", "Horizontal Frame Corner Bolt Clear (#6-32)", 3.7, False, "#6-32 SS SHCS inserts horizontally into captive MS21042-06 nut"),
        ("NutPocketWidthY", "Captive Hex Nut Pocket Width (Y, MS21042-06)", 5.8, False, "Captures #6-32 reduced-hex locknut flush inside 1/4 in rail"),
        ("NutPocketDepthX", "Captive Hex Nut Pocket Thickness (X)", 3.8, False, "Fits MS21042-06 all-metal locknut"),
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


def _make_pinch_clamp_arm_yz(y_piv, z_piv, y_tip, z_tip, r_hub, r_tip, x_start, thick, shaft_d, pin_d):
    """
    Create a CNC 1/4"-thick Crank Arm with an integrated split pinch-clamp ear
    on the opposite side of the shaft hub (tangent #4-40 clamping bolt + locknut).
    """
    main_arm = _make_capsule_bar_yz(y_piv, z_piv, y_tip, z_tip, r_hub, r_tip, x_start, thick)
    # Pinch ear extending opposite the main arm by 5.5 mm
    dy, dz = y_tip - y_piv, z_tip - z_piv
    L = max(1e-4, math.hypot(dy, dz))
    ux, uz = -dy / L, -dz / L  # opposite direction
    # Perpendicular vector
    py, pz = -uz, ux

    y_ear, z_ear = y_piv + ux * 5.2, z_piv + uz * 5.2
    ear = _make_capsule_bar_yz(y_piv, z_piv, y_ear, z_ear, r_hub, 4.4, x_start, thick)
    arm = main_arm.fuse(ear)

    # Shaft bore + tip clevis pin bore
    arm = arm.cut(Part.makeCylinder(shaft_d / 2.0 + 0.04, thick + 4.0, FreeCAD.Vector(x_start - 2.0, y_piv, z_piv), FreeCAD.Vector(1, 0, 0)))
    arm = arm.cut(Part.makeCylinder(pin_d / 2.0 + 0.05, thick + 4.0, FreeCAD.Vector(x_start - 2.0, y_tip, z_tip), FreeCAD.Vector(1, 0, 0)))

    # 1.4 mm pinch slot extending from shaft bore outward through the pinch ear along (ux, uz)
    slot_w = 1.4
    s_len = 12.0
    p1 = FreeCAD.Vector(x_start - 2.0, y_piv + py * (slot_w / 2.0), z_piv + pz * (slot_w / 2.0))
    p2 = FreeCAD.Vector(x_start - 2.0, y_piv + ux * s_len + py * (slot_w / 2.0), z_piv + uz * s_len + pz * (slot_w / 2.0))
    p3 = FreeCAD.Vector(x_start - 2.0, y_piv + ux * s_len - py * (slot_w / 2.0), z_piv + uz * s_len - pz * (slot_w / 2.0))
    p4 = FreeCAD.Vector(x_start - 2.0, y_piv - py * (slot_w / 2.0), z_piv - pz * (slot_w / 2.0))
    slot_box = Part.Face(Part.makePolygon([p1, p2, p3, p4, p1])).extrude(FreeCAD.Vector(thick + 4.0, 0, 0))
    arm = arm.cut(slot_box)

    # Transverse #4-40 pinch screw hole across the split ear (tangent to shaft keyway notch!)
    y_bolt = y_piv + ux * 4.5
    z_bolt = z_piv + uz * 4.5
    bolt_dir = FreeCAD.Vector(0.0, py, pz)
    bolt_start = FreeCAD.Vector(x_start + thick / 2.0, y_bolt - py * 8.0, z_bolt - pz * 8.0)
    arm = arm.cut(Part.makeCylinder(1.5, 16.0, bolt_start, bolt_dir))
    return arm, (y_bolt, z_bolt, py, pz)


def _make_slotted_hole_z(cx, cy, slot_len_x, dia, z_start, depth_z):
    r = dia / 2.0
    hs = max(0.0, (slot_len_x - dia) / 2.0)
    c1 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx - hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    if hs < 0.05:
        return c1
    c2 = Part.makeCylinder(r, depth_z, FreeCAD.Vector(cx + hs, cy, z_start), FreeCAD.Vector(0, 0, 1))
    box = Part.makeBox(2.0 * hs, dia, depth_z, FreeCAD.Vector(cx - hs, cy - r, z_start))
    return c1.multiFuse([c2, box])


def _make_loop_end_spring(p_start, p_end, coil_r=3.5, wire_r=0.72, n_turns=10):
    """Realistic 302 SS extension spring with bolt-through crossover loops on both ends!"""
    vec = p_end.sub(p_start)
    L = vec.Length
    if L < 10.0:
        return Part.makeCylinder(coil_r, max(L, 1.0), p_start, vec)

    u = FreeCAD.Vector(vec).normalize()
    ref = FreeCAD.Vector(1, 0, 0) if abs(u.x) < 0.8 else FreeCAD.Vector(0, 0, 1)
    v = u.cross(ref).normalize()
    w = u.cross(v).normalize()

    loop_r = 3.0  # fits cleanly over #8-32 (4.17 mm) shoulder bolt / spacer
    hook_len = 5.5
    body_len = L - 2.0 * hook_len
    n_pts = n_turns * 14 + 1
    pts = []
    for k in range(n_pts):
        frac = k / float(n_pts - 1)
        ang = frac * n_turns * 2.0 * math.pi
        axial = hook_len + frac * body_len
        pts.append(p_start + u * axial + v * (coil_r * math.cos(ang)) + w * (coil_r * math.sin(ang)))

    spine = Part.BSplineCurve()
    spine.interpolate(pts)
    wire = Part.Wire([spine.toShape()])
    t0 = spine.tangent(spine.FirstParameter)[0]
    prof = Part.Wire([Part.Circle(p_start + u * hook_len + v * coil_r, t0, wire_r).toShape()])
    try:
        coils = wire.makePipeShell([prof], True, True)
    except Exception:
        coils = Part.makeCylinder(coil_r, body_len, p_start + u * hook_len, u)

    # Add crisp bolt-through circular loops at BOTH ends (lying in YZ plane around X-axis bolt!)
    loop1 = Part.makeTorus(loop_r, wire_r, p_start, FreeCAD.Vector(1, 0, 0))
    loop2 = Part.makeTorus(loop_r, wire_r, p_end, FreeCAD.Vector(1, 0, 0))
    return Part.makeCompound([coils, loop1, loop2])


def _add_rail_captive_nut_end(rail_box, x_face, sign_inward, y_front, y_back, z_bot, t_z, t_side, bolt_d, nut_w_y, nut_t_x):
    y_mid = 0.5 * (y_front + y_back)
    tenon_w = 7.5
    y_t1 = y_front + 2.0
    y_t2 = y_back - 2.0 - tenon_w

    if sign_inward > 0:
        x_t0 = x_face - t_side
        t_len = t_side + 0.5
        slot_x0 = x_face - 1.0
        slot_len = 15.0
        nut_x0 = x_face + 6.5
    else:
        x_t0 = x_face - 0.5
        t_len = t_side + 0.5
        slot_x0 = x_face - 14.0
        slot_len = 15.0
        nut_x0 = x_face - 6.5 - nut_t_x

    ten1 = Part.makeBox(t_len, tenon_w, t_z, FreeCAD.Vector(x_t0, y_t1, z_bot))
    ten2 = Part.makeBox(t_len, tenon_w, t_z, FreeCAD.Vector(x_t0, y_t2, z_bot))
    res = rail_box.multiFuse([ten1, ten2])
    bolt_slot = Part.makeBox(slot_len, bolt_d, t_z + 4.0, FreeCAD.Vector(slot_x0, y_mid - bolt_d / 2.0, z_bot - 2.0))
    nut_pkt = Part.makeBox(nut_t_x, nut_w_y, t_z + 4.0, FreeCAD.Vector(nut_x0, y_mid - nut_w_y / 2.0, z_bot - 2.0))
    res = res.cut(bolt_slot).cut(nut_pkt)
    return res, (y_t1, y_t2, tenon_w, y_mid)


def _make_hex_nut_x(x0, yc, zc, flats_z=4.76, thick_x=3.4):
    r_corner = flats_z / math.sqrt(3.0)
    pts = [
        FreeCAD.Vector(x0, yc + r_corner * math.cos(math.radians(60 * k)), zc + r_corner * math.sin(math.radians(60 * k)))
        for k in range(6)
    ]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(FreeCAD.Vector(thick_x, 0, 0))


def build_restrictor_parts(p):
    """Build all V3 Production-Ready CNC & 3D-printable solid parts."""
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
    H_top = p["FrameTopZ"]             # 91.35 mm
    D_f = p["FrameDepth"]              # 28.0 mm
    t_f = p["FramePlateThick"]         # 6.35 mm (1/4")
    L_ear = p["MountEarLength"]        # 38.0 mm
    t_ear_bot = p["MountEarBotThick"]  # 2.38 mm
    n_vanes = int(round(p["VaneCount"]))
    chord = p["VaneChord"]             # 25.4 mm (1.00")
    t_blade = p["VaneBladeThick"]      # 1.6 mm  (0.063")
    d_shaft = p["ShaftDia"]            # 4.7625 mm (3/16")
    d_bush = p["BushingOD"]            # 7.9375 mm (5/16")
    ax_clr = p["ShaftAxialClear"]      # 0.6 mm
    t_arm = p["ArmThick"]              # 6.35 mm (1/4" pinch-clamp arms)
    t_tie = p["TieBarThick"]           # 3.175 mm (1/8" tie-bar)
    R_tie = p["TieBarRadius"]          # 13.5 mm
    R_cab = p["CableArmRadius"]        # 20.0 mm
    R_spr = p["SpringArmRadius"]       # 16.0 mm
    d_pin = p["ClevisPinDia"]          # 4.7625 mm
    d_cond = p["ConduitOD"]            # 6.35 mm (1/4" PTFE-lined conduit)
    d_fbolt = p["FrameBoltDia"]        # 3.7 mm (#6-32)
    nut_w_y = p["NutPocketWidthY"]     # 5.8 mm
    nut_t_x = p["NutPocketDepthX"]     # 3.8 mm

    x_left_in = -t_sheet               # -1.60 mm
    x_left_out = x_left_in - t_f       # -7.95 mm
    x_right_in = W_core                # 210.0 mm
    x_right_out = x_right_in + t_f     # 216.35 mm
    inner_w = x_right_in - x_left_in   # 211.60 mm

    z_bot_in = t_f                     # 6.35 mm
    z_top_in = H_top - t_f             # 85.00 mm
    clear_h = z_top_in - z_bot_in      # 78.65 mm
    pitch_z = clear_h / float(n_vanes) # 26.217 mm
    vane_zs = [z_bot_in + (i + 0.5) * pitch_z for i in range(n_vanes)]
    z_mid = vane_zs[1]                 # 45.675 mm
    y_piv = -D_f / 2.0                 # -14.0 mm

    # Left-side actuator X planes (1/4" pinch-clamp cranks + 1/8" tie-bar + 1/4" master bellcrank):
    x_crank = x_left_out - 1.0 - t_arm       # -15.30 mm .. -8.95 mm (1.0 mm thrust washer gap!)
    x_tie = x_crank - 0.5 - t_tie            # -18.975 mm .. -15.80 mm
    x_master = x_tie - 0.5 - t_arm           # -25.825 mm .. -19.475 mm
    x_cab_axis = x_master + t_arm / 2.0      # -22.65 mm (centered on Master_Bellcrank!)
    x_spr_axis = x_master - 4.2              # -30.025 mm (bolt-through loop outboard of Master_Bellcrank!)

    mount_xs = [
        tab_w * 0.52,
        x_d1 - tab_w * 0.52,
        0.5 * (x_d2_front + x_d2_back) - (tab_w + 4.0) * 0.52,
    ]
    mount_y = 0.5 * D_baffle

    anchor_spr_y, anchor_spr_z = 24.0, 62.0
    cable_clamp_y = 27.0
    cable_clamp_z = z_mid - R_cab + 2.5      # ~28.2 mm

    parts = {}

    # ------------------------------------------------------------------
    # 1. Shutter_TopRail & Shutter_BottomRail (1/4" 6061-T6 flat XY CNC)
    # ------------------------------------------------------------------
    top_raw = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, -D_f, z_top_in))
    top_rail, joint_info = _add_rail_captive_nut_end(
        top_raw, x_left_in, +1, -D_f, 0.0, z_top_in, t_f, t_f, d_fbolt, nut_w_y, nut_t_x
    )
    top_rail, _ = _add_rail_captive_nut_end(
        top_rail, x_right_in, -1, -D_f, 0.0, z_top_in, t_f, t_f, d_fbolt, nut_w_y, nut_t_x
    )
    parts["Shutter_TopRail"] = (top_rail, (0.24, 0.50, 0.78), None)

    bot_raw = Part.makeBox(inner_w, D_f, t_f, FreeCAD.Vector(x_left_in, -D_f, 0.0))
    bot_rail, _ = _add_rail_captive_nut_end(
        bot_raw, x_left_in, +1, -D_f, 0.0, 0.0, t_f, t_f, d_fbolt, nut_w_y, nut_t_x
    )
    bot_rail, _ = _add_rail_captive_nut_end(
        bot_rail, x_right_in, -1, -D_f, 0.0, 0.0, t_f, t_f, d_fbolt, nut_w_y, nut_t_x
    )
    z_bot_ear = t_sheet
    ear_w = 24.0
    for mx in mount_xs:
        ear = Part.makeBox(ear_w, L_ear - 4.0, t_ear_bot, FreeCAD.Vector(mx - ear_w / 2.0, -2.0, z_bot_ear))
        ear = ear.cut(_make_slotted_hole_z(mx, mount_y, 9.0, h_baffle_dia, z_bot_ear - 2.0, t_ear_bot + 4.0))
        bot_rail = bot_rail.fuse(ear)
    parts["Shutter_BottomRail"] = (bot_rail, (0.24, 0.50, 0.78), None)

    y_t1, y_t2, tenon_w, y_bolt = joint_info
    clr_mortise = 0.15

    def _cut_sideplate_joints(plate, x_out, x_in, cbore_from_left):
        for z_rail in [0.0, z_top_in]:
            for yt in [y_t1, y_t2]:
                plate = plate.cut(
                    Part.makeBox(
                        t_f + 4.0, tenon_w + 2.0 * clr_mortise, t_f + 2.0 * clr_mortise,
                        FreeCAD.Vector(min(x_out, x_in) - 2.0, yt - clr_mortise, z_rail - clr_mortise),
                    )
                )
            zb = z_rail + t_f / 2.0
            plate = plate.cut(Part.makeCylinder(d_fbolt / 2.0, t_f + 4.0, FreeCAD.Vector(min(x_out, x_in) - 2.0, y_bolt, zb), FreeCAD.Vector(1, 0, 0)))
            x_cb = (x_out - 0.5) if cbore_from_left else (x_out - 3.5)
            plate = plate.cut(Part.makeCylinder(2.95, 4.0, FreeCAD.Vector(x_cb, y_bolt, zb), FreeCAD.Vector(1, 0, 0)))
        return plate

    # ------------------------------------------------------------------
    # 2. Shutter_LeftSidePlate (1/4" 6061-T6 flat plate — ZERO lathe posts!)
    #    Uses simple #8-32 through-hole for off-the-shelf spring anchor bolt!
    # ------------------------------------------------------------------
    left_main = Part.makeBox(t_f, D_f, H_top, FreeCAD.Vector(x_left_out, -D_f, 0.0))
    left_wing = Part.makeBox(t_f, 36.0, 60.0, FreeCAD.Vector(x_left_out, -0.5, 14.0))
    left_plate = _cut_sideplate_joints(left_main.fuse(left_wing), x_left_out, x_left_in, cbore_from_left=True)

    for zv in vane_zs:
        left_plate = left_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    # 2x #8-32 holes for 2-piece Split Cable Clamp Base
    for dz_c in [-9.5, +9.5]:
        left_plate = left_plate.cut(Part.makeCylinder(2.2, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, cable_clamp_y, cable_clamp_z + dz_c), FreeCAD.Vector(1, 0, 0)))
    # 2x #8-32 holes to bolt rear wing straight to LeftOuter engine baffle wall
    for zs_m in [24.0, 60.0]:
        left_plate = left_plate.cut(Part.makeCylinder(2.2, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, 10.0, zs_m), FreeCAD.Vector(1, 0, 0)))
    # 1x #8-32 through-hole for off-the-shelf Loop-End Spring Standoff Bolt!
    left_plate = left_plate.cut(Part.makeCylinder(2.2, t_f + 4.0, FreeCAD.Vector(x_left_out - 2.0, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0)))
    parts["Shutter_LeftSidePlate"] = (left_plate, (0.20, 0.45, 0.72), ("Y", 90))

    # ------------------------------------------------------------------
    # 3. Shutter_RightSidePlate (Flush 1/4" plate — zero ignition-lead clash)
    # ------------------------------------------------------------------
    right_plate = Part.makeBox(t_f, D_f, H_top, FreeCAD.Vector(x_right_in, -D_f, 0.0))
    right_plate = _cut_sideplate_joints(right_plate, x_right_out, x_right_in, cbore_from_left=False)
    for zv in vane_zs:
        right_plate = right_plate.cut(Part.makeCylinder(d_bush / 2.0, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
    parts["Shutter_RightSidePlate"] = (right_plate, (0.20, 0.45, 0.72), ("Y", -90))

    # ------------------------------------------------------------------
    # 4. Horizontal Frame Corner Bolts & Captive MS21042-06 Locknuts (4x #6-32)
    # ------------------------------------------------------------------
    hw_solids = []
    for z_rail in [0.0, z_top_in]:
        zb = z_rail + t_f / 2.0
        s_l = Part.makeCylinder(1.75, 19.0, FreeCAD.Vector(x_left_out + 3.0, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        hd_l = Part.makeCylinder(2.75, 3.2, FreeCAD.Vector(x_left_out + 0.2, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        nut_l = _make_hex_nut_x(x_left_in + 6.7, y_bolt, zb)
        hw_solids.extend([s_l.fuse(hd_l), nut_l])

        s_r = Part.makeCylinder(1.75, 19.0, FreeCAD.Vector(x_right_out - 22.0, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        hd_r = Part.makeCylinder(2.75, 3.2, FreeCAD.Vector(x_right_out - 3.4, y_bolt, zb), FreeCAD.Vector(1, 0, 0))
        nut_r = _make_hex_nut_x(x_right_in - 6.7 - 3.4, y_bolt, zb)
        hw_solids.extend([s_r.fuse(hd_r), nut_r])
    parts["Frame_Corner_Bolts_Nuts_4x"] = (Part.makeCompound(hw_solids), (0.35, 0.37, 0.40), None)

    # ------------------------------------------------------------------
    # 5. Bronze Flanged Bushings (6x) + Left Bronze Thrust Washers (3x)
    # ------------------------------------------------------------------
    bush_solids = []
    for zv in vane_zs:
        b_l = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_left_out, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_l = Part.makeCylinder(d_bush / 2.0 + 1.4, 1.0, FreeCAD.Vector(x_left_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_l = b_l.fuse(fl_l).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_left_out - 1.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
        # Left thrust washer between LeftSidePlate and Crank_Arm
        tw_l = Part.makeCylinder(5.0, 0.9, FreeCAD.Vector(x_left_out - 0.95, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.1, 2.0, FreeCAD.Vector(x_left_out - 1.5, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        bush_solids.extend([b_l, tw_l])

        b_r = Part.makeCylinder(d_bush / 2.0, t_f, FreeCAD.Vector(x_right_in, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        fl_r = Part.makeCylinder(d_bush / 2.0 + 1.4, 1.0, FreeCAD.Vector(x_right_in - 1.0, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        b_r = b_r.fuse(fl_r).cut(Part.makeCylinder(d_shaft / 2.0 + 0.05, t_f + 4.0, FreeCAD.Vector(x_right_in - 2.0, y_piv, zv), FreeCAD.Vector(1, 0, 0)))
        bush_solids.append(b_r)
    parts["Bronze_Bushings_Washers_9x"] = (Part.makeCompound(bush_solids), (0.78, 0.56, 0.22), None)

    # ------------------------------------------------------------------
    # 6. Flat Throttle-Body Louver Vanes (3x 1.00"x0.063" flat bar)
    #    + 3/16" 304 SS Pivot Shafts w/ 0.8 mm Milled Blade Flat,
    #      3x 3/32" Flush Rivets per Vane, and Right-End AN960 Washer + Cotter Pin!
    # ------------------------------------------------------------------
    x_vane_start = x_left_in + 1.0 + ax_clr
    x_vane_end = x_right_in - 1.0 - ax_clr
    vane_len = x_vane_end - x_vane_start
    hc = chord / 2.0
    rivet_xs = [x_vane_start + 18.0, 0.5 * (x_vane_start + x_vane_end), x_vane_end - 18.0]

    # Canonical flat 0.063" louver blade sitting on the shaft's milled flat (Z = +1.58 .. +3.18 mm ->
    # wait: mill flat at Z = +1.58 mm on shaft so blade centerline is close to shaft axis, OR
    # even better: mill flat down to Z = +0.80 mm so blade Z = [0.80 .. 2.40 mm] -> centered cleanly!)
    z_flat = 0.80
    blade_base = Part.makeBox(vane_len, chord, t_blade, FreeCAD.Vector(x_vane_start, -hc, z_flat))
    for rx in rivet_xs:
        blade_base = blade_base.cut(Part.makeCylinder(1.22, t_blade + 2.0, FreeCAD.Vector(rx, 0.0, z_flat - 1.0), FreeCAD.Vector(0, 0, 1)))

    rivet_solids = []
    cotter_solids = []

    for idx, zv in enumerate(vane_zs, start=1):
        # Vane blade rotated by theta around shaft axis
        v_shape = blade_base.copy()
        v_shape.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
        v_shape.translate(FreeCAD.Vector(0.0, y_piv, zv))
        parts[f"Louver_Vane_{idx}"] = (v_shape, (0.86, 0.88, 0.90), None)

        # 3/16" 304 SS Pivot Shaft: extends left past Crank_Arm (or Master_Bellcrank on idx=2)
        # and right by 4.5 mm past RightSidePlate for AN960-10L washer + MS24665-132 cotter pin!
        sh_x0 = (x_master - 1.0) if idx == 2 else (x_crank - 1.0)
        sh_x1 = x_right_out + 4.5
        shaft_local = Part.makeCylinder(d_shaft / 2.0, sh_x1 - sh_x0, FreeCAD.Vector(sh_x0, 0.0, 0.0), FreeCAD.Vector(1, 0, 0))
        # Mill 0.8 mm flat along blade span (Z > z_flat cut off!)
        flat_cut = Part.makeBox(vane_len + 1.0, d_shaft + 2.0, d_shaft, FreeCAD.Vector(x_vane_start - 0.5, -(d_shaft / 2.0 + 1.0), z_flat))
        shaft_local = shaft_local.cut(flat_cut)
        # Drill 3x 3/32" rivet holes through shaft + 1x 5/64" cotter-pin cross-hole on right end
        for rx in rivet_xs:
            shaft_local = shaft_local.cut(Part.makeCylinder(1.22, d_shaft + 4.0, FreeCAD.Vector(rx, 0.0, -d_shaft), FreeCAD.Vector(0, 0, 1)))
        x_cotter = x_right_out + 2.6
        shaft_local = shaft_local.cut(Part.makeCylinder(0.95, d_shaft + 4.0, FreeCAD.Vector(x_cotter, 0.0, -d_shaft), FreeCAD.Vector(0, 0, 1)))

        shaft_local.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
        shaft_local.translate(FreeCAD.Vector(0.0, y_piv, zv))
        parts[f"Pivot_Shaft_{idx}"] = (shaft_local, (0.55, 0.57, 0.60), None)

        # 3x Flush 3/32" Stainless Rivets securing blade to shaft
        for rx in rivet_xs:
            rv = Part.makeCylinder(1.18, d_shaft / 2.0 + z_flat + t_blade + 0.6, FreeCAD.Vector(rx, 0.0, -d_shaft / 2.0 - 0.3), FreeCAD.Vector(0, 0, 1))
            rv.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), theta_deg)
            rv.translate(FreeCAD.Vector(0.0, y_piv, zv))
            rivet_solids.append(rv)

        # Right-side axial retention: AN960-10L thin SS washer + MS24665-132 cotter pin
        rw = Part.makeCylinder(5.2, 0.85, FreeCAD.Vector(x_right_out + 0.15, y_piv, zv), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(d_shaft / 2.0 + 0.15, 2.0, FreeCAD.Vector(x_right_out - 0.5, y_piv, zv), FreeCAD.Vector(1, 0, 0))
        )
        cp = Part.makeCylinder(0.8, 10.0, FreeCAD.Vector(x_cotter, y_piv, zv - 5.0), FreeCAD.Vector(0, 0, 1))
        cp_eye = Part.makeTorus(1.4, 0.65, FreeCAD.Vector(x_cotter, y_piv, zv + 5.2), FreeCAD.Vector(1, 0, 0))
        cotter_solids.extend([rw, cp.fuse(cp_eye)])

    parts["Vane_Rivets_9x"] = (Part.makeCompound(rivet_solids), (0.45, 0.47, 0.50), None)
    parts["Shaft_Retainers_Right_3x"] = (Part.makeCompound(cotter_solids), (0.72, 0.74, 0.78), None)

    # ------------------------------------------------------------------
    # 7. Keyed Split Pinch-Clamp Crank Arms (1/4" 6061-T6) & Master Bellcrank
    #    + Synchronizing Tie-Bar (1/8") + #4-40 Pinch Bolts
    # ------------------------------------------------------------------
    alpha = theta - math.radians(45.0)
    beta = theta - math.radians(135.0)
    gamma = theta + math.radians(45.0)

    tie_pts = []
    pinch_bolt_solids = []

    for idx, zv in enumerate(vane_zs, start=1):
        yp_t = y_piv + R_tie * math.cos(alpha)
        zp_t = zv + R_tie * math.sin(alpha)
        tie_pts.append((yp_t, zp_t))
        arm, (yb, zb, py, pz) = _make_pinch_clamp_arm_yz(y_piv, zv, yp_t, zp_t, 5.4, 4.3, x_crank, t_arm, d_shaft, d_pin)
        parts[f"Crank_Arm_{idx}"] = (arm, (0.85, 0.42, 0.14), ("Y", 90))
        # Visualize #4-40 pinch screw + locknut across clamp ear
        pb = Part.makeCylinder(1.4, 13.0, FreeCAD.Vector(x_crank + t_arm / 2.0, yb - py * 6.5, zb - pz * 6.5), FreeCAD.Vector(0.0, py, pz))
        pinch_bolt_solids.append(pb)

    yp_cab = y_piv + R_cab * math.cos(beta)
    zp_cab = z_mid + R_cab * math.sin(beta)
    yp_spr = y_piv + R_spr * math.cos(gamma)
    zp_spr = z_mid + R_spr * math.sin(gamma)

    # Master_Bellcrank (1/4" 6061-T6 with integrated split pinch-clamp hub!)
    mb_cab, (ybm, zbm, pym, pzm) = _make_pinch_clamp_arm_yz(y_piv, z_mid, yp_cab, zp_cab, 6.0, 4.8, x_master, t_arm, d_shaft, d_pin)
    mb_spr = _make_capsule_bar_yz(y_piv, z_mid, yp_spr, zp_spr, 6.0, 4.8, x_master, t_arm)
    # Re-cut shaft bore, pinch slot & spring bolt hole (#8-32 = Ø4.3 mm) cleanly
    master_bc = mb_cab.fuse(mb_spr)
    master_bc = master_bc.cut(Part.makeCylinder(d_shaft / 2.0 + 0.04, t_arm + 4.0, FreeCAD.Vector(x_master - 2.0, y_piv, z_mid), FreeCAD.Vector(1, 0, 0)))
    master_bc = master_bc.cut(Part.makeCylinder(2.2, t_arm + 4.0, FreeCAD.Vector(x_master - 2.0, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0)))
    # Re-cut pinch slot on Master_Bellcrank opposite cable arm
    dy_m, dz_m = yp_cab - y_piv, zp_cab - z_mid
    Lm = math.hypot(dy_m, dz_m)
    uxm, uzm = -dy_m / Lm, -dz_m / Lm
    q1 = FreeCAD.Vector(x_master - 2.0, y_piv + pym * 0.7, z_mid + pzm * 0.7)
    q2 = FreeCAD.Vector(x_master - 2.0, y_piv + uxm * 12.0 + pym * 0.7, z_mid + uzm * 12.0 + pzm * 0.7)
    q3 = FreeCAD.Vector(x_master - 2.0, y_piv + uxm * 12.0 - pym * 0.7, z_mid + uzm * 12.0 - pzm * 0.7)
    q4 = FreeCAD.Vector(x_master - 2.0, y_piv - pym * 0.7, z_mid - pzm * 0.7)
    master_bc = master_bc.cut(Part.Face(Part.makePolygon([q1, q2, q3, q4, q1])).extrude(FreeCAD.Vector(t_arm + 4.0, 0, 0)))
    master_bc = master_bc.cut(Part.makeCylinder(1.5, 16.0, FreeCAD.Vector(x_master + t_arm / 2.0, ybm - pym * 8.0, zbm - pzm * 8.0), FreeCAD.Vector(0.0, pym, pzm)))
    parts["Master_Bellcrank"] = (master_bc, (0.90, 0.32, 0.10), ("Y", 90))

    pb_m = Part.makeCylinder(1.4, 14.0, FreeCAD.Vector(x_master + t_arm / 2.0, ybm - pym * 7.0, zbm - pzm * 7.0), FreeCAD.Vector(0.0, pym, pzm))
    pinch_bolt_solids.append(pb_m)
    parts["Pinch_Clamp_Bolts_4x"] = (Part.makeCompound(pinch_bolt_solids), (0.30, 0.32, 0.35), None)

    tie_bar = _make_capsule_bar_yz(tie_pts[0][0], tie_pts[0][1], tie_pts[2][0], tie_pts[2][1], 4.6, 4.6, x_tie, t_tie)
    for (yt, zt) in tie_pts:
        tie_bar = tie_bar.cut(Part.makeCylinder(d_pin / 2.0 + 0.05, t_tie + 4.0, FreeCAD.Vector(x_tie - 2.0, yt, zt), FreeCAD.Vector(1, 0, 0)))
    parts["Linkage_TieBar"] = (tie_bar, (0.85, 0.58, 0.15), ("Y", 90))

    # 3x AN3 Clevis Pins on Tie-Bar + 1x Aviation Cable Wire Swivel on Master_Bellcrank
    pin_solids = []
    for (yt, zt) in tie_pts:
        pin = Part.makeCylinder(d_pin / 2.0, 12.0, FreeCAD.Vector(x_tie - 1.2, yt, zt), FreeCAD.Vector(1, 0, 0))
        head = Part.makeCylinder(d_pin * 0.8, 1.5, FreeCAD.Vector(x_tie - 2.2, yt, zt), FreeCAD.Vector(1, 0, 0))
        pin_solids.append(pin.fuse(head))
    # Aviation Cable Wire Swivel (ACS A-1250 style) pivoting on Master_Bellcrank
    swiv_pin = Part.makeCylinder(d_pin / 2.0, 10.5, FreeCAD.Vector(x_master - 2.0, yp_cab, zp_cab), FreeCAD.Vector(1, 0, 0))
    swiv_body = Part.makeCylinder(4.0, 6.0, FreeCAD.Vector(x_master - 6.2, yp_cab, zp_cab), FreeCAD.Vector(1, 0, 0))
    pin_solids.append(swiv_pin.fuse(swiv_body))
    parts["Clevis_Pins_Swivel_4x"] = (Part.makeCompound(pin_solids), (0.60, 0.62, 0.65), None)

    # ------------------------------------------------------------------
    # 8. 2-Piece CNC Split Saddle Pinch-Clamp for PTFE-Lined Bowden Conduit!
    #    Base bolts to LeftSidePlate rear wing; Cap clamps 360 deg around
    #    1/4" PTFE-lined steel conduit with 0.8 mm crush-relief gap (NO CRUSH!)
    # ------------------------------------------------------------------
    blk_w_x = x_left_out - (x_cab_axis - 8.5)  # spans from cable centerline-8.5 to LeftSidePlate
    blk_d_y = 16.0
    blk_h_z = 26.0
    clamp_y0 = cable_clamp_y - blk_d_y / 2.0
    clamp_z0 = cable_clamp_z - blk_h_z / 2.0
    split_x = x_cab_axis  # splits cleanly right down the conduit centerline!
    gap = 0.8

    # Base half (bolts to LeftSidePlate rear wing, holds inner 180 deg conduit cradle)
    base_w = x_left_out - (split_x + gap / 2.0)
    clamp_base = Part.makeBox(base_w, blk_d_y, blk_h_z, FreeCAD.Vector(split_x + gap / 2.0, clamp_y0, clamp_z0))
    # Cap half (clamps outer 180 deg of conduit)
    cap_w = (split_x - gap / 2.0) - (x_cab_axis - 8.5)
    clamp_cap = Part.makeBox(cap_w, blk_d_y, blk_h_z, FreeCAD.Vector(x_cab_axis - 8.5, clamp_y0, clamp_z0))

    # Bore conduit channel (Ø6.35 mm / 1/4" OD PTFE-lined conduit) cleanly across both halves
    cond_cyl = Part.makeCylinder(d_cond / 2.0, blk_d_y + 4.0, FreeCAD.Vector(x_cab_axis, clamp_y0 - 2.0, cable_clamp_z), FreeCAD.Vector(0, 1, 0))
    clamp_base = clamp_base.cut(cond_cyl)
    clamp_cap = clamp_cap.cut(cond_cyl)

    # 2x #8-32 through-bolts passing straight through Cap -> Base -> LeftSidePlate -> Locknuts!
    # (One pair of #8-32 stainless SHCS clamps BOTH the PTFE conduit AND bolts the block to LeftSidePlate!)
    clamp_bolt_solids = []
    for dz_c in [-9.5, +9.5]:
        zc = cable_clamp_z + dz_c
        h_cut = Part.makeCylinder(2.2, blk_w_x + 12.0, FreeCAD.Vector(x_cab_axis - 10.0, cable_clamp_y, zc), FreeCAD.Vector(1, 0, 0))
        clamp_base = clamp_base.cut(h_cut)
        clamp_cap = clamp_cap.cut(h_cut)
        # Visualize #8-32 SHCS + locknut
        cb = Part.makeCylinder(2.0, blk_w_x + t_f + 4.0, FreeCAD.Vector(x_cab_axis - 8.5, cable_clamp_y, zc), FreeCAD.Vector(1, 0, 0))
        chd = Part.makeCylinder(3.4, 3.5, FreeCAD.Vector(x_cab_axis - 12.0, cable_clamp_y, zc), FreeCAD.Vector(1, 0, 0))
        cnut = _make_hex_nut_x(x_left_in + 0.3, cable_clamp_y, zc, flats_z=6.35, thick_x=4.0)
        clamp_bolt_solids.extend([cb.fuse(chd), cnut])

    parts["Cable_Clamp_Base"] = (clamp_base, (0.20, 0.45, 0.72), None)
    parts["Cable_Clamp_Cap"] = (clamp_cap, (0.30, 0.58, 0.85), None)
    parts["Cable_Clamp_Bolts_2x"] = (Part.makeCompound(clamp_bolt_solids), (0.35, 0.37, 0.40), None)

    # PTFE-lined conduit + solid stainless inner wire reference
    p_cab_pin = FreeCAD.Vector(x_cab_axis, yp_cab, zp_cab)
    p_cab_clamp = FreeCAD.Vector(x_cab_axis, clamp_y0, cable_clamp_z)
    wvec = p_cab_clamp.sub(p_cab_pin)
    inner_wire = Part.makeCylinder(0.8, wvec.Length + 6.0, p_cab_pin, wvec)
    # Stainless ferrule cap on conduit end + PTFE-lined flexible steel jacket
    ferrule = Part.makeCylinder(d_cond / 2.0 + 0.4, 18.0, FreeCAD.Vector(x_cab_axis, clamp_y0 - 1.0, cable_clamp_z), FreeCAD.Vector(0, 1, 0))
    jacket = Part.makeCylinder(d_cond / 2.0, 52.0, FreeCAD.Vector(x_cab_axis, clamp_y0 + 17.0, cable_clamp_z), FreeCAD.Vector(0, 1, 0))
    parts["PTFE_Bowden_Cable_Ref"] = (Part.makeCompound([inner_wire, ferrule, jacket]), (0.16, 0.16, 0.18), None)

    # ------------------------------------------------------------------
    # 9. Bolt-Through Loop-End Fail-Safe Extension Spring + Standoff Bolts!
    #    Rear end: #8-32 SHCS + aluminum standoff spacer + washers + MS21042-08
    #    Front end: #8-32 SHCS + washers + MS21042-08 on Master_Bellcrank
    # ------------------------------------------------------------------
    p_spr_arm = FreeCAD.Vector(x_spr_axis, yp_spr, zp_spr)
    p_spr_post = FreeCAD.Vector(x_spr_axis, anchor_spr_y, anchor_spr_z)
    parts["FailSafe_Return_Spring"] = (_make_loop_end_spring(p_spr_arm, p_spr_post, coil_r=3.5, wire_r=0.72, n_turns=10), (0.88, 0.78, 0.25), None)

    spr_hw = []
    # Rear standoff spacer + #8-32 bolt + washers + locknut
    st_len = x_left_out - (x_spr_axis + 1.5)
    standoff = Part.makeCylinder(4.8, st_len, FreeCAD.Vector(x_spr_axis + 1.5, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    sb_rear = Part.makeCylinder(2.0, (x_left_in + 4.5) - (x_spr_axis - 2.5), FreeCAD.Vector(x_spr_axis - 2.5, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    shd_rear = Part.makeCylinder(3.4, 3.2, FreeCAD.Vector(x_spr_axis - 5.7, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    sw_rear = Part.makeCylinder(5.2, 0.9, FreeCAD.Vector(x_spr_axis - 2.2, anchor_spr_y, anchor_spr_z), FreeCAD.Vector(1, 0, 0))
    snut_rear = _make_hex_nut_x(x_left_in + 0.3, anchor_spr_y, anchor_spr_z, flats_z=6.35, thick_x=4.0)
    spr_hw.extend([standoff, sb_rear.fuse(shd_rear), sw_rear, snut_rear])

    # Front spring bolt on Master_Bellcrank (#8-32 SHCS + sleeve + washers + MS21042-08)
    sb_fr = Part.makeCylinder(2.0, (x_master + t_arm + 4.5) - (x_spr_axis - 2.2), FreeCAD.Vector(x_spr_axis - 2.2, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0))
    shd_fr = Part.makeCylinder(3.4, 3.2, FreeCAD.Vector(x_spr_axis - 5.4, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0))
    sw_fr1 = Part.makeCylinder(5.0, 0.9, FreeCAD.Vector(x_spr_axis - 2.0, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0))
    sw_fr2 = Part.makeCylinder(5.0, 0.9, FreeCAD.Vector(x_spr_axis + 1.3, yp_spr, zp_spr), FreeCAD.Vector(1, 0, 0))
    snut_fr = _make_hex_nut_x(x_master + t_arm + 0.3, yp_spr, zp_spr, flats_z=6.35, thick_x=3.8)
    spr_hw.extend([sb_fr.fuse(shd_fr), sw_fr1, sw_fr2, snut_fr])
    parts["Spring_Anchor_Hardware_2x"] = (Part.makeCompound(spr_hw), (0.48, 0.50, 0.54), None)

    return parts


def check_kinematic_sweep(p_base, cooler_assy):
    print("\n=== V3 Production Kinematic Clearance & Headroom Sweep (0, 45, 90 deg) ===")
    cooler_compound = Part.makeCompound([obj.Shape for obj in cooler_assy.Group])
    all_ok = True
    max_z_overall = 0.0

    for ang in [0.0, 45.0, 90.0]:
        p_test = dict(p_base)
        p_test["VaneAngleDeg"] = ang
        rparts = build_restrictor_parts(p_test)

        frame_static = Part.makeCompound([
            rparts["Shutter_LeftSidePlate"][0],
            rparts["Shutter_RightSidePlate"][0],
            rparts["Shutter_TopRail"][0],
            rparts["Shutter_BottomRail"][0],
            rparts["Cable_Clamp_Base"][0],
            rparts["Cable_Clamp_Cap"][0],
        ])
        vanes = [rparts[f"Louver_Vane_{i}"][0] for i in [1, 2, 3]]
        mb = rparts["Master_Bellcrank"][0]
        tb = rparts["Linkage_TieBar"][0]
        spr = rparts["FailSafe_Return_Spring"][0]

        min_v2v = min(vanes[0].distToShape(vanes[1])[0], vanes[1].distToShape(vanes[2])[0])
        min_v2f = min(v.distToShape(frame_static)[0] for v in vanes)
        min_v2c = min(v.distToShape(cooler_compound)[0] for v in vanes)
        min_mb_tb = mb.distToShape(tb)[0]
        min_spr_tb = spr.distToShape(tb)[0]

        for shp, _, _ in rparts.values():
            max_z_overall = max(max_z_overall, shp.BoundBox.ZMax)

        y_piv = -p_test["FrameDepth"] / 2.0
        th = math.radians(ang)
        y_cab = y_piv + p_test["CableArmRadius"] * math.cos(th - math.radians(135.0))
        z_mid = p_test["FramePlateThick"] + (p_test["FrameTopZ"] - 2 * p_test["FramePlateThick"]) / 2.0
        y_spr = y_piv + p_test["SpringArmRadius"] * math.cos(th + math.radians(45.0))
        z_spr = z_mid + p_test["SpringArmRadius"] * math.sin(th + math.radians(45.0))
        spr_len = math.hypot(24.0 - y_spr, 62.0 - z_spr)

        ok = (min_v2v > 0.2 and min_v2f > 0.2 and min_v2c > 0.5 and min_mb_tb > 0.2 and min_spr_tb > 1.0)
        all_ok = all_ok and ok
        print(
            f"  Angle={ang:4.0f} deg | vane-vane={min_v2v:.2f} | vane-frame={min_v2f:.2f} | "
            f"vane-cooler={min_v2c:.2f} | spr-tie={min_spr_tb:.2f} | "
            f"cable_Y={y_cab:6.2f} | spring_L={spr_len:5.2f} | PASS={ok}"
        )

    headroom = p_base["ShroudHeight"] - max_z_overall
    print(f"  Max Restrictor Z = {max_z_overall:.2f} mm ({max_z_overall/25.4:.2f}\") | "
          f"Headroom below 105 mm top baffle deck = {headroom:.2f} mm ({headroom/25.4:.2f}\")")
    assert all_ok and headroom > 10.0, "V3 kinematic or headroom check failed!"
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
        "VaneAngleDeg", "FrameTopZ", "FrameDepth", "FramePlateThick",
        "MountEarLength", "MountEarBotThick", "VaneCount", "VaneChord",
        "VaneBladeThick", "ShaftDia", "BushingOD", "ShaftAxialClear",
        "ArmThick", "TieBarThick", "TieBarRadius", "CableArmRadius",
        "SpringArmRadius", "ClevisPinDia", "ConduitOD", "FrameBoltDia",
        "NutPocketWidthY", "NutPocketDepthX",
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

    # 2. V3 Production Airflow Restrictor Assembly
    restr_assy = doc.addObject("App::Part", "Airflow_Restrictor_Assembly")
    restr_assy.Label = "Airflow_Restrictor_V3_Production_CNC"

    rparts = build_restrictor_parts(p)
    for name, (shape, color, _) in rparts.items():
        cooler_mod._add_part_feature(doc, restr_assy, name, name, shape, color)

    doc.recompute()

    # 3. Kinematic sweep & headroom check
    check_kinematic_sweep(p, cooler_assy)

    print("\n=== V3 Restrictor Part Verification ===")
    for obj in restr_assy.Group:
        bb = obj.Shape.BoundBox
        print(
            f"  {obj.Name:28s} | valid={obj.Shape.isValid()} | solids={len(obj.Shape.Solids):2d} | "
            f"X={bb.XLength:6.1f} Y={bb.YLength:5.1f} Z={bb.ZLength:5.1f} mm"
        )

    # 4. Export FCStd, STEP, and 10 bed-oriented print STLs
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
        # Clean stale V2 Cable_Clamp_Block.stl before exporting 2-piece Base + Cap
        old_blk = os.path.join(stl_dir, "Cable_Clamp_Block.stl")
        if os.path.exists(old_blk):
            os.remove(old_blk)

        stl_parts = [
            ("Shutter_LeftSidePlate", "Shutter_LeftSidePlate.stl"),
            ("Shutter_RightSidePlate", "Shutter_RightSidePlate.stl"),
            ("Shutter_TopRail", "Shutter_TopRail.stl"),
            ("Shutter_BottomRail", "Shutter_BottomRail.stl"),
            ("Louver_Vane_1", "Louver_Vane_Flat_x3.stl"),
            ("Crank_Arm_1", "Crank_Arm_PinchClamp_x3.stl"),
            ("Master_Bellcrank", "Master_Bellcrank_PinchClamp.stl"),
            ("Linkage_TieBar", "Linkage_TieBar.stl"),
            ("Cable_Clamp_Base", "Cable_Clamp_Base.stl"),
            ("Cable_Clamp_Cap", "Cable_Clamp_Cap.stl"),
        ]
        # Clean old renamed STLs
        for old_n in ["Louver_Vane_x3.stl", "Crank_Arm_x3.stl", "Master_Bellcrank.stl"]:
            op = os.path.join(stl_dir, old_n)
            if os.path.exists(op):
                os.remove(op)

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
        print(f"Exported 10 print STLs: {stl_dir}/")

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
