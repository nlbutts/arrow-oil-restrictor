"""
Generate a 4-Page Production Engineering Drawing, MR-1 CNC Fabrication & BOM
PDF Package for the 1977 Piper Turbo Arrow III (PA-28R-201T, Continental TSIO-360)
V3 Low-Profile 3-Vane Cable-Actuated Oil Cooler Airflow Restrictor.

Output:
  /home/nlbutts/projects/Arrow/oil-cooler/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf
"""

import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from PIL import Image

VIEWS_DIR = "/home/nlbutts/.gemini/antigravity/brain/2b7347f9-d630-45b5-8a95-983f59688ee9/scratch/pdf_views"
OUT_PDF = "/home/nlbutts/projects/Arrow/oil-cooler/Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf"

NAVY = "#142234"
SLATE = "#2E4057"
LIGHT_BG = "#F4F7FA"
BORDER = "#CBD5E1"
TEXT = "#1E293B"
MUTED = "#475569"
GOLD = "#B7791F"
RED = "#C53030"


def txt(ax, x, y, s, **kw):
    """Wrapper around ax.text with parse_math=False so '$' never triggers LaTeX italics."""
    kw.setdefault("parse_math", False)
    return ax.text(x, y, s, **kw)


def draw_wrapped_blocks(ax, x, y_top, max_chars, blocks, hdr_size=6.3, body_size=5.8,
                        hdr_step=0.125, line_step=0.115, block_gap=0.055, hdr_color=NAVY, indent=0.06):
    """Render titled paragraphs with guaranteed wrapping and clean vertical spacing."""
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
    txt(ax, 0.45, 7.96, "1977 PIPER TURBO ARROW III (PA-28R-201T / TSIO-360)  —  OIL COOLER AIRFLOW RESTRICTOR (REV V3)",
        color="white", fontsize=10.5, fontweight="bold", va="center")
    txt(ax, 10.55, 7.96, f"SHEET {sheet_num} OF {total_sheets}",
        color="#93C5FD", fontsize=9.5, fontweight="bold", va="center", ha="right")
    txt(ax, 0.45, 7.56, sheet_title, color=NAVY, fontsize=9.5, fontweight="bold", va="center")
    ax.plot([0.30, 10.70], [7.43, 7.43], color=BORDER, linewidth=0.8)

    ax.plot([0.30, 10.70], [0.58, 0.58], color=NAVY, linewidth=0.9)
    txt(ax, 0.42, 0.44, "DESIGN: 3-Vane Low-Profile Louver (91.35 mm H x 28.0 mm D)  |  CNC: Langmuir MR-1 (2.5D Flat XY)  |  PROTOTYPE: 3D Print Fit-Up STLs",
        color=MUTED, fontsize=6.7, va="center")
    txt(ax, 10.58, 0.44, "UNITS: mm [in]  |  NOTE: FAA Approval Req'd for Certified Flight",
        color=RED, fontsize=6.7, fontweight="bold", va="center", ha="right")
    return ax


def draw_styled_table(ax, x, y_top, col_widths, headers, rows, row_h=0.22, header_h=0.25, font_size=6.2, col_aligns=None):
    total_w = sum(col_widths)
    if col_aligns is None:
        col_aligns = ["left"] * len(headers)

    ax.add_patch(Rectangle((x, y_top - header_h), total_w, header_h, facecolor=NAVY, edgecolor=NAVY, linewidth=0.6))
    cx = x
    for hdr, w, al in zip(headers, col_widths, col_aligns):
        tx = cx + 0.05 if al == "left" else (cx + w / 2.0 if al == "center" else cx + w - 0.05)
        txt(ax, tx, y_top - header_h / 2.0, hdr, color="white", fontsize=font_size + 0.3, fontweight="bold", va="center", ha=al)
        cx += w

    cy = y_top - header_h
    for r_idx, rdata in enumerate(rows):
        bg = "#FFFFFF" if r_idx % 2 == 0 else LIGHT_BG
        ax.add_patch(Rectangle((x, cy - row_h), total_w, row_h, facecolor=bg, edgecolor=BORDER, linewidth=0.4))
        cx = x
        for val, w, al in zip(rdata, col_widths, col_aligns):
            tx = cx + 0.05 if al == "left" else (cx + w / 2.0 if al == "center" else cx + w - 0.05)
            fw = "bold" if (al == "center" and len(str(val)) <= 3) else "normal"
            txt(ax, tx, cy - row_h / 2.0, str(val), color=TEXT, fontsize=font_size, fontweight=fw, va="center", ha=al, linespacing=1.18)
            cx += w
        cy -= row_h

    cx = x
    for w in col_widths[:-1]:
        cx += w
        ax.plot([cx, cx], [cy, y_top - header_h], color=BORDER, linewidth=0.4)
    ax.add_patch(Rectangle((x, cy), total_w, y_top - cy, fill=False, edgecolor=NAVY, linewidth=0.8))
    return cy


def build_page_1_exploded(pdf):
    """Page 1: Full Exploded Assembly Drawing with 19 Numbered Callout Balloons & Parts Key."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 1, 4,
        "EXPLODED ASSEMBLY DRAWING — PARTS, FASTENERS, SPRINGS, BUSHINGS & PTFE CABLE CLAMP CALLOUTS"
    )

    img = Image.open(os.path.join(VIEWS_DIR, "fig_exploded.png"))
    ax_img = fig.add_axes([0.04, 0.295, 0.92, 0.565])
    ax_img.imshow(img)
    ax_img.set_xlim(0, 1800)
    ax_img.set_ylim(1100, 0)
    ax_img.axis("off")

    balloons = [
        (1,  (1150, 175), (1100,  50)),  # TopRail
        (2,  (1180, 815), (1180, 995)),  # BottomRail
        (3,  ( 675, 455), ( 650, 225)),  # LeftSidePlate
        (4,  (1600, 235), (1585,  70)),  # RightSidePlate
        (5,  (1445, 195), (1415,  60)),  # #6-32 Corner SHCS + MS21042-06 Locknuts
        (6,  ( 760, 690), ( 700, 965)),  # Bronze Flanged Bushings + Thrust Washers
        (7,  (1450, 635), (1640, 665)),  # Flat Louver Vanes (1.00 x 0.063")
        (8,  ( 835, 462), ( 790, 155)),  # 3/16" 304 SS Pivot Shafts w/ Milled Flat (clear of TopRail!)
        (9,  (1485, 575), (1685, 555)),  # 3/32" MS20426 Flush SS Rivets (9x)
        (10, (1730, 260), (1745, 115)),  # AN960-10L Washers + MS24665-132 Cotter Pins
        (11, ( 555, 515), ( 540, 315)),  # Crank Arms (1/4" Pinch-Clamp, 3x)
        (12, ( 375, 735), ( 355, 950)),  # Master Bellcrank (1/4" Pinch-Clamp)
        (13, ( 435, 595), ( 435, 375)),  # Linkage Tie-Bar (1/8" 6061-T6)
        (14, ( 305, 620), ( 315, 410)),  # AN3 Clevis Pins + ACS Wire Swivel
        (15, ( 155, 620), (  55, 785)),  # PTFE-Lined Bowden Control Cable
        (16, ( 195, 560), ( 220, 335)),  # 302 SS Loop-End Fail-Safe Extension Spring
        (17, ( 115, 535), (  85, 335)),  # #8-32 Spring Standoff Bolt, Spacer & Locknuts
        (18, ( 225, 710), ( 175, 925)),  # 2-Piece Split PTFE Cable Clamp + #8-32 Bolts
        (19, ( 565, 685), ( 535, 955)),  # #4-40 Tangent Pinch-Clamp Screws & Locknuts
    ]

    for num, (tx, ty), (bx, by) in balloons:
        ax_img.annotate(
            str(num),
            xy=(tx, ty),
            xytext=(bx, by),
            ha="center",
            va="center",
            fontsize=8.0,
            fontweight="bold",
            color="white",
            bbox=dict(boxstyle="circle,pad=0.25", facecolor=NAVY, edgecolor="#60A5FA", linewidth=1.0),
            arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", color=SLATE, lw=0.85, shrinkA=6, shrinkB=2),
        )

    legend_items = [
        ("1",  "Shutter_TopRail (1/4\" 6061-T6, 1x)"),
        ("2",  "Shutter_BottomRail w/ 3 Ears (1/4\" 6061-T6, 1x)"),
        ("3",  "Shutter_LeftSidePlate w/ Wing (1/4\" 6061-T6, 1x)"),
        ("4",  "Shutter_RightSidePlate (1/4\" 6061-T6, 1x)"),
        ("5",  "#6-32 x 3/4\" SS SHCS + MS21042-06 Locknut (4x)"),
        ("6",  "SAE 841 Bronze Bushings (6x) + Thrust Washers (3x)"),
        ("7",  "Flat Louver Vanes (1.00\" x 0.063\" Al/SS, 3x)"),
        ("8",  "3/16\" 304 SS Pivot Shafts w/ Milled Flat (3x)"),
        ("9",  "3/32\" MS20426 Flush SS Solid Rivets (9x)"),
        ("10", "AN960-10L Washer + MS24665-132 Cotter Pin (3x)"),
        ("11", "Crank_Arm Pinch-Clamp Hub (1/4\" 6061-T6, 3x)"),
        ("12", "Master_Bellcrank Pinch-Clamp (1/4\" 6061-T6, 1x)"),
        ("13", "Linkage_TieBar (1/8\" 6061-T6 / 304 SS, 1x)"),
        ("14", "AN3 Clevis Pins (3x) + ACS Wire Swivel (1x)"),
        ("15", "PTFE-Lined Bowden Control Cable (3/16\"-1/4\" OD)"),
        ("16", "302 SS Loop-End Fail-Safe Extension Spring (1x)"),
        ("17", "#8-32 SS SHCS + 3/8\" Standoff + Washers/Nuts (2x)"),
        ("18", "2-Pc Split PTFE Cable Clamp (3/4\" Al) + #8-32 (2x)"),
        ("19", "#4-40 SS Tangent Pinch Screws + MS21042-04 (4x)"),
    ]

    ax.add_patch(Rectangle((0.38, 0.66), 10.24, 1.80, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.8))
    ax.add_patch(Rectangle((0.38, 2.24), 10.24, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, 2.35, "EXPLODED ASSEMBLY BALLOON KEY  (See Sheet 3 for MR-1 Feedstock Sizes & Sheet 4 for Full Vendor BOM)",
        color="white", fontsize=7.5, fontweight="bold", va="center")

    per_col = 7
    col_xs = [0.48, 3.88, 7.28]
    for idx, (num, desc) in enumerate(legend_items):
        c, r = idx // per_col, idx % per_col
        lx, ly = col_xs[c], 2.10 - r * 0.22
        txt(ax, lx + 0.12, ly, num, color="white", fontsize=6.4, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="circle,pad=0.18", facecolor=NAVY, edgecolor="none"))
        txt(ax, lx + 0.30, ly, desc, color=TEXT, fontsize=6.7, va="center")

    pdf.savefig(fig)
    plt.close(fig)


def build_page_2_details(pdf):
    """Page 2: Assembled Installation Views + Engineering Retention & COTS Answers."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 2, 4,
        "MOUNTED INSTALLATION, RETENTION MECHANICS, ACTUATOR DETAIL & COTS EVALUATION"
    )

    panels = [
        ("fig_iso_mounted.png",  [0.038, 0.565, 0.308, 0.285], "A. MOUNTED FRONT 3/4 VIEW (ON TSIO-360 COOLER)"),
        ("fig_left_detail.png",  [0.360, 0.565, 0.302, 0.285], "B. LEFT ACTUATOR (PINCH CLAMPS, SPRING & PTFE CLAMP)"),
        ("fig_right_detail.png", [0.676, 0.565, 0.286, 0.285], "C. RIGHT SIDE (COTTER PINS + 13.65 mm HEADROOM)"),
    ]
    for fname, rect, title in panels:
        im = Image.open(os.path.join(VIEWS_DIR, fname))
        pax = fig.add_axes(rect)
        pax.imshow(im)
        pax.axis("off")
        bx, by, bw, bh = rect[0] * 11.0, rect[1] * 8.5, rect[2] * 11.0, rect[3] * 8.5
        ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, edgecolor=BORDER, linewidth=0.8))
        ax.add_patch(Rectangle((bx, by + bh), bw, 0.21, facecolor=SLATE, edgecolor="none"))
        txt(ax, bx + 0.06, by + bh + 0.105, title, color="white", fontsize=6.3, fontweight="bold", va="center")

    # Bottom-Left: Top Orthographic View
    im_top = Image.open(os.path.join(VIEWS_DIR, "fig_top_view.png"))
    tax = fig.add_axes([0.038, 0.088, 0.405, 0.425])
    tax.imshow(im_top)
    tax.axis("off")
    ax.add_patch(Rectangle((0.418, 0.72), 4.46, 3.64, fill=False, edgecolor=BORDER, linewidth=0.8))
    ax.add_patch(Rectangle((0.418, 4.36), 4.46, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 0.48, 4.47, "D. TOP VIEW — HORIZONTAL CAPTIVE-NUT FRAME JOINTS & ACTUATOR STACK",
        color="white", fontsize=6.4, fontweight="bold", va="center")

    # Bottom-Right: Mechanical Retention Q&A Box (tall 3.86 in box -> plenty of margin!)
    qx, qy, qw, qh = 5.02, 0.72, 5.58, 3.86
    ax.add_patch(Rectangle((qx, qy), qw, qh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((qx, qy + qh - 0.22), qw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, qx + 0.10, qy + qh - 0.11, "MECHANICAL RETENTION & FABRICATION SPECIFICATION (ANSWERS TO DESIGN REVIEW)",
        color="white", fontsize=6.8, fontweight="bold", va="center")

    qa_blocks = [
        ("1. Pivot Shaft Axial Retention (Zero Lathe Required):",
         "Right end: AN960-10L thin SS washer + MS24665-132 (1/16\" x 1/2\") SS cotter pin through a 5/64\" cross-hole (<5 mm past right plate, clear of red ignition leads). Left end: SAE 841 bronze thrust washer backed by keyed pinch-clamp crank hub."),
        ("2. Crank Arms & Master Bellcrank Retention:",
         "Machined from 1/4\" 6061-T6 with a split pinch-clamp ear tightened by a #4-40 SS SHCS + MS21042-04 all-metal locknut. The screw passes tangentially through a 0.8 mm keyway notch milled in the 3/16\" SS shaft — cannot slip rotationally or walk axially."),
        ("3. Fail-Safe Loop-End Return Spring Mounting:",
         "Uses a COTS 302 SS crossover-loop extension spring slipped over #8-32 SS bolts (rear: #8-32 SHCS + 3/8\" Al standoff + washers + MS21042-08 nut on LeftSidePlate; front: #8-32 SHCS + washers + MS21042-08 on Master_Bellcrank)."),
        ("4. PTFE-Lined Bowden Control Cable Clamping:",
         "2-piece CNC split saddle block (Base + Cap) clamps 360 deg around the 1/4\" PTFE-lined steel conduit with a 0.8 mm crush-relief gap via 2x #8-32 SHCS + MS21042-08 locknuts (zero liner pinch!). Inner wire terminates in an ACS A-1250 wire swivel."),
        ("5. Louver Vane Fabrication & Securing:",
         "Cut from flat 1.00\" x 0.063\" 6061-T6 or 304 SS bar stock (zero 3D milling!). Each blade sits on a 0.8 mm flat milled along its 3/16\" SS shaft and is riveted with 3x 3/32\" MS20426 flush SS solid rivets (zero fragile tapping in stainless)."),
        ("6. Are COTS Adjustable Louvers Available?:",
         "No bolt-on COTS shutter fits the 8.3\" x 3.4\" TSIO-360 3-chamber front baffle. Anti-Splat Aero's shutter fits square Lycoming RV coolers; Airflow Systems' butterfly requires 4\" SCAT ducting. Custom MR-1 CNC shutter + COTS McFarlane/ACS cable is optimal."),
    ]

    draw_wrapped_blocks(
        ax, qx + 0.10, qy + qh - 0.30, max_chars=96, blocks=qa_blocks,
        hdr_size=6.35, body_size=5.85, hdr_step=0.132, line_step=0.118, block_gap=0.075, indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_3_mr1_cnc(pdf):
    """Page 3: Langmuir MR-1 CNC Feedstock Sizes, Thicknesses, Setups & 3D-Print Fit-Up Guide."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 3, 4,
        "LANGMUIR MR-1 CNC FEEDSTOCK SPECIFICATION, METAL THICKNESSES & MACHINING GUIDE"
    )

    txt(ax, 0.40, 7.25, "1. CUSTOM MACHINED PARTS — EXACT METAL THICKNESS, ALLOY, RAW FEEDSTOCK & MR-1 SETUPS",
        color=NAVY, fontsize=8.2, fontweight="bold", va="center")

    headers = ["Item", "Part Name", "Qty", "Finished Size (mm / in)", "Material & Thickness", "Raw Feedstock Order", "MR-1 CNC Operations & Tools"]
    widths = [0.38, 1.48, 0.34, 1.78, 1.48, 1.68, 3.06]
    aligns = ["center", "left", "center", "left", "left", "left", "left"]

    cnc_rows = [
        ["1",  "Shutter_TopRail",          "1", "224.3 x 28.0 x 6.35 mm\n(8.83\" x 1.10\" x 0.250\")", "6061-T6 Aluminum\n1/4\" (0.250\") Plate", "1/4\" x 12\" x 12\" Plate\n(nested master sheet)", "1 flat XY setup: 1/4\" profile, 1/8\" endmill\ntenons & captive-nut T-slots."],
        ["2",  "Shutter_BottomRail",       "1", "224.3 x 60.0 x 6.35 mm\n(8.83\" x 2.36\" x 0.250\")", "6061-T6 Aluminum\n1/4\" (0.250\") Plate", "1/4\" x 12\" x 12\" Plate\n(nested master sheet)", "1 flat XY setup: 1/4\" step-pocket ears to\n3/32\", 1/8\" T-slots & baffle mount slots."],
        ["3",  "Shutter_LeftSidePlate",    "1", "91.35 x 63.5 x 6.35 mm\n(3.60\" x 2.50\" x 0.250\")", "6061-T6 Aluminum\n1/4\" (0.250\") Plate", "1/4\" x 12\" x 12\" Plate\n(nested master sheet)", "1 flat XY setup: 1/8\" mortises, 5/16\"\nreamed bushing bores, Ø5.9 mm cbores."],
        ["4",  "Shutter_RightSidePlate",   "1", "91.35 x 28.0 x 6.35 mm\n(3.60\" x 1.10\" x 0.250\")", "6061-T6 Aluminum\n1/4\" (0.250\") Plate", "1/4\" x 12\" x 12\" Plate\n(nested master sheet)", "1 flat XY setup: 1/8\" mortises, 5/16\"\nreamed bushing bores, Ø5.9 mm cbores."],
        ["7",  "Louver_Vane_Flat",         "3", "208.4 x 25.4 x 1.60 mm\n(8.20\" x 1.00\" x 0.063\")", "6061-T6 Al or 304 SS\n1/16\" (0.063\") Bar", "0.063\" x 1.00\" x 36\"\nFlat Bar (ZERO 3D!)", "Cut to 8.20\" length; spot & drill 3x 3/32\"\n(#40) rivet holes + 100° flush countersink."],
        ["8",  "Pivot_Shaft (3/16\" Rod)",  "3", "Ø4.76 x 237 / 248 mm\n(Ø0.1875\" x 9.3\"/9.8\")",   "304 Stainless Steel\n3/16\" Ground Rod",    "3/16\" Dia x 36\" Long\n304 SS Precision Rod", "Vise flat-op: mill 0.8 mm flat along 8.20\",\nkeyway notch, 3x rivet & 1x cotter hole."],
        ["11", "Crank_Arm (Pinch Hub)",    "3", "27.1 x 12.0 x 6.35 mm\n(1.07\" x 0.47\" x 0.250\")", "6061-T6 Aluminum\n1/4\" (0.250\") Plate", "1/4\" x 12\" x 12\" Plate\n(nested master sheet)", "Flat XY: bore 3/16\" & 1/16\" pinch slot;\nvise side-op: drill #4-40 pinch hole."],
        ["12", "Master_Bellcrank",         "1", "45.0 x 15.8 x 6.35 mm\n(1.77\" x 0.62\" x 0.250\")", "6061-T6 Aluminum\n1/4\" (0.250\") Plate", "1/4\" x 12\" x 12\" Plate\n(nested master sheet)", "Flat XY: bore 3/16\", #8-32 spring hole &\n1/16\" slot; side-op: #4-40 pinch hole."],
        ["13", "Linkage_TieBar",           "1", "61.6 x 9.2 x 3.18 mm\n(2.43\" x 0.36\" x 0.125\")", "6061-T6 Al or 304 SS\n1/8\" (0.125\") Bar", "1/8\" x 1.00\" x 12\"\nFlat Bar (Al or SS)",  "1 flat XY setup: 1/8\" profile + 3x reamed\n3/16\" clevis bores @ 26.22 mm pitch."],
        ["18", "Cable_Clamp (Base + Cap)", "2", "Base: 14.3x16x26 mm\nCap:  8.1x16x26 mm",            "6061-T6 Aluminum\n3/4\" (0.750\") Bar", "3/4\" x 1.00\" x 6\"\n6061-T6 Rect. Bar",   "Drill Ø1/4\" conduit bore across clamped\npair w/ 0.8 mm shim; drill 2x #8-32 holes."],
    ]

    cy = draw_styled_table(ax, 0.40, 7.10, widths, headers, cnc_rows, row_h=0.33, header_h=0.26, font_size=5.9, col_aligns=aligns)

    # Bottom Two Shop Cards (y = 0.68 .. cy - 0.12 -> ~2.74 in tall!)
    card_y = 0.68
    card_h = cy - card_y - 0.12

    # Left Card: Consolidated Raw Metal Shopping List
    ax.add_patch(Rectangle((0.40, card_y), 4.98, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, card_y + card_h - 0.22), 4.98, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, card_y + card_h - 0.11, "CONSOLIDATED RAW METAL STOCK LIST  (ONLY 5 STOCK PIECES TO BUY!)",
        color="white", fontsize=6.8, fontweight="bold", va="center")

    stock_blocks = [
        ("1.  1/4\" (0.250\") 6061-T6 Aluminum Plate — 12\" x 12\" (~$35):",
         "Cuts ALL 4 frame plates (TopRail, BottomRail, Left/RightSidePlates) + 3x Crank_Arms + Master_Bellcrank nested on a SINGLE flat sheet on the MR-1!"),
        ("2.  1/16\" (0.063\") x 1.00\" Wide 6061-T6 (or 304 SS) Flat Bar — 36\" (~$12):",
         "Cuts all 3 flat throttle-body louver vanes (8.20\" each) with ~11\" spare — zero 3D contouring."),
        ("3.  1/8\" (0.125\") x 1.00\" Wide 6061-T6 (or 304 SS) Flat Bar — 12\" (~$7):",
         "Cuts Linkage_TieBar plus spare linkage blanks."),
        ("4.  3/4\" x 1.00\" 6061-T6 Aluminum Bar — 6\" Long (~$9):",
         "Cuts 2-piece Split PTFE Cable Clamp Base + Cap."),
        ("5.  3/16\" (0.1875\") Precision-Ground 304 SS Rod — 36\" Long (~$14):",
         "Cuts all 3 pivot shafts (9.3\" + 9.8\" + 9.3\" = 28.4\") with spare."),
    ]
    draw_wrapped_blocks(
        ax, 0.50, card_y + card_h - 0.30, max_chars=82, blocks=stock_blocks,
        hdr_size=6.2, body_size=5.8, hdr_step=0.13, line_step=0.115, block_gap=0.09, indent=0.10
    )

    # Right Card: MR-1 Machining Tips & 3D-Print Fit-Up Workflow
    ax.add_patch(Rectangle((5.54, card_y), 5.06, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((5.54, card_y + card_h - 0.22), 5.06, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 5.64, card_y + card_h - 0.11, "MR-1 MACHINING TIPS & BAMBU P1S 3D-PRINT FIT-UP WORKFLOW",
        color="white", fontsize=6.8, fontweight="bold", va="center")

    tips_blocks = [
        ("1. Zero Edge-Tapping / Zero Gantry-Height Issues:",
         "All 4 frame parts lie 100% flat in XY (<0.25\" Z). Use a 1/4\" 3-flute ZrN endmill for profiling & step pockets, 1/8\" endmill for mortise/tenon & captive-nut slots (add 0.065\" corner dogbones in CAM), and a 5/16\" chucking reamer for press-fit bronze bushings."),
        ("2. Machining the 3/16\" 304 SS Pivot Shafts Cleanly:",
         "Clamp each rod in a V-block or soft-jaw step. Mill the 0.8 mm flat with a 1/4\" coated carbide endmill (flood coolant, ~120 SFM). Spot-drill before drilling 3/32\" (#40) rivet holes & 5/64\" cotter holes with cobalt bits."),
        ("3. Split PTFE Cable Clamp Drilling Trick:",
         "Place a 0.030\" (0.8 mm) feeler shim between Base & Cap, bolt together with 2x #8-32 screws, then drill/ream the Ø1/4\" (or Ø3/16\" for ACS A-740) conduit bore straight down the split line. Remove shim -> perfect 360° non-crushing clamp."),
        ("4. 3D-Print Fit-Up First (stl_3d_print/ Folder):",
         "All 10 bed-oriented STLs print flat with zero supports on a P1S. Assemble with 3/16\" rod & #6-32/#4-40/#8-32 screws to verify nose-bowl clearance (28 mm fwd, 13.65 mm headroom) and bottom baffle hole alignment before cutting aluminum."),
    ]
    draw_wrapped_blocks(
        ax, 5.64, card_y + card_h - 0.30, max_chars=84, blocks=tips_blocks,
        hdr_size=6.2, body_size=5.75, hdr_step=0.125, line_step=0.112, block_gap=0.075, indent=0.08
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_4_bom(pdf):
    """Page 4: Complete Bill of Materials (BOM), Vendor Part Numbers & Purchasing Guide."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 4, 4,
        "COMPLETE BILL OF MATERIALS (BOM), FASTENER SPECS & VERIFIED PURCHASING SOURCES"
    )

    txt(ax, 0.40, 7.26, "COMPLETE HARDWARE, SPRING, CABLE & METAL FEEDSTOCK BOM  (ALL-METAL HIGH-TEMP TURBO ENGINE BAY SPEC)",
        color=NAVY, fontsize=8.0, fontweight="bold", va="center")

    headers = ["Item", "Component / Hardware Description", "Spec / Size", "Qty", "Recommended Vendor & Part Series", "Est. Cost"]
    widths = [0.38, 2.55, 2.15, 0.38, 3.84, 0.90]
    aligns = ["center", "left", "left", "center", "left", "right"]

    bom_rows = [
        ["M1", "6061-T6 Aluminum Plate (Frame + 4 Arms)",     "0.250\" (1/4\") x 12\" x 12\"",          "1",  "OnlineMetals / McMaster 8975K214 / Midwest Steel", "$35"],
        ["M2", "6061-T6 Al or 304 SS Flat Bar (3x Vanes)",    "0.063\" x 1.00\" x 36\" long",           "1",  "McMaster 8975K578 (Al) or 8983K112 (304 SS)",      "$12"],
        ["M3", "6061-T6 Al or 304 SS Bar (Tie-Bar)",          "0.125\" x 1.00\" x 12\" long",           "1",  "OnlineMetals / McMaster 8975K581 (Al) / 8983K114", "$7"],
        ["M4", "6061-T6 Aluminum Bar (2-Pc Cable Clamp)",     "0.750\" x 1.00\" x 6\" long",            "1",  "OnlineMetals / McMaster 8975K417",                 "$9"],
        ["M5", "304 SS Precision-Ground Rod (3x Shafts)",     "3/16\" (0.1875\") Dia x 36\" long",      "1",  "McMaster 1263K13 (tight-tol 304 SS shafting)",     "$14"],
        ["6a", "Flanged Oilite Bronze Bushings (Frame)",      "SAE 841, 3/16\" ID x 5/16\" OD x 1/4\"L","6",  "McMaster 6338K411 (400°F+ sintered bronze)",       "$11"],
        ["6b", "Bronze Thrust Washers (Left Crank Side)",     "SAE 841 / 932, 3/16\" ID x 3/8\" OD",    "3",  "McMaster 93518A110 (0.032\" thick bronze)",        "$5"],
        ["5a", "Frame Corner Screws (Horizontal ±X)",         "#6-32 x 3/4\" 18-8 SS SHCS",             "4",  "McMaster 92196A151 / Aircraft Spruce",             "$6"],
        ["5b", "Frame Captive All-Metal Locknuts",            "#6-32 MS21042-06 (3/16\" reduced hex)",  "4",  "Aircraft Spruce 04-04300 (NO Nylocs!)",            "$3"],
        ["9",  "Vane-to-Shaft Flush Solid Rivets",            "3/32\" x 5/16\" MS20426 (100° flush SS)","9",  "Aircraft Spruce MS20426 / McMaster (or #4-40)",    "$6"],
        ["10a","Right Shaft Axial Retention Washers",         "AN960-10L (3/16\" thin 18-8 SS)",        "3",  "Aircraft Spruce 04-00010 (AN960C10L)",             "$2"],
        ["10b","Right Shaft Retaining Cotter Pins",           "MS24665-132 (1/16\" x 1/2\" SS)",        "3",  "Aircraft Spruce 04-00610 (MS24665-132)",           "$2"],
        ["19a","Crank & Bellcrank Tangent Pinch Screws",      "#4-40 x 5/8\" 18-8 SS SHCS",             "4",  "McMaster 92196A113",                               "$5"],
        ["19b","Pinch-Clamp All-Metal Locknuts",              "#4-40 MS21042-04 (all-metal locknut)",   "4",  "Aircraft Spruce 04-04290 (MS21042-04)",            "$3"],
        ["14a","Tie-Bar Clevis Pins + Cotter Pins",           "3/16\" (AN393-15) SS + MS24665-132",     "3",  "Aircraft Spruce AN393-15 + AN960C10L",             "$6"],
        ["14b","Aviation Cable Wire Swivel / Stop",           "3/16\" Shank, fits .050\"-.078\" wire",  "1",  "Aircraft Spruce 05-01400 (ACS A-1250 Swivel)",     "$7"],
        ["15", "PTFE-Lined Cockpit Push-Pull Cable",          "3/8\"-24 panel mount, ≥2\" travel",      "1",  "McFarlane Vernier-Assist (PTFE) or ACS A-740",     "$95"],
        ["18", "PTFE Cable Clamp & Baffle-Tie Bolts",         "#8-32 x 1-1/4\" SS SHCS + MS21042-08",   "4",  "McMaster 92196A199 + Aircraft Spruce MS21042-08",  "$8"],
        ["16", "Fail-Safe Extension Spring (Loop Ends)",      "302 SS, ~0.28\" OD, 1.12\" L, ~3 lb",    "1",  "McMaster 9664K / 9654K series (crossover loops)",  "$10"],
        ["17a","Spring Loop Anchor Bolts & Locknuts",         "#8-32 x 1-1/4\" & 3/4\" SS SHCS+Locknut","2",  "McMaster 92196A199 / A194 + MS21042-08",           "$6"],
        ["17b","Rear Spring Standoff Spacer & Washers",       "3/8\" OD x 0.17\" ID x 5/8\" L Al/SS",   "1",  "McMaster 92510A475 + AN960C8 SS flat washers",     "$4"],
    ]

    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, bom_rows, row_h=0.192, header_h=0.23, font_size=6.0, col_aligns=aligns)

    # Bottom Summary Boxes (now ~2.04 in tall — generous padding!)
    box_y = 0.68
    box_h = cy - box_y - 0.11

    ax.add_patch(Rectangle((0.40, box_y), 6.52, box_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, box_y + box_h - 0.21), 6.52, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, box_y + box_h - 0.105, "WHERE TO PURCHASE RAW METAL, AVIATION HARDWARE & CONTROL CABLES",
        color="white", fontsize=6.7, fontweight="bold", va="center")

    vendor_blocks = [
        ("• Aircraft Spruce (aircraftspruce.com):",
         "AN/MS fasteners (MS21042 all-metal locknuts, AN960C washers, MS24665 cotter pins, AN393 clevis pins, MS20426 rivets), ACS A-740 ratchet cables, A-1250 wire swivels, firewall pass-through grommets."),
        ("• McFarlane Aviation (mcfarlaneaviation.com):",
         "Custom-length FAA-PMA PTFE-lined Vernier-Assist push-pull control cables (top choice for high-temp TSIO-360 engine bays — virgin PTFE liner, vibration-proof locking hold)."),
        ("• McMaster-Carr (mcmaster.com):",
         "SAE 841 flanged Oilite bronze bushings (6338K), precision-ground 304 SS 3/16\" shafting (1263K), 302 SS crossover-loop extension springs (9664K / 9654K), 18-8 SS SHCS & standoffs."),
        ("• OnlineMetals (onlinemetals.com) / Midwest Steel Supply:",
         "Cut-to-size 6061-T6 aluminum plate (1/4\") and flat bar (1/16\", 1/8\", 3/4\") for MR-1 CNC stock at lowest cost."),
    ]
    draw_wrapped_blocks(
        ax, 0.48, box_y + box_h - 0.28, max_chars=112, blocks=vendor_blocks,
        hdr_size=6.15, body_size=5.75, hdr_step=0.122, line_step=0.112, block_gap=0.065, indent=0.08
    )

    ax.add_patch(Rectangle((7.05, box_y), 3.55, box_h, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((7.05, box_y + box_h - 0.21), 3.55, 0.21, facecolor=GOLD, edgecolor="none"))
    txt(ax, 7.15, box_y + box_h - 0.105, "COST ESTIMATE & FLIGHT SAFETY CHECKS",
        color="white", fontsize=6.7, fontweight="bold", va="center")

    safety_blocks = [
        ("Estimated Total Materials (~$256):",
         "~$77 metal feedstock + ~$84 fasteners/bushings/spring + ~$95 PTFE aviation control cable."),
        ("All-Metal Hardware ONLY:",
         "Use MS21042 all-metal locknuts everywhere under the TSIO-360 cowling — never nylon-insert (Nyloc) nuts near turbo heat."),
        ("Pre-Flight Fail-Safe Test:",
         "Disconnect cable at wire swivel and verify the 302 SS spring snaps all 3 vanes cleanly to 0° FULL OPEN."),
        ("Certification Note:",
         "3D-printed STLs are for static fit-up ONLY. Coordinate with your A&P/IA for FAA Field Approval (Form 337) or DER data before flying the CNC metal unit."),
    ]
    draw_wrapped_blocks(
        ax, 7.13, box_y + box_h - 0.28, max_chars=59, blocks=safety_blocks,
        hdr_size=6.15, body_size=5.65, hdr_step=0.12, line_step=0.108, block_gap=0.06, hdr_color="#744210", indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


def main():
    with PdfPages(OUT_PDF) as pdf:
        d = pdf.infodict()
        d["Title"] = "1977 Piper Turbo Arrow III (TSIO-360) Oil Cooler Airflow Restrictor — Engineering & BOM Package (V3)"
        d["Author"] = "Antigravity CAD Engineering"
        build_page_1_exploded(pdf)
        build_page_2_details(pdf)
        build_page_3_mr1_cnc(pdf)
        build_page_4_bom(pdf)
    print(f"Generated polished 4-page PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF)} bytes)")


if __name__ == "__main__":
    main()
