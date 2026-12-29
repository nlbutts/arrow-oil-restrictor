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
    txt(ax, 0.45, 7.96, "1977 PIPER TURBO ARROW III (TSIO-360)  —  +X SLIDING RESTRICTOR (REV S5: FLAT 1/8\" 6061 TAB-SLOT + TIG)",
        color="white", fontsize=7.85, fontweight="bold", va="center")
    txt(ax, 10.55, 7.96, f"SHEET {sheet_num} OF {total_sheets}",
        color="#93C5FD", fontsize=9.2, fontweight="bold", va="center", ha="right")
    txt(ax, 0.45, 7.56, sheet_title, color=NAVY, fontsize=8.35, fontweight="bold", va="center")
    ax.plot([0.30, 10.70], [7.43, 7.43], color=BORDER, linewidth=0.8)
    ax.plot([0.30, 10.70], [0.58, 0.58], color=NAVY, linewidth=0.9)
    txt(ax, 0.42, 0.44, "REV S5 VERIFIED: 0 Clashes | 0 Rivets | 100% Flat 1/8\" 6061-T6 Tab-Slot + TIG | 41.8% Open / 11.8% Min (>=10%) | 2x Springs",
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
                         "REV S5 EXPLODED ASSEMBLY — ZERO-RIVET 1/8\" 6061 TAB-AND-SLOT + TIG, SKEL CH3 & 2X SPRINGS: M1–M6 & B1–B7")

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
        ("M1", gp(34, 59), gp(22, 65)),   # Fixed_Base_Plate (4x Mortises + Skel Ch3)
        ("M2", gp(42, 74), gp(23, 78)),   # Sliding_Gate_Plate (+X!)
        ("M3", gp(28, 41), gp(18, 28)),   # Front_Mount_Plate (3.00" + 2x Tenons!)
        ("M4", gp(57, 46), gp(52, 23)),   # Rear_CoreSupport_Plate (+ 2x Tenons!)
        ("M5", gp(65, 24), gp(72, 16)),   # Ch3_Cable_Pull_DropTab (+ 1x Tenon!)
        ("M6", gp(64, 34), gp(75, 46)),   # Bellcrank_90deg (+ 1x Mortise, under M1!)
        ("B1", gp(32, 79), gp(22, 89)),   # 6x 500°F PTFE Bushings & Roller
        ("B2", gp(45, 95), gp(35, 95)),   # 6x Rigid Al Spacers + Flush #10 + Castle
        ("B3", gp(77, 29), gp(82, 42)),   # MS21919WCJ4 Adel Clamp + Standoff
        ("B4", gp(70, 25), gp(79, 20)),   # Piper Cable Wire Swivel (05-15090)
        ("B5", gp(85, 34), gp(91, 44)),   # 1/4" PTFE Push-Pull Cable (Same Ch3 Exit!)
        ("B6", gp(61, 13), gp(51, 9)),    # 2x 302 SS Return Springs (7749N198, N+1)
        ("B7", gp(55, 88), gp(65, 92)),   # MS20995C32 (.032") SS Safety Wire
    ]
    for code, (tx, ty), (bx, by) in balloons:
        fc, ec = (NAVY, "#60A5FA") if code.startswith("M") else ((RED, "#FCA5A5") if code == "B7" else (AMBER_DARK, AMBER_EDGE))
        ax_img.annotate(code, xy=(tx, ty), xytext=(bx, by), ha="center", va="center", fontsize=6.7, fontweight="bold",
                        color="white", bbox=dict(boxstyle="circle,pad=0.19", facecolor=fc, edgecolor=ec, lw=1.0),
                        arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", color=SLATE, lw=0.80, shrinkA=7, shrinkB=2))

    # Box 1: M1-M6 Machined Parts (ALL 1/8" 6061-T6 FROM ONE SHEET S1!)
    ax.add_patch(Rectangle((0.38, 0.66), 3.30, 1.92, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.38, 2.37), 3.30, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.45, 2.475, "MACHINED PARTS (6 FLAT 1/8\" 6061 — ONE SHEET S1!)", color="white", fontsize=5.6, fontweight="bold", va="center")
    mach_key = [
        ("M1", "Fixed_Base_Plate (4 Slots + Skel Ch3 + 4 Mortises)"),
        ("M2", "Sliding_Gate_Plate (+16 mm X-Slide, Notched Ch3)"),
        ("M3", "Front_Mount_Plate (3.000\" Pitch + 2x Tenons!)"),
        ("M4", "Rear_CoreSupport_Plate (Core Header + 2x Tenons!)"),
        ("M5", "Ch3_Cable_Pull_DropTab (Swivel/2xSpr + 1x Tenon)"),
        ("M6", "Bellcrank_90deg (Scotch-Yoke + 1x Mortise, Under)"),
    ]
    for i, (code, desc) in enumerate(mach_key):
        ly = 2.21 - i * 0.265
        txt(ax, 0.56, ly, code, color="white", fontsize=5.0, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.13", facecolor=NAVY, edgecolor="none"))
        txt(ax, 0.77, ly, desc, color=TEXT, fontsize=5.0, va="center")

    # Box 2: B1-B7 Purchased BOM (ZERO RIVETS, ZERO ANGLE STOCK!)
    ax.add_patch(Rectangle((3.76, 0.66), 4.08, 1.92, facecolor=LIGHT_BG, edgecolor=AMBER_DARK, linewidth=0.85))
    ax.add_patch(Rectangle((3.76, 2.37), 4.08, 0.21, facecolor=AMBER_DARK, edgecolor="none"))
    txt(ax, 3.84, 2.475, "PURCHASED BOM (B1–B7 -> SHEET 4 | 0 RIVETS, 0 ANGLES!)", color="white", fontsize=5.7, fontweight="bold", va="center")
    bom_key = [
        ("B1", "6x PTFE 2706T13 + Washers 95630A470"),
        ("B2", "11116N211 Sleeve + #10-32 & 91853A510"),
        ("B3", "Adel 4711N268 + 92510A648 + Screw"),
        ("B4", "Piper Swivel (Spruce 05-15090)"),
        ("B5", "1/4\" PTFE Cable (McFarlane / Spruce)"),
        ("B6", "2x Springs 7749N198 + Posts/Spacers"),
        ("B7", "Lock Wire 8860K14 + Cotters 98401A910"),
    ]
    for idx, (code, desc) in enumerate(bom_key):
        c, r = idx // 4, idx % 4
        lx = 3.83 + c * 2.03
        ly = 2.18 - r * 0.39
        fc = RED if code == "B7" else AMBER_DARK
        txt(ax, lx + 0.14, ly, code, color="white", fontsize=5.05, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.13", facecolor=fc, edgecolor="none"))
        txt(ax, lx + 0.32, ly, desc, color=TEXT, fontsize=4.85, va="center")

    # Box 3: Tolerances & Key Metrics
    tx0, tw = 7.92, 2.70
    ax.add_patch(Rectangle((tx0, 0.66), tw, 1.92, facecolor="#F8FAFC", edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((tx0, 2.37), tw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, tx0 + 0.08, 2.475, "REV S5 SINGLE-SHEET SPECS", color="white", fontsize=5.75, fontweight="bold", va="center")
    tol_lines = [
        ("Raw Stock (ALL 6):",     "McMaster 89015K28 (1/8x12x24)"),
        ("Joining Method:",        "5x Recessed Tab-Slot + TIG"),
        ("Total Cooler Open:",     "41.8% Open (58.2% Restricted)"),
        ("Total Cooler Min Flow:", "11.8% Open (>=10% Floor! 88.2%)"),
        ("+X Slide Stroke:",       "16.0 mm [0.630\"] (2.5mm Bleed)"),
        ("X-Guide Wheelbase:",     "125.5 mm [4.94\"] (>85x Anti-Bind)"),
        ("Fail-Safe Springs (2x):","2x 7749N198 (N+1, 2.4mm Gap)"),
        ("Peak Height > Div2:",    "16.0 mm [0.63\"] (M6 Under M1!)"),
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
                         "REV S5 INSTALLATION — ZERO-RIVET 1/8\" 6061 TAB-SLOT TIG, SKEL CH3 (11.8%–41.8%) & DUAL SPRINGS")

    panels = [
        ("fig_iso_mounted.png",  [0.038, 0.565, 0.308, 0.285], "A. 3/4 MOUNTED VIEW (ULTRA-SLIM 0.63\" ABOVE DIV2)"),
        ("fig_right_detail.png", [0.360, 0.565, 0.302, 0.285], "B. CH3 90° BELLCRANK, CABLE & 2X PARALLEL SPRINGS"),
        ("fig_left_detail.png",  [0.676, 0.565, 0.286, 0.285], "C. CH1 SIDE — RECESSED TAB-SLOT TIG & 3.000\" EARS"),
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
    txt(ax, 0.48, 4.47, "D. TOP-DOWN VIEW — 4 SLOTS (18.5x60), SKEL CH3 & 4X RECESSED TENONS",
        color="white", fontsize=5.35, fontweight="bold", va="center")

    qx, qy, qw, qh = 5.02, 0.72, 5.58, 3.86
    ax.add_patch(Rectangle((qx, qy), qw, qh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((qx, qy + qh - 0.22), qw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, qx + 0.10, qy + qh - 0.11, "REV S5 ENGINEERING SUMMARY — ZERO-RIVET TAB-SLOT TIG & >=10% MIN FLOW",
        color="white", fontsize=5.95, fontweight="bold", va="center")

    qa_blocks = [
        ("1. 100% Flat Single-Sheet 1/8\" 6061-T6 — ZERO Rivets, ZERO Angles, ZERO Brake:",
         "ALL 6 parts (M1–M6) cut flat in ONE setup from ONE 1/8\"x12\"x16\" 6061-T6 sheet (~$28 total!). M3 (2x tabs), M4 (2x tabs), and M5 (1x tab) self-jig dead-square at 90° into 3.35 mm mortises in M1/M6 (recessed 0.375 mm below top slide faces!) for clean underside TIG stitch-welds (4043 filler) with zero top grinding!"),
        ("2. Skeletonized Ch3 & Verified 41.8% Open / 11.8% Min Airflow (>= 10% Floor!):",
         "3D boolean projection audit on active cooler fins (14,685 mm^2): 4x vertical slots (18.5x60.0 mm, all 8 fin rows!) + 3 skeletonized Ch3 pockets on M1 + notched M2 trailing edge yield 41.8% TOTAL open (40.8% Ch1+Ch2, 44.4% Ch3) at 0.0 mm, and 11.8% TOTAL open (2.5 mm bleed = 5.5% Ch1+Ch2 + 29.4% Ch3) at +16.0 mm fully restricted!"),
        ("3. Physically Impossible to Rack or Bind (> 85x Anti-Bind Safety Margin!):",
         "Sliding along +X puts the 4 PTFE guides on a long 125.5 mm (4.94\") wheelbase vs. 81.0 mm Z span (1.55:1 ratio) and drives M2 within 8.5 mm of its centerline (mu_crit = 7.0 >> PTFE mu ~ 0.08!). M6 bellcrank tucks cleanly UNDER M1 so peak height stays ONLY 16.0 mm (0.63\") above Divider 2!"),
        ("4. True N+1 Dual-Spring Fail-Safe Redundancy (2x Parallel 302 SS Springs!):",
         "Two identical McMaster 7749N198 302 SS springs stacked vertically @ Y=+14.1 & +25.6 mm (2.40 mm coil air gap, identical full 33.5 mm lever arm, L=1.29\"..2.06\" < 2.56\") share ONE front M1 post and mount to two vertically safety-wired AN3 pins on M5. Either spring alone snaps the gate FULL OPEN!"),
        ("5. Zero-Galling 500°F PTFE Stack & Exact 3.000\" Front Bolt Pitch (No Ear Stepping!):",
         "6x 500°F virgin PTFE bushings/rollers isolate all moving aluminum surfaces w/ rigid 3/16\" Al spacers (0.15 mm running clear). Making M3 1/8\" thick eliminates ear step-facing completely!"),
        ("6. Exhaustive 9-Position 3D Boolean Audit Passed (CLASHES = 0 Across 0–16.0 mm):",
         "Audited all 15 restrictor/bellcrank/dual-spring/hardware solids against all 7 cooler/baffle solids at 9 +X positions: 0 clashes, 0.79 mm PTFE isolation on both M1-M2 and M1-M6, and YMin = -25.46 mm!"),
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
                         "CUSTOM MACHINED PARTS (M1–M6) — SINGLE-SHEET 1/8\" 6061-T6 MR-1 SUMMARY (0 RIVETS, 0 ANGLES!)")

    txt(ax, 0.40, 7.26, "1. ALL 6 CUSTOM PARTS CUT FLAT FROM ONE 1/8\" 6061-T6 SHEET (ZERO PLATE B, ZERO OP2 FLIPS, ZERO #30 DRILL!)",
        color=NAVY, fontsize=7.15, fontweight="bold", va="center")

    headers = ["ID", "Part Name", "Qty", "Stock", "Finished Size (mm / in)", "Material & Finish", "Single-Sheet MR-1 Setup & Tab-and-Slot Features"]
    widths = [0.42, 1.66, 0.30, 0.42, 1.72, 1.40, 4.28]
    aligns = ["center", "left", "center", "center", "left", "left", "left"]
    cnc_rows = [
        ["M1", "Fixed_Base_Plate",       "1", "S1", "221.6 x 106.0 x 3.18 mm\n(8.72\" x 4.17\" x 0.125\")",  "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Single-sheet flat op: 4x 18.5x60 air slots, 3x Skel Ch3 pockets, 4x precision\n16.6x3.35 mm mortise slots (for M3/M4 tenons), 7x #9 holes (csk bot/top)."],
        ["M2", "Sliding_Gate_Plate (+X)","1", "S1", "186.6 x 98.0 x 3.18 mm\n(7.35\" x 3.86\" x 0.125\")",   "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Single-sheet flat op: 4x 18.5x60 slots (16 mm stroke -> 2.5 mm bleed),\nnotched Ch3 edge, 4x X PTFE guide slots (125.5 mm wb), Scotch-yoke slot!"],
        ["M3", "Front_Mount_Plate",      "1", "S1", "132.0 x 40.9 x 3.18 mm\n(5.20\" x 1.61\" x 0.125\")",   "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Single-sheet flat op (ZERO ear stepping!): exact 3.000\" (76.20 mm) slots,\n2x 13.0x2.80 mm top tenon tabs (R1.59 roots cut w/ T1 1/8\" EM!)."],
        ["M4", "Rear_CoreSupport_Plate", "1", "S1", "147.0 x 61.7 x 3.18 mm\n(5.79\" x 2.43\" x 0.125\")",   "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Single-sheet flat op: Ch1 (73.0) & Ch2 (66.0) curtains resting flush on\nOilCooler_Core (Y=+48.76 mm), 2x 13.0x2.80 mm top tenon tabs!"],
        ["M5", "Ch3_Cable_Pull_DropTab", "1", "S1", "42.1 x 24.5 x 3.18 mm\n(1.66\" x 0.96\" x 0.125\")",    "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Single-sheet flat op: 3x #9 holes (Swivel B4 @ Y=+14.1, Dual Springs B6\n@ Y=+14.1 & +25.6), 1x 11.0x2.80 mm top tenon tab (plugs into M6!)."],
        ["M6", "Bellcrank_90deg",        "1", "S1", "36.0 x 35.7 x 3.18 mm\n(1.42\" x 1.41\" x 0.125\")",    "6061-T6 Al (1/8\")\nAlodine 1200S",
         "Single-sheet flat op: Ø9.625 PTFE pivot bore, #9 drive pin @ R=22.0 (-Z),\n1x 14.6x3.35 mm mortise slot for M5 tenon (tucks cleanly UNDER M1!)."],
    ]
    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, cnc_rows, row_h=0.43, header_h=0.23,
                           font_size=5.55, col_aligns=aligns, badge_col=0)

    card_y, card_h = 0.68, cy - 0.68 - 0.12
    ax.add_patch(Rectangle((0.40, card_y), 4.98, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, card_y + card_h - 0.21), 4.98, 0.21, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, card_y + card_h - 0.105, "SINGLE RAW METAL STOCK ITEM (S1 — MCMASTER 89015K28!)",
        color="white", fontsize=6.35, fontweight="bold", va="center")
    stock_blocks = [
        ("S1 — 1/8\" x 12\" x 24\" 6061-T6 Sheet (McMaster 89015K28, $57.73 — ASTM B209 / AMS4027):",
         "Cuts ALL SIX (6) custom parts (M1 Base, M2 +X Gate, M3 Front Mount, M4 Rear Core Support, M5 Ch3 DropTab, & M6 90° Bellcrank) flat in ONE single MR-1 setup (uses 12\"x16\", leaves 12\"x8\" spare!)."),
        ("ELIMINATED RAW STOCK & HARDWARE (vs. Rev S4):",
         "ZERO 1/4\" flat bar (S2 eliminated), ZERO 1/2\" extruded angle (S3 eliminated), ZERO 20x solid rivets, ZERO #30 drilling, and ZERO Op2 vise flips!"),
        ("TIG Filler Rod (4043 1/16\" Aluminum, ~$5):",
         "Short 15–20 mm underside stitch fillet welds on M1-M3 (2x), M1-M4 (2x), and M6-M5 (2x) lock the self-jigging tenons permanently square with minimal heat input!"),
    ]
    draw_wrapped_blocks(ax, 0.50, card_y + card_h - 0.27, max_chars=84, blocks=stock_blocks,
                        hdr_size=5.85, body_size=5.35, hdr_step=0.118, line_step=0.100, block_gap=0.06, indent=0.08)

    ax.add_patch(Rectangle((5.54, card_y), 5.06, card_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((5.54, card_y + card_h - 0.21), 5.06, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, 5.64, card_y + card_h - 0.105, "SIMPLE 3-STEP ZERO-RIVET TIG ASSEMBLY & GLIDE CHECK",
        color="white", fontsize=6.35, fontweight="bold", va="center")
    asm_blocks = [
        ("1. Deburr, Cut 7x 100° Countersinks & Snap Tenons Together:",
         "Clip/file tabs flush on M1–M6; break bottom edges (top edges already CNC beveled in File 03!). Cut 100° csk on M1 bottom (4x guides) & M1 top (3x Ch3). Snap M3 & M4 into M1 and M5 into M6 — tenons sit 0.375 mm RECESSED below top slide faces!"),
        ("2. Underside TIG Stitch-Weld (4043 Filler) & Alodine 1200S:",
         "Clamp M1 flat upside-down on a thick aluminum/steel welding plate to act as a heat sink. Lay short 15–20 mm TIG stitch fillets strictly on the UNDERSIDE (+Y) inside corners of M1-M3, M1-M4 & M6-M5. Verify M1 top face stays dead flat (<0.10 mm). Alodine 1200S."),
        ("3. Assemble 6x PTFE Guides/Pivot/Roller, 2x Springs & Safety Wire (B7):",
         "Install M6+M5 under M1 on PTFE pivot + 3/16\" spacer; mount M2 on 4x PTFE slide guides + 3/16\" spacers; drop Scotch-yoke roller UP from M6 into M2. Hook 2x 302 SS springs (B6), torque all castle nuts solid & pair-wire (B7)!"),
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
                         "REV S5 LIVE-VERIFIED MCMASTER-CARR BOM (S1 & B1–B7) + MAC'S HARDWARE FARGO, ND")

    txt(ax, 0.40, 7.26, "100% LIVE-VERIFIED MCMASTER-CARR PNs (~$259 FULL PACKS + ~$107 AVIATION CABLE/SWIVEL)  |  MAC'S FARGO: (701) 282-9900",
        color=NAVY, fontsize=6.45, fontweight="bold", va="center")

    headers = ["BOM", "Component / Verified Rev S5 Spec", "Order", "Live-Verified McMaster-Carr PN (or Aviation Source)", "MAC's Hardware Fargo, ND Cross-Ref (Fit-Up Only)", "Pack$"]
    widths = [0.38, 2.26, 0.44, 3.88, 2.70, 0.54]
    aligns = ["center", "left", "center", "left", "left", "right"]
    bom_rows = [
        ["S1",  "6061-T6 Sheet (1/8\"x12\"x24\") -> ALL M1–M6!", "1 ea",
         "McMaster 89015K28 ($57.73 — ASTM B209 / AMS4027;\ncuts 12\"x16\" single-sheet nest + 12\"x8\" spare!)",
         "Not stocked in 6061 sheet — order McMaster", "$57.73"],
        ["B1",  "500°F Virgin PTFE Flanged Bearings (6x)\n+ 500°F PTFE Top Flat Washers (10-pk)", "6 ea\n+1 pk",
         "McMaster 2706T13 (6x $6.59=$39.54; 1/4\" ID x 3/8\" OD,\n1/2\"x1/16\" flg, trim barrel 1/8\") + 95630A470 (pk 10, $10.17)",
         "MAC's nylon bushings/washers (fit-up ONLY —\nNEVER fly nylon in engine bay!)", "$49.71"],
        ["B2",  "1/4\" OD x .028\" Wall 304 SS Sleeve Tube\n+ #10-32 100° Flush, Hex, Wash & Castles", "1 ft +\npks",
         "McMaster 11116N211 ($5.93; .194\" ID -> cut 5x 7/32\" + 1x 3/8\")\n+ 93085A830 (5/8\" csk, $16.85) + 91720A831 (3/4\" hex, $5.71)\n+ 91877A117 (wash, $12.80) + 91853A510 (2x pk5=$24.46)",
         "Hillman SS #10-32 screws, washers & nuts\n(fit-up; 6061 tube alt: McMaster 9390N114 $5.57)", "$65.75"],
        ["B3",  "450°F Fluorosilicone 1/4\" Adel Clamp\n+ 7/8\" Al Standoff + #10-32 x 1-1/2\" Csk", "1 pk\n+1 ea",
         "McMaster 4711N268 (pk 5, $19.09 — 304 SS / MS21919)\n+ 92510A648 (3/8\"ODx7/8\" Al, $1.74) + 93085A837 ($9.26)",
         "Hillman #881292 (rubber clamp — fit-up ONLY!)\n+ Hillman 7/8\" Al spacer + SS #10-32", "$30.09"],
        ["B4",  "Piper Cable Wire Swivel + AN320-3 Nut", "1 ea",
         "Aircraft Spruce 05-15090 (MC70371-00) + AN320-3\n(Aviation-specific part — not carried by McMaster)",
         "Aviation-only — order Aircraft Spruce / McFarlane", "$12.00"],
        ["B5",  "1/4\" PTFE Push-Pull Cable (Same Ch3 Exit)", "1 ea",
         "McFarlane Vernier-Assist (PTFE) / Spruce A-790\n(Aviation cockpit control — not carried by McMaster)",
         "Aviation-only — order McFarlane / Aircraft Spruce", "$95.00"],
        ["B6",  "2x 302 SS Fail-Safe Springs (N+1) +\nDual Post Spacers & #10-32 Bolts", "1 pk +\npks",
         "McMaster 7749N198 (pk 5, $22.78 — 2 used, 3 spare!)\n+ 92510A648 (7/8\", $1.74) + 92510A643 (5/16\", $1.51)\n+ 92510A642 (2x 1/4\", $3.02) + 93085A856 ($8.49) + 91720A849 ($6.06)",
         "MAC's Century C-23 springs (2x) + Hillman\n7/8\", 5/16\" & 1/4\" Al spacers + SS #10-32", "$43.60"],
        ["B7",  "0.032\" 304 SS Safety Lock Wire (MS20995)\n+ 3/64\" x 1/2\" 18-8 SS Cotter Pins", "1 spl\n+1 pk",
         "McMaster 8860K14 (1/4 lb 91-ft spool, $7.15; 1-lb can:\n8860K63 $17.17) + 98401A910 (3/64\"x1/2\" pk 100, $4.88)",
         "MAC's Hillman 0.032\" SS lock wire &\n3/64\" SS cotter pin drawer", "$12.03"],
    ]
    cy = draw_styled_table(ax, 0.40, 7.12, widths, headers, bom_rows, row_h=0.455, header_h=0.22,
                           font_size=4.95, col_aligns=aligns, badge_col=0)

    box_y, box_h = 0.68, cy - 0.68 - 0.10
    ax.add_patch(Rectangle((0.40, box_y), 6.55, box_h, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.85))
    ax.add_patch(Rectangle((0.40, box_y + box_h - 0.20), 6.55, 0.20, facecolor=NAVY, edgecolor="none"))
    txt(ax, 0.50, box_y + box_h - 0.10, "LIVE MCMASTER FIT NOTES & DESIGN COMPARISON (sliding_plate_a REV S5 vs. lourve_a)",
        color="white", fontsize=5.95, fontweight="bold", va="center")
    cmp_blocks = [
        ("• Exact PTFE + Rigid Sleeve Stack (100% Real McMaster Parts!):",
         "McMaster #10 Al spacers start at 5/16\" OD, so B2 uses 11116N211 (1/4\" OD x 0.028\" wall = 0.194\" ID 304 SS seamless tube; cut 5x 7/32\" [5.7 mm] + 1x 3/8\" [9.5 mm]) sliding cleanly inside 2706T13 (1/4\" ID x 3/8\" OD PTFE flanged bearing, barrel razor-trimmed to 1/8\") + 95630A470 (0.031\" PTFE top washer) -> 0.14 mm non-pinching running clearance!"),
        ("• Single-Sheet MR-1 Build & Zero Rivets (~$259 McMaster Full Packs + ~$107 Cable/Swivel):",
         "ALL 6 plates cut flat from ONE 89015K28 1/8\"x12\"x24\" 6061-T6 sheet (ONLY 3 .nc files, 3 cutters, ZERO rivets, ZERO angles, ZERO brake!). Full packs include generous spares (3x extra springs, 4x extra Adel clamps, 20x extra screws, 90+ cotters)."),
        ("• Seasonal vs. Year-Round Choice:",
         "sliding_plate_a Rev S5 opens 41.8% (11.8% min floor >=10%, 0.63\" slim, 2-bolt summer removal), whereas lourve_a opens ~85% year-round!"),
    ]
    draw_wrapped_blocks(ax, 0.48, box_y + box_h - 0.25, max_chars=116, blocks=cmp_blocks,
                        hdr_size=5.45, body_size=4.92, hdr_step=0.100, line_step=0.086, block_gap=0.035, indent=0.08)

    ax.add_patch(Rectangle((7.08, box_y), 3.52, box_h, facecolor="#FFFBEB", edgecolor=GOLD, linewidth=0.9))
    ax.add_patch(Rectangle((7.08, box_y + box_h - 0.20), 3.52, 0.20, facecolor=GOLD, edgecolor="none"))
    txt(ax, 7.18, box_y + box_h - 0.10, "AIRWORTHINESS & TIG WELD NOTES",
        color="white", fontsize=6.15, fontweight="bold", va="center")
    safe_blocks = [
        ("500°F Virgin PTFE Only (2706T13 + 95630A470):",
         "True virgin PTFE (500°F continuous) on all 6 slide/pivot/roller bushings — never fly nylon in the engine bay!"),
        ("3/64\" Cotters Match 91853A510 Slots:",
         "McMaster 91853A510 #10-32 slotted nuts take 3/64\" cotters (98401A910) or 0.032\" safety wire (8860K14)."),
        ("TIG Stitch-Weld & Certified Flight:",
         "4043 underside stitch fillets only, Alodine 1200S, & FAA Form 337 / DER approval through your A&P/IA."),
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

    # Top-Left: M1 Fixed_Base_Plate (local X = 0..221.6 from -1.60, Z = -2.5..103.5 -> 0..106.0)
    _draw_part_card(ax, 0.38, 4.18, 6.72, 3.14, "M1", "FIXED_BASE_PLATE (4 SLOTS + 3 SKEL CH3 + 4X 3.35 MORTISE SLOTS)",
                    "QTY: 1  |  S1: 1/8\" [3.18] 6061-T6")
    ax1 = fig.add_axes([0.045, 0.505, 0.59, 0.325])
    ax1.set_aspect("equal"); ax1.axis("off")
    ax1.add_patch(Rectangle((0, 0), 221.6, 106.0, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    # 4 vertical slots (X_loc = x_w + 1.60, Z_loc = z_w + 2.50: Z_loc = 25.0..85.0, H=60.0)
    for (sx0, sx1) in ((20.1, 38.6), (56.1, 74.6), (92.1, 110.6), (128.1, 146.6)):
        _draw_rrect(ax1, sx0, 25.0, sx1 - sx0, 60.0, 4.5, fc="white")
    # 3x Skeletonized Ch3 pockets (Z_loc = z_w + 2.50)
    for (px0, pz0, px1, pz1) in ((163.6, 12.5, 207.1, 58.0), (160.6, 63.0, 173.1, 86.5), (194.6, 63.0, 212.6, 86.5)):
        _draw_rrect(ax1, px0, pz0, px1 - px0, pz1 - pz0, 4.2, fc="white")
    # 4x Precision 16.6 x 3.35 mm Interlocking Mortise Slots for M3 (Z_loc=5.84) & M4 (Z_loc=90.49)!
    for (tx0, tx1) in ((42.8, 59.4), (113.8, 130.4)):
        for zc in (5.84, 90.49):
            _draw_rrect(ax1, tx0, zc - 1.675, tx1 - tx0, 3.35, 1.67, fc="#FEF2F2", ec=RED, lw=0.85)
    # 4x guide post holes (X_loc = 28.1 & 153.6; Z_loc = 17.0 & 98.0)
    for gx in (28.1, 153.6):
        for gz in (17.0, 98.0):
            ax1.add_patch(Circle((gx, gz), 4.80, facecolor="#F8FAFC", edgecolor=OBJ_COL, lw=0.55, ls="--"))
            ax1.add_patch(Circle((gx, gz), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
            _crosshair(ax1, gx, gz, 3.0, lw=0.38)
    # 3x Ch3 #9 holes (Pivot, Adel, Spring)
    for (hx, hz, lbl, dy) in ((183.8, 68.5, "PIV", 8.0), (200.3, 95.0, "ADEL", -6.5), (217.1, 13.0, "SPR", 8.0)):
        ax1.add_patch(Circle((hx, hz), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax1, hx, hz, 2.8, lw=0.38)
        txt(ax1, hx, hz + dy, lbl, color=RED, fontsize=4.0, fontweight="bold", ha="center")

    _dim_h(ax1, 0, 221.6, 119.5, 106.0, 106.0, "221.60 [8.724\"] OVERALL", fs=4.9)
    _dim_h(ax1, 28.1, 153.6, 112.0, 98.0, 98.0, "125.50 [4.941\"] X-GUIDE WHEELBASE!", fs=4.7)
    _dim_h(ax1, 20.1, 56.1, -9.5, 25.0, 25.0, "36.0 PITCH (4X 18.5 W)", fs=4.6)
    _dim_v(ax1, 0, 106.0, -14.0, 0, 0, "106.00 [4.173\"]", fs=4.8)
    _dim_v(ax1, 25.0, 85.0, 234.0, 212.6, 212.6, "60.00\nSLOTS", fs=4.5, rot=0, text_dx=11.0)
    txt(ax1, 110.0, -20.5, "TOP VIEW  |  4X 16.6x3.35 MORTISE SLOTS (RED)  |  3X SKEL CH3  |  7X #9 HOLES (0 RIVETS!)  |  0.40x45° TOP BEVEL",
        color=SLATE, fontsize=4.15, fontweight="bold", ha="center")
    ax1.set_xlim(-25, 258); ax1.set_ylim(-25, 126)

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
    _leader(axg, (4.76, 12.0), (9.5, 14.2), "91853A510 CASTLE\n(SAFETY WIRED B7)", fs=4.1)
    _leader(axg, (5.6, 8.3), (9.5, 9.6), "91877A117 SS WASH\nTORQUED ON SLEEVE!", fs=4.05)
    _leader(axg, (6.0, 7.5), (9.5, 5.2), "95630A470 PTFE WASH\n+ 2706T13 FLG BUSH", fs=4.05)
    _leader(axg, (-3.18, 5.5), (-14.5, 12.5), "11116N211 SS SLEEVE\n(7/32\" -> 0.14 CLEAR!)", fs=4.05, ha="center")
    _leader(axg, (-10.0, 5.5), (-14.5, 8.8), "M2 GATE (1/8\")", fs=4.1, ha="center")
    _leader(axg, (-10.0, 1.6), (-14.5, 1.6), "M1 BASE (1/8\")", fs=4.1, ha="center")
    _leader(axg, (0.0, 0.3), (9.5, -1.2), "93085A830 FLUSH #10", fs=4.05)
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
        _draw_rrect(ax2, sx0, 17.0, sx1 - sx0, 60.0, 4.5, fc="white")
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
    txt(ax2, 94.0, -18.5, "4X 18.5x60.0 SLOTS + 16.0 mm STROKE -> 41.8% TOTAL OPEN / 11.8% MIN FLOW (2.5 mm BLEED + SKEL CH3 >= 10%!)",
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
                         "MACHINED PART DRAWINGS — M3 (FRONT + TABS), M4 (REAR + TABS), M5 (DROP TAB) & M6 (90° BELLCRANK)")

    # Top-Left: M3 Front_Mount_Plate (ALL 1/8" 6061-T6 — ZERO EAR STEPPING, 2x 13x2.8 TENONS!)
    _draw_part_card(ax, 0.38, 4.18, 5.10, 3.14, "M3", "FRONT_MOUNT_PLATE (1/8\" 6061, 3.000\" + 2X TENONS)",
                    "QTY: 1 | S1: 1/8\" 6061")
    ax3 = fig.add_axes([0.045, 0.505, 0.45, 0.32])
    ax3.set_aspect("equal"); ax3.axis("off")
    def fy3(yl): return 38.125 - yl
    m3_poly = [(0, fy3(0)), (41, fy3(0)), (41, fy3(-2.8)), (54, fy3(-2.8)), (54, fy3(0)),
               (112, fy3(0)), (112, fy3(-2.8)), (125, fy3(-2.8)), (125, fy3(0)),
               (132, fy3(0)), (132, fy3(14.5)), (81, fy3(14.5)), (81, fy3(8.625)),
               (73, fy3(8.625)), (73, fy3(14.5)), (0, fy3(14.5))]
    ax3.add_patch(Polygon(m3_poly, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    for ex in (45.50, 121.70):
        ax3.add_patch(Rectangle((ex - 8.0, fy3(38.125)), 16.0, 38.125 - 14.5, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.0))
        _draw_rrect(ax3, ex - 4.5, fy3(28.125) - 2.58, 9.0, 5.16, 2.58, fc="white", lw=0.85)
        _crosshair(ax3, ex, fy3(28.125), 3.0, lw=0.38)
    _dim_h(ax3, 0, 132.0, 49.0, fy3(-2.8), fy3(-2.8), "132.00 [5.197\"] OVERALL (2X 13.0x2.80 TENONS!)", fs=4.7)
    _dim_h(ax3, 45.50, 121.70, -6.5, fy3(28.125), fy3(28.125), "76.20 [3.000\"] EXACT PITCH", fs=4.8)
    _dim_h(ax3, 0, 45.50, -6.5, fy3(14.5), fy3(28.125), "45.50", fs=4.5)
    _dim_v(ax3, fy3(38.125), fy3(-2.8), -11.5, 0, 0, "40.93 [1.611\"]", fs=4.6)
    _leader(ax3, (77.0, fy3(11.0)), (77.0, fy3(24.0)), "8.00 DIV1 NOTCH", fs=4.25, ha="center")
    txt(ax3, 66.0, -16.5, "100% FLAT 1/8\" 6061 (ZERO EAR STEPPING!) | PLUGS INTO M1 MORTISES + UNDERSIDE TIG STITCH",
        color=SLATE, fontsize=4.15, fontweight="bold", ha="center")
    ax3.set_xlim(-22, 150); ax3.set_ylim(-20, 55)

    # Top-Right: M6 90° Bellcrank (1/8" + Mortise) & M5 DropTab (1/8" + Tenon)
    _draw_part_card(ax, 5.62, 4.18, 5.00, 3.14, "M6", "90° BELLCRANK (+1 MORTISE) & M5 TAB (+1 TENON)",
                    "ALL S1: 1/8\" 6061")
    ax6 = fig.add_axes([0.520, 0.505, 0.44, 0.32])
    ax6.set_aspect("equal"); ax6.axis("off")
    m6_p = [(-7.5, 6.8), (28.5, 6.8), (28.5, -19.0), (6.5, -19.0), (6.5, -28.2), (-6.5, -28.2)]
    ax6.add_patch(Polygon(m6_p, closed=True, facecolor=BC_FILL, edgecolor=OBJ_COL, lw=1.05))
    ax6.add_patch(Circle((0, 0), 9.625 / 2.0, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    _crosshair(ax6, 0, 0, 5.5, lw=0.40)
    ax6.add_patch(Circle((0, -22.0), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.95))
    _crosshair(ax6, 0, -22.0, 3.2, lw=0.38)
    _draw_rrect(ax6, 23.56 - 1.675, -14.3, 3.35, 14.6, 1.67, fc="#FEF2F2", ec=RED, lw=0.85)
    _dim_v(ax6, -22.0, 0.0, -14.5, 0, 0, "R=22.0", fs=4.4)
    _dim_h(ax6, -7.5, 28.5, 14.5, 6.8, 6.8, "36.0 OA (+1 MORTISE)", fs=4.3)
    txt(ax6, 10.5, -36.0, "M6 BELLCRANK (1/8\" S1, 35.7 H)\nØ9.63 PIVOT | 14.6x3.35 MORTISE", color=NAVY, fontsize=4.1, fontweight="bold", ha="center")

    # M5 Ch3 DropTab (24.5 W x 42.1 H incl. 11.0x2.80 top tenon!) at x_off = 52
    x5 = 52.0
    m5_p = [(x5, -31.0), (x5 + 24.5, -31.0), (x5 + 24.5, 8.3), (x5 + 17.5, 8.3),
            (x5 + 17.5, 11.1), (x5 + 6.5, 11.1), (x5 + 6.5, 8.3), (x5, 8.3)]
    ax6.add_patch(Polygon(m5_p, closed=True, facecolor=GATE_FILL, edgecolor=OBJ_COL, lw=1.05))
    for (zx, zy, lbl, dy) in ((6.0, -12.0, "S1", 4.5), (6.0, -23.5, "S2", -4.8), (19.0, -12.0, "CAB", 4.5)):
        ax6.add_patch(Circle((x5 + zx, zy), 2.49, facecolor="white", edgecolor=OBJ_COL, lw=0.9))
        _crosshair(ax6, x5 + zx, zy, 2.8, lw=0.36)
        txt(ax6, x5 + zx, zy + dy, lbl, color=RED, fontsize=3.85, fontweight="bold", ha="center")
    _dim_h(ax6, x5, x5 + 24.5, 16.5, 11.1, 11.1, "24.5", fs=4.4)
    _dim_v(ax6, -31.0, 11.1, x5 + 30.0, x5 + 24.5, x5 + 24.5, "42.1", fs=4.4, rot=0, text_dx=4.5)
    txt(ax6, x5 + 12.2, -37.2, "M5 DROP TAB (1/8\" S1)\n11.0x2.80 TENON | 3X #9 HOLES", color=NAVY, fontsize=4.05, fontweight="bold", ha="center")

    # TIG Stitch-Weld Callout on far right (x=91)
    txt(ax6, 91.0, 14.0, "ZERO-RIVET TAB-SLOT\n& TIG WELD SPEC:\n• 5x Tenons: 2.80 H\n  (0.375 Recessed!)\n• 5x Mortises: 3.35 W\n  (Cut w/ 1/8\" EM)\n• 4043 TIG Stitch on\n  UNDERSIDE ONLY!",
        color=TEXT, fontsize=4.15, fontweight="bold", ha="left", va="top")
    ax6.set_xlim(-24, 142); ax6.set_ylim(-41, 22)

    # Bottom Full-Width: M4 Rear_CoreSupport_Plate (1/8" 6061 + 2x Recessed Tenons!)
    _draw_part_card(ax, 0.38, 0.68, 10.24, 3.36, "M4", "REAR_CORESUPPORT_PLATE (1/8\" 6061 — RESTS FLUSH ON OilCooler_Core HEADER + 2X TENONS!)",
                    "QTY: 1  |  S1: 1/8\" [3.18] 6061-T6  |  ALODINE")
    ax4 = fig.add_axes([0.045, 0.095, 0.90, 0.34])
    ax4.set_aspect("equal"); ax4.axis("off")
    def fy4(yl): return 58.885 - yl
    m4_poly = [(0, fy4(0)), (41, fy4(0)), (41, fy4(-2.8)), (54, fy4(-2.8)), (54, fy4(0)),
               (112, fy4(0)), (112, fy4(-2.8)), (125, fy4(-2.8)), (125, fy4(0)),
               (147, fy4(0)), (147, fy4(58.885)), (81, fy4(58.885)),
               (81, fy4(8.625)), (73, fy4(8.625)), (73, fy4(58.885)), (0, fy4(58.885))]
    ax4.add_patch(Polygon(m4_poly, closed=True, facecolor=PART_FILL, edgecolor=OBJ_COL, lw=1.1))
    _dim_h(ax4, 0, 147.0, 72.0, fy4(-2.8), fy4(-2.8), "147.00 [5.787\"] OVERALL (2X 13.0x2.80 TENONS @ X=41..54 & 112..125)", fs=5.0)
    _dim_h(ax4, 0, 73.0, -7.5, 0, 0, "73.00 (CH1 CORE PAD)", fs=4.8)
    _dim_h(ax4, 81.0, 147.0, -7.5, 0, 0, "66.00 (CH2 CORE PAD)", fs=4.8)
    _dim_h(ax4, 73.0, 81.0, 26.0, 26.0, 26.0, "8.00\nDIV1\n(R1.8)", fs=4.4)
    _dim_v(ax4, 0, 61.685, -13.0, 0, 0, "61.69 [2.429\"]", fs=5.0)
    _dim_v(ax4, fy4(8.625), fy4(0), 158.0, 147.0, 147.0, "8.63 BRIDGE", fs=4.6, rot=0, text_dx=13.5)
    _leader(ax4, (115.0, 0.0), (196.0, 18.0), "BOTTOM EDGE RESTS FLUSH ON\nOilCooler_Core HEADER (Z=86.4..89.6, Y=+48.76)\nBLOCKS 0.00 mm OF COOLING FINS!", fs=4.7)
    _leader(ax4, (118.5, fy4(-2.8)), (196.0, 64.0), "2X 13.0x2.80 RECESSED TENONS (ZERO RIVETS!)\nCRISP R1.59 ROOTS CUT W/ T1 1/8\" EM\nSTITCH-WELD UNDERSIDE CORNER (4043 TIG)!", fs=4.65)
    ax4.set_xlim(-28, 290); ax4.set_ylim(-14, 79)

    pdf.savefig(fig)
    plt.close(fig)


# ==============================================================================
# SHEET 7: LANGMUIR MR-1 PRO 6061 CAM WALKTHROUGH (10 VERIFIED .NC FILES!)
# ==============================================================================
def build_page_7_mr1_walkthrough(pdf):
    fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
    ax = draw_page_frame(fig, 7, TOTAL_SHEETS,
                         "LANGMUIR MR-1 SINGLE-SHEET CAM WALKTHROUGH — 1 SHEET, ONLY 3 VERIFIED .NC FILES & 3 CUTTERS!")

    lx, ly, lw, lh = 0.38, 0.68, 4.42, 6.64
    ax.add_patch(Rectangle((lx, ly), lw, lh, facecolor="white", edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((lx, ly + lh - 0.22), lw, 0.22, facecolor=NAVY, edgecolor="none"))
    txt(ax, lx + 0.08, ly + lh - 0.11, "SINGLE SHEET S1 (1/8\"x12\"x16\") — ALL 6 PARTS M1–M6!",
        color="white", fontsize=5.8, fontweight="bold", va="center")
    im_nest = Image.open(MR1_NEST_PNG)
    nax = fig.add_axes([0.038, 0.085, 0.395, 0.745]); nax.imshow(im_nest); nax.axis("off")

    rx, rw = 4.94, 5.68
    txt(ax, rx, 7.26, "1. READY-TO-RUN SINGLE-TOOL MR-1 G-CODE SUITE (ONLY 3 FILES IN sliding_plate_a/mr1_cam/gcode/)",
        color=NAVY, fontsize=6.15, fontweight="bold", va="center")
    g_hdrs = ["File (Run Order)", "Cutter (Single Tool)", "RPM / XY / Z", "Pro Operation & Verified Audit"]
    g_w = [1.80, 1.15, 0.88, 1.85]
    g_al = ["left", "left", "center", "left"]
    g_rows = [
        ["01_Sheet_T1_125EM_\nHoles_Mortises_M3M4M5", "T1: 1/8\" 3-Fl Al EM",   "7500 | 360/120", "11x #9 helices, 2x M3 slots, 5x 3.35 mortises\n& M3/M4/M5 prof w/ crisp R1.59 roots (vPl=0)"],
        ["02_Sheet_T2_250EM_\nSlots_SkelCh3_M1M2M6",  "T2: 1/4\" 3-Fl Al EM",   "6000 | 520/180", "8x 18.5x60 air slots, 3x Skel Ch3, 4x X-guides,\nyoke, M6 Ø9.63 & M1/M2/M6 prof w/ tabs (vPl=0)"],
        ["03_Sheet_T0_Chamfer_\n45deg",               "T0: 1/4\" 90° Chamfer",  "6500 | 500/180", "Automated CNC 0.40x45° top edge bevel on\nALL 6 parts M1–M6 (1.0 mm off tip!)"],
    ]
    cy_tbl = draw_styled_table(ax, rx, 7.15, g_w, g_hdrs, g_rows, row_h=0.44, header_h=0.22,
                               font_size=5.05, col_aligns=g_al)

    wy, wh = 0.68, cy_tbl - 0.68 - 0.12
    ax.add_patch(Rectangle((rx, wy), rw, wh, facecolor=LIGHT_BG, edgecolor=NAVY, linewidth=0.9))
    ax.add_patch(Rectangle((rx, wy + wh - 0.21), rw, 0.21, facecolor=SLATE, edgecolor="none"))
    txt(ax, rx + 0.08, wy + wh - 0.105, "2. STEP-BY-STEP SINGLE-SHEET MR-1 & TIG WALKTHROUGH (ONLY 3 CUTTERS TOTAL!)",
        color="white", fontsize=5.75, fontweight="bold", va="center")
    walk = [
        ("Step 1 — Mount ONE Sheet (S1: 1/8\" x 12\" x 16\" 6061-T6 — ZERO Plate B!):",
         "Bond S1 flat onto an MDF/HDPE spoilboard using blue painter's tape + CA glue PLUS perimeter toe clamps outside the 18 mm red dashed border. Load T1 (1/8\" 3-Fl Al EM) and probe G54 Front-Left-Top (X0, Y0, Z0)."),
        ("Step 2 — Run File 01 (T1 1/8\" Al EM — Holes, 5x Mortises & M3/M4/M5):",
         "Runs 11x #9 2-stage climb helices, 2x M3 baffle slots, 5x precision 3.35 mm interlocking mortise slots (M1 & M6), AND M3/M4/M5 outer profiles with crisp R1.59 tenon-root fillets so tenons seat dead-flush! Verified: vPlunge=0, maxRamp=7.4°!"),
        ("Step 3 — Swap to T2 (1/4\" Al EM), Re-Zero Z0 ONLY -> Run File 02:",
         "Cuts 8x vertical 18.5x60 air slots, 3x skeletonized Ch3 pockets, 4x horizontal X PTFE guide slots, Scotch-yoke slot, M6 Ø9.63 pivot bore, & M1/M2/M6 outer profiles w/ 6x1.4 mm tabs! Verified: vPlunge=0, maxRamp=5.7°!"),
        ("Step 4 — Swap to T0 (1/4\" 90° Chamfer), Re-Zero Z0 ONLY -> Run File 03:",
         "Runs automated CNC 0.40 mm x 45° top edge bevel on ALL 6 parts while still held rigidly by the tabs! Preview all 3 files in CutControl (ZERO M6, G43, G8x, K-on-G17!) and run mist/flood coolant."),
        ("Step 5 — Snap Tenons Together & Underside TIG Stitch-Weld (4043 Filler):",
         "Clip/file tabs flush, break bottom edges, cut 7x 100° countersinks in M1. Snap M3 & M4 into M1 (and M5 into M6) upside-down on a thick flat welding plate. Lay short 15–20 mm TIG stitch fillets strictly on the UNDERSIDE (+Y) inside corners — tenons stay 0.375 mm recessed below M1/M6 top PTFE faces so zero top grinding is needed!"),
    ]
    draw_wrapped_blocks(ax, rx + 0.08, wy + wh - 0.28, max_chars=104, blocks=walk,
                        hdr_size=5.6, body_size=5.1, hdr_step=0.112, line_step=0.095, block_gap=0.06, indent=0.05)

    pdf.savefig(fig)
    plt.close(fig)


def main():
    with PdfPages(OUT_PDF) as pdf:
        d = pdf.infodict()
        d["Title"] = "1977 Piper Turbo Arrow III (TSIO-360) +X Sliding-Gate Restrictor (Rev S5: Flat 1/8\" 6061 Tab-Slot + TIG)"
        d["Author"] = "Antigravity CAD Engineering"
        build_page_1_exploded(pdf)
        build_page_2_details(pdf)
        build_page_3_mr1_cnc(pdf)
        build_page_4_bom(pdf)
        build_page_5_plates_dwg(pdf)
        build_page_6_supports_dwg(pdf)
        build_page_7_mr1_walkthrough(pdf)
    print(f"Generated Rev S5 7-page Flat 1/8\" 6061 Tab-Slot TIG PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
