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

    # 2. Exploded Assembly View (Hide cooler, separate all M1-M6 & B1-B8 cleanly along Y/X/Z!)
    for o in cooler_assy.Group:
        if o.ViewObject:
            o.ViewObject.Visibility = False
    p0 = _get_params(doc, ss, dz=0.0)
    rparts0 = slide_mod.build_sliding_restrictor_parts(p0)
    explode_offsets = {
        "Guide_Pivot_Drive_Hardware_6x":  (0, -78, 0),
        "Safety_Wire_MS20995C32_Ref":     (0, -86, 0),
        "PTFE_Slide_Bushings_Rollers_6x": (0, -52, 0),
        "Sliding_Gate_Plate":             (0, -28, 0),
        "Fixed_Base_Plate":               (0, 0, 0),
        "Bellcrank_90deg":                (22, +16, 0),
        "Ch3_Cable_Pull_DropTab":         (36, +28, 0),
        "Underside_TIG_Stitch_Welds_Ref": (0, +16, 0),
        "Front_Mount_Plate":              (0, +34, -24),
        "Rear_CoreSupport_Plate":         (0, +38, +26),
        "FailSafe_Return_Springs_2x":     (50, +24, -22),
        "Spring_AN3_CastleNuts_3x":       (50, +42, -26),
        "COTS_Adel_Clamp_MS21919WCJ4":    (48, +24, +24),
        "Adel_Swivel_AN3_Hardware":       (48, +14, +10),
        "PTFE_Bowden_Cable_Ref":          (48, +24, +46),
    }
    for name, obj in robjs.items():
        if name == "Underside_TIG_Stitch_Welds_Ref":
            if obj.ViewObject:
                obj.ViewObject.Visibility = False
            continue
        s_ex = rparts0[name][0].copy()
        dx, dy, dz_e = explode_offsets.get(name, (0, 0, 0))
        s_ex.translate(FreeCAD.Vector(dx, dy, dz_e))
        obj.Shape = s_ex
    doc.recompute()
    _set_cam(view, pos=(390, -255, -180), target=(116, 4, 52), up=(0, -1, 0), height=300)
    FreeCADGui.updateGui()
    view.saveImage(os.path.join(SCRATCH_VIEWS, "fig_exploded.png"), 1800, 1100, "White")
    if "Underside_TIG_Stitch_Welds_Ref" in robjs and robjs["Underside_TIG_Stitch_Welds_Ref"].ViewObject:
        robjs["Underside_TIG_Stitch_Welds_Ref"].ViewObject.Visibility = True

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
