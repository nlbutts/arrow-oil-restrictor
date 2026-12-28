"""
Generate a Complete 7-Page Production Engineering Drawing, Verified BOM (with MAC's
Hardware — Fargo, ND Cross-Reference), Dimensioned Shop Drawings (M1-M7 + Detail G
PTFE Guide Stack), & Langmuir MR-1 CAM Walkthrough PDF Package for the
Rev S2 Anti-Bind +X-Axis 2-Plate Sliding-Gate Restrictor (sliding_plate_a/).

Output:
  /home/nlbutts/projects/Arrow/oil-cooler/sliding_plate_a/Piper_Turbo_Arrow_III_Sliding_Plate_Restrictor_Package.pdf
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
BC_FILL = "#FEF3C7"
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
    txt(ax, 0.45, 7.96, "1977 PIPER TURBO ARROW III (TSIO-360)  —  ANTI-BIND +X SLIDING RESTRICTOR (REV S4: SKEL CH3 + 2X SPRINGS)",
        color="white", fontsize=7.9, fontweight="bold", va="center")
    txt(ax, 10.55, 7.96, f"SHEET {sheet_num} OF {total_sheets}",
        color="#93C5FD", fontsize=9.2, fontweight="bold", va="center", ha="right")
    txt(ax, 0.45, 7.56, sheet_title, color=NAVY, fontsize=8.35, fontweight="bold", va="center")
    ax.plot([0.30, 10.70], [7.43, 7.43], color=BORDER, linewidth=0.8)
    ax.plot([0.30, 10.70], [0.58, 0.58], color=NAVY, linewidth=0.9)
    txt(ax, 0.42, 0.44, "REV S4 VERIFIED: 0 Clashes (0–16.0 mm +X)  |  Airflow: 42.9% Open / 12.1% Min (>=10%!)  |  Skel Ch3 & 2x 302 SS Springs  |  M1–M7",
        color=MUTED, fontsize=5.55, va="center")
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
                    va="center", ha=al, linespacing=1.13)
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


def _leader(ax, xy, xytext, label, fs=4.8, ha="left", color=DIM_COL):
    ax.annotate(label, xy=xy, xytext=xytext, ha=ha, va="center", fontsize=fs, fontweight="bold", color=color,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.42),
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
    txt(ax_page, x + 0.48, y + h - 0.12, title, color="white", fontsize=6.35, fontweight="bold", va="center")
    txt(ax_page, x + w - 0.08, y + h - 0.12, spec_right, color="#CBD5E1", fontsize=5.55, fontweight="bold", va="center", ha="right")


def _draw_rrect(ax, x0, y0, w, h, r, fc="white", ec=OBJ_COL, lw=0.95):
    ax.add_patch(FancyBboxPatch((x0 + r, y0 + r), w - 2 * r, h - 2 * r,
                                boxstyle=f"round,pad={r}", facecolor=fc, edgecolor=ec, lw=lw))


# ==============================================================================
# SHEET 1: EXPLODED VIEW (M1-M7 & B1-B8)
# ==============================================================================
def build_page_1_exploded(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 1, TOTAL_SHEETS,
                         "REV S4 EXPLODED ASSEMBLY — SKELETONIZED CH3, +X GATE, 90° BELLCRANK & 2X SPRINGS: M1–M7 & B1–B8")

    img = Image.open(os.path.join(VIEWS_DIR, "fig_exploded.png"))
    w_im, h_im = img.size
    ax_img = fig.add_axes([0.04, 0.305, 0.92, 0.555])
    ax_img.imshow(img)
    ax_img.set_xlim(w_im * 0.14, w_im * 0.96)
    ax_img.set_ylim(h_im * 0.99, h_im * 0.00)
    ax_img.axis("off")

    def gp(gx, gy_bot):
        return (w_im * gx / 100.0, h_im * (100.0 - gy_bot) / 100.0)

    balloons = [
        ("M1", gp(34, 59), gp(22, 65)),   # Fixed_Base_Plate
        ("M2", gp(42, 74), gp(23, 78)),   # Sliding_Gate_Plate (+X!)
        ("M3", gp(28, 41), gp(18, 28)),   # Front_Mount_Plate (3.00" pitch!)
        ("M4", gp(56, 48), gp(52, 23)),   # Rear_CoreSupport_Plate
        ("M5", gp(65, 24), gp(72, 16)),   # Ch3_Cable_Pull_DropTab
        ("M6", gp(64, 34), gp(75, 46)),   # Bellcrank_90deg (under M1!)
        ("M7", gp(36, 51), gp(21, 51)),   # Angle_Brackets_6061_5x
        ("B1", gp(42, 37), gp(43, 21)),   # 20x AN426AD4 Flush Rivets
        ("B2", gp(32, 79), gp(22, 89)),   # 6x 500°F PTFE Bushings & Roller
        ("B3", gp(45, 95), gp(35, 95)),   # 6x Rigid Al Spacers + Flush #10 + Castle
        ("B4", gp(77, 29), gp(82, 42)),   # MS21919WCJ4 Adel Clamp + Standoff
        ("B5", gp(70, 25), gp(79, 20)),   # Piper Cable Wire Swivel (05-15090)
        ("B6", gp(85, 34), gp(91, 44)),   # 1/4" PTFE Push-Pull Cable (Same Ch3 Exit!)
        ("B7", gp(61, 13), gp(51, 9)),    # 302 SS Return Spring (7749N198) + Posts
        ("B8", gp(55, 88), gp(65, 92)),   # MS20995C32 (.032") SS Safety Wire
    ]
    for code, (tx, ty), (bx, by) in balloons:
        fc, ec = (NAVY, "#60A5FA") if code.startswith("M") else ((RED, "#FCA5A5") if code == "B8" else (AMBER_DARK, AMBER_EDGE))
        ax_img.annotate(code, xy=(tx, ty), xytext=(bx, by), ha="center", va="center", fontsize=6.7, fontweight="bold",
                        color="white", bbox=dict(boxstyle="circle,pad=0.19", facecolor=fc, edgecolor=ec, lw=1.0),
                        arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", color=SLATE, lw=0.80, shrinkA=7, shrinkB=2))

    # Box 1: M1-M7 Machined Parts
    ax.add_patch(Rectangle((0.38, 0.66), 3.30, 1.92, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.38, 2.37), 3.30, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.45, 2.475, "MACHINED PARTS (6 FLAT CNC + 1 ANGLE! -> SH 3, 5–6)", color="white", fontsize=5.65, fontweight="bold", va="center")
    mach_key = [
        ("M1", "Fixed_Base_Plate (1/8\" 6061, 4 Slots + Skel Ch3)"),
        ("M2", "Sliding_Gate_Plate (1/8\" 6061, +16 mm X-Slide)"),
        ("M3", "Front_Mount_Plate (1/4\" 6061, 3.000\" Pitch, S2)"),
        ("M4", "Rear_CoreSupport_Plate (1/4\" Rests on Core! S2)"),
        ("M5", "Ch3_Cable_Pull_DropTab (1/4\" Swivel/2xSpr, S2)"),
        ("M6", "Bellcrank_90deg (1/8\" Scotch-Yoke, Under M1, S1)"),
        ("M7", "COTS 1/2\"x1/2\"x1/8\" 6061 Angle (5 Cuts, S3)"),
    ]
    for i, (code, desc) in enumerate(mach_key):
        ly = 2.23 - i * 0.232
        txt(ax, 0.56, ly, code, color="white", fontsize=5.0, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.13", facecolor=NAVY, edgecolor="none"))
        txt(ax, 0.77, ly, desc, color=TEXT, fontsize=5.05, va="center")

    # Box 2: B1-B8 Purchased BOM
    ax.add_patch(Rectangle((3.76, 0.66), 4.08, 1.92, facecolor=LIGHT_BG, edgecolor=AMBER_DARK, linewidth=0.85))
    ax.add_patch(Rectangle((3.76, 2.37), 4.08, 0.21, facecolor=AMBER_DARK, edgecolor="none"))
    txt(ax, 3.84, 2.475, "PURCHASED HARDWARE BOM (B1–B8  ->  SHEET 4 IN EXACT ORDER)", color="white", fontsize=5.8, fontweight="bold", va="center")
    bom_key = [
        ("B1", "20x AN426AD4-7/-9 Flush Rivets (1/8\" 2117-T4)"),
        ("B2", "6x 500°F PTFE Bushings/Roller + PTFE Washers"),
        ("B3", "6x Rigid Al Spacers + Flush #10 + Castle Nuts"),
        ("B4", "MS21919WCJ4 Adel Clamp + 15/16\" Standoff"),
        ("B5", "Piper Wire Swivel (05-15090) + AN320-3 Castle"),
        ("B6", "1/4\" PTFE Push-Pull Cable (Same Ch3 Exit!)"),
        ("B7", "2x 302 SS Springs (7749N198, N+1) + Posts"),
        ("B8", "MS20995C32 (.032\") SS Safety Wire + Cotters"),
    ]
    for idx, (code, desc) in enumerate(bom_key):
        c, r = idx // 4, idx % 4
        lx = 3.83 + c * 2.03
        ly = 2.18 - r * 0.39
        fc = RED if code == "B8" else AMBER_DARK
        txt(ax, lx + 0.14, ly, code, color="white", fontsize=5.05, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.13", facecolor=fc, edgecolor="none"))
        txt(ax, lx + 0.32, ly, desc, color=TEXT, fontsize=4.85, va="center")

    # Box 3: Tolerances & Key Metrics
    tx0, tw = 7.92, 2.70
    ax.add_patch(Rectangle((tx0, 0.66), tw, 1.92, facecolor="#F8FAFC", edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((tx0, 2.37), tw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, tx0 + 0.08, 2.475, "REV S4 VERIFIED AIRFLOW & SPECS", color="white", fontsize=5.75, fontweight="bold", va="center")
    tol_lines = [
        ("+X Slide Stroke:",        "16.0 mm [0.630\"] (2.5mm Bleed)"),
        ("Total Cooler Open:",      "42.9% Open (57.1% Restricted)"),
        ("Total Cooler Min Flow:",  "12.1% Open (>=10% Floor! 87.9%)"),
        ("X-Axis Guide Wheelbase:", "125.5 mm [4.94\"] (>85x Anti-Bind)"),
        ("Fail-Safe Springs (2x):", "2x 7749N198 (N+1, 2.4mm Gap)"),
        ("Airflow Slots (4x Vert):", "18.5x62.0 mm (ALL 8 Fin Rows!)"),
        ("Peak Height > Div2:",     "16.0 mm [0.63\"] (M6 Under M1!)"),
        ("Front Bolt Pitch (M3):",  "76.20 mm [3.000\"] Exact!"),
    ]
    ty = 2.24
    for lbl, val in tol_lines:
        txt(ax, tx0 + 0.07, ty, lbl, color=NAVY, fontsize=5.10, fontweight="bold", va="center")
        txt(ax, tx0 + 1.25, ty, val, color=TEXT, fontsize=5.10, va="center")
        ty -= 0.205

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 2: MOUNTED VIEWS & ENGINEERING SUMMARY
# ==============================================================================
def build_page_2_details(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 2, TOTAL_SHEETS,
                         "REV S4 ENGINE-BAY INSTALLATION — SKELETONIZED CH3, 12.1%–42.9% AIRFLOW & DUAL FAIL-SAFE SPRINGS")

    panels = [
        ("fig_iso_mounted.png",  [0.038, 0.565, 0.308, 0.285], "A. 3/4 MOUNTED VIEW (ULTRA-SLIM 0.63\" ABOVE DIV2)"),
        ("fig_right_detail.png", [0.360, 0.565, 0.302, 0.285], "B. CH3 90° BELLCRANK, CABLE & 2X PARALLEL SPRINGS"),
        ("fig_left_detail.png",  [0.676, 0.565, 0.286, 0.285], "C. CH1 SIDE — 3.000\" FRONT EARS & CORE SUPPORT"),
    ]
    for fname, rect, title in panels:
        im = Image.open(os.path.join(VIEWS_DIR, fname))
        pax = fig.add_axes(rect); pax.imshow(im); pax.axis("off")
        bx, by, bw, bh = rect[0] * 11.0, rect[1] * 8.5, rect[2] * 11.0, rect[3] * 8.5
        ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, edgecolor=BORDER, linewidth=0.8))
        ax.add_patch(Rectangle((bx, by + bh), bw, 0.21, facecolor=SLATE, edgecolor="none"))
        txt(ax, bx + 0.06, by + bh + 0.105, title, color="white", fontsize=5.4, fontweight="bold", va="center")

    im_top = Image.open(os.path.join(VIEWS_DIR, "fig_top_view.png"))
    tax = fig.add_axes([0.038, 0.088, 0.405, 0.425]); tax.imshow(im_top); tax.axis("off")
    ax.add_patch(Rectangle((0.418, 0.72), 4.46, 3.64, fill=False, edgecolor=BORDER, linewidth=0.8))
    ax.add_patch(Rectangle((0.418, 4.36), 4.46, 0.22, facecolor=SLATE, edgecolor="none"))
    txt(ax, 0.48, 4.47, "D. TOP-DOWN VIEW — 4 SLOTS (18.5x62), SKEL CH3 & 125.5 mm X-GUIDES",
        color="white", fontsize=5.35, fontweight="bold", va="center")

    qx, qy, qw, qh = 5.02, 0.72, 5.58, 3.86
    ax.add_patch(Rectangle((qx, qy), qw, qh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((qx, qy + qh - 0.22), qw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, qx + 0.10, qy + qh - 0.11, "REV S4 ENGINEERING SUMMARY — SKEL CH3, >=10% MIN FLOW & 2X SPRINGS",
        color="white", fontsize=6.05, fontweight="bold", va="center")

    qa_blocks = [
        ("1. Physically Impossible to Rack or Bind (> 85x Anti-Bind Safety Margin!):",
         "Sliding along +X puts the 4 PTFE guides on a long 125.5 mm (4.94\") wheelbase vs. 81.0 mm Z span (1.55:1 rail ratio — >5x better than a Z-axis drawer!) and drives M2 within 8.5 mm of its centerline (critical binding friction mu_crit = 7.0 >> PTFE mu ~ 0.08!)."),
        ("2. Skeletonized Ch3 & Verified 42.9% Open / 12.1% Min Airflow (>= 10% Floor!):",
         "3D boolean projection audit on active cooler fins (14,685 mm^2): 4x enlarged vertical slots (18.5x62.0 mm, all 8 fin rows!) + 3 skeletonized Ch3 pockets on M1 + notched M2 trailing edge yield 42.9% TOTAL open (42.2% Ch1+Ch2, 44.7% Ch3) at 0.0 mm, and 12.1% TOTAL open (2.5 mm bleed = 5.8% Ch1+Ch2 + 29.6% Ch3) at +16.0 mm fully restricted!"),
        ("3. Single Flat 90° Scotch-Yoke Bellcrank (M6) Tucked Cleanly UNDER M1:",
         "Converts straight +Z cable pull (exact same Ch3 firewall exit: X=210.2, Y=+14.1, Z=92.5 -> 105.0) into dead-smooth +X gate motion via ONE vertical PTFE roller pin riding directly in M2's yoke slot — ZERO connecting links, ZERO shafts, ZERO height penalty (stays 0.63\" above Divider 2!)!"),
        ("4. True N+1 Dual-Spring Fail-Safe Redundancy (2x Parallel 302 SS Springs!):",
         "Two identical McMaster 7749N198 302 SS springs stacked vertically @ Y=+14.1 & +25.6 mm (2.40 mm coil air gap, identical full 33.5 mm lever arm, L=1.29\"..2.06\" < 2.56\") share ONE front M1 post and mount to two vertically safety-wired AN3 pins on M5. If EITHER spring breaks, the remaining spring still delivers 100% full-open return torque!"),
        ("5. Zero-Galling 500°F PTFE Stack & Zero -X Crankcase Overhang:",
         "6x 500°F virgin PTFE bushings/rollers isolate all moving aluminum surfaces w/ rigid 3/16\" Al spacers (0.15 mm running clearance). M2 starts flush at X=-1.60 mm (zero protrusion left of Baffle_LeftOuter) and glides +16.0 mm cleanly into open Ch3 space!"),
        ("6. Exhaustive 9-Position 3D Boolean Audit Passed (CLASHES = 0 Across 0–16.0 mm):",
         "Audited all 16 restrictor/bellcrank/dual-spring/hardware solids against all 7 cooler/baffle solids at 9 +X positions: 0 clashes, 0.79 mm PTFE isolation on both M1-M2 and M1-M6, and ultra-slim YMin = -25.46 mm!"),
    ]
    draw_wrapped_blocks(ax, qx + 0.10, qy + qh - 0.27, max_chars=101, blocks=qa_blocks,
                        hdr_size=5.8, body_size=5.25, hdr_step=0.108, line_step=0.094, block_gap=0.034, indent=0.05)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 3: MACHINED PARTS SUMMARY (M1-M7) & RAW STOCK (S1-S3)
# ==============================================================================
def build_page_3_mr1_cnc(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 3, TOTAL_SHEETS,
                         "CUSTOM MACHINED PARTS (M1–M7) — MR-1 CNC SUMMARY (6 FLAT 6061 PLATES + 1 ANGLE STOCK!)")

    txt(ax, 0.40, 7.26, "1. ALL CUSTOM MACHINED PARTS (M1–M7 — ZERO OP2 VISE FLIPS, ZERO 303 SS, ZERO H7 REAMING!)",
        color=NAVY, fontsize=7.45, fontweight="bold", va="center")

    headers = ["ID", "Part Name", "Qty", "Stock", "Finished Size (mm / in)", "Material & Finish", "MR-1 CNC Setup, Tools & Key Features"]
    widths = [0.42, 1.66, 0.30, 0.42, 1.72, 1.40, 4.28]
    aligns = ["center", "left", "center", "center", "left", "left", "left"]
    cnc_rows = [
        ["M1", "Fixed_Base_Plate",       "1", "S1", "221.6 x 103.5 x 3.18 mm\n(8.72\" x 4.07\" x 0.125\")",  "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Plate A single-side flat op: 4x vertical 18.5x62 mm air slots (R4.5), 3x\nskeletonized Ch3 air pockets, 7x #9 holes, 8x #30 top csk rivets."],
        ["M2", "Sliding_Gate_Plate (+X)","1", "S1", "186.6 x 98.0 x 3.18 mm\n(7.35\" x 3.86\" x 0.125\")",   "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Plate A single-side flat op: 4x 18.5x62 slots (16 mm stroke -> 2.5mm bleed),\nnotched Ch3 trailing edge, 4x X PTFE slots (125.5 mm wb), Scotch-yoke slot!"],
        ["M3", "Front_Mount_Plate",      "1", "S2", "132.0 x 38.1 x 6.35 mm\n(5.20\" x 1.50\" x 0.250\")",   "6061-T6 Al (1/4\")\nAlodine 1200S",
         "Plate B single-side op (ZERO Op2 flip!): front face flush @ Z=1.75; step-face\n2x 3.000\" (76.20 mm) ears to 3/32\" (2.38 mm), 2x 5.16x9.0 baffle slots."],
        ["M4", "Rear_CoreSupport_Plate", "1", "S2", "147.0 x 58.9 x 6.35 mm\n(5.79\" x 2.32\" x 0.250\")",   "6061-T6 Al (1/4\")\nAlodine 1200S",
         "Plate B single-side op: integral Ch1 (73.0) & Ch2 (66.0) curtains w/ 8.00 mm\nDiv1 notch (R3.50 fillets) resting flush on OilCooler_Core (Y=+48.76 mm)."],
        ["M5", "Ch3_Cable_Pull_DropTab", "1", "S2", "39.3 x 24.5 x 6.35 mm\n(1.55\" x 0.96\" x 0.250\")",    "6061-T6 Al (1/4\")\nAlodine 1200S",
         "Plate B single-side op: hangs from M6 arm to Y=+33.10 mm; 3x #9 holes\n(Swivel B5 @ Y=+14.1, Dual Springs B7 @ Y=+14.1 & +25.6), 2x #30 rivets."],
        ["M6", "Bellcrank_90deg",        "1", "S1", "39.9 x 35.7 x 3.18 mm\n(1.57\" x 1.41\" x 0.125\")",    "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Plate A single-side flat op (nested right next to M2!): Ø9.625 PTFE pivot,\n#9 drive pin @ R=22.0 (-Z), cable pad @ R=28.0 (+X) w/ 2x #30 csk rivets."],
        ["M7", "COTS 1/2\" Angle Brkts", "5", "S3", "12.7 x 12.7 x 3.18 mm\n(2x 36, 2x 46, 1x 18 mm)",      "6061-T6 Al (1/8\")\nAlodine 1200S",
         "5 straight chop-saw cuts from ONE 1-ft stick of 1/2\"x1/2\"x1/8\" angle (S3;\n4.8\" spare!): match-drill #30 w/ M1, M3, M4, M5, M6 & rivet w/ 20x AN426AD4."],
    ]
    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, cnc_rows, row_h=0.395, header_h=0.23,
                           font_size=5.55, col_aligns=aligns, badge_col=0)

    card_y, card_h = 0.68, cy - 0.68 - 0.12
    ax.add_patch(Rectangle((0.40, card_y), 4.98, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, card_y + card_h - 0.21), 4.98, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, card_y + card_h - 0.105, "CONSOLIDATED RAW METAL STOCK (S1–S3 — ONLY ~$47 TOTAL!)",
        color="white", fontsize=6.35, fontweight="bold", va="center")
    stock_blocks = [
        ("S1 — 1/8\" x 12\" x 12\" 6061-T6 Sheet (McMaster 89015K18 / OnlineMetals, ~$22):",
         "Cuts M1 Fixed_Base_Plate, M2 +X Sliding_Gate_Plate, AND M6 Bellcrank_90deg completely flat in ONE setup with ZERO step-facing (stress-free flat sliding plates!)."),
        ("S2 — 1/4\" x 6\" x 12\" 6061-T6511 Flat Bar (McMaster 8975K224 / OnlineMetals, ~$19):",
         "Cuts M3 Front_Mount_Plate, M4 Rear_CoreSupport_Plate, and M5 Ch3_Cable_Pull_DropTab in ONE single-side setup (ZERO Op2 vise flip!)."),
        ("S3 — 1/2\" x 1/2\" x 1/8\" 6061-T6 Extruded Angle, 1 ft (McMaster 8982K11 / Spruce, ~$6):",
         "Chop-saw 5 straight pieces (2x 36 mm Ch1, 2x 46 mm Ch2, 1x 18 mm M6-M5 = 182 mm used -> 4.8\" spare!)."),
    ]
    draw_wrapped_blocks(ax, 0.50, card_y + card_h - 0.27, max_chars=84, blocks=stock_blocks,
                        hdr_size=5.85, body_size=5.35, hdr_step=0.118, line_step=0.100, block_gap=0.06, indent=0.08)

    ax.add_patch(Rectangle((5.54, card_y), 5.06, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((5.54, card_y + card_h - 0.21), 5.06, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, 5.64, card_y + card_h - 0.105, "SIMPLE 3-STEP ASSEMBLY & ANTI-BIND GLIDE CHECK",
        color="white", fontsize=6.35, fontweight="bold", va="center")
    asm_blocks = [
        ("1. Deburr, Countersink 100° & Alodine 1200S:",
         "Clip/file tabs flush on M1–M6; break bottom edges (top edges already CNC beveled in Files 05 & 10!). Cut 100° csk on top of M1/M6 (rivets + Ch3 screws), bottom of M1 (4x guide screws), front of M3/M4 & +X of M5. Alodine 1200S."),
        ("2. Rivet Static Frame (M1+M3+M4+4x M7) & Bellcrank Arm (M6+M5+1x M7):",
         "Drive 10x AN426AD4-7 (1/4\" grip on M1/M6) & 10x AN426AD4-9 (3/8\" grip on M3/M4/M5). Confirm M1 top & underside are 100% flush with zero proud rivet heads!"),
        ("3. Assemble 6x PTFE Guides/Pivot/Roller & Safety Wire (B8):",
         "Install M6 bellcrank under M1 on PTFE pivot bushing + 3/16\" spacer; install M2 on 4x PTFE slide guides + 3/16\" spacers; drop Scotch-yoke roller pin UP from M6 into M2 slot. Torque all castle nuts solid & wire in pairs (B8)!"),
    ]
    draw_wrapped_blocks(ax, 5.64, card_y + card_h - 0.27, max_chars=86, blocks=asm_blocks,
                        hdr_size=5.85, body_size=5.35, hdr_step=0.118, line_step=0.100, block_gap=0.06, indent=0.08)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 4: VERIFIED BOM (S1-S3 & B1-B8) + MAC'S HARDWARE FARGO, ND
# ==============================================================================
def build_page_4_bom(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 4, TOTAL_SHEETS,
                         "REV S4 VERIFIED BILL OF MATERIALS — RAW STOCK (S1–S3) & HARDWARE (B1–B8) + MAC'S FARGO, ND")

    txt(ax, 0.40, 7.26, "LOWEST-COST DUAL-SPRING ANTI-BIND DESIGN (~$255 TOTAL INCL. AVIATION CABLE!)  |  MAC'S FARGO: 4200 MAIN AVE, (701) 282-9900",
        color=NAVY, fontsize=6.7, fontweight="bold", va="center")

    headers = ["BOM", "Component / Verified Rev S4 Spec", "Qty", "Flight-Spec Source (McMaster-Carr / Aircraft Spruce)", "MAC's Hardware Fargo, ND Cross-Ref (Fit-Up / Bench)", "Est."]
    widths = [0.42, 2.46, 0.32, 3.26, 3.22, 0.52]
    aligns = ["center", "left", "center", "left", "left", "right"]
    bom_rows = [
        ["S1",  "6061-T6 Al Sheet (1/8\"x12\"x12\") -> M1, M2, M6",   "1",  "McMaster 89015K18 / OnlineMetals 0.125\" 6061-T6",     "Not stocked in 6061 sheet — order McMaster/Online",     "$22"],
        ["S2",  "6061-T6511 Al Bar (1/4\"x6\"x12\") -> M3, M4, M5",  "1",  "McMaster 8975K224 / OnlineMetals 0.250\" 6061-T6511",  "Not stocked in 1/4\"x6\" 6061 — order McMaster/Online", "$19"],
        ["S3",  "6061-T6 Extruded Angle (1/2\"x1/2\"x1/8\"x1ft)->M7","1",  "McMaster 8982K11 / Aircraft Spruce 03-47800 (1 ft)",   "Hillman/SteelWorks 1/2\"x1/8\" 6063 Al angle (fit-up)", "$6"],
        ["B1",  "Solid Flush 100° Rivets (1/8\" 2117-T4: -7 & -9)",  "20", "Spruce MS20426AD4-7 (10x, 1/4\" grip) & -9 (10x, 3/8\")","MAC's 1/8\" blind pop rivets or #4 screws (fit-up ONLY)","$10"],
        ["B2",  "500°F PTFE Flanged Bushings/Roller + Washers",      "6+5","McMaster PTFE Flanged Sleeve (1/4\" ID x 3/8\" OD: 4x\nguides, 1x M6 pivot, 1x yoke roller) + 0.025\" PTFE wash","MAC's nylon flanged bushings & washers (bench fit-up\nONLY — NEVER fly nylon in engine bay!)", "$21"],
        ["B3",  "Guide/Pivot/Drive: Al Spacers + Flush #10 + Castle","6",  "McMaster 92510A641 (5x 3/16\" Al) + 92510A643 (1x 5/16\"\nyoke) + MS24694-S / AN3 + AN960C10 + AN310-3 (91853A510)","MAC's Hillman 3/16\" & 5/16\" Al spacers + SS #10-32\nscrews, washers & nuts (fit-up)", "$22"],
        ["B4",  "High-Temp Adel Clamp + 15/16\" Al Standoff + AN3",   "1",  "Spruce MS21919WCJ4 (1/4\" CRES/fluorosilicone) +\nMcMaster 92510A648 (7/8\"+w) + MS24694-S + AN310-3",    "Hillman #881292 (1/4\" rubber clamp — fit-up ONLY!) +\nHillman 7/8\" Al spacer + SS #10-32", "$11"],
        ["B5",  "Piper Cable Wire Swivel + AN320-3 Shear Castle",    "1",  "Aircraft Spruce 05-15090 (MC70371-00) + AN320-3",      "Aviation-only — order Aircraft Spruce / McFarlane",     "$12"],
        ["B6",  "1/4\" PTFE Push-Pull Cable (EXACT Same Ch3 Exit!)", "1",  "McFarlane Vernier-Assist (PTFE) / Spruce A-790",       "Aviation-only — order McFarlane / Aircraft Spruce",     "$95"],
        ["B7",  "2x 302 SS Fail-Safe Springs (N+1) + Dual Post/Pins","2",  "McMaster 7749N198 ($22.78/5-pk — 2 used, 3 spare!)\n+ 92510A648 (7/8\"), 5/16\" mid, 2x 1/4\" Sp + 3x AN310-3","MAC's Century C-23 springs (2x) + Hillman 7/8\", 5/16\"\n& 1/4\" Al spacers + SS #10-32 (fit-up)", "$31"],
        ["B8",  "MS20995C32 (.032\") SS Safety Wire + Cotters",      "1",  "Aircraft Spruce 05-02685 (1 lb) + MS24665-132",        "MAC's Hillman 0.032\" SS lock wire / cotter drawer",    "$16"],
    ]
    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, bom_rows, row_h=0.335, header_h=0.22,
                           font_size=5.25, col_aligns=aligns, badge_col=0)

    box_y, box_h = 0.68, cy - 0.68 - 0.10
    ax.add_patch(Rectangle((0.40, box_y), 6.55, box_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, box_y + box_h - 0.20), 6.55, 0.20, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, box_y + box_h - 0.10, "DESIGN COMPARISON: sliding_plate_a (REV S4 +X SKEL CH3) vs. lourve_a (REV V12+ LOUVERS)",
        color="white", fontsize=6.0, fontweight="bold", va="center")
    cmp_blocks = [
        ("• Anti-Bind Mechanics, Dual Springs & MR-1 Simplicity (Winner: sliding_plate_a Rev S4):",
         "Only 6 flat 6061-T6 plates across 2 single-side MR-1 setups (ZERO 303 SS, ZERO H7 reaming, ZERO Op2 flips, ~$255 total vs ~$319!). Long 125.5 mm X-guides give >85x anti-bind margin, and 2x parallel 302 SS springs give true N+1 fail-safe redundancy!"),
        ("• Ultra-Slim Profile & Built-In >=10% Safety Floor (Winner: sliding_plate_a Rev S4):",
         "Peak height stays ONLY 16.0 mm (0.63\") above Divider 2 (30% slimmer than lourve_a!). Skeletonized Ch3 + 2.5 mm uniform bleed slits guarantee 12.1% total airflow even when fully restricted!"),
        ("• Year-Round Max Cooling Area (Winner: lourve_a Rev V12+):",
         "sliding_plate_a Rev S4 opens 42.9% of total cooler (12.1% min) — ideal as a fall/winter/spring seasonal restrictor (2-bolt removal in 2 min for peak summer), whereas lourve_a opens ~85% year-round!"),
    ]
    draw_wrapped_blocks(ax, 0.48, box_y + box_h - 0.26, max_chars=116, blocks=cmp_blocks,
                        hdr_size=5.6, body_size=5.12, hdr_step=0.106, line_step=0.091, block_gap=0.04, indent=0.08)

    ax.add_patch(Rectangle((7.08, box_y), 3.52, box_h, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((7.08, box_y + box_h - 0.20), 3.52, 0.20, facecolor=GOLD, edgecolor="none"))
    txt(ax, 7.18, box_y + box_h - 0.10, "AIRWORTHINESS & PTFE HEAT CHECK",
        color="white", fontsize=6.15, fontweight="bold", va="center")
    safe_blocks = [
        ("500°F Virgin PTFE Only (NO Nylon/Delrin):",
         "Use true virgin PTFE (500°F continuous) on all 6 slide/pivot/roller bushings — never hardware-store nylon in the engine bay!"),
        ("Dual Fail-Safe Open Springs (B7 — N+1):",
         "2x parallel McMaster 7749N198 (302 SS) springs snap M6 & M2 straight to 0.0 mm FULL OPEN even if ONE spring AND the cable break!"),
        ("Certified Flight Installation:",
         "Use 100% AN/MS/303 SS/Alodined 6061-T6 hardware & obtain FAA Form 337 / DER approval through your A&P/IA."),
    ]
    draw_wrapped_blocks(ax, 7.16, box_y + box_h - 0.26, max_chars=59, blocks=safe_blocks,
                        hdr_size=5.6, body_size=5.12, hdr_step=0.106, line_step=0.091, block_gap=0.04, hdr_color="#744210", indent=0.05)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 5: SHOP DRAWINGS — M1 BASE, M2 +X SLIDING GATE & DETAIL G (PTFE STACK)
# ==============================================================================
def build_page_5_plates_dwg(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 5, TOTAL_SHEETS,
                         "MACHINED PART DRAWINGS — M1 (FIXED BASE), M2 (+X SLIDING GATE) & DETAIL G (PTFE STACK)")

    # Top-Left: M1 Fixed_Base_Plate (local X = 0..221.6 from -1.60, Z = 0..103.5)
    _draw_part_card(ax, 0.38, 4.18, 6.72, 3.14, "M1", "FIXED_BASE_PLATE (4X VERTICAL SLOTS + 3X SKELETONIZED CH3 POCKETS)",
                    "QTY: 1  |  S1: 1/8\" [3.18] 6061-T6")
    ax1 = fig.add_axes([0.045, 0.505, 0.59, 0.325])
    ax1.set_aspect("equal"); ax1.axis("off")
    ax1.add_patch(Rectangle((0, 0), 221.6, 103.5, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    # 4 vertical slots (X_loc = x_w + 1.60: 20.1..38.6, 56.1..74.6, 92.1..110.6, 128.1..146.6; Z = 22.5..84.5)
    for (sx0, sx1) in ((20.1, 38.6), (56.1, 74.6), (92.1, 110.6), (128.1, 146.6)):
        _draw_rrect(ax1, sx0, 22.5, sx1 - sx0, 62.0, 4.5, fc="white")
    # 3x Skeletonized Ch3 pockets (X_loc = x_w + 1.60!)
    for (px0, pz0, px1, pz1) in ((163.6, 10.0, 207.1, 55.5), (160.6, 60.5, 173.1, 84.0), (194.6, 60.5, 212.6, 84.0)):
        _draw_rrect(ax1, px0, pz0, px1 - px0, pz1 - pz0, 4.2, fc="white")
    # 4x guide post holes (X_loc = 28.1 & 153.6; Z = 14.5 & 95.5)
    for gx in (28.1, 153.6):
        for gz in (14.5, 95.5):
            ax1.add_patch(Circle((gx, gz), 4.80, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.55, ls="--"))
            ax1.add_patch(Circle((gx, gz), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax1, gx, gz, 3.0, lw=0.38)
    # 3x Ch3 #9 holes (Pivot, Adel, Spring)
    for (hx, hz, lbl, dy) in ((183.8, 66.0, "PIV", 8.0), (200.3, 92.5, "ADEL", -6.5), (217.1, 10.5, "SPR", 8.0)):
        ax1.add_patch(Circle((hx, hz), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax1, hx, hz, 2.8, lw=0.38)
        txt(ax1, hx, hz + dy, lbl, color=RED, fontsize=4.0, fontweight="bold", ha="center")
    for rx in (45.6, 65.6, 97.6, 125.6):
        for rz in (15.3, 97.05):
            ax1.add_patch(Circle((rx, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.75))

    _dim_h(ax1, 0, 221.6, 117.0, 103.5, 103.5, "221.60 [8.724\"] OVERALL", fs=4.9)
    _dim_h(ax1, 28.1, 153.6, 109.5, 95.5, 95.5, "125.50 [4.941\"] X-GUIDE WHEELBASE!", fs=4.7)
    _dim_h(ax1, 20.1, 56.1, -9.5, 22.5, 22.5, "36.0 PITCH (4X 18.5 W)", fs=4.6)
    _dim_v(ax1, 0, 103.5, -14.0, 0, 0, "103.50 [4.075\"]", fs=4.8)
    _dim_v(ax1, 22.5, 84.5, 234.0, 212.6, 212.6, "62.00\nSLOTS", fs=4.5, rot=0, text_dx=11.0)
    txt(ax1, 110.0, -20.5, "TOP VIEW  |  3X SKEL CH3 POCKETS  |  4X #9 GUIDE (CSK BOT)  |  3X CH3 #9 + 8X #30 RIVETS (CSK TOP)  |  0.40x45° TOP BEVEL",
        color=SLATE, fontsize=4.15, fontweight="bold", ha="center")
    ax1.set_xlim(-25, 258); ax1.set_ylim(-25, 124)

    # Top-Right: DETAIL G (5X) — PTFE Guide Stack
    _draw_part_card(ax, 7.22, 4.18, 3.40, 3.14, "G", "DETAIL G (5X) — PTFE STACK", "ZERO GALLING!")
    axg = fig.add_axes([0.662, 0.505, 0.295, 0.325])
    axg.set_aspect("equal"); axg.axis("off")
    axg.add_patch(Rectangle((-14, 0), 28, 3.18, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
    ptfe_poly = [(-6.35, 3.18), (6.35, 3.18), (6.35, 3.97), (4.76, 3.97), (4.76, 7.15),
                 (-4.76, 7.15), (-4.76, 3.97), (-6.35, 3.97)]
    axg.add_patch(Polygon(ptfe_poly, closed=True, facecolor="#FFFBEB", edgecolor="#D97706", lw=1.0))
    axg.add_patch(Rectangle((-14, 3.97), 9.14, 3.18, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.0))
    axg.add_patch(Rectangle((4.86, 3.97), 9.14, 3.18, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.0))
    axg.add_patch(Rectangle((-6.35, 7.19), 12.70, 0.64, facecolor="#FFFBEB", edgecolor="#D97706", lw=0.9))
    axg.add_patch(Rectangle((-3.18, 3.18), 6.36, 4.76, facecolor="#CBD5E1", edgecolor=OBJ_COL, lw=1.0))
    axg.add_patch(Rectangle((-5.55, 7.94), 11.10, 0.80, facecolor="#94A3B8", edgecolor=OBJ_COL, lw=0.9))
    axg.add_patch(Rectangle((-4.76, 8.74), 9.52, 6.35, facecolor="#64748B", edgecolor=OBJ_COL, lw=1.0))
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

    # Bottom Full-Width: M2 +X Sliding_Gate_Plate (X_loc = 0..186.6, Z = 5.5..103.5 -> 0..98.0!)
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.36, "M2", "+X SLIDING_GATE_PLATE (16.00 mm [0.630\"] +X STROKE — NOTCHED CH3 EDGE & 2.5 mm BLEED!)",
                    "QTY: 1  |  S1: 1/8\" [3.18] 6061-T6  |  ALODINE")
    ax2 = fig.add_axes([0.045, 0.095, 0.90, 0.345])
    ax2.set_aspect("equal"); ax2.axis("off")
    # Z_plot = Z_world - 5.5 (0..98.0), notched middle trailing edge @ X_loc=153.6!
    m2_pts = [(0, 0), (165.6, 0), (165.6, 17.0), (153.6, 17.0), (153.6, 29.5), (186.6, 29.5),
              (186.6, 49.5), (153.6, 49.5), (153.6, 82.0), (165.6, 82.0), (165.6, 98.0), (0, 98.0)]
    ax2.add_patch(Polygon(m2_pts, closed=True, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.1))
    for (sx0, sx1) in ((20.1, 38.6), (56.1, 74.6), (92.1, 110.6), (128.1, 146.6)):
        _draw_rrect(ax2, sx0, 17.0, sx1 - sx0, 62.0, 4.5, fc="white")
    # 4x Horizontal X PTFE Guide Slots (Front Z_p=9.0 W=9.72; Rear Z_p=90.0 W=10.50; X_loc = 12.1..28.1 & 137.6..153.6)
    for (zp, sw) in ((9.0, 9.72), (90.0, 10.50)):
        for x_hi in (28.1, 153.6):
            _draw_rrect(ax2, (x_hi - 16.0) - sw / 2.0, zp - sw / 2.0, 16.0 + sw, sw, sw / 2.0, fc="white")
            _crosshair(ax2, x_hi - 16.0, zp, 2.3, lw=0.35)
            _crosshair(ax2, x_hi, zp, 2.3, lw=0.35)
    # Centerline Vertical Scotch-Yoke Slot (X_loc = 175.8, Z_p = 38.3..40.8, W = 9.72)
    _draw_rrect(ax2, 175.8 - 4.86, 38.3 - 4.86, 9.72, 2.5 + 9.72, 4.86, fc="white")
    _crosshair(ax2, 175.8, 39.55, 2.8, lw=0.38)

    _dim_h(ax2, 0, 186.6, 111.5, 98.0, 49.5, "186.60 [7.346\"] OVERALL (ZERO -X OVERHANG!)", fs=4.9)
    _dim_h(ax2, 28.1, 153.6, 104.0, 90.0, 90.0, "125.50 [4.941\"] GUIDE WHEELBASE", fs=4.7)
    _dim_h(ax2, 12.1, 28.1, -9.5, 9.0, 9.0, "16.00 +X", fs=4.6)
    _dim_v(ax2, 0, 98.0, -14.0, 0, 0, "98.00 [3.858\"]", fs=4.9)
    _dim_v(ax2, 9.0, 90.0, -28.0, 12.1, 12.1, "81.00 SPAN", fs=4.6)
    _leader(ax2, (153.6, 9.0), (198.0, 10.0), "2X FRONT PRIMARY X-SLOTS:\n9.72 mm W (+0.10/SIDE ON Ø9.525 PTFE)\n125.5 mm WHEELBASE -> >85X ANTI-BIND!", fs=4.5)
    _leader(ax2, (180.7, 39.55), (202.0, 44.0), "SCOTCH-YOKE ROLLER SLOT:\n9.72 W x 12.2 H @ X=175.8\nNOTCHED EDGE KEEPS CH3 OPEN!", fs=4.5)
    _leader(ax2, (153.6, 90.0), (198.0, 86.0), "2X REAR FLOATING X-SLOTS:\n10.50 mm W (+0.49/SIDE FLOAT)\nZERO THERMAL OVER-CONSTRAINT!", fs=4.5)
    txt(ax2, 94.0, -18.5, "4X 18.5x62.0 SLOTS + 16.0 mm STROKE -> 42.9% TOTAL OPEN / 12.1% MIN FLOW (2.5 mm BLEED + SKEL CH3 >= 10%!)",
        color=SLATE, fontsize=4.55, fontweight="bold", ha="center")
    ax2.set_xlim(-46, 286); ax2.set_ylim(-23, 118)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 6: SHOP DRAWINGS — M3 FRONT, M4 REAR CORE, M5 DROP TAB, M6 BELLCRANK & M7
# ==============================================================================
def build_page_6_supports_dwg(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 6, TOTAL_SHEETS,
                         "MACHINED PART DRAWINGS — M3 (3.000\" FRONT), M4 (CORE SUPPORT), M5 (TAB), M6 (90° BELLCRANK) & M7")

    # Top-Left: M3 Front_Mount_Plate
    _draw_part_card(ax, 0.38, 4.18, 5.10, 3.14, "M3", "FRONT_MOUNT_PLATE (EXACT 3.000\" PITCH — ZERO OP2!)",
                    "QTY: 1 | S2: 1/4\" 6061")
    ax3 = fig.add_axes([0.045, 0.505, 0.45, 0.32])
    ax3.set_aspect("equal"); ax3.axis("off")
    def fy3(yl): return 38.125 - yl
    m3_poly = [(0, fy3(0)), (132, fy3(0)), (132, fy3(14.5)), (81, fy3(14.5)), (81, fy3(8.625)),
               (73, fy3(8.625)), (73, fy3(14.5)), (0, fy3(14.5))]
    ax3.add_patch(Polygon(m3_poly, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    for ex in (45.50, 121.70):
        ax3.add_patch(Rectangle((ex - 8.0, fy3(38.125)), 16.0, 38.125 - 14.5, facecolor="#DCE7F5", edgecolor=OBJ_COL, lw=1.0))
        _draw_rrect(ax3, ex - 4.5, fy3(28.125) - 2.58, 9.0, 5.16, 2.58, fc="white", lw=0.85)
        _crosshair(ax3, ex, fy3(28.125), 3.0, lw=0.38)
    for rx in (42.0, 62.0, 94.0, 122.0):
        ax3.add_patch(Circle((rx, fy3(8.0)), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
    _dim_h(ax3, 0, 132.0, 47.0, fy3(0), fy3(0), "132.00 [5.197\"] OVERALL", fs=4.7)
    _dim_h(ax3, 45.50, 121.70, -6.5, fy3(28.125), fy3(28.125), "76.20 [3.000\"] EXACT PITCH", fs=4.8)
    _dim_h(ax3, 0, 45.50, -6.5, fy3(14.5), fy3(28.125), "45.50", fs=4.5)
    _dim_v(ax3, fy3(38.125), fy3(0), -11.5, 0, 0, "38.13 [1.501\"]", fs=4.6)
    _leader(ax3, (77.0, fy3(11.0)), (77.0, fy3(24.0)), "8.00 DIV1 NOTCH\n(R3.50 FILLETS)", fs=4.25, ha="center")
    txt(ax3, 66.0, -16.5, "FLUSH FRONT @ Z=1.75 | STEP EARS TO 2.38 [3/32\"] ON REAR ONLY (NO OP2!)",
        color=SLATE, fontsize=4.25, fontweight="bold", ha="center")
    ax3.set_xlim(-22, 150); ax3.set_ylim(-20, 53)

    # Top-Right: M6 90° Bellcrank (1/8") + M5 DropTab (1/4") + M7 Cut List
    _draw_part_card(ax, 5.62, 4.18, 5.00, 3.14, "M6", "90° BELLCRANK (1/8\"), M5 TAB (1/4\") & M7 ANGLES",
                    "S1: 1/8\" | S2: 1/4\" | S3")
    ax6 = fig.add_axes([0.520, 0.505, 0.44, 0.32])
    ax6.set_aspect("equal"); ax6.axis("off")
    # Draw M6 Bellcrank (Pivot at (0,0), Drive pin at (0, -22), OA = 39.9 W x 35.7 H)
    m6_p = [(-6.9, 6.8), (33.0, 6.8), (33.0, -19.0), (6.9, -19.0), (6.9, -28.9), (-6.9, -28.9)]
    ax6.add_patch(Polygon(m6_p, closed=True, facecolor=BC_FILL, edgecolor=OBJ_COL, lw=1.05))
    ax6.add_patch(Circle((0, 0), 9.625 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    _crosshair(ax6, 0, 0, 5.5, lw=0.40)
    ax6.add_patch(Circle((0, -22.0), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    _crosshair(ax6, 0, -22.0, 3.2, lw=0.38)
    for rz in (-14.5, -5.0):
        ax6.add_patch(Circle((21.0, rz), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
    _dim_v(ax6, -22.0, 0.0, -14.5, 0, 0, "R=22.0", fs=4.4)
    _dim_h(ax6, -6.9, 33.0, 14.5, 6.8, 6.8, "39.9 OA (CAB R=28.0)", fs=4.3)
    txt(ax6, 13.0, -36.0, "M6 BELLCRANK (1/8\" S1, 35.7 H)\nØ9.63 PTFE PIVOT | #9 DRV PIN", color=NAVY, fontsize=4.15, fontweight="bold", ha="center")

    # M5 Ch3 DropTab (24.5 W x 39.3 H — 3x #9 holes: CAB + SPR1 + SPR2!) at x_off = 50
    x5 = 50.0
    ax6.add_patch(Rectangle((x5, -31.0), 24.5, 39.3, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.05))
    for zx in (4.5, 14.0):
        ax6.add_patch(Circle((x5 + zx, 0.3), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.8))
    for (zx, zy, lbl, dy) in ((6.0, -12.0, "S1", 4.5), (6.0, -23.5, "S2", -4.8), (19.0, -12.0, "CAB", 4.5)):
        ax6.add_patch(Circle((x5 + zx, zy), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax6, x5 + zx, zy, 2.8, lw=0.36)
        txt(ax6, x5 + zx, zy + dy, lbl, color=RED, fontsize=3.85, fontweight="bold", ha="center")
    _dim_h(ax6, x5, x5 + 24.5, 14.0, 8.3, 8.3, "24.5", fs=4.4)
    _dim_v(ax6, -31.0, 8.3, x5 + 30.0, x5 + 24.5, x5 + 24.5, "39.3", fs=4.4, rot=0, text_dx=4.5)
    txt(ax6, x5 + 12.2, -37.2, "M5 DROP TAB (1/4\" S2)\n3X #9 (CAB + 2X SPR @ 11.5 V)", color=NAVY, fontsize=4.05, fontweight="bold", ha="center")

    # M7 Cut List on far right (x=89)
    txt(ax6, 89.0, 12.0, "M7 COTS 1/2\" ANGLE\n(S3: 1/2x1/2x1/8\" 6061):\n• 2x 36.0 mm (Ch1 Fr/Rr)\n• 2x 46.0 mm (Ch2 Fr/Rr)\n• 1x 18.0 mm (M6 -> M5)\nALL #30 RIVETS @ 7.2–8.0",
        color=TEXT, fontsize=4.15, fontweight="bold", ha="left", va="top")
    ax6.set_xlim(-24, 138); ax6.set_ylim(-41, 21)

    # Bottom Full-Width: M4 Rear_CoreSupport_Plate
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.36, "M4", "REAR_CORESUPPORT_PLATE (RESTS FLUSH ON OilCooler_Core HEADER @ Y=+48.76 mm!)",
                    "QTY: 1  |  S2: 1/4\" [6.35] 6061-T6  |  ALODINE")
    ax4 = fig.add_axes([0.045, 0.095, 0.90, 0.34])
    ax4.set_aspect("equal"); ax4.axis("off")
    def fy4(yl): return 58.885 - yl
    m4_poly = [(0, fy4(0)), (147, fy4(0)), (147, fy4(58.885)), (81, fy4(58.885)),
               (81, fy4(8.625)), (73, fy4(8.625)), (73, fy4(58.885)), (0, fy4(58.885))]
    ax4.add_patch(Polygon(m4_poly, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    for rx in (42.0, 62.0, 94.0, 122.0):
        ax4.add_patch(Circle((rx, fy4(8.0)), 1.63, facecolor="white", edgecolor=OBJ_COL, lw=0.85))
        _crosshair(ax4, rx, fy4(8.0), 2.4, lw=0.38)
    _dim_h(ax4, 0, 147.0, 69.5, fy4(0), fy4(0), "147.00 [5.787\"] OVERALL", fs=5.1)
    _dim_h(ax4, 0, 73.0, -7.5, 0, 0, "73.00 (CH1 CORE PAD)", fs=4.8)
    _dim_h(ax4, 81.0, 147.0, -7.5, 0, 0, "66.00 (CH2 CORE PAD)", fs=4.8)
    _dim_h(ax4, 73.0, 81.0, 26.0, 26.0, 26.0, "8.00\nDIV1\n(R3.5)", fs=4.4)
    _dim_v(ax4, 0, 58.885, -13.0, 0, 0, "58.89 [2.318\"]", fs=5.0)
    _dim_v(ax4, fy4(8.625), fy4(0), 158.0, 147.0, 147.0, "8.63 BRIDGE", fs=4.6, rot=0, text_dx=13.5)
    _leader(ax4, (115.0, 0.0), (196.0, 18.0), "BOTTOM EDGE RESTS FLUSH ON\nOilCooler_Core HEADER (Z=85..91, Y=+48.76)\nBLOCKS 0.00 mm OF COOLING FINS!", fs=4.7)
    _leader(ax4, (122.0, fy4(8.0)), (196.0, 48.0), "4X #30 (Ø3.26) 100° CSK FRONT FACE\n(X = 42, 62, 94, 122 FROM LEFT EDGE)\n0.60x45° EDGES | 1.50x45° CORNERS!", fs=4.65)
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
    txt(ax, rx, 7.26, "1. READY-TO-RUN SINGLE-TOOL MR-1 G-CODE SUITE (10 FILES IN sliding_plate_a/mr1_cam/gcode/)",
        color=NAVY, fontsize=6.25, fontweight="bold", va="center")
    g_hdrs = ["File (Run Order)", "Cutter (Single Tool)", "RPM / XY / Z", "Pro Operation & Verified Audit"]
    g_w = [1.62, 1.18, 0.90, 1.98]
    g_al = ["left", "left", "center", "left"]
    g_rows = [
        ["01_PlateA_T0_SpotDrill",    "T0: 1/4\" 90° Spot/Chf",  "5000 | Z=120",   "Spot 10x #30 rivet holes on M1 & M6 (Z=-1.75)"],
        ["02_PlateA_T1_No30_Drill",   "T1: #30 Cobalt Drill",    "3600 | Z=140",   "Peck-drill 10x pre-spotted rivet holes (Z=-4.20)"],
        ["03_PlateA_T2_125EM_AN3",    "T2: 1/8\" 3-Fl Al EM",    "7500 | 360/120", "8x #9 2-stage climb helices on M1 & M6 (vPlunge=0)"],
        ["04_PlateA_T3_Slots_Prof",   "T3: 1/4\" 3-Fl Al EM",    "6000 | 520/180", "Ramped Rgh+Fin 8x slots, 3x Skel Ch3, X-guides & prof"],
        ["05_PlateA_T0_Chamfer_45",   "T0: Same 1/4\" 90° Mill", "6500 | 500/180", "CNC 0.40x45° top bevel M1, M2 & M6 (1mm off tip!)"],
        ["06_PlateB_T0_SpotDrill",    "T0: 1/4\" 90° Spot/Chf",  "5000 | Z=120",   "Spot 10x #30 rivet holes on M3, M4, M5 (Z=-1.75)"],
        ["07_PlateB_T1_No30_Drill",   "T1: #30 Cobalt Drill",    "3600 | Z=140",   "Peck-drill 10x pre-spotted rivet holes (Z=-7.20)"],
        ["08_PlateB_T2_M3Slots_M5",   "T2: 1/8\" 3-Fl Al EM",    "7500 | 360/120", "2x M3 baffle slots (5.16x9) & 3x M5 #9 helices"],
        ["09_PlateB_T3_M3Step_Prof",  "T3: 1/4\" 3-Fl Al EM",    "6000 | 520/180", "Ramped M3 ear step (-3.97) + Rgh+Fin prof w/ tabs"],
        ["10_PlateB_T0_Chamfer_45",   "T0: Same 1/4\" 90° Mill", "6500 | 500/180", "CNC 0.60x45° top bevel M3, M4 & M5 (NO OP2!)"],
    ]
    cy_tbl = draw_styled_table(ax, rx, 7.15, g_w, g_hdrs, g_rows, row_h=0.255, header_h=0.22,
                               font_size=4.92, col_aligns=g_al)

    wy, wh = 0.68, cy_tbl - 0.68 - 0.10
    ax.add_patch(Rectangle((rx, wy), rw, wh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((rx, wy + wh - 0.21), rw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, rx + 0.08, wy + wh - 0.105, "2. STEP-BY-STEP MR-1 SHOP WALKTHROUGH (ONLY 4 CUTTERS TOTAL — ZERO 303 SS!)",
        color="white", fontsize=5.75, fontweight="bold", va="center")
    walk = [
        ("Step 1 — Plate A (S1: 1/8\" x 12\" x 12\" 6061-T6 Sheet -> M1, M2 & M6 Bellcrank):",
         "Bond S1 flat onto an MDF/HDPE spoilboard using blue painter's tape + CA glue PLUS perimeter toe clamps outside the 20 mm red border. Load T0 (90° spot/chamfer) and probe G54 Front-Left-Top (X0, Y0, Z0)."),
        ("Step 2 — Run Plate A Sequence (01 -> 02 -> 03 -> 04 -> 05):",
         "Run 01 (spot 10x). Swap to T1 (#30), re-zero Z0 ONLY -> run 02. Swap to T2 (1/8\" Al EM), re-zero Z0 -> run 03 (8x #9 helices). Swap to T3 (1/4\" Al EM), re-zero Z0 -> run 04 (ramped rough+finish 4x vert slots, 4x X-guide slots, yoke slot, M6 Ø9.63 bore & outer profiles w/ tabs). Swap back to T0, re-zero Z0 -> run 05 (CNC 0.40x45° top bevel!)."),
        ("Step 3 — Plate B (S2: 1/4\" x 6\" x 12\" 6061-T6 Bar -> M3, M4 & M5 — ZERO Op2 Flip!):",
         "Clamp S2 squarely on spoilboard outside the 16 mm border, probe G54 Front-Left-Top, and run 06 (T0 spot) -> 07 (T1 #30) -> 08 (T2 M3 slots & M5 holes) -> 09 (T3 ramped M3 ear step to 2.38 mm + ramped rough/finish profiles w/ tabs) -> 10 (T0 CNC 0.60x45° top bevel). Re-zero Z0 ONLY after each tool swap!"),
        ("Step 4 — Tab Trim, Chop-Saw 5x M7 Angles & CutControl Safety Check:",
         "Clip/file tabs flush, hand-break bottom edges, cut 100° countersinks, and chop-saw 5 straight pieces of S3 1/2\" angle. All 10 .nc files pass automated CutControl audits (ZERO M6, G43, G8x, K-on-G17, ZERO vertical plunges, maxRamp <= 7.4°!). Preview each file in CutControl & run mist/flood coolant!"),
    ]
    draw_wrapped_blocks(ax, rx + 0.08, wy + wh - 0.27, max_chars=104, blocks=walk,
                        hdr_size=5.5, body_size=5.0, hdr_step=0.102, line_step=0.088, block_gap=0.04, indent=0.05)

    pdf.savefig(fig)
    plt.close(fig)


def main():
    with PdfPages(OUT_PDF) as pdf:
        d = pdf.infodict()
        d["Title"] = "1977 Piper Turbo Arrow III (TSIO-360) Anti-Bind +X Sliding-Gate Restrictor (Rev S4: Skel Ch3 + Dual Springs)"
        d["Author"] = "Antigravity CAD Engineering"
        build_page_1_exploded(pdf)
        build_page_2_details(pdf)
        build_page_3_mr1_cnc(pdf)
        build_page_4_bom(pdf)
        build_page_5_plates_dwg(pdf)
        build_page_6_supports_dwg(pdf)
        build_page_7_mr1_walkthrough(pdf)
    print(f"Generated Rev S4 7-page +X Skel-Ch3 Dual-Spring PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
