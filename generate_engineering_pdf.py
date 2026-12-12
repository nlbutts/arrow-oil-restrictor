"""
Generate a 4-Page Production Engineering Drawing, Rev V6 Airworthy Safety-Wired
& Langmuir MR-1 Machinable CNC Fabrication & Verified Aviation/McMaster BOM PDF
(with MAC's Hardware Fargo, ND Cross-Reference) for the 1977 Piper Turbo Arrow III
(PA-28R-201T, Continental TSIO-360) 2-Vane Oil Cooler Airflow Restrictor.

Callout Cross-Reference System:
  - M1..M9  (Navy)       -> Sheet 3: Custom Machined Parts (cut from Raw Stock S1..S3)
  - B1..B10 (Amber/Gold) -> Sheet 4: Purchased Hardware BOM (1-to-1 exact ascending order)
  - B11     (Crimson)    -> Sheet 4: MS20995C32 Safety Wire & MS24665-132 Cotter Pins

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

VIEWS_DIR = "/home/nlbutts/.gemini/antigravity/brain/2b7347f9-d630-45b5-8a95-983f59688ee9/scratch/pdf_views_v6"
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


def txt(ax, x, y, s, **kw):
    """Wrapper around ax.text with parse_math=False so '$' never triggers LaTeX italics."""
    kw.setdefault("parse_math", False)
    return ax.text(x, y, s, **kw)


def draw_wrapped_blocks(ax, x, y_top, max_chars, blocks, hdr_size=6.2, body_size=5.75,
                        hdr_step=0.125, line_step=0.112, block_gap=0.06, hdr_color=NAVY, indent=0.06):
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
    txt(ax, 0.45, 7.96, "1977 PIPER TURBO ARROW III (PA-28R-201T / TSIO-360)  —  OIL COOLER RESTRICTOR (REV V6 SAFETY-WIRED CNC)",
        color="white", fontsize=8.85, fontweight="bold", va="center")
    txt(ax, 10.55, 7.96, f"SHEET {sheet_num} OF {total_sheets}",
        color="#93C5FD", fontsize=9.2, fontweight="bold", va="center", ha="right")
    txt(ax, 0.45, 7.56, sheet_title, color=NAVY, fontsize=8.85, fontweight="bold", va="center")
    ax.plot([0.30, 10.70], [7.43, 7.43], color=BORDER, linewidth=0.8)

    ax.plot([0.30, 10.70], [0.58, 0.58], color=NAVY, linewidth=0.9)
    txt(ax, 0.42, 0.44, "REV V6 VERIFIED: 0 Clashes (0°–90°)  |  M1–M9 = Machined (Sheet 3)  |  B1–B11 / S1–S3 = BOM (Sheet 4)  |  MR-1 ±0.003\" Tol.",
        color=MUTED, fontsize=6.25, va="center")
    txt(ax, 10.58, 0.44, "UNITS: mm [in]  |  FAA Approval Req'd for Certified Flight",
        color=RED, fontsize=6.35, fontweight="bold", va="center", ha="right")
    return ax


def draw_styled_table(ax, x, y_top, col_widths, headers, rows, row_h=0.22, header_h=0.24,
                      font_size=6.0, col_aligns=None, badge_col=None):
    """Draw a clean engineering table; optionally renders col 0 as color-coded M/S/B callout pill."""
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
                    bbox=dict(boxstyle="round,pad=0.18", facecolor=bfc, edgecolor="none"))
            else:
                fw = "bold" if (al == "center" and len(sval) <= 5) else "normal"
                txt(ax, tx, cy - row_h / 2.0, sval, color=TEXT, fontsize=font_size, fontweight=fw,
                    va="center", ha=al, linespacing=1.14)
            cx += w
        cy -= row_h

    cx = x
    for w in col_widths[:-1]:
        cx += w
        ax.plot([cx, cx], [cy, y_top - header_h], color=BORDER, linewidth=0.4)
    ax.add_patch(Rectangle((x, cy), total_w, y_top - cy, fill=False, edgecolor=NAVY, linewidth=0.8))
    return cy


def build_page_1_exploded(pdf):
    """Page 1: Rev V6 19-Balloon Exploded View with 1-to-1 M1-M9 (Sheet 3) & B1-B11 (Sheet 4) Callouts."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 1, 8,
        "REV V6 EXPLODED ASSEMBLY — 1-TO-1 CALLOUTS: M1–M9 (MACHINED, SHEETS 3 & 5–8) & B1–B11 (BOM, SHEET 4)"
    )

    img = Image.open(os.path.join(VIEWS_DIR, "fig_exploded.png"))
    ax_img = fig.add_axes([0.04, 0.308, 0.92, 0.552])
    ax_img.imshow(img)
    ax_img.set_xlim(0, 1800)
    ax_img.set_ylim(1100, 0)
    ax_img.axis("off")

    # (code, (target_x, target_y), (balloon_x, balloon_y))
    # M1..M9 = Navy (Machined Parts -> Sheet 3); B1..B10 = Amber/Gold (Purchased BOM -> Sheet 4)
    balloons = [
        # --- Machined Parts (M1-M9 -> Sheet 3) ---
        ("M1",  (1150, 260), (1150,  88)),  # Shutter_TopRail
        ("M2",  (1150, 780), (1150, 965)),  # Shutter_BottomRail (16 mm ears)
        ("M3",  ( 665, 435), ( 665, 155)),  # Shutter_LeftSidePlate w/ Wing
        ("M4",  (1590, 355), (1590, 140)),  # Shutter_RightSidePlate
        ("M5",  ( 560, 445), ( 560, 195)),  # Crank_Arm_Upper_Bellcrank
        ("M6",  ( 565, 760), ( 535, 930)),  # Crank_Arm_Lower
        ("M7",  ( 415, 675), ( 415, 930)),  # Linkage_TieBar
        ("M8",  (1455, 650), (1555, 920)),  # Louver_Vane_Flat (2x)
        ("M9",  ( 795, 480), ( 770, 200)),  # Pivot_Shaft (2x identical 303 SS)
        # --- Purchased BOM Items (B1-B10 -> Sheet 4 in exact ascending order!) ---
        ("B1",  (1455, 315), (1515, 200)),  # #6-32x3/4" Wire-Locking SHCS + MS21042-06
        ("B2",  ( 640, 660), ( 645, 925)),  # SAE 841 Flanged Bushings + 1/4" Crank Spacers
        ("B3",  (1380, 645), (1555, 790)),  # #8-32x1/2" Wire-Locking SHCS + MS21042-08
        ("B4",  (1670, 545), (1695, 770)),  # 1-Pc Clamp-On 303 SS Collars (6435K32) + Washers
        ("B5",  ( 355, 745), ( 295, 930)),  # Tie-Bar AN3-13 + 5/8" Spacers + Castle Nuts
        ("B6",  ( 335, 665), ( 180, 855)),  # Cable Wire Swivel (05-15090) + AN320-3 Castle Nut
        ("B7",  ( 295, 608), ( 110, 725)),  # MS21919WCJ4 Adel Clamp + 1-5/16" Standoff + AN3-21
        ("B8",  ( 185, 575), (  85, 550)),  # 1/4" PTFE-Lined Cockpit Push-Pull Cable
        ("B9",  ( 340, 395), ( 300, 190)),  # 302 SS Spring (7749N198) + Spacers + AN3/Castle Nuts
        ("B10", ( 355, 495), ( 165, 430)),  # 0°/90° Hard-Stop Pins (AN3-12 + 1/2" Al + Castle Nuts)
    ]

    for code, (tx, ty), (bx, by) in balloons:
        is_mach = code.startswith("M")
        fc = NAVY if is_mach else AMBER_DARK
        ec = "#60A5FA" if is_mach else AMBER_EDGE
        ax_img.annotate(
            code,
            xy=(tx, ty),
            xytext=(bx, by),
            ha="center",
            va="center",
            fontsize=7.2,
            fontweight="bold",
            color="white",
            bbox=dict(boxstyle="circle,pad=0.22", facecolor=fc, edgecolor=ec, linewidth=1.05),
            arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", color=SLATE, lw=0.85, shrinkA=7, shrinkB=2),
        )

    # Bottom Band: Left = Machined Key (M1-M9 -> Sh 3), Middle = BOM Key (B1-B11 -> Sh 4), Right = MR-1 Tolerances
    # Box 1: M1-M9 Machined Parts (Sheet 3)
    ax.add_patch(Rectangle((0.38, 0.66), 2.86, 1.94, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.38, 2.39), 2.86, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.45, 2.495, "MACHINED PARTS (M1–M9  ->  SHEET 3)", color="white", fontsize=6.15, fontweight="bold", va="center")

    mach_key = [
        ("M1", "Shutter_TopRail (1/4\" Al, Stock S1)"),
        ("M2", "Shutter_BottomRail (16 mm ears, S1)"),
        ("M3", "Shutter_LeftSidePlate w/ Wing (S1)"),
        ("M4", "Shutter_RightSidePlate (1/4\" Al, S1)"),
        ("M5", "Crank_Arm_Upper_Bellcrank (D-bore, S1)"),
        ("M6", "Crank_Arm_Lower (1/4\" D-bore, S1)"),
        ("M7", "Linkage_TieBar (1/8\" Al, 62% swiv, S1)"),
        ("M8", "Louver_Vane_Flat (2x 0.063\" Al, S2)"),
        ("M9", "Pivot_Shaft (2x 1/4\"x10.04\" 303 SS, S3)"),
    ]
    for i, (code, desc) in enumerate(mach_key):
        ly = 2.27 - i * 0.187
        txt(ax, 0.56, ly, code, color="white", fontsize=5.2, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor=NAVY, edgecolor="none"))
        txt(ax, 0.74, ly, desc, color=TEXT, fontsize=5.35, va="center")

    # Box 2: B1-B11 Purchased BOM (Sheet 4)
    ax.add_patch(Rectangle((3.33, 0.66), 4.52, 1.94, facecolor=LIGHT_BG, edgecolor=AMBER_DARK, linewidth=0.85))
    ax.add_patch(Rectangle((3.33, 2.39), 4.52, 0.21, facecolor=AMBER_DARK, edgecolor="none"))
    txt(ax, 3.41, 2.495, "PURCHASED HARDWARE BOM (B1–B11  ->  SHEET 4 IN EXACT ORDER)", color="white", fontsize=6.15, fontweight="bold", va="center")

    bom_key = [
        ("B1",  "#6-32x3/4\" Wire-Lock SHCS + MS21042-06 (4x)"),
        ("B2",  "SAE 841 Bushings (6338K411) + Spacers (6391K131)"),
        ("B3",  "#8-32x1/2\" Wire-Lock SHCS + MS21042-08 (4x)"),
        ("B4",  "1-Pc 303 SS Clamp Collars (6435K32) + Washers"),
        ("B5",  "Tie-Bar AN3-13 + 5/8\" Spcrs + Castle Nuts (2x)"),
        ("B6",  "Wire Swivel (05-15090) + AN320-3 Castle Nut"),
        ("B7",  "MS21919WCJ4 Adel + 1-5/16\" Stdf + AN3-21/Nut"),
        ("B8",  "1/4\" PTFE-Lined Cockpit Push-Pull Cable (1x)"),
        ("B9",  "302 SS Spring (7749N198) + Spcrs + AN3/Nuts"),
        ("B10", "0°/90° Hard Stops (1/2\" Al + AN3-12 + Castle)"),
        ("B11", "MS20995C32 (.032\") SS Safety Wire + Cotters"),
    ]
    # 2 clean sub-columns inside Box 2 (6 rows left, 5 rows right)
    for idx, (code, desc) in enumerate(bom_key):
        c, r = idx // 6, idx % 6
        lx = 3.40 + c * 2.24
        ly = 2.24 - r * 0.275
        fc = RED if code == "B11" else AMBER_DARK
        txt(ax, lx + 0.14, ly, code, color="white", fontsize=5.1, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor=fc, edgecolor="none"))
        txt(ax, lx + 0.33, ly, desc, color=TEXT, fontsize=5.15, va="center")

    # Box 3: Formal Langmuir MR-1 CNC General Tolerance Block
    tx0, tw = 7.94, 2.68
    ax.add_patch(Rectangle((tx0, 0.66), tw, 1.94, facecolor="#F8FAFC", edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((tx0, 2.39), tw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, tx0 + 0.08, 2.495, "LANGMUIR MR-1 GENERAL TOLERANCES", color="white", fontsize=6.15, fontweight="bold", va="center")

    tol_lines = [
        ("2-Place Dec (.XX):",   "±0.005\"  [±0.13 mm]"),
        ("3-Place Dec (.XXX):",  "±0.003\"  [±0.08 mm]"),
        ("Reamed Bushing Bore:", "Ø0.3750\" +0.0005/-0.0000\" (H7)"),
        ("D-Bore / Mortise Fit:","+0.0047\" rad / +0.008\" slip"),
        ("Min Endmill Relief:",  "Ø0.134\" (R1.70 mm, 1/8\" mill)"),
        ("AN3 Pivot Bores:",     "#9 Drill (Ø0.196\" / 4.98 mm)"),
        ("Surface Finish:",      "Alodine 1200S Chromate (6061)"),
        ("Safetying Spec:",      "AC 43.13-1B  MS20995C32 (.032\")"),
    ]
    ty = 2.25
    for lbl, val in tol_lines:
        txt(ax, tx0 + 0.07, ty, lbl, color=NAVY, fontsize=5.35, fontweight="bold", va="center")
        txt(ax, tx0 + 1.21, ty, val, color=TEXT, fontsize=5.35, va="center")
        ty -= 0.206

    pdf.savefig(fig)
    plt.close(fig)


def build_page_2_details(pdf):
    """Page 2: Mounted Installation Views + Rev V6 Zero-Clash Audit & Airworthiness Upgrades."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 2, 8,
        "REV V6 MOUNTED INSTALLATION — 0-CLASH VERIFICATION, SAFETY-WIRED CASTLE NUTS & POSITIVE 0°/90° HARD STOPS"
    )

    panels = [
        ("fig_iso_mounted.png",  [0.038, 0.565, 0.308, 0.285], "A. FRONT 3/4 VIEW (WIRE-LOCKED VANES + 0-CLASH FRAME)"),
        ("fig_left_detail.png",  [0.360, 0.565, 0.302, 0.285], "B. LEFT ACTUATOR (CASTLE NUTS, 6435K32 COLLARS & WIRE)"),
        ("fig_right_detail.png", [0.676, 0.565, 0.286, 0.285], "C. RIGHT SIDE (11/16\" CLAMP COLLARS + WIRED SHCS)"),
    ]
    for fname, rect, title in panels:
        im = Image.open(os.path.join(VIEWS_DIR, fname))
        pax = fig.add_axes(rect)
        pax.imshow(im)
        pax.axis("off")
        bx, by, bw, bh = rect[0] * 11.0, rect[1] * 8.5, rect[2] * 11.0, rect[3] * 8.5
        ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, edgecolor=BORDER, linewidth=0.8))
        ax.add_patch(Rectangle((bx, by + bh), bw, 0.21, facecolor=SLATE, edgecolor="none"))
        txt(ax, bx + 0.06, by + bh + 0.105, title, color="white", fontsize=5.85, fontweight="bold", va="center")

    im_top = Image.open(os.path.join(VIEWS_DIR, "fig_top_view.png"))
    tax = fig.add_axes([0.038, 0.088, 0.405, 0.425])
    tax.imshow(im_top)
    tax.axis("off")
    ax.add_patch(Rectangle((0.418, 0.72), 4.46, 3.64, fill=False, edgecolor=BORDER, linewidth=0.8))
    ax.add_patch(Rectangle((0.418, 4.36), 4.46, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 0.48, 4.47, "D. TOP VIEW — 5/8\" TIE-BAR OFFSET, 5/16\" SPRING SPACER & 0°/90° HARD STOPS",
        color="white", fontsize=5.95, fontweight="bold", va="center")

    qx, qy, qw, qh = 5.02, 0.72, 5.58, 3.86
    ax.add_patch(Rectangle((qx, qy), qw, qh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((qx, qy + qh - 0.22), qw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, qx + 0.10, qy + qh - 0.11, "REV V6 DESIGN REVIEW FIXES — 0-CLASH AUDIT, SAFETY WIRE & MR-1 TOLERANCES",
        color="white", fontsize=6.55, fontweight="bold", va="center")

    qa_blocks = [
        ("1. Exhaustive All-Pairs 3D Boolean Audit Passed (CLASHES = 0 Across All 9 Angles):",
         "Audited every solid pair across 21 restrictor/fastener solids & 7 cooler/baffle solids at 0/15/30/45/60/75/78/82/90° (common Vol <= 0.05 mm³). Fixed 45° swivel-vs-collar clash (5/8\" spacers B5b + swivel B6 @ 62% -> min 3.51 mm clear), 90° spring graze (5/16\" spacer B9b -> 5.16 mm clear), and baffle ear contacts (16 mm ears M2 + 0.60 mm frame offset)."),
        ("2. 100% Positive Aviation Safetying (Castle Nuts + Wire-Locking Drilled SHCS):",
         "All rotating AN3 joints (B5a, B6, B7b, B9b, B10) use drilled-shank AN3 bolts + AN310-3 / AN320-3 (or McMaster 91853A510 18-8 SS) castle safety nuts safety-wired with MS20995C32 (B11). Vanes (B3) use factory wire-locking #8-32x1/2\" SS SHCS (McMaster 90152A218) wired in pairs across each blade + MS21042-08 all-metal locknuts."),
        ("3. 1-Piece Clamp-On 303 SS Shaft Collars (McMaster 6435K32, 1/4\" ID x 11/16\" OD):",
         "Upgraded all 4 shaft collars (B4a) from set screws to McMaster 6435K32 1-piece single-split 303 SS clamping collars (verified 0 clashes with full 11/16\" / 17.46 mm OD!). Clamp screws wire-locked in vertical pairs; zero shaft gouging under vibration."),
        ("4. Exposed Wire-Locking Frame Corner Bolts (McMaster 90152A156 + MS21042-06):",
         "All 4 frame corner #6-32x3/4\" wire-locking SS SHCS (B1) sit in shallow 1.50 mm spotfaces so their 0.035\" cross-drilled heads remain exposed for vertical pair safety-wiring, while 1/4\" bronze crank spacers (B2b, McMaster 6391K131) maintain 1.17 mm clearance to swinging AN3 heads."),
        ("5. Positive Mechanical 0° (Full Open) & 90° (Closed) Hard-Stop Pins (B10):",
         "Two AN3-12 bolts with 3/8\" OD x 1/2\" Al sleeves (McMaster 92510A645) and castle nuts bolt to LeftSidePlate (M3) rear wing at Y=+2.2 mm (behind the louver aperture -> zero vane clash) to physically stop cockpit cable over-pull and spring over-return."),
        ("6. True Langmuir MR-1 Machinable Tolerances & Ø3.40 mm 1/8\"-Endmill Dogbones:",
         "Real Ø3.40 mm (R1.70 mm) dogbone corner reliefs modeled directly in CAD on all 8 mortises, 8 tenon roots, 4 nut pockets & both D-bores; MR-1 ±0.003\" tolerances (+0.20 mm mortise slip, +0.12 mm D-bore slip, 3.80 mm T-slot, 3/8\" H7 ream). Apply Alodine 1200S on 6061."),
    ]

    draw_wrapped_blocks(
        ax, qx + 0.10, qy + qh - 0.27, max_chars=101, blocks=qa_blocks,
        hdr_size=6.0, body_size=5.48, hdr_step=0.118, line_step=0.102, block_gap=0.048, indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_3_mr1_cnc(pdf):
    """Page 3: Custom Machined Parts M1-M9 (Exact Sheet 1 Order) + Raw Stock S1-S3 Link."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 3, 8,
        "CUSTOM MACHINED PARTS (M1–M9) — MR-1 CNC SUMMARY (DETAILED DRAWINGS ON SHEETS 5–8)"
    )

    txt(ax, 0.40, 7.26, "1. ALL CUSTOM MACHINED PARTS (M1–M9 MATCHES SHEET 1 NAVY BALLOONS; STOCK S1–S3 ON SHEET 4 BOM)",
        color=NAVY, fontsize=7.75, fontweight="bold", va="center")

    headers = ["ID", "Part Name", "Qty", "Stock", "Finished Size (mm / in)", "Material & Finish", "MR-1 CNC Setup, Tools & Key Tolerances"]
    widths = [0.42, 1.62, 0.30, 0.42, 1.72, 1.44, 4.28]
    aligns = ["center", "left", "center", "center", "left", "left", "left"]

    cnc_rows = [
        ["M1", "Shutter_TopRail",           "1", "S1", "224.3 x 42.0 x 6.35 mm\n(8.83\" x 1.65\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op: 1/4\" profile, 1/8\" endmill 3.80 mm T-slots, 4.5x6.2 nut pockets\n& Ø3.40 mm tenon-root dogbones (±0.003\"). Accepts B1 captive MS21042-06."],
        ["M2", "Shutter_BottomRail",        "1", "S1", "224.3 x 74.0 x 6.35 mm\n(8.83\" x 2.91\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op: 1/4\" step-pocket 3x 16.0 mm baffle-cleared ears to 3/32\",\n1/8\" T-slots + Ø3.40 mm dogbones + 5.16x9.0 mm baffle mount slots."],
        ["M3", "Shutter_LeftSidePlate",     "1", "S1", "92.70 x 76.1 x 6.35 mm\n(3.65\" x 3.00\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op: 1/8\" Ø3.40 dogbone mortises (+0.20 mm slip), 3/8\" H7 ream (B2a),\n1.5 mm Ø6.2 spotfaces (B1), 6x #9 (Ø4.98) AN3 holes (B7/B9/B10/wing)."],
        ["M4", "Shutter_RightSidePlate",    "1", "S1", "92.70 x 42.0 x 6.35 mm\n(3.65\" x 1.65\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op: 1/8\" Ø3.40 dogbone mortises (+0.20 mm slip), 3/8\" H7 reamed\nbushing bores (B2a), shallow 1.5 mm Ø6.2 #6-32 spotfaces (B1)."],
        ["M5", "Crank_Arm_Upper_Bellcrank", "1", "S1", "46.8 x 14.8 x 6.35 mm\n(1.84\" x 0.58\" x 0.250\")",  "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op: 1/8\" D-bore (+0.12 rad/+0.10 flat, Ø3.40 mm dogbones)\n+ 2x #9 (Ø4.98 mm) AN3 pivot holes (B5a, B9b). ZERO edge op!"],
        ["M6", "Crank_Arm_Lower",           "1", "S1", "30.8 x 14.8 x 6.35 mm\n(1.21\" x 0.58\" x 0.250\")",  "6061-T6 Al (1/4\")\nAlodine 1200S",  "1 flat XY op: 1/8\" D-bore (+0.12 rad/+0.10 flat, Ø3.40 mm dogbones)\n+ 1x #9 (Ø4.98 mm) AN3 pivot hole (B5a). ZERO edge op!"],
        ["M7", "Linkage_TieBar",            "1", "S1", "50.8 x 10.8 x 3.18 mm\n(2.00\" x 0.43\" x 0.125\")",  "6061-T6 Al (1/8\")\nAlodine 1200S",  "1 flat XY op (stepped from S1 1/4\" plate): straight capsule + 3x #9 (Ø4.98)\nAN3 holes (swivel hole B6 @ 62% up from lower pivot -> 0 collar clash!)."],
        ["M8", "Louver_Vane_Flat",          "2", "S2", "206.8 x 38.1 x 1.60 mm\n(8.14\" x 1.50\" x 0.063\")", "6061-T6 Al (1/16\")\nAlodine 1200S", "Cut 2x 8.14\" (±0.015\") from S2 flat bar; drill 2x #18 (Ø0.170\" / 4.32 mm)\n#8-32 holes each (B3 wire-locking SHCS). Deburr cleanly; ZERO rivets!"],
        ["M9", "Pivot_Shaft (Identical!)",  "2", "S3", "Ø6.35 x 254.9 mm\n(Ø0.250\" x 10.04\" long)",       "303 Free-Mach. SS\nPassivated",     "Soft-jaw op from S3 24\" rod (3.9\" spare): 1 continuous 0.057\"±0.002\" skim flat\n+ 2x #18 (Ø0.170\") vertical through-holes per rod (B3). Fits B2/B4/M5/M6!"],
    ]

    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, cnc_rows, row_h=0.365, header_h=0.25,
                           font_size=5.7, col_aligns=aligns, badge_col=0)

    card_y = 0.68
    card_h = cy - card_y - 0.11

    # Left Card: Raw Metal Stock Cross-Reference (S1-S3 -> Sheet 4)
    ax.add_patch(Rectangle((0.40, card_y), 4.98, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, card_y + card_h - 0.21), 4.98, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, card_y + card_h - 0.105, "CONSOLIDATED RAW METAL STOCK (S1–S3 ON SHEET 4 — ~$56 AT MCMASTER!)",
        color="white", fontsize=6.45, fontweight="bold", va="center")

    stock_blocks = [
        ("S1  —  1/4\" x 12\" x 12\" 6061-T6511 Plate (McMaster 9246K13, $44.97):",
         "Cuts ALL 7 flat CNC parts (M1–M7) in ONE flat sheet setup on your MR-1: TopRail, BottomRail, LeftSidePlate, RightSidePlate, Crank_Arm_Upper_Bellcrank, Crank_Arm_Lower, and stepped Linkage_TieBar. Apply Alodine 1200S after deburring."),
        ("S2  —  1/16\" (0.063\") x 1-1/2\" x 24\" 6061-T6 Flat Bar (McMaster 8975K381, $6.19):",
         "Cuts BOTH 8.14\" flat louver blades (M8) with 7.7\" spare — chop to length and drill 2x #18 (0.170\") holes per blade (zero CNC contouring!)."),
        ("S3  —  1/4\" Dia x 24\" 303 SS Precision Rod (McMaster 8984K974, $4.42):",
         "Cuts BOTH identical 10.04\" (254.9 mm) pivot shafts (M9) with 3.9\" spare. 303 free-machining SS (±0.001\" OD, AMS5640) cuts cleanly on the MR-1 without gummy 304 work-hardening."),
    ]
    draw_wrapped_blocks(
        ax, 0.50, card_y + card_h - 0.28, max_chars=84, blocks=stock_blocks,
        hdr_size=6.05, body_size=5.62, hdr_step=0.125, line_step=0.111, block_gap=0.075, indent=0.10
    )

    # Right Card: MR-1 Fast-Setup Shop Workflow & Critical Tolerances
    ax.add_patch(Rectangle((5.54, card_y), 5.06, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((5.54, card_y + card_h - 0.21), 5.06, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, 5.64, card_y + card_h - 0.105, "MR-1 TWO-OP TOOLING, REAMING & SAFETY-WIRE CHECKLIST",
        color="white", fontsize=6.5, fontweight="bold", va="center")

    tips_blocks = [
        ("Setup 1 — Flat 1/4\" Plate Nest M1–M7 (1/4\" & 1/8\" Endmills, #9/#27 Drills, 3/8\" H7 Reamer):",
         "All internal corners are modeled with real Ø3.40 mm (0.134\") dogbone reliefs so a standard 1/8\" (0.125\") endmill plunges cleanly without binding. Rough bushing bores to 0.360\", then ream 3/8\" H7 (0.3750\" +0.0005/-0.0000\") for crisp B2a Oilite press fit. Spotface B1 #6-32 holes 1.50 mm deep only so wire holes stay exposed!"),
        ("Setup 2 — Both 10.04\" 303 SS Shafts M9 in Soft Jaw (10 Minutes!):",
         "Mill two 0.251\" x 0.16\" grooves in an Al soft jaw, clamp BOTH rods, take ONE 0.057\"±0.002\" skim pass across both with a 1/4\" 4-flute carbide endmill (flood coolant), then spot & drill 4x #18 (0.170\") holes."),
        ("Final Safety-Wire & Travel Check (AC 43.13-1B, Wire B11):",
         "Wire all castle nuts (B5a/B6/B7b/B9b/B10), vertical pairs of B1 frame SHCS & B4a clamp-collar SHCS, and front pairs of B3 vane SHCS with MS20995C32 (0.032\") SS wire (6–8 twists/in). Confirm spring B9a snaps vanes firmly onto 0° stop B10!"),
    ]
    draw_wrapped_blocks(
        ax, 5.64, card_y + card_h - 0.28, max_chars=86, blocks=tips_blocks,
        hdr_size=6.05, body_size=5.62, hdr_step=0.125, line_step=0.111, block_gap=0.075, indent=0.08
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_4_bom(pdf):
    """Page 4: 100%-Verified Rev V6 BOM (S1-S3 & B1-B11 Matching Sheet 1) + MAC's Hardware Fargo, ND."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 4, 8,
        "REV V6 VERIFIED BILL OF MATERIALS — RAW STOCK (S1–S3) & PURCHASED HARDWARE (B1–B11) + MAC'S FARGO, ND"
    )

    txt(ax, 0.40, 7.26, "VERIFIED MCMASTER-CARR & AIRCRAFT SPRUCE P/Ns (B1–B11 MATCHES SHEET 1 GOLD BALLOONS)  |  MAC'S FARGO: 4200 MAIN AVE, (701) 282-9900",
        color=NAVY, fontsize=7.05, fontweight="bold", va="center")

    headers = ["BOM", "Component / Verified Rev V6 Spec", "Qty", "Verified Flight-Spec Source (McMaster / Aircraft Spruce)", "MAC's Hardware Fargo, ND Cross-Ref (Fit-Up / Bench)", "Est."]
    widths = [0.42, 2.42, 0.30, 3.30, 3.24, 0.52]
    aligns = ["center", "left", "center", "left", "left", "right"]

    bom_rows = [
        # --- Raw Stock for Sheet 3 Machined Parts M1-M9 ---
        ["S1",  "6061-T6511 Al Plate (1/4\"x12\"x12\") -> M1–M7",     "1", "McMaster 9246K13 ($44.97) or OnlineMetals (~$35)",      "Not stocked in 1/4\" 6061 plate — order McMaster/Online", "$45"],
        ["S2",  "6061-T6 Al Flat Bar (1/16\"x1.5\"x24\") -> M8",     "1", "McMaster 8975K381 ($6.19 / 2 ft, ASTM B221)",           "Hillman/SteelWorks #11323 (1/16x1.5x4ft 6063 fit-up)",   "$6"],
        ["S3",  "303 SS Cold-Worked Rod (1/4\"x24\") -> M9",         "1", "McMaster 8984K974 ($4.42 / 2 ft, ±0.001\", AMS5640)",   "SteelWorks #11270 (1/4\"x3ft Al rod — fit-up only!)",    "$4"],
        # --- Purchased Hardware B1-B11 (Exact Sheet 1 Ascending Order!) ---
        ["B1",  "#6-32x3/4\" Wire-Lock SS SHCS + MS21042-06",        "4", "McMaster 90152A156 ($10.34/5; AN500 90350A230)+MS21042","MAC's Hillman SS #6-32x3/4 SHCS (bench fit-up only)",    "$14"],
        ["B2a", "SAE 841 Flanged Bronze Bushing (1/4x3/8x1/4)",      "4", "McMaster 6338K411 ($1.48 ea, exact 1/4\" L, 1/2\" flg)","Hillman #58100 / #882991 (15/32\" L — trim to 1/4\")",    "$6"],
        ["B2b", "SAE 841 Bronze Crank Spacer (1/4x3/8x1/4)",         "2", "McMaster 6391K131 ($0.89 ea, exact 1/4\" L straight)",  "Hillman #58405 (1/4\" Al spacer) / SS washer stack",     "$2"],
        ["B3",  "#8-32x1/2\" Wire-Lock SS SHCS + MS21042-08",        "4", "McMaster 90152A218 ($8.56/5; AN500 90350A270)+MS21042", "MAC's Hillman SS #8-32x1/2 SHCS/BHCS + locknut (fit)",   "$12"],
        ["B4a", "1-Pc Clamp-On 303 SS Collar (1/4 IDx11/16 OD)",     "4", "McMaster 6435K32 ($8.20 ea, 5/16\" W; 316 SS: 9421T3)", "Hillman #58691 (1/4\" single-split clamp, zinc fit-up)", "$33"],
        ["B4b", "1/4\" Thin SS Flat Washers (0.032\" thk)",          "2", "Aircraft Spruce AN960C416L / NAS1149C0432R",            "MAC's Bulk 18-8 SS 1/4\" SAE Flat Washers (in stock)",   "$1"],
        ["B5a", "Tie-Bar AN3-13 Drilled Bolt + #10-32 Castle Nut",   "2", "Spruce AN3-13 + AN310-3 (or McMaster 91853A510 SS)",    "MAC's SS #10-32x1-1/2\" Hex Bolt + Washers (fit-up)",    "$8"],
        ["B5b", "Tie-Bar Al Spacer (#10, 3/8\" OD x 5/8\" L)",       "2", "McMaster 92510A646 ($1.58 ea, 0.192\" ID plain Al)",    "Hillman #58406 (1/2\" Al) + #58395 (1/8\" Al) stack",    "$3"],
        ["B6",  "Piper Cable Wire Swivel + #10-32 Shear Castle",     "1", "Spruce 05-15090 (MC70371-00) + AN320-3 (or 91853A510)", "Aviation-only — order Aircraft Spruce / McFarlane",      "$12"],
        ["B7a", "High-Temp Adel Clamp (1/4\" CRES/Fluorosilicone)",  "1", "Aircraft Spruce / McFarlane MS21919WCJ4 (450°F)",       "Hillman #881292 (1/4\" rubber clamp — fit-up ONLY!)",    "$4"],
        ["B7b", "Adel 1-5/16\" Al Standoff + AN3-21 + Castle Nut",   "1", "McMaster 92511A016 ($1.91) + Spruce AN3-21 + AN310-3*", "Hillman #58408 (3/4\")+1/2\" Al + SS #10-32x2-1/4\"",    "$6"],
        ["B8",  "1/4\" PTFE-Lined Cockpit Push-Pull Cable (1x)",     "1", "McFarlane Vernier-Assist (PTFE) / Spruce A-790/A-1840", "Aviation-only — order McFarlane / Aircraft Spruce",      "$95"],
        ["B9a", "302 SS Loop-End Spring (0.30\"x1.25\", 2.5 lb/in)", "1", "McMaster 7749N198 ($22.78/5; 2.56\" max L -> 0.26\" mgn)","MAC's Century C-23 spring drawer (bench fit-up only)",  "$23"],
        ["B9b", "Spring 5/16\" & 3/4\" Spacers + AN3-11/15 + Nuts",  "1", "McMaster 92510A643 & 92510A647 + AN3-11/15 + AN310-3*", "Hillman #58397/#58408 Al spacers + SS #10-32 bolts",     "$9"],
        ["B10", "0°/90° Hard Stops: 1/2\" Al Sleeve + AN3-12 + Nut", "2", "McMaster 92510A645 ($1.58 ea) + AN3-12 + AN310-3*",     "Hillman #58406 (1/2\" Al) + SS #10-32x1-1/4\" (fit-up)", "$7"],
        ["B11", "MS20995C32 (.032\") SS Safety Wire + Cotters",      "1", "Aircraft Spruce 05-02685 (1 lb can) + MS24665-132",     "MAC's Hillman 0.032\" SS lock wire / cotter drawer",     "$16"],
    ]

    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, bom_rows, row_h=0.205, header_h=0.22,
                           font_size=5.32, col_aligns=aligns, badge_col=0)

    box_y = 0.68
    box_h = cy - box_y - 0.09

    ax.add_patch(Rectangle((0.40, box_y), 6.52, box_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, box_y + box_h - 0.19), 6.52, 0.19, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, box_y + box_h - 0.095, "VERIFIED SUPPLIER GUIDE — MCMASTER-CARR, AIRCRAFT SPRUCE & MAC'S HARDWARE (FARGO, ND)",
        color="white", fontsize=6.25, fontweight="bold", va="center")

    vendor_blocks = [
        ("• McMaster-Carr (mcmaster.com — ALL P/Ns Verified Live!):",
         "Raw stock S1–S3 (9246K13, 8975K381, 8984K974), exact 1/4\" flanged bushings (6338K411) & spacers (6391K131), 1-pc 303 SS clamp collars (6435K32), wire-locking drilled SHCS (90152A156 #6-32, 90152A218 #8-32), ALL 5 exact #10 Al spacers (92510A643/645/646/647 & 92511A016), 302 SS spring (7749N198), AND 18-8 SS #10-32 Castle Nuts (91853A510, $12.23/5)!"),
        ("• Aircraft Spruce (aircraftspruce.com) & McFarlane Aviation (mcfarlaneaviation.com):",
         "Mil-Spec drilled-shank AN3 bolts (AN3-11/12/13/15/21), AN310-3 / AN320-3 cad-steel castle nuts, AN960C416L & AN960C10L thin SS washers, MS21042-06/-08 locknuts, MS21919WCJ4 Adel clamp, Piper swivel 05-15090 (MC70371-00), MS20995C32 wire (05-02685), MS24665-132 cotters & PTFE cable."),
        ("• MAC's Hardware — 4200 Main Ave, Fargo, ND 58103 | (701) 282-9900 (macshardware.com):",
         "Huge Hillman & Midwest Fastener drawers + bulk 18-8 SS bins! Use 'Let MAC's shop for you' pull-list to grab Hillman #58691 split collars, #58100 bronze bearings (trim to 1/4\"), #58405/#58406/#58408 Al spacers, #881292 clamp, Century C-23 spring, 0.032\" lock wire & SteelWorks #11323/#11270 bar TODAY for bench fit-up!"),
    ]
    draw_wrapped_blocks(
        ax, 0.48, box_y + box_h - 0.24, max_chars=115, blocks=vendor_blocks,
        hdr_size=5.75, body_size=5.32, hdr_step=0.108, line_step=0.096, block_gap=0.042, indent=0.08
    )

    ax.add_patch(Rectangle((7.05, box_y), 3.55, box_h, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((7.05, box_y + box_h - 0.19), 3.55, 0.19, facecolor=GOLD, edgecolor="none"))
    txt(ax, 7.15, box_y + box_h - 0.095, "CASTLE NUTS & AIRWORTHINESS (~$306)",
        color="white", fontsize=6.3, fontweight="bold", va="center")

    safety_blocks = [
        ("*Castle Nut Sourcing (Aircraft Spruce vs. McMaster):",
         "All 7x #10-32 AN3 castle nuts (B5a/B6/B7b/B9b/B10) can use Mil-Spec AN310-3/AN320-3 (Spruce) OR 18-8 SS McMaster 91853A510 ($12.23/5). Note: McMaster castle nuts start at #10-32 (not #8-32), so B3 vanes use factory wire-locking #8-32 SHCS (90152A218) + MS21042-08!"),
        ("Fit-Up vs. Certified Flight Hardware:",
         "MAC's zinc #58691 collars, EPDM clamps & 6063 bar are strictly for static fit-up; swap 100% to AN/MS, 303 SS & Alodined 6061-T6 before flight."),
        ("Pre-Flight Check & FAA Approval:",
         "Confirm spring B9a (0.26\" stretch margin @ 90°) snaps vanes solidly to 0° stop B10; coordinate Form 337 / DER approval with your A&P/IA."),
    ]
    draw_wrapped_blocks(
        ax, 7.13, box_y + box_h - 0.24, max_chars=60, blocks=safety_blocks,
        hdr_size=5.75, body_size=5.28, hdr_step=0.108, line_step=0.095, block_gap=0.042, hdr_color="#744210", indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# 2D MECHANICAL ENGINEERING DRAWING HELPERS (SHEETS 5–8: MACHINED PARTS M1–M9)
# ==============================================================================
OBJ_COL = "#0F172A"
PART_FILL = "#E8EFF7"
DIM_COL = "#1E3A5F"
CL_COL = "#B91C1C"


def _dim_h(ax, x1, x2, y_dim, y_ref1, y_ref2, label, fs=5.3, text_dy=0.0):
    """Crisp horizontal engineering dimension with witness lines, arrows & haloed label."""
    sgn1 = 1.0 if y_dim >= y_ref1 else -1.0
    sgn2 = 1.0 if y_dim >= y_ref2 else -1.0
    gap = 1.2
    ext = 1.8
    ax.plot([x1, x1], [y_ref1 + sgn1 * gap, y_dim + sgn1 * ext], color=DIM_COL, lw=0.48)
    ax.plot([x2, x2], [y_ref2 + sgn2 * gap, y_dim + sgn2 * ext], color=DIM_COL, lw=0.48)
    ax.annotate("", xy=(x1, y_dim), xytext=(x2, y_dim),
                arrowprops=dict(arrowstyle="<|-|>,head_length=0.35,head_width=0.16", color=DIM_COL, lw=0.6))
    txt(ax, 0.5 * (x1 + x2), y_dim + text_dy, label, color=DIM_COL, fontsize=fs, fontweight="bold",
        ha="center", va="center", bbox=dict(facecolor="white", edgecolor="none", pad=0.6))


def _dim_v(ax, y1, y2, x_dim, x_ref1, x_ref2, label, fs=5.3, rot=90, text_dx=0.0):
    """Crisp vertical engineering dimension with witness lines, arrows & haloed label."""
    sgn1 = 1.0 if x_dim >= x_ref1 else -1.0
    sgn2 = 1.0 if x_dim >= x_ref2 else -1.0
    gap = 1.2
    ext = 1.8
    ax.plot([x_ref1 + sgn1 * gap, x_dim + sgn1 * ext], [y1, y1], color=DIM_COL, lw=0.48)
    ax.plot([x_ref2 + sgn2 * gap, x_dim + sgn2 * ext], [y2, y2], color=DIM_COL, lw=0.48)
    ax.annotate("", xy=(x_dim, y1), xytext=(x_dim, y2),
                arrowprops=dict(arrowstyle="<|-|>,head_length=0.35,head_width=0.16", color=DIM_COL, lw=0.6))
    txt(ax, x_dim + text_dx, 0.5 * (y1 + y2), label, color=DIM_COL, fontsize=fs, fontweight="bold",
        ha="center", va="center", rotation=rot, bbox=dict(facecolor="white", edgecolor="none", pad=0.6))


def _leader(ax, xy, xytext, label, fs=5.2, ha="left", color=DIM_COL):
    """Engineering callout leader with crisp arrowhead & white text halo."""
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
    """Draw a bordered engineering drawing sub-panel with Navy code badge & spec header."""
    ax_page.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=NAVY, linewidth=0.9))
    ax_page.add_patch(Rectangle((x, y + h - 0.24), w, 0.24, facecolor=NAVY, edgecolor="none"))
    txt(ax_page, x + 0.22, y + h - 0.12, code, color="white", fontsize=6.4, fontweight="bold",
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="#2563EB", edgecolor="#93C5FD", lw=0.6))
    txt(ax_page, x + 0.44, y + h - 0.12, title, color="white", fontsize=6.7, fontweight="bold", va="center")
    txt(ax_page, x + w - 0.08, y + h - 0.12, spec_right, color="#CBD5E1", fontsize=5.85,
        fontweight="bold", va="center", ha="right")


def _draw_rail_plan(ax, include_ears=False):
    """Draw true-scale XY plan of Shutter_TopRail (M1) or Shutter_BottomRail (M2) in mm.
    Origin (0, 0) = Left tenon tip, Front edge (X in [0..224.30], Y in [0..42.00] or [0..74.00]).
    """
    L_tot, t_f, D_f = 224.30, 6.35, 42.00
    x_l, x_r = t_f, L_tot - t_f
    # Main rail body + 4 tenons (width 10.0 @ 3.0 from front & rear edges)
    ax.add_patch(Rectangle((x_l, 0.0), x_r - x_l, D_f, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.05))
    for yt in (3.0, D_f - 13.0):
        ax.add_patch(Rectangle((0.0, yt), t_f, 10.0, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.05))
        ax.add_patch(Rectangle((x_r, yt), t_f, 10.0, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.05))
        # Hide internal seam line between tenon and rail body
        ax.plot([x_l, x_l], [yt + 0.2, yt + 9.8], color=PART_FILL, lw=1.6)
        ax.plot([x_r, x_r], [yt + 0.2, yt + 9.8], color=PART_FILL, lw=1.6)

    # Captive-nut T-slots + Ø3.40 dogbone reliefs on both ends
    y_mid = D_f / 2.0
    slot_w, nut_w, nut_t = 3.80, 6.20, 4.50
    for (sx0, nx0, rx) in [(x_l, x_l + 6.50, x_l), (x_r - 14.50, x_r - 6.50 - nut_t, x_r)]:
        ax.add_patch(Rectangle((sx0, y_mid - slot_w / 2.0), 14.50, slot_w, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        ax.add_patch(Rectangle((nx0, y_mid - nut_w / 2.0), nut_t, nut_w, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        # Dogbone corner reliefs on nut pocket
        for cx_d in (nx0 + 0.45, nx0 + nut_t - 0.45):
            for cy_d in (y_mid - nut_w / 2.0 + 0.45, y_mid + nut_w / 2.0 - 0.45):
                ax.add_patch(Circle((cx_d, cy_d), 1.70, facecolor="white", edgecolor=OBJ_COL, lw=0.55))
        # Tenon root reliefs
        sgn_in = 1.0 if rx == x_l else -1.0
        for ry in (3.0, 13.0, D_f - 13.0, D_f - 3.0):
            ax.add_patch(Circle((rx + sgn_in * 0.4, ry), 1.70, facecolor="white", edgecolor=OBJ_COL, lw=0.55))

    # Optional 3 mounting ears for M2 Shutter_BottomRail
    if include_ears:
        ear_xs = [19.89, 75.01, 146.43]
        slot_xs = [19.39, 75.51, 148.43]
        ear_w = 16.00
        y_ear_end = 74.00
        y_slot = 60.60
        for ex, sx in zip(ear_xs, slot_xs):
            ax.add_patch(Rectangle((ex - ear_w / 2.0, D_f), ear_w, y_ear_end - D_f,
                                   facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.0))
            # Slotted hole 5.16 x 9.00 mm centered at (sx, y_slot)
            hs = (9.00 - 5.16) / 2.0
            r = 5.16 / 2.0
            ax.add_patch(Rectangle((sx - hs, y_slot - r), 2 * hs, 5.16, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
            ax.add_patch(Circle((sx - hs, y_slot), r, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
            ax.add_patch(Circle((sx + hs, y_slot), r, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
            ax.add_patch(Rectangle((sx - hs, y_slot - r + 0.15), 2 * hs, 5.16 - 0.30, facecolor="white", edgecolor="none"))
            _crosshair(ax, sx, y_slot, 3.0, lw=0.4)


def build_page_5_rails_dwg(pdf):
    """Page 5: Shop Engineering Drawings for M1 (Shutter_TopRail) & M2 (Shutter_BottomRail)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 5, 8,
        "MACHINED PART DRAWINGS — M1 (SHUTTER_TOPRAIL) & M2 (SHUTTER_BOTTOMRAIL)  |  STOCK S1: 1/4\" 6061-T6"
    )

    # --- TOP CARD: M1 Shutter_TopRail ---
    _draw_part_card(ax, 0.38, 4.30, 10.24, 3.02, "M1", "SHUTTER_TOPRAIL",
                    "QTY: 1  |  STOCK: S1 (1/4\" 6061-T6)  |  FINISH: ALODINE 1200S  |  TOL: ±0.08 mm [±0.003\"]")

    # M1 Plan View (left 7.1")
    ax1 = fig.add_axes([0.045, 0.525, 0.65, 0.295])
    ax1.set_aspect("equal")
    ax1.axis("off")
    _draw_rail_plan(ax1, include_ears=False)
    ax1.plot([-4, 228], [21.0, 21.0], color=CL_COL, lw=0.42, ls=(0, (8, 2, 2, 2)))

    _dim_h(ax1, 0.0, 224.30, 56.0, 42.0, 42.0, "224.30 [8.831\"] OVERALL", fs=5.5)
    _dim_h(ax1, 6.35, 217.95, 48.0, 42.0, 42.0, "211.60 [8.331\"] INNER SPAN", fs=5.2)
    _dim_v(ax1, 0.0, 42.0, -14.0, 6.35, 6.35, "42.00 [1.654\"]", fs=5.3)
    _dim_h(ax1, 0.0, 6.35, -9.5, 3.0, 0.0, "6.35", fs=4.9)
    _leader(ax1, (217.95, 21.0), (195.0, -11.5), "BOTH ENDS SYMMETRICAL\nSEE DETAIL T (3X)", fs=4.9, ha="right")
    txt(ax1, 112.15, -14.5, "TOP PLAN VIEW (THICKNESS = 6.35 mm [0.250\"] CONSTANT)", color=SLATE,
        fontsize=5.4, fontweight="bold", ha="center", va="center")
    ax1.set_xlim(-26, 236)
    ax1.set_ylim(-20, 64)

    # DETAIL T (3X) — Rail End Tenon & Captive-Nut T-Slot (right 2.8")
    ax1d = fig.add_axes([0.705, 0.525, 0.25, 0.295])
    ax1d.set_aspect("equal")
    ax1d.axis("off")
    # Draw left end zoomed X=[0..30], Y=[0..42]
    ax1d.add_patch(Rectangle((6.35, 0.0), 23.65, 42.0, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    for yt in (3.0, 29.0):
        ax1d.add_patch(Rectangle((0.0, yt), 6.35, 10.0, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
        ax1d.plot([6.35, 6.35], [yt + 0.2, yt + 9.8], color=PART_FILL, lw=2.0)
    # Break line on right
    ax1d.plot([30.0, 30.0], [-1.0, 43.0], color=SLATE, lw=0.7, ls="--")
    # T-slot + nut pocket + dogbones
    ax1d.add_patch(Rectangle((6.35, 19.10), 14.50, 3.80, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    ax1d.add_patch(Rectangle((12.85, 17.90), 4.50, 6.20, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    for cx_d in (13.30, 16.90):
        for cy_d in (18.35, 23.65):
            ax1d.add_patch(Circle((cx_d, cy_d), 1.70, facecolor="white", edgecolor=OBJ_COL, lw=0.65))
    for ry in (3.0, 13.0, 29.0, 39.0):
        ax1d.add_patch(Circle((6.75, ry), 1.70, facecolor="white", edgecolor=OBJ_COL, lw=0.65))
    ax1d.plot([-2, 31], [21.0, 21.0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))

    _dim_v(ax1d, 29.0, 39.0, -5.5, 0.0, 0.0, "10.00", fs=5.0)
    _dim_v(ax1d, 39.0, 42.0, -5.5, 0.0, 6.35, "3.00", fs=4.7, rot=0, text_dx=-4.0)
    _dim_h(ax1d, 6.35, 12.85, 47.0, 42.0, 24.1, "6.50", fs=4.9)
    _dim_h(ax1d, 12.85, 17.35, 52.5, 24.1, 24.1, "4.50", fs=4.9)
    _dim_h(ax1d, 6.35, 20.85, -7.0, 0.0, 19.1, "14.50 SLOT", fs=4.9)
    _leader(ax1d, (16.90, 23.65), (22.0, 33.5), "4X Ø3.40\nDOGBONES\n(1/8\" MILL)", fs=4.6)
    _leader(ax1d, (20.85, 21.0), (22.5, 10.0), "3.80 SLOT\n6.20 NUT PKT\n(MS21042-06)", fs=4.6)
    txt(ax1d, 15.0, -13.5, "DETAIL T (3X) — END JOINT (M1 & M2)", color=NAVY, fontsize=5.2, fontweight="bold", ha="center")
    ax1d.set_xlim(-14, 41)
    ax1d.set_ylim(-17, 57)

    # --- BOTTOM CARD: M2 Shutter_BottomRail ---
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.48, "M2", "SHUTTER_BOTTOMRAIL (WITH 3X STEPPED BAFFLE MOUNTING EARS)",
                    "QTY: 1  |  STOCK: S1 (1/4\" 6061-T6)  |  EAR STEP: 2.38 mm [3/32\"]  |  ALODINE 1200S")

    ax2 = fig.add_axes([0.045, 0.095, 0.67, 0.355])
    ax2.set_aspect("equal")
    ax2.axis("off")
    _draw_rail_plan(ax2, include_ears=True)
    # Dimension mounting ear & slot locations cleanly from Left Tenon Tip (X=0) & Front Face (Y=0)
    _dim_h(ax2, 0.0, 19.39, 82.0, 42.0, 60.6, "19.39", fs=4.9)
    _dim_h(ax2, 0.0, 75.51, 90.0, 42.0, 60.6, "75.51 [2.973\"]", fs=5.0)
    _dim_h(ax2, 0.0, 148.43, 98.5, 42.0, 60.6, "148.43 [5.844\"] (SLOT CENTERS FROM LEFT END)", fs=5.0)
    _dim_v(ax2, 0.0, 74.0, -15.0, 6.35, 11.89, "74.00 [2.913\"]", fs=5.2)
    _dim_v(ax2, 0.0, 60.6, 236.0, 217.95, 154.0, "60.60 [2.386\"]", fs=5.0)
    _dim_h(ax2, 138.43, 154.43, 81.5, 74.0, 74.0, "3X 16.00 EAR", fs=4.8)
    _leader(ax2, (152.0, 60.6), (170.0, 68.0), "3X SLOT: 5.16 x 9.00 mm\n(#10 BAFFLE SCREWS)", fs=4.8)
    _leader(ax2, (75.0, 50.0), (96.0, 53.0), "EAR CENTERS X:\n19.89, 75.01, 146.43", fs=4.7)
    txt(ax2, 112.15, -10.5, "TOP PLAN VIEW (ALL RAIL & TENON DIMS IDENTICAL TO M1 — SEE DETAIL T)",
        color=SLATE, fontsize=5.1, fontweight="bold", ha="center")
    ax2.set_xlim(-26, 250)
    ax2.set_ylim(-16, 107)

    # Right side: SECTION E-E showing stepped 2.38 mm [3/32"] ear thickness!
    ax2s = fig.add_axes([0.725, 0.115, 0.23, 0.32])
    ax2s.set_aspect("equal")
    ax2s.axis("off")
    # Draw side profile Y=[0..74], Z=[0..6.35] (stretched vertically 3x? Keep true aspect or 2x clarity with clean note!)
    # True scale in mm: 74 mm wide x 6.35 mm tall is thin -> draw with clean 2.5x Z scale noted or full 1:1 with big callouts
    # Let's draw Y=[0..74], Z_vis = Z * 2.5 so the step Z=1.75..4.13 is crystal clear!
    zsc = 2.6
    ax2s.add_patch(Rectangle((0.0, 0.0), 42.0, 6.35 * zsc, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax2s.add_patch(Rectangle((42.0, 1.75 * zsc), 32.0, 2.38 * zsc, facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.15))
    ax2s.plot([42.0, 42.0], [1.75 * zsc + 0.3, 4.13 * zsc - 0.3], color="#DCE7F5", lw=1.8)
    # Hidden slot lines at Y=60.6 +/- 2.58
    ax2s.plot([58.02, 58.02], [1.75 * zsc, 4.13 * zsc], color=OBJ_COL, lw=0.75, ls="--")
    ax2s.plot([63.18, 63.18], [1.75 * zsc, 4.13 * zsc], color=OBJ_COL, lw=0.75, ls="--")
    ax2s.plot([60.6, 60.6], [1.75 * zsc - 3.0, 4.13 * zsc + 3.0], color=CL_COL, lw=0.45, ls=(0, (5, 2, 1.5, 2)))

    _dim_v(ax2s, 0.0, 6.35 * zsc, -7.5, 0.0, 0.0, "6.35\n[0.250\"]", fs=4.9, rot=0, text_dx=-6.5)
    _dim_v(ax2s, 1.75 * zsc, 4.13 * zsc, 81.0, 74.0, 74.0, "2.38\n[3/32\"]", fs=4.9, rot=0, text_dx=7.0)
    _dim_v(ax2s, 0.0, 1.75 * zsc, 52.0, 42.0, 42.0, "1.75 STEP", fs=4.6, rot=0, text_dx=10.5)
    _dim_h(ax2s, 0.0, 42.0, -7.5, 0.0, 0.0, "42.00 RAIL", fs=4.8)
    _dim_h(ax2s, 42.0, 74.0, -7.5, 1.75 * zsc, 1.75 * zsc, "32.00 EAR", fs=4.8)
    txt(ax2s, 37.0, 6.35 * zsc + 13.0, "SIDE SECTION — STEPPED EAR", color=NAVY, fontsize=5.3, fontweight="bold", ha="center")
    txt(ax2s, 37.0, 6.35 * zsc + 8.0, "(Z-SCALE ENLARGED FOR CLARITY)", color=MUTED, fontsize=4.6, ha="center")
    txt(ax2s, 37.0, -17.5, "CLEARANCE ABOVE 1.60 mm\nBAFFLE FLANGE = 0.15 mm", color=SLATE, fontsize=4.6, ha="center")
    ax2s.set_xlim(-20, 96)
    ax2s.set_ylim(-23, 34)

    pdf.savefig(fig)
    plt.close(fig)


def _draw_sideplate_view(ax, has_wing=True):
    """Draw true-scale YZ flat view of M3 (LeftSidePlate) or M4 (RightSidePlate) in mm.
    Origin (0, 0) = Front Edge (Y_front=-42.60), Bottom Edge (Z=0.0).
    """
    H_top, D_f, t_f = 92.70, 42.00, 6.35
    if has_wing:
        # Polygon outline of main frame + rear wing (Y=[41.5..76.1], Z=[7.5..88.0])
        pts = [(0, 0), (D_f, 0), (D_f, 7.5), (76.10, 7.5), (76.10, 88.0), (D_f, 88.0), (D_f, H_top), (0, H_top)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    else:
        ax.add_patch(Rectangle((0, 0), D_f, H_top, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))

    # 4x Mortises (10.40 x 6.75 mm) w/ Ø3.40 mm dogbones
    clr = 0.20
    for z_rail in (0.0, H_top - t_f):
        for yt in (3.0, D_f - 13.0):
            my0, my1 = yt - clr, yt + 10.0 + clr
            mz0, mz1 = max(0.0, z_rail - clr), min(H_top, z_rail + t_f + clr)
            ax.add_patch(Rectangle((my0, mz0), my1 - my0, mz1 - mz0, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
            for cy_d in (my0 + 0.5, my1 - 0.5):
                for cz_d in (z_rail - clr + 0.5, z_rail + t_f + clr - 0.5):
                    ax.add_patch(Circle((cy_d, cz_d), 1.70, facecolor="white", edgecolor=OBJ_COL, lw=0.55))
        # #6-32 through hole (Ø3.66) + Ø6.20 x 1.50 mm shallow spotface!
        zb = z_rail + t_f / 2.0
        ax.add_patch(Circle((21.0, zb), 3.10, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.65, ls="--"))
        ax.add_patch(Circle((21.0, zb), 1.83, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        _crosshair(ax, 21.0, zb, 3.2, lw=0.38)

    # 2x Reamed 3/8" H7 Bushing Bores (Ø9.525 mm)
    for zv in (26.35, 66.35):
        ax.add_patch(Circle((21.0, zv), 9.525 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=1.0))
        _crosshair(ax, 21.0, zv, 5.5, lw=0.45)

    # 6x #9 (Ø4.98 mm) AN3 holes on M3 rear wing
    if has_wing:
        wing_holes = [
            ("H1", 44.80, 79.08),  # 0 deg Hard Stop
            ("H2", 44.80, 13.62),  # 90 deg Hard Stop
            ("H3", 66.60, 80.00),  # Rear Spring AN3
            ("H4", 66.60, 47.00),  # Adel Clamp AN3
            ("H5", 54.60, 62.00),  # Rear Wing Tie Upper
            ("H6", 54.60, 24.00),  # Rear Wing Tie Lower
        ]
        for lbl, hy, hz in wing_holes:
            ax.add_patch(Circle((hy, hz), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax, hy, hz, 3.0, lw=0.38)
            dy_t = 5.2 if lbl not in ("H2", "H6") else -5.4
            txt(ax, hy, hz + dy_t, lbl, color=NAVY, fontsize=5.1, fontweight="bold", ha="center", va="center",
                bbox=dict(facecolor="white", edgecolor="none", pad=0.3))


def build_page_6_sideplates_dwg(pdf):
    """Page 6: Shop Engineering Drawings for M3 (Shutter_LeftSidePlate) & M4 (Shutter_RightSidePlate)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 6, 8,
        "MACHINED PART DRAWINGS — M3 (SHUTTER_LEFTSIDEPLATE) & M4 (SHUTTER_RIGHTSIDEPLATE)  |  STOCK S1: 1/4\" 6061-T6"
    )

    # --- LEFT CARD: M3 Shutter_LeftSidePlate ---
    _draw_part_card(ax, 0.38, 0.68, 5.72, 6.64, "M3", "SHUTTER_LEFTSIDEPLATE (W/ INTEGRAL WING)",
                    "QTY: 1  |  1/4\" 6061-T6  |  ALODINE 1200S")

    ax3 = fig.add_axes([0.045, 0.31, 0.50, 0.505])
    ax3.set_aspect("equal")
    ax3.axis("off")
    _draw_sideplate_view(ax3, has_wing=True)

    # Datum A (Front Edge Y=0) & Datum B (Bottom Edge Z=0)
    _dim_v(ax3, 0.0, 92.70, -15.5, 0.0, 0.0, "92.70 [3.650\"]", fs=5.2)
    _dim_v(ax3, 0.0, 26.35, -7.5, 0.0, 16.0, "26.35", fs=4.8)
    _dim_v(ax3, 26.35, 66.35, -7.5, 16.0, 16.0, "40.00 PITCH", fs=4.8)
    _dim_h(ax3, 0.0, 76.10, 102.5, 92.7, 88.0, "76.10 [2.996\"] OVERALL", fs=5.2)
    _dim_h(ax3, 0.0, 42.00, 96.5, 92.7, 92.7, "42.00 [1.654\"]", fs=4.9)
    _dim_h(ax3, 0.0, 21.00, -7.5, 0.0, 21.0, "21.00", fs=4.9)
    _dim_v(ax3, 7.50, 88.00, 84.5, 76.1, 76.1, "80.50 WING", fs=4.9)
    _dim_v(ax3, 0.0, 7.50, 84.5, 42.0, 76.1, "7.50", fs=4.6, rot=0, text_dx=7.0)
    _leader(ax3, (25.5, 66.35), (84.0, 104.5), "2X Ø9.525 mm [Ø0.3750\" H7]\nREAMED BUSHING BORES (B2a)", fs=4.7)
    _leader(ax3, (21.0, 3.18), (44.0, -7.5), "2X Ø3.66 (#6-32) THRU\nW/ Ø6.20 x 1.50 SPOTFACE (OUTER)", fs=4.6)

    # Side thickness indicator right beside M3
    ax3.add_patch(Rectangle((98.0, 0.0), 6.35, 92.70, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    for zb in (3.18, 89.53):
        ax3.add_patch(Rectangle((98.0, zb - 3.10), 1.50, 6.20, facecolor="white", edgecolor=OBJ_COL, lw=0.75))
        ax3.plot([99.5, 104.35], [zb - 1.83, zb - 1.83], color=OBJ_COL, lw=0.6, ls="--")
        ax3.plot([99.5, 104.35], [zb + 1.83, zb + 1.83], color=OBJ_COL, lw=0.6, ls="--")
    _dim_h(ax3, 98.0, 104.35, -7.5, 0.0, 0.0, "6.35", fs=4.8)
    txt(ax3, 113.0, 46.0, "SIDE\nTHK\n(OUTER\nLEFT)", color=SLATE, fontsize=4.5, fontweight="bold", ha="center", va="center")
    ax3.set_xlim(-22, 122)
    ax3.set_ylim(-14, 112)

    # M3 Hole Coordinate Table (Bottom of Left Card)
    m3_hdrs = ["Hole", "Function (All 6X: #9 Drill Ø4.98 mm / Ø0.196\" Thru)", "Y from Front (mm / in)", "Z from Bottom (mm / in)"]
    m3_w = [0.46, 2.74, 1.15, 1.15]
    m3_rows = [
        ["H1", "0° Open Hard-Stop Pin (B10: AN3-12 + 1/2\" Sleeve)",  "44.80  [1.764\"]", "79.08  [3.113\"]"],
        ["H2", "90° Closed Hard-Stop Pin (B10: AN3-12 + 1/2\" Slv)", "44.80  [1.764\"]", "13.62  [0.536\"]"],
        ["H3", "Rear Fail-Safe Spring Anchor (B9b: AN3-15)",         "66.60  [2.622\"]", "80.00  [3.150\"]"],
        ["H4", "MS21919WCJ4 Adel Clamp Standoff (B7b: AN3-21)",      "66.60  [2.622\"]", "47.00  [1.850\"]"],
        ["H5", "Rear Wing Tie to Baffle_LeftOuter (Upper AN3)",      "54.60  [2.150\"]", "62.00  [2.441\"]"],
        ["H6", "Rear Wing Tie to Baffle_LeftOuter (Lower AN3)",      "54.60  [2.150\"]", "24.00  [0.945\"]"],
    ]
    draw_styled_table(ax, 0.49, 2.50, m3_w, m3_hdrs, m3_rows, row_h=0.235, header_h=0.23,
                      font_size=5.35, col_aligns=["center", "left", "center", "center"])

    # --- RIGHT CARD: M4 Shutter_RightSidePlate + DETAIL M (Mortise Pocket) ---
    _draw_part_card(ax, 6.24, 0.68, 4.38, 6.64, "M4", "SHUTTER_RIGHTSIDEPLATE",
                    "QTY: 1  |  1/4\" 6061-T6  |  ALODINE 1200S")

    ax4 = fig.add_axes([0.585, 0.355, 0.365, 0.465])
    ax4.set_aspect("equal")
    ax4.axis("off")
    _draw_sideplate_view(ax4, has_wing=False)
    _dim_v(ax4, 0.0, 92.70, -14.5, 0.0, 0.0, "92.70 [3.650\"]", fs=5.2)
    _dim_v(ax4, 0.0, 26.35, -7.0, 0.0, 16.0, "26.35", fs=4.8)
    _dim_v(ax4, 26.35, 66.35, -7.0, 16.0, 16.0, "40.00", fs=4.8)
    _dim_h(ax4, 0.0, 42.00, 99.5, 92.7, 92.7, "42.00 [1.654\"]", fs=5.1)
    _dim_h(ax4, 0.0, 21.00, -7.5, 0.0, 21.0, "21.00", fs=4.9)

    # Side thickness profile right beside M4 (outer spotface on RIGHT)
    ax4.add_patch(Rectangle((54.0, 0.0), 6.35, 92.70, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    for zb in (3.18, 89.53):
        ax4.add_patch(Rectangle((58.85, zb - 3.10), 1.50, 6.20, facecolor="white", edgecolor=OBJ_COL, lw=0.75))
        ax4.plot([54.0, 58.85], [zb - 1.83, zb - 1.83], color=OBJ_COL, lw=0.6, ls="--")
        ax4.plot([54.0, 58.85], [zb + 1.83, zb + 1.83], color=OBJ_COL, lw=0.6, ls="--")
    _dim_h(ax4, 54.0, 60.35, -7.5, 0.0, 0.0, "6.35", fs=4.8)
    _leader(ax4, (59.5, 89.53), (66.0, 76.0), "1.50 DEEP\nSPOTFACE\n(OUTER RIGHT)", fs=4.6)
    _leader(ax4, (25.5, 66.35), (46.0, 52.0), "2X Ø0.3750\" H7\nREAMED BORES", fs=4.6)
    ax4.set_xlim(-22, 92)
    ax4.set_ylim(-14, 108)

    # DETAIL M (3X) — Mortise Pocket w/ Ø3.40 mm Dogbones (Bottom of Right Card)
    ax4d = fig.add_axes([0.585, 0.095, 0.37, 0.225])
    ax4d.set_aspect("equal")
    ax4d.axis("off")
    # Draw surrounding plate section + 10.40 x 6.75 mortise pocket + 4x Ø3.40 dogbones
    ax4d.add_patch(Rectangle((-4.0, -3.5), 18.4, 13.75, facecolor=PART_FILL, edgecolor=SLATE, lw=0.6, ls="--"))
    ax4d.add_patch(Rectangle((0.0, 0.0), 10.40, 6.75, facecolor="white", edgecolor=OBJ_COL, lw=1.1))
    for cx_d in (0.50, 9.90):
        for cy_d in (0.50, 6.25):
            ax4d.add_patch(Circle((cx_d, cy_d), 1.70, facecolor="white", edgecolor=OBJ_COL, lw=0.75))
    _dim_h(ax4d, 0.0, 10.40, 12.2, 6.75, 6.75, "10.40 (+0.20/SIDE SLIP)", fs=4.9)
    _dim_v(ax4d, 0.0, 6.75, -7.5, 0.0, 0.0, "6.75", fs=4.9)
    _leader(ax4d, (9.90, 6.25), (16.5, 7.5), "4X Ø3.40 mm (R1.70)\n1/8\" ENDMILL DOGBONES\n(TYP. ALL 8 MORTISES M3 & M4)", fs=4.6)
    txt(ax4d, 10.0, -6.2, "DETAIL M (3X) — MR-1 MORTISE POCKET (M3 & M4)", color=NAVY, fontsize=5.1, fontweight="bold", ha="center")
    ax4d.set_xlim(-12, 38)
    ax4d.set_ylim(-8.5, 15.0)

    pdf.savefig(fig)
    plt.close(fig)


def _draw_capsule(ax, x1, y1, x2, y2, r1, r2, fill=PART_FILL):
    """Draw exact 2D tangent capsule outline between two circles (x1,y1,r1) and (x2,y2,r2)."""
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    ang0 = math.atan2(dy, dx)
    sin_a = max(-0.99, min(0.99, (r1 - r2) / d))
    alpha = math.acos(sin_a)
    pts = []
    # Arc around end 2
    a2_start = ang0 - alpha
    a2_end = ang0 + alpha
    for k in range(33):
        a = a2_start + (a2_end - a2_start) * k / 32.0
        pts.append((x2 + r2 * math.cos(a), y2 + r2 * math.sin(a)))
    # Arc around end 1
    a1_start = ang0 + alpha
    a1_end = ang0 + 2 * math.pi - alpha
    for k in range(33):
        a = a1_start + (a1_end - a1_start) * k / 32.0
        pts.append((x1 + r1 * math.cos(a), y1 + r1 * math.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=OBJ_COL, lw=1.15))


def _draw_dbore_2d(ax, cx, cy, rot_deg=45.0, scale=1.0):
    """Draw exact 1/4" D-bore (R=3.295, flat=1.825) + 2x Ø3.40 (R=1.70) dogbones rotated by rot_deg."""
    r = 3.295 * scale
    fz = 1.825 * scale
    db_r = 1.70 * scale
    yc = math.sqrt(max(0.01, r * r - fz * fz))
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def xform(px, py):
        return (cx + px * ca - py * sa, cy + px * sa + py * ca)

    # D-profile polygon
    ang_c = math.atan2(fz, yc)
    pts = []
    # Arc from pi - ang_c to 2*pi + ang_c (the round portion below flat y=fz)
    a_s, a_e = math.pi - ang_c, 2.0 * math.pi + ang_c
    for k in range(49):
        a = a_s + (a_e - a_s) * k / 48.0
        pts.append(xform(r * math.cos(a), r * math.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    # Two Ø3.40 mm dogbone reliefs at the D-corners
    for sgn in (-1.0, 1.0):
        dc = xform(sgn * (yc - 0.55 * scale), fz - 0.55 * scale)
        ax.add_patch(Circle(dc, db_r, facecolor="white", edgecolor=OBJ_COL, lw=0.7))
    # Re-draw inner white fill cleanly so dogbone arcs blend seamlessly
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor="none"))
    for sgn in (-1.0, 1.0):
        dc = xform(sgn * (yc - 0.55 * scale), fz - 0.55 * scale)
        ax.add_patch(Circle(dc, db_r - 0.12 * scale, facecolor="white", edgecolor="none"))


def build_page_7_cranks_tiebar_dwg(pdf):
    """Page 7: Shop Engineering Drawings for M5, M6, M7 + 5X Enlarged 1/4" D-Bore Detail."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 7, 8,
        "MACHINED PART DRAWINGS — M5 (UPPER BELLCRANK), M6 (LOWER CRANK), M7 (TIE-BAR) & DETAIL D (1/4\" D-BORE)"
    )

    # --- TOP-LEFT CARD: M5 Crank_Arm_Upper_Bellcrank ---
    _draw_part_card(ax, 0.38, 4.10, 5.04, 3.22, "M5", "CRANK_ARM_UPPER_BELLCRANK",
                    "QTY: 1  |  S1: 1/4\" [6.35] 6061-T6  |  ALODINE")

    ax5 = fig.add_axes([0.045, 0.50, 0.44, 0.315])
    ax5.set_aspect("equal")
    ax5.axis("off")
    # Draw horizontally along arm axis: center shaft @ (0, 0), Tie-Bar ear @ (-18, 0), Spring ear @ (+18, 0)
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

    # --- BOTTOM-LEFT CARD: M6 Crank_Arm_Lower ---
    _draw_part_card(ax, 0.38, 0.68, 5.04, 3.28, "M6", "CRANK_ARM_LOWER",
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

    # --- TOP-RIGHT CARD: M7 Linkage_TieBar ---
    _draw_part_card(ax, 5.58, 4.10, 5.04, 3.22, "M7", "LINKAGE_TIEBAR (SWIVEL @ 62% -> 0 CLASH)",
                    "QTY: 1  |  S1 STEP: 1/8\" [3.18] 6061-T6")

    ax7 = fig.add_axes([0.515, 0.50, 0.44, 0.315])
    ax7.set_aspect("equal")
    ax7.axis("off")
    # Draw horizontally: lower pivot @ (0, 0), swivel @ (24.80, 0), upper pivot @ (40.00, 0)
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
    _leader(ax7, (24.80, -2.6), (25.0, -17.0), "3X #9 DRILL (Ø4.98 / 0.196\") THRU\nCENTER HOLE = B6 CABLE SWIVEL (62% UP FROM LOWER)", fs=4.7, ha="center")
    txt(ax7, 20.0, 21.5, "THICKNESS = 3.18 mm [0.125\"] (STEP-FACE FROM S1 1/4\" PLATE)", color=SLATE,
        fontsize=4.8, fontweight="bold", ha="center")
    ax7.set_xlim(-22, 54)
    ax7.set_ylim(-21, 24)

    # --- BOTTOM-RIGHT CARD: DETAIL D (5X) — 1/4" D-BORE WITH Ø3.40 mm DOGBONES ---
    _draw_part_card(ax, 5.58, 0.68, 5.04, 3.28, "D", "DETAIL D (5X) — 1/4\" D-BORE (M5 & M6)",
                    "Ø3.40 DOGBONES  |  +0.12 mm SLIP")

    axd = fig.add_axes([0.525, 0.095, 0.425, 0.315])
    axd.set_aspect("equal")
    axd.axis("off")
    # Draw surrounding hub circle (R=7.4 mm) + D-bore rotated 0 deg locally with 45 deg arm axis line shown!
    axd.add_patch(Circle((0, 0), 7.4, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    _draw_dbore_2d(axd, 0.0, 0.0, rot_deg=0.0, scale=1.0)
    # Reference shaft centerlines (horizontal = Vane 0 deg flat!)
    axd.plot([-9.5, 9.5], [0, 0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    axd.plot([0, 0], [-8.8, 8.8], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    # Show 45 deg Crank Arm Centerline!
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
    """Page 8: Shop Engineering Drawings for M8 (Louver_Vane_Flat, Qty 2) & M9 (Pivot_Shaft, Qty 2)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 8, 8,
        "MACHINED PART DRAWINGS — M8 (LOUVER_VANE_FLAT, QTY 2) & M9 (PIVOT_SHAFT, QTY 2 IDENTICAL)"
    )

    # --- TOP CARD: M8 Louver_Vane_Flat (Qty 2, Stock S2) ---
    _draw_part_card(ax, 0.38, 4.28, 10.24, 3.04, "M8", "LOUVER_VANE_FLAT (CUT & DRILL FROM 1.50\" FLAT BAR)",
                    "QTY: 2  |  STOCK: S2 (0.063\"x1.50\" 6061-T6)  |  ALODINE 1200S")

    ax8 = fig.add_axes([0.045, 0.525, 0.90, 0.295])
    ax8.set_aspect("equal")
    ax8.axis("off")
    L_v, W_v = 206.82, 38.10
    h1_v, h2_v = 47.57, 159.25
    ax8.add_patch(Rectangle((0, 0), L_v, W_v, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax8.plot([-5, L_v + 5], [W_v / 2.0, W_v / 2.0], color=CL_COL, lw=0.45, ls=(0, (8, 2, 2, 2)))
    for hx in (h1_v, h2_v):
        ax8.add_patch(Circle((hx, W_v / 2.0), 4.32 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax8, hx, W_v / 2.0, 3.6, lw=0.45)

    _dim_h(ax8, 0.0, L_v, 52.0, W_v, W_v, "206.82 [8.143\"] ±0.40 mm (±0.015\")", fs=5.5)
    _dim_h(ax8, 0.0, h1_v, 44.5, W_v, W_v / 2.0, "47.57 [1.873\"]", fs=5.1)
    _dim_h(ax8, h1_v, h2_v, 44.5, W_v / 2.0, W_v / 2.0, "111.68 [4.397\"] HOLE PITCH", fs=5.2)
    _dim_h(ax8, h2_v, L_v, 44.5, W_v / 2.0, W_v, "47.57 [1.873\"]", fs=5.1)
    _dim_v(ax8, 0.0, W_v, -12.0, 0.0, 0.0, "38.10\n[1.500\"]", fs=5.2, rot=0, text_dx=-8.5)
    _dim_v(ax8, 0.0, W_v / 2.0, L_v + 10.0, L_v, h2_v, "19.05 [0.750\"]", fs=5.0, rot=0, text_dx=12.5)
    _leader(ax8, (h2_v, W_v / 2.0 - 2.3), (174.0, -8.5), "2X #18 DRILL (Ø4.32 mm / Ø0.170\") THRU\nFOR B3 #8-32 WIRE-LOCKING SHCS", fs=5.0)
    # Front thickness edge view below
    ax8.add_patch(Rectangle((0, -14.5), L_v, 2.2, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=0.95))
    for hx in (h1_v, h2_v):
        ax8.plot([hx - 2.16, hx - 2.16], [-14.5, -12.3], color=OBJ_COL, lw=0.65, ls="--")
        ax8.plot([hx + 2.16, hx + 2.16], [-14.5, -12.3], color=OBJ_COL, lw=0.65, ls="--")
    _leader(ax8, (18.0, -13.4), (35.0, -19.5), "THICKNESS = 1.60 mm [0.063\"] STANDARD STOCK  |  DEBURR ALL EDGES CLEANLY (ZERO RIVETS)", fs=4.9)
    ax8.set_xlim(-30, 245)
    ax8.set_ylim(-23, 58)

    # --- BOTTOM CARD: M9 Pivot_Shaft (Qty 2 Identical, Stock S3) ---
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.46, "M9", "PIVOT_SHAFT (BOTH SHAFTS 100% IDENTICAL — CONTINUOUS D-FLAT)",
                    "QTY: 2  |  STOCK: S3 (1/4\" 303 SS ROD)  |  PASSIVATED")

    ax9 = fig.add_axes([0.045, 0.095, 0.72, 0.34])
    ax9.set_aspect("equal")
    ax9.axis("off")
    L_s = 254.88
    h1_s, h2_s = 77.55, 189.23
    # Top View (looking straight down onto continuous D-flat; draw shaft visually 1.6x diameter for clarity? Actually 6.35 mm vs 255 mm is clean!)
    # Draw Top View @ Y=[18..24.35] and Front Side View @ Y=[-8..-1.65] so both the flat width & flat depth are clear!
    y_top0, y_fr0 = 22.0, -8.0
    d_vis = 8.0  # slightly enlarged visual diameter (6.35 mm nominal) so holes & flat are razor-clear
    # Top view
    ax9.add_patch(Rectangle((0, y_top0), L_s, d_vis, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    # Continuous D-flat edges on top view
    ax9.plot([0, L_s], [y_top0 + 1.2, y_top0 + 1.2], color=SLATE, lw=0.6)
    ax9.plot([0, L_s], [y_top0 + d_vis - 1.2, y_top0 + d_vis - 1.2], color=SLATE, lw=0.6)
    ax9.plot([-5, L_s + 5], [y_top0 + d_vis / 2.0, y_top0 + d_vis / 2.0], color=CL_COL, lw=0.45, ls=(0, (8, 2, 2, 2)))
    for hx in (h1_s, h2_s):
        ax9.add_patch(Circle((hx, y_top0 + d_vis / 2.0), 2.35, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax9, hx, y_top0 + d_vis / 2.0, 3.8, lw=0.42)

    # Front Side View showing continuous 1.45 mm [0.057"] skim flat step along full length!
    ax9.add_patch(Rectangle((0, y_fr0), L_s, d_vis * (4.90 / 6.35), facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    ax9.plot([0, L_s], [y_fr0 + d_vis, y_fr0 + d_vis], color=MUTED, lw=0.55, ls=":")  # original round OD ref
    for hx in (h1_s, h2_s):
        ax9.plot([hx - 2.16, hx - 2.16], [y_fr0, y_fr0 + d_vis * (4.90 / 6.35)], color=OBJ_COL, lw=0.7, ls="--")
        ax9.plot([hx + 2.16, hx + 2.16], [y_fr0, y_fr0 + d_vis * (4.90 / 6.35)], color=OBJ_COL, lw=0.7, ls="--")
        ax9.plot([hx, hx], [y_fr0 - 2.5, y_fr0 + d_vis + 2.5], color=CL_COL, lw=0.42, ls=(0, (5, 2, 1.5, 2)))

    _dim_h(ax9, 0.0, L_s, 49.0, y_top0 + d_vis, y_top0 + d_vis, "254.88 [10.035\"] OVERALL (2X FROM ONE 24\" ROD S3 -> 3.9\" SPARE)", fs=5.2)
    _dim_h(ax9, 0.0, h1_s, 39.5, y_top0 + d_vis, y_top0 + d_vis, "77.55 [3.053\"] (CRANK END)", fs=4.9)
    _dim_h(ax9, h1_s, h2_s, 39.5, y_top0 + d_vis, y_top0 + d_vis, "111.68 [4.397\"] PITCH", fs=5.0)
    _dim_h(ax9, h2_s, L_s, 39.5, y_top0 + d_vis, y_top0 + d_vis, "65.65 [2.585\"]", fs=4.9)
    _leader(ax9, (h1_s, y_top0 + 1.5), (108.0, 12.0), "2X #18 DRILL (Ø4.32 / 0.170\") THRU\nPERPENDICULAR TO CONTINUOUS FLAT", fs=4.8)
    _leader(ax9, (22.0, y_fr0 + d_vis * (4.90 / 6.35)), (48.0, -17.5), "CONTINUOUS 1.45 ±0.05 mm [0.057\" ±0.002\"] SKIM FLAT ALONG FULL LENGTH (SEE SECTION A-A)", fs=4.8)
    txt(ax9, -12.0, y_top0 + d_vis / 2.0, "TOP\nVIEW", color=SLATE, fontsize=4.8, fontweight="bold", ha="center", va="center")
    txt(ax9, -12.0, y_fr0 + d_vis / 2.0, "SIDE\nVIEW", color=SLATE, fontsize=4.8, fontweight="bold", ha="center", va="center")
    ax9.set_xlim(-22, 265)
    ax9.set_ylim(-23, 55)

    # Right side: SECTION A-A (5X End Cross-Section of 1/4" D-Flat Shaft)
    ax9s = fig.add_axes([0.77, 0.105, 0.19, 0.32])
    ax9s.set_aspect("equal")
    ax9s.axis("off")
    r_s = 3.175
    fz_s = 1.725
    yc_s = math.sqrt(r_s * r_s - fz_s * fz_s)
    ang_s = math.atan2(fz_s, yc_s)
    pts_s = []
    for k in range(49):
        a = (math.pi - ang_s) + (math.pi + 2 * ang_s) * k / 48.0
        pts_s.append((r_s * math.cos(a), r_s * math.sin(a)))
    ax9s.add_patch(Polygon(pts_s, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.2))
    # Dotted original full OD arc above flat
    ax9s.add_patch(Arc((0, 0), 2 * r_s, 2 * r_s, angle=0, theta1=math.degrees(ang_s), theta2=180 - math.degrees(ang_s),
                       color=MUTED, lw=0.75, ls=":"))
    # Hidden #18 vertical hole lines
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
        d["Title"] = "1977 Piper Turbo Arrow III (TSIO-360) Oil Cooler Restrictor — Rev V6 Verified BOM & MR-1 CNC Drawings"
        d["Author"] = "Antigravity CAD Engineering"
        build_page_1_exploded(pdf)
        build_page_2_details(pdf)
        build_page_3_mr1_cnc(pdf)
        build_page_4_bom(pdf)
        build_page_5_rails_dwg(pdf)
        build_page_6_sideplates_dwg(pdf)
        build_page_7_cranks_tiebar_dwg(pdf)
        build_page_8_vanes_shafts_dwg(pdf)
    print(f"Generated Rev V6 8-page PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
