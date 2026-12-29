"""
Render FreeCAD 1.1 High-Res Engineering Views (Exploded, ISO Mounted, Ch3 Actuator Detail,
Ch1 Front-Ear & Core-Support Detail, Top-Down View) AND Synchronized Dual-View Animation
(MP4 + GIF: Left = 3/4 Mounted ISO, Right = Top-Down Into Sliding Plates) for the
Rev S1 2-Plate Sliding-Gate Oil Cooler Restrictor (sliding_plate_design/).
"""

import math
import os
import subprocess
import sys

import FreeCAD
import FreeCADGui
import Part
from pivy import coin
from PIL import Image, ImageDraw, ImageFont

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
SCRATCH_VIEWS = "/home/nlbutts/.gemini/antigravity/brain/2b7347f9-d630-45b5-8a95-983f59688ee9/scratch/sliding_views"
SCRATCH_FRAMES = "/home/nlbutts/.gemini/antigravity/brain/2b7347f9-d630-45b5-8a95-983f59688ee9/scratch/sliding_anim_frames"

for pth in (ROOT_DIR, THIS_DIR):
    if pth not in sys.path:
        sys.path.insert(0, pth)

import build_tsio360_oil_cooler as cooler_mod
import build_sliding_plate_restrictor as slide_mod


def _set_cam(view, pos, target, up, orth=True, height=None):
    cam = view.getCameraNode()
    if orth and not isinstance(cam, coin.SoOrthographicCamera):
        view.setCameraType("Orthographic")
        cam = view.getCameraNode()
    cam.position.setValue(*pos)
    # Compute orientation looking from pos -> target with approximate up vector
    p = FreeCAD.Vector(*pos)
    t = FreeCAD.Vector(*target)
    u = FreeCAD.Vector(*up).normalize()
    z_ax = (p - t).normalize()
    x_ax = u.cross(z_ax).normalize()
    y_ax = z_ax.cross(x_ax).normalize()
    m = FreeCAD.Matrix(
        x_ax.x, y_ax.x, z_ax.x, 0,
        x_ax.y, y_ax.y, z_ax.y, 0,
        x_ax.z, y_ax.z, z_ax.z, 0,
        0, 0, 0, 1,
    )
    rot = FreeCAD.Rotation(m)
    q = rot.Q
    cam.orientation.setValue(q[0], q[1], q[2], q[3])
    cam.focalDistance.setValue((p - t).Length)
    if height is not None and hasattr(cam, "height"):
        cam.height.setValue(height)


def _get_params(doc, ss, dz=0.0):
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
    p["SlideStrokeMm"] = dz
    return p


def _load_font(size):
    for fp in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
               "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def _make_cotter_pin(origin, axis_dir, eye_normal, length=13.5, wire_r=0.72):
    """Build a recognizable 3/64\" x 1/2\" SS split cotter pin with eye loop + twin legs."""
    u = FreeCAD.Vector(*axis_dir).normalize()
    n = FreeCAD.Vector(*eye_normal).normalize()
    v = u.cross(n).normalize()
    o = FreeCAD.Vector(*origin)
    eye = Part.makeTorus(1.85, wire_r, o, n)
    leg1_start = o + u * 1.4 + v * 0.65
    leg2_start = o + u * 1.4 - v * 0.65
    leg1 = Part.makeCylinder(wire_r, length, leg1_start, (u + v * 0.06).normalize())
    leg2 = Part.makeCylinder(wire_r, length * 0.88, leg2_start, (u - v * 0.14).normalize())
    return eye.multiFuse([leg1, leg2])


def _make_dashed_axis(p1, p2, dash=3.2, gap=2.4, r=0.22):
    v = p2.sub(p1)
    L = v.Length
    if L < 1.0:
        return []
    u = FreeCAD.Vector(v).normalize()
    segs = []
    d = 0.0
    while d < L:
        dl = min(dash, L - d)
        if dl > 0.4:
            segs.append(Part.makeCylinder(r, dl, p1 + u * d, u))
        d += dash + gap
    return segs


def build_exploded_individual_parts(p):
    """
    Build EVERY machined plate (M1-M6) and EVERY distinct purchased hardware SKU (B1-B19)
    as separate, cleanly spaced, high-contrast solids for the Sheet 1 1-to-1 Exploded View!
    """
    rparts0 = slide_mod.build_sliding_restrictor_parts(p)

    t_pl = p["SlidePlateThick"]            # 3.175
    ptfe_gap = p["PTFEGap"]                # 0.79
    ptfe_od = p["PTFEBushOD"]              # 9.525
    sp_len = p["GuideSpacerLen"]           # 4.76
    d_cond = p["ConduitOD"]                # 6.35
    max_dx = p["MaxStrokeMm"]              # 16.00

    y_m1_bot = -10.125
    y_m1_top = y_m1_bot - t_pl             # -13.300
    y_m2_bot = y_m1_top - ptfe_gap         # -14.090
    y_m2_top = y_m2_bot - t_pl             # -17.265
    y_sp_top = y_m1_top - sp_len           # -18.060
    y_m6_top = y_m1_bot + ptfe_gap         # -9.335
    y_m6_bot = y_m6_top + t_pl             # -6.160

    guide_xs = [26.50, 152.00]
    guide_zs = [14.50, 95.50]

    x_cab, y_cab = 210.20, 14.10
    y_spr1, y_spr2 = y_cab, y_cab + 11.50
    z_adel, x_adel_bolt = 92.50, 198.70
    x_spr_fix, z_spr_anchor = 215.50, 10.50

    x_piv, z_piv = 182.20, 66.00
    R_drv, R_cab = 22.00, 28.00
    R_spr_mov = R_cab + 5.50
    x_m5_out = 25.15
    x_m5_in = x_m5_out - t_pl
    z_m5_spr_r, z_m5_cab_r = -13.00, 0.00

    sin_a = -0.5 * max_dx / R_drv
    alpha_rad = math.asin(sin_a)
    alpha_deg = math.degrees(alpha_rad)
    ca, sa = math.cos(alpha_rad), math.sin(alpha_rad)
    x_drv = x_piv + R_drv * sa
    z_drv = z_piv - R_drv * ca

    def _xform_m6(shp_in, offset=(0, 0, 0)):
        s = shp_in.copy()
        s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, -1, 0), alpha_deg)
        s.translate(FreeCAD.Vector(x_piv + offset[0], offset[1], z_piv + offset[2]))
        return s

    def _tr(shp, off):
        s = shp.copy()
        s.translate(FreeCAD.Vector(*off))
        return s

    out = {}
    axis_segs = []

    # --- M1-M6 Machined Plates (Cleanly separated so M4, M3, M6, M5 are 100% unobstructed!) ---
    off_m1 = (0.0, 0.0, 0.0)
    off_m2 = (0.0, -40.0, 0.0)
    off_m3 = (0.0, +36.0, -34.0)
    off_m4 = (-14.0, +2.0, +98.0)
    off_m6 = (+28.0, +24.0, -4.0)
    off_m5 = (+68.0, +44.0, -8.0)

    out["Expl_M1_FixedBase"] = (_tr(rparts0["Fixed_Base_Plate"][0], off_m1), (0.24, 0.50, 0.78))
    out["Expl_M2_SlidingGate"] = (_tr(rparts0["Sliding_Gate_Plate"][0], off_m2), (0.90, 0.42, 0.12))
    out["Expl_M3_FrontMount"] = (_tr(rparts0["Front_Mount_Plate"][0], off_m3), (0.18, 0.40, 0.68))
    out["Expl_M4_RearSupport"] = (_tr(rparts0["Rear_CoreSupport_Plate"][0], off_m4), (0.28, 0.58, 0.84))
    out["Expl_M6_Bellcrank"] = (_tr(rparts0["Bellcrank_90deg"][0], off_m6), (0.92, 0.58, 0.14))
    out["Expl_M5_DropTab"] = (_tr(rparts0["Ch3_Cable_Pull_DropTab"][0], off_m5), (0.82, 0.28, 0.10))

    # --- Guide-Post Stack (4x guides separated cleanly layer-by-layer along Y!) ---
    # Y-offsets relative to native coords (so every single SKU sits on its own clean horizontal plane):
    #   B4 flush screw (below M1):    dy = +22
    #   M1 Fixed_Base_Plate:          dy =   0
    #   B3 SS inner sleeve:           dy = -13
    #   B1 PTFE flanged bearing:      dy = -26
    #   M2 Sliding_Gate_Plate:        dy = -40
    #   B2 PTFE top flat washer:      dy = -56
    #   B6 #10 SS flat washer:        dy = -70
    #   B7 #10-32 SS castle nut:      dy = -85
    #   B18 0.032" SS safety wire:    dy = -99
    b1_solids, b2_solids, b3_solids, b4_solids = [], [], [], []
    b6_solids, b7_solids, b18_solids = [], [], []

    for gx in guide_xs:
        for gz in guide_zs:
            # B4: #10-32 x 5/8" 100° flush screw (inserted from below M1)
            hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(gx, y_m1_bot, gz), FreeCAD.Vector(0, -1, 0))
            sh = Part.makeCylinder(2.38, 13.6, FreeCAD.Vector(gx, y_m1_bot - 2.25, gz), FreeCAD.Vector(0, -1, 0))
            b4_solids.append(_tr(hd.fuse(sh), (0, +24.0, 0)))

            # B3: 304 SS rigid inner sleeve (1/4" OD x 7/32" lg)
            sp = Part.makeCylinder(3.175, sp_len, FreeCAD.Vector(gx, y_sp_top, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(2.48, sp_len + 2.0, FreeCAD.Vector(gx, y_sp_top - 1.0, gz), FreeCAD.Vector(0, 1, 0))
            )
            b3_solids.append(_tr(sp, (0, -10.0, 0)))

            # B1: 500°F PTFE flanged sleeve bearing
            fl = Part.makeCylinder(6.35, ptfe_gap + 0.35, FreeCAD.Vector(gx, y_m2_bot, gz), FreeCAD.Vector(0, 1, 0))
            bar = Part.makeCylinder(ptfe_od / 2.0, t_pl, FreeCAD.Vector(gx, y_m2_top, gz), FreeCAD.Vector(0, 1, 0))
            bush = fl.fuse(bar).cut(Part.makeCylinder(3.25, t_pl + ptfe_gap + 2.0, FreeCAD.Vector(gx, y_m2_top - 1.0, gz), FreeCAD.Vector(0, 1, 0)))
            b1_solids.append(_tr(bush, (0, -22.0, 0)))

            # B2: 500°F PTFE top flat washer
            w_ptfe = Part.makeCylinder(6.35, 0.95, FreeCAD.Vector(gx, y_m2_top - 0.95, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(3.25, 2.5, FreeCAD.Vector(gx, y_m2_top - 1.5, gz), FreeCAD.Vector(0, 1, 0))
            )
            b2_solids.append(_tr(w_ptfe, (0, -56.0, 0)))

            # B6: #10 AN960 SS flat washer
            w_ss = Part.makeCylinder(5.55, 0.95, FreeCAD.Vector(gx, y_sp_top - 0.95, gz), FreeCAD.Vector(0, 1, 0)).cut(
                Part.makeCylinder(2.50, 2.5, FreeCAD.Vector(gx, y_sp_top - 1.5, gz), FreeCAD.Vector(0, 1, 0))
            )
            b6_solids.append(_tr(w_ss, (0, -70.0, 0)))

            # B7: #10-32 SS slotted castle nut
            cn = slide_mod._make_castle_nut_y(gx, y_sp_top - 0.80 - 6.35, gz, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=-1)
            b7_solids.append(_tr(cn, (0, -86.0, 0)))

        # B18: 0.032" SS safety lock wire spanning left-to-right guide castle nuts
        for gz in guide_zs:
            pass
    for gz in guide_zs:
        w = slide_mod._make_safety_wire(
            FreeCAD.Vector(guide_xs[0], y_sp_top - 5.5 - 100.0, gz),
            FreeCAD.Vector(guide_xs[1], y_sp_top - 5.5 - 100.0, gz),
            r=0.58,
        )
        if w is not None:
            b18_solids.append(w)

    # Dashed guide-stack explosion axis on Front-Left & Front-Right guide posts
    for gx, gz in ((guide_xs[0], guide_zs[0]), (guide_xs[1], guide_zs[0])):
        axis_segs.extend(_make_dashed_axis(
            FreeCAD.Vector(gx, y_m1_bot + 26.0, gz),
            FreeCAD.Vector(gx, y_sp_top - 106.0, gz),
        ))

    # --- Bellcrank Pivot Stack @ (x_piv, z_piv) ---
    # B4 flush screw enters from top of M1; B3 sleeve & B1 bushing & B2 washer & B6 & B7 below M6!
    hd_p = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_piv, y_m1_top, z_piv), FreeCAD.Vector(0, 1, 0))
    sh_p = Part.makeCylinder(2.38, 13.6, FreeCAD.Vector(x_piv, y_m1_top + 2.25, z_piv), FreeCAD.Vector(0, 1, 0))
    b4_solids.append(_tr(hd_p.fuse(sh_p), (0.0, -18.0, 0.0)))

    # --- Scotch-Yoke Drive Pin Stack (B5 hex bolt clearly visible below M6, plus roller above M2!) ---
    drv_sp_len = y_m6_top - y_sp_top
    drv_hd = slide_mod._make_hex_prism_axis(FreeCAD.Vector(x_drv, y_m6_bot, z_drv), 1, flats=9.52, thick=3.3)
    drv_sh = Part.makeCylinder(2.38, 19.05, FreeCAD.Vector(x_drv, y_m6_bot, z_drv), FreeCAD.Vector(0, -1, 0))
    b5_solid = _tr(drv_hd.fuse(drv_sh), (off_m6[0], off_m6[1] + 24.0, off_m6[2]))
    out["Expl_B5_YokeHexBolt"] = (b5_solid, (0.28, 0.32, 0.38))

    # Long 3/8" B3 sleeve & B1 PTFE roller above M2 yoke slot
    drv_sp = Part.makeCylinder(3.175, drv_sp_len, FreeCAD.Vector(x_drv, y_sp_top, z_drv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.48, drv_sp_len + 2.0, FreeCAD.Vector(x_drv, y_sp_top - 1.0, z_drv), FreeCAD.Vector(0, 1, 0))
    )
    b3_solids.append(_tr(drv_sp, (0.0, -16.0, 0.0)))
    rol_ptfe = Part.makeCylinder(ptfe_od / 2.0, t_pl + 0.5, FreeCAD.Vector(x_drv, y_m2_top - 0.25, z_drv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(3.25, t_pl + 2.0, FreeCAD.Vector(x_drv, y_m2_top - 1.0, z_drv), FreeCAD.Vector(0, 1, 0))
    )
    b1_solids.append(_tr(rol_ptfe, (0.0, -56.0, 0.0)))
    drv_w = Part.makeCylinder(5.55, 0.95, FreeCAD.Vector(x_drv, y_sp_top - 0.95, z_drv), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, 2.5, FreeCAD.Vector(x_drv, y_sp_top - 1.5, z_drv), FreeCAD.Vector(0, 1, 0))
    )
    b6_solids.append(_tr(drv_w, (0.0, -70.0, 0.0)))
    drv_cn = slide_mod._make_castle_nut_y(x_drv, y_sp_top - 0.80 - 6.35, z_drv, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=-1)
    b7_solids.append(_tr(drv_cn, (0.0, -85.0, 0.0)))

    # --- Ch3 Adel Clamp + Standoff + Cable Stack (Right-Rear, cleanly exploded vertically!) ---
    adel_dx, adel_dz = +48.0, +24.0
    adel_sp_len = (y_cab - 1.10) - y_m1_bot  # ~23.1 mm (~7/8")

    # B10: #10-32 x 1-1/2" 100° flush screw (above spacer!)
    adel_hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_adel_bolt, y_m1_top, z_adel), FreeCAD.Vector(0, 1, 0))
    adel_sh = Part.makeCylinder(2.38, 35.8, FreeCAD.Vector(x_adel_bolt, y_m1_top + 2.25, z_adel), FreeCAD.Vector(0, 1, 0))
    out["Expl_B10_AdelFlushScrew"] = (_tr(adel_hd.fuse(adel_sh), (adel_dx, -38.0, adel_dz)), (0.30, 0.34, 0.40))

    # B9: #10 x 7/8" Al standoff spacer (used on Adel + upper front spring post!)
    adel_sp = Part.makeCylinder(4.76, adel_sp_len, FreeCAD.Vector(x_adel_bolt, y_m1_bot, z_adel), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, adel_sp_len + 2.0, FreeCAD.Vector(x_adel_bolt, y_m1_bot - 1.0, z_adel), FreeCAD.Vector(0, 1, 0))
    )
    b9_solids = [_tr(adel_sp, (adel_dx, +6.0, adel_dz))]

    # B8: 450°F Blue Fluorosilicone 1/4" Adel Clamp
    adel = slide_mod._make_adel_clamp_z_tang_negx(x_cab, y_cab, z_adel, cond_d=d_cond, mount_dx=-11.5)
    out["Expl_B8_AdelClamp"] = (_tr(adel, (adel_dx, +28.0, adel_dz)), (0.12, 0.46, 0.88))

    # Adel B6 washer, B7 castle nut, and B19 3/64" x 1/2" SS cotter pin!
    adel_w = Part.makeCylinder(5.55, 0.95, FreeCAD.Vector(x_adel_bolt, y_cab + 1.15, z_adel), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, 2.5, FreeCAD.Vector(x_adel_bolt, y_cab + 0.5, z_adel), FreeCAD.Vector(0, 1, 0))
    )
    b6_solids.append(_tr(adel_w, (adel_dx, +42.0, adel_dz)))
    adel_cn = slide_mod._make_castle_nut_y(x_adel_bolt, y_cab + 1.15, z_adel, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=+1)
    b7_solids.append(_tr(adel_cn, (adel_dx, +52.0, adel_dz)))

    # B19: 3/64" x 1/2" SS Split Cotter Pin poised cleanly right next to the Adel castle nut!
    cotter = _make_cotter_pin(
        origin=(x_adel_bolt + adel_dx + 14.0, y_cab + 56.5, z_adel + adel_dz),
        axis_dir=(-1.0, 0.0, 0.0),
        eye_normal=(0.0, 1.0, 0.0),
        length=14.0,
        wire_r=0.75,
    )
    out["Expl_B19_CotterPin"] = (cotter, (0.88, 0.52, 0.14))

    axis_segs.extend(_make_dashed_axis(
        FreeCAD.Vector(x_adel_bolt + adel_dx, y_m1_top - 40.0, z_adel + adel_dz),
        FreeCAD.Vector(x_adel_bolt + adel_dx, y_cab + 60.0, z_adel + adel_dz),
    ))

    # B12: 1/4" PTFE Push-Pull Bowden Cable (behind Adel clamp!)
    out["Expl_B12_BowdenCable"] = (_tr(rparts0["PTFE_Bowden_Cable_Ref"][0], (adel_dx + 2.0, +28.0, adel_dz + 38.0)), (0.14, 0.15, 0.18))

    # B11: Piper Cable Wire Swivel + AN320-3 Shear Castle Nut (exploded clearly right-rear of M5!)
    sw_sh_l = Part.makeCylinder(2.38, 10.5, FreeCAD.Vector(x_m5_in - 4.2, y_cab, z_m5_cab_r), FreeCAD.Vector(1, 0, 0))
    sw_bd_l = Part.makeCylinder(4.2, 5.6, FreeCAD.Vector(R_cab - 2.8, y_cab, z_m5_cab_r), FreeCAD.Vector(1, 0, 0))
    sw_cn_l = slide_mod._make_castle_nut_x(x_m5_in - 4.05, y_cab, z_m5_cab_r, flats=9.52, total_x=4.0, slot_depth=1.6, dir_turret=-1)
    sw_assy = _xform_m6(sw_sh_l.fuse(sw_bd_l), (off_m5[0] + 24.0, off_m5[1] - 4.0, off_m5[2] + 16.0))
    sw_nut = _xform_m6(sw_cn_l, (off_m5[0] - 12.0, off_m5[1] - 4.0, off_m5[2] + 8.0))
    out["Expl_B11_WireSwivel"] = (Part.makeCompound([sw_assy, sw_nut]), (0.36, 0.42, 0.48))

    # --- Ch3 Dual-Spring & Standoff Cluster (Bottom-Right, cleanly lifted so ZERO bottom clip!) ---
    spr_dx, spr_dy, spr_dz = +6.0, -8.0, -34.0
    spr_sp_top_len = (y_spr1 - 1.50) - y_m1_bot
    spr_sp_mid_len = (y_spr2 - 1.50) - (y_spr1 + 1.50)

    # B16: #10-32 x 2" 100° Flush Screw (top of front spring post!)
    spr_hd = Part.makeCone(4.70, 2.38, 2.30, FreeCAD.Vector(x_spr_fix, y_m1_top, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    spr_sh = Part.makeCylinder(2.38, 48.0, FreeCAD.Vector(x_spr_fix, y_m1_top + 2.25, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    out["Expl_B16_SpringFlushScrew"] = (_tr(spr_hd.fuse(spr_sh), (spr_dx, spr_dy - 36.0, spr_dz)), (0.28, 0.32, 0.38))

    # B9 (2nd unit): #10 x 7/8" Al Standoff Spacer (upper front spring post!)
    spr_sp_top = Part.makeCylinder(4.76, spr_sp_top_len, FreeCAD.Vector(x_spr_fix, y_m1_bot, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, spr_sp_top_len + 2.0, FreeCAD.Vector(x_spr_fix, y_m1_bot - 1.0, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    b9_solids.append(_tr(spr_sp_top, (spr_dx, spr_dy + 14.0, spr_dz)))
    out["Expl_B9_AlStandoff78"] = (Part.makeCompound(b9_solids), (0.76, 0.80, 0.85))

    # B14: #10 x 5/16" Al Mid Spacer (between dual front spring loops!)
    spr_sp_mid = Part.makeCylinder(4.76, spr_sp_mid_len, FreeCAD.Vector(x_spr_fix, y_spr1 + 1.50, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, spr_sp_mid_len + 2.0, FreeCAD.Vector(x_spr_fix, y_spr1 + 0.50, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    out["Expl_B14_AlMidSpacer516"] = (_tr(spr_sp_mid, (spr_dx, spr_dy + 26.0, spr_dz)), (0.62, 0.72, 0.82))

    # Bottom B6 washer & B7 castle nut on front spring post
    spr_w = Part.makeCylinder(5.55, 0.95, FreeCAD.Vector(x_spr_fix, y_spr2 + 1.50, z_spr_anchor), FreeCAD.Vector(0, 1, 0)).cut(
        Part.makeCylinder(2.50, 2.5, FreeCAD.Vector(x_spr_fix, y_spr2 + 1.0, z_spr_anchor), FreeCAD.Vector(0, 1, 0))
    )
    b6_solids.append(_tr(spr_w, (spr_dx, spr_dy + 34.0, spr_dz)))
    spr_cn = slide_mod._make_castle_nut_y(x_spr_fix, y_spr2 + 2.35, z_spr_anchor, flats=9.52, total_y=6.35, slot_depth=2.4, dir_turret=+1)
    b7_solids.append(_tr(spr_cn, (spr_dx, spr_dy + 42.0, spr_dz)))

    axis_segs.extend(_make_dashed_axis(
        FreeCAD.Vector(x_spr_fix + spr_dx, y_m1_top + spr_dy - 36.0, z_spr_anchor + spr_dz),
        FreeCAD.Vector(x_spr_fix + spr_dx, y_spr2 + spr_dy + 49.0, z_spr_anchor + spr_dz),
    ))

    # B13: 2x 302 SS Fail-Safe Extension Springs (clearly separated between front post and B17!)
    out["Expl_B13_DualSprings"] = (_tr(rparts0["FailSafe_Return_Springs_2x"][0], (+24.0, +24.0, -32.0)), (0.92, 0.76, 0.16))

    # Moving Spring Pins on M5: B17 (2x 1-1/4" hex bolts inboard), B15 (2x 1/4" Al spacers outboard), B6, B7, B18!
    b15_solids, b17_solids = [], []
    for y_sp in (y_spr1, y_spr2):
        mp_hd_l = slide_mod._make_hex_prism_axis(FreeCAD.Vector(x_m5_in - 3.3, y_sp, z_m5_spr_r), 0, flats=9.52, thick=3.3)
        mp_sh_l = Part.makeCylinder(2.38, 31.75, FreeCAD.Vector(x_m5_in, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0))
        b17_solids.append(_xform_m6(mp_hd_l.fuse(mp_sh_l), (off_m5[0] - 20.0, off_m5[1], off_m5[2] - 8.0)))

        mp_sp_l = Part.makeCylinder(4.76, 6.35, FreeCAD.Vector(x_m5_out + 0.05, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.50, 8.5, FreeCAD.Vector(x_m5_out - 0.5, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0))
        )
        b15_solids.append(_xform_m6(mp_sp_l, (off_m5[0] + 18.0, off_m5[1], off_m5[2] + 4.0)))

        mp_w_l = Part.makeCylinder(5.55, 0.95, FreeCAD.Vector(R_spr_mov + 1.5, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0)).cut(
            Part.makeCylinder(2.50, 2.5, FreeCAD.Vector(R_spr_mov + 1.0, y_sp, z_m5_spr_r), FreeCAD.Vector(1, 0, 0))
        )
        b6_solids.append(_xform_m6(mp_w_l, (off_m5[0] + 30.0, off_m5[1], off_m5[2] + 8.0)))

        mp_cn_l = slide_mod._make_castle_nut_x(R_spr_mov + 2.35, y_sp, z_m5_spr_r, flats=9.52, total_x=6.35, slot_depth=2.4, dir_turret=+1)
        b7_solids.append(_xform_m6(mp_cn_l, (off_m5[0] + 40.0, off_m5[1], off_m5[2] + 11.5)))

    # Vertical safety wire tying the 2 moving spring castle nuts
    p_sw_top = FreeCAD.Vector(x_piv + (R_spr_mov + 7.2) * ca - z_m5_spr_r * sa + off_m5[0] + 52.0,
                              y_spr1 + off_m5[1],
                              z_piv + (R_spr_mov + 7.2) * sa + z_m5_spr_r * ca + off_m5[2] + 15.5)
    p_sw_bot = FreeCAD.Vector(p_sw_top.x, y_spr2 + off_m5[1], p_sw_top.z)
    w_spr = slide_mod._make_safety_wire(p_sw_top, p_sw_bot, r=0.58)
    if w_spr is not None:
        b18_solids.append(w_spr)

    # Assemble all color-coded individual SKU compounds!
    out["Expl_B1_PTFEBearings"] = (Part.makeCompound(b1_solids), (0.98, 0.96, 0.88))      # Warm ivory PTFE
    out["Expl_B2_PTFEWashers"] = (Part.makeCompound(b2_solids), (0.95, 0.92, 0.80))       # Cream PTFE washers
    out["Expl_B3_SSSleeves"] = (Part.makeCompound(b3_solids), (0.78, 0.84, 0.90))         # Bright SS tubing
    out["Expl_B4_FlushScrews58"] = (Part.makeCompound(b4_solids), (0.30, 0.34, 0.40))     # Dark SS flush screws
    out["Expl_B6_SSFlatWashers"] = (Part.makeCompound(b6_solids), (0.70, 0.75, 0.82))     # Silver SS flat washers
    out["Expl_B7_CastleNuts"] = (Part.makeCompound(b7_solids), (0.24, 0.27, 0.32))        # Charcoal castle nuts
    out["Expl_B15_AlSpacers14"] = (Part.makeCompound(b15_solids), (0.68, 0.76, 0.84))     # Brushed Al 1/4" spacers
    out["Expl_B17_HexBolts125"] = (Part.makeCompound(b17_solids), (0.30, 0.35, 0.42))     # Dark SS hex bolts
    out["Expl_B18_SafetyWire"] = (Part.makeCompound(b18_solids), (0.88, 0.14, 0.14))      # Crimson safety wire
    if axis_segs:
        out["Expl_AxisGuides"] = (Part.makeCompound(axis_segs), (0.72, 0.76, 0.82))       # Subtle light-grey guides
    return out


def render_exploded_only():
    """Fast standalone render of the 1-to-1 Individual-Part Exploded View (fig_exploded.png)."""
    os.makedirs(SCRATCH_VIEWS, exist_ok=True)
    for dname in list(FreeCAD.listDocuments().keys()):
        FreeCAD.closeDocument(dname)
    doc = FreeCAD.newDocument("Sliding_Exploded_Doc")
    ss = cooler_mod.populate_params(doc)
    for r_i in range(1, 30):
        if ss.getContents(f"A{r_i}").strip().startswith("Baffle Shroud Depth") or ss.getAlias(f"B{r_i}") == "BaffleDepth":
            ss.set(f"B{r_i}", "48.76")
            break
    slide_mod.add_sliding_params(doc, ss, slide_stroke_mm=0.0)
    doc.recompute()
    p0 = _get_params(doc, ss, dz=0.0)

    expl_assy = doc.addObject("App::Part", "Exploded_1to1_Assembly")
    eparts = build_exploded_individual_parts(p0)
    for name, (shp, col) in eparts.items():
        cooler_mod._add_part_feature(doc, expl_assy, name, name, shp, col)
    doc.recompute()

    view = FreeCADGui.ActiveDocument.ActiveView
    FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View").SetUnsigned("BackgroundColor", 0xFFFFFFFF)
    FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("Simple", True)
    FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("Gradient", False)

    # Framing: generous margins so ZERO clipping at top/bottom/sides and crisp separation for all 25 balloons!
    _set_cam(view, pos=(430, -250, -195), target=(132, -8, 56), up=(0, -1, 0), height=325)
    FreeCADGui.updateGui()
    out_png = os.path.join(SCRATCH_VIEWS, "fig_exploded.png")
    view.saveImage(out_png, 2200, 1300, "White")
    print(f"Rendered 1-to-1 Individual-Part Exploded View ({os.path.getsize(out_png):,} bytes): {out_png}")
    return out_png


def render_all():
    os.makedirs(SCRATCH_VIEWS, exist_ok=True)
    os.makedirs(SCRATCH_FRAMES, exist_ok=True)

    # 1. Build clean assembly at mid-stroke (dz=7.5 mm) for PDF Mounted Views
    for dname in list(FreeCAD.listDocuments().keys()):
        FreeCAD.closeDocument(dname)
    doc = FreeCAD.newDocument("Sliding_Render_Doc")
    ss = cooler_mod.populate_params(doc)
    for r_i in range(1, 30):
        if ss.getContents(f"A{r_i}").strip().startswith("Baffle Shroud Depth") or ss.getAlias(f"B{r_i}") == "BaffleDepth":
            ss.set(f"B{r_i}", "48.76")
            break
    slide_mod.add_sliding_params(doc, ss, slide_stroke_mm=7.5)
    doc.recompute()
    p = _get_params(doc, ss, dz=7.5)

    cooler_assy = slide_mod.build_cooler_reference(doc, p)
    restr_assy = doc.addObject("App::Part", "Sliding_Plate_Restrictor_Assembly")
    rparts = slide_mod.build_sliding_restrictor_parts(p)
    robjs = {}
    for name, (shp, col, _) in rparts.items():
        if name.startswith("_"):
            continue
        robjs[name] = cooler_mod._add_part_feature(doc, restr_assy, name, name, shp, col)
    doc.recompute()

    # Make Firewall wall semi-transparent so cable exit & Ch3 Adel are super clear!
    top_deck_obj = doc.getObject("Baffle_TopDeck")
    if top_deck_obj and top_deck_obj.ViewObject:
        top_deck_obj.ViewObject.Transparency = 72

    view = FreeCADGui.ActiveDocument.ActiveView
    # White background for clean technical PDF prints
    FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View").SetUnsigned("BackgroundColor", 0xFFFFFFFF)
    FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("Simple", True)
    FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("Gradient", False)

    # A. 3/4 Mounted ISO View (looking from -Y above, +X Ch3 side, -Z front)
    _set_cam(view, pos=(330, -250, -145), target=(110, 20, 52), up=(0, -1, 0), height=235)
    FreeCADGui.updateGui()
    view.saveImage(os.path.join(SCRATCH_VIEWS, "fig_iso_mounted.png"), 1400, 1000, "White")

    # B. Ch3 Actuator Close-Up (Direct +Z Cable, Dual Parallel 302 SS Springs, M5 DropTab, Adel Clamp)
    _set_cam(view, pos=(365, -90, 22), target=(196, 8, 52), up=(0, -1, 0), height=126)
    FreeCADGui.updateGui()
    view.saveImage(os.path.join(SCRATCH_VIEWS, "fig_right_detail.png"), 1300, 950, "White")

    # C. Ch1 / Front-Mount Ears (3.000" spacing) & Rear Core-Support Detail
    _set_cam(view, pos=(-135, -130, -125), target=(75, 18, 45), up=(0, -1, 0), height=170)
    FreeCADGui.updateGui()
    view.saveImage(os.path.join(SCRATCH_VIEWS, "fig_left_detail.png"), 1300, 950, "White")

    # D. Top-Down View Looking Directly Into Restrictor & Cooling Fins (+Y)
    if top_deck_obj and top_deck_obj.ViewObject:
        top_deck_obj.ViewObject.Visibility = False
    _set_cam(view, pos=(114, -340, 52), target=(114, 15, 52), up=(0, 0, 1), height=205)
    FreeCADGui.updateGui()
    view.saveImage(os.path.join(SCRATCH_VIEWS, "fig_top_view.png"), 1400, 1000, "White")

    # 2. Exploded Assembly View — delegate to 1-to-1 individual-part builder (M1-M6 & B1-B19!)
    for o in cooler_assy.Group:
        if o.ViewObject:
            o.ViewObject.Visibility = False
    for obj in robjs.values():
        if obj.ViewObject:
            obj.ViewObject.Visibility = False
    p0 = _get_params(doc, ss, dz=0.0)
    expl_assy = doc.addObject("App::Part", "Exploded_1to1_Temp")
    eparts = build_exploded_individual_parts(p0)
    for ename, (eshp, ecol) in eparts.items():
        cooler_mod._add_part_feature(doc, expl_assy, ename, ename, eshp, ecol)
    doc.recompute()
    _set_cam(view, pos=(430, -250, -195), target=(132, -8, 56), up=(0, -1, 0), height=325)
    FreeCADGui.updateGui()
    view.saveImage(os.path.join(SCRATCH_VIEWS, "fig_exploded.png"), 2200, 1300, "White")
    for eo in list(expl_assy.Group):
        doc.removeObject(eo.Name)
    doc.removeObject(expl_assy.Name)
    for obj in robjs.values():
        if obj.ViewObject:
            obj.ViewObject.Visibility = True

    # 3. Render 44-Frame Dual-View Animation (OPEN -> CLOSED -> HOLD -> OPEN -> HOLD)
    for o in cooler_assy.Group:
        if o.ViewObject:
            o.ViewObject.Visibility = True
    if top_deck_obj and top_deck_obj.ViewObject:
        top_deck_obj.ViewObject.Transparency = 76

    # Smooth cosine easing schedule: 4 hold open, 16 open->closed, 6 hold closed, 16 closed->open, 2 hold open = 44 frames
    fracs = (
        [0.0] * 4
        + [0.5 * (1.0 - math.cos(math.pi * k / 16.0)) for k in range(1, 17)]
        + [1.0] * 6
        + [0.5 * (1.0 + math.cos(math.pi * k / 16.0)) for k in range(1, 17)]
        + [0.0] * 2
    )

    f_title = _load_font(18)
    f_sub = _load_font(13)
    f_badge = _load_font(15)

    for fi, frac in enumerate(fracs):
        dz_cur = frac * p["MaxStrokeMm"]
        p_cur = dict(p)
        p_cur["SlideStrokeMm"] = dz_cur
        rp_cur = slide_mod.build_sliding_restrictor_parts(p_cur)
        for name, obj in robjs.items():
            obj.Shape = rp_cur[name][0]
        doc.recompute()

        # Left Panel: 3/4 Mounted ISO
        if top_deck_obj and top_deck_obj.ViewObject:
            top_deck_obj.ViewObject.Visibility = True
        _set_cam(view, pos=(325, -245, -145), target=(110, 20, 52), up=(0, -1, 0), height=240)
        FreeCADGui.updateGui()
        p_left = os.path.join(SCRATCH_FRAMES, f"L_{fi:03d}.png")
        view.saveImage(p_left, 720, 560, "White")

        # Right Panel: Top-Down Into Sliding Plates
        if top_deck_obj and top_deck_obj.ViewObject:
            top_deck_obj.ViewObject.Visibility = False
        _set_cam(view, pos=(114, -340, 52), target=(114, 15, 52), up=(0, 0, 1), height=208)
        FreeCADGui.updateGui()
        p_right = os.path.join(SCRATCH_FRAMES, f"R_{fi:03d}.png")
        view.saveImage(p_right, 720, 560, "White")

        # Compose 1440 x 640 Dual-View Frame w/ Engineering Header & Live Stroke HUD
        im_l = Image.open(p_left).convert("RGB")
        im_r = Image.open(p_right).convert("RGB")
        canvas = Image.new("RGB", (1440, 640), (248, 250, 252))
        draw = ImageDraw.Draw(canvas)
        # Top navy banner
        draw.rectangle([0, 0, 1440, 52], fill=(20, 34, 52))
        draw.text((18, 15), "1977 PIPER TURBO ARROW III (TSIO-360) — +X SLIDING RESTRICTOR (REV S5: FLAT 1/8\" 6061 TAB-SLOT)", fill=(255, 255, 255), font=f_title)
        tot_open = 41.8 - (41.8 - 11.8) * frac
        state_lbl = "FULL OPEN (41.8%)" if frac < 0.03 else ("MIN FLOW (11.8% >=10%!)" if frac > 0.97 else "MODULATING AIRFLOW")
        st_col = (22, 163, 74) if frac < 0.03 else ((220, 38, 38) if frac > 0.97 else (217, 119, 6))
        draw.rectangle([1110, 8, 1428, 44], fill=st_col)
        draw.text((1124, 17), state_lbl, fill=(255, 255, 255), font=f_badge)

        canvas.paste(im_l, (0, 52))
        canvas.paste(im_r, (720, 52))
        draw.line([(720, 52), (720, 612)], fill=(203, 213, 225), width=2)

        # Panel captions (widened so zero text clipping!)
        draw.rectangle([10, 60, 545, 86], fill=(20, 34, 52))
        draw.text((18, 65), "3/4 MOUNTED ISO — ZERO-RIVET TAB-SLOT TIG + 2X SPRINGS", fill=(255, 255, 255), font=f_sub)
        draw.rectangle([730, 60, 1255, 86], fill=(20, 34, 52))
        draw.text((738, 65), "TOP-DOWN VIEW — 4 SLOTS + SKEL CH3 (11.8% MIN FLOOR!)", fill=(255, 255, 255), font=f_sub)

        # Bottom live telemetry bar
        draw.rectangle([0, 610, 1440, 640], fill=(30, 41, 59))
        hud = (f"+X STROKE: {dz_cur:5.1f} mm [{dz_cur/25.4:4.2f}\"] / 16.0 mm [0.63\"]   |   "
               f"TOTAL COOLER OPEN: {tot_open:4.1f}%  (11.8%–41.8%)   |   "
               f"ALL 1/8\" 6061 (0 RIVETS!)   |   2X SPRINGS")
        draw.text((18, 617), hud, fill=(226, 232, 240), font=f_sub)
        canvas.save(os.path.join(SCRATCH_FRAMES, f"frame_{fi:03d}.png"))

    # Encode MP4 & optimized GIF via ffmpeg
    mp4_out = os.path.join(THIS_DIR, "sliding_plate_restrictor_animation.mp4")
    gif_out = os.path.join(THIS_DIR, "sliding_plate_restrictor_animation.gif")
    pat = os.path.join(SCRATCH_FRAMES, "frame_%03d.png")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "14", "-i", pat,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4_out
    ], check=True)
    pal = os.path.join(SCRATCH_FRAMES, "palette.png")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "12", "-i", pat,
        "-vf", "scale=960:-1:flags=lanczos,palettegen", pal
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "12", "-i", pat, "-i", pal,
        "-lavfi", "scale=960:-1:flags=lanczos[x];[x][1:v]paletteuse", gif_out
    ], check=True)

    print(f"Rendered 5 PDF views to: {SCRATCH_VIEWS}")
    print(f"Encoded MP4 ({os.path.getsize(mp4_out):,} bytes): {mp4_out}")
    print(f"Encoded GIF ({os.path.getsize(gif_out):,} bytes): {gif_out}")


if __name__ == "__main__":
    render_all()
