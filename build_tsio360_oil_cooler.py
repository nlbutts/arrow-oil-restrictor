"""
Parametric FreeCAD CAD model of the 1977 Piper Turbo Arrow III (PA-28R-201T)
Continental TSIO-360-F / FB front-mounted bar-and-plate oil cooler and
3-chamber front baffle shroud assembly.

Part References:
  - Engine Oil Cooler: Continental 646880 / Aero-Classics 8000934 / Niagara 20591A
                       (bar-and-plate horizontal core, 8-bolt engine mount)
  - Baffle Shroud:     Piper PA-28R-201T 3-chamber front oil cooler baffle assembly
                       (left outer L-baffle, 2 vertical divider baffles, top & bottom
                        decks, and diagonal front stiffener strap)

Coordinate System (aligned directly with caliper photo for easy field updates):
  - X = 0: Inside face of Left outer baffle / left edge of Chamber 1
           (+X runs left-to-right across Chamber 1 -> Chamber 2 -> Chamber 3)
  - Y = 0: Front lip plane of the 3-chamber baffle shroud (winterization plate datum)
           (+Y runs rearward toward the oil cooler core & engine crankcase)
  - Z = 0: Inner (top) face of Bottom baffle deck
           (+Z runs upward toward the Top baffle deck)

Every key dimension is stored in the 'Params' Spreadsheet (mm and inches).
Edit any value in Column B (mm) and re-run this script or recompute to update.
"""

import math
import os
import FreeCAD
import Part


def populate_params(doc):
    """Create the 'Params' Spreadsheet with photo-calibrated and OEM dimensions."""
    ss = doc.addObject("Spreadsheet::Sheet", "Params")
    ss.Label = "Params"

    ss.set("A1", "Parameter")
    ss.set("B1", "Value (mm)")
    ss.set("C1", "Value (in)")
    ss.set("D1", "Source / Verification Notes")

    # (alias, label, val_mm, note)
    rows = [
        # --- Oil Cooler Core (Continental 646880 / Aero-Classics 8000934) ---
        ("CoreWidth", "Oil Cooler Core Overall Width (X)", 210.0, "Calibrated from photo (~8.27 in fin core + end bars)"),
        ("CoreHeight", "Oil Cooler Core Overall Height (Z)", 87.0, "Calibrated from photo (~3.43 in; 8 fin rows + 9 plates)"),
        ("CoreDepth", "Oil Cooler Core Depth (Y, airflow)", 88.9, "Nominal 3.50 in bar-and-plate core depth (verify w/ calipers)"),
        ("CoreStartX", "Core Left Edge X Offset", 0.0, "Aligned with left inside baffle face (0.00 mm on caliper)"),
        ("CoreBottomGapZ", "Core Bottom Gap Above Bottom Deck (Z)", 4.0, "Calibrated from photo (~4 mm clearance/seal)"),
        ("CoreEndBarThick", "Core Left/Right End Bar Thickness (X)", 5.5, "Calibrated from photo (~5-6 mm solid aluminum end headers)"),
        ("CoreTopBotBarThick", "Core Top/Bottom Header Plate Thickness (Z)", 6.0, "Calibrated from photo (~6 mm top & bottom plates)"),
        ("FinRowCount", "Number of Horizontal Air-Fin Passages", 8.0, "Counted directly from photo (8 fin channels, 7 internal oil bars)"),
        ("OilBarThick", "Internal Horizontal Oil Plate Thickness (Z)", 3.8, "Calibrated from photo (~3.8 mm plate between fin channels)"),
        ("FinSpacing", "Vertical Corrugated Fin Pitch (X)", 4.2, "Calibrated from photo (~6 fins/inch dense corrugated fins)"),
        ("FinThick", "Individual Vertical Fin Blade Thickness (X)", 0.6, "Simplified visual thickness for crisp CAD/STEP"),
        ("FinRecessFront", "Fin Face Recess Behind Oil Bars (Y)", 1.5, "Slight recess of corrugated fins inside oil bars"),
        # --- 3-Chamber Front Baffle Shroud (calibrated to caliper plane Y=0) ---
        ("BaffleDepth", "Baffle Shroud Depth Front Lip to Core (Y)", 38.0, "Calibrated from perspective (~1.50 in in front of core)"),
        ("ShroudHeight", "Baffle Opening Clear Height (Z)", 105.0, "Calibrated from photo caliper plane (~4.13 in)"),
        ("ShroudWidth", "Top/Bottom Deck Overall Width (X)", 225.0, "Spans full cooler width past Chamber 3"),
        ("SheetThick", "Baffle Sheet Metal Thickness", 1.6, "Nominal 0.063 in (16 ga) aircraft 2024/5052 aluminum"),
        ("Chamber1Width", "Chamber 1 Width at Core Face (X)", 79.0, "Calibrated from photo (0 mm to Divider #1 @ ~79 mm)"),
        ("Chamber2Width", "Chamber 2 Width at Core Face (X)", 73.0, "Calibrated from photo (Divider #1 @ 79 mm to Divider #2 @ ~152 mm)"),
        ("Div2FrontShiftX", "Divider #2 Front Edge Rightward Cant (X)", 12.0, "Calibrated from photo (Divider #2 angles right toward front)"),
        ("FlangeTabWidth", "Baffle Vertical Mounting Flange Width (X)", 22.0, "Calibrated from photo (~0.87 in top/bottom bent tabs)"),
        ("FastenerHoleDia", "Mounting Screw / Nutplate Hole Dia", 5.0, "Nominal #10 / AN3 clearance hole (~0.197 in)"),
        # --- Diagonal Front Stiffener Strap ---
        ("StrapWidth", "Diagonal Stiffener Strap Width", 9.5, "Calibrated from photo (~3/8 in flat aluminum strap)"),
        ("StrapThick", "Diagonal Stiffener Strap Thickness (Y)", 3.0, "Calibrated from photo (~1/8 in bar)"),
        ("StrapFrontOffsetY", "Strap Gap In Front of Core Face (Y)", 3.0, "Runs just ahead of oil cooler fin face"),
        # --- Bottom Engine-Mount Base Pad (Continental 646880 / 8000934 8-bolt pad) ---
        ("MountBaseLength", "Bottom 8-Bolt Mount Flange Length (X)", 246.9, "Verified Continental 646880 / 8000934 overall length (9.72 in)"),
        ("MountBaseDepth", "Bottom 8-Bolt Mount Flange Depth (Y)", 76.2, "Nominal 3.00 in crankcase gasket pad depth (gasket 654117)"),
        ("MountBaseThick", "Bottom Mount Flange Thickness (Z)", 10.0, "Nominal CNC base flange thickness under core (verify w/ calipers)"),
    ]

    for idx, (alias, label, val_mm, note) in enumerate(rows, start=2):
        ss.set(f"A{idx}", label)
        ss.set(f"B{idx}", f"{val_mm}")
        if alias == "FinRowCount":
            ss.set(f"C{idx}", f"=B{idx}")
        else:
            ss.set(f"C{idx}", f"=B{idx} / 25.4")
        ss.setAlias(f"B{idx}", alias)
        ss.set(f"D{idx}", note)

    # Derived Chamber 3 width reference row
    d_row = len(rows) + 3
    ss.set(f"A{d_row}", "Chamber 3 Width at Core Face (derived)")
    ss.set(f"B{d_row}", "=CoreWidth - Chamber1Width - Chamber2Width")
    ss.set(f"C{d_row}", f"=B{d_row} / 25.4")
    ss.setAlias(f"B{d_row}", "Chamber3Width")
    ss.set(f"D{d_row}", "Auto: CoreWidth - Chamber1Width - Chamber2Width (~58 mm / 2.28 in)")

    doc.recompute()
    return ss


def _p(ss, alias):
    val = ss.get(alias)
    return float(val.Value) if hasattr(val, "Value") else float(val)


def _make_cooler_core_shape(p):
    """
    Build the Continental TSIO-360 bar-and-plate finned oil cooler solid:
      - Outer structural frame (top/bottom headers + left/right end bars)
      - 7 internal horizontal oil-passage bars creating 8 air-fin passages
      - Dense vertical cooling fin blades across all 8 passages
      - Rear Continental 8-bolt engine-mounting flange/base pad
    """
    x0 = p["CoreStartX"]
    y0 = p["BaffleDepth"]
    z0 = p["CoreBottomGapZ"]

    W = p["CoreWidth"]
    H = p["CoreHeight"]
    D = p["CoreDepth"]
    t_end = p["CoreEndBarThick"]
    t_tb = p["CoreTopBotBarThick"]
    n_rows = int(round(p["FinRowCount"]))
    t_bar = p["OilBarThick"]
    fin_pitch = p["FinSpacing"]
    t_fin = p["FinThick"]
    fin_recess = p["FinRecessFront"]

    solids = []

    # 1. Top and bottom horizontal header plates
    solids.append(Part.makeBox(W, D, t_tb, FreeCAD.Vector(x0, y0, z0)))
    solids.append(Part.makeBox(W, D, t_tb, FreeCAD.Vector(x0, y0, z0 + H - t_tb)))

    # 2. Left and right vertical end header bars
    solids.append(Part.makeBox(t_end, D, H, FreeCAD.Vector(x0, y0, z0)))
    solids.append(Part.makeBox(t_end, D, H, FreeCAD.Vector(x0 + W - t_end, y0, z0)))

    # 3. Internal horizontal oil-passage plates/bars (n_rows - 1 bars)
    inner_h = H - 2.0 * t_tb
    ch_h = (inner_h - (n_rows - 1) * t_bar) / n_rows
    inner_w = W - 2.0 * t_end

    for i in range(1, n_rows):
        z_bar = z0 + t_tb + i * ch_h + (i - 1) * t_bar
        solids.append(Part.makeBox(inner_w, D, t_bar, FreeCAD.Vector(x0 + t_end, y0, z_bar)))

    # 4. Vertical corrugated-style cooling fins inside the core (spanning full inner height,
    #    recessed slightly behind front/rear oil bar faces for authentic bar-and-plate look)
    fin_depth = D - 2.0 * fin_recess
    n_fins = int(inner_w // fin_pitch)
    x_fin_start = x0 + t_end + (inner_w - (n_fins - 1) * fin_pitch) / 2.0 - t_fin / 2.0
    for j in range(n_fins):
        xf = x_fin_start + j * fin_pitch
        solids.append(
            Part.makeBox(
                t_fin,
                fin_depth,
                inner_h + 0.4,  # tiny overlap into top/bottom headers for clean boolean
                FreeCAD.Vector(xf, y0 + fin_recess, z0 + t_tb - 0.2),
            )
        )

    # 5. Bottom Continental 8-bolt CNC engine-mount base pad (bolts to crankcase pad;
    #    leaves front-to-back cooling airflow through all 8 fin passages 100% unobstructed!)
    base_len = p["MountBaseLength"]
    base_d = p["MountBaseDepth"]
    base_t = p["MountBaseThick"]
    x_base = x0 + (W - base_len) / 2.0
    y_base = y0 + (D - base_d) / 2.0
    z_base = z0 - base_t + 0.5  # slight overlap into bottom header plate for clean fuse
    base_box = Part.makeBox(base_len, base_d, base_t, FreeCAD.Vector(x_base, y_base, z_base))

    # Cut 8 vertical mounting bolt holes (2 rows x 4 columns) + 2 oil transfer ports
    bolt_dia = 6.8  # 1/4" stud clearance (~0.266 in)
    bolt_x_offsets = [12.0, 62.0, base_len - 62.0, base_len - 12.0]
    bolt_y_offsets = [10.0, base_d - 10.0]
    cut_cyls = []
    for bx in bolt_x_offsets:
        for by in bolt_y_offsets:
            cyl = Part.makeCylinder(
                bolt_dia / 2.0,
                base_t + 4.0,
                FreeCAD.Vector(x_base + bx, y_base + by, z_base - 2.0),
                FreeCAD.Vector(0, 0, 1),
            )
            cut_cyls.append(cyl)
    # 2 oil transfer ports through crankcase base pad (left & right end headers)
    for px in [x0 + 28.0, x0 + W - 28.0]:
        cut_cyls.append(
            Part.makeCylinder(
                9.5,
                base_t + 3.0,
                FreeCAD.Vector(px, y0 + D / 2.0, z_base - 1.5),
                FreeCAD.Vector(0, 0, 1),
            )
        )
    base_pad = base_box.cut(Part.makeCompound(cut_cyls))
    solids.append(base_pad)

    # Fuse into a single clean watertight solid
    core_shape = solids[0].multiFuse(solids[1:])
    return core_shape


def _make_angled_baffle_wall(x_front, x_back, y_front, y_back, z_bot, z_top, t, tab_dir, tab_w, hole_dia, strap_slot=None):
    """
    Build a sheet-metal vertical baffle wall (optionally canted in XY from x_front to x_back)
    with bent top and bottom mounting flange tabs (+X if tab_dir=+1, -X if tab_dir=-1)
    and mounting fastener holes. Optionally cuts a clearance slot for the diagonal strap.
    """
    # Vertical web polygon in XY plane, extruded from z_bot to z_top
    dx = x_back - x_front
    dy = y_back - y_front
    L = math.hypot(dx, dy)
    # Outward normal in XY (pointing +X when dx=0, dy>0)
    nx = dy / L
    ny = -dx / L
    # Offset web by thickness t along tab_dir * normal so inner/outer edges stay clean
    ox = nx * (t / 2.0)
    oy = ny * (t / 2.0)

    p1 = FreeCAD.Vector(x_front - ox, y_front - oy, z_bot)
    p2 = FreeCAD.Vector(x_back - ox, y_back - oy, z_bot)
    p3 = FreeCAD.Vector(x_back + ox, y_back + oy, z_bot)
    p4 = FreeCAD.Vector(x_front + ox, y_front + oy, z_bot)
    wire = Part.makePolygon([p1, p2, p3, p4, p1])
    web = Part.Face(wire).extrude(FreeCAD.Vector(0, 0, z_top - z_bot))

    # Top and bottom bent mounting tabs (in XY plane, thickness t along Z)
    # Tab spans from the wall line along tab_dir * tab_w
    def make_tab(z_start):
        tx_f = x_front + tab_dir * tab_w
        tx_b = x_back + tab_dir * tab_w
        # Ensure tab overlaps web cleanly
        wx_f = x_front - tab_dir * (t / 2.0)
        wx_b = x_back - tab_dir * (t / 2.0)
        q1 = FreeCAD.Vector(wx_f, y_front + 2.0, z_start)
        q2 = FreeCAD.Vector(wx_b, y_back - 2.0, z_start)
        q3 = FreeCAD.Vector(tx_b, y_back - 2.0, z_start)
        q4 = FreeCAD.Vector(tx_f, y_front + 2.0, z_start)
        tw = Part.makePolygon([q1, q2, q3, q4, q1])
        tab = Part.Face(tw).extrude(FreeCAD.Vector(0, 0, t))
        # Fastener hole centered in the tab
        hx = 0.5 * (x_front + x_back) + tab_dir * (tab_w * 0.52)
        hy = 0.5 * (y_front + y_back)
        hole = Part.makeCylinder(
            hole_dia / 2.0,
            t + 4.0,
            FreeCAD.Vector(hx, hy, z_start - 2.0),
            FreeCAD.Vector(0, 0, 1),
        )
        return tab.cut(hole)

    top_tab = make_tab(z_top - t)
    bot_tab = make_tab(z_bot)

    wall = web.multiFuse([top_tab, bot_tab])

    # Optional diagonal strap clearance notch on the back edge (near the oil cooler face)
    if strap_slot is not None:
        z_center, slot_h, slot_depth_y = strap_slot
        xc = x_back
        notch = Part.makeBox(
            t + 20.0,
            slot_depth_y + 2.0,
            slot_h,
            FreeCAD.Vector(xc - 10.0, y_back - slot_depth_y, z_center - slot_h / 2.0),
        )
        wall = wall.cut(notch)

    return wall


def _make_diagonal_strap(p):
    """
    Build the diagonal flat aluminum stiffener strap running from bottom-left
    of Chamber 1 to top-right of Chamber 3, just in front of the oil cooler face.
    """
    x1 = p["CoreStartX"] + 5.0
    z1 = p["CoreBottomGapZ"] + 7.5
    x2 = p["CoreStartX"] + p["CoreWidth"] - 6.0
    z2 = p["CoreBottomGapZ"] + p["CoreHeight"] - 10.5

    y_front = p["BaffleDepth"] - p["StrapFrontOffsetY"] - p["StrapThick"]
    t_y = p["StrapThick"]
    w = p["StrapWidth"]

    dx = x2 - x1
    dz = z2 - z1
    L = math.hypot(dx, dz)
    # Unit normal in XZ plane
    nx = -dz / L
    nz = dx / L
    # Extend slightly past endpoints for rounded/clean end tabs
    ux = dx / L
    uz = dz / L
    ext = 4.0
    ax, az = x1 - ux * ext, z1 - uz * ext
    bx, bz = x2 + ux * ext, z2 + uz * ext

    hw = w / 2.0
    pts = [
        FreeCAD.Vector(ax - nx * hw, y_front, az - nz * hw),
        FreeCAD.Vector(bx - nx * hw, y_front, bz - nz * hw),
        FreeCAD.Vector(bx + nx * hw, y_front, bz + nz * hw),
        FreeCAD.Vector(ax + nx * hw, y_front, az + nz * hw),
    ]
    wire = Part.makePolygon(pts + [pts[0]])
    strap = Part.Face(wire).extrude(FreeCAD.Vector(0, t_y, 0))

    # Small mounting holes at both ends
    for ex, ez in [(x1, z1), (x2, z2)]:
        cyl = Part.makeCylinder(
            2.4,
            t_y + 4.0,
            FreeCAD.Vector(ex, y_front - 2.0, ez),
            FreeCAD.Vector(0, 1, 0),
        )
        strap = strap.cut(cyl)

    return strap, (x1, z1, x2, z2)


def _add_part_feature(doc, part_group, name, label, shape, color):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    part_group.addObject(obj)
    if FreeCAD.GuiUp and hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.DisplayMode = "Flat Lines"
    return obj


def build_tsio360_oil_cooler(export_dir=None):
    doc_name = "Piper_Turbo_Arrow_III_TSIO360_Oil_Cooler"
    if doc_name in FreeCAD.listDocuments():
        FreeCAD.closeDocument(doc_name)
    doc = FreeCAD.newDocument(doc_name)

    ss = populate_params(doc)
    p = {
        k: _p(ss, k)
        for k in [
            "CoreWidth", "CoreHeight", "CoreDepth", "CoreStartX", "CoreBottomGapZ",
            "CoreEndBarThick", "CoreTopBotBarThick", "FinRowCount", "OilBarThick",
            "FinSpacing", "FinThick", "FinRecessFront",
            "BaffleDepth", "ShroudHeight", "ShroudWidth", "SheetThick",
            "Chamber1Width", "Chamber2Width", "Div2FrontShiftX",
            "FlangeTabWidth", "FastenerHoleDia",
            "StrapWidth", "StrapThick", "StrapFrontOffsetY",
            "MountBaseLength", "MountBaseDepth", "MountBaseThick",
        ]
    }

    assy = doc.addObject("App::Part", "TSIO360_OilCooler_Assembly")
    assy.Label = "TSIO360_OilCooler_3Chamber_Assembly"

    # 1. Oil Cooler Core (bar-and-plate with 8 finned passages + rear mount pad)
    core_shape = _make_cooler_core_shape(p)
    core_obj = _add_part_feature(
        doc, assy, "OilCooler_Core", "OilCooler_Core_646880", core_shape, (0.72, 0.74, 0.77)
    )

    # 2. Diagonal Stiffener Strap
    strap_shape, (sx1, sz1, sx2, sz2) = _make_diagonal_strap(p)
    strap_obj = _add_part_feature(
        doc, assy, "Diagonal_Brace_Strap", "Diagonal_Brace_Strap", strap_shape, (0.82, 0.84, 0.86)
    )

    def strap_z_at(x):
        return sz1 + (sz2 - sz1) * ((x - sx1) / (sx2 - sx1))

    # 3. Three Vertical Sheet-Metal Baffles forming the 3 Chambers:
    #    - Left Outer L-Baffle (at X = 0, tabs bent inward +X)
    #    - Divider Baffle #1 (at X = Chamber1Width, tabs bent left -X, notched for strap)
    #    - Divider Baffle #2 (at X = Chamber1Width + Chamber2Width at core, canted +Div2FrontShiftX
    #                         at front, tabs bent left -X, notched for strap)
    t = p["SheetThick"]
    H_s = p["ShroudHeight"]
    D_b = p["BaffleDepth"]
    tab_w = p["FlangeTabWidth"]
    h_dia = p["FastenerHoleDia"]
    slot_depth = p["StrapFrontOffsetY"] + p["StrapThick"] + 4.0
    slot_h = p["StrapWidth"] + 5.0

    # Left outer baffle wall (slightly outboard of X=0 by t/2 so inside face is at X=0)
    left_wall_shape = _make_angled_baffle_wall(
        x_front=-t / 2.0,
        x_back=-t / 2.0,
        y_front=0.0,
        y_back=D_b,
        z_bot=0.0,
        z_top=H_s,
        t=t,
        tab_dir=+1,
        tab_w=tab_w,
        hole_dia=h_dia,
        strap_slot=None,
    )
    _add_part_feature(
        doc, assy, "Baffle_LeftOuter", "Baffle_LeftOuter_Wall", left_wall_shape, (0.64, 0.66, 0.68)
    )

    # Divider #1 (between Chamber 1 & Chamber 2)
    x_d1 = p["Chamber1Width"]
    div1_shape = _make_angled_baffle_wall(
        x_front=x_d1,
        x_back=x_d1,
        y_front=0.0,
        y_back=D_b,
        z_bot=0.0,
        z_top=H_s,
        t=t,
        tab_dir=-1,
        tab_w=tab_w,
        hole_dia=h_dia,
        strap_slot=(strap_z_at(x_d1), slot_h, slot_depth),
    )
    _add_part_feature(
        doc, assy, "Baffle_Divider1", "Baffle_Divider1_Ch1_Ch2", div1_shape, (0.64, 0.66, 0.68)
    )

    # Divider #2 (between Chamber 2 & Chamber 3, angled outward toward front)
    x_d2_back = p["Chamber1Width"] + p["Chamber2Width"]
    x_d2_front = x_d2_back + p["Div2FrontShiftX"]
    div2_shape = _make_angled_baffle_wall(
        x_front=x_d2_front,
        x_back=x_d2_back,
        y_front=0.0,
        y_back=D_b,
        z_bot=0.0,
        z_top=H_s,
        t=t,
        tab_dir=-1,
        tab_w=tab_w + 4.0,
        hole_dia=h_dia,
        strap_slot=(strap_z_at(x_d2_back), slot_h, slot_depth),
    )
    _add_part_feature(
        doc, assy, "Baffle_Divider2", "Baffle_Divider2_Ch2_Ch3", div2_shape, (0.64, 0.66, 0.68)
    )

    # 4. Top and Bottom Horizontal Baffle Decks (with matching fastener holes)
    deck_x0 = -10.0
    deck_w = p["ShroudWidth"] + 10.0
    deck_d = D_b + 12.0  # extends slightly back over top/bottom of cooler core
    top_deck = Part.makeBox(deck_w, deck_d, t, FreeCAD.Vector(deck_x0, 0.0, H_s))
    bot_deck = Part.makeBox(deck_w, deck_d, t, FreeCAD.Vector(deck_x0, 0.0, -t))

    # Matching screw holes through top deck & 3.000" (76.20 mm) pitch bolts on bottom (cylinder-side) deck
    deck_hole_xs = [
        tab_w * 0.52,
        x_d1 - tab_w * 0.52,
        0.5 * (x_d2_front + x_d2_back) - (tab_w + 4.0) * 0.52,
    ]
    bot_deck_hole_xs = [47.50, 123.70, 199.90]
    hy = 0.5 * D_b
    for hx in deck_hole_xs:
        top_deck = top_deck.cut(
            Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, hy, H_s - 2.0), FreeCAD.Vector(0, 0, 1))
        )
    for hx in bot_deck_hole_xs:
        bot_deck = bot_deck.cut(
            Part.makeCylinder(h_dia / 2.0, t + 4.0, FreeCAD.Vector(hx, 18.0, -t - 2.0), FreeCAD.Vector(0, 0, 1))
        )

    _add_part_feature(doc, assy, "Baffle_TopDeck", "Baffle_TopDeck", top_deck, (0.58, 0.60, 0.63))
    _add_part_feature(doc, assy, "Baffle_BottomDeck", "Baffle_BottomDeck", bot_deck, (0.58, 0.60, 0.63))

    doc.recompute()

    # Set clean isometric view in GUI
    if FreeCAD.GuiUp:
        try:
            import FreeCADGui
            v = FreeCADGui.ActiveDocument.ActiveView
            v.viewIsometric()
            v.fitAll()
        except Exception:
            pass

    # Verification printout
    print("=== PA-28R-201T Continental TSIO-360 Oil Cooler & 3-Chamber Baffle Verification ===")
    for obj in assy.Group:
        bb = obj.Shape.BoundBox
        print(
            f"{obj.Name:22s} | valid={obj.Shape.isValid()} | solids={len(obj.Shape.Solids)} | "
            f"X={bb.XLength:.1f} Y={bb.YLength:.1f} Z={bb.ZLength:.1f} mm"
        )
    cbb = core_obj.Shape.BoundBox
    print(f"Core Envelope: {cbb.XLength:.1f} x {cbb.YLength:.1f} x {cbb.ZLength:.1f} mm "
          f"({cbb.XLength/25.4:.2f} x {cbb.YLength/25.4:.2f} x {cbb.ZLength/25.4:.2f} in)")
    print(f"3 Chambers @ core face: Ch1={p['Chamber1Width']:.1f} mm ({p['Chamber1Width']/25.4:.2f}\"), "
          f"Ch2={p['Chamber2Width']:.1f} mm ({p['Chamber2Width']/25.4:.2f}\"), "
          f"Ch3={p['CoreWidth']-p['Chamber1Width']-p['Chamber2Width']:.1f} mm "
          f"({(p['CoreWidth']-p['Chamber1Width']-p['Chamber2Width'])/25.4:.2f}\")")

    if export_dir:
        os.makedirs(export_dir, exist_ok=True)
        fcstd_path = os.path.join(export_dir, f"{doc_name}.FCStd")
        step_path = os.path.join(export_dir, f"{doc_name}.step")
        doc.saveAs(fcstd_path)
        try:
            import Import
            Import.export([assy], step_path)
        except Exception:
            Part.export(list(assy.Group), step_path)
        print(f"Saved FreeCAD doc: {fcstd_path}")
        print(f"Exported STEP:     {step_path}")

    return doc, assy


if __name__ == "__main__":
    build_tsio360_oil_cooler(export_dir="/home/nlbutts/projects/Arrow/oil-cooler")
