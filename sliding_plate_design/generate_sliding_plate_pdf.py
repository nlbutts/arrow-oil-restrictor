"""
Generate a Complete 7-Page Production Engineering Drawing, Verified BOM (with MAC's
Hardware — Fargo, ND Cross-Reference), Dimensioned Shop Drawings (M1-M6 + Detail G
PTFE Guide Stack), & Langmuir MR-1 CAM Walkthrough PDF Package for the
Rev S1 2-Plate Sliding-Gate Oil Cooler Airflow Restrictor (sliding_plate_design/).

Output:
  /home/nlbutts/projects/Arrow/oil-cooler/sliding_plate_design/Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf
"""

import math
import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch
from PIL import Image

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
VIEWS_DIR = "/home/nlbutts/.gemini/antigravity/brain/2b7347f9-d630-45b5-8a95-983f59688ee9/scratch/sliding_views"
MR1_NEST_PNG = os.path.join(THIS_DIR, "mr1_cam", "mr1_sliding_plate_nests.png")
OUT_PDF = os.path.join(THIS_DIR, "Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf")
TOTAL_SHEETS = 7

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
GATE_FILL = "#FDE7D4"
DIM_COL = "#1E3A5F"
CL_COL = "#B91C1C"


def txt(ax, x, y, s, **kw):
    kw.setdefault("parse_math", False)
    return ax.text(x, y, s, **kw)


def draw_wrapped_blocks(ax, x, y_top, max_chars, blocks, hdr_size=6.0, body_size=5.45,
                        hdr_step=0.118, line_step=0.102, block_gap=0.048, hdr_color=NAVY, indent=0.06):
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
    txt(ax, 0.45, 7.96, "1977 PIPER TURBO ARROW III (TSIO-360)  —  2-PLATE SLIDING-GATE OIL COOLER RESTRICTOR (REV S1)",
        color="white", fontsize=8.6, fontweight="bold", va="center")
    txt(ax, 10.55, 7.96, f"SHEET {sheet_num} OF {total_sheets}",
        color="#93C5FD", fontsize=9.2, fontweight="bold", va="center", ha="right")
    txt(ax, 0.45, 7.56, sheet_title, color=NAVY, fontsize=8.4, fontweight="bold", va="center")
    ax.plot([0.30, 10.70], [7.43, 7.43], color=BORDER, linewidth=0.8)
    ax.plot([0.30, 10.70], [0.58, 0.58], color=NAVY, linewidth=0.9)
    txt(ax, 0.42, 0.44, "REV S1 VERIFIED: 0 Clashes (0–19.5 mm)  |  ONLY 5 CNC Parts (0 Cranks/Shafts)  |  500°F PTFE Guides  |  Same Ch3 Cable Exit  |  M1–M6 / B1–B8",
        color=MUTED, fontsize=5.75, va="center")
    txt(ax, 10.58, 0.44, "UNITS: mm [in]  |  FAA Approval Req'd for Certified Flight",
        color=RED, fontsize=6.3, fontweight="bold", va="center", ha="right")
    return ax


def draw_styled_table(ax, x, y_top, col_widths, headers, rows, row_h=0.24, header_h=0.23,
                      font_size=5.6, col_aligns=None, badge_col=None):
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
                bfc = NAVY if (sval.startswith("M") or sval.startswith("S")) else (RED if sval == "B8" else AMBER_DARK)
                txt(ax, tx, cy - row_h / 2.0, sval, color="white", fontsize=font_size - 0.15, fontweight="bold",
                    va="center", ha="center", bbox=dict(boxstyle="round,pad=0.17", facecolor=bfc, edgecolor="none"))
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


def _dim_h(ax, x1, x2, y_dim, y_ref1, y_ref2, label, fs=5.0, text_dy=0.0):
    sgn1 = 1.0 if y_dim >= y_ref1 else -1.0
    sgn2 = 1.0 if y_dim >= y_ref2 else -1.0
    ax.plot([x1, x1], [y_ref1 + sgn1 * 1.2, y_dim + sgn1 * 1.8], color=DIM_COL, lw=0.48)
    ax.plot([x2, x2], [y_ref2 + sgn2 * 1.2, y_dim + sgn2 * 1.8], color=DIM_COL, lw=0.48)
    ax.annotate("", xy=(x1, y_dim), xytext=(x2, y_dim),
                arrowprops=dict(arrowstyle="<|-|>,head_length=0.35,head_width=0.16", color=DIM_COL, lw=0.6))
    txt(ax, 0.5 * (x1 + x2), y_dim + text_dy, label, color=DIM_COL, fontsize=fs, fontweight="bold",
        ha="center", va="center", bbox=dict(facecolor="white", edgecolor="none", pad=0.5))


def _dim_v(ax, y1, y2, x_dim, x_ref1, x_ref2, label, fs=5.0, rot=90, text_dx=0.0):
    sgn1 = 1.0 if x_dim >= x_ref1 else -1.0
    sgn2 = 1.0 if x_dim >= x_ref2 else -1.0
    ax.plot([x_ref1 + sgn1 * 1.2, x_dim + sgn1 * 1.8], [y1, y1], color=DIM_COL, lw=0.48)
    ax.plot([x_ref2 + sgn2 * 1.2, x_dim + sgn2 * 1.8], [y2, y2], color=DIM_COL, lw=0.48)
    ax.annotate("", xy=(x_dim, y1), xytext=(x_dim, y2),
                arrowprops=dict(arrowstyle="<|-|>,head_length=0.35,head_width=0.16", color=DIM_COL, lw=0.6))
    txt(ax, x_dim + text_dx, 0.5 * (y1 + y2), label, color=DIM_COL, fontsize=fs, fontweight="bold",
        ha="center", va="center", rotation=rot, bbox=dict(facecolor="white", edgecolor="none", pad=0.5))


def _leader(ax, xy, xytext, label, fs=4.9, ha="left", color=DIM_COL):
    ax.annotate(label, xy=xy, xytext=xytext, ha=ha, va="center", fontsize=fs, fontweight="bold", color=color,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.45),
                arrowprops=dict(arrowstyle="-|>,head_length=0.36,head_width=0.18", color=color, lw=0.58, shrinkA=1, shrinkB=1))


def _crosshair(ax, cx, cy, r, lw=0.42):
    ext = max(r * 1.45, r + 1.8)
    ax.plot([cx - ext, cx + ext], [cy, cy], color=CL_COL, lw=lw, ls=(0, (6, 2, 1.5, 2)))
    ax.plot([cx, cx], [cy - ext, cy + ext], color=CL_COL, lw=lw, ls=(0, (6, 2, 1.5, 2)))


def _draw_part_card(ax_page, x, y, w, h, code, title, spec_right):
    ax_page.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=NAVY, linewidth=0.9))
    ax_page.add_patch(Rectangle((x, y + h - 0.24), w, 0.24, facecolor=NAVY, edgecolor="none"))
    txt(ax_page, x + 0.24, y + h - 0.12, code, color="white", fontsize=6.2, fontweight="bold", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.17", facecolor="#2563EB", edgecolor="#93C5FD", lw=0.6))
    txt(ax_page, x + 0.48, y + h - 0.12, title, color="white", fontsize=6.4, fontweight="bold", va="center")
    txt(ax_page, x + w - 0.08, y + h - 0.12, spec_right, color="#CBD5E1", fontsize=5.6, fontweight="bold", va="center", ha="right")


# ==============================================================================
# SHEET 1: EXPLODED VIEW (M1-M6 & B1-B8)
# ==============================================================================
def build_page_1_exploded(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 1, TOTAL_SHEETS,
                         "REV S1 EXPLODED ASSEMBLY — ULTRA-LOW-PART-COUNT 2-PLATE SLIDING GATE: M1–M6 & B1–B8")

    img = Image.open(os.path.join(VIEWS_DIR, "fig_exploded.png"))
    w_im, h_im = img.size
    ax_img = fig.add_axes([0.04, 0.305, 0.92, 0.555])
    ax_img.imshow(img)
    ax_img.set_xlim(w_im * 0.14, w_im * 0.95)
    ax_img.set_ylim(h_im * 0.98, h_im * 0.00)
    ax_img.axis("off")

    def gp(gx, gy_bot):
        return (w_im * gx / 100.0, h_im * (100.0 - gy_bot) / 100.0)

    balloons = [
        # Machined Parts M1-M6 (Navy)
        ("M1", gp(37, 56), gp(22, 65)),   # Fixed_Base_Plate
        ("M2", gp(44, 72), gp(24, 78)),   # Sliding_Gate_Plate
        ("M3", gp(27, 42), gp(18, 28)),   # Front_Mount_Plate (3.00" ears!)
        ("M4", gp(60, 41), gp(52, 23)),   # Rear_CoreSupport_Plate
        ("M5", gp(65, 38), gp(72, 48)),   # Ch3_Cable_Pull_DropTab
        ("M6", gp(34, 52), gp(21, 52)),   # Angle_Brackets_6061_5x
        # Purchased BOM B1-B8 (Amber / Red)
        ("B1", gp(40, 39), gp(42, 20)),   # 20x AN426AD4 Flush Rivets
        ("B2", gp(31, 83), gp(21, 89)),   # 4x 500°F PTFE Flanged Bushings + Washers
        ("B3", gp(39, 96), gp(48, 95)),   # 4x Rigid 3/16" Al Spacers + Flush Screws + Castle Nuts
        ("B4", gp(77, 29), gp(82, 43)),   # MS21919WCJ4 Adel Clamp + Standoff
        ("B5", gp(69, 25), gp(69, 13)),   # Piper Cable Wire Swivel (05-15090)
        ("B6", gp(85, 34), gp(91, 44)),   # 1/4" PTFE Push-Pull Cable (Same Ch3 Exit!)
        ("B7", gp(61, 15), gp(51, 10)),   # 302 SS Colinear Return Spring (7749N198) + Posts
        ("B8", gp(56, 74), gp(67, 83)),   # MS20995C32 (.032") SS Safety Wire
    ]
    for code, (tx, ty), (bx, by) in balloons:
        fc, ec = (NAVY, "#60A5FA") if code.startswith("M") else ((RED, "#FCA5A5") if code == "B8" else (AMBER_DARK, AMBER_EDGE))
        ax_img.annotate(code, xy=(tx, ty), xytext=(bx, by), ha="center", va="center", fontsize=6.8, fontweight="bold",
                        color="white", bbox=dict(boxstyle="circle,pad=0.20", facecolor=fc, edgecolor=ec, lw=1.0),
                        arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", color=SLATE, lw=0.82, shrinkA=7, shrinkB=2))

    # Box 1: M1-M6 Machined Parts
    ax.add_patch(Rectangle((0.38, 0.66), 3.24, 1.92, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.38, 2.37), 3.24, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.45, 2.475, "MACHINED PARTS (ONLY 5 CNC + 1 ANGLE! -> SH 3, 5–6)", color="white", fontsize=5.75, fontweight="bold", va="center")
    mach_key = [
        ("M1", "Fixed_Base_Plate (1/8\" 6061, 4 Slots + Ch3 Ears, S1)"),
        ("M2", "Sliding_Gate_Plate (1/8\" 6061, 19.5 mm Stroke, S1)"),
        ("M3", "Front_Mount_Plate (1/4\" 6061, 3.000\" Bolt Pitch, S2)"),
        ("M4", "Rear_CoreSupport_Plate (1/4\" Rests on Core! S2)"),
        ("M5", "Ch3_Cable_Pull_DropTab (1/4\" Direct +Z Lug, S2)"),
        ("M6", "COTS 1/2\"x1/2\"x1/8\" 6061 Angle (5 Short Cuts, S3)"),
    ]
    for i, (code, desc) in enumerate(mach_key):
        ly = 2.21 - i * 0.268
        txt(ax, 0.56, ly, code, color="white", fontsize=5.2, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor=NAVY, edgecolor="none"))
        txt(ax, 0.77, ly, desc, color=TEXT, fontsize=5.25, va="center")

    # Box 2: B1-B8 Purchased BOM
    ax.add_patch(Rectangle((3.72, 0.66), 4.10, 1.92, facecolor=LIGHT_BG, edgecolor=AMBER_DARK, linewidth=0.85))
    ax.add_patch(Rectangle((3.72, 2.37), 4.10, 0.21, facecolor=AMBER_DARK, edgecolor="none"))
    txt(ax, 3.80, 2.475, "PURCHASED HARDWARE BOM (B1–B8  ->  SHEET 4 IN EXACT ORDER)", color="white", fontsize=5.85, fontweight="bold", va="center")
    bom_key = [
        ("B1", "20x AN426AD4-7/-9 Flush Rivets (1/8\" 2117-T4)"),
        ("B2", "4x 500°F PTFE Bushings + 4x PTFE Washers"),
        ("B3", "4x 3/16\" Al Spacers + Flush #10 + Castle Nuts"),
        ("B4", "MS21919WCJ4 Adel Clamp + 15/16\" Standoff"),
        ("B5", "Piper Wire Swivel (05-15090) + AN320-3 Castle"),
        ("B6", "1/4\" PTFE Push-Pull Cable (Same Ch3 Exit!)"),
        ("B7", "302 SS Return Spring (7749N198) + Posts"),
        ("B8", "MS20995C32 (.032\") SS Safety Wire + Cotters"),
    ]
    for idx, (code, desc) in enumerate(bom_key):
        c, r = idx // 4, idx % 4
        lx = 3.79 + c * 2.04
        ly = 2.18 - r * 0.39
        fc = RED if code == "B8" else AMBER_DARK
        txt(ax, lx + 0.14, ly, code, color="white", fontsize=5.15, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor=fc, edgecolor="none"))
        txt(ax, lx + 0.32, ly, desc, color=TEXT, fontsize=4.95, va="center")

    # Box 3: Tolerances & Key Metrics
    tx0, tw = 7.92, 2.70
    ax.add_patch(Rectangle((tx0, 0.66), tw, 1.92, facecolor="#F8FAFC", edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((tx0, 2.37), tw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, tx0 + 0.08, 2.475, "REV S1 KEY SPECS & MR-1 TOLERANCES", color="white", fontsize=5.85, fontweight="bold", va="center")
    tol_lines = [
        ("Linear Slide Stroke:",   "19.5 mm [0.768\"] Direct +Z"),
        ("Open Area (OPEN):",      "50% Ch1+Ch2 / 64% Total w/ Ch3"),
        ("Closed Seal Overlap:",   ">= 1.50 mm All 4 Slot Edges!"),
        ("Peak Height > Div2:",    "16.0 mm [0.63\"] (34% Slimmer!)"),
        ("PTFE Running Clear:",    "0.15 mm [0.006\"] Non-Pinch"),
        ("Anti-Bind Safety:",      "> 7x Margin (PTFE mu ~ 0.08)"),
        ("Edge Bevels/Fillets:",   "0.4/0.6x45°, 1.5° Crn, R3.5 Fil"),
        ("Front Bolt Pitch (M3):", "76.20 mm [3.000\"] Exact!"),
    ]
    ty = 2.24
    for lbl, val in tol_lines:
        txt(ax, tx0 + 0.07, ty, lbl, color=NAVY, fontsize=5.15, fontweight="bold", va="center")
        txt(ax, tx0 + 1.24, ty, val, color=TEXT, fontsize=5.15, va="center")
        ty -= 0.205

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 2: MOUNTED VIEWS & ENGINEERING SUMMARY
# ==============================================================================
def build_page_2_details(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 2, TOTAL_SHEETS,
                         "REV S1 ENGINE-BAY INSTALLATION — DIRECT +Z SLIDING GATE, PTFE GUIDES & COLINEAR SPRING")

    panels = [
        ("fig_iso_mounted.png",  [0.038, 0.565, 0.308, 0.285], "A. 3/4 MOUNTED VIEW (ULTRA-SLIM 0.63\" ABOVE DIV2)"),
        ("fig_right_detail.png", [0.360, 0.565, 0.302, 0.285], "B. CH3 DIRECT +Z CABLE EXIT, ADEL & COLINEAR SPRING"),
        ("fig_left_detail.png",  [0.676, 0.565, 0.286, 0.285], "C. CH1 SIDE — 3.000\" FRONT EARS & CORE SUPPORT"),
    ]
    for fname, rect, title in panels:
        im = Image.open(os.path.join(VIEWS_DIR, fname))
        pax = fig.add_axes(rect); pax.imshow(im); pax.axis("off")
        bx, by, bw, bh = rect[0] * 11.0, rect[1] * 8.5, rect[2] * 11.0, rect[3] * 8.5
        ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, edgecolor=BORDER, linewidth=0.8))
        ax.add_patch(Rectangle((bx, by + bh), bw, 0.21, facecolor=SLATE, edgecolor="none"))
        txt(ax, bx + 0.06, by + bh + 0.105, title, color="white", fontsize=5.45, fontweight="bold", va="center")

    im_top = Image.open(os.path.join(VIEWS_DIR, "fig_top_view.png"))
    tax = fig.add_axes([0.038, 0.088, 0.405, 0.425]); tax.imshow(im_top); tax.axis("off")
    ax.add_patch(Rectangle((0.418, 0.72), 4.46, 3.64, fill=False, edgecolor=BORDER, linewidth=0.8))
    ax.add_patch(Rectangle((0.418, 4.36), 4.46, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 0.48, 4.47, "D. TOP-DOWN VIEW — 2-PLATE SLIDING SLOTS & KINEMATIC PTFE GUIDES",
        color="white", fontsize=5.55, fontweight="bold", va="center")

    qx, qy, qw, qh = 5.02, 0.72, 5.58, 3.86
    ax.add_patch(Rectangle((qx, qy), qw, qh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((qx, qy + qh - 0.22), qw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, qx + 0.10, qy + qh - 0.11, "REV S1 ENGINEERING SUMMARY — MINIMUM-PARTS SLIDING-PLATE ARCHITECTURE",
        color="white", fontsize=6.3, fontweight="bold", va="center")

    qa_blocks = [
        ("1. Absolute Fewest Parts (5 Flat 6061-T6 CNC Plates — ZERO Cranks/Shafts/Reaming):",
         "Eliminates pivot shafts, D-bores, H7 reamed bushings, clamp collars, crank arms, reversing rocker, links, and 303 SS machining! Cuts all 5 flat parts across 2 single-side MR-1 setups (1/8\" sheet + 1/4\" bar) with ZERO Op2 vise flips!"),
        ("2. Zero-Galling 500°F PTFE Slide Stack w/ Rigid Metal-to-Metal Torque Preload:",
         "4x 500°F PTFE flanged bushings (1/4\" ID x 3/8\" OD) + 4x PTFE top washers completely isolate M2 from M1 (zero Al-on-Al galling!). Rigid 3/16\" (4.76 mm) #10 Al inner spacers let AN310-3 castle nuts torque solid metal-to-metal while guaranteeing 0.15 mm (0.006\") running clearance!"),
        ("3. Exact Kinematic Anti-Bind Guidance (> 7x Anti-Rack Safety Margin):",
         "The right-side guide rail (X=165.0, only 45.2 mm from cable pull @ X=210.2) uses precision 9.72 mm slots (+0.10 mm/side) over a 52.0 mm wheelbase (critical mu_bind = 0.575 >> PTFE mu ~ 0.08!). Left slots (10.50 mm) float laterally so thermal expansion never binds!"),
        ("4. Identical Ch3 Firewall Cable Exit & Colinear 302 SS Fail-Safe Open Spring:",
         "Bowden cable exits straight +Z at (X=210.20, Y=+14.10, Z=92.50) through the exact same Ch3 firewall hole. McMaster 7749N198 302 SS spring (L=1.30\"..2.07\" < 2.56\") pulls dead-colinearly in -Z to snap the gate FULL OPEN if the cable ever breaks!"),
        ("5. Airflow Modulation & Seasonal Winterization Trade-Off:",
         "2 wide 18.0 mm slots per chamber yield ~50% open area on Ch1+Ch2 (~64% total cooler open w/ Ch3 uncovered) at 0.0 mm stroke, sealing 100% of Ch1+Ch2 (>=1.5 mm overlap all sides; ~28% Ch3-only) at 19.5 mm (0.77\") pull. Quick 2-bolt removal (3.000\" pitch) for peak summer heat!"),
        ("6. Exhaustive 9-Position 3D Boolean Audit Passed (CLASHES = 0 Across 0–19.5 mm):",
         "Audited all 15 restrictor/hardware solids against all 7 cooler/baffle solids at 9 stroke positions: 0 clashes, 0.79 mm PTFE gap, 2.00 mm firewall clearance, and ultra-slim peak height YMin = -25.46 mm (only 0.63\" above Divider 2!)."),
    ]
    draw_wrapped_blocks(ax, qx + 0.10, qy + qh - 0.27, max_chars=101, blocks=qa_blocks,
                        hdr_size=5.85, body_size=5.28, hdr_step=0.110, line_step=0.095, block_gap=0.036, indent=0.05)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 3: MACHINED PARTS SUMMARY (M1-M6) & RAW STOCK (S1-S3)
# ==============================================================================
def build_page_3_mr1_cnc(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 3, TOTAL_SHEETS,
                         "CUSTOM MACHINED PARTS (M1–M6) — MR-1 CNC SUMMARY (ONLY 5 FLAT PLATES + 1 ANGLE STOCK!)")

    txt(ax, 0.40, 7.26, "1. ALL CUSTOM MACHINED PARTS (M1–M6 — ZERO OP2 VISE FLIPS, ZERO 303 SS, ZERO H7 REAMING!)",
        color=NAVY, fontsize=7.45, fontweight="bold", va="center")

    headers = ["ID", "Part Name", "Qty", "Stock", "Finished Size (mm / in)", "Material & Finish", "MR-1 CNC Setup, Tools & Key Features"]
    widths = [0.42, 1.66, 0.30, 0.42, 1.72, 1.40, 4.28]
    aligns = ["center", "left", "center", "center", "left", "left", "left"]
    cnc_rows = [
        ["M1", "Fixed_Base_Plate",       "1", "S1", "221.6 x 103.5 x 3.18 mm\n(8.72\" x 4.07\" x 0.125\")",  "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Plate A single-side flat op (ZERO step-facing!): 4x 18.0 mm air slots (R5.0),\n6x #9 holes (4x guide posts 100° csk bottom + 2x Ch3 ears), 8x #30 csk top."],
        ["M2", "Sliding_Gate_Plate",     "1", "S1", "215.6 x 83.5 x 3.18 mm\n(8.49\" x 3.29\" x 0.125\")",   "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Plate A single-side flat op: matching 4x 18.0 mm slots, 2x 9.72 mm primary\n& 2x 10.50 mm floating PTFE guide slots (19.5 mm travel), 2x #30 csk top."],
        ["M3", "Front_Mount_Plate",      "1", "S2", "132.0 x 38.1 x 6.35 mm\n(5.20\" x 1.50\" x 0.250\")",   "6061-T6 Al (1/4\")\nAlodine 1200S",
         "Plate B single-side op (ZERO Op2 flip!): front face flush @ Z=1.75; step-face\n2x 3.000\" (76.20 mm) spaced ears to 3/32\" (2.38 mm), 2x 5.16x9.0 slots."],
        ["M4", "Rear_CoreSupport_Plate", "1", "S2", "147.0 x 58.9 x 6.35 mm\n(5.79\" x 2.32\" x 0.250\")",   "6061-T6 Al (1/4\")\nAlodine 1200S",
         "Plate B single-side op: integral Ch1 (73.0) & Ch2 (66.0) curtains w/ 8.00 mm\nDiv1 notch (R3.50 fillets) resting flush on OilCooler_Core (Y=+48.76 mm)."],
        ["M5", "Ch3_Cable_Pull_DropTab", "1", "S2", "35.7 x 25.5 x 6.35 mm\n(1.41\" x 1.00\" x 0.250\")",    "6061-T6 Al (1/4\")\nAlodine 1200S",
         "Plate B single-side op: simple 1/4\" flat drop lug (0.60x45° bevels), 2x #9\nholes @ 13.0 mm pitch (Swivel B5 + Spring B7), 2x #30 csk rivet holes."],
        ["M6", "COTS 1/2\" Angle Brkts", "5", "S3", "12.7 x 12.7 x 3.18 mm\n(2x 62, 2x 46, 1x 25.5 mm)",   "6061-T6 Al (1/8\")\nAlodine 1200S",
         "5 straight chop-saw cuts from ONE 1-ft stick of 1/2\"x1/2\"x1/8\" angle (S3;\n2.5\" spare!): match-drill #30 w/ M1–M5 & rivet w/ 20x AN426AD4 rivets."],
    ]
    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, cnc_rows, row_h=0.44, header_h=0.24,
                           font_size=5.65, col_aligns=aligns, badge_col=0)

    card_y, card_h = 0.68, cy - 0.68 - 0.14
    ax.add_patch(Rectangle((0.40, card_y), 4.98, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, card_y + card_h - 0.22), 4.98, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, card_y + card_h - 0.11, "CONSOLIDATED RAW METAL STOCK (S1–S3 — ONLY ~$47 TOTAL!)",
        color="white", fontsize=6.4, fontweight="bold", va="center")
    stock_blocks = [
        ("S1 — 1/8\" x 12\" x 12\" 6061-T6 Sheet (McMaster 89015K18 / OnlineMetals, ~$22):",
         "Cuts BOTH M1 Fixed_Base_Plate and M2 Sliding_Gate_Plate completely flat in ONE setup with ZERO step-facing (eliminates residual-stress warping so both sliding plates stay razor-flat!)."),
        ("S2 — 1/4\" x 6\" x 12\" 6061-T6511 Flat Bar (McMaster 8975K224 / OnlineMetals, ~$19):",
         "Cuts M3 Front_Mount_Plate, M4 Rear_CoreSupport_Plate, and M5 Ch3_Cable_Pull_DropTab in ONE single-side setup (ZERO Op2 vise flip because M3's ears sit flush on the front face Z=1.75!)."),
        ("S3 — 1/2\" x 1/2\" x 1/8\" 6061-T6 Extruded Angle, 1 ft (Aircraft Spruce / McMaster 8982K11, ~$6):",
         "Chop-saw 5 straight pieces (2x 62 mm Ch1, 2x 46 mm Ch2, 1x 25.5 mm Ch3 tab = 241.5 mm used -> 63 mm / 2.5\" spare!)."),
    ]
    draw_wrapped_blocks(ax, 0.50, card_y + card_h - 0.30, max_chars=84, blocks=stock_blocks,
                        hdr_size=5.95, body_size=5.45, hdr_step=0.125, line_step=0.106, block_gap=0.08, indent=0.08)

    ax.add_patch(Rectangle((5.54, card_y), 5.06, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((5.54, card_y + card_h - 0.22), 5.06, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 5.64, card_y + card_h - 0.11, "SIMPLE 3-STEP ASSEMBLY & ANTI-GALLING CHECK",
        color="white", fontsize=6.4, fontweight="bold", va="center")
    asm_blocks = [
        ("1. Deburr, Countersink 100° & Alodine 1200S:",
         "Clip/file tabs flush on M1–M5; break bottom perimeter edges (top edges already CNC beveled in Files 05 & 10!). Cut 100° countersinks on top of M1/M2 (rivets), bottom of M1 (4x guide screws), front of M3/M4, & +X face of M5. Alodine 1200S."),
        ("2. Rivet Static Frame (M1 + M3 + M4 + 4x M6) & Moving Gate (M2 + M5 + 1x M6):",
         "Cleco and drive 10x AN426AD4-7 rivets (1/8\"+1/8\" = 1/4\" grip on M1/M2) and 10x AN426AD4-9 rivets (1/4\"+1/8\" = 3/8\" grip on M3/M4/M5). Verify M1 top face and M2 bottom face are 100% flush with zero proud rivet heads!"),
        ("3. Assemble PTFE Slide Guides, Safety Wire & Test Smooth Glide:",
         "Install 4x MS24694-S flush screws up from underside of M1 -> 3/16\" rigid Al spacers -> PTFE flanged bushings -> M2 gate -> PTFE top washers -> AN960C10 SS washers -> AN310-3 castle nuts. Torque solid & safety wire in pairs (B8). Gate must glide effortlessly by fingertip with zero bind!"),
    ]
    draw_wrapped_blocks(ax, 5.64, card_y + card_h - 0.30, max_chars=86, blocks=asm_blocks,
                        hdr_size=5.95, body_size=5.45, hdr_step=0.125, line_step=0.106, block_gap=0.08, indent=0.08)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 4: VERIFIED BOM (S1-S3 & B1-B8) + MAC'S HARDWARE FARGO, ND
# ==============================================================================
def build_page_4_bom(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 4, TOTAL_SHEETS,
                         "REV S1 VERIFIED BILL OF MATERIALS — RAW STOCK (S1–S3) & HARDWARE (B1–B8) + MAC'S FARGO, ND")

    txt(ax, 0.40, 7.26, "LOWEST-COST DESIGN (~$242 TOTAL INCL. AVIATION CABLE!)  |  MAC'S FARGO: 4200 MAIN AVE, (701) 282-9900",
        color=NAVY, fontsize=6.95, fontweight="bold", va="center")

    headers = ["BOM", "Component / Verified Rev S1 Spec", "Qty", "Flight-Spec Source (McMaster-Carr / Aircraft Spruce)", "MAC's Hardware Fargo, ND Cross-Ref (Fit-Up / Bench)", "Est."]
    widths = [0.42, 2.46, 0.32, 3.26, 3.22, 0.52]
    aligns = ["center", "left", "center", "left", "left", "right"]
    bom_rows = [
        ["S1",  "6061-T6 Al Sheet (1/8\"x12\"x12\") -> M1 & M2",       "1",  "McMaster 89015K18 / OnlineMetals 0.125\" 6061-T6",     "Not stocked in 6061 sheet — order McMaster/Online",     "$22"],
        ["S2",  "6061-T6511 Al Bar (1/4\"x6\"x12\") -> M3, M4, M5",  "1",  "McMaster 8975K224 / OnlineMetals 0.250\" 6061-T6511",  "Not stocked in 1/4\"x6\" 6061 — order McMaster/Online", "$19"],
        ["S3",  "6061-T6 Extruded Angle (1/2\"x1/2\"x1/8\"x1ft)->M6","1",  "McMaster 8982K11 / Aircraft Spruce 03-47800 (1 ft)",   "Hillman/SteelWorks 1/2\"x1/8\" 6063 Al angle (fit-up)", "$6"],
        ["B1",  "Solid Flush 100° Rivets (1/8\" 2117-T4: -7 & -9)",  "20", "Spruce MS20426AD4-7 (10x, 1/4\" grip) & -9 (10x, 3/8\")","MAC's 1/8\" blind pop rivets or #4 screws (fit-up ONLY)","$10"],
        ["B2",  "500°F PTFE Flanged Bushing (1/4x3/8) + PTFE Wash",  "4+4","McMaster PTFE Flanged Sleeve (1/4\" ID x 3/8\" OD, trim\nto 5/32\") + 0.025\" PTFE Flat Washers (1/4\" ID x 1/2\" OD)","MAC's nylon flanged bushings & washers (bench fit-up\nONLY — NEVER fly nylon in engine bay!)", "$16"],
        ["B3",  "Guide Posts: 3/16\" Al Spacers + Flush #10 + Castle","4",  "McMaster 92510A641 (3/16\" Al) + Spruce MS24694-S52 +\nAN960C10 + AN310-3 (or McMaster 91853A510 castle nuts)","MAC's Hillman 3/16\" Al spacers + SS #10-32 flat-head\nscrews + washers & nuts (fit-up)", "$18"],
        ["B4",  "High-Temp Adel Clamp + 15/16\" Al Standoff + AN3",   "1",  "Spruce MS21919WCJ4 (1/4\" CRES/fluorosilicone) +\nMcMaster 92510A648 (7/8\"+w) + AN3-14 + AN310-3",       "Hillman #881292 (1/4\" rubber clamp — fit-up ONLY!) +\nHillman 7/8\" Al spacer + SS #10-32", "$11"],
        ["B5",  "Piper Cable Wire Swivel + AN320-3 Shear Castle",    "1",  "Aircraft Spruce 05-15090 (MC70371-00) + AN320-3",      "Aviation-only — order Aircraft Spruce / McFarlane",     "$12"],
        ["B6",  "1/4\" PTFE Push-Pull Cable (EXACT Same Ch3 Exit!)", "1",  "McFarlane Vernier-Assist (PTFE) / Spruce A-790",       "Aviation-only — order McFarlane / Aircraft Spruce",     "$95"],
        ["B7",  "302 SS Colinear Return Spring + Front/Mov Posts",   "1",  "McMaster 7749N198 ($22.78/5; L=1.30\"..2.07\" < 2.56\")\n+ 92510A648 (7/8\" stdf) + AN3 bolts + AN310-3 castle", "MAC's Century C-23 spring drawer + Hillman 7/8\" Al\nspacer + SS #10-32 bolts/nuts (fit-up)", "$27"],
        ["B8",  "MS20995C32 (.032\") SS Safety Wire + Cotters",      "1",  "Aircraft Spruce 05-02685 (1 lb) + MS24665-132",        "MAC's Hillman 0.032\" SS lock wire / cotter drawer",    "$16"],
    ]
    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, bom_rows, row_h=0.335, header_h=0.22,
                           font_size=5.30, col_aligns=aligns, badge_col=0)

    box_y, box_h = 0.68, cy - 0.68 - 0.10
    ax.add_patch(Rectangle((0.40, box_y), 6.55, box_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, box_y + box_h - 0.20), 6.55, 0.20, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, box_y + box_h - 0.10, "DESIGN COMPARISON: SLIDING-PLATE (REV S1) vs. LOUVER DESIGN (REV V12+)",
        color="white", fontsize=6.15, fontweight="bold", va="center")
    cmp_blocks = [
        ("• Part Count & MR-1 Machining Time (Winner: Rev S1 Sliding-Plate):",
         "Rev S1 cuts ONLY 5 flat 6061-T6 plates across 2 single-side setups (10 .nc files, ~25 min spindle time, ZERO 303 SS, ZERO H7 reaming, ZERO Op2 vise flips) vs. 10 part types / 19 pieces in Rev V12+. Hardware cost drops from ~$319 -> ~$242!"),
        ("• Profile Height & Mechanical Simplicity (Winner: Rev S1 Sliding-Plate):",
         "Peak height drops to ONLY 16.0 mm (0.63\") above Divider 2 (34% slimmer than Rev V12+!), with zero cranks, shafts, collars, or bronze bushings — direct linear +Z pull on the exact same Ch3 firewall cable axis!"),
        ("• Max Open Cooling Area & Year-Round Use (Winner: Rev V12+ Louvers):",
         "Rev S1 2-plate gate opens ~50% of Ch1+Ch2 (~64% total cooler w/ Ch3) — ideal as a seasonal fall/winter/spring restrictor (2-bolt removal on 3.000\" pitch in 2 minutes for peak summer heat), whereas Rev V12+ drop-in louvers open ~90% year-round!"),
    ]
    draw_wrapped_blocks(ax, 0.48, box_y + box_h - 0.26, max_chars=116, blocks=cmp_blocks,
                        hdr_size=5.65, body_size=5.15, hdr_step=0.108, line_step=0.092, block_gap=0.042, indent=0.08)

    ax.add_patch(Rectangle((7.08, box_y), 3.52, box_h, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((7.08, box_y + box_h - 0.20), 3.52, 0.20, facecolor=GOLD, edgecolor="none"))
    txt(ax, 7.18, box_y + box_h - 0.10, "AIRWORTHINESS & PTFE HEAT CHECK",
        color="white", fontsize=6.15, fontweight="bold", va="center")
    safe_blocks = [
        ("500°F Virgin PTFE Only (NO Nylon/Delrin):",
         "Under-cowling engine-bay temps can exceed 250°F; use true virgin PTFE (500°F continuous) on all 4 slide guides — never hardware-store nylon!"),
        ("Colinear Fail-Safe Open Spring (B7):",
         "McMaster 7749N198 (302 SS) pulls M2 straight back to 0.0 mm FULL OPEN if the cable breaks. Verify smooth glide at both cold & hot soak!"),
        ("Certified Flight Installation:",
         "Use 100% AN/MS/303 SS/Alodined 6061-T6 hardware & obtain FAA Form 337 / DER approval through your A&P/IA."),
    ]
    draw_wrapped_blocks(ax, 7.16, box_y + box_h - 0.26, max_chars=59, blocks=safe_blocks,
                        hdr_size=5.65, body_size=5.15, hdr_step=0.108, line_step=0.092, block_gap=0.042, hdr_color="#744210", indent=0.05)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 5: SHOP DRAWINGS — M1 BASE PLATE, M2 SLIDING GATE & DETAIL G (PTFE STACK)
# ==============================================================================
def _draw_rrect(ax, x0, y0, w, h, r, fc="white", ec=OBJ_COL, lw=0.95):
    ax.add_patch(FancyBboxPatch((x0 + r, y0 + r), w - 2 * r, h - 2 * r,
                                boxstyle=f"round,pad={r}", facecolor=fc, edgecolor=ec, lw=lw))


def build_page_5_plates_dwg(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 5, TOTAL_SHEETS,
                         "MACHINED PART DRAWINGS — M1 (FIXED BASE PLATE), M2 (SLIDING GATE) & DETAIL G (PTFE STACK)")

    # Top-Left: M1 Fixed_Base_Plate (local X = 0..221.6 from -1.60, Z = 0..103.5)
    _draw_part_card(ax, 0.38, 4.18, 6.72, 3.14, "M1", "FIXED_BASE_PLATE (4X 18 mm AIR SLOTS + CH3 SPRING & ADEL EARS)",
                    "QTY: 1  |  S1: 1/8\" [3.18] 6061-T6")
    ax1 = fig.add_axes([0.045, 0.505, 0.59, 0.325])
    ax1.set_aspect("equal"); ax1.axis("off")
    # Outline polygon (shifted by +1.60 in X so X=0 is left edge!)
    m1_pts = [(0, 0), (221.6, 0), (221.6, 18.0), (175.45, 18.0), (175.45, 82.0),
              (221.6, 82.0), (221.6, 103.5), (0, 103.5)]
    ax1.add_patch(Polygon(m1_pts, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    for (sx0, sx1) in ((15.10, 76.10), (85.10, 156.10)):
        for (sz0, sz1) in ((21.50, 39.50), (61.50, 79.50)):
            _draw_rrect(ax1, sx0, sz0, sx1 - sx0, sz1 - sz0, 5.0, fc="white")
    for gx in (7.10, 166.60):
        for gz in (26.00, 78.00):
            ax1.add_patch(Circle((gx, gz), 4.80, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.55, ls="--"))
            ax1.add_patch(Circle((gx, gz), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax1, gx, gz, 3.0, lw=0.38)
    for (hx, hz, lbl) in ((211.80, 7.50, "SPR"), (200.30, 92.50, "ADEL")):
        ax1.add_patch(Circle((hx, hz), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax1, hx, hz, 3.0, lw=0.38)
        txt(ax1, hx, hz + (7.5 if lbl == "SPR" else -8.0), lbl, color=RED, fontsize=4.3, fontweight="bold", ha="center")
    for rx in (21.60, 63.60, 97.60, 125.60):
        for rz in (15.30, 98.95):
            ax1.add_patch(Circle((rx, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.75))

    _dim_h(ax1, 0, 221.6, 117.0, 103.5, 103.5, "221.60 [8.724\"] OVERALL", fs=4.9)
    _dim_h(ax1, 15.10, 76.10, 109.5, 79.5, 79.5, "61.0 (CH1)", fs=4.5)
    _dim_h(ax1, 85.10, 156.10, 109.5, 79.5, 79.5, "71.0 (CH2)", fs=4.5)
    _dim_h(ax1, 7.10, 166.60, -10.5, 26.0, 26.0, "159.50 GUIDE SPAN (X=7.10 & 166.60)", fs=4.7)
    _dim_v(ax1, 0, 103.5, -14.0, 0, 0, "103.50 [4.075\"]", fs=4.8)
    _dim_v(ax1, 21.5, 39.5, 234.0, 156.1, 156.1, "2X 18.0", fs=4.5, rot=0, text_dx=11.0)
    _dim_v(ax1, 26.0, 78.0, 187.0, 166.6, 166.6, "52.00\nPOST\nPITCH", fs=4.3, rot=0, text_dx=10.5)
    txt(ax1, 110.0, -20.5, "TOP VIEW  |  4X #9 GUIDE HOLES (100° CSK BOTTOM)  |  8X #30 RIVETS (100° CSK TOP)  |  0.40x45° TOP BEVEL, R5.0 SLOT CORNERS",
        color=SLATE, fontsize=4.3, fontweight="bold", ha="center")
    ax1.set_xlim(-25, 258); ax1.set_ylim(-25, 124)

    # Top-Right: DETAIL G (5X) — Zero-Galling PTFE Slide Guide Post Cross-Section!
    _draw_part_card(ax, 7.22, 4.18, 3.40, 3.14, "G", "DETAIL G (5X) — PTFE STACK", "ZERO GALLING!")
    axg = fig.add_axes([0.662, 0.505, 0.295, 0.325])
    axg.set_aspect("equal"); axg.axis("off")
    # Draw cross-section (Y upward = -Y in aircraft coords!)
    # M1 plate: y=0..3.18
    axg.add_patch(Rectangle((-14, 0), 28, 3.18, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    # Bottom PTFE flange: y=3.18..3.97 (x=-6.35..6.35) + barrel y=3.97..7.15 (x=-4.76..4.76)
    ptfe_poly = [(-6.35, 3.18), (6.35, 3.18), (6.35, 3.97), (4.76, 3.97), (4.76, 7.15),
                 (-4.76, 7.15), (-4.76, 3.97), (-6.35, 3.97)]
    axg.add_patch(Polygon(ptfe_poly, closed=True, facecolor="#FFFBEB", edgecolor="#D97706", lw=1.0))
    # M2 Sliding Gate around barrel: y=3.97..7.15 (left: -14..-4.86, right: +4.86..+14)
    axg.add_patch(Rectangle((-14, 3.97), 9.14, 3.18, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.0))
    axg.add_patch(Rectangle((4.86, 3.97), 9.14, 3.18, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.0))
    # Top PTFE washer: y=7.19..7.83
    axg.add_patch(Rectangle((-6.35, 7.19), 12.70, 0.64, facecolor="#FFFBEB", edgecolor="#D97706", lw=0.9))
    # Rigid 3/16" (4.76 mm) Al inner spacer: y=3.18..7.94 (x=-3.18..3.18) -> 0.15 mm running clearance!
    axg.add_patch(Rectangle((-3.18, 3.18), 6.36, 4.76, facecolor="#CBD5E1", edgecolor=OBJ_COL, lw=1.0))
    # Top SS washer: y=7.94..8.74
    axg.add_patch(Rectangle((-5.55, 7.94), 11.10, 0.80, facecolor="#94A3B8", edgecolor=OBJ_COL, lw=0.9))
    # AN310-3 Castle Nut: y=8.74..15.09
    axg.add_patch(Rectangle((-4.76, 8.74), 9.52, 6.35, facecolor="#64748B", edgecolor=OBJ_COL, lw=1.0))
    # Flush MS24694-S #10-32 screw from bottom
    scr_p = [(-4.70, 0.0), (4.70, 0.0), (2.38, 2.30), (2.38, 15.6), (-2.38, 15.6), (-2.38, 2.30)]
    axg.add_patch(Polygon(scr_p, closed=True, facecolor="#475569", edgecolor=OBJ_COL, lw=0.9))
    axg.plot([0, 0], [-2.5, 17.5], color=CL_COL, lw=0.45, ls=(0, (5, 2, 1.5, 2)))

    _leader(axg, (4.76, 12.0), (9.5, 14.2), "AN310-3 CASTLE\n(SAFETY WIRED B8)", fs=4.2)
    _leader(axg, (5.6, 8.3), (9.5, 9.6), "AN960C10 SS WASH\nTORQUED ON SPACER!", fs=4.1)
    _leader(axg, (6.0, 7.5), (9.5, 5.2), "0.025\" PTFE WASH +\n500°F PTFE BUSHING", fs=4.1)
    _leader(axg, (-3.18, 5.5), (-14.5, 12.5), "RIGID 3/16\" AL SPACER\n(0.15 mm RUN CLEAR!)", fs=4.1, ha="center")
    _leader(axg, (-10.0, 5.5), (-14.5, 8.8), "M2 GATE (1/8\")", fs=4.1, ha="center")
    _leader(axg, (-10.0, 1.6), (-14.5, 1.6), "M1 BASE (1/8\")", fs=4.1, ha="center")
    _leader(axg, (0.0, 0.3), (9.5, -1.2), "MS24694-S FLUSH #10", fs=4.1)
    axg.set_xlim(-22, 23); axg.set_ylim(-3.8, 18.2)

    # Bottom Full-Width: M2 Sliding_Gate_Plate (local X = 0..215.6, Z = 0..83.5)
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.36, "M2", "SLIDING_GATE_PLATE (19.50 mm [0.768\"] LINEAR STROKE — KINEMATIC PRIMARY & FLOATING SLOTS!)",
                    "QTY: 1  |  S1: 1/8\" [3.18] 6061-T6  |  ALODINE")
    ax2 = fig.add_axes([0.045, 0.095, 0.90, 0.345])
    ax2.set_aspect("equal"); ax2.axis("off")
    m2_pts = [(0, 0), (175.45, 0), (175.45, 34.0), (215.60, 34.0), (215.60, 59.5),
              (175.45, 59.5), (175.45, 83.5), (0, 83.5)]
    ax2.add_patch(Polygon(m2_pts, closed=True, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.1))
    for (sx0, sx1) in ((15.10, 76.10), (85.10, 156.10)):
        for (sz0, sz1) in ((21.50, 39.50), (61.50, 79.50)):
            _draw_rrect(ax2, sx0, sz0, sx1 - sx0, sz1 - sz0, 5.0, fc="white")
    # 4x PTFE guide slots: Left (X=7.10, W=10.50 floating), Right (X=166.60, W=9.72 primary!)
    for (gx, sw) in ((7.10, 10.50), (166.60, 9.72)):
        for gz in (26.00, 78.00):
            _draw_rrect(ax2, gx - sw / 2.0, gz - 19.50 - sw / 2.0, sw, 19.50 + sw, sw / 2.0, fc="white")
            _crosshair(ax2, gx, gz, 2.5, lw=0.35)
            _crosshair(ax2, gx, gz - 19.50, 2.5, lw=0.35)
    for rz in (40.00, 53.50):
        ax2.add_patch(Circle((194.60, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        _crosshair(ax2, 194.60, rz, 2.4, lw=0.38)

    _dim_h(ax2, 0, 215.60, 95.5, 83.5, 59.5, "215.60 [8.488\"] OVERALL (INCL. CH3 ACTUATOR EAR)", fs=5.0)
    _dim_h(ax2, 0, 175.45, 89.0, 83.5, 83.5, "175.45 [6.907\"] MAIN PLATE", fs=4.8)
    _dim_v(ax2, 0, 83.50, -14.0, 0, 0, "83.50 [3.287\"]", fs=5.0)
    _dim_v(ax2, 34.0, 59.5, 226.0, 215.6, 215.6, "25.50\nCH3 EAR", fs=4.6, rot=0, text_dx=12.0)
    _dim_v(ax2, 6.50, 26.00, -30.0, 7.1, 7.1, "19.50\nSTROKE", fs=4.6, rot=0, text_dx=-11.5)
    _leader(ax2, (166.6, 16.0), (186.0, 12.0), "2X RIGHT PRIMARY GUIDE SLOTS:\n9.72 mm W (+0.10/SIDE ON Ø9.525 PTFE)\n52.0 mm WHEELBASE -> >7X ANTI-BIND!", fs=4.55)
    _leader(ax2, (7.1, 68.0), (-42.0, 68.0), "2X LEFT FLOATING SLOTS:\n10.50 mm W (+0.49/SIDE)\nZERO THERMAL BIND!", fs=4.55, ha="right")
    _leader(ax2, (194.6, 53.5), (228.0, 74.0), "2X #30 100° CSK TOP\nFOR M6 ANGLE & M5 TAB\n(13.5 mm PITCH)", fs=4.55)
    txt(ax2, 108.0, -9.5, "AT 0.0 mm OPEN: SLOTS 100% ALIGNED W/ M1 (50% CH1+CH2 OPEN)  |  AT +19.50 mm CLOSED: >=1.50 mm SEAL OVERLAP ALL 4 EDGES!",
        color=SLATE, fontsize=4.65, fontweight="bold", ha="center")
    ax2.set_xlim(-82, 290); ax2.set_ylim(-14, 102)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 6: SHOP DRAWINGS — M3 FRONT MOUNT (3.000"), M4 REAR CORE, M5 TAB & M6 ANGLES
# ==============================================================================
def build_page_6_supports_dwg(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 6, TOTAL_SHEETS,
                         "MACHINED PART DRAWINGS — M3 (FRONT 3.000\" MOUNT), M4 (REAR CORE SUPPORT), M5 (CH3 TAB) & M6")

    # Top-Left: M3 Front_Mount_Plate (X=2..134 -> 132.0 W; Y=-10.125..+28.0 -> 38.13 H)
    _draw_part_card(ax, 0.38, 4.18, 5.45, 3.14, "M3", "FRONT_MOUNT_PLATE (EXACT 3.000\" PITCH — ZERO OP2 FLIP!)",
                    "QTY: 1  |  S2: 1/4\" 6061-T6")
    ax3 = fig.add_axes([0.045, 0.505, 0.48, 0.32])
    ax3.set_aspect("equal"); ax3.axis("off")
    # Local X = x_world - 2.0 (0..132.0); Local Y = y_world - (-10.125) (0..38.125, drawn downward -> flip Y=38.125-y_loc!)
    def fy3(yl): return 38.125 - yl
    # Bridge + Ch1/Ch2 body (notch X=73..81 below yl=8.625)
    m3_poly = [(0, fy3(0)), (132, fy3(0)), (132, fy3(14.5)), (81, fy3(14.5)), (81, fy3(8.625)),
               (73, fy3(8.625)), (73, fy3(14.5)), (0, fy3(14.5))]
    ax3.add_patch(Polygon(m3_poly, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    # 2 stepped 2.38 mm ears @ X_loc = 45.50 & 121.70 (exact 76.20 mm = 3.000" pitch!)
    for ex in (45.50, 121.70):
        ax3.add_patch(Rectangle((ex - 8.0, fy3(38.125)), 16.0, 38.125 - 14.5, facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.0))
        _draw_rrect(ax3, ex - 4.5, fy3(28.125) - 2.58, 9.0, 5.16, 2.58, fc="white", lw=0.85)
        _crosshair(ax3, ex, fy3(28.125), 3.0, lw=0.38)
    for rx in (18.0, 60.0, 94.0, 122.0):
        ax3.add_patch(Circle((rx, fy3(8.0)), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        _crosshair(ax3, rx, fy3(8.0), 2.3, lw=0.35)

    _dim_h(ax3, 0, 132.0, 47.0, fy3(0), fy3(0), "132.00 [5.197\"] OVERALL", fs=4.8)
    _dim_h(ax3, 45.50, 121.70, -6.5, fy3(28.125), fy3(28.125), "76.20 [3.000\"] EXACT BOLT PITCH", fs=4.9)
    _dim_h(ax3, 0, 45.50, -6.5, fy3(14.5), fy3(28.125), "45.50", fs=4.6)
    _dim_v(ax3, fy3(38.125), fy3(0), -11.5, 0, 0, "38.13 [1.501\"]", fs=4.7)
    _dim_v(ax3, fy3(28.125), fy3(0), 143.0, 132.0, 129.7, "28.13", fs=4.6, rot=0, text_dx=7.0)
    _leader(ax3, (77.0, fy3(11.0)), (77.0, fy3(24.0)), "8.00 DIV1 NOTCH\n(R3.50 FILLETS)", fs=4.35, ha="center")
    txt(ax3, 66.0, -16.5, "FRONT FACE FLUSH @ Z=1.75 (0.15 CLEAR OF BAFFLE TABS)  |  STEP EARS TO 2.38 [3/32\"] ON REAR ONLY (NO OP2 FLIP!)",
        color=SLATE, fontsize=4.25, fontweight="bold", ha="center")
    ax3.set_xlim(-22, 162); ax3.set_ylim(-20, 53)

    # Top-Right: M5 Ch3_Cable_Pull_DropTab (25.5 x 35.69 x 6.35) & M6 COTS 1/2" Angle Stock
    _draw_part_card(ax, 5.98, 4.18, 4.64, 3.14, "M5", "CH3_DROP_TAB (1/4\") & M6 1/2\" ANGLE (QTY 5)",
                    "S2: 1/4\" | S3: 1/2\"x1/8\"")
    ax5 = fig.add_axes([0.555, 0.505, 0.405, 0.32])
    ax5.set_aspect("equal"); ax5.axis("off")
    # M5 (25.5 W x 35.69 H, drawn top=y_m2_bot=-14.09 down to +21.60)
    ax5.add_patch(Rectangle((0, 0), 25.50, 35.69, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.1))
    # 2x #30 rivets at Y_from_top = 8.00 -> y_plot = 35.69 - 8.00 = 27.69; Z_loc = 6.0 & 19.5
    for zx in (6.0, 19.5):
        ax5.add_patch(Circle((zx, 27.69), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        _crosshair(ax5, zx, 27.69, 2.3, lw=0.35)
    # 2x #9 holes at Y_from_top = 28.19 -> y_plot = 7.50; Z_loc = 6.5 (Spring) & 19.5 (Cable Swivel!)
    for (zx, lbl) in ((6.5, "SPR"), (19.5, "CAB")):
        ax5.add_patch(Circle((zx, 7.50), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
        _crosshair(ax5, zx, 7.50, 3.0, lw=0.40)
        txt(ax5, zx, 2.2, lbl, color=RED, fontsize=4.2, fontweight="bold", ha="center")
    _dim_h(ax5, 0, 25.50, 41.5, 35.69, 35.69, "25.50 [1.004\"]", fs=4.6)
    _dim_h(ax5, 6.5, 19.5, -5.5, 7.5, 7.5, "13.00", fs=4.5)
    _dim_v(ax5, 0, 35.69, -7.5, 0, 0, "35.69 [1.405\"]", fs=4.6)
    _dim_v(ax5, 7.50, 35.69, 32.5, 19.5, 25.5, "28.19", fs=4.5, rot=0, text_dx=6.0)
    txt(ax5, 12.75, -12.5, "M5: 6.35 [1/4\"] THK\n0.60x45° BEVELS", color=NAVY, fontsize=4.3, fontweight="bold", ha="center")

    # Right half: M6 COTS 1/2" x 1/2" x 1/8" 6061 Angle profile & cut list
    x0_a = 52.0
    pts_a = [(x0_a, 4), (x0_a + 12.7, 4), (x0_a + 12.7, 7.175), (x0_a + 3.175, 7.175),
             (x0_a + 3.175, 16.7), (x0_a, 16.7)]
    ax5.add_patch(Polygon(pts_a, closed=True, facecolor="#BFD7F2", edgecolor=OBJ_COL, lw=1.1))
    _dim_h(ax5, x0_a, x0_a + 12.7, -1.0, 4, 4, "12.70 [1/2\"]", fs=4.5)
    _dim_v(ax5, 4, 16.7, x0_a + 17.5, x0_a + 12.7, x0_a + 3.2, "12.70", fs=4.5, rot=0, text_dx=5.5)
    txt(ax5, x0_a - 2.0, 42.5, "M6 COTS ANGLE CUT LIST\n(S3: 1/2\"x1/2\"x1/8\" 6061):\n• 2x 62.0 mm (Ch1 Fr/Rr)\n• 2x 46.0 mm (Ch2 Fr/Rr)\n• 1x 25.5 mm (Ch3 M2-M5)\nALL #30 RIVETS @ 8.0 HEEL",
        color=TEXT, fontsize=4.35, fontweight="bold", ha="left", va="top")
    ax5.set_xlim(-15, 102); ax5.set_ylim(-18, 46)

    # Bottom Full-Width: M4 Rear_CoreSupport_Plate (147.0 x 58.89 x 6.35)
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.36, "M4", "REAR_CORESUPPORT_PLATE (RESTS FLUSH ON OilCooler_Core HEADER @ Y=+48.76 mm!)",
                    "QTY: 1  |  S2: 1/4\" [6.35] 6061-T6  |  ALODINE")
    ax4 = fig.add_axes([0.045, 0.095, 0.90, 0.34])
    ax4.set_aspect("equal"); ax4.axis("off")
    def fy4(yl): return 58.885 - yl
    m4_poly = [(0, fy4(0)), (147, fy4(0)), (147, fy4(58.885)), (81, fy4(58.885)),
               (81, fy4(8.625)), (73, fy4(8.625)), (73, fy4(58.885)), (0, fy4(58.885))]
    ax4.add_patch(Polygon(m4_poly, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    for rx in (18.0, 60.0, 94.0, 122.0):
        ax4.add_patch(Circle((rx, fy4(8.0)), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        _crosshair(ax4, rx, fy4(8.0), 2.4, lw=0.38)
    _dim_h(ax4, 0, 147.0, 69.5, fy4(0), fy4(0), "147.00 [5.787\"] OVERALL", fs=5.1)
    _dim_h(ax4, 0, 73.0, -7.5, 0, 0, "73.00 (CH1 CORE PAD)", fs=4.8)
    _dim_h(ax4, 81.0, 147.0, -7.5, 0, 0, "66.00 (CH2 CORE PAD)", fs=4.8)
    _dim_h(ax4, 73.0, 81.0, 26.0, 26.0, 26.0, "8.00\nDIV1\n(R3.5)", fs=4.4)
    _dim_v(ax4, 0, 58.885, -13.0, 0, 0, "58.89 [2.318\"]", fs=5.0)
    _dim_v(ax4, fy4(8.625), fy4(0), 158.0, 147.0, 147.0, "8.63 BRIDGE", fs=4.6, rot=0, text_dx=13.5)
    _leader(ax4, (115.0, 0.0), (196.0, 18.0), "BOTTOM EDGE RESTS FLUSH ON\nOilCooler_Core HEADER (Z=85..91, Y=+48.76)\nBLOCKS 0.00 mm OF COOLING FINS!", fs=4.7)
    _leader(ax4, (122.0, fy4(8.0)), (196.0, 48.0), "4X #30 (Ø3.26) 100° CSK FRONT FACE\n(X = 18, 60, 94, 122 FROM LEFT EDGE)\n0.60x45° EDGES | 1.50x45° CORNERS!", fs=4.65)
    ax4.set_xlim(-28, 290); ax4.set_ylim(-14, 76)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 7: LANGMUIR MR-1 PRO 6061 CAM WALKTHROUGH (10 VERIFIED .NC FILES!)
# ==============================================================================
def build_page_7_mr1_walkthrough(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 7, TOTAL_SHEETS,
                         "LANGMUIR MR-1 PRO 6061 CAM WALKTHROUGH — 2 FLAT PLATES, 10 VERIFIED .NC FILES & ZERO OP2 FLIPS!")

    lx, ly, lw, lh = 0.38, 0.68, 4.42, 6.64
    ax.add_patch(Rectangle((lx, ly), lw, lh, facecolor="white", edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((lx, ly + lh - 0.22), lw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, lx + 0.08, ly + lh - 0.11, "VERIFIED PLATE A (1/8\") & PLATE B (1/4\") TOOLPATHS",
        color="white", fontsize=5.85, fontweight="bold", va="center")
    im_nest = Image.open(MR1_NEST_PNG)
    nax = fig.add_axes([0.038, 0.085, 0.395, 0.745]); nax.imshow(im_nest); nax.axis("off")

    rx, rw = 4.94, 5.68
    txt(ax, rx, 7.26, "1. READY-TO-RUN SINGLE-TOOL MR-1 G-CODE SUITE (10 FILES IN sliding_plate_design/mr1_cam/gcode/)",
        color=NAVY, fontsize=6.25, fontweight="bold", va="center")
    g_hdrs = ["File (Run Order)", "Cutter (Single Tool)", "RPM / XY / Z", "Pro Operation & Verified Audit"]
    g_w = [1.62, 1.18, 0.90, 1.98]
    g_al = ["left", "left", "center", "left"]
    g_rows = [
        ["01_PlateA_T0_SpotDrill",    "T0: 1/4\" 90° Spot/Chf",  "5000 | Z=120",   "Spot 10x #30 rivet holes on M1 & M2 (Z=-1.75)"],
        ["02_PlateA_T1_No30_Drill",   "T1: #30 Cobalt Drill",    "3600 | Z=140",   "Peck-drill 10x pre-spotted rivet holes (Z=-4.20)"],
        ["03_PlateA_T2_125EM_AN3",    "T2: 1/8\" 3-Fl Al EM",    "7500 | 360/120", "6x #9 2-stage climb helices on M1 (vPlunge=0)"],
        ["04_PlateA_T3_Slots_Prof",   "T3: 1/4\" 3-Fl Al EM",    "6000 | 520/180", "Ramped Rgh+Fin 8x air slots, 4x PTFE slots & prof"],
        ["05_PlateA_T0_Chamfer_45",   "T0: Same 1/4\" 90° Mill", "6500 | 500/180", "CNC 0.40x45° top bevel M1 & M2 (1mm off tip!)"],
        ["06_PlateB_T0_SpotDrill",    "T0: 1/4\" 90° Spot/Chf",  "5000 | Z=120",   "Spot 10x #30 rivet holes on M3, M4, M5 (Z=-1.75)"],
        ["07_PlateB_T1_No30_Drill",   "T1: #30 Cobalt Drill",    "3600 | Z=140",   "Peck-drill 10x pre-spotted rivet holes (Z=-7.20)"],
        ["08_PlateB_T2_M3Slots_M5",   "T2: 1/8\" 3-Fl Al EM",    "7500 | 360/120", "2x M3 baffle slots (5.16x9) & 2x M5 #9 helices"],
        ["09_PlateB_T3_M3Step_Prof",  "T3: 1/4\" 3-Fl Al EM",    "6000 | 520/180", "Ramped M3 ear step (-3.97) + Rgh+Fin prof w/ tabs"],
        ["10_PlateB_T0_Chamfer_45",   "T0: Same 1/4\" 90° Mill", "6500 | 500/180", "CNC 0.60x45° top bevel M3, M4 & M5 (NO OP2!)"],
    ]
    cy_tbl = draw_styled_table(ax, rx, 7.15, g_w, g_hdrs, g_rows, row_h=0.255, header_h=0.22,
                               font_size=4.95, col_aligns=g_al)

    wy, wh = 0.68, cy_tbl - 0.68 - 0.10
    ax.add_patch(Rectangle((rx, wy), rw, wh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((rx, wy + wh - 0.21), rw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, rx + 0.08, wy + wh - 0.105, "2. STEP-BY-STEP MR-1 SHOP WALKTHROUGH (ONLY 4 CUTTERS TOTAL — ZERO 303 SS!)",
        color="white", fontsize=5.75, fontweight="bold", va="center")
    walk = [
        ("Step 1 — Plate A (S1: 1/8\" x 12\" x 12\" 6061-T6 Sheet -> M1 & M2):",
         "Bond S1 flat onto an MDF/HDPE spoilboard using blue painter's tape + CA glue PLUS perimeter toe clamps outside the 20 mm red border (keeps thin 1/8\" sheet 100% chatter-free!). Load T0 (90° spot/chamfer) and probe G54 Front-Left-Top (X0, Y0, Z0)."),
        ("Step 2 — Run Plate A Sequence (01 -> 02 -> 03 -> 04 -> 05):",
         "Run 01 (spot 10x). Swap to T1 (#30), re-zero Z0 ONLY -> run 02. Swap to T2 (1/8\" Al EM), re-zero Z0 -> run 03 (6x #9 helices). Swap to T3 (1/4\" Al EM), re-zero Z0 -> run 04 (ramped rough+finish 18 mm air slots, PTFE guide slots & profiles w/ 6x1.4 mm tabs). Swap back to T0, re-zero Z0 -> run 05 (CNC 0.40x45° top edge bevel!)."),
        ("Step 3 — Plate B (S2: 1/4\" x 6\" x 12\" 6061-T6 Bar -> M3, M4 & M5 — ZERO Op2 Flip!):",
         "Clamp S2 squarely on spoilboard outside the 16 mm border, probe G54 Front-Left-Top, and run 06 (T0 spot) -> 07 (T1 #30) -> 08 (T2 M3 slots & M5 holes) -> 09 (T3 ramped M3 ear step to 2.38 mm + ramped rough/finish profiles w/ 6x1.8 mm tabs) -> 10 (T0 CNC 0.60x45° top bevel). Re-zero Z0 ONLY after each tool swap!"),
        ("Step 4 — Tab Trim, Chop-Saw 5x M6 Angles & CutControl Safety Check:",
         "Clip/file tabs flush, hand-break bottom edges, cut 100° countersinks, and chop-saw 5 straight pieces of S3 1/2\" angle. All 10 .nc files pass automated CutControl audits (ZERO M6, G43, G8x, K-on-G17, ZERO vertical plunges, maxRamp <= 7.4°!). Preview each file in CutControl & run mist/flood coolant!"),
    ]
    draw_wrapped_blocks(ax, rx + 0.08, wy + wh - 0.27, max_chars=104, blocks=walk,
                        hdr_size=5.55, body_size=5.05, hdr_step=0.104, line_step=0.090, block_gap=0.044, indent=0.05)

    pdf.savefig(fig)
    plt.close(fig)


def main():
    with PdfPages(OUT_PDF) as pdf:
        d = pdf.infodict()
        d["Title"] = "1977 Piper Turbo Arrow III (TSIO-360) 2-Plate Sliding-Gate Oil Cooler Restrictor (Rev S1)"
        d["Author"] = "Antigravity CAD Engineering"
        build_page_1_exploded(pdf)
        build_page_2_details(pdf)
        build_page_3_mr1_cnc(pdf)
        build_page_4_bom(pdf)
        build_page_5_plates_dwg(pdf)
        build_page_6_supports_dwg(pdf)
        build_page_7_mr1_walkthrough(pdf)
    print(f"Generated Rev S1 7-page Sliding-Plate PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
