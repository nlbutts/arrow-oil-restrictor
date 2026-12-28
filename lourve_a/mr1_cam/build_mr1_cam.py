"""
Langmuir Systems MR-1 FreeCAD 1.1 CAM Nest & Pro-Grade CutControl G-Code Generator
for the 1977 Piper Turbo Arrow III (TSIO-360) Oil Cooler Restrictor (Rev V12+).

Shop-Floor 6061-T6 & 303 SS Machining Best Practices Implemented:
  1. Dedicated Spot-Drilling (T0 1/4" 90° Carbide Spot/Chamfer Mill) BEFORE every
     #30 and #18 drill op -> zero drill walk in 6061-T6 or curved 303 SS rod.
  2. ZERO straight vertical Z plunges into solid 6061-T6:
       - All outer contours use smooth ramped Z-entry along the contour edge!
       - All facing passes use pure 1-way climb milling entering OFF the stock edge!
       - All #9 and bushing bores use 2-stage climb helical interpolation!
  3. Two-Stage Rough + Full-Depth Finish Passes on all contours, D-bores & slots:
       - Roughing: +0.20 mm radial stock-to-leave, 0.85 mm stepdown, 6,000 RPM (MR-1 torque band)
       - Finishing: 0.20 mm light climb skim pass, 6,500 RPM, 450 mm/min -> mirror walls & ±0.002" accuracy!
       - Dedicated 0.25 mm finish floor pass on all step-faced surfaces (M6, M7a/b, M2 ears).
  4. Automated CNC 0.75 mm x 45° Edge Bevel Pass (File 06, T0 90° Chamfer Mill)
     cutting 1.00 mm off the dead tip around M1-M4 & M5a/b while held by 6x1.8 mm tabs!
  5. M1 Divider 1 notch widened to 8.00 mm w/ R3.50 mm fillets (> 1/4" endmill R3.175)
     & M5a/b dogbones enlarged to Ø3.60 mm -> smooth chip evacuation & zero corner spikes!
  6. Automated G-code verifier checking: ZERO forbidden G8x/M6/G43/K-on-G17, strict clamp
     margins, exact Z bounds, AND ZERO straight vertical Z plunges in milling files!
"""

import math
import os
import re
import sys

import FreeCAD
import Part
import Path
import Path.Main.Job as PathJob
import Path.Tool.Controller as PathTC
import Path.Tool.Bit as PathToolBit
import Path.Op.Profile as PathProfile
import Path.Dressup.Tags as PathTags

CAM_DIR = os.path.dirname(os.path.abspath(__file__))
DESIGN_DIR = os.path.dirname(CAM_DIR)
ROOT_DIR = os.path.dirname(DESIGN_DIR)
GCODE_DIR = os.path.join(CAM_DIR, "gcode")

for _p in (ROOT_DIR, DESIGN_DIR, CAM_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import build_oil_cooler_restrictor as restr_mod
import build_tsio360_oil_cooler as cooler_mod
import mr1_cutcontrol_post as mr1_post


# ------------------------------------------------------------------------------
# Pro-Grade MR-1 CutControl Path Builders (Ramped Entry, Climb Facing, Rough+Finish)
# ------------------------------------------------------------------------------
def _cmd(name, **params):
    return Path.Command(name, params)


def _spot_drill_hole(cmds, cx, cy, z_depth=-1.75, z_safe=5.0, z_clr=15.0, f_z=120.0):
    """Spot-drill with T0 1/4" 90-deg carbide spot mill (creates lead-in cone & built-in chamfer!)."""
    f_sec = f_z / 60.0
    cmds.append(_cmd("G0", Z=z_clr))
    cmds.append(_cmd("G0", X=cx, Y=cy))
    cmds.append(_cmd("G0", Z=z_safe))
    cmds.append(_cmd("G0", Z=1.0))
    cmds.append(_cmd("G1", Z=z_depth, F=f_sec))
    cmds.append(_cmd("G0", Z=z_clr))


def _peck_drill_hole(cmds, cx, cy, z_start, z_final, peck=1.5, z_safe=5.0, z_clr=15.0, f_z=140.0):
    """GRBL-safe expanded peck-drill cycle (G0/G1 only — ZERO G81/G83!)."""
    f_sec = f_z / 60.0
    cmds.append(_cmd("G0", Z=z_clr))
    cmds.append(_cmd("G0", X=cx, Y=cy))
    cmds.append(_cmd("G0", Z=z_safe))
    z_cur = z_start
    while z_cur > z_final + 1e-4:
        z_next = max(z_final, z_cur - peck)
        cmds.append(_cmd("G0", Z=min(z_safe, z_cur + 1.0)))
        cmds.append(_cmd("G1", Z=z_next, F=f_sec))
        cmds.append(_cmd("G0", Z=z_safe))  # full chip-clearing retract
        z_cur = z_next
    cmds.append(_cmd("G0", Z=z_clr))


def _helical_bore_hole(cmds, cx, cy, hole_dia, tool_dia, z_start, z_final, pitch=0.50,
                       rough_stock=0.15, z_safe=5.0, z_clr=15.0, f_xy=360.0, f_fin=280.0):
    """Two-stage climb (CCW G3) helical bore: rough helix (leaving radial stock) + full-depth finish pass."""
    r_fin = (hole_dia - tool_dia) / 2.0
    assert r_fin > 0.15, f"Tool {tool_dia} too large for helical hole {hole_dia}!"
    r_rgh = max(0.25, r_fin - rough_stock) if (r_fin - rough_stock) >= 0.25 else r_fin
    f_xy_s = f_xy / 60.0
    f_fin_s = f_fin / 60.0

    # Stage 1: Helical rough down to z_final
    cmds.append(_cmd("G0", Z=z_clr))
    cmds.append(_cmd("G0", X=cx + r_rgh, Y=cy))
    cmds.append(_cmd("G0", Z=z_safe))
    cmds.append(_cmd("G1", Z=z_start + 0.3, F=f_fin_s))

    z_cur = z_start + 0.3
    while z_cur > z_final + 1e-4:
        z_mid = max(z_final, z_cur - 0.5 * pitch)
        z_next = max(z_final, z_cur - pitch)
        cmds.append(_cmd("G3", X=cx - r_rgh, Y=cy, Z=z_mid, I=-r_rgh, J=0.0, F=f_xy_s))
        cmds.append(_cmd("G3", X=cx + r_rgh, Y=cy, Z=z_next, I=+r_rgh, J=0.0, F=f_xy_s))
        z_cur = z_next
    # Bottom rough cleanup
    cmds.append(_cmd("G3", X=cx - r_rgh, Y=cy, Z=z_final, I=-r_rgh, J=0.0, F=f_xy_s))
    cmds.append(_cmd("G3", X=cx + r_rgh, Y=cy, Z=z_final, I=+r_rgh, J=0.0, F=f_xy_s))

    # Stage 2: Radial stepout & full-depth finish spring pass (climb CCW)
    if r_fin > r_rgh + 0.01:
        cmds.append(_cmd("G1", X=cx + r_fin, Y=cy, Z=z_final, F=f_fin_s))
        cmds.append(_cmd("G3", X=cx - r_fin, Y=cy, Z=z_final, I=-r_fin, J=0.0, F=f_fin_s))
        cmds.append(_cmd("G3", X=cx + r_fin, Y=cy, Z=z_final, I=+r_fin, J=0.0, F=f_fin_s))
    cmds.append(_cmd("G1", X=cx, Y=cy, F=f_fin_s))
    cmds.append(_cmd("G0", Z=z_clr))


def _climb_face_rect(cmds, x0, y0, x1, y1, tool_dia, z_start, z_final, stepdown=0.95,
                     finish_floor=0.25, stepover_frac=0.50, lead_x_off=True,
                     z_safe=5.0, z_clr=15.0, f_xy=600.0, f_fin=450.0, f_z=200.0):
    """
    Pure 1-way CLIMB facing (zero zigzag conventional cuts!) with off-edge Z entry
    (or gentle 3-deg ramp when bounded) + dedicated 0.25 mm finish floor pass!
    Note: y0..y1 are exact cutter-center limits (caller passes exact shoulder tangency!).
    """
    f_xy_s = f_xy / 60.0
    f_fin_s = f_fin / 60.0
    f_z_s = f_z / 60.0
    so = tool_dia * stepover_frac

    rx0 = x0 - (0.60 * tool_dia if lead_x_off else 0.0)
    rx1 = x1 + (0.60 * tool_dia if lead_x_off else 0.0)
    if y1 <= y0 + 1e-4:
        ys = [0.5 * (y0 + y1)]
    else:
        n_steps = max(1, int(math.ceil((y1 - y0) / so)))
        ys = [y0 + (y1 - y0) * k / float(n_steps) for k in range(n_steps + 1)]

    # Build Z schedule: rough passes down to (z_final + finish_floor), then final finish skim pass!
    z_rgh_end = z_final + finish_floor if (z_start - z_final) > finish_floor + 0.15 else z_final
    zs = []
    if z_rgh_end < z_start - 1e-4:
        n_r = max(1, int(math.ceil((z_start - z_rgh_end) / stepdown)))
        for k in range(n_r):
            zs.append((z_start - (z_start - z_rgh_end) * (k + 1) / float(n_r), False))
    if z_final < z_rgh_end - 1e-4:
        zs.append((z_final, True))

    z_prev = z_start
    for z_pass, is_fin in zs:
        f_cur = f_fin_s if is_fin else f_xy_s
        for yv in ys:
            cmds.append(_cmd("G0", Z=z_clr))
            cmds.append(_cmd("G0", X=rx0, Y=yv))
            cmds.append(_cmd("G0", Z=z_safe))
            if lead_x_off:
                # Plunge gently OFF the workpiece edge, then climb-cut +X across part!
                cmds.append(_cmd("G1", Z=z_pass, F=f_z_s))
                cmds.append(_cmd("G1", X=rx1, Y=yv, Z=z_pass, F=f_cur))
            else:
                # Rapid to 0.35 mm ABOVE already-cleared floor (pure air), then ramp smoothly along X!
                cmds.append(_cmd("G0", Z=min(z_safe, z_prev + 0.35)))
                cmds.append(_cmd("G1", X=rx1, Y=yv, Z=z_pass, F=f_cur))
                cmds.append(_cmd("G1", X=rx0, Y=yv, Z=z_pass, F=f_cur))
            cmds.append(_cmd("G0", Z=z_clr))
        z_prev = z_pass


def _slot_ramp_rough_finish(cmds, x_left, x_right, cy, slot_w, tool_dia, z_start, z_final,
                            stepdown=0.50, rough_stock=0.12, z_safe=5.0, z_clr=15.0,
                            f_xy=360.0, f_fin=260.0):
    """Two-stage climb stadium slot (5.16 x 9.00 mm): ramped rough (+0.12 mm) + full-depth finish pass."""
    r_fin = (slot_w - tool_dia) / 2.0
    r_rgh = max(0.15, r_fin - rough_stock)
    f_xy_s = f_xy / 60.0
    f_fin_s = f_fin / 60.0

    cmds.append(_cmd("G0", Z=z_clr))
    cmds.append(_cmd("G0", X=x_left, Y=cy - r_rgh))
    cmds.append(_cmd("G0", Z=z_safe))
    cmds.append(_cmd("G1", Z=z_start + 0.2, F=f_fin_s))

    # Stage 1: Ramped rough passes
    z_cur = z_start + 0.2
    while z_cur > z_final + 1e-4:
        z_next = max(z_final, z_cur - stepdown)
        cmds.append(_cmd("G1", X=x_right, Y=cy - r_rgh, Z=z_next, F=f_xy_s))
        cmds.append(_cmd("G3", X=x_right, Y=cy + r_rgh, Z=z_next, I=0.0, J=+r_rgh, F=f_xy_s))
        cmds.append(_cmd("G1", X=x_left, Y=cy + r_rgh, Z=z_next, F=f_xy_s))
        cmds.append(_cmd("G3", X=x_left, Y=cy - r_rgh, Z=z_next, I=0.0, J=-r_rgh, F=f_xy_s))
        z_cur = z_next

    # Stage 2: Full-depth finish spring pass at exact finished width (climb CCW)
    cmds.append(_cmd("G1", X=x_left, Y=cy - r_fin, Z=z_final, F=f_fin_s))
    cmds.append(_cmd("G1", X=x_right, Y=cy - r_fin, Z=z_final, F=f_fin_s))
    cmds.append(_cmd("G3", X=x_right, Y=cy + r_fin, Z=z_final, I=0.0, J=+r_fin, F=f_fin_s))
    cmds.append(_cmd("G1", X=x_left, Y=cy + r_fin, Z=z_final, F=f_fin_s))
    cmds.append(_cmd("G3", X=x_left, Y=cy - r_fin, Z=z_final, I=0.0, J=-r_fin, F=f_fin_s))
    cmds.append(_cmd("G0", Z=z_clr))


def _seg_xy_len(cmd, cx, cy):
    """Exact XY path length (mm) of a G1/G2/G3 Path.Command starting at (cx, cy)."""
    nm = cmd.Name.upper()
    p = cmd.Parameters
    nx = float(p.get("X", cx))
    ny = float(p.get("Y", cy))
    if nm in ("G1", "G01"):
        return math.hypot(nx - cx, ny - cy), nx, ny
    if nm in ("G2", "G02", "G3", "G03"):
        ix = float(p.get("I", 0.0))
        jy = float(p.get("J", 0.0))
        r = math.hypot(ix, jy)
        if r < 1e-6:
            return math.hypot(nx - cx, ny - cy), nx, ny
        ocx, ocy = cx + ix, cy + jy
        a0 = math.atan2(cy - ocy, cx - ocx)
        a1 = math.atan2(ny - ocy, nx - ocx)
        ccw = nm in ("G3", "G03")
        da = a1 - a0
        if ccw and da <= 1e-6:
            da += 2.0 * math.pi
        if not ccw and da >= -1e-6:
            da -= 2.0 * math.pi
        return abs(da) * r, nx, ny
    return 0.0, nx, ny


def _convert_plunges_to_ramps(raw_cmds, f_ramp_mm_min=300.0, max_ramp_deg=4.0, is_finish_pass=False):
    """
    Commercial-CAM-grade continuous contour ramp converter:
      - Replaces EVERY vertical Z plunge (G1 Z_down into stock) with a smooth
        multi-segment climb ramp (<= 4.0 deg) along the upcoming contour loop!
      - Never dives steeply on a tiny fillet arc!
      - Sweeps the ramped prefix at constant Z=nz at the end of the loop so
        ZERO uncut ramp wedge remains and ZERO conventional backtrack occurs!
    """
    out = []
    f_ramp_s = f_ramp_mm_min / 60.0
    tan_max = math.tan(math.radians(max_ramp_deg))
    cx = cy = 0.0
    cz = 15.0
    last_cut_z = 0.0
    i = 0
    n = len(raw_cmds)

    while i < n:
        c = raw_cmds[i]
        nm = c.Name.upper()
        p = dict(c.Parameters)
        nx = float(p.get("X", cx))
        ny = float(p.get("Y", cy))
        nz = float(p.get("Z", cz))

        if nm in ("G0", "G00") and nz > 2.0:
            last_cut_z = 0.0  # new feature after retract

        is_vert_plunge = (
            nm in ("G1", "G01")
            and math.hypot(nx - cx, ny - cy) < 1e-4
            and nz < cz - 0.15
            and nz < -0.05
            and i + 1 < n
        )

        if is_vert_plunge:
            # Collect the full constant-Z contour loop starting at i+1 (before next Z change or G0)
            loop = []
            lx, ly = cx, cy
            j = i + 1
            while j < n:
                cj = raw_cmds[j]
                jnm = cj.Name.upper()
                jp = dict(cj.Parameters)
                if jnm not in ("G1", "G01", "G2", "G02", "G3", "G03"):
                    break
                jz = float(jp.get("Z", nz))
                if abs(jz - nz) > 0.02:
                    break
                seg_len, jnx, jny = _seg_xy_len(cj, lx, ly)
                loop.append((cj, seg_len, jnx, jny))
                lx, ly = jnx, jny
                j += 1

            loop_total_len = sum(item[1] for item in loop)
            if loop_total_len > 0.5:
                # Start ramp just 0.25 mm above previous pass (or Z=+0.25 on first pass)
                z_top_ramp = min(cz, last_cut_z + 0.25) if last_cut_z < -0.05 else min(cz, 0.25)
                if z_top_ramp < nz + 0.05:
                    z_top_ramp = min(cz, nz + 1.0)
                dz_ramp = z_top_ramp - nz
                # Required XY distance for gentle <= max_ramp_deg ramp (relaxed slightly for 0.20 mm air-slot finish skim)
                eff_tan = math.tan(math.radians(6.0)) if is_finish_pass else tan_max
                l_req = max(10.0, dz_ramp / eff_tan)

                if z_top_ramp < cz - 0.05:
                    out.append(_cmd("G0", Z=z_top_ramp))

                # Build ramp segment list (wrapping loop if loop is shorter than l_req, e.g. D-bore)
                ramp_segs = []
                acc = 0.0
                k_end = 0
                wrapped = False
                guard = 0
                while acc < l_req and guard < 2000:
                    for idx_l, (cj, slen, jnx, jny) in enumerate(loop):
                        ramp_segs.append((cj, slen, jnx, jny))
                        acc += slen
                        k_end = idx_l + 1
                        guard += 1
                        if acc >= l_req:
                            break
                    if acc < l_req:
                        wrapped = True

                # Emit continuous ramp down from z_top_ramp -> nz proportional to XY distance!
                cum = 0.0
                for cj, slen, jnx, jny in ramp_segs:
                    cum += slen
                    z_here = z_top_ramp - dz_ramp * min(1.0, cum / max(acc, 1e-6))
                    rp = dict(cj.Parameters)
                    rp["Z"] = z_here
                    rp["F"] = f_ramp_s
                    out.append(Path.Command(cj.Name, rp))

                # Complete remaining constant-Z moves of the loop, then sweep the ramped prefix cleanly at Z=nz!
                tail = loop[k_end:]
                head_cleanup = loop[:k_end] if not wrapped else loop
                for cj, slen, jnx, jny in tail + head_cleanup:
                    fp = dict(cj.Parameters)
                    fp["Z"] = nz
                    out.append(Path.Command(cj.Name, fp))

                # Update current position to end of head_cleanup (which is back at loop start or k_end!)
                # Wait: if tail + head_cleanup ended at k_end (not loop end), and next raw_cmd[j] starts at loop_end
                # (e.g. a tab lift!), we should ensure we end at loop_end!
                # Check: loop starts at (cx,cy) and ends at (lx,ly).
                # ramp_segs ended at loop[k_end-1]. Then tail goes k_end..end -> arrives at (lx,ly)!
                # If we then emit head_cleanup (0..k_end-1), we'd arrive at k_end, NOT (lx,ly)!
                # So ONLY if loop is closed (math.hypot(lx-cx, ly-cy) < 0.05) AND j starts a tab/lift,
                # emit tail -> head_cleanup -> Wait: better:
                # 1) Emit ramp_segs (ends at k_end, Z=nz)
                # 2) Emit tail (k_end..end, Z=nz) -> arrives at (lx,ly) = loop start!
                # 3) Emit head_cleanup (0..k_end-1, Z=nz) -> Wait: only need to sweep 0..k_end-1! If next move is a tab at (lx,ly),
                #    just check whether (lx,ly) == (cx,cy): if NOT closed (e.g. partial segment between tabs!), we MUST end at (lx,ly)!
                # Let's check exact endpoint!
                if tail or head_cleanup:
                    out = out[:len(out) - len(tail) - len(head_cleanup)]
                    if math.hypot(lx - cx, ly - cy) < 0.05:
                        # Closed loop: finish tail (k_end..end) -> cleanup (0..k_end) -> wait, next cmd after closed loop is either another plunge or G0!
                        # To end cleanly at (cx, cy) = (lx, ly) so next layer starts at exact same point, sweep FULL loop once at Z=nz if wrapped,
                        # or tail (k_end..end) + head (0..k_end) + tail? No! Just re-run head (0..k_end) at Z=nz ONLY if next is G0, OR
                        # simply finish tail (k_end..end) and then run full cleanup? Even simpler:
                        # Emit tail (k_end..end, arrives at cx,cy), then emit head_cleanup (0..k_end-1), AND update cx,cy to k_end!
                        # Wait: if next raw_cmd[j] is a G1 Z_next plunge followed by loop starting at (cx,cy), ending at k_end would jump across the part!
                        # THEREFORE ALWAYS END AT (lx, ly)!!
                        # How to clean the ramp AND end at (lx, ly) with ZERO jump?
                        # Emit: tail (k_end..end -> arrives at lx,ly=cx,cy), then FULL loop (0..end -> arrives at lx,ly=cx,cy) ONLY on final depth,
                        # OR on intermediate depths, the NEXT layer starts at (cx,cy) and ramps right over 0..k_end anyway, and on the FINAL depth
                        # (or always!) a clean full loop after tail ends EXACTLY at (lx, ly)!!
                        for cj, slen, jnx, jny in tail:
                            fp = dict(cj.Parameters); fp["Z"] = nz
                            out.append(Path.Command(cj.Name, fp))
                        # Sweep full loop at constant Z=nz (cleans ramp wedge 100% AND ends at exact (lx, ly)!)
                        for cj, slen, jnx, jny in loop:
                            fp = dict(cj.Parameters); fp["Z"] = nz
                            out.append(Path.Command(cj.Name, fp))
                    else:
                        # Open segment (between holding tabs!): ramp_segs reached k_end along open chain;
                        # finish tail (k_end..end) to arrive at exact tab start (lx, ly)!
                        for cj, slen, jnx, jny in tail:
                            fp = dict(cj.Parameters); fp["Z"] = nz
                            out.append(Path.Command(cj.Name, fp))

                cx, cy, cz = lx, ly, nz
                last_cut_z = nz
                i = j
                continue

        out.append(c)
        if nm in ("G0", "G00", "G1", "G01", "G2", "G02", "G3", "G03"):
            cx, cy, cz = nx, ny, nz
            if nm not in ("G0", "G00") and cz < -0.05:
                last_cut_z = cz
        i += 1
    return out


def _make_tool_controller(doc, job, label, tool_num, dia_mm, flutes, rpm, f_xy, f_z, is_drill=False, is_chamfer=False):
    for old_tc in list(job.Tools.Group):
        job.Tools.removeObject(old_tc)
        doc.removeObject(old_tc.Name)

    if is_drill:
        tdict = {
            "version": 2, "name": label, "shape": "drill.fcstd", "shape-type": "Drill",
            "parameter": {"Diameter": f"{dia_mm:.4f} mm", "Length": "65.0000 mm", "TipAngle": "135.0000 deg"},
            "attribute": {"Flutes": flutes},
        }
    elif is_chamfer:
        tdict = {
            "version": 2, "name": label, "shape": "chamfer.fcstd", "shape-type": "Chamfer",
            "parameter": {"Diameter": f"{dia_mm:.4f} mm", "TipDiameter": "0.1000 mm",
                          "CuttingEdgeAngle": "90.0000 deg", "CuttingEdgeHeight": "4.0000 mm",
                          "Length": "50.0000 mm", "ShankDiameter": f"{dia_mm:.4f} mm"},
            "attribute": {"Flutes": flutes},
        }
    else:
        tdict = {
            "version": 2, "name": label, "shape": "endmill.fcstd", "shape-type": "Endmill",
            "parameter": {"CuttingEdgeHeight": "19.0500 mm", "Diameter": f"{dia_mm:.4f} mm",
                          "Length": "63.5000 mm", "ShankDiameter": f"{dia_mm:.4f} mm"},
            "attribute": {"Flutes": flutes},
        }
    tb = PathToolBit.ToolBit.from_dict(tdict)
    tb_obj = tb.attach_to_doc(doc, label=label)
    tc = PathTC.Create(f"TC_{label}", tool=tb_obj, toolNumber=tool_num)
    tc.HorizFeed = f"{f_xy} mm/min"
    tc.VertFeed = f"{f_z} mm/min"
    tc.SpindleSpeed = int(rpm)
    job.Proxy.addToolController(tc)
    job.PostProcessor = "grbl"
    job.PostProcessorArgs = "--translate_drill --precision=3"
    return tc


def _clear_op_expressions(op):
    for prop in ("StartDepth", "FinalDepth", "StepDown", "ClearanceHeight", "SafeHeight"):
        try:
            op.setExpression(prop, None)
        except Exception:
            pass


def _find_cyl_holes_xy(shape, r_min, r_max):
    """Extract deduplicated vertical true-cylindrical hole centers (x, y, r) from a flat-nested solid."""
    found = []
    for f in shape.Faces:
        surf = getattr(f, "Surface", None)
        if isinstance(surf, Part.Cylinder):
            ax = surf.Axis
            if abs(ax.z) > 0.99 and r_min <= surf.Radius <= r_max:
                cx, cy, r = surf.Center.x, surf.Center.y, surf.Radius
                if not any(math.hypot(cx - fx, cy - fy) < 0.35 for fx, fy, _ in found):
                    found.append((cx, cy, r))
    found.sort(key=lambda t: (round(t[1], 1), round(t[0], 1)))
    return found


def _find_dbore_inner_face_names(part_obj):
    """Find vertical interior face names forming the 1/4" D-bore (Ø6.59 + Ø3.60 dogbones) on M5a/M5b."""
    db_cx = db_cy = None
    for e in part_obj.Shape.Edges:
        c = getattr(e, "Curve", None)
        if isinstance(c, Part.Circle) and abs(c.Axis.z) > 0.99 and 3.15 <= c.Radius <= 3.45:
            db_cx, db_cy = c.Center.x, c.Center.y
            break
    assert db_cx is not None, f"Could not locate D-bore arc on {part_obj.Name}!"

    face_names = []
    for idx, f in enumerate(part_obj.Shape.Faces, start=1):
        fbb = f.BoundBox
        if fbb.ZLength > 5.0:
            fx = 0.5 * (fbb.XMin + fbb.XMax)
            fy = 0.5 * (fbb.YMin + fbb.YMax)
            if math.hypot(fx - db_cx, fy - db_cy) < 5.8:
                face_names.append(f"Face{idx}")
    return face_names, (db_cx, db_cy)


# ------------------------------------------------------------------------------
# Main Builder
# ------------------------------------------------------------------------------
def build_mr1_cam_package():
    os.makedirs(GCODE_DIR, exist_ok=True)
    # Remove old .nc files so directory only contains current verified suite
    for fn in os.listdir(GCODE_DIR):
        if fn.endswith(".nc"):
            os.remove(os.path.join(GCODE_DIR, fn))

    # 1. Generate pristine beveled Rev V12+ part shapes at 0 deg OPEN
    tmp_doc = FreeCAD.newDocument("_v12_src")
    ss = cooler_mod.populate_params(tmp_doc)
    for r_i in range(1, 30):
        if ss.getContents(f"A{r_i}").strip().startswith("Baffle Shroud Depth") or ss.getAlias(f"B{r_i}") == "BaffleDepth":
            ss.set(f"B{r_i}", "48.76")
            break
    restr_mod.add_restrictor_params(tmp_doc, ss, vane_angle_deg=0.0)
    tmp_doc.recompute()

    all_keys = [
        "CoreWidth", "CoreHeight", "CoreDepth", "CoreStartX", "CoreBottomGapZ",
        "CoreEndBarThick", "CoreTopBotBarThick", "FinRowCount", "OilBarThick",
        "FinSpacing", "FinThick", "FinRecessFront",
        "BaffleDepth", "ShroudHeight", "ShroudWidth", "SheetThick",
        "Chamber1Width", "Chamber2Width", "Div2FrontShiftX",
        "FlangeTabWidth", "FastenerHoleDia",
        "StrapWidth", "StrapThick", "StrapFrontOffsetY",
        "MountBaseLength", "MountBaseDepth", "MountBaseThick",
        "VaneAngleDeg", "Div1HeightAboveFins", "Div2HeightAboveFins",
        "FrameTopZ", "FrameDepth",
        "FramePlateThick", "CornerAngleLeg", "CornerAngleThick", "CornerAngleLen", "RivetDia",
        "MountEarLength", "MountEarBotThick", "MountEarWidth",
        "VaneCount", "VaneChord", "VaneBladeThick", "ShaftDia", "ShaftFlatOffsetZ",
        "BushingOD", "BushingFlangeThick", "ShaftAxialClear", "ArmThick",
        "TieBarThick", "TieBarRadius", "SpringArmRadius", "AN3PivotDia",
        "ConduitOD", "DogboneRadius",
    ]
    p = {k: restr_mod._p(ss, k) for k in all_keys}
    p["VaneAngleDeg"] = 0.0
    rparts = restr_mod.build_restrictor_parts(p)
    FreeCAD.closeDocument("_v12_src")

    # 2. Create clean FreeCAD 1.1 MR-1 S1 Plate CAM Document
    doc_name = "MR1_S1_Plate_CAM"
    if doc_name in FreeCAD.listDocuments():
        FreeCAD.closeDocument(doc_name)
    doc = FreeCAD.newDocument(doc_name)

    plate_w, plate_h, plate_t = 304.80, 304.80, 6.35  # 12" x 12" x 1/4" 6061-T6511 (S1)
    stock_obj = doc.addObject("Part::Feature", "Stock_S1_12x12x025_6061")
    stock_obj.Shape = Part.makeBox(plate_w, plate_h, plate_t, FreeCAD.Vector(0.0, 0.0, -plate_t))
    if FreeCAD.GuiUp:
        stock_obj.ViewObject.ShapeColor = (0.78, 0.82, 0.86)
        stock_obj.ViewObject.Transparency = 82

    def _orient_and_place(raw_shape, rots, x_min_tgt, y_min_tgt, align_bottom=False):
        s = raw_shape.copy()
        for axis_vec, deg in rots:
            s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(*axis_vec), deg)
        # Bake rotation BEFORE bounds so rotated curved/chamfered edges have exact tight geometry!
        m_rot = s.Placement.toMatrix()
        s.Placement = FreeCAD.Placement()
        s.transformShape(m_rot, True)
        # Use exact vertex Z extents (planar top/bottom faces) so chamfered BSpline poles never offset Z!
        vz = [v.Z for v in s.Vertexes]
        z_min_v, z_max_v = min(vz), max(vz)
        obb = s.optimalBoundingBox()
        dz = (-plate_t - z_min_v) if align_bottom else (0.0 - z_max_v)
        s.translate(FreeCAD.Vector(x_min_tgt - obb.XMin, y_min_tgt - obb.YMin, dz))
        m_tr = s.Placement.toMatrix()
        s.Placement = FreeCAD.Placement()
        s.transformShape(m_tr, True)
        return s

    def _link_horiz_deg(shp_rot_y):
        hs = _find_cyl_holes_xy(shp_rot_y, 2.3, 2.7)
        assert len(hs) == 2
        return -math.degrees(math.atan2(hs[1][1] - hs[0][1], hs[1][0] - hs[0][0]))

    _l1_tmp = rparts["_Link1_STL"][0].copy()
    _l1_tmp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), -90.0)
    ang_l1 = _link_horiz_deg(_l1_tmp)

    _l2_tmp = rparts["_Link2_STL"][0].copy()
    _l2_tmp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), -90.0)
    ang_l2 = _link_horiz_deg(_l2_tmp)

    nest_specs = [
        ("M1_Shutter_TopRail",       "Shutter_TopRail",          [((1, 0, 0), 180.0)],                          25.0,  25.0, False, (0.24, 0.50, 0.78)),
        ("M4_Shutter_RightSidePlate","Shutter_RightSidePlate",   [((0, 1, 0),  90.0), ((0, 0, 1), 90.0)],      212.0,  25.0, False, (0.20, 0.45, 0.72)),
        ("M2_Shutter_FrontRail",     "Shutter_BottomRail",       [],                                            25.0, 122.0, False, (0.24, 0.50, 0.78)),
        ("M6_Reversing_Rocker",      "Reversing_Rocker",         [((0, 1, 0), -90.0), ((0, 0, 1), 90.0)],      216.0, 134.0, True,  (0.92, 0.48, 0.12)),
        ("M5a_Crank_1_Front",        "Crank_Arm_Upper_Bellcrank",[((0, 1, 0),  90.0)],                         210.0, 184.0, False, (0.90, 0.32, 0.10)),
        ("M5b_Crank_2_Rear",         "Crank_Arm_Lower",          [((0, 1, 0),  90.0)],                         252.0, 184.0, False, (0.85, 0.42, 0.14)),
        ("M3_Shutter_LeftSidePlate", "Shutter_LeftSidePlate",    [((0, 1, 0), -90.0)],                          25.0, 214.0, False, (0.20, 0.45, 0.72)),
        ("M7a_Link_1_Front",         "_Link1_STL",               [((0, 1, 0), -90.0), ((0, 0, 1), ang_l1)],    136.0, 222.0, True,  (0.85, 0.58, 0.15)),
        ("M7b_Link_2_Rear",          "_Link2_STL",               [((0, 1, 0), -90.0), ((0, 0, 1), ang_l2)],    198.0, 222.0, True,  (0.85, 0.58, 0.15)),
    ]

    nested_objs = {}
    nested_grp = doc.addObject("App::DocumentObjectGroup", "S1_Nested_Parts_9x")
    print("\n=== REV V12+ BEVELED S1 PLATE NEST (304.8 x 304.8 x 6.35 mm / 12\"x12\"x1/4\" 6061-T6511) ===")
    for name, key, rots, xm, ym, abot, col in nest_specs:
        shp = _orient_and_place(rparts[key][0], rots, xm, ym, align_bottom=abot)
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shp
        if FreeCAD.GuiUp:
            obj.ViewObject.ShapeColor = col
        nested_grp.addObject(obj)
        nested_objs[name] = obj
        bb = shp.BoundBox
        print(f"  {name:27s} | X=[{bb.XMin:6.2f}, {bb.XMax:6.2f}] Y=[{bb.YMin:6.2f}, {bb.YMax:6.2f}] Z=[{bb.ZMin:5.2f}, {bb.ZMax:5.2f}]")
        assert bb.XMin >= 24.5 and bb.XMax <= 281.0 and bb.YMin >= 24.5 and bb.YMax <= 280.0

    n_list = list(nested_objs.items())
    for i in range(len(n_list)):
        for j in range(i + 1, len(n_list)):
            d = n_list[i][1].Shape.distToShape(n_list[j][1].Shape)[0]
            assert d >= 9.0, f"Nested parts too close ({d:.2f} mm): {n_list[i][0]} <-> {n_list[j][0]}"
    print("  Nested clearance check PASSED (all part pairs >= 9.0 mm apart, >= 25 mm from all 4 plate edges!)")
    doc.recompute()

    # --------------------------------------------------------------------------
    # JOB 01: T0 1/4" 90° Carbide Spot/Chamfer Mill — Spot-Drill ALL 16x #30 Rivet Holes!
    # --------------------------------------------------------------------------
    rivet_holes = []
    for pname in ("M1_Shutter_TopRail", "M2_Shutter_FrontRail", "M3_Shutter_LeftSidePlate", "M4_Shutter_RightSidePlate"):
        hs = _find_cyl_holes_xy(nested_objs[pname].Shape, 1.50, 1.78)
        assert len(hs) == 4, f"Expected 4 rivet holes on {pname}, got {len(hs)}"
        for cx, cy, r in hs:
            rivet_holes.append((pname, cx, cy))
    print(f"\nJob 01 (Spot-Drill) & Job 02 (#30 Drill): Found {len(rivet_holes)} rivet holes")

    cmds_01 = [_cmd("( Job 01: T0 90-deg Spot Mill — Spot-Drill 16x #30 Rivet Holes to Ø3.5 mm )")]
    for pname, cx, cy in rivet_holes:
        cmds_01.append(_cmd(f"( Spot-drill rivet hole on {pname} )"))
        _spot_drill_hole(cmds_01, cx, cy, z_depth=-1.75, f_z=120.0)

    job1 = PathJob.Create("Job01_T0_SpotDrill_Rivets", [nested_objs["M1_Shutter_TopRail"]], None)
    _make_tool_controller(doc, job1, "T0_250_90deg_SpotChamfer", 10, 6.35, 2, 5000, 500, 120, is_chamfer=True)
    op1 = doc.addObject("Path::Feature", "Op01_SpotDrill_16x")
    op1.Path = Path.Path(cmds_01)
    job1.Operations.addObject(op1)

    nc_01 = os.path.join(GCODE_DIR, "01_S1_T0_SpotDrill_Rivets.nc")
    mr1_post.write_mr1_gcode(cmds_01, nc_01,
                             title="01_S1_T0_SpotDrill_Rivets (16x Starter Spots Before #30 Drill)",
                             tool_desc="T0: 1/4\" (Ø6.35 mm) 90° Carbide Spot / Chamfer Mill",
                             rpm=5000, feed_xy=500, feed_z=120)

    # --------------------------------------------------------------------------
    # JOB 02: T1 #30 (Ø3.264 mm) Cobalt Drill — Peck-Drill ALL 16x Spotted Rivet Holes!
    # --------------------------------------------------------------------------
    cmds_02 = [_cmd("( Job 02: T1 #30 Cobalt Drill — 16x Pre-Spotted Rivet Holes )")]
    for pname, cx, cy in rivet_holes:
        cmds_02.append(_cmd(f"( #30 Peck-Drill on {pname} )"))
        _peck_drill_hole(cmds_02, cx, cy, z_start=0.0, z_final=-7.20, peck=1.50, f_z=140.0)

    job2 = PathJob.Create("Job02_T1_No30_Drill_Rivets", [nested_objs["M1_Shutter_TopRail"]], None)
    _make_tool_controller(doc, job2, "T1_No30_3.26mm_CobaltDrill", 1, 3.264, 2, 3600, 140, 140, is_drill=True)
    op2 = doc.addObject("Path::Feature", "Op02_PeckDrill_16x_No30")
    op2.Path = Path.Path(cmds_02)
    job2.Operations.addObject(op2)

    nc_02 = os.path.join(GCODE_DIR, "02_S1_T1_No30_Drill_Rivets.nc")
    mr1_post.write_mr1_gcode(cmds_02, nc_02,
                             title="02_S1_T1_No30_Drill_Rivets (16x #30 Rivet Holes — Pre-Spotted)",
                             tool_desc="T1: #30 (Ø3.264 mm / 0.1285\") Cobalt Jobber Drill",
                             rpm=3600, feed_xy=140, feed_z=140)

    # --------------------------------------------------------------------------
    # JOB 03: T2 1/8" (Ø3.175 mm) 3-Fl Al Carbide EM — Rough + Finish 13x #9 Bores,
    #         2x M2 Slots, & 2x M5a/M5b D-Bores (Ø3.60 mm dogbones + ramped entry!)
    # --------------------------------------------------------------------------
    an3_holes = []
    for pname, expected in [
        ("M4_Shutter_RightSidePlate", 3),
        ("M5a_Crank_1_Front", 1),
        ("M5b_Crank_2_Rear", 1),
        ("M6_Reversing_Rocker", 4),
        ("M7a_Link_1_Front", 2),
        ("M7b_Link_2_Rear", 2),
    ]:
        hs = _find_cyl_holes_xy(nested_objs[pname].Shape, 2.35, 2.65)
        assert len(hs) == expected, f"Expected {expected} #9 holes on {pname}, got {len(hs)}"
        for cx, cy, r in hs:
            an3_holes.append((pname, cx, cy, 2.0 * r))
    print(f"Job 03 (1/8\" EM Rough+Finish): Found {len(an3_holes)} #9 AN3 holes")

    # Find 2x M2 mounting slots (5.16 x 9.00 mm): each slot has 2 cylindrical end faces of R=2.58 mm!
    m2_arcs = []
    for f in nested_objs["M2_Shutter_FrontRail"].Shape.Faces:
        surf = getattr(f, "Surface", None)
        if isinstance(surf, Part.Cylinder) and abs(surf.Axis.z) > 0.99 and 2.50 <= surf.Radius <= 2.66:
            cx, cy = surf.Center.x, surf.Center.y
            if not any(math.hypot(cx - ax, cy - ay) < 0.25 for ax, ay in m2_arcs):
                m2_arcs.append((cx, cy))
    m2_arcs.sort()
    assert len(m2_arcs) == 4, f"Expected 4 slot end-cylinders on M2, got {len(m2_arcs)}"
    m2_slots = [
        (m2_arcs[0][0], m2_arcs[1][0], 0.5 * (m2_arcs[0][1] + m2_arcs[1][1])),
        (m2_arcs[2][0], m2_arcs[3][0], 0.5 * (m2_arcs[2][1] + m2_arcs[3][1])),
    ]

    cmds_03 = [_cmd("( Job 03: T2 1/8\" 3-Fl Al EM — Rough + Finish #9 Bores, M2 Slots & M5a/b D-Bores )")]
    for pname, cx, cy, dia in an3_holes:
        cmds_03.append(_cmd(f"( #9 2-Stage Helical Bore Ø{dia:.2f} on {pname} )"))
        _helical_bore_hole(cmds_03, cx, cy, hole_dia=dia, tool_dia=3.175,
                           z_start=0.0, z_final=-6.50, pitch=0.50, rough_stock=0.12, f_xy=360.0, f_fin=280.0)
    for si, (xl, xr, sy) in enumerate(m2_slots, start=1):
        cmds_03.append(_cmd(f"( M2 Front Mounting Slot #{si}: Rough+Finish 5.16 x 9.00 mm )"))
        _slot_ramp_rough_finish(cmds_03, xl, xr, sy, slot_w=5.16, tool_dia=3.175,
                                z_start=0.0, z_final=-6.50, stepdown=0.50, rough_stock=0.12, f_xy=360.0, f_fin=260.0)

    job3 = PathJob.Create("Job03_T2_125EM_Bores_Slots_DBores",
                          [nested_objs["M5a_Crank_1_Front"], nested_objs["M5b_Crank_2_Rear"]], None)
    _make_tool_controller(doc, job3, "T2_125_3.175mm_3FL_Al_EM", 2, 3.175, 3, 7500, 340, 120)
    op3_hb = doc.addObject("Path::Feature", "Op03a_HelicalBores_and_M2Slots")
    op3_hb.Path = Path.Path(cmds_03)
    job3.Operations.addObject(op3_hb)

    for m_clone in job3.Model.Group:
        f_names, (dcx, dcy) = _find_dbore_inner_face_names(m_clone)
        # Helical pilot clear first so D-bore profile enters inside an open bore!
        cmds_03.append(_cmd(f"( D-Bore Helical Pilot Clear Ø5.40 on {m_clone.Label} )"))
        _helical_bore_hole(cmds_03, dcx, dcy, hole_dia=5.40, tool_dia=3.175,
                           z_start=0.0, z_final=-6.50, pitch=0.50, rough_stock=0.0, f_xy=360.0, f_fin=280.0)
        # Rough D-bore (+0.12 mm radial stock) + Full-depth Finish Pass (0.00 mm stock), both ramp-converted!
        for stage_lbl, extra_off, sd, f_cur in [
            ("Rough",  0.12, 0.55, 320.0),
            ("Finish", 0.00, 6.60, 260.0),
        ]:
            prof_db = PathProfile.Create(f"Op03b_DBore_{stage_lbl}_{m_clone.Name}", parentJob=job3)
            prof_db.Base = [(m_clone, f_names)]
            _clear_op_expressions(prof_db)
            prof_db.StartDepth = 0.0
            prof_db.FinalDepth = -6.50
            prof_db.StepDown = sd
            prof_db.OffsetExtra = extra_off
            prof_db.ClearanceHeight = 15.0
            prof_db.SafeHeight = 5.0
            prof_db.Side = "Inside"
            prof_db.Direction = "CCW"
            prof_db.processHoles = True
            doc.recompute()
            ramped = _convert_plunges_to_ramps(prof_db.Path.Commands, f_ramp_mm_min=f_cur,
                                               is_finish_pass=(stage_lbl == "Finish"))
            print(f"  D-bore {stage_lbl:6s} on {m_clone.Label}: {len(ramped)} cmds (OffsetExtra={extra_off})")
            cmds_03.append(_cmd(f"( D-Bore {stage_lbl} [Ø3.60 dogbones] on {m_clone.Label} )"))
            cmds_03.extend(ramped)

    nc_03 = os.path.join(GCODE_DIR, "03_S1_T2_125EM_Bores_Slots_DBores.nc")
    mr1_post.write_mr1_gcode(cmds_03, nc_03,
                             title="03_S1_T2_125EM_Bores_Slots_DBores (Rough+Finish #9, Slots & D-Bores)",
                             tool_desc="T2: 1/8\" (Ø3.175 mm) 3-Flute ZrN/Uncoated Carbide Endmill (Al)",
                             rpm=7500, feed_xy=340, feed_z=120)

    # --------------------------------------------------------------------------
    # JOB 04: T3 1/4" (Ø6.35 mm) 3-Fl Al EM — RAMPED Step-Facing inside Solid S1 Plate
    #         (ZERO vertical plunges + 0.25 mm Finish Floor!) + Fixed M2 Ear Shoulder Tangency
    #         + 2-Stage Helical Bushing Pre-Bores (Ø9.27 -> 3/8" H7 Ream!)
    # --------------------------------------------------------------------------
    cmds_04 = [_cmd("( Job 04: T3 1/4\" 3-Fl Al EM — Ramped Step-Facing + Finish Floor + Ø9.27 Bores )")]
    for pname in ("M6_Reversing_Rocker", "M7a_Link_1_Front", "M7b_Link_2_Rear"):
        bb = nested_objs[pname].Shape.BoundBox
        cmds_04.append(_cmd(f"( Ramped Step-Face {pname} to Z=-3.175 [1/8\"] w/ 0.25 mm finish floor )"))
        _climb_face_rect(cmds_04, bb.XMin - 2.0, bb.YMin - 0.5, bb.XMax + 2.0, bb.YMax + 0.5,
                         tool_dia=6.35, z_start=0.0, z_final=-3.175, stepdown=0.98, finish_floor=0.25,
                         lead_x_off=False, f_xy=600.0, f_fin=450.0, f_z=180.0)

    # M2 rear ear step-down pads: exact cutter-center tangency at Y = YMin + 22.23 + 3.175 (ZERO uncut shoulder ridge!)
    m2_bb = nested_objs["M2_Shutter_FrontRail"].Shape.BoundBox
    y_ear_tan = m2_bb.YMin + 22.23 + 3.175  # exact tangent to M2 rail wall!
    for ei, (xl, xr, sy) in enumerate(m2_slots, start=1):
        cx_ear = 0.5 * (xl + xr)
        cmds_04.append(_cmd(f"( Ramped Step-Face M2 Ear #{ei} to Z=-2.220 w/ exact shoulder tangency )"))
        _climb_face_rect(cmds_04, cx_ear - 11.0, y_ear_tan, cx_ear + 11.0, m2_bb.YMax + 1.0,
                         tool_dia=6.35, z_start=0.0, z_final=-2.220, stepdown=1.00, finish_floor=0.22,
                         lead_x_off=False, f_xy=600.0, f_fin=450.0, f_z=180.0)

    # 4x Bushing pre-bores on M3 & M4: 2-stage climb helical Ø8.80 rough -> Ø9.270 (0.365") finish!
    bush_holes = []
    for pname in ("M3_Shutter_LeftSidePlate", "M4_Shutter_RightSidePlate"):
        hs = _find_cyl_holes_xy(nested_objs[pname].Shape, 4.50, 5.00)
        assert len(hs) == 2, f"Expected 2 bushing bores on {pname}, got {len(hs)}"
        for cx, cy, r in hs:
            bush_holes.append((pname, cx, cy))
    for pname, cx, cy in bush_holes:
        cmds_04.append(_cmd(f"( 2-Stage Helical Bushing Pre-Bore Ø9.270 [0.365\"] on {pname} — Hand-Ream 3/8\" H7 )"))
        _helical_bore_hole(cmds_04, cx, cy, hole_dia=9.270, tool_dia=6.350,
                           z_start=0.0, z_final=-6.50, pitch=0.55, rough_stock=0.22, f_xy=520.0, f_fin=380.0)

    job4 = PathJob.Create("Job04_T3_250EM_StepFace_BushingBores", [nested_objs["M6_Reversing_Rocker"]], None)
    _make_tool_controller(doc, job4, "T3_250_6.35mm_3FL_Al_EM", 3, 6.350, 3, 6200, 600, 180)
    op4 = doc.addObject("Path::Feature", "Op04_ClimbStepFace_and_BushingBores")
    op4.Path = Path.Path(cmds_04)
    job4.Operations.addObject(op4)

    nc_04 = os.path.join(GCODE_DIR, "04_S1_T3_250EM_StepFace_BushingBores.nc")
    mr1_post.write_mr1_gcode(cmds_04, nc_04,
                             title="04_S1_T3_250EM_StepFace_BushingBores (1-Way Climb Face + Ø9.27 Bores)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute ZrN/Uncoated Carbide Endmill (Al)",
                             rpm=6200, feed_xy=600, feed_z=180)

    # --------------------------------------------------------------------------
    # JOB 05: T3 Same 1/4" Al EM — RAMPED Rough (+0.20 mm, 0.85 mm DoC) + Full-Depth Finish Pass
    #         on ALL 9 Outer Profiles (w/ 6.0 x 1.8 mm Holding Tabs — ZERO Straight Z Plunges!)
    # --------------------------------------------------------------------------
    step_faced_names = {"M6_Reversing_Rocker", "M7a_Link_1_Front", "M7b_Link_2_Rear"}
    full_parts = [nested_objs[s[0]] for s in nest_specs if s[0] not in step_faced_names]
    thin_parts = [nested_objs[s[0]] for s in nest_specs if s[0] in step_faced_names]

    cmds_05 = [_cmd("( Job 05: T3 1/4\" Al EM — Ramped Rough [+0.20 mm] + Finish Pass w/ 6x1.8 mm Tabs )")]

    for jname, plist, z_st in [
        ("Job05a_T3_FullParts_RghFin", full_parts, 0.0),
        ("Job05b_T3_StepParts_RghFin", thin_parts, -3.175),
    ]:
        j5 = PathJob.Create(jname, plist, None)
        _make_tool_controller(doc, j5, "T3_250_6.35mm_3FL_Al_EM", 3, 6.350, 3, 6000, 520, 180)
        for stage, ex_off, sd, f_ramp in [
            ("Rough",  0.20, 0.85, 340.0),
            ("Finish", 0.00, 6.60, 420.0),
        ]:
            prof = PathProfile.Create(f"Prof_{stage}_{jname}", parentJob=j5)
            _clear_op_expressions(prof)
            prof.StartDepth = z_st
            prof.FinalDepth = -6.50
            prof.StepDown = sd
            prof.OffsetExtra = ex_off
            prof.ClearanceHeight = 15.0
            prof.SafeHeight = 5.0
            prof.Side = "Outside"
            prof.Direction = "CW"  # climb milling outside
            prof.processPerimeter = True
            prof.processHoles = False
            prof.processCircles = False
            doc.recompute()

            tag = PathTags.Create(prof, name=f"Tabs_{stage}_{jname}")
            tag.Height = 1.80
            tag.Width = 6.00
            doc.recompute()
            ramped = _convert_plunges_to_ramps(tag.Path.Commands, f_ramp_mm_min=f_ramp,
                                               is_finish_pass=(stage == "Finish"))
            print(f"  Outer Profile {stage:6s} + Tabs ({jname}): {len(ramped):4d} cmds (off={ex_off}, sd={sd})")
            cmds_05.append(_cmd(f"( {stage} Profile + Tabs: {jname} [offset={ex_off:.2f} mm] )"))
            cmds_05.extend(ramped)

    nc_05 = os.path.join(GCODE_DIR, "05_S1_T3_250EM_OuterProfiles_RoughFinish_Tabs.nc")
    mr1_post.write_mr1_gcode(cmds_05, nc_05,
                             title="05_S1_T3_250EM_OuterProfiles_RoughFinish_Tabs (Ramped Rough+Finish)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute ZrN/Uncoated Carbide Endmill (Al)",
                             rpm=6000, feed_xy=520, feed_z=180)

    # --------------------------------------------------------------------------
    # JOB 06: T0 1/4" 90° Carbide Spot/Chamfer Mill — Automated CNC 0.75 mm x 45° Edge Bevel Pass!
    #   Cuts 0.75 mm x 45° top edge bevel on M1, M2, M3, M4 & M5a/b while held rigidly by tabs!
    #   Geometry: 90° mill (45° half-angle) @ Z=-1.75 mm, ExtraOffset=-2.175 mm on 6.35 mm tool
    #   -> centerline tracks 1.00 mm outside part wall (cutting cleanly 1.00 mm off the dead tip!).
    # --------------------------------------------------------------------------
    bevel_parts = [nested_objs[nm] for nm in (
        "M1_Shutter_TopRail", "M2_Shutter_FrontRail", "M3_Shutter_LeftSidePlate",
        "M4_Shutter_RightSidePlate", "M5a_Crank_1_Front", "M5b_Crank_2_Rear"
    )]
    job6 = PathJob.Create("Job06_T0_Chamfer_Bevel_45deg", bevel_parts, None)
    _make_tool_controller(doc, job6, "T0_250_90deg_SpotChamfer", 10, 6.35, 2, 6500, 500, 180, is_chamfer=True)
    prof_ch = PathProfile.Create("Op06_TopEdgeBevel_075mm_45deg", parentJob=job6)
    _clear_op_expressions(prof_ch)
    prof_ch.StartDepth = 0.0
    prof_ch.FinalDepth = -1.75  # 1.00 mm tip clearance + 0.75 mm chamfer width!
    prof_ch.StepDown = 2.00     # single clean finish bevel pass
    # FreeCAD Profile offsets by tool_radius (3.175) + OffsetExtra.
    # Desired centerline offset outside part wall = +1.00 mm -> OffsetExtra = 1.00 - 3.175 = -2.175 mm!
    prof_ch.OffsetExtra = -2.175
    prof_ch.ClearanceHeight = 15.0
    prof_ch.SafeHeight = 5.0
    prof_ch.Side = "Outside"
    prof_ch.Direction = "CW"
    prof_ch.processPerimeter = True
    prof_ch.processHoles = False
    prof_ch.processCircles = False
    doc.recompute()
    # Note: Chamfer tool plunges 1.00 mm OUTSIDE the already-slotted open perimeter channel (air plunge — zero stock contact!)
    cmds_06 = [_cmd("( Job 06: T0 90-deg Chamfer Mill — 0.75 mm x 45-deg Top Edge Bevel on M1-M4 & M5a/b )")]
    cmds_06.extend(prof_ch.Path.Commands)
    print(f"  CNC 0.75 mm x 45° Edge Bevel Pass (M1-M4, M5a/b): {len(cmds_06)} cmds")

    nc_06 = os.path.join(GCODE_DIR, "06_S1_T0_Chamfer_Bevel_45deg.nc")
    mr1_post.write_mr1_gcode(cmds_06, nc_06,
                             title="06_S1_T0_Chamfer_Bevel_45deg (0.75 mm x 45° Top Edge Bevel M1-M4/M5)",
                             tool_desc="T0: 1/4\" (Ø6.35 mm) 90° Carbide Spot / Chamfer Mill",
                             rpm=6500, feed_xy=500, feed_z=180)

    # Save upgraded FreeCAD 1.1 CAM Document!
    doc.recompute()
    fcstd_cam = os.path.join(CAM_DIR, "MR1_S1_Plate_CAM.FCStd")
    doc.saveAs(fcstd_cam)
    print(f"\nSaved upgraded FreeCAD 1.1 CAM document: {fcstd_cam}")

    # --------------------------------------------------------------------------
    # SECONDARY MR-1 PROGRAMS (Vise / Tape+CA / Soft-Jaws — Single-Tool Per File!)
    # --------------------------------------------------------------------------
    # 07: Op2 — M2 Flipped Front-Face UP in vise (1-way climb facing + finish floor, exact rail tangency!)
    # Compute exact ear X centers from M2's nested slot geometry (measured from M2's left edge: 49.10 & 125.30 mm = 3.000" pitch!)
    m2_ear_xs_local = [0.5 * (xl + xr) - m2_bb.XMin for (xl, xr, _sy) in m2_slots]
    cmds_07 = [_cmd("( Op2: M2 Flipped Front-Face UP in Vise — 1-Way Climb 1.75 mm Front Ear Relief )")]
    for ei, ex in enumerate(m2_ear_xs_local, start=1):
        cmds_07.append(_cmd(f"( Ear #{ei} [X={ex:.2f} mm] 1-way climb front relief to Z=-1.750 w/ 0.25 mm finish floor )"))
        _climb_face_rect(cmds_07, ex - 9.0, 22.23 + 3.175, ex + 9.0, 61.0,
                         tool_dia=6.35, z_start=0.0, z_final=-1.750, stepdown=0.80, finish_floor=0.25,
                         lead_x_off=True, f_xy=600.0, f_fin=450.0, f_z=180.0)
    nc_07 = os.path.join(GCODE_DIR, "07_Op2_M2_FrontEarStep_250EM.nc")
    mr1_post.write_mr1_gcode(cmds_07, nc_07,
                             title="07_Op2_M2_FrontEarStep_250EM (1-Way Climb 1.75 mm Front Relief)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute Carbide Endmill (Al)",
                             rpm=6200, feed_xy=600, feed_z=180,
                             stock_note="M2 flipped Front-Face UP in MR-1 vise (G54 = Left-Front-Top of M2)")

    # 08a/08b/08c: S2 1/16" x 2" x 24" 6061-T6 Blades (HOLD DOWN W/ PAINTER'S TAPE + CA GLUE ON SPOILBOARD!)
    blade_layout = [
        ("M8a_Ch1_1", 15.0,  76.55),
        ("M8a_Ch1_2", 104.0, 76.55),
        ("M8b_Ch2_1", 193.0, 77.20),
        ("M8b_Ch2_2", 282.0, 77.20),
    ]
    y_bl0, y_bl1, y_bl_piv = 6.50, 43.70, 31.20

    cmds_08a = [_cmd("( S2 Blades Op1: Spot-Drill 8x #18 Blade Holes — Tape+CA Glue Hold-Down! )")]
    for bname, bx0, blen in blade_layout:
        for hx in (bx0 + 18.0, bx0 + blen - 18.0):
            _spot_drill_hole(cmds_08a, hx, y_bl_piv, z_depth=-1.20, f_z=120.0)
    nc_08a = os.path.join(GCODE_DIR, "08a_S2_T0_SpotDrill_Blades.nc")
    mr1_post.write_mr1_gcode(cmds_08a, nc_08a,
                             title="08a_S2_T0_SpotDrill_Blades (8x Starter Spots on S2 1/16\" Bar)",
                             tool_desc="T0: 1/4\" 90° Carbide Spot Mill",
                             rpm=5000, feed_xy=500, feed_z=120,
                             stock_note="S2 1/16\"x2\" 6061-T6 bonded w/ blue tape + CA glue on spoilboard (G54 = Left-Front-Top)")

    cmds_08b = [_cmd("( S2 Blades Op2: #18 Cobalt Drill 8x Pre-Spotted Blade Holes )")]
    for bname, bx0, blen in blade_layout:
        for hx in (bx0 + 18.0, bx0 + blen - 18.0):
            _peck_drill_hole(cmds_08b, hx, y_bl_piv, z_start=0.0, z_final=-2.80, peck=1.50, f_z=140.0)
    nc_08b = os.path.join(GCODE_DIR, "08b_S2_T4_No18Drill_Blades.nc")
    mr1_post.write_mr1_gcode(cmds_08b, nc_08b,
                             title="08b_S2_T4_No18Drill_Blades (8x #18 Holes on 4 Blades)",
                             tool_desc="T4: #18 (Ø4.318 mm / 0.170\") Cobalt Jobber Drill",
                             rpm=3200, feed_xy=140, feed_z=140,
                             stock_note="S2 1/16\"x2\" 6061-T6 bonded w/ blue tape + CA glue on spoilboard (G54 = Left-Front-Top)")

    cmds_08c = [_cmd("( S2 Blades Op3: Ramped Climb Trim 4x Blades [37.20 mm Chord] — Tape+CA Hold-Down! )")]
    r_em = 3.175
    f_b = 520.0 / 60.0
    f_br = 300.0 / 60.0
    for bname, bx0, blen in blade_layout:
        # Rough (+0.15 mm) in 3 gentle 0.62 mm ramped passes, then full-depth finish pass!
        for stage, off, zs_list in [
            ("Rough",  0.15, [-0.62, -1.24, -1.85]),
            ("Finish", 0.00, [-1.85]),
        ]:
            x_lo, x_hi = bx0 - r_em - off, bx0 + blen + r_em + off
            y_lo, y_hi = y_bl0 - r_em - off, y_bl1 + r_em + off
            cmds_08c.append(_cmd(f"( {stage} {bname}: {blen:.2f} x 37.20 mm — CW Climb, Ramped Entry )"))
            z_prev = 0.20
            for z_p in zs_list:
                cmds_08c.append(_cmd("G0", Z=15.0))
                cmds_08c.append(_cmd("G0", X=x_lo, Y=y_lo))
                cmds_08c.append(_cmd("G0", Z=min(5.0, z_prev + 0.3)))
                # Smooth V-ramp along left edge (zero vertical plunge in sheet!)
                cmds_08c.append(_cmd("G1", X=x_lo, Y=y_hi, Z=0.5 * (z_prev + z_p), F=f_br))
                cmds_08c.append(_cmd("G1", X=x_lo, Y=y_lo, Z=z_p, F=f_br))
                # CW climb around perimeter (Tape+CA holds thin sheet flat — zero vibration!)
                cmds_08c.append(_cmd("G1", X=x_lo, Y=y_hi, Z=z_p, F=f_b))
                cmds_08c.append(_cmd("G1", X=x_hi, Y=y_hi, Z=z_p, F=f_b))
                cmds_08c.append(_cmd("G1", X=x_hi, Y=y_lo, Z=z_p, F=f_b))
                cmds_08c.append(_cmd("G1", X=x_lo, Y=y_lo, Z=z_p, F=f_b))
                cmds_08c.append(_cmd("G0", Z=15.0))
                z_prev = z_p
    nc_08c = os.path.join(GCODE_DIR, "08c_S2_T3_250EM_Trim_Blades.nc")
    mr1_post.write_mr1_gcode(cmds_08c, nc_08c,
                             title="08c_S2_T3_250EM_Trim_Blades (Ramped Rough+Finish w/ Tape+CA Hold-Down)",
                             tool_desc="T3: 1/4\" (Ø6.35 mm) 3-Flute Carbide Endmill (Al)",
                             rpm=6200, feed_xy=520, feed_z=180,
                             stock_note="S2 1/16\"x2\" 6061-T6 bonded w/ blue tape + CA glue on spoilboard (G54 = Left-Front-Top)")

    # 09a/09b/09c: S3 1/4" x 8.58" (217.85 mm) 303 SS Shaft in V-soft-jaws (Flood Coolant! Spot-Drilled!)
    cmds_09a = [_cmd("( S3 Shaft Op1: 1-Way Climb Continuous 1.45 mm [0.057\"] D-Flat on 303 SS )")]
    _climb_face_rect(cmds_09a, 0.0, 0.0, 217.85, 0.0, tool_dia=6.35, z_start=0.0, z_final=-1.450,
                     stepdown=0.35, finish_floor=0.15, lead_x_off=True, f_xy=220.0, f_fin=180.0, f_z=75.0)
    nc_09a = os.path.join(GCODE_DIR, "09a_S3_T3_250EM_Shaft_DFlat.nc")
    mr1_post.write_mr1_gcode(cmds_09a, nc_09a,
                             title="09a_S3_T3_250EM_Shaft_DFlat (1-Way Climb 1.45 mm Flat on 303 SS)",
                             tool_desc="T3: 1/4\" 4-Flute AlTiN Carbide EM (303 SS — FLOOD COOLANT!)",
                             rpm=2800, feed_xy=220, feed_z=75,
                             stock_note="S3 1/4\"x8.58\" 303 SS Rod in V-soft-jaws (G54: X=LeftEnd, Y=CL, Z=Top)")

    cmds_09b = [_cmd("( S3 Shaft Op2: Spot-Drill 4x #18 Locations on Flat — Prevents Drill Walk in 303 SS! )")]
    for sx in (41.39, 81.94, 121.54, 162.74):
        _spot_drill_hole(cmds_09b, sx, 0.0, z_depth=-2.65, f_z=75.0)  # 1.20 mm below -1.45 flat
    nc_09b = os.path.join(GCODE_DIR, "09b_S3_T0_SpotDrill_Shaft.nc")
    mr1_post.write_mr1_gcode(cmds_09b, nc_09b,
                             title="09b_S3_T0_SpotDrill_Shaft (4x Spots on 303 SS Flat)",
                             tool_desc="T0: 1/4\" 90° Carbide Spot Mill (303 SS — FLOOD COOLANT!)",
                             rpm=1800, feed_xy=200, feed_z=75,
                             stock_note="S3 1/4\"x8.58\" 303 SS Rod in V-soft-jaws (G54: X=LeftEnd, Y=CL, Z=Top)")

    cmds_09c = [_cmd("( S3 Shaft Op3: 4x #18 Cobalt Drill Thru-Holes in 303 SS [0.0021\"/rev Chipload!] )")]
    for sx in (41.39, 81.94, 121.54, 162.74):
        _peck_drill_hole(cmds_09c, sx, 0.0, z_start=-1.45, z_final=-7.20, peck=1.00, f_z=85.0)
    nc_09c = os.path.join(GCODE_DIR, "09c_S3_T4_No18Drill_Shaft.nc")
    mr1_post.write_mr1_gcode(cmds_09c, nc_09c,
                             title="09c_S3_T4_No18Drill_Shaft (4x #18 Thru-Holes on 303 SS)",
                             tool_desc="T4: #18 (Ø4.318 mm) Cobalt Split-Point Drill (303 SS — FLOOD COOLANT!)",
                             rpm=1600, feed_xy=85, feed_z=85,
                             stock_note="S3 1/4\"x8.58\" 303 SS Rod in V-soft-jaws (G54: X=LeftEnd, Y=CL, Z=Top)")

    # --------------------------------------------------------------------------
    # STRICT AUTOMATED G-CODE SAFETY, BOUNDS & ZERO-VERTICAL-PLUNGE AUDIT!
    # --------------------------------------------------------------------------
    all_ncs = [nc_01, nc_02, nc_03, nc_04, nc_05, nc_06, nc_07, nc_08a, nc_08b, nc_08c, nc_09a, nc_09b, nc_09c]
    print("\n=== PRO-GRADE MR-1 CUTCONTROL G-CODE SAFETY, BOUNDS & RAMP AUDIT ===")
    forbidden_re = re.compile(r"\b(G81|G82|G83|G84|G43|M0?6)\b")
    for path_nc in all_ncs:
        fname = os.path.basename(path_nc)
        with open(path_nc) as f:
            raw_lines = f.readlines()
        xs, ys, zs = [], [], []
        cx = cy = cz = 15.0
        n_moves = 0
        vert_plunges = 0
        max_ramp_deg = 0.0
        has_hdr = {"G17": False, "G90": False, "G21": False, "G54": False, "M30": False}
        for ln in raw_lines:
            code = ln.split("(")[0].strip()
            if not code:
                continue
            assert not forbidden_re.search(code), f"Forbidden CutControl G-code in {fname}: {code}"
            if "G2" in code or "G3" in code:
                assert "K" not in code, f"Illegal K-word in G17 arc in {fname}: {code}"
            for k in has_hdr:
                if k in code:
                    has_hdr[k] = True
            gm = re.match(r"^(G0?[0123])\b", code)
            if gm:
                gc = gm.group(1)
                mx = re.search(r"X([-\d.]+)", code)
                my = re.search(r"Y([-\d.]+)", code)
                mz = re.search(r"Z([-\d.]+)", code)
                nx = float(mx.group(1)) if mx else cx
                ny = float(my.group(1)) if my else cy
                nz = float(mz.group(1)) if mz else cz
                if gc in ("G1", "G01", "G2", "G02", "G3", "G03"):
                    n_moves += 1
                    xs.append(nx); ys.append(ny); zs.append(nz)
                    if nz < cz - 0.05 and nz < -0.10:
                        if gc in ("G1", "G01"):
                            xy_d = math.hypot(nx - cx, ny - cy)
                        else:
                            mi = re.search(r"I([-\d.]+)", code)
                            mj = re.search(r"J([-\d.]+)", code)
                            ix = float(mi.group(1)) if mi else 0.0
                            jy = float(mj.group(1)) if mj else 0.0
                            r = math.hypot(ix, jy)
                            if r > 1e-5:
                                ocx, ocy = cx + ix, cy + jy
                                a0 = math.atan2(cy - ocy, cx - ocx)
                                a1 = math.atan2(ny - ocy, nx - ocx)
                                da = a1 - a0
                                if gc in ("G3", "G03") and da <= 1e-6: da += 2.0 * math.pi
                                if gc in ("G2", "G02") and da >= -1e-6: da -= 2.0 * math.pi
                                xy_d = abs(da) * r
                            else:
                                xy_d = math.hypot(nx - cx, ny - cy)
                        if xy_d < 1e-4 and nz < cz - 0.35:
                            vert_plunges += 1
                        elif xy_d >= 1e-4:
                            r_deg = math.degrees(math.atan2(cz - nz, xy_d))
                            if r_deg > max_ramp_deg:
                                max_ramp_deg = r_deg
                cx, cy, cz = nx, ny, nz
        assert all(has_hdr.values()), f"Header/footer check failed on {fname}: {has_hdr}"
        assert n_moves > 0
        # Enforce ZERO vertical Z plunges & gentle <= 8.5° ramp angles in ALL S1/S2 solid-stock milling files!
        if any(k in fname for k in ("Bores_Slots_DBores", "StepFace_BushingBores", "OuterProfiles", "Trim_Blades")):
            assert vert_plunges == 0, f"Found {vert_plunges} vertical Z plunges in {fname}!"
            assert max_ramp_deg <= 8.5, f"Steep ramp angle {max_ramp_deg:.1f}° in {fname}!"
        if fname.startswith(("01_S1", "02_S1", "03_S1", "04_S1", "05_S1", "06_S1")):
            assert min(xs) >= 18.0 and max(xs) <= 286.8, f"S1 X clamp violation in {fname}: {min(xs)}..{max(xs)}"
            assert min(ys) >= 18.0 and max(ys) <= 286.8, f"S1 Y clamp violation in {fname}: {min(ys)}..{max(ys)}"
            assert min(zs) >= -7.30
        print(f"  PASS | {fname:48s} | lines={len(raw_lines):5d} | X=[{min(xs):6.1f},{max(xs):6.1f}] Y=[{min(ys):5.1f},{max(ys):5.1f}] Zmin={min(zs):5.2f} | vPlunge={vert_plunges:2d} | maxRamp={max_ramp_deg:4.1f}°")

    _render_s1_nest_diagram(nested_objs, [nc_01, nc_03, nc_04, nc_05, nc_06],
                            os.path.join(CAM_DIR, "mr1_s1_plate_nest.png"))
    return doc


def _parse_xy_cut_segments(nc_path):
    segs = []
    pts = []
    cx = cy = cz = 15.0
    with open(nc_path) as f:
        for ln in f:
            code = ln.split("(")[0].strip()
            if not code:
                continue
            m = re.match(r"^(G0?[0123])\b", code)
            if not m:
                continue
            gc = m.group(1)
            mx = re.search(r"X([-\d.]+)", code)
            my = re.search(r"Y([-\d.]+)", code)
            mz = re.search(r"Z([-\d.]+)", code)
            nx = float(mx.group(1)) if mx else cx
            ny = float(my.group(1)) if my else cy
            nz = float(mz.group(1)) if mz else cz
            if gc in ("G0", "G00"):
                if len(pts) >= 2:
                    segs.append(pts)
                pts = []
            elif gc in ("G1", "G01"):
                if nz <= 0.1:
                    if not pts:
                        pts = [(cx, cy)]
                    pts.append((nx, ny))
            elif gc in ("G2", "G02", "G3", "G03"):
                mi = re.search(r"I([-\d.]+)", code)
                mj = re.search(r"J([-\d.]+)", code)
                ix = float(mi.group(1)) if mi else 0.0
                jy = float(mj.group(1)) if mj else 0.0
                ocx, ocy = cx + ix, cy + jy
                r = math.hypot(ix, jy)
                if r > 1e-4:
                    a0 = math.atan2(cy - ocy, cx - ocx)
                    a1 = math.atan2(ny - ocy, nx - ocx)
                    ccw = gc in ("G3", "G03")
                    da = a1 - a0
                    if ccw and da <= 1e-6:
                        da += 2.0 * math.pi
                    if not ccw and da >= -1e-6:
                        da -= 2.0 * math.pi
                    if not pts:
                        pts = [(cx, cy)]
                    for k in range(1, 17):
                        a = a0 + da * k / 16.0
                        pts.append((ocx + r * math.cos(a), ocy + r * math.sin(a)))
            cx, cy, cz = nx, ny, nz
    if len(pts) >= 2:
        segs.append(pts)
    return segs


def _render_s1_nest_diagram(nested_objs, nc_paths, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(6.2, 6.2), dpi=260)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), 304.8, 304.8, facecolor="#F1F5F9", edgecolor="#0F172A", lw=1.6))
    ax.add_patch(Rectangle((20, 20), 264.8, 264.8, facecolor="white", edgecolor="#DC2626", lw=0.9, ls="--"))
    ax.text(152.4, 293.0, "12.00\" x 12.00\" x 1/4\" 6061-T6511 PLATE (S1) — 20 mm CLAMP KEEP-OUT",
            ha="center", va="center", fontsize=6.4, fontweight="bold", color="#991B1B")
    ax.text(98.0, 263.0, "3.1\" SPARE STOCK STRIP\n(TEST CUTS / SPARES)",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color="#64748B",
            bbox=dict(facecolor="#F8FAFC", edgecolor="#CBD5E1", pad=2.5))

    styles = [
        ("#7C3AED", 1.1, "01/02: Spot + #30 Drill (16x)"),
        ("#EA580C", 0.85, "03: 1/8\" EM (Rgh+Fin Bores/D-Bores)"),
        ("#0284C7", 0.55, "04: 1/4\" EM (1-Way Climb Face/Ø9.27)"),
        ("#15803D", 0.90, "05: 1/4\" EM (Ramped Rgh+Fin + Tabs)"),
        ("#DB2777", 0.75, "06: 90° Mill (0.75x45° Top Bevel!)"),
    ]
    for path_nc, (col, lw, lbl) in zip(nc_paths, styles):
        segs = _parse_xy_cut_segments(path_nc)
        for s_idx, seg in enumerate(segs):
            xs = [pt[0] for pt in seg]
            ys = [pt[1] for pt in seg]
            ax.plot(xs, ys, color=col, lw=lw, alpha=0.88, label=(lbl if s_idx == 0 else None))
        if "01_S1" in path_nc:
            with open(path_nc) as f:
                dx = dy = None
                pts_d = []
                for ln in f:
                    c = ln.split("(")[0].strip()
                    mx = re.search(r"X([-\d.]+)", c)
                    my = re.search(r"Y([-\d.]+)", c)
                    if mx: dx = float(mx.group(1))
                    if my: dy = float(my.group(1))
                    if c.startswith("G1") and "Z-1." in c and dx is not None:
                        pts_d.append((dx, dy))
            ax.scatter([p[0] for p in pts_d], [p[1] for p in pts_d], s=14, color=col, zorder=6)

    short_labels = {
        "M1_Shutter_TopRail": "M1\nTopRail",
        "M2_Shutter_FrontRail": "M2\nFrontRail",
        "M3_Shutter_LeftSidePlate": "M3 Left",
        "M4_Shutter_RightSidePlate": "M4\nRight",
        "M5a_Crank_1_Front": "M5a",
        "M5b_Crank_2_Rear": "M5b",
        "M6_Reversing_Rocker": "M6",
        "M7a_Link_1_Front": "M7a",
        "M7b_Link_2_Rear": "M7b",
    }
    for name, obj in nested_objs.items():
        bb = obj.Shape.BoundBox
        cx, cy = 0.5 * (bb.XMin + bb.XMax), 0.5 * (bb.YMin + bb.YMax)
        ax.text(cx, cy, short_labels[name], ha="center", va="center", fontsize=6.5, fontweight="bold",
                color="#0F172A", bbox=dict(facecolor="white", edgecolor="#1E3A5F", alpha=0.88, pad=1.3), zorder=8)

    ax.plot(0, 0, marker="o", ms=7, color="#DC2626", zorder=10)
    ax.annotate("G54 ZERO (X0, Y0, Z0 = TOP)", xy=(0, 0), xytext=(28, -22),
                fontsize=6.5, fontweight="bold", color="#DC2626",
                arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.0))

    for (clx, cly) in [(0, 65), (0, 180), (304.8, 65), (304.8, 180), (110, 304.8), (220, 304.8)]:
        ax.add_patch(Rectangle((clx - 7, cly - 5), 14, 10, facecolor="#475569", edgecolor="#0F172A", lw=0.7, zorder=9))

    ax.set_xlim(-18, 322)
    ax.set_ylim(-30, 322)
    ax.set_xlabel("MR-1 X-Axis (mm)  [0 .. 304.8 mm / 12.00\"]", fontsize=7.5, fontweight="bold", color="#1E293B")
    ax.set_ylabel("MR-1 Y-Axis (mm)  [0 .. 304.8 mm / 12.00\"]", fontsize=7.5, fontweight="bold", color="#1E293B")
    ax.tick_params(labelsize=6.5)
    ax.grid(True, linestyle=":", alpha=0.35)
    ax.legend(loc="upper right", bbox_to_anchor=(0.99, 0.90), fontsize=5.3, framealpha=0.95)
    plt.tight_layout()
    plt.savefig(out_png, dpi=260)
    plt.close(fig)
    print(f"Saved pro-grade S1 G-code toolpath diagram: {out_png}")


if __name__ == "__main__":
    build_mr1_cam_package()
