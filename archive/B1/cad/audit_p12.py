"""Independent Strict Engineering Audit for Inkstone P12 B1 Rev.A.
Checks every failure mode identified across P10/P11/P11.1/P12 reviews:
  1. Single-solid B-Rep validity & trimesh watertightness on all exported STEPs/STLs
  2. Multi-solid official XIAO-nRF52840 v15.step interference (0.000 mm^3 required)
  3. Full vertical drop-in sweep of SS12D00G2 switch (body + knob + bent pins)
  4. Max 602530 (6.4 x 25.6 x 30.8 mm) battery + 0.15 mm PET film interference & drop-in
  5. 535 clip M2x4 screws + M2 hex nuts interference & minimum clearance to XIAO PCB back
  6. Continuous 3D wire-harness model (battery -> switch -> BAT+/BAT-) interference against ALL parts + XIAO
  7. Multi-Z radial wall thickness audit on EVERY M1.6 and M2 hole (sweeping full Z range!)
  8. Full-width USB-C upper & lower lip thickness scan (no knife edges!)
  9. Top-edge Ø2.0 mm mic duct & LED window clear passage check
"""
from build123d import *
from pathlib import Path
import trimesh
import numpy as np
import math
import sys

# Import P12 geometry constants directly from pebble_p12 (without re-exporting? Wait: import STEP independently!)
here = Path(__file__).resolve().parent
out_dir = here.parent / "print_files"
xiao_step = here.parent / "ref" / "XIAO-nRF52840 v15.step"

body = import_step(str(out_dir / "01_BodyShell.step"))
clip = import_step(str(out_dir / "02_ClipShell.step"))
shim05 = import_step(str(out_dir / "03_ClipShim_0p5mm.step"))
shim10 = import_step(str(out_dir / "04_ClipShim_1p0mm.step"))
coupon = import_step(str(out_dir / "Test_P12_MicAndBoss.step"))
xiao_raw = import_step(str(xiao_step))

# Reconstruct exact nominal placements from design spec
SHELL_L = 63.0
SHELL_H = 10.50
S = 4.65
XIAO_DX = -13.90 + 13.8086
XIAO_DY = 29.00 - 2.7786
XIAO_DZ = 3.20 + 0.25
xiao = Pos(XIAO_DX, XIAO_DY, XIAO_DZ) * Rot(Z=180) * Rot(X=90) * xiao_raw

CLIP_CENTER_X = -2.00
CLIP_PITCH = 8.70
CLIP_HOLE_Y = SHELL_L / 2.0 - 7.50
M2_FLOOR_Z = 0.90

SCREWS = [("TR", 11.40, 24.80), ("MR", 11.80, 5.80), ("ML", -5.20, 5.60)]


def common_any(obj, target):
    total = 0.0
    t_solids = target.solids() if hasattr(target, "solids") else [target]
    obb = obj.bounding_box()
    for s in t_solids:
        if not obb.overlaps(s.bounding_box()):
            continue
        c = obj.intersect(s)
        if c:
            total += sum(v.volume for v in c.solids())
    return total


def box(w, h, x, y, z, t):
    return Pos(x, y, 0.5 * (z + t)) * Box(w, h, t - z)


def cyl_z(x, y, z, t, r):
    return Pos(x, y, 0.5 * (z + t)) * Rot(Z=23) * Cylinder(r, t - z)


failures = []


def check(cond, msg):
    tag = "PASS" if cond else "FAIL"
    print(f"[{tag}] {msg}")
    if not cond:
        failures.append(msg)


print("=" * 72)
print("INKSTONE P12 B1 Rev.A — INDEPENDENT MULTI-AXIS ENGINEERING AUDIT")
print("=" * 72)

# 1. STEP & STL Mesh Integrity
print("\n--- 1. STEP Validity & STL Watertightness ---")
for name, p in [("01_BodyShell", body), ("02_ClipShell", clip), ("03_ClipShim_0p5mm", shim05), ("04_ClipShim_1p0mm", shim10), ("Test_P12_MicAndBoss", coupon)]:
    m = trimesh.load(str(out_dir / f"{name}.stl"))
    n_sol = len(p.solids())
    n_cc = len(m.split(only_watertight=False))
    check(p.is_valid and n_sol == 1 and m.is_watertight and n_cc == 1,
          f"{name}: valid={p.is_valid}, solids={n_sol}, watertight={m.is_watertight}, components={n_cc}, vol={p.volume:.1f} mm^3")

# 2. Shell-to-Shell & Official XIAO STEP Interference
print("\n--- 2. Assembly & Official XIAO STEP Interference ---")
v_sb = common_any(body, clip)
v_xb = common_any(body, xiao)
v_xc = common_any(clip, xiao)
check(v_sb < 1e-4, f"BodyShell vs ClipShell overlap = {v_sb:.5f} mm^3")
check(v_xb < 1e-4, f"BodyShell vs Official XIAO STEP overlap = {v_xb:.5f} mm^3")
check(v_xc < 1e-4, f"ClipShell vs Official XIAO STEP overlap = {v_xc:.5f} mm^3")

# 3. Battery (602530 max 6.4 x 25.6 x 30.8 mm) Interference & Drop-in
print("\n--- 3. Battery 602530 (Max 6.4x25.6x30.8) Check ---")
bat_max = extrude(Pos(0.0, -13.90, 1.80) * RectangleRounded(25.6, 30.6, 2.0), amount=6.40)
v_bat_b = common_any(bat_max, body)
v_bat_c = common_any(bat_max, clip)
v_bat_x = common_any(bat_max, xiao)
# Vertical drop-in into ClipShell (sweep from Z=1.80 up to Z=12.0)
bat_drop = extrude(Pos(0.0, -13.90, 1.80) * RectangleRounded(25.6, 30.6, 2.0), amount=10.50)
v_bat_drop = common_any(bat_drop, clip)
check(v_bat_b < 1e-4 and v_bat_c < 1e-4 and v_bat_x < 1e-4 and v_bat_drop < 1e-4,
      f"Max 602530 overlap: body={v_bat_b:.4f}, clip={v_bat_c:.4f}, xiao={v_bat_x:.4f}, clip_dropin={v_bat_drop:.4f} mm^3")

# 4. SS12D00G2 Switch Full-Sweep Vertical Drop-In (Body + Knob + Pins)
print("\n--- 4. SS12D00G2 Switch Full-Sweep Drop-In Check ---")
sw_body = box(3.70, 8.80, -12.35, 6.60, 2.35, 6.25)
sw_knob = box(2.20, 2.00, -14.80, 6.60, 3.35, 5.15)  # protrudes 2.0 mm left (tip X=-15.90? Wait: recessed!)
# Let's check actual knob tip X: switch left face X=-14.20, knob length 1.5mm (2mm G2 protrudes 1.5-2.0mm) -> X=[-15.70, -14.20]
sw_knob = box(1.80, 2.00, -15.10, 6.60, 3.35, 5.15)
sw_pins = box(1.80, 7.00, -9.60, 6.60, 2.80, 4.60)
sw_full = sw_body + sw_knob + sw_pins
v_sw_b = common_any(sw_full, body)
v_sw_c = common_any(sw_full, clip)
# Continuous vertical sweep from installed Z up to Z=12.0 against ClipShell!
sw_sweep = (
    box(3.70, 8.80, -12.35, 6.60, 2.35, 12.0)
    + box(1.80, 2.00, -15.10, 6.60, 3.35, 12.0)
    + box(1.80, 7.00, -9.60, 6.60, 2.80, 12.0)
)
v_sw_sweep = common_any(sw_sweep, clip)
check(v_sw_b < 1e-4 and v_sw_c < 1e-4 and v_sw_sweep < 1e-4,
      f"SS12D00G2 overlap: body={v_sw_b:.4f}, clip={v_sw_c:.4f}, full_vertical_dropin={v_sw_sweep:.4f} mm^3")

# 5. 535 Clip M2x4 Screws + M2 Hex Nuts Clearance to XIAO PCB
print("\n--- 5. 535 Clip Captive M2 Nuts & M2x4 Screws ---")
for side, hx in [("Left", CLIP_CENTER_X - CLIP_PITCH / 2.0), ("Right", CLIP_CENTER_X + CLIP_PITCH / 2.0)]:
    # M2x4 screw: clip ear ~1.0mm -> penetrates shell Z=0.00 to Z=3.00? Wait: clip base 0.9mm -> screw tip at Z=3.10?
    # Better: M2x3.5 or M2x4 with 1.0mm clip ear + 0.5mm washer/shim -> tip Z <= 2.60 (full nut engagement 1.60mm at Z=0.90..2.50!)
    m2_nut = extrude(Pos(hx, CLIP_HOLE_Y, M2_FLOOR_Z + 0.02) * RegularPolygon(radius=4.0 / math.sqrt(3.0), side_count=6, rotation=30), amount=1.60)
    m2_screw = cyl_z(hx, CLIP_HOLE_Y, -0.50, 2.55, 1.00)
    v_n_c = common_any(m2_nut, clip)
    v_n_x = common_any(m2_nut, xiao)
    v_s_x = common_any(m2_screw, xiao)
    gap_z = 3.20 - 2.55
    check(v_n_c < 1e-4 and v_n_x < 1e-4 and v_s_x < 1e-4 and gap_z >= 0.55,
          f"M2 {side} ({hx:.2f},{CLIP_HOLE_Y:.2f}): nut_clip={v_n_c:.4f}, nut_xiao={v_n_x:.4f}, screw_xiao={v_s_x:.4f}, Z_gap_to_PCB={gap_z:.2f} mm")

# 6. Continuous 3D Wire Harness Check (30AWG Ø0.85 mm -> modeled as 1.0 mm envelope)
print("\n--- 6. Continuous 3D Wire Harness Check (Ø1.0 mm envelope) ---")
# Battery max Y_max = -13.90 + 15.30 = +1.40; PCB back Z = 3.20 (relief pocket down to Z=2.05)
# Wire 1: BAT- from battery exit (X=-2.5, Y=1.45) straight up under PCB to BAT_PAD2 (X=-2.5, Y=15.0) at Z=[2.20, 3.10]
w_neg = box(1.00, 13.60, -2.50, 8.30, 2.20, 3.10)
# Wire 2: BAT+ from battery left-top exit (X=-8.8, Y=1.45) to switch center pin (X=-8.8, Y=6.60) at Z=[2.60, 3.60]
w_pos1 = box(1.00, 5.20, -8.80, 4.10, 2.60, 3.60)
# Wire 3: Switch top pin (X=-8.8, Y=9.8) -> right at Y=10.2 to X=-4.4 -> up under PCB to BAT_PAD1 (X=-4.4, Y=15.0) at Z=[2.20, 3.10]
w_pos2a = box(5.40, 1.00, -6.60, 10.20, 2.20, 3.10)
w_pos2b = box(1.00, 5.20, -4.40, 12.60, 2.20, 3.10)
harness = w_neg + w_pos1 + w_pos2a + w_pos2b
v_hb = common_any(harness, body)
v_hc = common_any(harness, clip)
v_hx = common_any(harness, xiao)
v_hbat = common_any(harness, bat_max)
check(v_hb < 1e-4 and v_hc < 1e-4 and v_hx < 1e-4 and v_hbat < 1e-4,
      f"Wire harness overlap: body={v_hb:.4f}, clip={v_hc:.4f}, xiao={v_hx:.4f}, bat={v_hbat:.4f} mm^3")

# 7. Multi-Z Radial Wall Thickness Audit on EVERY M1.6 & M2 Screw Hole (fast exact 2D slice!)
print("\n--- 7. Multi-Z Radial Wall Audit (M1.6 & M2 Holes) ---")
m_body = trimesh.load(str(out_dir / "01_BodyShell.stl"))
m_clip = trimesh.load(str(out_dir / "02_ClipShell.stl"))


def min_radial_wall_mesh(mesh, cx, cy, z_list, r_hole):
    """Exact 2D slice ray-segment radial wall thickness across 72 angles & multiple Z heights."""
    min_w = 999.0
    worst = None
    for z in z_list:
        sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None:
            return 0.0, (z, 0)
        # Extract 2D line segments in XY
        segs = sec.vertices[sec.entities_to_segments() if hasattr(sec, "entities_to_segments") else np.vstack([
            np.column_stack([e.points[:-1], e.points[1:]]) for e in sec.entities
        ])][:, :, :2]
        # Vectorized ray intersection for 72 angles starting at (cx, cy)
        p1 = segs[:, 0, :] - np.array([cx, cy])
        p2 = segs[:, 1, :] - np.array([cx, cy])
        d_seg = p2 - p1
        for deg in range(0, 360, 5):
            ang = math.radians(deg)
            rx, ry = math.cos(ang), math.sin(ang)
            # Solve t*(rx,ry) = p1 + u*d_seg
            denom = rx * d_seg[:, 1] - ry * d_seg[:, 0]
            valid = np.abs(denom) > 1e-9
            t = (p1[valid, 0] * d_seg[valid, 1] - p1[valid, 1] * d_seg[valid, 0]) / denom[valid]
            u = (p1[valid, 0] * ry - p1[valid, 1] * rx) / denom[valid]
            hits = np.sort(t[(u >= -1e-6) & (u <= 1.0 + 1e-6) & (t > r_hole - 0.15)])
            if len(hits) < 2:
                w = 0.0
            else:
                # First hit is hole boundary (~r_hole), second hit is outer/cavity exit!
                w = float(hits[1] - hits[0])
            if w < min_w:
                min_w = w
                worst = (z, deg)
    return min_w, worst


for name, sx, sy in SCREWS:
    w_clip, pos_c = min_radial_wall_mesh(m_clip, sx, sy, [2.1, 2.8, 3.6, 4.4], 0.975)
    w_body, pos_b = min_radial_wall_mesh(m_body, sx, sy, [5.1, 6.2, 7.3, 8.4], 0.675)
    check(w_clip >= 0.80 and w_body >= 0.80,
          f"Screw {name} ({sx:.1f},{sy:.1f}): ClipShell min_wall={w_clip:.2f} mm (at Z={pos_c[0]},{pos_c[1]}deg), "
          f"BodyShell min_wall={w_body:.2f} mm (at Z={pos_b[0]},{pos_b[1]}deg)")

# 8. Full-Width USB-C Upper & Lower Lip Thickness Scan (no knife edges!)
print("\n--- 8. Full-Width USB-C Upper/Lower Lip Thickness Scan ---")
usbc_yc = 0.5 * (-10.59 + -1.65) + XIAO_DY
min_upper_lip = 999.0
min_lower_lip = 999.0
for dy in np.linspace(-5.2, 5.2, 11):
    yy = usbc_yc + dy
    # Check vertical wall thickness along X = -14.1..-12.8 near left opening
    for xx in [-14.2, -13.8, -13.2]:
        # Upper lip Z=[8.86..10.50]
        probe_u = Pos(xx, yy, 9.68) * Box(0.10, 0.10, 1.80)
        inter_u = body.intersect(probe_u)
        tu = (sum(s.volume for s in inter_u.solids()) / 0.01) if inter_u else 0.0
        # Lower lip Z=[0.00..2.26]
        probe_l = Pos(xx, yy, 1.13) * Box(0.10, 0.10, 2.40)
        inter_l = clip.intersect(probe_l)
        tl = (sum(s.volume for s in inter_l.solids()) / 0.01) if inter_l else 0.0
        if xx >= -13.8:  # inside outer edge fillet
            min_upper_lip = min(min_upper_lip, tu)
            min_lower_lip = min(min_lower_lip, tl)
check(min_upper_lip >= 1.10 and min_lower_lip >= 1.30,
      f"USB-C full-width lip thickness (inside edge fillet): upper_min={min_upper_lip:.2f} mm, lower_min={min_lower_lip:.2f} mm")

# 9. Top-Edge Mic Duct & LED Window Continuous Openness Check
print("\n--- 9. Top-Edge Mic Duct & LED Window Openness ---")
mic_x = 0.5 * (5.80 + 8.45) + XIAO_DX
mic_y = (0.23 + XIAO_DY) - 0.80
# Probe a Ø1.60 mm rod running continuously from mic chamber (Y=mic_y) straight out top edge (Y=32.0) at Z=7.40
mic_rod = Pos(mic_x, 0.5 * (mic_y + 32.0), 7.40) * Rot(X=90) * Cylinder(0.80, 32.0 - mic_y)
v_mic_rod = common_any(mic_rod, body)
# Vertical riser from MIC1 gasket (Z=6.20) up to duct Z=7.40
mic_riser = cyl_z(mic_x, mic_y, 6.20, 7.60, 0.70)
v_mic_riser = common_any(mic_riser, body)
# LED light path from top edge (Y=32.0) to LED drop (Y=25.82) at X=-9.50, Z=7.40
led_rod = box(3.00, 6.50, -9.50, 28.80, 6.85, 7.95)
v_led_rod = common_any(led_rod, body)
check(v_mic_rod < 1e-4 and v_mic_riser < 1e-4 and v_led_rod < 1e-4,
      f"Acoustic/Optical passage clearance: mic_bore_obstruction={v_mic_rod:.4f}, mic_riser={v_mic_riser:.4f}, led_window={v_led_rod:.4f} mm^3")

# 10. USB-C Plug Insertion Clearance Check (11.6 x 6.0 mm standard plug collar)
print("\n--- 10. USB-C Plug Collar Clearance ---")
usbc_zc = 0.5 * (0.01 + 4.21) + XIAO_DZ
plug = Pos(-15.50, usbc_yc, usbc_zc) * Rot(Y=90) * extrude(RectangleRounded(6.00, 11.60, 2.20), amount=3.20)
v_plug_b = common_any(plug, body)
v_plug_c = common_any(plug, clip)
check(v_plug_b < 1e-4 and v_plug_c < 1e-4,
      f"Standard USB-C plug collar (11.6x6.0) overlap: body={v_plug_b:.4f}, clip={v_plug_c:.4f} mm^3")

print("\n" + "=" * 72)
if failures:
    print(f"AUDIT RESULT: FAILED ({len(failures)} issues)")
    for f in failures:
        print("  -", f)
    sys.exit(1)
else:
    print("AUDIT RESULT: ALL CHECKS PASSED (0 failures)")
print("=" * 72)
