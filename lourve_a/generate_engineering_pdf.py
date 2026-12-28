"""
Generate an 8-Page Production Engineering Drawing, Rev V10 Simplified
Ultra-Low-Profile Zero-Protrusion 2-Chamber Drop-In Riveted Frame (Ch1+Ch2 Only;
Compact Ch3 Tie-Plate, Only 2 Fixed Anchors on M4, Cable Exit ~1" Below Div2),
Verified McMaster/Aircraft Spruce BOM (with MAC's Hardware Fargo, ND
Cross-Reference) & Dimensioned Shop Drawings (M1-M10) PDF Package for the
1977 Piper Turbo Arrow III (PA-28R-201T, Continental TSIO-360) Oil Cooler
Airflow Restrictor.

Callout Cross-Reference System:
  - M1..M10 (Navy)       -> Sheet 3 Summary & Sheets 5-8 Shop Drawings (Stock S1-S4)
  - B1..B9  (Amber/Gold) -> Sheet 4 Purchased Hardware BOM (1-to-1 exact order)
  - B10     (Crimson)    -> Sheet 4 MS20995C32 Safety Wire & MS24665-132 Cotters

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

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
VIEWS_DIR = "/home/nlbutts/.gemini/antigravity/brain/2b7347f9-d630-45b5-8a95-983f59688ee9/scratch/pdf_views_v12"
MR1_NEST_PNG = os.path.join(THIS_DIR, "mr1_cam", "mr1_s1_plate_nest.png")
OUT_PDF = os.path.join(THIS_DIR, "Piper_Turbo_Arrow_III_Oil_Cooler_Restrictor_Package.pdf")
TOTAL_SHEETS = 9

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
    txt(ax, 0.45, 7.96, "1977 PIPER TURBO ARROW III (PA-28R-201T / TSIO-360)  —  OIL COOLER RESTRICTOR (REV V12 COUNTER-ROTATING)",
        color="white", fontsize=8.6, fontweight="bold", va="center")
    txt(ax, 10.55, 7.96, f"SHEET {sheet_num} OF {total_sheets}",
        color="#93C5FD", fontsize=9.2, fontweight="bold", va="center", ha="right")
    txt(ax, 0.45, 7.56, sheet_title, color=NAVY, fontsize=8.5, fontweight="bold", va="center")
    ax.plot([0.30, 10.70], [7.43, 7.43], color=BORDER, linewidth=0.8)

    ax.plot([0.30, 10.70], [0.58, 0.58], color=NAVY, linewidth=0.9)
    txt(ax, 0.42, 0.44, "REV V12+ VERIFIED: 0 Clashes (0°–90°)  |  M1–M4 Beveled (0.75x45°, R3.5 Fillets)  |  Pro 6061 MR-1 CAM (13 .nc)  |  M1–M10 / B1–B10",
        color=MUTED, fontsize=5.85, va="center")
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
                elif sval == "B10":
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
    """Page 1: Rev V12 20-Balloon Exploded View (M1-M10 Navy -> Sh 3/5-8; B1-B10 Gold/Red -> Sh 4)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 1, TOTAL_SHEETS,
        "REV V12 EXPLODED ASSEMBLY — COUNTER-ROTATING SELF-OPENING VANES & DROP-DOWN TOPRAIL: M1–M10 & B1–B10"
    )

    img = Image.open(os.path.join(VIEWS_DIR, "fig_exploded.png"))
    w_im, h_im = img.size
    ax_img = fig.add_axes([0.04, 0.312, 0.92, 0.548])
    ax_img.imshow(img)
    ax_img.set_xlim(w_im * 0.05, w_im * 0.97)
    ax_img.set_ylim(h_im * 0.87, h_im * 0.01)
    ax_img.axis("off")

    def gp(gx, gy_bot):
        return (w_im * gx / 100.0, h_im * (100.0 - gy_bot) / 100.0)

    balloons = [
        # --- Machined Parts (M1-M10 -> Sheet 3 & Sheets 5-8) ---
        ("M1",  gp(42, 85), gp(42, 95)),   # Shutter_TopRail (w/ drop-down core support curtains!)
        ("M2",  gp(36, 37), gp(31, 20)),   # Shutter_FrontRail (2x front ears)
        ("M3",  gp(14, 67), gp(9,  80)),   # Shutter_LeftSidePlate (Ch1 flat)
        ("M4",  gp(58, 55), gp(60, 76)),   # Shutter_RightSidePlate (Center + Rear tabs)
        ("M5",  gp(69, 55), gp(69, 73)),   # Crank_Arms M5a/M5b (R=14 mm, Csk!)
        ("M6",  gp(80, 44), gp(82, 26)),   # Reversing_Rocker (Center 1/8" 4-hole rocker!)
        ("M7",  gp(76, 48), gp(76, 66)),   # Straight Links M7a/M7b (Link 1 & Link 2)
        ("M8",  gp(31, 61), gp(13, 44)),   # Counter-Rotating Split Vanes (Ch1 & Ch2, 4x)
        ("M9",  gp(42, 65), gp(32, 74)),   # Pivot_Shaft (2x Identical 8.58" 303 SS)
        ("M10", gp(24, 77), gp(17, 88)),   # Corner_Angle_Bracket (4x 7/8" L)
        # --- Purchased BOM Items (B1-B10 -> Sheet 4 in exact ascending order!) ---
        ("B1",  gp(54, 71), gp(55, 88)),   # 16x AN426AD4-9 Flush Rivets
        ("B2",  gp(20, 70), gp(11, 61)),   # 4x SAE 841 Flanged Bushings ONLY!
        ("B3",  gp(39, 44), gp(46, 20)),   # 8x #8-32x1/2" Wire-Lock SHCS + MS21042-08
        ("B4",  gp(66, 56), gp(65, 67)),   # 1-Pc 303 SS Clamp Collars + 1/4" Washers
        ("B5",  gp(74, 34), gp(68, 20)),   # Flush MS24694-S Screws + Al Spacers + Castle Nuts
        ("B6",  gp(78, 35), gp(75, 20)),   # Wire Swivel (05-15090) + AN320-3 Castle Nut
        ("B7",  gp(87, 48), gp(92, 34)),   # MS21919WCJ4 Adel Clamp (Tang Down, ~1" Below Div2!)
        ("B8",  gp(91, 61), gp(94, 72)),   # 1/4" PTFE Push-Pull Cable (Thru Ch3 Firewall)
        ("B9",  gp(88, 53), gp(86, 82)),   # 302 SS Spring (7749N198) + Rear Post/Nuts
        ("B10", gp(83, 37), gp(89, 22)),   # MS20995C32 (.032") SS Safety Wire + Cotters
    ]

    for code, (tx, ty), (bx, by) in balloons:
        if code.startswith("M"):
            fc, ec = NAVY, "#60A5FA"
        elif code == "B10":
            fc, ec = RED, "#FCA5A5"
        else:
            fc, ec = AMBER_DARK, AMBER_EDGE
        ax_img.annotate(
            code,
            xy=(tx, ty),
            xytext=(bx, by),
            ha="center",
            va="center",
            fontsize=6.5,
            fontweight="bold",
            color="white",
            bbox=dict(boxstyle="circle,pad=0.18", facecolor=fc, edgecolor=ec, linewidth=1.0),
            arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", color=SLATE, lw=0.80, shrinkA=7, shrinkB=2),
        )

    # Box 1: M1-M10 Machined Parts (Sheet 3 & Sheets 5-8)
    ax.add_patch(Rectangle((0.38, 0.66), 2.94, 2.00, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.38, 2.45), 2.94, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.45, 2.555, "MACHINED PARTS (M1–M10  ->  SH 3 & 5–8)", color="white", fontsize=6.0, fontweight="bold", va="center")

    mach_key = [
        ("M1",  "Shutter_TopRail (Drops onto Core! S1)"),
        ("M2",  "Shutter_FrontRail (2x Ch1/Ch2 ears, S1)"),
        ("M3",  "Shutter_LeftSidePlate (Ch1 3.70\", S1)"),
        ("M4",  "Shutter_RightSidePlate (Center+Rear, S1)"),
        ("M5",  "Crank_Arms M5a/M5b (R=14, Csk! S1)"),
        ("M6",  "Reversing_Rocker (4-Hole Center, S1)"),
        ("M7",  "Straight Links M7a/M7b (33.2/25.3, S1)"),
        ("M8",  "Opposing Vanes (76.6 & 77.2x37.2, S2)"),
        ("M9",  "Pivot_Shaft (2x 1/4\"x8.58\" 303 SS, S3)"),
        ("M10", "Corner_Angle_Bracket (4x 7/8\" L, S4)"),
    ]
    for i, (code, desc) in enumerate(mach_key):
        ly = 2.34 - i * 0.176
        txt(ax, 0.56, ly, code, color="white", fontsize=4.85, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.12", facecolor=NAVY, edgecolor="none"))
        txt(ax, 0.76, ly, desc, color=TEXT, fontsize=5.0, va="center")

    # Box 2: B1-B10 Purchased BOM (Sheet 4)
    ax.add_patch(Rectangle((3.40, 0.66), 4.46, 2.00, facecolor=LIGHT_BG, edgecolor=AMBER_DARK, linewidth=0.85))
    ax.add_patch(Rectangle((3.40, 2.45), 4.46, 0.21, facecolor=AMBER_DARK, edgecolor="none"))
    txt(ax, 3.48, 2.555, "PURCHASED HARDWARE BOM (B1–B10  ->  SHEET 4 IN EXACT ORDER)", color="white", fontsize=6.0, fontweight="bold", va="center")

    bom_key = [
        ("B1",  "16x AN426AD4-9 (1/8\"x9/16\" Flush Rivets)"),
        ("B2",  "4x SAE 841 Flanged Bushings (6338K411 ONLY!)"),
        ("B3",  "#8-32x1/2\" Wire-Lock SHCS + MS21042-08 (8x)"),
        ("B4",  "303 SS Clamp Collars (6435K32) + 1/4\" Washers"),
        ("B5",  "Link/Rocker MS24694 Flush Screws + Spacers"),
        ("B6",  "Wire Swivel (05-15090) + AN320-3 Castle Nut"),
        ("B7",  "MS21919WCJ4 Adel (Tang Dn) + 1-3/8\" Stdf"),
        ("B8",  "1/4\" PTFE Push-Pull Cable (Thru Ch3 Firewall)"),
        ("B9",  "302 SS Spring (7749N198) + Rear Post/Spacers"),
        ("B10", "MS20995C32 (.032\") SS Safety Wire + Cotters"),
    ]
    for idx, (code, desc) in enumerate(bom_key):
        c, r = idx // 5, idx % 5
        lx = 3.46 + c * 2.21
        ly = 2.27 - r * 0.340
        fc = RED if code == "B10" else AMBER_DARK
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
        ("M1–M4 Edge Bevels:",   "0.75x45° Edge / 1.50x45° Corners"),
        ("M1–M4 Int. Fillets:",  "R3.50 mm (> 1/4\" Mill R3.18!)"),
        ("Rivet Holes (16x):",   "#30 Drill (Ø0.1285\"), 100° Csk"),
        ("D-Bore Relief (M5):",  "Ø0.142\" (R1.80 mm, 1/8\" mill)"),
        ("Peak Height / Core:",  "0.90\" Above Div2 | M1 on Core"),
    ]
    ty = 2.32
    for lbl, val in tol_lines:
        txt(ax, tx0 + 0.07, ty, lbl, color=NAVY, fontsize=5.25, fontweight="bold", va="center")
        txt(ax, tx0 + 1.24, ty, val, color=TEXT, fontsize=5.25, va="center")
        ty -= 0.212

    pdf.savefig(fig)
    plt.close(fig)


def build_page_2_details(pdf):
    """Page 2: Rev V12 Mounted Views + Counter-Rotating Self-Opening Engineering Summary."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 2, TOTAL_SHEETS,
        "REV V12 ENGINE-BAY INSTALLATION — COUNTER-ROTATING BOMB-BAY VANES & TOPRAIL SUPPORT ON CORE"
    )

    panels = [
        ("fig_iso_mounted.png",  [0.038, 0.565, 0.308, 0.285], "A. 3/4 MOUNTED VIEW (BOMB-BAY VANES & CORE SUPPORT)"),
        ("fig_right_detail.png", [0.360, 0.565, 0.302, 0.285], "B. CH3 REVERSING ROCKER, 2X LINKS, SPRING & ADEL"),
        ("fig_left_detail.png",  [0.676, 0.565, 0.286, 0.285], "C. CH1 SIDE — FRONT EARS & TOPRAIL RESTING ON CORE"),
    ]
    for fname, rect, title in panels:
        im = Image.open(os.path.join(VIEWS_DIR, fname))
        pax = fig.add_axes(rect)
        pax.imshow(im)
        pax.axis("off")
        bx, by, bw, bh = rect[0] * 11.0, rect[1] * 8.5, rect[2] * 11.0, rect[3] * 8.5
        ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, edgecolor=BORDER, linewidth=0.8))
        ax.add_patch(Rectangle((bx, by + bh), bw, 0.21, facecolor=SLATE, edgecolor="none"))
        txt(ax, bx + 0.06, by + bh + 0.105, title, color="white", fontsize=5.55, fontweight="bold", va="center")

    im_top = Image.open(os.path.join(VIEWS_DIR, "fig_top_view.png"))
    tax = fig.add_axes([0.038, 0.088, 0.405, 0.425])
    tax.imshow(im_top)
    tax.axis("off")
    ax.add_patch(Rectangle((0.418, 0.72), 4.46, 3.64, fill=False, edgecolor=BORDER, linewidth=0.8))
    ax.add_patch(Rectangle((0.418, 4.36), 4.46, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 0.48, 4.47, "D. TOP VIEW — SYMMETRIC OPPOSING VANES & CH3 FIREWALL EXIT",
        color="white", fontsize=5.7, fontweight="bold", va="center")

    qx, qy, qw, qh = 5.02, 0.72, 5.58, 3.86
    ax.add_patch(Rectangle((qx, qy), qw, qh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((qx, qy + qh - 0.22), qw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, qx + 0.10, qy + qh - 0.11, "REV V12 ENGINEERING SUMMARY — AERODYNAMIC SELF-OPENING & CORE SUPPORT",
        color="white", fontsize=6.4, fontweight="bold", va="center")

    qa_blocks = [
        ("1. Vane 2 Reversed (0° -> -90°) — Twin Bomb-Bay Aerodynamic Self-Opening:",
         "Mirror-symmetric shafts (Z=21.4 & 72.6 mm) carry identical Ch1/Ch2 blades (12.5 up / 24.7 down). Downward (+Y) ram airflow pushes BOTH long inner flaps straight DOWN (+Y) into the cooler (0° OPEN) if the cable breaks, and weathervanes both blades dead-straight open with zero flutter!"),
        ("2. Shutter_TopRail (M1) Drops Down to Rest Flush on OilCooler_Core:",
         "Integral Ch1 (73.0 mm) & Ch2 (66.0 mm) drop-down support curtains (8.00 mm Div1 notch w/ R3.50 fillets) extend 58.86 mm down to Y=+48.76 mm, bearing across 139.0 mm (5.47\") of OilCooler_Core's solid aluminum top header. All M1–M4 edges carry 0.75 mm x 45° bevels & 1.50 mm corner chamfers (zero sharp 90° edges!)."),
        ("3. Center Reversing Rocker (M6) + Fail-Safe Spring (B9a) Add Constructively:",
         "A compact 4-hole 1/8\" Reversing Rocker (M6, pivoted at Y=0, Z=47 on M4) drives Crank 1 (+theta) via Link 1 (exact parallelogram) and Crank 2 (-theta) via Link 2 (45–90° transmission angle!). Both aerodynamic vane torques + rear 302 SS spring (7749N198, L=1.36\"..2.13\") add together to snap vanes OPEN!"),
        ("4. Still Zero 1/2\" Bronze Spacer & Zero Upper Protrusion (YMin = -32.33 mm):",
         "Uses 4x narrow 1/4\" SS washers (1/4\" stack) + 100° flush countersunk MS24694-S screws on M5a/M5b, M6 pivot, and M4 rear anchors. Peak height stays 0.90\" above Div2 rim with Ch3 cable exit ~1\" below Div2 rim (Y=+14.1 mm, Adel tang down)."),
        ("5. Exhaustive All-Pairs 3D Boolean Audit Passed (CLASHES = 0 Across All 9 Angles):",
         "Audited all 24 restrictor/rivet/hardware solids & 7 cooler/baffle solids at 0/15/30/45/60/75/78/82/90°: min vane-vane 1.38 mm (1.80 at 90°), vane-frame 2.25 mm, link-rivet 1.59 mm, fin clearance 43.39 mm (1.71\"), and YMin = -32.33 mm!"),
        ("6. 100% Solid Rivets (B1) + Positive Castle-Nut & Wire-Lock Safetying (B10):",
         "16x AN426AD4-9 flush rivets join M1–M4 via 4x 7/8\" angles (M10). Every AN3/MS24694 joint uses castle safety nuts (AN310-3 / McMaster 91853A510) + MS20995C32 wire; all 8 #8-32 vane SHCS heads face straight UP (-Y) when closed!"),
    ]

    draw_wrapped_blocks(
        ax, qx + 0.10, qy + qh - 0.27, max_chars=101, blocks=qa_blocks,
        hdr_size=5.90, body_size=5.32, hdr_step=0.112, line_step=0.096, block_gap=0.036, indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_3_mr1_cnc(pdf):
    """Page 3: Custom Machined Parts M1-M10 (Exact Rev V12 Dimensions) + Raw Stock S1-S4."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 3, TOTAL_SHEETS,
        "CUSTOM MACHINED PARTS (M1–M10) — REV V12 MR-1 CNC SUMMARY (DETAILED DRAWINGS ON SHEETS 5–8)"
    )

    txt(ax, 0.40, 7.26, "1. ALL CUSTOM MACHINED PARTS (M1–M10 — 100% FLAT 2.5D MR-1 OPS; RAW STOCK S1–S4 ON SHEET 4)",
        color=NAVY, fontsize=7.55, fontweight="bold", va="center")

    headers = ["ID", "Part Name", "Qty", "Stock", "Finished Size (mm / in)", "Material & Finish", "MR-1 CNC Setup, Tools & Key Tolerances"]
    widths = [0.42, 1.62, 0.30, 0.42, 1.70, 1.44, 4.30]
    aligns = ["center", "left", "center", "center", "left", "left", "left"]

    cnc_rows = [
        ["M1",  "Shutter_TopRail (Drop-Dn)", "1", "S1", "169.1 x 81.1 x 6.35 mm\n(6.66\" x 3.19\" x 0.250\")",  "6061-T6 Al (1/4\")\nAlodine 1200S",  "0.75x45° bevels, 1.5x45° corners, R3.50 int. fillets; 58.9 mm Ch1/Ch2 core\ncurtains (73.0/66.0 mm), 8.00 mm Div1 notch; 4x #30 100° csk rivets."],
        ["M2",  "Shutter_FrontRail",         "1", "S1", "169.1 x 60.3 x 6.35 mm\n(6.66\" x 2.375\" x 0.250\")", "6061-T6 Al (1/4\")\nAlodine 1200S",  "0.75x45° bevels, 1.5x45° corners (0.40 break on ears); step-face 2x 16.0 mm\nfront ears to 3/32\" (exact tangency), 2x 5.16x9.0 slots, 4x #30 csk rivets."],
        ["M3",  "Shutter_LeftSidePlate",     "1", "S1", "94.0 x 22.2 x 6.35 mm\n(3.70\" x 0.875\" x 0.250\")",  "6061-T6 Al (1/4\")\nAlodine 1200S",  "0.75x45° edge bevels & 1.5x45° outer corners (clears M10 angle root!); 2x\n3/8\" H7 reamed bushing bores (B2 @ Z=21.4 & 72.6), 4x #30 100° csk holes."],
        ["M4",  "Shutter_RightSidePlate",    "1", "S1", "94.0 x 64.8 x 6.35 mm\n(3.70\" x 2.55\" x 0.250\")",   "6061-T6 Al (1/4\")\nAlodine 1200S",  "0.75x45° edge bevels, 1.5x45° corners & R3.50 tab fillets (ZERO upper ears!):\n2 lower tabs (H1 Rocker, H2 Adel, H3 Spring csk), 2x 3/8\" H7, 4x #30 csk."],
        ["M5",  "Crank_Arms (M5a / M5b)",    "2", "S1", "26.6 x 14.8 x 6.35 mm\n(1.05\" x 0.58\" x 0.250\")",   "6061-T6 Al (1/4\")\nAlodine 1200S",  "R=14.0 mm cranks (M5a @ -82.1°, M5b @ +44.0°): 1/8\" D-bore (Ø3.60 dog-\nbones) + #9 hole 100° csk Ø9.60 inboard; CNC 0.75x45° top bevel (File 06)."],
        ["M6",  "Reversing_Rocker (Center)", "1", "S1", "41.9 x 22.9 x 3.18 mm\n(1.65\" x 0.90\" x 0.125\")",   "6061-T6 Al (1/8\")\nAlodine 1200S",  "1 flat XY op (step-faced from S1): 4x #9 holes (Center pivot 100° csk +X,\nArm 1 Link 1, Arm 2 Link 2/Spring, Cable swivel R=18 -> 0.98\" pull!)."],
        ["M7",  "Straight Links (M7a / M7b)","2", "S1", "L1: 33.21 / L2: 25.26\n(1.31\" / 0.99\" x 0.125\")",  "6061-T6 Al (1/8\")\nAlodine 1200S",  "1 flat XY op (step-faced from S1): 2 simple 10 mm wide flat bars w/ #9\n(Ø4.98) end holes — sit in SAME X plane (never cross!)."],
        ["M8",  "Opposing Vanes (100% Fin)", "4", "S2", "Ch1: 76.6x37.2 (2x)\nCh2: 77.2x37.2 (2x)",           "6061-T6 Al (1/16\")\nAlodine 1200S", "Cut 2x 3.01\" (Ch1) + 2x 3.04\" (Ch2) x 1.465\" from S2 bar (11.9\" spare!);\n2x #18 holes/blade @ 12.50 mm up / 24.70 mm down weathervane pivot!"],
        ["M9",  "Pivot_Shaft (Identical!)",  "2", "S3", "Ø6.35 x 217.8 mm\n(Ø0.250\" x 8.58\" long)",          "303 Free-Mach. SS\nPassivated",     "Soft-jaw op from S3 24\" rod (6.8\" spare!): 1 continuous 0.057\"±0.002\"\nskim flat + 4x #18 holes/shaft (roll Shaft 2 180° for reversed Vane 2!)."],
        ["M10", "Corner_Angle_Bracket",      "4", "S4", "19.05 x 19.05 x 22.2 mm\n(3/4\" x 3/4\" x 0.875\" L)", "6061-T6 Al (1/8\")\nAlodine 1200S",  "Cut 4x 7/8\" from S4 extruded angle (8.5\" spare!): drill 4x #30 (Ø3.26 mm)\nrivet holes/angle (2/leg @ 12.60 mm from heel, 6.35 & 15.88 mm from top)."],
    ]

    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, cnc_rows, row_h=0.340, header_h=0.23,
                           font_size=5.45, col_aligns=aligns, badge_col=0)

    card_y = 0.68
    card_h = cy - card_y - 0.10

    ax.add_patch(Rectangle((0.40, card_y), 4.98, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, card_y + card_h - 0.20), 4.98, 0.20, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, card_y + card_h - 0.10, "CONSOLIDATED RAW METAL STOCK (S1–S4 ON SHEET 4 — ~$62 TOTAL!)",
        color="white", fontsize=6.4, fontweight="bold", va="center")

    stock_blocks = [
        ("S1 — 1/4\"x12\"x12\" 6061-T6511 Plate (McMaster 9246K13, $44.97):",
         "Cuts ALL 9 flat CNC parts (M1 drop-down TopRail, M2–M4, M5a/M5b cranks, M6 Reversing Rocker, and M7a/M7b links) in ONE flat sheet setup on your MR-1!"),
        ("S2 (1/16\"x1-1/2\" or 2\"x24\" 6061-T6, 8975K383) & S3 (1/4\"x24\" 303 SS, 8984K974):",
         "S2 trims/cuts ALL 4 blades (1.465\" chord, 12.1\" used -> 11.9\" spare!). S3 cuts BOTH identical 8.58\" (217.8 mm) 303 SS shafts (6.8\" spare!)."),
        ("S4 — 3/4\"x3/4\"x1/8\" 6061-T6 Extruded Angle, 1 ft (Aircraft Spruce 03-47900-1, ~$6):",
         "Cuts ALL 4 identical 7/8\" (22.23 mm) riveted corner brackets (M10) with 8.5\" spare for practice riveting!"),
    ]
    draw_wrapped_blocks(
        ax, 0.50, card_y + card_h - 0.26, max_chars=86, blocks=stock_blocks,
        hdr_size=5.90, body_size=5.45, hdr_step=0.114, line_step=0.100, block_gap=0.055, indent=0.08
    )

    ax.add_patch(Rectangle((5.54, card_y), 5.06, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((5.54, card_y + card_h - 0.20), 5.06, 0.20, facecolor=SLATE, edgecolor="none"))
    txt(ax, 5.64, card_y + card_h - 0.10, "MR-1 SHOP WORKFLOW & COUNTER-ROTATING ASSEMBLY SEQUENCE",
        color="white", fontsize=6.4, fontweight="bold", va="center")

    tips_blocks = [
        ("1. Flat Plate Nest (M1–M7 — 6 Pro CNC Ops) & 303 SS Shafts (M9):",
         "Spot-drill (T0) -> #30 drill (T1) -> 1/8\" Rough+Finish #9/slots/Ø3.60 D-bores (T2) -> 1/4\" Ramped Step-Face + Ø9.27 bores (T3) -> Ramped Rough+Finish contours w/ tabs (T3) -> Automated 0.75x45° top bevel (T0)!"),
        ("2. Cleco, Match-Drill #30, 100° Countersink & Alodine Before Riveting:",
         "Clamp M1–M4 square with 7/8\" M10 angles, Cleco w/ 1/8\" Clecos, countersink inner faces of M1–M4 100° for flush rivets (B1) + M4 H2/H3 & M5a/b/M6 flush MS24694-S screws. Deburr & Alodine 1200S."),
        ("3. Assemble Reversed Vane 2, Reversing Rocker & Safety-Wire:",
         "Install Shaft 1 w/ flat facing +Z; roll IDENTICAL Shaft 2 180° (flat facing -Z) so both blades mount 12.50 mm short edge UP & swing down open together. Wire all 8 SHCS heads & all castle nuts (B10)."),
    ]
    draw_wrapped_blocks(
        ax, 5.64, card_y + card_h - 0.26, max_chars=88, blocks=tips_blocks,
        hdr_size=5.90, body_size=5.45, hdr_step=0.114, line_step=0.100, block_gap=0.055, indent=0.08
    )

    pdf.savefig(fig)
    plt.close(fig)


def build_page_4_bom(pdf):
    """Page 4: 100%-Verified Rev V12 BOM (S1-S4 & B1-B10) + MAC's Hardware Fargo, ND."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 4, TOTAL_SHEETS,
        "REV V12 VERIFIED BILL OF MATERIALS — RAW STOCK (S1–S4) & PURCHASED HARDWARE (B1–B10) + MAC'S FARGO, ND"
    )

    txt(ax, 0.40, 7.26, "VERIFIED MCMASTER-CARR & AIRCRAFT SPRUCE P/Ns (NO 1/2\" BRONZE SPACER!)  |  MAC'S FARGO: 4200 MAIN AVE, (701) 282-9900",
        color=NAVY, fontsize=6.95, fontweight="bold", va="center")

    headers = ["BOM", "Component / Verified Rev V12 Spec", "Qty", "Verified Flight-Spec Source (McMaster / Aircraft Spruce)", "MAC's Hardware Fargo, ND Cross-Ref (Fit-Up / Bench)", "Est."]
    widths = [0.42, 2.42, 0.30, 3.30, 3.24, 0.52]
    aligns = ["center", "left", "center", "left", "left", "right"]

    bom_rows = [
        ["S1",  "6061-T6511 Al Plate (1/4\"x12\"x12\") -> M1–M7",     "1",  "McMaster 9246K13 ($44.97) or OnlineMetals (~$35)",      "Not stocked in 1/4\" 6061 plate — order McMaster/Online", "$45"],
        ["S2",  "6061-T6 Al Flat Bar (1/16\"x2\"x24\") -> M8a/b",    "1",  "McMaster 8975K383 (2\" bar, trim to 1.465\" on MR-1)",  "Hillman/SteelWorks 1/16\"x2\"x4ft 6063 bar (fit-up)",    "$8"],
        ["S3",  "303 SS Cold-Worked Rod (1/4\"x24\") -> M9",         "1",  "McMaster 8984K974 ($4.42 / 2 ft, ±0.001\", AMS5640)",   "SteelWorks #11270 (1/4\"x3ft Al rod — fit-up only!)",    "$4"],
        ["S4",  "6061-T6 Extruded Angle (3/4\"x3/4\"x1/8\"x1ft)->M10","1", "Aircraft Spruce 03-47900-1 (1 ft cuts 4x 7/8\" M10)",   "Hillman/SteelWorks 3/4\"x1/8\" Al angle (6063 fit-up)",  "$6"],
        ["B1",  "Solid Flush 100° Rivets (1/8\" x 9/16\" 2117-T4)",  "16", "Aircraft Spruce MS20426AD4-9 / AN426AD4-9 (1/8 lb pk)", "MAC's 1/8\" blind pop rivets or #4 screws (fit-up ONLY!)", "$7"],
        ["B2",  "SAE 841 Flanged Bronze Bushing (1/4x3/8x1/4 ONLY!)", "4", "McMaster 6338K411 ($1.48 ea — NO 1/2\" sleeve spacer!)", "Hillman #58100 / #882991 (15/32\" L — trim to 1/4\")",    "$6"],
        ["B3",  "#8-32x1/2\" Wire-Lock SS SHCS + MS21042-08",        "8",  "McMaster 90152A218 (2 pks of 5 @ $8.56) + MS21042-08",  "MAC's Hillman SS #8-32x1/2 SHCS/BHCS + locknut (fit)",   "$21"],
        ["B4a", "1-Pc Clamp-On 303 SS Collar (1/4 IDx11/16 OD)",     "4",  "McMaster 6435K32 ($8.20 ea, 5/16\" W; 316 SS: 9421T3)", "Hillman #58691 (1/4\" single-split clamp, zinc fit-up)", "$33"],
        ["B4b", "1/4\" Narrow SS Washers (7/16\" OD x 0.063\" thk)", "16", "McMaster 98019A115 / AN960C416 (4/shaft = 1/4\" stack)","MAC's Bulk 18-8 SS 1/4\" narrow SAE washers (in stock)",  "$4"],
        ["B5a", "Link/Rocker 100° Flush #10-32 Screws + Castle Nuts","4",  "Spruce MS24694-S (cranks/rocker) + AN3-6 + AN310-3",    "MAC's SS #10-32 Flat-Head & Hex Screws + Nuts (fit-up)", "$12"],
        ["B5b", "Crank 1/2\" & Rocker 1-3/16\" Al Spacers (#10)",    "3",  "McMaster 92510A645 (2x 1/2\") + 92510A649 (1-1/8\"+w)", "Hillman #58406 (1/2\" Al) + 1-1/8\" Al spacer (fit-up)", "$5"],
        ["B6",  "Piper Cable Wire Swivel + #10-32 Shear Castle",     "1",  "Spruce 05-15090 (MC70371-00) + AN320-3 (or 91853A510)", "Aviation-only — order Aircraft Spruce / McFarlane",      "$12"],
        ["B7a", "High-Temp Adel Clamp (1/4\" CRES/Fluorosilicone)",  "1",  "Aircraft Spruce / McFarlane MS21919WCJ4 (450°F, dn)",   "Hillman #881292 (1/4\" rubber clamp — fit-up ONLY!)",    "$4"],
        ["B7b", "Adel 1-3/8\" Standoff + Flush MS24694-S + Castle",  "1",  "McMaster 92510A651 (1-3/8\" Al) + MS24694-S + AN310-3", "Hillman 1-3/8\" Al spacer + SS #10-32x2-1/4\" (fit-up)", "$8"],
        ["B8",  "1/4\" PTFE Push-Pull Cable (~1\" Below Div2 Ch3)",  "1",  "McFarlane Vernier-Assist (PTFE) / Spruce A-790/A-1840", "Aviation-only — order McFarlane / Aircraft Spruce",      "$95"],
        ["B9a", "302 SS Loop-End Spring (0.30\"x1.25\", 2.5 lb/in)", "1",  "McMaster 7749N198 ($22.78/5; L=1.36\"..2.13\" < 2.56\")","MAC's Century C-23 spring drawer (bench fit-up only)",  "$23"],
        ["B9b", "Rear Spring 1-5/8\" & 5/16\" Spacers + Flush/AN3",  "1",  "McMaster 92510A652 (1-1/2\"+w) + 92510A643 + AN310-3",  "Hillman 1-1/2\" & 5/16\" Al spacers + SS #10-32 (fit)",  "$10"],
        ["B10", "MS20995C32 (.032\") SS Safety Wire + Cotters",      "1",  "Aircraft Spruce 05-02685 (1 lb can) + MS24665-132",     "MAC's Hillman 0.032\" SS lock wire / cotter drawer",     "$16"],
    ]

    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, bom_rows, row_h=0.218, header_h=0.22,
                           font_size=5.30, col_aligns=aligns, badge_col=0)

    box_y = 0.68
    box_h = cy - box_y - 0.08

    ax.add_patch(Rectangle((0.40, box_y), 6.52, box_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, box_y + box_h - 0.19), 6.52, 0.19, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, box_y + box_h - 0.095, "VERIFIED SUPPLIER GUIDE — MCMASTER-CARR, AIRCRAFT SPRUCE & MAC'S HARDWARE (FARGO, ND)",
        color="white", fontsize=6.2, fontweight="bold", va="center")

    vendor_blocks = [
        ("• McMaster-Carr (mcmaster.com — ALL P/Ns Verified Live!):",
         "Raw stock S1–S3 (9246K13, 8975K383, 8984K974), flanged bushings (6338K411 ONLY — NO 1/2\" spacer!), 1-pc 303 SS clamp collars (6435K32), 1/4\" narrow SS washers (98019A115), wire-locking #8-32 SHCS (90152A218, 2 pks), #10 Al spacers (92510A643/645/649/651/652), 302 SS spring (7749N198), AND 18-8 SS #10-32 Castle Nuts (91853A510, $12.23/5)!"),
        ("• Aircraft Spruce (aircraftspruce.com) & McFarlane Aviation (mcfarlaneaviation.com):",
         "3/4\"x3/4\"x1/8\" 6061-T6 angle (03-47900-1), MS20426AD4-9 / AN426AD4-9 flush solid rivets, MS24694-S flush #10-32 screws, drilled-shank AN3 bolts, AN310-3/AN320-3 castle nuts, AN960C416/C10L washers, MS21042-08 locknuts, MS21919WCJ4 Adel, swivel 05-15090 (MC70371-00), wire 05-02685 & PTFE cable."),
        ("• MAC's Hardware — 4200 Main Ave, Fargo, ND 58103 | (701) 282-9900 (macshardware.com):",
         "Use 'Let MAC's shop for you' pull-list for bench fit-up TODAY: Hillman #58691 collars, #58100 bronze bearings, 1/4\" narrow SS washers, #58406 & 1-1/8\"–1-1/2\" Al spacers, #881292 clamp, Century C-23 spring, 0.032\" lock wire & SteelWorks 6063 angle/bar/rod!"),
    ]
    draw_wrapped_blocks(
        ax, 0.48, box_y + box_h - 0.24, max_chars=116, blocks=vendor_blocks,
        hdr_size=5.65, body_size=5.20, hdr_step=0.104, line_step=0.091, block_gap=0.036, indent=0.08
    )

    ax.add_patch(Rectangle((7.05, box_y), 3.55, box_h, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((7.05, box_y + box_h - 0.19), 3.55, 0.19, facecolor=GOLD, edgecolor="none"))
    txt(ax, 7.15, box_y + box_h - 0.095, "REV V12 FAIL-SAFE & BOM (~$319)",
        color="white", fontsize=6.25, fontweight="bold", va="center")

    safety_blocks = [
        ("Dual-Redundant Fail-Safe Open (Airflow + Spring):",
         "Even if the cable OR spring fails, downward (+Y) ram airflow pushes BOTH opposing bomb-bay blades straight down to 0° OPEN; the 302 SS spring adds positive return force on the ground!"),
        ("Fit-Up vs. Certified Flight Hardware:",
         "Never fly pop rivets, zinc #58691 collars, EPDM clamps, or 6063 bar; swap 100% to AN426AD4-9 solid rivets, AN/MS/303 SS & Alodined 6061-T6."),
        ("Pre-Flight Check & FAA Approval:",
         "Verify M1 TopRail curtains rest evenly on OilCooler_Core top header & verify Ch3 spark-plug wire clearance; coordinate Form 337 / DER approval with A&P/IA."),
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


def _draw_riveted_rail_plan(ax, include_ears=False, include_core_curtains=False):
    """Draw true-scale XY plan of Rev V12 M1 (TopRail w/ Core Curtains) or M2 (FrontRail): 169.10 x 22.23 mm."""
    L_r, D_f = 169.10, 22.23
    ax.add_patch(Rectangle((0.0, 0.0), L_r, D_f, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    if include_core_curtains:
        # Integral Ch1 (X=3.6..76.6 from M1 left edge x=-1.6 -> 73.0 W) & Ch2 (X=84.6..150.6 -> 66.0 W) drop curtains!
        # Widened 8.00 mm Div1 notch w/ R3.50 internal fillets (> 1/4" endmill R3.175) & 1.50x45° outer corner chamfers!
        drop_h = 58.86
        ax.add_patch(Rectangle((3.60, D_f), 73.00, drop_h, facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.05))
        ax.add_patch(Rectangle((84.60, D_f), 66.00, drop_h, facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.05))
        ax.plot([3.65, 76.55], [D_f, D_f], color="#DCE7F5", lw=1.8)
        ax.plot([84.65, 150.55], [D_f, D_f], color="#DCE7F5", lw=1.8)

    for rx in (3.10, L_r - 3.10):
        for ry in (6.35, 15.88):
            ax.add_patch(Circle((rx, ry), 2.88, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.6, ls="--"))
            ax.add_patch(Circle((rx, ry), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax, rx, ry, 2.3, lw=0.38)

    if include_ears:
        ear_xs = [49.10, 125.30]
        slot_xs = [49.10, 125.30]
        ear_w, y_ear_end, y_slot = 16.00, 60.33, 50.33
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
    """Page 5: Shop Engineering Drawings for M1 (Drop-Down TopRail on Core), M2 (FrontRail) & M10 (Corner Angle)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 5, TOTAL_SHEETS,
        "MACHINED PART DRAWINGS — M1 (DROP-DOWN TOPRAIL ON CORE!), M2 (FRONTRAIL) & M10 (7/8\" CORNER ANGLE)"
    )

    _draw_part_card(ax, 0.38, 4.30, 6.72, 3.02, "M1", "SHUTTER_TOPRAIL (INTEGRAL DROP-DOWN CURTAINS REST ON OILCOOLER_CORE!)",
                    "QTY: 1  |  S1: 1/4\" 6061-T6  |  ALODINE")

    ax1 = fig.add_axes([0.045, 0.515, 0.59, 0.315])
    ax1.set_aspect("equal")
    ax1.axis("off")
    _draw_riveted_rail_plan(ax1, include_ears=False, include_core_curtains=True)
    _dim_h(ax1, 0.0, 169.10, 96.0, 22.23, 22.23, "169.10 [6.657\"] ±0.08 mm OVERALL", fs=5.1)
    _dim_h(ax1, 3.60, 76.60, 88.5, 81.09, 81.09, "73.00 (CH1)", fs=4.6)
    _dim_h(ax1, 84.60, 150.60, 88.5, 81.09, 81.09, "66.00 (CH2)", fs=4.6)
    _dim_h(ax1, 76.60, 84.60, 52.0, 52.0, 52.0, "8.00\nDIV1\n(R3.5)", fs=4.1)
    _dim_v(ax1, 0.0, 81.09, -12.5, 0.0, 3.60, "81.09 [3.193\"]", fs=4.9)
    _dim_v(ax1, 22.23, 81.09, 178.0, 169.1, 150.6, "58.86\nDROP", fs=4.5, rot=0, text_dx=9.5)
    _dim_v(ax1, 0.0, 22.23, 178.0, 169.1, 169.1, "22.23", fs=4.5, rot=0, text_dx=9.5)
    _leader(ax1, (115.0, 81.09), (115.0, 62.0), "RESTS ON OilCooler_Core (Y=48.76)\n0.75x45° EDGES | 1.50x45° CORNERS!", fs=4.35, ha="center")
    txt(ax1, 84.5, -9.0, "ALL M1–M4 EDGES: 0.75x45° BEVEL, 1.50x45° OUTER CORNERS, R3.50 INT. FILLETS (ZERO SHARP 90°!)  |  4X #30 100° CSK RIVETS", color=SLATE,
        fontsize=4.45, fontweight="bold", ha="center")
    ax1.set_xlim(-22, 198)
    ax1.set_ylim(-14, 103)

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
    ax10.add_patch(Rectangle((x0_s, 0.0), 22.23, 19.05, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    ax10.plot([x0_s, x0_s + 22.23], [3.175, 3.175], color=OBJ_COL, lw=0.7)
    for ry in (6.35, 15.88):
        ax10.add_patch(Circle((x0_s + ry, 12.60), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax10, x0_s + ry, 12.60, 2.3, lw=0.38)
    _dim_h(ax10, x0_s, x0_s + 22.23, 25.5, 19.05, 19.05, "22.23 [0.875\"]", fs=4.9)
    _dim_h(ax10, x0_s, x0_s + 6.35, -5.5, 0, 12.6, "6.35", fs=4.5)
    _dim_h(ax10, x0_s + 6.35, x0_s + 15.88, -5.5, 12.6, 12.6, "9.53", fs=4.6)
    _leader(ax10, (x0_s + 15.88, 12.60), (x0_s + 11.0, -12.5), "4X #30 (Ø3.26) THRU (2/LEG)\nWALL = 3.18 [1/8\"] | 2.0D EDGE / 3.0D PITCH", fs=4.4, ha="center")
    ax10.set_xlim(-11, 56)
    ax10.set_ylim(-16, 30)

    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.48, "M2", "SHUTTER_FRONTRAIL (2X STEPPED CH1/CH2 BAFFLE EARS + 4X FLUSH RIVET HOLES)",
                    "QTY: 1  |  S1: 1/4\" 6061-T6  |  EAR STEP: 2.38 mm [3/32\"]  |  ALODINE")

    ax2 = fig.add_axes([0.045, 0.095, 0.67, 0.355])
    ax2.set_aspect("equal")
    ax2.axis("off")
    _draw_riveted_rail_plan(ax2, include_ears=True)
    _dim_h(ax2, 0.0, 49.10, 68.5, 22.23, 50.33, "49.10 [1.933\"]", fs=4.8)
    _dim_h(ax2, 49.10, 125.30, 68.5, 50.33, 50.33, "76.20 [3.000\"] EXACT PITCH", fs=5.0)
    _dim_h(ax2, 0.0, 125.30, 77.0, 22.23, 50.33, "125.30 [4.933\"] (CH2 SLOT FROM M2 LEFT EDGE)", fs=4.9)
    _dim_v(ax2, 0.0, 60.33, -13.0, 0.0, 41.10, "60.33 [2.375\"]", fs=5.2)
    _dim_v(ax2, 0.0, 50.33, 180.0, 169.1, 133.3, "50.33 [1.981\"]", fs=5.0)
    _dim_h(ax2, 117.30, 133.30, 62.5, 60.33, 60.33, "2X 16.00 EAR", fs=4.6)
    _leader(ax2, (129.8, 50.33), (156.0, 40.0), "2X SLOT: 5.16 x 9.00 mm\n(FRONT CH1 & CH2\nBAFFLE SCREWS)", fs=4.6, ha="center")
    _leader(ax2, (49.1, 36.0), (87.2, 37.0), "EAR & SLOT CENTERS:\n49.10 (Ch1), 125.30 (Ch2)\n(3.000\" / 76.20 mm PITCH)", fs=4.65, ha="center")
    txt(ax2, 84.5, -10.5, "0.75x45° RAIL BEVELS (0.40 ON 2.38 EARS), 1.50x45° CORNERS  |  4X #30 100° CSK RIVET HOLES IDENTICAL TO M1 (169.10 OVERALL)",
        color=SLATE, fontsize=4.8, fontweight="bold", ha="center")
    ax2.set_xlim(-25, 198)
    ax2.set_ylim(-15, 85)

    ax2s = fig.add_axes([0.725, 0.115, 0.23, 0.32])
    ax2s.set_aspect("equal")
    ax2s.axis("off")
    zsc = 2.6
    ax2s.add_patch(Rectangle((0.0, 0.0), 22.23, 6.35 * zsc, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax2s.add_patch(Rectangle((22.23, 1.75 * zsc), 38.1, 2.38 * zsc, facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.15))
    ax2s.plot([22.23, 22.23], [1.75 * zsc + 0.3, 4.13 * zsc - 0.3], color="#DCE7F5", lw=1.8)
    ax2s.plot([47.75, 47.75], [1.75 * zsc, 4.13 * zsc], color=OBJ_COL, lw=0.75, ls="--")
    ax2s.plot([52.91, 52.91], [1.75 * zsc, 4.13 * zsc], color=OBJ_COL, lw=0.75, ls="--")
    ax2s.plot([50.33, 50.33], [1.75 * zsc - 3.0, 4.13 * zsc + 3.0], color=CL_COL, lw=0.45, ls=(0, (5, 2, 1.5, 2)))
    _dim_v(ax2s, 0.0, 6.35 * zsc, -7.5, 0.0, 0.0, "6.35\n[0.250\"]", fs=4.9, rot=0, text_dx=-6.5)
    _dim_v(ax2s, 1.75 * zsc, 4.13 * zsc, 67.5, 60.33, 60.33, "2.38\n[3/32\"]", fs=4.9, rot=0, text_dx=7.0)
    _dim_v(ax2s, 0.0, 1.75 * zsc, 35.0, 22.23, 22.23, "1.75 STEP", fs=4.6, rot=0, text_dx=10.5)
    _dim_h(ax2s, 0.0, 22.23, -7.5, 0.0, 0.0, "22.2 RAIL", fs=4.8)
    _dim_h(ax2s, 22.23, 60.33, -7.5, 1.75 * zsc, 1.75 * zsc, "38.1 EAR", fs=4.8)
    txt(ax2s, 30.0, 6.35 * zsc + 13.0, "SIDE SECTION — STEPPED EAR", color=NAVY, fontsize=5.3, fontweight="bold", ha="center")
    txt(ax2s, 30.0, 6.35 * zsc + 8.0, "(Z-SCALE ENLARGED FOR CLARITY)", color=MUTED, fontsize=4.6, ha="center")
    txt(ax2s, 30.0, -17.5, "CLEARANCE ABOVE 1.60 mm\nBAFFLE FLANGE = 0.15 mm", color=SLATE, fontsize=4.6, ha="center")
    ax2s.set_xlim(-20, 84)
    ax2s.set_ylim(-23, 34)

    pdf.savefig(fig)
    plt.close(fig)


def _draw_v10_m4_view(ax):
    """Draw true-scale YZ flat view of Rev V12 M4 (ZERO upper ears, Center + Rear tabs, 94.0 mm L!)."""
    pts = [
        (0.0, 0.0), (22.23, 0.0), (22.23, 40.00), (39.33, 40.00), (39.33, 54.00),
        (22.23, 54.00), (22.23, 79.50), (64.83, 79.50), (64.83, 94.00), (0.0, 94.00)
    ]
    ax.add_patch(Polygon(pts, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))

    for rz in (9.40, 84.60):
        for ry in (6.35, 15.88):
            ax.add_patch(Circle((ry, rz), 2.88, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.6, ls="--"))
            ax.add_patch(Circle((ry, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax, ry, rz, 2.3, lw=0.38)

    for zv in (21.40, 72.60):
        ax.add_patch(Circle((13.00, zv), 9.525 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=1.0))
        _crosshair(ax, 13.00, zv, 5.0, lw=0.45)

    holes = [
        ("H1", 32.33, 47.00, (46.5, 47.0)),
        ("H2", 57.93, 87.50, (71.5, 86.0)),
        ("H3", 30.33, 90.50, (37.0, 97.5)),
    ]
    for lbl, hy, hz, (lx, ly) in holes:
        ax.add_patch(Circle((hy, hz), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax, hy, hz, 3.0, lw=0.38)
        txt(ax, lx, ly, lbl, color=NAVY, fontsize=5.2, fontweight="bold", ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.3))


def _draw_v10_m3_view(ax):
    ax.add_patch(Rectangle((0, 0), 22.23, 94.00, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    for rz in (9.40, 84.60):
        for ry in (6.35, 15.88):
            ax.add_patch(Circle((ry, rz), 2.88, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.6, ls="--"))
            ax.add_patch(Circle((ry, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax, ry, rz, 2.3, lw=0.38)
    for zv in (21.40, 72.60):
        ax.add_patch(Circle((13.00, zv), 9.525 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=1.0))
        _crosshair(ax, 13.00, zv, 5.0, lw=0.45)


def build_page_6_sideplates_dwg(pdf):
    """Page 6: Shop Engineering Drawings for M4 (Rev V12 Ch3 Plate), M3 (Ch1 Flat) & DETAIL R."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 6, TOTAL_SHEETS,
        "MACHINED PART DRAWINGS — M4 (CH3 PLATE — CENTER & REAR TABS), M3 (CH1 FLAT) & DETAIL R"
    )

    _draw_part_card(ax, 0.38, 0.68, 5.72, 6.64, "M4", "SHUTTER_RIGHTSIDEPLATE (FLAT TOP — SYMMETRIC SHAFTS!)",
                    "QTY: 1  |  1/4\" 6061-T6  |  ALODINE 1200S")

    ax4 = fig.add_axes([0.045, 0.285, 0.50, 0.53])
    ax4.set_aspect("equal")
    ax4.axis("off")
    _draw_v10_m4_view(ax4)

    _dim_v(ax4, 0.0, 94.00, -15.5, 0.0, 0.0, "94.00 [3.701\"]", fs=5.1)
    _dim_v(ax4, 0.0, 21.40, -7.5, 0.0, 13.0, "21.40", fs=4.7)
    _dim_v(ax4, 21.40, 72.60, -7.5, 13.0, 13.0, "51.20", fs=4.7)
    _dim_h(ax4, 0.0, 64.83, 105.5, 94.0, 94.0, "64.83 [2.552\"] MAX", fs=5.0)
    _dim_h(ax4, 0.0, 22.23, -10.0, 0.0, 0.0, "22.23 [0.875\"]", fs=4.9)
    _dim_v(ax4, 79.50, 94.00, 74.0, 64.83, 64.83, "14.50", fs=4.7, rot=0, text_dx=6.8)
    _dim_v(ax4, 40.00, 54.00, 54.0, 39.33, 39.33, "14.00", fs=4.7, rot=0, text_dx=6.5)
    _leader(ax4, (17.5, 72.6), (34.0, 64.0), "2X Ø9.525 mm [Ø0.3750\" H7]\nREAMED BORES (Y=13.00)", fs=4.55)
    _leader(ax4, (15.88, 9.40), (34.0, 18.0), "4X #30 (Ø3.26) 100° CSK\nINNER FACE (B1)", fs=4.55)
    txt(ax4, 0.0, 112.0, "<- FLAT TOP | 0.75x45° BEVELS, 1.50x45° CORNERS, R3.50 TAB FILLETS!", color=RED, fontsize=4.55, fontweight="bold", ha="left")
    ax4.set_xlim(-25, 92)
    ax4.set_ylim(-16, 117)

    m4_hdrs = ["Hole", "Function (3X: #9 Drill Ø4.98 / Ø0.196\"; H2/H3 100° Csk Inboard)", "Y Down From Top", "Z From Front"]
    m4_w = [0.44, 2.94, 1.06, 1.06]
    m4_rows = [
        ["H1", "Center Reversing Rocker Pivot Standoff (M6, 1-3/16\" Stdf)",   "32.33 [1.273\"]", "47.00 [1.850\"]"],
        ["H2", "Adel Clamp Standoff (B7b: Tang Down, Cable ~1\" Below Div2)", "57.93 [2.281\"]", "87.50 [3.445\"]"],
        ["H3", "Rear Fail-Safe Spring Post (B9b: 1-5/8\" Stdf, Csk Inboard)", "30.33 [1.194\"]", "90.50 [3.563\"]"],
    ]
    draw_styled_table(ax, 0.49, 1.94, m4_w, m4_hdrs, m4_rows, row_h=0.27, header_h=0.24,
                      font_size=5.15, col_aligns=["center", "left", "center", "center"])

    _draw_part_card(ax, 6.24, 0.68, 4.38, 6.64, "M3", "SHUTTER_LEFTSIDEPLATE (CH1 FLAT)",
                    "QTY: 1  |  1/4\" 6061-T6  |  ALODINE 1200S")

    ax3 = fig.add_axes([0.585, 0.355, 0.365, 0.465])
    ax3.set_aspect("equal")
    ax3.axis("off")
    _draw_v10_m3_view(ax3)
    _dim_v(ax3, 0.0, 94.00, -14.5, 0.0, 0.0, "94.00 [3.701\"]", fs=5.2)
    _dim_v(ax3, 0.0, 21.40, -7.0, 0.0, 13.0, "21.40", fs=4.8)
    _dim_v(ax3, 21.40, 72.60, -7.0, 13.0, 13.0, "51.20", fs=4.8)
    _dim_h(ax3, 0.0, 22.23, 101.0, 94.0, 94.0, "22.23 [0.875\"]", fs=5.1)
    _dim_h(ax3, 6.35, 15.88, -7.5, 9.4, 9.4, "9.53", fs=4.8)
    _dim_v(ax3, 0.0, 9.40, 30.0, 22.23, 15.88, "9.40", fs=4.7, rot=0, text_dx=7.0)
    _dim_v(ax3, 84.60, 94.00, 30.0, 15.88, 22.23, "9.40", fs=4.7, rot=0, text_dx=7.0)
    _leader(ax3, (17.5, 72.6), (31.0, 50.0), "2X Ø0.3750\" H7 REAMED\n(Y = 13.00 FROM TOP)\n0.75x45° EDGE BEVELS\n1.50x45° CORNERS (CLEARS M10)", fs=4.45)
    ax3.set_xlim(-22, 72)
    ax3.set_ylim(-14, 109)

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
    """Page 7: Shop Drawings for M5a/M5b Cranks (R=14), DETAIL D, M6 Center Reversing Rocker & M7a/M7b Links."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 7, TOTAL_SHEETS,
        "MACHINED PART DRAWINGS — M5a/M5b CRANKS, M6 CENTER REVERSING ROCKER, M7a/M7b LINKS & DETAIL D"
    )

    _draw_part_card(ax, 0.38, 4.10, 5.04, 3.22, "M5", "CRANK_ARMS M5a / M5b (COUNTER-ROTATING)",
                    "QTY: 2  |  S1: 1/4\" [6.35] 6061-T6  |  ALODINE")
    ax5 = fig.add_axes([0.045, 0.50, 0.44, 0.315])
    ax5.set_aspect("equal")
    ax5.axis("off")
    _draw_capsule(ax5, 0.0, 0.0, -14.0, 0.0, 7.4, 5.2)
    ax5.plot([-22, 12], [0, 0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    _draw_dbore_2d(ax5, 0.0, 0.0, rot_deg=+44.0, scale=1.0)
    ax5.add_patch(Circle((-14.0, 0.0), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    _crosshair(ax5, -14.0, 0.0, 3.4, lw=0.42)
    _crosshair(ax5, 0.0, 0.0, 4.8, lw=0.42)
    _dim_h(ax5, -14.0, 0.0, 11.5, 0.0, 0.0, "14.00 [0.551\"]", fs=5.1)
    _dim_h(ax5, -19.2, 7.4, 17.5, 0.0, 0.0, "26.60 [1.047\"] OVERALL", fs=5.15)
    _dim_v(ax5, -7.4, 7.4, 14.5, 0.0, 0.0, "R7.40\n(Ø14.80)", fs=4.9, rot=0, text_dx=6.5)
    _leader(ax5, (-14.0, -2.6), (-18.0, -11.5), "1X #9 DRILL (Ø4.98) THRU\n100° CSK Ø9.60 INBOARD (B5a)", fs=4.7)
    _leader(ax5, (2.2, -2.5), (8.0, -11.5), "D-BORE CLOCKING:\nM5a=-82.1° | M5b=+44.0°", fs=4.7)
    txt(ax5, -3.5, -17.5, "IDENTICAL OUTER PROFILE (R14.0) — ONLY D-BORE CLOCKING DIFFERS!", color=SLATE,
        fontsize=4.75, fontweight="bold", ha="center")
    ax5.set_xlim(-31, 34)
    ax5.set_ylim(-20, 22)

    _draw_part_card(ax, 0.38, 0.68, 5.04, 3.28, "D", "DETAIL D (5X) — 1/4\" D-BORE (M5a / M5b)",
                    "Ø3.60 DOGBONES  |  +0.12 mm SLIP")
    axd = fig.add_axes([0.055, 0.095, 0.425, 0.315])
    axd.set_aspect("equal")
    axd.axis("off")
    axd.add_patch(Circle((0, 0), 7.4, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    _draw_dbore_2d(axd, 0.0, 0.0, rot_deg=0.0, scale=1.0)
    axd.plot([-9.5, 9.5], [0, 0], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    axd.plot([0, 0], [-8.8, 8.8], color=CL_COL, lw=0.45, ls=(0, (6, 2, 1.5, 2)))
    axd.plot([-6.8, 6.8], [-6.8, 6.8], color="#2563EB", lw=0.75, ls="--")
    axd.add_patch(Arc((0, 0), 11.5, 11.5, angle=0, theta1=0, theta2=45, color="#2563EB", lw=0.7))
    txt(axd, 8.4, 1.6, "CLOCK PER\nM5a / M5b", color="#2563EB", fontsize=4.8, fontweight="bold", ha="left", va="center")
    _dim_v(axd, 0.0, 1.825, -10.5, 0.0, -2.5, "1.825\n[0.072\"]", fs=4.8, rot=0, text_dx=-4.2)
    _dim_h(axd, -3.295, 3.295, -9.8, 0.0, 0.0, "Ø6.59 [0.259\"] (+0.12 RAD)", fs=4.9)
    _leader(axd, (2.20, 1.28), (10.5, 6.2), "2X Ø3.60 mm (R1.80)\n1/8\" ENDMILL DOGBONES", fs=4.8)
    _leader(axd, (0.0, 1.825), (-11.5, 6.8), "D-FLAT (+0.10 SLIP)\nPARALLEL TO 0° VANE", fs=4.8, ha="right")
    txt(axd, 0.0, -13.0, "SLIPS SMOOTHLY ONTO 1/4\" 303 SS D-SHAFT (M9) ON ±0.003\" MR-1!", color=SLATE,
        fontsize=4.7, fontweight="bold", ha="center")
    axd.set_xlim(-22, 23)
    axd.set_ylim(-14.5, 10.5)

    # Right-Top: M6 Center Reversing Rocker (1/8" 6061-T6, 4 holes!)
    _draw_part_card(ax, 5.58, 3.62, 5.04, 3.70, "M6", "REVERSING_ROCKER (CENTER 4-HOLE PLATE)",
                    "QTY: 1  |  S1 STEP: 1/8\" [3.18] 6061-T6")
    ax6 = fig.add_axes([0.525, 0.445, 0.43, 0.36])
    ax6.set_aspect("equal")
    ax6.axis("off")

    # Local YZ (drawn as X=Z_rel, Y=-Y_rel so UP is -Y, RIGHT is +Z!):
    #   Pivot=(0,0); Arm1=(-13.87,-1.93); Arm2=(+10.07,+9.72); Cable=(-10.32,-14.74)
    p0 = (0.0, 0.0)
    pa1 = (14.0 * math.sin(math.radians(-82.06)), -14.0 * math.cos(math.radians(-82.06)))
    pa2 = (14.0 * math.sin(math.radians(134.0)),  -14.0 * math.cos(math.radians(134.0)))
    pcab = (18.0 * math.sin(math.radians(-35.0)), -18.0 * math.cos(math.radians(-35.0)))

    _draw_capsule(ax6, p0[0], p0[1], pa1[0], pa1[1], 6.4, 5.0)
    _draw_capsule(ax6, p0[0], p0[1], pa2[0], pa2[1], 6.4, 5.0)
    _draw_capsule(ax6, p0[0], p0[1], pcab[0], pcab[1], 6.4, 5.2)
    ax6.add_patch(Polygon([p0, pa1, pcab], closed=True, facecolor=PART_FILL, edgecolor="none"))
    ax6.add_patch(Circle(p0, 5.9, facecolor=PART_FILL, edgecolor="none"))
    ax6.add_patch(Circle(pa1, 4.6, facecolor=PART_FILL, edgecolor="none"))
    ax6.add_patch(Circle(pcab, 4.8, facecolor=PART_FILL, edgecolor="none"))
    # Center pivot 100-deg csk ring
    ax6.add_patch(Circle(p0, 4.80, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.6, ls="--"))
    for (hx, hy) in (p0, pa1, pa2, pcab):
        ax6.add_patch(Circle((hx, hy), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax6, hx, hy, 3.0, lw=0.40)

    _leader(ax6, p0, (14.5, -2.0), "CENTER PIVOT (H1)\n#9 + 100° CSK +X", fs=4.5)
    _leader(ax6, pa1, (-22.0, 9.0), "ARM 1 (R14.0 @ -82.1°)\nTO LINK 1 (M7a)", fs=4.5, ha="right")
    _leader(ax6, pa2, (16.5, 13.0), "ARM 2 (R14.0 @ +134°)\nLINK 2 (M7b) + SPRING B9a", fs=4.5)
    _leader(ax6, pcab, (12.0, -16.5), "CABLE ARM (R18.0 @ -35°)\nWIRE SWIVEL B6 (0.98\" PULL)", fs=4.5)
    txt(ax6, 2.0, -23.5, "ALL 4 HOLES: #9 DRILL (Ø4.98) THRU  |  SHOWN AT 0° OPEN (UP = -Y, RIGHT = +Z)",
        color=SLATE, fontsize=4.5, fontweight="bold", ha="center")
    ax6.set_xlim(-35, 39)
    ax6.set_ylim(-26, 20)

    # Right-Bottom: M7a & M7b Two Straight 1/8" Links!
    _draw_part_card(ax, 5.58, 0.68, 5.04, 2.80, "M7", "STRAIGHT LINKS M7a (FRONT) & M7b (REAR)",
                    "QTY: 1 EA  |  S1 STEP: 1/8\" [3.18] 6061-T6")
    ax7 = fig.add_axes([0.525, 0.095, 0.43, 0.255])
    ax7.set_aspect("equal")
    ax7.axis("off")

    _draw_capsule(ax7, 0.0, 9.0, 33.21, 9.0, 5.0, 5.0)
    for hx in (0.0, 33.21):
        ax7.add_patch(Circle((hx, 9.0), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax7, hx, 9.0, 3.0, lw=0.40)
    _dim_h(ax7, 0.0, 33.21, 18.5, 9.0, 9.0, "33.21 [1.307\"] (M7a — LINK 1 FRONT)", fs=4.8)

    _draw_capsule(ax7, 0.0, -9.0, 25.26, -9.0, 5.0, 5.0)
    for hx in (0.0, 25.26):
        ax7.add_patch(Circle((hx, -9.0), 4.98 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax7, hx, -9.0, 3.0, lw=0.40)
    _dim_h(ax7, 0.0, 25.26, -18.5, -9.0, -9.0, "25.26 [0.994\"] (M7b — LINK 2 REAR)", fs=4.8)

    _dim_v(ax7, 4.0, 14.0, -10.5, 0.0, 0.0, "10.00\n(R5.0)", fs=4.5, rot=0, text_dx=-4.8)
    txt(ax7, 17.0, -24.5, "BOTH LINKS: 2X #9 DRILL (Ø4.98) THRU  |  3.18 mm [1/8\"] THK  |  SAME X PLANE!",
        color=SLATE, fontsize=4.6, fontweight="bold", ha="center")
    ax7.set_xlim(-22, 46)
    ax7.set_ylim(-27, 23)

    pdf.savefig(fig)
    plt.close(fig)


def build_page_8_vanes_shafts_dwg(pdf):
    """Page 8: Shop Drawings for M8a/M8b (Opposing Drop-In Blades, Qty 4) & M9 (Pivot_Shaft, Qty 2, 8.58" L)."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 8, TOTAL_SHEETS,
        "MACHINED PART DRAWINGS — M8a/M8b (OPPOSING BLADES, QTY 4) & M9 (PIVOT_SHAFT, QTY 2 — 8.58\" L)"
    )

    _draw_part_card(ax, 0.38, 4.28, 10.24, 3.04, "M8", "COUNTER-ROTATING DROP-IN BLADES (M8a CH1 x2 & M8b CH2 x2 — 100% FIN HEIGHT!)",
                    "QTY: 4 TOTAL  |  STOCK: S2 (0.063\"x2\" 6061-T6)  |  ALODINE 1200S")
    ax8 = fig.add_axes([0.045, 0.525, 0.90, 0.295])
    ax8.set_aspect("equal")
    ax8.axis("off")

    W_v = 37.20
    y_piv_line = 24.70

    L1 = 76.55
    ax8.add_patch(Rectangle((0, 0), L1, W_v, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax8.plot([-4, L1 + 4], [y_piv_line, y_piv_line], color=CL_COL, lw=0.45, ls=(0, (8, 2, 2, 2)))
    for hx in (18.00, L1 - 18.00):
        ax8.add_patch(Circle((hx, y_piv_line), 4.32 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax8, hx, y_piv_line, 3.5, lw=0.45)
    _dim_h(ax8, 0.0, L1, 51.0, W_v, W_v, "76.55 [3.014\"]  (M8a CH1 — QTY 2)", fs=5.2)
    _dim_h(ax8, 0.0, 18.00, 43.5, W_v, y_piv_line, "18.00", fs=4.7)
    _dim_h(ax8, 18.00, L1 - 18.00, 43.5, y_piv_line, y_piv_line, "40.55 PITCH", fs=4.8)
    _dim_h(ax8, L1 - 18.00, L1, 43.5, y_piv_line, W_v, "18.00", fs=4.7)
    _dim_v(ax8, 0.0, W_v, -12.0, 0.0, 0.0, "37.20\n[1.465\"]", fs=5.1, rot=0, text_dx=-8.5)

    x2_0, L2 = 112.0, 77.20
    ax8.add_patch(Rectangle((x2_0, 0), L2, W_v, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.15))
    ax8.plot([x2_0 - 4, x2_0 + L2 + 4], [y_piv_line, y_piv_line], color=CL_COL, lw=0.45, ls=(0, (8, 2, 2, 2)))
    for hx in (x2_0 + 18.00, x2_0 + L2 - 18.00):
        ax8.add_patch(Circle((hx, y_piv_line), 4.32 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax8, hx, y_piv_line, 3.5, lw=0.45)
    _dim_h(ax8, x2_0, x2_0 + L2, 51.0, W_v, W_v, "77.20 [3.039\"]  (M8b CH2 — QTY 2)", fs=5.2)
    _dim_h(ax8, x2_0, x2_0 + 18.00, 43.5, W_v, y_piv_line, "18.00", fs=4.7)
    _dim_h(ax8, x2_0 + 18.00, x2_0 + L2 - 18.00, 43.5, y_piv_line, y_piv_line, "41.20 PITCH", fs=4.8)
    _dim_h(ax8, x2_0 + L2 - 18.00, x2_0 + L2, 43.5, y_piv_line, W_v, "18.00", fs=4.7)
    _dim_v(ax8, y_piv_line, W_v, x2_0 + L2 + 9.0, x2_0 + L2, x2_0 + L2, "12.50 [0.492\"] UP", fs=4.8, rot=0, text_dx=14.5)
    _dim_v(ax8, 0.0, y_piv_line, x2_0 + L2 + 9.0, x2_0 + L2, x2_0 + L2, "24.70 [0.972\"] DROP", fs=4.8, rot=0, text_dx=15.5)

    _leader(ax8, (x2_0 + 18.0, y_piv_line - 2.3), (105.0, -9.5), "ALL 4 BLADES: 2X #18 DRILL (Ø4.32 / Ø0.170\") THRU (B3 #8-32 WIRE-LOCK SHCS)\nTHK = 1.60 mm [0.063\"]  |  MOUNT 12.50 mm SHORT EDGE UP (24.70 mm TAIL WEATHERVANES OPEN IN AIRFLOW!)", fs=4.75, ha="center")
    ax8.set_xlim(-28, 226)
    ax8.set_ylim(-18, 58)

    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.46, "M9", "PIVOT_SHAFT (BOTH SHAFTS 100% IDENTICAL — ROLL SHAFT 2 180° FOR REVERSED VANE 2!)",
                    "QTY: 2  |  STOCK: S3 (1/4\" 303 SS ROD)  |  PASSIVATED")
    ax9 = fig.add_axes([0.045, 0.095, 0.72, 0.34])
    ax9.set_aspect("equal")
    ax9.axis("off")
    L_s = 217.85
    holes_s = [41.39, 81.94, 121.54, 162.74]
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

    _dim_h(ax9, 0.0, L_s, 49.0, y_top0 + d_vis, y_top0 + d_vis, "217.85 [8.577\"] OVERALL (2X FROM ONE 24\" ROD S3 -> 6.8\" SPARE!)", fs=5.15)
    _dim_h(ax9, 0.0, holes_s[0], 39.0, y_top0 + d_vis, y_top0 + d_vis, "41.39", fs=4.7)
    _dim_h(ax9, holes_s[0], holes_s[1], 39.0, y_top0 + d_vis, y_top0 + d_vis, "40.55 (Ch1)", fs=4.7)
    _dim_h(ax9, holes_s[1], holes_s[2], 39.0, y_top0 + d_vis, y_top0 + d_vis, "39.60 (Div1)", fs=4.7)
    _dim_h(ax9, holes_s[2], holes_s[3], 39.0, y_top0 + d_vis, y_top0 + d_vis, "41.20 (Ch2)", fs=4.7)
    _dim_h(ax9, holes_s[3], L_s, 39.0, y_top0 + d_vis, y_top0 + d_vis, "55.11 (CH3 END)", fs=4.7)
    _leader(ax9, (holes_s[1], y_top0 + 1.5), (105.0, 12.0), "4X #18 DRILL (Ø4.32 / 0.170\") THRU PERPENDICULAR TO CONTINUOUS FLAT", fs=4.75)
    _leader(ax9, (20.0, y_fr0 + d_vis * (4.90 / 6.35)), (44.0, -17.5), "CONTINUOUS 1.45 ±0.05 mm [0.057\" ±0.002\"] SKIM FLAT ALONG FULL LENGTH (SEE SECTION A-A)", fs=4.75)
    txt(ax9, -11.0, y_top0 + d_vis / 2.0, "TOP\nVIEW", color=SLATE, fontsize=4.8, fontweight="bold", ha="center", va="center")
    txt(ax9, -11.0, y_fr0 + d_vis / 2.0, "SIDE\nVIEW", color=SLATE, fontsize=4.8, fontweight="bold", ha="center", va="center")
    ax9.set_xlim(-21, 231)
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


def build_page_9_mr1_walkthrough(pdf):
    """Page 9: Pro-Grade Langmuir MR-1 CNC Setup, Nested S1 Plate Map, 13 CutControl .nc Programs & Walkthrough."""
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(
        fig, 9, TOTAL_SHEETS,
        "LANGMUIR MR-1 PRO 6061 CAM WALKTHROUGH — SPOT-DRILL, RAMPS, ROUGH/FINISH, CNC BEVELS & 13 .NC FILES"
    )

    # Left-Top: Verified 12"x12" S1 Plate Nest + Parsed G-Code Toolpath Diagram
    lx, ly, lw, lh = 0.38, 2.38, 4.72, 4.94
    ax.add_patch(Rectangle((lx, ly), lw, lh, facecolor="white", edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((lx, ly + lh - 0.22), lw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, lx + 0.08, ly + lh - 0.11, "VERIFIED S1 PLATE NEST & PRO G-CODE TOOLPATHS (mr1_cam/gcode/)",
        color="white", fontsize=5.85, fontweight="bold", va="center")

    im_nest = Image.open(MR1_NEST_PNG)
    nax = fig.add_axes([0.038, 0.285, 0.422, 0.545])
    nax.imshow(im_nest)
    nax.axis("off")

    # Left-Bottom: Pro 6061 Shop Rules & CutControl Safety Checklist
    cx, cy, cw, ch = 0.38, 0.68, 4.72, 1.60
    ax.add_patch(Rectangle((cx, cy), cw, ch, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((cx, cy + ch - 0.20), cw, 0.20, facecolor=GOLD, edgecolor="none"))
    txt(ax, cx + 0.08, cy + ch - 0.10, "PRO 6061 MACHINING & CUTCONTROL SAFETY VERIFICATION (0 VERTICAL PLUNGES!)",
        color="white", fontsize=5.65, fontweight="bold", va="center")

    safety_items = [
        ("• ZERO Straight Vertical Z Plunges (Verified maxRamp <= 7.4°):",
         "All S1/S2 milling ops (03/04/05/08c) use multi-segment climb ramps or 2-stage helices + dedicated rough (+0.20 mm) & full-depth finish passes (0.25 mm floor skim on step-faces)."),
        ("• Single-Tool Files Only — Re-Zero Z0 ONLY After Each Tool Swap:",
         "All 13 .nc files strip M6, G43, G8x canned cycles & K-on-G17. NEVER overwrite G54 X0/Y0 across Files 01->06 on S1; touch off Z0 on the untouched plate edge after swapping T0->T1->T2->T3->T0."),
        ("• Automated CNC 0.75x45° Top Bevel (File 06) + Air-Cut / Flood Coolant:",
         "File 06 bevels M1–M4 & M5a/b 1.00 mm off T0's dead tip while still held by 6x1.8 mm tabs! Preview in CutControl first; run flood (M8) or mist+air on 6061 & FLOOD COOLANT on 303 SS!"),
    ]
    draw_wrapped_blocks(
        ax, cx + 0.08, cy + ch - 0.24, max_chars=84, blocks=safety_items,
        hdr_size=5.35, body_size=4.90, hdr_step=0.096, line_step=0.084, block_gap=0.030, hdr_color="#744210", indent=0.05
    )

    # Right-Top: All 13 Single-Tool CutControl .nc Programs Table
    rx, rw = 5.22, 5.40
    txt(ax, rx, 7.26, "1. PRO-GRADE SINGLE-TOOL MR-1 G-CODE SUITE (13 VERIFIED FILES IN mr1_cam/gcode/ — G21)",
        color=NAVY, fontsize=6.35, fontweight="bold", va="center")

    g_hdrs = ["File (Run Order)", "Cutter (Single Tool)", "RPM / XY / Z", "Pro Operation & Verified Safety"]
    g_w = [1.48, 1.18, 0.90, 1.84]
    g_al = ["left", "left", "center", "left"]
    g_rows = [
        ["01_S1_T0_SpotDrill",       "T0: 1/4\" 90° Spot/Chf",  "5000 | Z=120",     "Spot-drill 16x #30 rivet holes (Z=-1.75 -> Ø3.5)"],
        ["02_S1_T1_No30_Drill",      "T1: #30 Cobalt Drill",    "3600 | Z=140",     "Peck-drill 16x pre-spotted rivet holes (Z=-7.20)"],
        ["03_S1_T2_125EM_Bores",     "T2: 1/8\" 3-Fl Al EM",    "7500 | 340/120",   "Rgh+Fin 13x #9 helix, 2x M2 slots, Ø3.60 D-bores"],
        ["04_S1_T3_250EM_Step",      "T3: 1/4\" 3-Fl Al EM",    "6200 | 600/180",   "Ramped step-face + 0.25 fin floor + Ø9.27 helix"],
        ["05_S1_T3_250EM_Prof",      "T3: Same 1/4\" Al EM",    "6000 | 520/180",   "Ramped Rgh(+0.20)+Fin contours w/ 6x1.8 mm tabs"],
        ["06_S1_T0_Chamfer_45",      "T0: Same 1/4\" 90° Mill", "6500 | 500/180",   "CNC 0.75x45° top bevel M1–M4 & M5 (1mm off tip!)"],
        ["07_Op2_M2_EarStep",        "T3: 1/4\" Al EM (Vise)",  "6200 | 600/180",   "1-way climb 1.75 front ear relief + 0.25 fin floor"],
        ["08a_S2_T0_SpotBlades",     "T0: 1/4\" 90° Spot",      "5000 | Z=120",     "Spot 8x #18 blade holes (Tape+CA glue on S2!)"],
        ["08b_S2_T4_DrillBlades",    "T4: #18 Cobalt Drill",    "3200 | Z=140",     "Peck-drill 8x #18 blade pivot holes (Z=-2.80)"],
        ["08c_S2_T3_TrimBlades",     "T3: 1/4\" 3-Fl Al EM",    "6200 | 520/180",   "Ramped Rgh+Fin 4x blades (37.20 chord, Tape+CA)"],
        ["09a_S3_T3_ShaftFlat",      "T3: 1/4\" 4-Fl AlTiN",    "2800 | 220/75",    "1-way climb 1.45 mm flat on 303 SS (FLOOD!)"],
        ["09b_S3_T0_SpotShaft",      "T0: 1/4\" 90° Spot",      "1800 | Z=75",      "Spot 4x #18 locations on 303 SS flat (zero walk)"],
        ["09c_S3_T4_DrillShaft",     "T4: #18 Cobalt Split-Pt", "1600 | Z=85",      "4x #18 thru-holes (0.0021\"/rev, FLOOD! Run 2x)"],
    ]
    cy_tbl = draw_styled_table(ax, rx, 7.15, g_w, g_hdrs, g_rows, row_h=0.222, header_h=0.21,
                               font_size=4.75, col_aligns=g_al, badge_col=None)

    # Right-Bottom: Step-by-Step MR-1 Operator Walkthrough (5 Steps)
    wy = 0.68
    wh = cy_tbl - wy - 0.08
    ax.add_patch(Rectangle((rx, wy), rw, wh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((rx, wy + wh - 0.20), rw, 0.20, facecolor=SLATE, edgecolor="none"))
    txt(ax, rx + 0.08, wy + wh - 0.10, "2. STEP-BY-STEP PRO LANGMUIR MR-1 SHOP WALKTHROUGH (S1 PLATE -> SECONDARY OPS)",
        color="white", fontsize=5.75, fontweight="bold", va="center")

    walk_blocks = [
        ("Step 1 — Spoilboard, Workholding & G54 Zero:",
         "Bolt flat 1/2\" MDF/HDPE spoilboard to MR-1. Clamp 1/4\"x12\"x12\" 6061-T6511 plate (S1) squarely w/ 6 toe clamps strictly outside the 20 mm red border (add blue tape + CA glue under plate center for zero chatter!). Load T0 (90° spot/chamfer mill) & probe G54 Front-Left-Top (X0, Y0, Z0)."),
        ("Step 2 — Run S1 Plate Sequence (01 -> 02 -> 03 -> 04 -> 05 -> 06):",
         "Run 01 (T0 spot-drill 16x). Swap to T1 (#30), re-zero Z0 ONLY -> run 02. Swap to T2 (1/8\" 3-fl Al), re-zero Z0 -> run 03 (2-stage #9/slots/Ø3.60 D-bores). Swap to T3 (1/4\" 3-fl Al), re-zero Z0 -> run 04 (ramped step-face + Ø9.27 bores) then 05 (ramped rough+finish + 6x1.8 mm tabs). Swap back to T0, re-zero Z0 -> run 06 (automated 0.75x45° top edge bevel on M1–M4 & M5a/b!)."),
        ("Step 3 — Tab Trim, Bottom Edge Break, Op2 M2 Relief (07) & Ream/Csk:",
         "Clip/file tabs flush & hand-chamfer bottom perimeter of M1–M4 (0.75x45° Noga deburr/45° router table). Clamp M2 front-face UP in vise -> run 07 (1-way climb 1.75 mm relief). Hand-ream 4x Ø9.27 bores on M3/M4 w/ 3/8\" H7 reamer; cut all 100° countersinks w/ micro-stop cage."),
        ("Step 4 — Thin S2 Blades (08a/08b/08c w/ Tape+CA) & 303 SS Shafts (09a/09b/09c):",
         "Bond S2 1/16\"x2\" bar flat to spoilboard w/ blue painter's tape + CA glue (zero chatter on thin sheet!) & run 08a->08b->08c. Clamp each 8.58\" 303 SS rod in V-soft-jaws w/ FLOOD COOLANT & run 09a (flat) -> 09b (spot) -> 09c (#18 @ 85 mm/min); repeat for Shaft 2. Customize anytime in mr1_cam/MR1_S1_Plate_CAM.FCStd!"),
    ]
    draw_wrapped_blocks(
        ax, rx + 0.08, wy + wh - 0.24, max_chars=101, blocks=walk_blocks,
        hdr_size=5.35, body_size=4.90, hdr_step=0.095, line_step=0.084, block_gap=0.032, indent=0.05
    )

    pdf.savefig(fig)
    plt.close(fig)


def main():
    with PdfPages(OUT_PDF) as pdf:
        d = pdf.infodict()
        d["Title"] = "1977 Piper Turbo Arrow III (TSIO-360) Oil Cooler Restrictor — Rev V12 Counter-Rotating Self-Opening, Core Support & MR-1 CAM"
        d["Author"] = "Antigravity CAD Engineering"
        build_page_1_exploded(pdf)
        build_page_2_details(pdf)
        build_page_3_mr1_cnc(pdf)
        build_page_4_bom(pdf)
        build_page_5_rails_angle_dwg(pdf)
        build_page_6_sideplates_dwg(pdf)
        build_page_7_cranks_tiebar_dwg(pdf)
        build_page_8_vanes_shafts_dwg(pdf)
        build_page_9_mr1_walkthrough(pdf)
    print(f"Generated Rev V12 9-page PDF (with MR-1 Walkthrough Sheet 9): {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
