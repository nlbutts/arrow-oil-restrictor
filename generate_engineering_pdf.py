"""
Generate an 8-Page Production Engineering Drawing, Rev V8 2-Chamber Drop-In
Riveted Corner-Angle Frame (Ch1 + Ch2 Only; Ch3 Actuator & +Z Firewall Cable),
Verified McMaster/Aircraft Spruce BOM (with MAC's Hardware Fargo, ND
Cross-Reference) & Dimensioned Shop Drawings (M1-M10) PDF Package for the
1977 Piper Turbo Arrow III (PA-28R-201T, Continental TSIO-360) Oil Cooler
Airflow Restrictor.

Callout Cross-Reference System:
  - M1..M10 (Navy)       -> Sheet 3 Summary & Sheets 5-8 Shop Drawings (Stock S1-S4)
  - B1..B10 (Amber/Gold) -> Sheet 4 Purchased Hardware BOM (1-to-1 exact order)
  - B11     (Crimson)    -> Sheet 4 MS20995C32 Safety Wire & MS24665-132 Cotters

Output:
  /home/nlbutts/projects/Arrow/oil-cooler/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf
"""

import math
import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, Polygon, Arc
from PIL import Image

VIEWS_DIR = "/home/nlbutts/.gemini/antigravity/brain/2b7347f9-d630-45b5-8a95-983f59688ee9/scratch/pdf_views_v8"
OUT_PDF = "/home/nlbutts/projects/Arrow/oil-cooler/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf"

NAVY = "#142234"
SLATE = "#2E4057"
LIGHT_BG = "#F4F7FA"
BORDER = "#CBD5E1"
TEXT = "#1E293B"
MUTED = "#475569"
GOLD = "#B7791F"
AMBER_DARK = "#92400E"
AMBER_EDGE = "#F59E0B"
RED = "#C53030"

OBJ_COL = "#0F172A"
PART_FILL = "#E8EFF7"
DIM_COL = "#1E3A5F"
CL_COL = "#B91C1C"


def txt(ax, x, y, s, **kw):
    """Wrapper around ax.text with parse_math=False so '$' never triggers LaTeX italics."""
    kw.setdefault("parse_math", False)
    return ax.text(x, y, s, **kw)


def draw_wrapped_blocks(ax, x, y_top, max_chars, blocks, hdr_size=6.2, body_size=5.75,
                        hdr_step=0.125, line_step=0.112, block_gap=0.06, hdr_color=NAVY, indent=0.06):
    cy = y_top
    for hdr, body in blocks:
        txt(ax, x, cy, hdr, color=hdr_color, fontsize=hdr_size, fontweight="bold", va="top")
        cy -= hdr_step
        for ln in textwrap.wrap(body, width=max_chars):
            txt(ax, x + indent, cy, ln, color=TEXT, fontsize=body_size, va="top")
            cy -= line_step
        cy -= block_gap
    return cy


def draw_page_frame(fig, sheet_num, total_sheets, sheet_title):
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 8.5)
    ax.axis("off")

    ax.add_patch(Rectangle((0.25, 0.25), 10.50, 8.00, fill=False, edgecolor=NAVY, linewidth=1.6))
    ax.add_patch(Rectangle((0.30, 0.30), 10.40, 7.90, fill=False, edgecolor=SLATE, linewidth=0.5))

    ax.add_patch(Rectangle((0.30, 7.72), 10.40, 0.48, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.45, 7.96, "1977 PIPER TURBO ARROW III (PA-28R-201T / TSIO-360)  —  OIL COOLER RESTRICTOR (REV V8 2-CH DROP-IN)",
        color="white", fontsize=8.85, fontweight="bold", va="center")
    txt(ax, 10.55, 7.96, f"SHEET {sheet_num} OF {total_sheets}",
        color="#93C5FD", fontsize=9.2, fontweight="bold", va="center", ha="right")
    txt(ax, 0.45, 7.56, sheet_title, color=NAVY, fontsize=8.75, fontweight="bold", va="center")
    ax.plot([0.30, 10.70], [7.43, 7.43], color=BORDER, linewidth=0.8)

    ax.plot([0.30, 10.70], [0.58, 0.58], color=NAVY, linewidth=0.9)
    txt(ax, 0.42, 0.44, "REV V8 VERIFIED: 0 Clashes (0°–90°)  |  Ch1+Ch2 Drop-In (1.00\" Tall)  |  Ch3 Actuator & +Z Firewall Cable  |  M1–M10 / B1–B11",
        color=MUTED, fontsize=6.1, va="center")
    txt(ax, 10.58, 0.44, "UNITS: mm [in]  |  FAA Approval Req'd for Certified Flight",
        color=RED, fontsize=6.35, fontweight="bold", va="center", ha="right")
    return ax


def draw_styled_table(ax, x, y_top, col_widths, headers, rows, row_h=0.22, header_h=0.24,
                      font_size=6.0, col_aligns=None, badge_col=None):
    total_w = sum(col_widths)
    if col_aligns is None:
        col_aligns = ["left"] * len(headers)

    ax.add_patch(Rectangle((x, y_top - header_h), total_w, header_h, facecolor=NAVY, edgecolor=NAVY, linewidth=0.6))
    cx = x
    for hdr, w, al in zip(headers, col_widths, col_aligns):
        tx = cx + 0.05 if al == "left" else (cx + w / 2.0 if al == "center" else cx + w - 0.05)
        txt(ax, tx, y_top - header_h / 2.0, hdr, color="white", fontsize=font_size + 0.25, fontweight="bold", va="center", ha=al)
        cx += w

    cy = y_top - header_h
    for r_idx, rdata in enumerate(rows):
        bg = "#FFFFFF" if r_idx % 2 == 0 else LIGHT_BG
        ax.add_patch(Rectangle((x, cy - row_h), total_w, row_h, facecolor=bg, edgecolor=BORDER, linewidth=0.4))
        cx = x
        for c_idx, (val, w, al) in enumerate(zip(rdata, col_widths, col_aligns)):
            sval = str(val)
            tx = cx + 0.05 if al == "left" else (cx + w / 2.0 if al == "center" else cx + w - 0.05)
            if badge_col is not None and c_idx == badge_col:
                if sval.startswith("M") or sval.startswith("S"):
                    bfc = NAVY
                elif sval == "B11":
                    bfc = RED
                else:
                    bfc = AMBER_DARK
                txt(ax, tx, cy - row_h / 2.0, sval, color="white", fontsize=font_size - 0.15, fontweight="bold",
                    va="center", ha="center",
                    bbox=dict(boxstyle="round,pad=0.17", facecolor=bfc, edgecolor="none"))
            else:
                fw = "bold" if (al == "center" and len(sval) <= 5) else "normal"
                txt(ax, tx, cy - row_h / 2.0, sval, color=TEXT, fontsize=font_size, fontweight=fw,
                    va="center", ha=al, linespacing=1.13)
            cx += w
        cy -= row_h

    cx = x
    for w in col_widths[:-1]:
        cx += w
        ax.plot([cx, cx], [cy, y_top - header_h], color=BORDER, linewidth=0.4)
    ax.add_patch(Rectangle((x, cy), total_w, y_top - cy, fill=False, edgecolor=NAVY, linewidth=0.8))
    return cy


def build_page_1_exploded(pdf):
    """Page 1: Rev V8 21-Balloon Exploded View (M1-M10 Navy -> Sh 3/5-8; B1-B11 Gold/Red -> Sh 4)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 1, 8,
        "REV V8 EXPLODED ASSEMBLY — 2-CHAMBER DROP-IN RIVETED FRAME: M1–M10 (SH 3 & 5–8) & B1–B11 (BOM, SH 4)"
    )

    img = Image.open(os.path.join(VIEWS_DIR, "fig_exploded.png"))
    w_im, h_im = img.size  # 2200 x 1380
    ax_img = fig.add_axes([0.04, 0.312, 0.92, 0.548])
    ax_img.imshow(img)
    # Crop tightly around the exploded assembly (x=14%..88%, y_from_bottom=6%..95%)
    ax_img.set_xlim(w_im * 0.14, w_im * 0.88)
    ax_img.set_ylim(h_im * 0.94, h_im * 0.04)
    ax_img.axis("off")

    def gp(gx, gy_bot):
        """Convert 0..100 grid coords (gy_bot from bottom) to image pixel coords."""
        return (w_im * gx / 100.0, h_im * (100.0 - gy_bot) / 100.0)

    balloons = [
        # --- Machined Parts (M1-M10 -> Sheet 3 & Sheets 5-8) ---
        ("M1",  gp(38, 51), gp(25, 62)),   # Shutter_RearRail (TopRail)
        ("M2",  gp(52, 26), gp(55, 11)),   # Shutter_FrontRail (BottomRail w/ 2 ears)
        ("M3",  gp(31, 23), gp(20, 20)),   # Shutter_LeftSidePlate (Ch1 Innermost)
        ("M4",  gp(55, 52), gp(46, 73)),   # Shutter_RightSidePlate (Ch3 Actuator Plate)
        ("M5",  gp(64, 57), gp(79, 53)),   # Crank_Arm_Lower_Bellcrank (w/ Spring Ear)
        ("M6",  gp(60, 64), gp(50, 84)),   # Crank_Arm_Upper
        ("M7",  gp(67, 66), gp(82, 67)),   # Linkage_TieBar
        ("M8",  gp(40, 41), gp(25, 48)),   # Split Drop-In Louver Blades (Ch1 & Ch2, 4x)
        ("M9",  gp(53, 45), gp(63, 33)),   # Pivot_Shaft (2x Identical 8.61" 303 SS)
        ("M10", gp(50, 56), gp(35, 70)),   # Corner_Angle_Bracket (4x 3/4"x3/4"x1/8"x1.00")
        # --- Purchased BOM Items (B1-B11 -> Sheet 4 in exact ascending order!) ---
        ("B1",  gp(57, 42), gp(69, 40)),   # 16x MS20426AD4-9 / AN426AD4-9 Flush Rivets
        ("B2",  gp(33, 28), gp(20, 35)),   # SAE 841 Flanged Bushings + 1/2" Crank Spacers
        ("B3",  gp(42, 26), gp(34, 11)),   # 8x #8-32x1/2" Wire-Locking SHCS + MS21042-08
        ("B4",  gp(62, 55), gp(74, 46)),   # 1-Pc 303 SS Clamp Collars (6435K32) + Washers
        ("B5",  gp(70, 69), gp(83, 76)),   # Tie-Bar AN3-13 + 5/8" Spacers + Castle Nuts
        ("B6",  gp(69, 64), gp(83, 60)),   # Wire Swivel (05-15090) + AN320-3 Castle Nut
        ("B7",  gp(61, 76), gp(52, 92)),   # MS21919WCJ4 Adel Clamp + Standoff + AN3-23
        ("B8",  gp(62, 85), gp(74, 91)),   # 1/4" PTFE Push-Pull Cable (+Z Ch3 Firewall)
        ("B9",  gp(65, 65), gp(74, 57)),   # 302 SS Spring (7749N198) + Spacers + AN3/Nuts
        ("B10", gp(57, 64), gp(41, 80)),   # 0°/90° Hard-Stop Pins (3/4" Al + AN3-14 + Castle)
        ("B11", gp(72, 71), gp(83, 84)),   # MS20995C32 (.032") SS Safety Wire
    ]

    for code, (tx, ty), (bx, by) in balloons:
        if code.startswith("M"):
            fc, ec = NAVY, "#60A5FA"
        elif code == "B11":
            fc, ec = RED, "#FCA5A5"
        else:
            fc, ec = AMBER_DARK, AMBER_EDGE
        ax_img.annotate(
            code,
            xy=(tx, ty),
            xytext=(bx, by),
            ha="center",
            va="center",
            fontsize=6.7,
            fontweight="bold",
            color="white",
            bbox=dict(boxstyle="circle,pad=0.19", facecolor=fc, edgecolor=ec, linewidth=1.0),
            arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", color=SLATE, lw=0.80, shrinkA=7, shrinkB=2),
        )

    # Box 1: M1-M10 Machined Parts (Sheet 3 & Sheets 5-8)
    ax.add_patch(Rectangle((0.38, 0.66), 2.94, 2.00, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.38, 2.45), 2.94, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.45, 2.555, "MACHINED PARTS (M1–M10  ->  SH 3 & 5–8)", color="white", fontsize=6.0, fontweight="bold", va="center")

    mach_key = [
        ("M1",  "Shutter_RearRail (6.66\"x1.00\", S1)"),
        ("M2",  "Shutter_FrontRail (2x Ch1/Ch2 ears, S1)"),
        ("M3",  "Shutter_LeftSidePlate (Ch1 flat, S1)"),
        ("M4",  "Shutter_RightSidePlate (Ch3 ears, S1)"),
        ("M5",  "Crank_Arm_Bellcrank (D-bore+spr, S1)"),
        ("M6",  "Crank_Arm_Upper (1/4\" D-bore, S1)"),
        ("M7",  "Linkage_TieBar (1/8\" Al, 62% swiv, S1)"),
        ("M8",  "Split Drop-In Vanes (2x Ch1+2x Ch2, S2)"),
        ("M9",  "Pivot_Shaft (2x 1/4\"x8.61\" 303 SS, S3)"),
        ("M10", "Corner_Angle_Bracket (4x 1.00\" L, S4)"),
    ]
    for i, (code, desc) in enumerate(mach_key):
        ly = 2.34 - i * 0.174
        txt(ax, 0.56, ly, code, color="white", fontsize=4.95, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.13", facecolor=NAVY, edgecolor="none"))
        txt(ax, 0.76, ly, desc, color=TEXT, fontsize=5.12, va="center")

    # Box 2: B1-B11 Purchased BOM (Sheet 4)
    ax.add_patch(Rectangle((3.40, 0.66), 4.46, 2.00, facecolor=LIGHT_BG, edgecolor=AMBER_DARK, linewidth=0.85))
    ax.add_patch(Rectangle((3.40, 2.45), 4.46, 0.21, facecolor=AMBER_DARK, edgecolor="none"))
    txt(ax, 3.48, 2.555, "PURCHASED HARDWARE BOM (B1–B11  ->  SHEET 4 IN EXACT ORDER)", color="white", fontsize=6.0, fontweight="bold", va="center")

    bom_key = [
        ("B1",  "16x AN426AD4-9 (1/8\"x9/16\" Flush Rivets)"),
        ("B2",  "SAE 841 Bushings (6338K411) + 1/2\" Spcr (6391K132)"),
        ("B3",  "#8-32x1/2\" Wire-Lock SHCS + MS21042-08 (8x)"),
        ("B4",  "1-Pc 303 SS Clamp Collars (6435K32) + Washers"),
        ("B5",  "Tie-Bar AN3-13 + 5/8\" Spcrs + Castle Nuts (2x)"),
        ("B6",  "Wire Swivel (05-15090) + AN320-3 Castle Nut"),
        ("B7",  "MS21919WCJ4 Adel + 1-9/16\" Stdf + AN3-23/Nut"),
        ("B8",  "1/4\" PTFE Push-Pull Cable (Thru Ch3 Firewall)"),
        ("B9",  "302 SS Spring (7749N198) + Spcrs + AN3/Nuts"),
        ("B10", "0°/90° Hard Stops (3/4\" Al + AN3-14 + Castle)"),
        ("B11", "MS20995C32 (.032\") SS Safety Wire + Cotters"),
    ]
    for idx, (code, desc) in enumerate(bom_key):
        c, r = idx // 6, idx % 6
        lx = 3.46 + c * 2.21
        ly = 2.30 - r * 0.285
        fc = RED if code == "B11" else AMBER_DARK
        txt(ax, lx + 0.14, ly, code, color="white", fontsize=5.0, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.13", facecolor=fc, edgecolor="none"))
        txt(ax, lx + 0.32, ly, desc, color=TEXT, fontsize=5.05, va="center")

    # Box 3: Formal Langmuir MR-1 CNC General Tolerance Block
    tx0, tw = 7.94, 2.68
    ax.add_patch(Rectangle((tx0, 0.66), tw, 2.00, facecolor="#F8FAFC", edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((tx0, 2.45), tw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, tx0 + 0.08, 2.555, "LANGMUIR MR-1 & RIVET TOLERANCES", color="white", fontsize=6.05, fontweight="bold", va="center")

    tol_lines = [
        ("2-Place Dec (.XX):",   "±0.005\"  [±0.13 mm]"),
        ("3-Place Dec (.XXX):",  "±0.003\"  [±0.08 mm]"),
        ("Reamed Bushing Bore:", "Ø0.3750\" +0.0005/-0.0000\" (H7)"),
        ("Rivet Holes (16x):",   "#30 Drill (Ø0.1285\"), 100° Csk"),
        ("Rivet Edge / Pitch:",  ">= 2.02D Edge / 4.0D Pitch"),
        ("D-Bore Relief (M5/6):","Ø0.134\" (R1.70 mm, 1/8\" mill)"),
        ("Surface Finish:",      "Alodine 1200S Chromate (6061)"),
        ("Safetying Spec:",      "AC 43.13-1B  MS20995C32 (.032\")"),
    ]
    ty = 2.32
    for lbl, val in tol_lines:
        txt(ax, tx0 + 0.07, ty, lbl, color=NAVY, fontsize=5.3, fontweight="bold", va="center")
        txt(ax, tx0 + 1.21, ty, val, color=TEXT, fontsize=5.3, va="center")
        ty -= 0.212

    pdf.savefig(fig)
    plt.close(fig)


def build_page_2_details(pdf):
    """Page 2: Rev V8 Mounted Views + 2-Chamber Drop-In & Ch3 Actuator Summary."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 2, 8,
        "REV V8 ENGINE-BAY INSTALLATION — Ch1+Ch2 DROP-IN SHUTTER, Ch3 ACTUATOR, +Z FIREWALL CABLE & 0-CLASH AUDIT"
    )

    panels = [
        ("fig_iso_mounted.png",  [0.038, 0.565, 0.308, 0.285], "A. 3/4 MOUNTED VIEW (Ch1+Ch2 SHUTTER & Ch3 ACTUATOR)"),
        ("fig_right_detail.png", [0.360, 0.565, 0.302, 0.285], "B. CH3 ACTUATOR CLOSE-UP (CRANKS, SPRING, STOPS, ADEL)"),
        ("fig_left_detail.png",  [0.676, 0.565, 0.286, 0.285], "C. CH1 INNERMOST SIDE & 2X FRONT BAFFLE MOUNT EARS"),
    ]
    for fname, rect, title in panels:
        im = Image.open(os.path.join(VIEWS_DIR, fname))
        pax = fig.add_axes(rect)
        pax.imshow(im)
        pax.axis("off")
        bx, by, bw, bh = rect[0] * 11.0, rect[1] * 8.5, rect[2] * 11.0, rect[3] * 8.5
        ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, edgecolor=BORDER, linewidth=0.8))
        ax.add_patch(Rectangle((bx, by + bh), bw, 0.21, facecolor=SLATE, edgecolor="none"))
        txt(ax, bx + 0.06, by + bh + 0.105, title, color="white", fontsize=5.65, fontweight="bold", va="center")

    im_top = Image.open(os.path.join(VIEWS_DIR, "fig_top_view.png"))
    tax = fig.add_axes([0.038, 0.088, 0.405, 0.425])
    tax.imshow(im_top)
    tax.axis("off")
    ax.add_patch(Rectangle((0.418, 0.72), 4.46, 3.64, fill=False, edgecolor=BORDER, linewidth=0.8))
    ax.add_patch(Rectangle((0.418, 4.36), 4.46, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 0.48, 4.47, "D. TOP VIEW — Ch1+Ch2 COVERED, Ch3 UNCOVERED & CABLE THRU EXISTING HOLE",
        color="white", fontsize=5.75, fontweight="bold", va="center")

    qx, qy, qw, qh = 5.02, 0.72, 5.58, 3.86
    ax.add_patch(Rectangle((qx, qy), qw, qh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((qx, qy + qh - 0.22), qw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, qx + 0.10, qy + qh - 0.11, "REV V8 ENGINEERING SUMMARY — ENGINE-BAY FIT, DROP-IN GEOMETRY & 0-CLASH AUDIT",
        color="white", fontsize=6.4, fontweight="bold", va="center")

    qa_blocks = [
        ("1. 2-Chamber Coverage (Ch1 + Ch2 Only) — Clears Orange Spark Plug Leads in Ch3:",
         "Shutter frame (169.1 mm clear span) covers ONLY the Innermost (Ch1) and Middle (Ch2) chambers, leaving Outermost Ch3 uncovered so the orange Slick/Champion ignition leads have full breathing room. All crank arms, tie-bar, return spring, stops, and Adel clamp sit compactly over Ch3."),
        ("2. Off-Center Drop-In Louvers & Ultra-Slim 1.00\" (25.4 mm) Riveted Frame:",
         "Using caliper-measured baffle depths (48.76 mm Div1, 58.23 mm Div2), the frame is only 25.4 mm (1.00\") tall—sitting 0.63 mm above the 58.23 mm Div2 rim! Split Ch1/Ch2 blades (M8a/M8b) pivot off-center (15.5 / 22.6 mm) so at 0° OPEN they stay flush with the frame top and drop cleanly into the cavity with 46.07 mm (1.81\") clearance above the oil cooler fins!"),
        ("3. Direct +Z Firewall Cable Routing Through Existing Ch3 Hole:",
         "Adel clamp (B7a) aims the 1/4\" PTFE conduit (B8) straight in +Z through the existing round hole in the Ch3 firewall wall. Pulling the cockpit knob +25.46 mm (+1.00\") smoothly closes louvers 0° -> 90° against the 90° hard stop."),
        ("4. 2-Bolt Front Cylinder-Side Mounting (Ch1 & Ch2 Accessible Baffle Screws):",
         "M2 FrontRail carries 2x stepped 3/32\" mounting ears with 5.16x9.0 mm slots dropping down to the 2 accessible front baffle bolts in Ch1 (X=11.4 mm) & Ch2 (X=140.5 mm)."),
        ("5. Exhaustive All-Pairs 3D Boolean Audit Passed (CLASHES = 0 Across All 9 Angles):",
         "Verified all 23 restrictor/rivet/hardware solids & 7 cooler/baffle solids at 0/15/30/45/60/75/78/82/90°: min vane-vane 1.90 mm, vane-frame 2.39 mm, spring-crank 5.15 mm, link-collar 3.74 mm, link-rivet 4.76 mm, fin clearance 46.07 mm (1.81\")."),
        ("6. 100% Solid Rivets (B1) + Positive Castle-Nut & Wire-Lock Safetying (B11):",
         "16x AN426AD4-9 flush rivets join M1–M4 via 4x 1.00\" 6061 corner angles (M10). All AN3 joints use castle nuts (AN310-3 / McMaster 91853A510) + MS20995C32 wire; 8x vane screws (B3) are factory wire-locking SS SHCS (90152A218) + MS21042-08."),
    ]

    draw_wrapped_blocks(
        ax, qx + 0.10, qy + qh - 0.27, max_chars=101, blocks=qa_blocks,
        hdr_size=5.92, body_size=5.38, hdr_step=0.115, line_step=0.099, block_gap=0.042, indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_3_mr1_cnc(pdf):
    """Page 3: Custom Machined Parts M1-M10 (Exact Rev V8 Dimensions) + Raw Stock S1-S4."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 3, 8,
        "CUSTOM MACHINED PARTS (M1–M10) — REV V8 MR-1 CNC SUMMARY (DETAILED DRAWINGS ON SHEETS 5–8)"
    )

    txt(ax, 0.40, 7.26, "1. ALL CUSTOM MACHINED PARTS (M1–M10 MATCHES SHEET 1 NAVY BALLOONS; STOCK S1–S4 ON SHEET 4 BOM)",
        color=NAVY, fontsize=7.65, fontweight="bold", va="center")

    headers = ["ID", "Part Name", "Qty", "Stock", "Finished Size (mm / in)", "Material & Finish", "MR-1 CNC Setup, Tools & Key Tolerances"]
    widths = [0.42, 1.62, 0.30, 0.42, 1.70, 1.44, 4.30]
    aligns = ["center", "left", "center", "center", "left", "left", "left"]

    cnc_rows = [
        ["M1",  "Shutter_RearRail",          "1", "S1", "169.1 x 25.4 x 6.35 mm\n(6.66\" x 1.00\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op (1/4\" mill ONLY — ZERO tenons/dogbones!): simple rectangle +\n4x #30 (Ø3.26 mm) rivet holes, 100° csk Ø5.75 x 1.07 mm on inner face."],
        ["M2",  "Shutter_FrontRail",         "1", "S1", "169.1 x 63.5 x 6.35 mm\n(6.66\" x 2.50\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op (1/4\" mill ONLY!): step-pocket 2x 16.0 mm front ears to 3/32\",\n2x 5.16x9.0 mm Ch1/Ch2 baffle slots, 4x #30 100° csk rivet holes."],
        ["M3",  "Shutter_LeftSidePlate",     "1", "S1", "98.0 x 25.4 x 6.35 mm\n(3.86\" x 1.00\" x 0.250\")",  "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op (Ch1 innermost wall): simple rectangle, 2x 3/8\" H7 reamed\nbushing bores (B2a @ Z=32 & 72), 4x #30 100° csk rivet holes."],
        ["M4",  "Shutter_RightSidePlate",    "1", "S1", "104.5 x 57.9 x 6.35 mm\n(4.11\" x 2.28\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op (Ch3 actuator plate): 1/4\" profile w/ 2 upper stop/Adel ears +\n1 lower spring ear, 2x 3/8\" H7 bores, 4x #9 AN3 holes, 4x #30 csk holes."],
        ["M5",  "Crank_Arm_Bellcrank",       "1", "S1", "46.8 x 14.8 x 6.35 mm\n(1.84\" x 0.58\" x 0.250\")",  "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op (Shaft 1 @ Z=32): 1/8\" D-bore (+0.12 rad/+0.10 flat, Ø3.40\ndogbones) + 2x #9 (Ø4.98) AN3 pivot holes (tie-bar B5a & spring B9b)."],
        ["M6",  "Crank_Arm_Upper",           "1", "S1", "30.8 x 14.8 x 6.35 mm\n(1.21\" x 0.58\" x 0.250\")",  "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op (Shaft 2 @ Z=72): 1/8\" D-bore (+0.12 rad/+0.10 flat, Ø3.40\ndogbones) + 1x #9 (Ø4.98 mm) AN3 tie-bar pivot hole (B5a)."],
        ["M7",  "Linkage_TieBar",            "1", "S1", "50.8 x 10.8 x 3.18 mm\n(2.00\" x 0.43\" x 0.125\")",  "6061-T6 Al (1/8\")\nAlodine 1200S",  "1 flat XY op (step-faced from S1 1/4\" plate): straight capsule + 3x #9\nAN3 holes (swivel B6 @ 62% toward Shaft 2 -> 0 collar clash!)."],
        ["M8",  "Split Drop-In Vanes (a/b)", "4", "S2", "Ch1: 74.7x38.1 (2x)\nCh2: 62.0x38.1 (2x)",          "6061-T6 Al (1/16\")\nAlodine 1200S", "Cut 2x 2.94\" (Ch1) + 2x 2.44\" (Ch2) from ONE 24\" S2 bar (13.2\" spare!);\ndrill 2x #18 holes/blade @ 15.5 mm off-center drop-in pivot line (B3)."],
        ["M9",  "Pivot_Shaft (Identical!)",  "2", "S3", "Ø6.35 x 218.7 mm\n(Ø0.250\" x 8.61\" long)",         "303 Free-Mach. SS\nPassivated",     "Soft-jaw op from S3 24\" rod (6.8\" spare!): 1 continuous 0.057\"±0.002\"\nskim flat + 4x #18 (Ø0.170\") thru-holes per shaft (2 Ch1 + 2 Ch2)."],
        ["M10", "Corner_Angle_Bracket",      "4", "S4", "19.05 x 19.05 x 25.4 mm\n(3/4\" x 3/4\" x 1.00\" L)", "6061-T6 Al (1/8\")\nAlodine 1200S",  "Cut 4x 1.00\" from S4 extruded angle (8\" spare!): drill 4x #30 (Ø3.26 mm)\nrivet holes/angle (2/leg @ 12.60 mm from heel, 6.4 & 19.0 mm from front)."],
    ]

    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, cnc_rows, row_h=0.335, header_h=0.24,
                           font_size=5.52, col_aligns=aligns, badge_col=0)

    card_y = 0.68
    card_h = cy - card_y - 0.10

    ax.add_patch(Rectangle((0.40, card_y), 4.98, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, card_y + card_h - 0.20), 4.98, 0.20, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, card_y + card_h - 0.10, "CONSOLIDATED RAW METAL STOCK (S1–S4 ON SHEET 4 — ~$62 TOTAL!)",
        color="white", fontsize=6.4, fontweight="bold", va="center")

    stock_blocks = [
        ("S1 — 1/4\"x12\"x12\" 6061-T6511 Plate (McMaster 9246K13, $44.97):",
         "Cuts ALL 7 flat CNC parts (M1–M7) in ONE flat sheet setup on your MR-1 with generous spare area! Frame parts M1–M4 need ZERO 1/8\" endmill mortises/T-slots/dogbones."),
        ("S2 — 1/16\"x1-1/2\"x24\" 6061-T6 Bar (8975K381, $6.19) & S3 — 1/4\"x24\" 303 SS Rod (8984K974, $4.42):",
         "S2 cuts ALL 4 split drop-in blades (2x 2.94\" Ch1 + 2x 2.44\" Ch2 = 10.8\" used, 13.2\" spare!). S3 cuts BOTH identical 8.61\" (218.7 mm) 303 SS shafts (6.8\" spare!)."),
        ("S4 — 3/4\"x3/4\"x1/8\" 6061-T6 Extruded Angle, 1 ft (Aircraft Spruce 03-47900-1, ~$6):",
         "Cuts ALL 4 identical 1.00\" (25.4 mm) riveted corner brackets (M10) with 8\" spare for practice riveting!"),
    ]
    draw_wrapped_blocks(
        ax, 0.50, card_y + card_h - 0.26, max_chars=86, blocks=stock_blocks,
        hdr_size=5.95, body_size=5.5, hdr_step=0.118, line_step=0.104, block_gap=0.06, indent=0.08
    )

    ax.add_patch(Rectangle((5.54, card_y), 5.06, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((5.54, card_y + card_h - 0.20), 5.06, 0.20, facecolor=SLATE, edgecolor="none"))
    txt(ax, 5.64, card_y + card_h - 0.10, "MR-1 SHOP WORKFLOW & AC 43.13-1B RIVETING SEQUENCE",
        color="white", fontsize=6.4, fontweight="bold", va="center")

    tips_blocks = [
        ("1. Flat Plate Nest (M1–M7) & Soft-Jaw Shafts (M9):",
         "Cut M1–M4 with 1/4\" endmill + #30/#9 drills + 3/8\" H7 reamer (0.3750\" +0.0005/-0.0000\"). Cut M5/M6 D-bores with 1/8\" endmill (Ø3.40 dogbones). Mill 0.057\"±0.002\" flat & 4x #18 holes on both 8.61\" shafts in one soft jaw."),
        ("2. Cleco, Match-Drill #30, 100° Countersink & Alodine Before Riveting:",
         "Clamp M1–M4 square with 1.00\" M10 angles, Cleco w/ 1/8\" silver Clecos, final-size #30 (Ø0.1285\"), countersink INNER faces of M1–M4 100° to Ø0.226\" (0.042\" deep), deburr & Alodine 1200S all 6061 parts."),
        ("3. Squeeze 16x AN426AD4-9 Rivets, Fit Drop-In Blades & Safety-Wire:",
         "Squeeze all 16 rivets (flush head inside, 1.5D x 0.5D shop head outside). Bolt split Ch1/Ch2 blades (15.5 mm edge UP!) with 8x wire-locking #8-32 SHCS (B3); wire all castle nuts (B5/B6/B7/B9/B10) & collars (B4a)."),
    ]
    draw_wrapped_blocks(
        ax, 5.64, card_y + card_h - 0.26, max_chars=88, blocks=tips_blocks,
        hdr_size=5.95, body_size=5.5, hdr_step=0.118, line_step=0.104, block_gap=0.06, indent=0.08
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_4_bom(pdf):
    """Page 4: 100%-Verified Rev V8 BOM (S1-S4 & B1-B11) + MAC's Hardware Fargo, ND."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 4, 8,
        "REV V8 VERIFIED BILL OF MATERIALS — RAW STOCK (S1–S4) & PURCHASED HARDWARE (B1–B11) + MAC'S FARGO, ND"
    )

    txt(ax, 0.40, 7.26, "VERIFIED MCMASTER-CARR & AIRCRAFT SPRUCE P/Ns (B1–B11 MATCHES SHEET 1 BALLOONS)  |  MAC'S FARGO: 4200 MAIN AVE, (701) 282-9900",
        color=NAVY, fontsize=7.0, fontweight="bold", va="center")

    headers = ["BOM", "Component / Verified Rev V8 Spec", "Qty", "Verified Flight-Spec Source (McMaster / Aircraft Spruce)", "MAC's Hardware Fargo, ND Cross-Ref (Fit-Up / Bench)", "Est."]
    widths = [0.42, 2.42, 0.30, 3.30, 3.24, 0.52]
    aligns = ["center", "left", "center", "left", "left", "right"]

    bom_rows = [
        # --- Raw Stock for Sheet 3 / Sheets 5-8 Machined Parts M1-M10 ---
        ["S1",  "6061-T6511 Al Plate (1/4\"x12\"x12\") -> M1–M7",     "1",  "McMaster 9246K13 ($44.97) or OnlineMetals (~$35)",      "Not stocked in 1/4\" 6061 plate — order McMaster/Online", "$45"],
        ["S2",  "6061-T6 Al Flat Bar (1/16\"x1.5\"x24\") -> M8a/b",  "1",  "McMaster 8975K381 ($6.19 / 2 ft, ASTM B221)",           "Hillman/SteelWorks #11323 (1/16x1.5x4ft 6063 fit-up)",   "$6"],
        ["S3",  "303 SS Cold-Worked Rod (1/4\"x24\") -> M9",         "1",  "McMaster 8984K974 ($4.42 / 2 ft, ±0.001\", AMS5640)",   "SteelWorks #11270 (1/4\"x3ft Al rod — fit-up only!)",    "$4"],
        ["S4",  "6061-T6 Extruded Angle (3/4\"x3/4\"x1/8\"x1ft)->M10","1", "Aircraft Spruce 03-47900-1 (1 ft cuts 4x 1.00\" M10)",  "Hillman/SteelWorks 3/4\"x1/8\" Al angle (6063 fit-up)",  "$6"],
        # --- Purchased Hardware B1-B11 (Exact Sheet 1 Ascending Order!) ---
        ["B1",  "Solid Flush 100° Rivets (1/8\" x 9/16\" 2117-T4)",  "16", "Aircraft Spruce MS20426AD4-9 / AN426AD4-9 (1/8 lb pk)", "MAC's 1/8\" blind pop rivets or #4 screws (fit-up ONLY!)", "$7"],
        ["B2a", "SAE 841 Flanged Bronze Bushing (1/4x3/8x1/4)",      "4",  "McMaster 6338K411 ($1.48 ea, exact 1/4\" L, 1/2\" flg)","Hillman #58100 / #882991 (15/32\" L — trim to 1/4\")",    "$6"],
        ["B2b", "SAE 841 Bronze Crank Spacer (1/4x3/8x1/2\" L)",     "2",  "McMaster 6391K132 (exact 1/2\" L straight bronze)",     "Hillman #58406 (1/2\" Al spacer) / SS washer stack",     "$3"],
        ["B3",  "#8-32x1/2\" Wire-Lock SS SHCS + MS21042-08",        "8",  "McMaster 90152A218 (2 pks of 5 @ $8.56) + MS21042-08",  "MAC's Hillman SS #8-32x1/2 SHCS/BHCS + locknut (fit)",   "$21"],
        ["B4a", "1-Pc Clamp-On 303 SS Collar (1/4 IDx11/16 OD)",     "4",  "McMaster 6435K32 ($8.20 ea, 5/16\" W; 316 SS: 9421T3)", "Hillman #58691 (1/4\" single-split clamp, zinc fit-up)", "$33"],
        ["B4b", "1/4\" Thin SS Flat Washers (0.032\" thk)",          "2",  "Aircraft Spruce AN960C416L / NAS1149C0432R",            "MAC's Bulk 18-8 SS 1/4\" SAE Flat Washers (in stock)",   "$1"],
        ["B5a", "Tie-Bar AN3-13 Drilled Bolt + #10-32 Castle Nut",   "2",  "Spruce AN3-13 + AN310-3 (or McMaster 91853A510 SS)",    "MAC's SS #10-32x1-1/2\" Hex Bolt + Washers (fit-up)",    "$8"],
        ["B5b", "Tie-Bar Al Spacer (#10, 3/8\" OD x 5/8\" L)",       "2",  "McMaster 92510A646 ($1.58 ea, 0.192\" ID plain Al)",    "Hillman #58406 (1/2\" Al) + #58395 (1/8\" Al) stack",    "$3"],
        ["B6",  "Piper Cable Wire Swivel + #10-32 Shear Castle",     "1",  "Spruce 05-15090 (MC70371-00) + AN320-3 (or 91853A510)", "Aviation-only — order Aircraft Spruce / McFarlane",      "$12"],
        ["B7a", "High-Temp Adel Clamp (1/4\" CRES/Fluorosilicone)",  "1",  "Aircraft Spruce / McFarlane MS21919WCJ4 (450°F)",       "Hillman #881292 (1/4\" rubber clamp — fit-up ONLY!)",    "$4"],
        ["B7b", "Adel 1-9/16\" Standoff + AN3-23 + Castle Nut",      "1",  "McMaster 92510A650 (1-1/4\")+92510A643 (5/16\")+AN3-23*","Hillman #58408 (3/4\")+3/4\" Al + SS #10-32x2-1/2\"",   "$8"],
        ["B8",  "1/4\" PTFE-Lined Cockpit Push-Pull Cable (+Z Ch3)", "1",  "McFarlane Vernier-Assist (PTFE) / Spruce A-790/A-1840", "Aviation-only — order McFarlane / Aircraft Spruce",      "$95"],
        ["B9a", "302 SS Loop-End Spring (0.30\"x1.25\", 2.5 lb/in)", "1",  "McMaster 7749N198 ($22.78/5; 2.56\" max L -> 0.22\" mgn)","MAC's Century C-23 spring drawer (bench fit-up only)",  "$23"],
        ["B9b", "Spring 5/16\" & 1.06\" Spacers + AN3-11/17 + Nuts", "1",  "McMaster 92510A643 & 2x 92510A645 + AN3-11/17+AN310*",  "Hillman #58397 + 2x #58406 (1/2\") Al + SS #10-32",      "$11"],
        ["B10", "0°/90° Hard Stops: 3/4\" Al Sleeve + AN3-14 + Nut", "2",  "McMaster 92510A647 ($1.74 ea) + AN3-14 + AN310-3*",     "Hillman #58408 (3/4\" Al) + SS #10-32x1-1/2\" (fit-up)", "$8"],
        ["B11", "MS20995C32 (.032\") SS Safety Wire + Cotters",      "1",  "Aircraft Spruce 05-02685 (1 lb can) + MS24665-132",     "MAC's Hillman 0.032\" SS lock wire / cotter drawer",     "$16"],
    ]

    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, bom_rows, row_h=0.198, header_h=0.22,
                           font_size=5.25, col_aligns=aligns, badge_col=0)

    box_y = 0.68
    box_h = cy - box_y - 0.08

    ax.add_patch(Rectangle((0.40, box_y), 6.52, box_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, box_y + box_h - 0.19), 6.52, 0.19, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, box_y + box_h - 0.095, "VERIFIED SUPPLIER GUIDE — MCMASTER-CARR, AIRCRAFT SPRUCE & MAC'S HARDWARE (FARGO, ND)",
        color="white", fontsize=6.2, fontweight="bold", va="center")

    vendor_blocks = [
        ("• McMaster-Carr (mcmaster.com — ALL P/Ns Verified Live!):",
         "Raw stock S1–S3 (9246K13, 8975K381, 8984K974), flanged bushings (6338K411) & 1/2\" crank spacers (6391K132), 1-pc 303 SS clamp collars (6435K32), wire-locking #8-32 SHCS (90152A218, 2 pks for 8x split-blade screws), #10 Al spacers (92510A643/645/646/647/650), 302 SS spring (7749N198), AND 18-8 SS #10-32 Castle Nuts (91853A510, $12.23/5)!"),
        ("• Aircraft Spruce (aircraftspruce.com) & McFarlane Aviation (mcfarlaneaviation.com):",
         "3/4\"x3/4\"x1/8\" 6061-T6 angle (03-47900-1), MS20426AD4-9 / AN426AD4-9 flush solid rivets, drilled-shank AN3 bolts (AN3-11/13/14/17/23), AN310-3/AN320-3 castle nuts, AN960C416L/C10L washers, MS21042-08 locknuts, MS21919WCJ4 Adel, swivel 05-15090 (MC70371-00), wire 05-02685 & PTFE cable."),
        ("• MAC's Hardware — 4200 Main Ave, Fargo, ND 58103 | (701) 282-9900 (macshardware.com):",
         "Use 'Let MAC's shop for you' pull-list for bench fit-up TODAY: Hillman #58691 collars, #58100 bronze bearings, #58406/#58408 Al spacers, #881292 clamp, Century C-23 spring, 0.032\" lock wire & SteelWorks 6063 angle/bar/rod!"),
    ]
    draw_wrapped_blocks(
        ax, 0.48, box_y + box_h - 0.24, max_chars=116, blocks=vendor_blocks,
        hdr_size=5.65, body_size=5.20, hdr_step=0.104, line_step=0.091, block_gap=0.036, indent=0.08
    )

    ax.add_patch(Rectangle((7.05, box_y), 3.55, box_h, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((7.05, box_y + box_h - 0.19), 3.55, 0.19, facecolor=GOLD, edgecolor="none"))
    txt(ax, 7.15, box_y + box_h - 0.095, "RIVETS, CASTLE NUTS & SAFETY (~$320)",
        color="white", fontsize=6.25, fontweight="bold", va="center")

    safety_blocks = [
        ("Solid Rivets (B1) + *Castle Nuts (Spruce or McMaster):",
         "Frame uses 16x solid AN426AD4-9 rivets (zero corner bolts/wire!). All 7x #10-32 AN3 joints use AN310-3/AN320-3 (Spruce) OR 18-8 SS McMaster 91853A510 ($12.23/5)."),
        ("Fit-Up vs. Certified Flight Hardware:",
         "Never fly pop rivets, zinc #58691 collars, EPDM clamps, or 6063 bar; swap 100% to AN426AD4-9 solid rivets, AN/MS/303 SS & Alodined 6061-T6."),
        ("Pre-Flight Check & FAA Approval:",
         "Verify spring B9a snaps vanes onto 0° stop B10 w/ cable detached & verify Ch3 spark-plug wire clearance; coordinate Form 337 / DER approval with A&P/IA."),
    ]
    draw_wrapped_blocks(
        ax, 7.13, box_y + box_h - 0.24, max_chars=60, blocks=safety_blocks,
        hdr_size=5.65, body_size=5.18, hdr_step=0.104, line_step=0.091, block_gap=0.036, hdr_color="#744210", indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# 2D MECHANICAL ENGINEERING DRAWING HELPERS (SHEETS 5–8: MACHINED PARTS M1–M10)
# ==============================================================================
def _dim_h(ax, x1, x2, y_dim, y_ref1, y_ref2, label, fs=5.3, text_dy=0.0):
    sgn1 = 1.0 if y_dim >= y_ref1 else -1.0
    sgn2 = 1.0 if y_dim >= y_ref2 else -1.0
    gap, ext = 1.2, 1.8
    ax.plot([x1, x1], [y_ref1 + sgn1 * gap, y_dim + sgn1 * ext], color=DIM_COL, lw=0.48)
    ax.plot([x2, x2], [y_ref2 + sgn2 * gap, y_dim + sgn2 * ext], color=DIM_COL, lw=0.48)
    ax.annotate("", xy=(x1, y_dim), xytext=(x2, y_dim),
                arrowprops=dict(arrowstyle="<|-|>,head_length=0.35,head_width=0.16", color=DIM_COL, lw=0.6))
    txt(ax, 0.5 * (x1 + x2), y_dim + text_dy, label, color=DIM_COL, fontsize=fs, fontweight="bold",
        ha="center", va="center", bbox=dict(facecolor="white", edgecolor="none", pad=0.6))


def _dim_v(ax, y1, y2, x_dim, x_ref1, x_ref2, label, fs=5.3, rot=90, text_dx=0.0):
    sgn1 = 1.0 if x_dim >= x_ref1 else -1.0
    sgn2 = 1.0 if x_dim >= x_ref2 else -1.0
    gap, ext = 1.2, 1.8
    ax.plot([x_ref1 + sgn1 * gap, x_dim + sgn1 * ext], [y1, y1], color=DIM_COL, lw=0.48)
    ax.plot([x_ref2 + sgn2 * gap, x_dim + sgn2 * ext], [y2, y2], color=DIM_COL, lw=0.48)
    ax.annotate("", xy=(x_dim, y1), xytext=(x_dim, y2),
                arrowprops=dict(arrowstyle="<|-|>,head_length=0.35,head_width=0.16", color=DIM_COL, lw=0.6))
    txt(ax, x_dim + text_dx, 0.5 * (y1 + y2), label, color=DIM_COL, fontsize=fs, fontweight="bold",
        ha="center", va="center", rotation=rot, bbox=dict(facecolor="white", edgecolor="none", pad=0.6))


def _leader(ax, xy, xytext, label, fs=5.2, ha="left", color=DIM_COL):
    ax.annotate(
        label, xy=xy, xytext=xytext, ha=ha, va="center",
        fontsize=fs, fontweight="bold", color=color,
        bbox=dict(facecolor="white", edgecolor="none", pad=0.5),
        arrowprops=dict(arrowstyle="-|>,head_length=0.38,head_width=0.18", color=color, lw=0.6, shrinkA=1, shrinkB=1),
    )


def _crosshair(ax, cx, cy, r, lw=0.45):
    ext = max(r * 1.45, r + 1.8)
    ax.plot([cx - ext, cx + ext], [cy, cy], color=CL_COL, lw=lw, ls=(0, (6, 2, 1.5, 2)))
    ax.plot([cx, cx], [cy - ext, cy + ext], color=CL_COL, lw=lw, ls=(0, (6, 2, 1.5, 2)))


def _draw_part_card(ax_page, x, y, w, h, code, title, spec_right):
    ax_page.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=NAVY, linewidth=0.9))
    ax_page.add_patch(Rectangle((x, y + h - 0.24), w, 0.24, facecolor=NAVY, edgecolor="none"))
    txt(ax_page, x + 0.24, y + h - 0.12, code, color="white", fontsize=6.2, fontweight="bold",
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.17", facecolor="#2563EB", edgecolor="#93C5FD", lw=0.6))
    txt(ax_page, x + 0.48, y + h - 0.12, title, color="white", fontsize=6.55, fontweight="bold", va="center")
    txt(ax_page, x + w - 0.08, y + h - 0.12, spec_right, color="#CBD5E1", fontsize=5.75,
        fontweight="bold", va="center", ha="right")


def _draw_riveted_rail_plan(ax, include_ears=False):
    """Draw true-scale XY plan of Rev V8 M1 (RearRail) or M2 (FrontRail): 169.10 x 25.40 mm (1.00" slim!)."""
    L_r, D_f = 169.10, 25.40
    ax.add_patch(Rectangle((0.0, 0.0), L_r, D_f, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    # 4x #30 (Ø3.26 mm) 100-deg csk (Ø5.75 mm) rivet holes: X = 3.10 & 166.00; Y = 6.40 & 19.00 from front!
    for rx in (3.10, L_r - 3.10):
        for ry in (6.40, 19.00):
            ax.add_patch(Circle((rx, ry), 2.88, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.6, ls="--"))
            ax.add_patch(Circle((rx, ry), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax, rx, ry, 2.5, lw=0.38)

    if include_ears:
        # 2x Front Cylinder-Side Mounting Ears (Ch1 & Ch2): relative to rail left edge X_in = -1.60!
        ear_xs = [13.54, 140.08]
        slot_xs = [13.04, 142.08]
        ear_w, y_ear_end, y_slot = 16.00, 63.50, 53.50
        for ex, sx in zip(ear_xs, slot_xs):
            ax.add_patch(Rectangle((ex - ear_w / 2.0, D_f), ear_w, y_ear_end - D_f,
                                   facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.0))
            hs = (9.00 - 5.16) / 2.0
            r = 5.16 / 2.0
            ax.add_patch(Rectangle((sx - hs, y_slot - r), 2 * hs, 5.16, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
            ax.add_patch(Circle((sx - hs, y_slot), r, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
            ax.add_patch(Circle((sx + hs, y_slot), r, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
            ax.add_patch(Rectangle((sx - hs, y_slot - r + 0.15), 2 * hs, 5.16 - 0.30, facecolor="white", edgecolor="none"))
            _crosshair(ax, sx, y_slot, 3.0, lw=0.4)


def build_page_5_rails_angle_dwg(pdf):
    """Page 5: Shop Engineering Drawings for M1 (RearRail), M2 (FrontRail w/ 2 Ears) & M10 (Corner Angle, Qty 4)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 5, 8,
        "MACHINED PART DRAWINGS — M1 (REARRAIL), M2 (FRONTRAIL — 2 EARS) & M10 (1.00\" CORNER ANGLE, QTY 4)"
    )

    # --- TOP-LEFT CARD: M1 Shutter_RearRail ---
    _draw_part_card(ax, 0.38, 4.30, 6.72, 3.02, "M1", "SHUTTER_REARRAIL (SLIM 1.00\" FLAT PLATE — ZERO TENONS!)",
                    "QTY: 1  |  S1: 1/4\" 6061-T6  |  ALODINE")

    ax1 = fig.add_axes([0.045, 0.525, 0.59, 0.295])
    ax1.set_aspect("equal")
    ax1.axis("off")
    _draw_riveted_rail_plan(ax1, include_ears=False)
    _dim_h(ax1, 0.0, 169.10, 38.0, 25.4, 25.4, "169.10 [6.657\"] ±0.08 mm", fs=5.4)
    _dim_h(ax1, 3.10, 166.00, 31.5, 19.0, 19.0, "162.90 [6.413\"] RIVET PITCH (3.10 FROM ENDS)", fs=4.95)
    _dim_v(ax1, 0.0, 25.40, -12.0, 0.0, 0.0, "25.40 [1.000\"]", fs=5.2)
    _dim_v(ax1, 0.0, 6.40, 178.0, 169.1, 166.0, "6.40", fs=4.8, rot=0, text_dx=7.0)
    _dim_v(ax1, 6.40, 19.00, 178.0, 166.0, 166.0, "12.60", fs=4.9, rot=0, text_dx=7.5)
    _leader(ax1, (166.00, 6.40), (105.0, -10.5), "4X #30 DRILL (Ø3.26 / 0.1285\") THRU\n100° CSK Ø5.75 x 1.07 mm ON INNER FACE (B1)", fs=4.8, ha="center")
    txt(ax1, 84.5, -18.5, "INNER FACE SHOWN  |  THICKNESS = 6.35 mm [0.250\"]  |  CUT 100% WITH 1/4\" ENDMILL!", color=SLATE,
        fontsize=4.9, fontweight="bold", ha="center")
    ax1.set_xlim(-22, 196)
    ax1.set_ylim(-22, 44)

    # --- TOP-RIGHT CARD: M10 Corner_Angle_Bracket (Qty 4, Stock S4) ---
    _draw_part_card(ax, 7.22, 4.30, 3.40, 3.02, "M10", "CORNER_ANGLE (QTY 4)",
                    "S4: 3/4\"x1/8\" 6061")

    ax10 = fig.add_axes([0.665, 0.525, 0.29, 0.295])
    ax10.set_aspect("equal")
    ax10.axis("off")
    pts_l = [(0, 0), (19.05, 0), (19.05, 3.175), (3.175, 3.175), (3.175, 19.05), (0, 19.05)]
    ax10.add_patch(Polygon(pts_l, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    h_c = 12.60
    ax10.plot([h_c - 1.63, h_c - 1.63], [0, 3.175], color=OBJ_COL, lw=0.7, ls="--")
    ax10.plot([h_c + 1.63, h_c + 1.63], [0, 3.175], color=OBJ_COL, lw=0.7, ls="--")
    ax10.plot([0, 3.175], [h_c - 1.63, h_c - 1.63], color=OBJ_COL, lw=0.7, ls="--")
    ax10.plot([0, 3.175], [h_c + 1.63, h_c + 1.63], color=OBJ_COL, lw=0.7, ls="--")
    _dim_h(ax10, 0, 19.05, -5.5, 0, 0, "19.05 [3/4\"]", fs=4.7)
    _dim_v(ax10, 0, 19.05, -5.5, 0, 0, "19.05", fs=4.7)
    _dim_h(ax10, 0, 12.60, 23.5, 19.05, 3.2, "12.60", fs=4.6)

    x0_s = 28.0
    ax10.add_patch(Rectangle((x0_s, 0.0), 25.40, 19.05, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    ax10.plot([x0_s, x0_s + 25.40], [3.175, 3.175], color=OBJ_COL, lw=0.7)
    for ry in (6.40, 19.00):
        ax10.add_patch(Circle((x0_s + ry, 12.60), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax10, x0_s + ry, 12.60, 2.4, lw=0.38)
    _dim_h(ax10, x0_s, x0_s + 25.40, 25.5, 19.05, 19.05, "25.40 [1.000\"]", fs=4.9)
    _dim_h(ax10, x0_s, x0_s + 6.40, -5.5, 0, 12.6, "6.40", fs=4.5)
    _dim_h(ax10, x0_s + 6.40, x0_s + 19.00, -5.5, 12.6, 12.6, "12.60", fs=4.6)
    _leader(ax10, (x0_s + 19.00, 12.60), (x0_s + 12.5, -12.5), "4X #30 (Ø3.26) THRU (2/LEG)\nWALL = 3.18 [1/8\"] | >=2.02D EDGE", fs=4.5, ha="center")
    ax10.set_xlim(-11, 58)
    ax10.set_ylim(-16, 30)

    # --- BOTTOM CARD: M2 Shutter_FrontRail ---
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.48, "M2", "SHUTTER_FRONTRAIL (2X STEPPED CH1/CH2 BAFFLE EARS + 4X FLUSH RIVET HOLES)",
                    "QTY: 1  |  S1: 1/4\" 6061-T6  |  EAR STEP: 2.38 mm [3/32\"]  |  ALODINE")

    ax2 = fig.add_axes([0.045, 0.095, 0.67, 0.355])
    ax2.set_aspect("equal")
    ax2.axis("off")
    _draw_riveted_rail_plan(ax2, include_ears=True)
    _dim_h(ax2, 0.0, 13.04, 71.5, 25.4, 53.5, "13.04", fs=4.8)
    _dim_h(ax2, 0.0, 142.08, 79.5, 25.4, 53.5, "142.08 [5.594\"] (CH1 & CH2 SLOT CENTERS FROM M2 LEFT EDGE)", fs=5.0)
    _dim_v(ax2, 0.0, 63.50, -13.0, 0.0, 5.54, "63.50 [2.500\"]", fs=5.2)
    _dim_v(ax2, 0.0, 53.50, 180.0, 169.1, 148.0, "53.50 [2.106\"]", fs=5.0)
    _dim_h(ax2, 132.08, 148.08, 71.0, 63.5, 63.5, "2X 16.00 EAR", fs=4.8)
    _leader(ax2, (146.0, 53.5), (92.0, 52.0), "2X SLOT: 5.16 x 9.00 mm\n(FRONT CH1 & CH2 BAFFLE SCREWS)", fs=4.8, ha="center")
    _leader(ax2, (13.5, 40.0), (58.0, 38.0), "EAR CENTERS X:\n13.54 (Ch1), 140.08 (Ch2)", fs=4.7)
    txt(ax2, 84.5, -10.5, "INNER FACE SHOWN  |  4X #30 100° CSK RIVET HOLES IDENTICAL TO M1 (169.10 OVERALL)",
        color=SLATE, fontsize=5.0, fontweight="bold", ha="center")
    ax2.set_xlim(-25, 198)
    ax2.set_ylim(-15, 88)

    # Right side: SIDE SECTION — STEPPED EAR
    ax2s = fig.add_axes([0.725, 0.115, 0.23, 0.32])
    ax2s.set_aspect("equal")
    ax2s.axis("off")
    zsc = 2.6
    ax2s.add_patch(Rectangle((0.0, 0.0), 25.4, 6.35 * zsc, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax2s.add_patch(Rectangle((25.4, 1.75 * zsc), 38.1, 2.38 * zsc, facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.15))
    ax2s.plot([25.4, 25.4], [1.75 * zsc + 0.3, 4.13 * zsc - 0.3], color="#DCE7F5", lw=1.8)
    ax2s.plot([50.92, 50.92], [1.75 * zsc, 4.13 * zsc], color=OBJ_COL, lw=0.75, ls="--")
    ax2s.plot([56.08, 56.08], [1.75 * zsc, 4.13 * zsc], color=OBJ_COL, lw=0.75, ls="--")
    ax2s.plot([53.5, 53.5], [1.75 * zsc - 3.0, 4.13 * zsc + 3.0], color=CL_COL, lw=0.45, ls=(0, (5, 2, 1.5, 2)))
    _dim_v(ax2s, 0.0, 6.35 * zsc, -7.5, 0.0, 0.0, "6.35\n[0.250\"]", fs=4.9, rot=0, text_dx=-6.5)
    _dim_v(ax2s, 1.75 * zsc, 4.13 * zsc, 70.5, 63.5, 63.5, "2.38\n[3/32\"]", fs=4.9, rot=0, text_dx=7.0)
    _dim_v(ax2s, 0.0, 1.75 * zsc, 38.0, 25.4, 25.4, "1.75 STEP", fs=4.6, rot=0, text_dx=10.5)
    _dim_h(ax2s, 0.0, 25.4, -7.5, 0.0, 0.0, "25.4 RAIL", fs=4.8)
    _dim_h(ax2s, 25.4, 63.5, -7.5, 1.75 * zsc, 1.75 * zsc, "38.1 EAR", fs=4.8)
    txt(ax2s, 32.0, 6.35 * zsc + 13.0, "SIDE SECTION — STEPPED EAR", color=NAVY, fontsize=5.3, fontweight="bold", ha="center")
    txt(ax2s, 32.0, 6.35 * zsc + 8.0, "(Z-SCALE ENLARGED FOR CLARITY)", color=MUTED, fontsize=4.6, ha="center")
    txt(ax2s, 32.0, -17.5, "CLEARANCE ABOVE 1.60 mm\nBAFFLE FLANGE = 0.15 mm", color=SLATE, fontsize=4.6, ha="center")
    ax2s.set_xlim(-20, 86)
    ax2s.set_ylim(-23, 34)

    pdf.savefig(fig)
    plt.close(fig)


def _draw_v8_m4_view(ax):
    """Draw true-scale YZ flat view of Rev V8 M4 (RightSidePlate over Ch3 w/ 2 upper ears + 1 lower spring ear)."""
    # Local Y_loc = y - (-35.50): main body Y_loc in [0, 25.40], Z in [0, 98.00]
    # stop0 ear: Y_loc in [-12.50, 0], Z in [6.0, 20.0]
    # adel/stop90 ear: Y_loc in [-18.00, 0], Z in [84.0, 104.5]
    # lower spring ear: Y_loc in [25.40, 39.90], Z in [72.5, 84.0]
    pts = [
        (0.0, 0.0), (25.40, 0.0), (25.40, 72.50), (39.90, 72.50), (39.90, 84.00),
        (25.40, 84.00), (25.40, 98.00), (0.0, 98.00), (0.0, 104.50), (-18.00, 104.50),
        (-18.00, 84.00), (0.0, 84.00), (0.0, 20.00), (-12.50, 20.00), (-12.50, 6.00), (0.0, 6.00)
    ]
    ax.add_patch(Polygon(pts, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))

    # 4x #30 (Ø3.26) 100-deg csk rivet holes on inner face
    for rz in (9.40, 88.60):
        for ry in (6.40, 19.00):
            ax.add_patch(Circle((ry, rz), 2.88, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.6, ls="--"))
            ax.add_patch(Circle((ry, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax, ry, rz, 2.5, lw=0.38)

    # 2x Reamed 3/8" H7 Bushing Bores @ Y_loc = 15.50, Z = 32.00 & 72.00
    for zv in (32.00, 72.00):
        ax.add_patch(Circle((15.50, zv), 9.525 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=1.0))
        _crosshair(ax, 15.50, zv, 5.2, lw=0.45)

    # 4x #9 (Ø4.98 mm) AN3 holes
    holes = [
        ("H1", -6.00,  13.00, (-16.5, 13.0)),
        ("H2", -6.00,  91.00, (-22.5, 91.0)),
        ("H3", -11.00, 98.50, (-22.5, 100.5)),
        ("H4", 34.00,  78.50, (44.0,  78.5)),
    ]
    for lbl, hy, hz, (lx, ly) in holes:
        ax.add_patch(Circle((hy, hz), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax, hy, hz, 3.0, lw=0.38)
        txt(ax, lx, ly, lbl, color=NAVY, fontsize=5.2, fontweight="bold", ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.3))


def _draw_v8_m3_view(ax):
    """Draw true-scale YZ flat view of Rev V8 M3 (LeftSidePlate — simple 98.00 x 25.40 mm rectangle!)."""
    ax.add_patch(Rectangle((0, 0), 25.40, 98.00, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    for rz in (9.40, 88.60):
        for ry in (6.40, 19.00):
            ax.add_patch(Circle((ry, rz), 2.88, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.6, ls="--"))
            ax.add_patch(Circle((ry, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax, ry, rz, 2.5, lw=0.38)
    for zv in (32.00, 72.00):
        ax.add_patch(Circle((15.50, zv), 9.525 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=1.0))
        _crosshair(ax, 15.50, zv, 5.2, lw=0.45)


def build_page_6_sideplates_dwg(pdf):
    """Page 6: Shop Engineering Drawings for M4 (Ch3 Actuator Plate), M3 (Ch1 Flat Side Plate) & DETAIL R."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 6, 8,
        "MACHINED PART DRAWINGS — M4 (CH3 ACTUATOR PLATE), M3 (CH1 FLAT PLATE) & RIVET JOINT DETAIL R"
    )

    # --- LEFT CARD: M4 Shutter_RightSidePlate (Ch3 Actuator Plate w/ Hole Table!) ---
    _draw_part_card(ax, 0.38, 0.68, 5.72, 6.64, "M4", "SHUTTER_RIGHTSIDEPLATE (CH3 ACTUATOR PLATE)",
                    "QTY: 1  |  1/4\" 6061-T6  |  ALODINE 1200S")

    ax4 = fig.add_axes([0.045, 0.285, 0.50, 0.53])
    ax4.set_aspect("equal")
    ax4.axis("off")
    _draw_v8_m4_view(ax4)

    _dim_v(ax4, 0.0, 98.00, 52.0, 25.4, 25.4, "98.00 [3.858\"]", fs=5.1)
    _dim_v(ax4, 0.0, 32.00, 44.5, 25.4, 15.5, "32.00", fs=4.7)
    _dim_v(ax4, 32.00, 72.00, 44.5, 15.5, 15.5, "40.00", fs=4.7)
    _dim_h(ax4, -18.00, 39.90, 113.0, 104.5, 84.0, "57.90 [2.280\"] OVERALL", fs=5.1)
    _dim_h(ax4, 0.0, 25.40, -8.5, 0.0, 0.0, "25.40 [1.000\"]", fs=5.0)
    _dim_h(ax4, 0.0, 15.50, -15.5, 0.0, 32.0, "15.50 [0.610\"] PIVOT", fs=4.8)
    _dim_v(ax4, 0.0, 104.50, -32.5, 0.0, -18.0, "104.50 [4.114\"]", fs=5.0)
    _leader(ax4, (19.5, 32.0), (59.0, 24.0), "2X Ø9.525 mm [Ø0.3750\" H7]\nREAMED BORES (B2a)", fs=4.6)
    _leader(ax4, (19.0, 9.40), (59.0, 5.0), "4X #30 (Ø3.26) 100° CSK\nINNER FACE (B1)", fs=4.6)

    ax4.set_xlim(-40, 100)
    ax4.set_ylim(-21, 119)

    m4_hdrs = ["Hole", "Function (All 4X: #9 Drill Ø4.98 mm / Ø0.196\" Thru)", "Y from Frame Top (mm)", "Z from Front (mm)"]
    m4_w = [0.46, 2.74, 1.15, 1.15]
    m4_rows = [
        ["H1", "0° Open Hard-Stop Pin (B10: AN3-14 + 3/4\" Sleeve)",  "-6.00  [-0.236\"]",  "13.00  [0.512\"]"],
        ["H2", "90° Closed Hard-Stop Pin (B10: AN3-14 + 3/4\" Slv)", "-6.00  [-0.236\"]",  "91.00  [3.583\"]"],
        ["H3", "MS21919WCJ4 Adel Standoff (B7b: AN3-23, +Z Cable)",  "-11.00 [-0.433\"]",  "98.50  [3.878\"]"],
        ["H4", "Rear Fail-Safe Spring Anchor (B9b: AN3-17)",         "+34.00 [+1.339\"]",  "78.50  [3.091\"]"],
    ]
    draw_styled_table(ax, 0.49, 2.15, m4_w, m4_hdrs, m4_rows, row_h=0.255, header_h=0.24,
                      font_size=5.35, col_aligns=["center", "left", "center", "center"])

    # --- RIGHT CARD: M3 Shutter_LeftSidePlate (Simple Flat Ch1 Plate!) + DETAIL R ---
    _draw_part_card(ax, 6.24, 0.68, 4.38, 6.64, "M3", "SHUTTER_LEFTSIDEPLATE (CH1 FLAT)",
                    "QTY: 1  |  1/4\" 6061-T6  |  ALODINE 1200S")

    ax3 = fig.add_axes([0.585, 0.355, 0.365, 0.465])
    ax3.set_aspect("equal")
    ax3.axis("off")
    _draw_v8_m3_view(ax3)
    _dim_v(ax3, 0.0, 98.00, -14.5, 0.0, 0.0, "98.00 [3.858\"]", fs=5.2)
    _dim_v(ax3, 0.0, 32.00, -7.0, 0.0, 15.5, "32.00", fs=4.8)
    _dim_v(ax3, 32.00, 72.00, -7.0, 15.5, 15.5, "40.00", fs=4.8)
    _dim_h(ax3, 0.0, 25.40, 105.0, 98.0, 98.0, "25.40 [1.000\"]", fs=5.1)
    _dim_h(ax3, 6.40, 19.00, -7.5, 9.4, 9.4, "12.60", fs=4.8)
    _dim_v(ax3, 0.0, 9.40, 33.0, 25.4, 19.0, "9.40", fs=4.7, rot=0, text_dx=7.0)
    _dim_v(ax3, 88.60, 98.00, 33.0, 19.0, 25.4, "9.40", fs=4.7, rot=0, text_dx=7.0)
    _leader(ax3, (19.5, 72.0), (34.0, 56.0), "2X Ø0.3750\" H7\nREAMED BORES\n(Y = 15.50 FROM TOP\nTHK = 6.35 [1/4\"])", fs=4.6)
    ax3.set_xlim(-22, 74)
    ax3.set_ylim(-14, 113)

    # DETAIL R (3X) — Riveted Corner-Angle Cross-Section (M10 + B1 AN426AD4-9)
    ax4d = fig.add_axes([0.585, 0.092, 0.37, 0.23])
    ax4d.set_aspect("equal")
    ax4d.axis("off")
    pts_a = [(0, 0), (19.05, 0), (19.05, 3.175), (3.175, 3.175), (3.175, 19.05), (0, 19.05)]
    ax4d.add_patch(Polygon(pts_a, closed=True, facecolor="#BFD7F2", edgecolor=OBJ_COL, lw=1.1))
    ax4d.add_patch(Rectangle((3.175, 3.175), 6.35, 18.5, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    ax4d.add_patch(Rectangle((9.525, 3.175), 14.5, 6.35, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    r_poly1 = [(12.60 - 2.86, 9.525), (12.60 + 2.86, 9.525), (12.60 + 1.59, 8.45), (12.60 + 1.59, 0.0),
               (12.60 + 2.38, 0.0), (12.60 + 2.38, -1.60), (12.60 - 2.38, -1.60), (12.60 - 2.38, 0.0),
               (12.60 - 1.59, 0.0), (12.60 - 1.59, 8.45)]
    ax4d.add_patch(Polygon(r_poly1, closed=True, facecolor="#94A3B8", edgecolor=OBJ_COL, lw=0.8))
    r_poly2 = [(9.525, 12.575 - 2.86), (9.525, 12.575 + 2.86), (8.45, 12.575 + 1.59), (0.0, 12.575 + 1.59),
               (0.0, 12.575 + 2.38), (-1.60, 12.575 + 2.38), (-1.60, 12.575 - 2.38), (0.0, 12.575 - 2.38),
               (0.0, 12.575 - 1.59), (8.45, 12.575 - 1.59)]
    ax4d.add_patch(Polygon(r_poly2, closed=True, facecolor="#94A3B8", edgecolor=OBJ_COL, lw=0.8))
    _leader(ax4d, (12.60, 9.525), (18.5, 17.0), "100° FLUSH HEAD INSIDE\n(ZERO VANE PROTRUSION!)", fs=4.5)
    _leader(ax4d, (15.0, -1.0), (20.0, -1.5), "B1: AN426AD4-9\n(3/8\" GRIP, 1.5D SHOP HD)", fs=4.5)
    txt(ax4d, 15.0, -6.2, "DETAIL R (3X) — RIVETED CORNER JOINT (ALL 4 CORNERS)", color=NAVY, fontsize=5.0, fontweight="bold", ha="center")
    ax4d.set_xlim(-6, 46)
    ax4d.set_ylim(-8.5, 22.5)

    pdf.savefig(fig)
    plt.close(fig)


def _draw_capsule(ax, x1, y1, x2, y2, r1, r2, fill=PART_FILL):
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    ang0 = math.atan2(dy, dx)
    sin_a = max(-0.99, min(0.99, (r1 - r2) / d))
    alpha = math.acos(sin_a)
    pts = []
    for k in range(33):
        a = (ang0 - alpha) + (2 * alpha) * k / 32.0
        pts.append((x2 + r2 * math.cos(a), y2 + r2 * math.sin(a)))
    for k in range(33):
        a = (ang0 + alpha) + (2 * math.pi - 2 * alpha) * k / 32.0
        pts.append((x1 + r1 * math.cos(a), y1 + r1 * math.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=OBJ_COL, lw=1.15))


def _draw_dbore_2d(ax, cx, cy, rot_deg=45.0, scale=1.0):
    r, fz, db_r = 3.295 * scale, 1.825 * scale, 1.70 * scale
    yc = math.sqrt(max(0.01, r * r - fz * fz))
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def xform(px, py):
        return (cx + px * ca - py * sa, cy + px * sa + py * ca)

    ang_c = math.atan2(fz, yc)
    pts = [xform(r * math.cos((math.pi - ang_c) + (math.pi + 2 * ang_c) * k / 48.0),
                 r * math.sin((math.pi - ang_c) + (math.pi + 2 * ang_c) * k / 48.0)) for k in range(49)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    for sgn in (-1.0, 1.0):
        ax.add_patch(Circle(xform(sgn * (yc - 0.55 * scale), fz - 0.55 * scale), db_r, facecolor="white", edgecolor=OBJ_COL, lw=0.7))
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor="none"))
    for sgn in (-1.0, 1.0):
        ax.add_patch(Circle(xform(sgn * (yc - 0.55 * scale), fz - 0.55 * scale), db_r - 0.12 * scale, facecolor="white", edgecolor="none"))


def build_page_7_cranks_tiebar_dwg(pdf):
    """Page 7: Shop Engineering Drawings for M5, M6, M7 + 5X Enlarged 1/4" D-Bore Detail."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 7, 8,
        "MACHINED PART DRAWINGS — M5 (BELLCRANK), M6 (UPPER CRANK), M7 (TIE-BAR) & DETAIL D (1/4\" D-BORE)"
    )

    _draw_part_card(ax, 0.38, 4.10, 5.04, 3.22, "M5", "CRANK_ARM_BELLCRANK (SHAFT 1 @ Z=32)",
                    "QTY: 1  |  S1: 1/4\" [6.35] 6061-T6  |  ALODINE")
    ax5 = fig.add_axes([0.045, 0.50, 0.44, 0.315])
    ax5.set_aspect("equal")
    ax5.axis("off")
    _draw_capsule(ax5, 0.0, 0.0, -18.0, 0.0, 7.4, 5.4)
    _draw_capsule(ax5, 0.0, 0.0, +18.0, 0.0, 7.4, 5.4)
    ax5.add_patch(Circle((0.0, 0.0), 7.2, facecolor=PART_FILL, edgecolor="none"))
    ax5.plot([-26, 26], [0, 0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    _draw_dbore_2d(ax5, 0.0, 0.0, rot_deg=-45.0, scale=1.0)
    for hx in (-18.0, 18.0):
        ax5.add_patch(Circle((hx, 0.0), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax5, hx, 0.0, 3.4, lw=0.42)
    _crosshair(ax5, 0.0, 0.0, 4.8, lw=0.42)
    _dim_h(ax5, -18.0, 0.0, 11.5, 0.0, 0.0, "18.00", fs=5.1)
    _dim_h(ax5, 0.0, 18.0, 11.5, 0.0, 0.0, "18.00", fs=5.1)
    _dim_h(ax5, -23.4, 23.4, 17.5, 0.0, 0.0, "46.80 [1.843\"] OVERALL", fs=5.2)
    _dim_v(ax5, -7.4, 7.4, -30.5, 0.0, 0.0, "Ø14.80\n(R7.40)", fs=4.9, rot=0, text_dx=-4.0)
    _leader(ax5, (-18.0, -2.6), (-22.0, -12.5), "2X #9 DRILL (Ø4.98 / 0.196\")\nTHRU (AN3 PIVOTS B5a & B9b)", fs=4.8, ha="left")
    _leader(ax5, (23.4, 2.0), (24.5, 11.0), "2X R5.40", fs=4.8)
    _leader(ax5, (2.2, -2.5), (8.5, -11.5), "1/4\" D-BORE CLOCKED 45°\nSEE DETAIL D (5X)", fs=4.8)
    txt(ax5, 0.0, -17.5, "THICKNESS = 6.35 mm [0.250\"] FLAT 2.5D — ZERO EDGE-DRILLING!", color=SLATE,
        fontsize=4.9, fontweight="bold", ha="center")
    ax5.set_xlim(-39, 39)
    ax5.set_ylim(-20, 22)

    _draw_part_card(ax, 0.38, 0.68, 5.04, 3.28, "M6", "CRANK_ARM_UPPER (SHAFT 2 @ Z=72)",
                    "QTY: 1  |  S1: 1/4\" [6.35] 6061-T6  |  ALODINE")
    ax6 = fig.add_axes([0.045, 0.095, 0.44, 0.32])
    ax6.set_aspect("equal")
    ax6.axis("off")
    _draw_capsule(ax6, 0.0, 0.0, -18.0, 0.0, 7.4, 5.4)
    ax6.plot([-26, 12], [0, 0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    _draw_dbore_2d(ax6, 0.0, 0.0, rot_deg=-45.0, scale=1.0)
    ax6.add_patch(Circle((-18.0, 0.0), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    _crosshair(ax6, -18.0, 0.0, 3.4, lw=0.42)
    _crosshair(ax6, 0.0, 0.0, 4.8, lw=0.42)
    _dim_h(ax6, -18.0, 0.0, 11.5, 0.0, 0.0, "18.00 [0.709\"]", fs=5.1)
    _dim_h(ax6, -23.4, 7.4, 17.5, 0.0, 0.0, "30.80 [1.213\"] OVERALL", fs=5.2)
    _dim_v(ax6, -7.4, 7.4, 15.0, 0.0, 0.0, "R7.40\n(Ø14.80)", fs=4.9, rot=0, text_dx=6.5)
    _leader(ax6, (-18.0, -2.6), (-22.0, -12.0), "1X #9 DRILL (Ø4.98 / 0.196\")\nTHRU (AN3 TIE-BAR PIVOT B5a)", fs=4.8)
    _leader(ax6, (2.2, -2.5), (8.0, -11.5), "1/4\" D-BORE CLOCKED 45°\nSEE DETAIL D (5X)", fs=4.8)
    txt(ax6, -5.0, -17.5, "THICKNESS = 6.35 mm [0.250\"] FLAT 2.5D — ZERO EDGE-DRILLING!", color=SLATE,
        fontsize=4.9, fontweight="bold", ha="center")
    ax6.set_xlim(-34, 34)
    ax6.set_ylim(-20, 22)

    _draw_part_card(ax, 5.58, 4.10, 5.04, 3.22, "M7", "LINKAGE_TIEBAR (SWIVEL @ 62% -> 0 CLASH)",
                    "QTY: 1  |  S1 STEP: 1/8\" [3.18] 6061-T6")
    ax7 = fig.add_axes([0.515, 0.50, 0.44, 0.315])
    ax7.set_aspect("equal")
    ax7.axis("off")
    _draw_capsule(ax7, 0.0, 0.0, 40.0, 0.0, 5.4, 5.4)
    ax7.plot([-8, 48], [0, 0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    for hx in (0.0, 24.80, 40.0):
        ax7.add_patch(Circle((hx, 0.0), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax7, hx, 0.0, 3.4, lw=0.42)
    _dim_h(ax7, 0.0, 24.80, 10.5, 0.0, 0.0, "24.80 [0.976\"] (62%)", fs=5.0)
    _dim_h(ax7, 24.80, 40.0, 10.5, 0.0, 0.0, "15.20", fs=5.0)
    _dim_h(ax7, 0.0, 40.0, 16.5, 0.0, 0.0, "40.00 [1.575\"] PITCH", fs=5.1)
    _dim_h(ax7, -5.4, 45.4, -10.5, 0.0, 0.0, "50.80 [2.000\"] OVERALL", fs=5.1)
    _dim_v(ax7, -5.4, 5.4, -11.5, 0.0, 0.0, "10.80\n(2X R5.4)", fs=4.8, rot=0, text_dx=-4.8)
    _leader(ax7, (24.80, -2.6), (25.0, -17.0), "3X #9 DRILL (Ø4.98 / 0.196\") THRU\nCENTER HOLE = B6 CABLE SWIVEL (62% TOWARD SHAFT 2)", fs=4.7, ha="center")
    txt(ax7, 20.0, 21.5, "THICKNESS = 3.18 mm [0.125\"] (STEP-FACE FROM S1 1/4\" PLATE)", color=SLATE,
        fontsize=4.8, fontweight="bold", ha="center")
    ax7.set_xlim(-22, 54)
    ax7.set_ylim(-21, 24)

    _draw_part_card(ax, 5.58, 0.68, 5.04, 3.28, "D", "DETAIL D (5X) — 1/4\" D-BORE (M5 & M6)",
                    "Ø3.40 DOGBONES  |  +0.12 mm SLIP")
    axd = fig.add_axes([0.525, 0.095, 0.425, 0.315])
    axd.set_aspect("equal")
    axd.axis("off")
    axd.add_patch(Circle((0, 0), 7.4, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    _draw_dbore_2d(axd, 0.0, 0.0, rot_deg=0.0, scale=1.0)
    axd.plot([-9.5, 9.5], [0, 0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    axd.plot([0, 0], [-8.8, 8.8], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    axd.plot([-6.8, 6.8], [-6.8, 6.8], color="#2563EB", lw=0.75, ls="--")
    axd.add_patch(Arc((0, 0), 11.5, 11.5, angle=0, theta1=0, theta2=45, color="#2563EB", lw=0.7))
    txt(axd, 8.4, 1.6, "45° TO\nARM AXIS", color="#2563EB", fontsize=4.8, fontweight="bold", ha="left", va="center")
    _dim_v(axd, 0.0, 1.825, -10.5, 0.0, -2.5, "1.825\n[0.072\"]", fs=4.8, rot=0, text_dx=-4.2)
    _dim_h(axd, -3.295, 3.295, -9.8, 0.0, 0.0, "Ø6.59 [0.259\"] (+0.12 RAD)", fs=4.9)
    _leader(axd, (2.20, 1.28), (10.5, 6.2), "2X Ø3.40 mm (R1.70)\n1/8\" ENDMILL DOGBONES", fs=4.8)
    _leader(axd, (0.0, 1.825), (-11.5, 6.8), "D-FLAT (+0.10 SLIP)\nPARALLEL TO 0° VANE", fs=4.8, ha="right")
    txt(axd, 0.0, -13.0, "SLIPS SMOOTHLY ONTO 1/4\" 303 SS D-SHAFT (M9) ON ±0.003\" MR-1!", color=SLATE,
        fontsize=4.7, fontweight="bold", ha="center")
    axd.set_xlim(-22, 23)
    axd.set_ylim(-14.5, 10.5)

    pdf.savefig(fig)
    plt.close(fig)


def build_page_8_vanes_shafts_dwg(pdf):
    """Page 8: Shop Drawings for M8a/M8b (Split Drop-In Louver Blades, Qty 4) & M9 (Pivot_Shaft, Qty 2, 8.61" L)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 8, 8,
        "MACHINED PART DRAWINGS — M8a/M8b (SPLIT DROP-IN BLADES, QTY 4) & M9 (PIVOT_SHAFT, QTY 2 — 8.61\" L)"
    )

    _draw_part_card(ax, 0.38, 4.28, 10.24, 3.04, "M8", "SPLIT DROP-IN LOUVER BLADES (M8a CH1 x2 & M8b CH2 x2 — OFF-CENTER PIVOT!)",
                    "QTY: 4 TOTAL  |  STOCK: S2 (0.063\"x1.50\" 6061-T6)  |  ALODINE 1200S")
    ax8 = fig.add_axes([0.045, 0.525, 0.90, 0.295])
    ax8.set_aspect("equal")
    ax8.axis("off")

    W_v = 38.10
    y_piv_line = 22.60  # 22.60 mm from lower drop-in edge, 15.50 mm from upper flush edge!

    # Left: M8a (Ch1 Blade, Qty 2: 74.71 x 38.10 mm)
    L1 = 74.71
    ax8.add_patch(Rectangle((0, 0), L1, W_v, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax8.plot([-4, L1 + 4], [y_piv_line, y_piv_line], color=CL_COL, lw=0.45, ls=(0, (8, 2, 2, 2)))
    for hx in (18.00, L1 - 18.00):
        ax8.add_patch(Circle((hx, y_piv_line), 4.32 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax8, hx, y_piv_line, 3.5, lw=0.45)
    _dim_h(ax8, 0.0, L1, 51.5, W_v, W_v, "74.71 [2.941\"]  (M8a CH1 — QTY 2)", fs=5.2)
    _dim_h(ax8, 0.0, 18.00, 44.0, W_v, y_piv_line, "18.00", fs=4.7)
    _dim_h(ax8, 18.00, L1 - 18.00, 44.0, y_piv_line, y_piv_line, "38.71 PITCH", fs=4.8)
    _dim_h(ax8, L1 - 18.00, L1, 44.0, y_piv_line, W_v, "18.00", fs=4.7)
    _dim_v(ax8, 0.0, W_v, -12.0, 0.0, 0.0, "38.10\n[1.500\"]", fs=5.1, rot=0, text_dx=-8.5)

    # Right: M8b (Ch2 Blade, Qty 2: 62.00 x 38.10 mm)
    x2_0, L2 = 112.0, 62.00
    ax8.add_patch(Rectangle((x2_0, 0), L2, W_v, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax8.plot([x2_0 - 4, x2_0 + L2 + 4], [y_piv_line, y_piv_line], color=CL_COL, lw=0.45, ls=(0, (8, 2, 2, 2)))
    for hx in (x2_0 + 17.00, x2_0 + L2 - 17.00):
        ax8.add_patch(Circle((hx, y_piv_line), 4.32 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax8, hx, y_piv_line, 3.5, lw=0.45)
    _dim_h(ax8, x2_0, x2_0 + L2, 51.5, W_v, W_v, "62.00 [2.441\"]  (M8b CH2 — QTY 2)", fs=5.2)
    _dim_h(ax8, x2_0, x2_0 + 17.00, 44.0, W_v, y_piv_line, "17.00", fs=4.7)
    _dim_h(ax8, x2_0 + 17.00, x2_0 + L2 - 17.00, 44.0, y_piv_line, y_piv_line, "28.00", fs=4.8)
    _dim_h(ax8, x2_0 + L2 - 17.00, x2_0 + L2, 44.0, y_piv_line, W_v, "17.00", fs=4.7)
    _dim_v(ax8, y_piv_line, W_v, x2_0 + L2 + 9.0, x2_0 + L2, x2_0 + L2, "15.50 [0.610\"] UP", fs=4.8, rot=0, text_dx=14.5)
    _dim_v(ax8, 0.0, y_piv_line, x2_0 + L2 + 9.0, x2_0 + L2, x2_0 + L2, "22.60 [0.890\"] DROP", fs=4.8, rot=0, text_dx=15.5)

    _leader(ax8, (x2_0 + 17.0, y_piv_line - 2.3), (105.0, -9.5), "ALL 4 BLADES: 2X #18 DRILL (Ø4.32 / Ø0.170\") THRU (B3 #8-32 WIRE-LOCK SHCS)\nTHK = 1.60 mm [0.063\"]  |  MOUNT 15.50 mm SHORT EDGE UP (FLUSH W/ FRAME TOP)!", fs=4.85, ha="center")
    ax8.set_xlim(-28, 212)
    ax8.set_ylim(-18, 58)

    # --- BOTTOM CARD: M9 Pivot_Shaft (2x Identical, 218.73 mm / 8.611" L, 4x #18 Holes!) ---
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.46, "M9", "PIVOT_SHAFT (BOTH SHAFTS 100% IDENTICAL — CONTINUOUS D-FLAT + 4X #18 HOLES)",
                    "QTY: 2  |  STOCK: S3 (1/4\" 303 SS ROD)  |  PASSIVATED")
    ax9 = fig.add_axes([0.045, 0.095, 0.72, 0.34])
    ax9.set_aspect("equal")
    ax9.axis("off")
    L_s = 218.73
    holes_s = [36.08, 74.79, 116.79, 144.79]  # exact from left (Ch1) end sh_x0 = -17.29 mm!
    y_top0, y_fr0, d_vis = 22.0, -8.0, 8.0
    ax9.add_patch(Rectangle((0, y_top0), L_s, d_vis, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    ax9.plot([0, L_s], [y_top0 + 1.2, y_top0 + 1.2], color=SLATE, lw=0.6)
    ax9.plot([0, L_s], [y_top0 + d_vis - 1.2, y_top0 + d_vis - 1.2], color=SLATE, lw=0.6)
    ax9.plot([-5, L_s + 5], [y_top0 + d_vis / 2.0, y_top0 + d_vis / 2.0], color=CL_COL, lw=0.45, ls=(0, (8, 2, 2, 2)))
    for hx in holes_s:
        ax9.add_patch(Circle((hx, y_top0 + d_vis / 2.0), 2.30, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax9, hx, y_top0 + d_vis / 2.0, 3.6, lw=0.42)

    ax9.add_patch(Rectangle((0, y_fr0), L_s, d_vis * (4.90 / 6.35), facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    ax9.plot([0, L_s], [y_fr0 + d_vis, y_fr0 + d_vis], color=MUTED, lw=0.55, ls=":")
    for hx in holes_s:
        ax9.plot([hx - 2.16, hx - 2.16], [y_fr0, y_fr0 + d_vis * (4.90 / 6.35)], color=OBJ_COL, lw=0.7, ls="--")
        ax9.plot([hx + 2.16, hx + 2.16], [y_fr0, y_fr0 + d_vis * (4.90 / 6.35)], color=OBJ_COL, lw=0.7, ls="--")
        ax9.plot([hx, hx], [y_fr0 - 2.5, y_fr0 + d_vis + 2.5], color=CL_COL, lw=0.42, ls=(0, (5, 2, 1.5, 2)))

    _dim_h(ax9, 0.0, L_s, 49.0, y_top0 + d_vis, y_top0 + d_vis, "218.73 [8.611\"] OVERALL (2X FROM ONE 24\" ROD S3 -> 6.8\" SPARE!)", fs=5.15)
    _dim_h(ax9, 0.0, holes_s[0], 39.0, y_top0 + d_vis, y_top0 + d_vis, "36.08", fs=4.7)
    _dim_h(ax9, holes_s[0], holes_s[1], 39.0, y_top0 + d_vis, y_top0 + d_vis, "38.71 (Ch1)", fs=4.7)
    _dim_h(ax9, holes_s[1], holes_s[2], 39.0, y_top0 + d_vis, y_top0 + d_vis, "42.00 (Div1)", fs=4.7)
    _dim_h(ax9, holes_s[2], holes_s[3], 39.0, y_top0 + d_vis, y_top0 + d_vis, "28.00", fs=4.7)
    _dim_h(ax9, holes_s[3], L_s, 39.0, y_top0 + d_vis, y_top0 + d_vis, "73.94 (CH3 CRANK END)", fs=4.7)
    _leader(ax9, (holes_s[1], y_top0 + 1.5), (105.0, 12.0), "4X #18 DRILL (Ø4.32 / 0.170\") THRU PERPENDICULAR TO CONTINUOUS FLAT", fs=4.75)
    _leader(ax9, (20.0, y_fr0 + d_vis * (4.90 / 6.35)), (44.0, -17.5), "CONTINUOUS 1.45 ±0.05 mm [0.057\" ±0.002\"] SKIM FLAT ALONG FULL LENGTH (SEE SECTION A-A)", fs=4.75)
    txt(ax9, -11.0, y_top0 + d_vis / 2.0, "TOP\nVIEW", color=SLATE, fontsize=4.8, fontweight="bold", ha="center", va="center")
    txt(ax9, -11.0, y_fr0 + d_vis / 2.0, "SIDE\nVIEW", color=SLATE, fontsize=4.8, fontweight="bold", ha="center", va="center")
    ax9.set_xlim(-21, 228)
    ax9.set_ylim(-23, 55)

    ax9s = fig.add_axes([0.77, 0.105, 0.19, 0.32])
    ax9s.set_aspect("equal")
    ax9s.axis("off")
    r_s, fz_s = 3.175, 1.725
    yc_s = math.sqrt(r_s * r_s - fz_s * fz_s)
    ang_s = math.atan2(fz_s, yc_s)
    pts_s = [(r_s * math.cos((math.pi - ang_s) + (math.pi + 2 * ang_s) * k / 48.0),
              r_s * math.sin((math.pi - ang_s) + (math.pi + 2 * ang_s) * k / 48.0)) for k in range(49)]
    ax9s.add_patch(Polygon(pts_s, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.2))
    ax9s.add_patch(Arc((0, 0), 2 * r_s, 2 * r_s, angle=0, theta1=math.degrees(ang_s), theta2=180 - math.degrees(ang_s),
                       color=MUTED, lw=0.75, ls=":"))
    ax9s.plot([-2.16, -2.16], [-r_s + 0.7, fz_s], color=OBJ_COL, lw=0.75, ls="--")
    ax9s.plot([+2.16, +2.16], [-r_s + 0.7, fz_s], color=OBJ_COL, lw=0.75, ls="--")
    _crosshair(ax9s, 0.0, 0.0, 3.6, lw=0.45)
    _dim_v(ax9s, -r_s, fz_s, -5.2, 0.0, -yc_s, "4.90\n[0.193\"]", fs=4.9, rot=0, text_dx=-2.4)
    _dim_v(ax9s, fz_s, r_s, 5.2, yc_s, 0.0, "1.45\n[0.057\"]", fs=4.9, rot=0, text_dx=2.4)
    _dim_h(ax9s, -r_s, r_s, -5.6, 0.0, 0.0, "Ø6.35 [0.250\"]", fs=5.0)
    txt(ax9s, 0.0, 5.4, "SECTION A-A (5X)", color=NAVY, fontsize=5.3, fontweight="bold", ha="center")
    txt(ax9s, 0.0, -9.2, "FLAT CENTER OFFSET\n= 1.725 mm [0.068\"]", color=SLATE, fontsize=4.6, ha="center")
    ax9s.set_xlim(-9.8, 9.8)
    ax9s.set_ylim(-11.2, 6.8)

    pdf.savefig(fig)
    plt.close(fig)


def main():
    with PdfPages(OUT_PDF) as pdf:
        d = pdf.infodict()
        d["Title"] = "1977 Piper Turbo Arrow III (TSIO-360) Oil Cooler Restrictor — Rev V8 2-Chamber Drop-In & Verified BOM"
        d["Author"] = "Antigravity CAD Engineering"
        build_page_1_exploded(pdf)
        build_page_2_details(pdf)
        build_page_3_mr1_cnc(pdf)
        build_page_4_bom(pdf)
        build_page_5_rails_angle_dwg(pdf)
        build_page_6_sideplates_dwg(pdf)
        build_page_7_cranks_tiebar_dwg(pdf)
        build_page_8_vanes_shafts_dwg(pdf)
    print(f"Generated Rev V8 8-page PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
