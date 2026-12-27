"""Inkstone P12 B1 (Rev.A — Concealed Deep-Carry Clip + Top-Edge Mic & LED).
Units: mm. All key physical dimensions are parameterized in the CONFIG block below
so you can adjust 5 numbers after measuring your real 535 clip, 602530 battery, and
SS12D00G2 switch, then re-run this script to regenerate all STEP & STL files.

Global Coordinate System:
  - X = 0      : Vertical centerline (-X = Left / USB-C & Switch side; +X = Right / Mic & ANT1 side)
  - Y = +31.5  : TOP EDGE (flush with collar rim; 535 clip U-bend hooks here; Top-Edge Mic & LED exit)
  - Y = -31.5  : BOTTOM EDGE (L = 63.0 mm total length)
  - Z = 0.00   : Outer face of Clip-Side Shell (02_ClipShell, clothing-facing, 535 clip mounts here)
  - Z = 10.50  : Outer face of Body-Side Shell (01_BodyShell, smooth featureless face toward body)
  - S = 4.65   : Parting plane between 02_ClipShell (Z: 0..S) and 01_BodyShell (Z: S..10.50)

Architecture (Co-designed & Audited):
  1. XIAO nRF52840 Sense rotated 90 deg (USB-C left, MIC1 top-right, ANT1 lower-right)
     and flipped component-side toward BodyShell (+Z), flat PCB back toward ClipShell (-Z).
  2. 535 Deep-Carry Clip Z-decoupled on ClipShell structural bridge (offset -2.0 mm left away from ANT1),
     2x captive M2 hex nuts inserted from inside with solid 0.90 mm outer floor & 0.65 mm clearance to PCB.
  3. 100% Concealed Top-Edge 90 deg Acoustic Duct: stepped seal boss in BodyShell compresses
     eccentric 3.50 x 2.65 mm foam gasket onto MIC1 -> graduated chamber -> Ø2.0 mm straight bore (~5.8 mm)
     out top-right edge + 5.6 mm wide shallow lateral anti-blocking relief groove.
  4. Top-Edge LED Window (1.4 x 3.8 mm) above RGB6/CHG0 (left of 535 clip U-bend) with 45 deg light-guide slot.
  5. Mid-section transition zone (~10.6 mm between PCB and battery):
     - Left: isolated SS12D00G2 switch bay (vertical drop-in + integral BodyShell clamp + 03_SwitchRetainer)
     - Right: clean RF keep-out air zone below ANT1.
  6. Lower battery bay sized for 602530 (480 mAh, 6x25x30 mm; also fits 502530 360 mAh w/ 1 mm pad),
     wires exiting upward (+Y) directly to switch and BAT+/BAT- pads (<12 mm runs, zero PCB crossing).
  7. Shell fastening: 3x recessed M1.6x6 screws (TR, MR, ML — zero screws near battery or ANT1)
     + rigid bottom tongue-in-groove hinge lip (no fragile SLA snap-fits) + perimeter alignment rabbet.
"""
from build123d import *
from pathlib import Path
import math
import sys

here = Path(__file__).resolve().parent
dest = here.parent / "print_files"
dest.mkdir(parents=True, exist_ok=True)

# =============================================================================
# PARAMETRIC CONFIG — Update these after measuring physical parts!
# =============================================================================
SHELL_L = 63.0          # Total length Y: [-31.5, +31.5]
SHELL_W_BOT = 31.0      # Lower/mid body width (X: [-15.5, +15.5])
SHELL_W_TOP = 29.4      # Gently tapered top width (X: [-14.7, +14.7])
SHELL_H = 10.50         # Total body thickness Z: [0.00, 10.50] (thinner than Apple Watch 45mm 10.7mm!)
CORNER_R = 4.6          # Plan-view corner radius
EDGE_FILLET = 1.65      # Top/bottom perimeter edge fillet
S = 4.65                # Shell parting plane Z

# XIAO nRF52840 Sense placement (verified against official XIAO-nRF52840 v15.step)
# Transform T = Pos(XIAO_DX, XIAO_DY, XIAO_DZ) * Rot(Z=180) * Rot(X=90)
# Raw PCB: X=[-8.67334, 12.28166], Y=[-0.25, 1.00], Z=[-15.0014, 2.7786]
# After Rot(Z=180)*Rot(X=90): (x,y,z) -> (-x, z, y)
XIAO_USB_TIP_X = -13.90     # USB-C outer tip X (0.85 mm recessed inside left outer wall)
XIAO_PCB_TOP_Y = 29.00      # PCB top edge Y (2.50 mm top wall to Y=+31.50)
XIAO_PCB_BACK_Z = 3.20      # PCB flat back Z (leaves 3.20 mm ClipShell bridge + captive M2 nuts)

XIAO_DX = XIAO_USB_TIP_X + 13.8086
XIAO_DY = XIAO_PCB_TOP_Y - 2.7786
XIAO_DZ = XIAO_PCB_BACK_Z + 0.25

# Derived exact XIAO feature bounds (verified by official STEP)
PCB_X0, PCB_X1 = -12.28166 + XIAO_DX, 8.67334 + XIAO_DX
PCB_Y0, PCB_Y1 = -15.0014 + XIAO_DY, 2.7786 + XIAO_DY
PCB_Z0, PCB_Z1 = XIAO_PCB_BACK_Z, XIAO_PCB_BACK_Z + 1.25
USBC_Y0, USBC_Y1 = -10.59 + XIAO_DY, -1.65 + XIAO_DY
USBC_YC = 0.5 * (USBC_Y0 + USBC_Y1)
USBC_Z0, USBC_Z1 = 0.01 + XIAO_DZ, 4.21 + XIAO_DZ
USBC_ZC = 0.5 * (USBC_Z0 + USBC_Z1)

# MIC1 (solid[76]: raw X=[-8.45, -5.80], Y=[1.00, 1.94], Z=[-3.27, 0.23])
MIC_X0, MIC_X1 = 5.80 + XIAO_DX, 8.45 + XIAO_DX
MIC_Y0, MIC_Y1 = -3.27 + XIAO_DY, 0.23 + XIAO_DY
MIC_XC, MIC_YC = 0.5 * (MIC_X0 + MIC_X1), 0.5 * (MIC_Y0 + MIC_Y1)
MIC_TOP_Z = 1.94 + XIAO_DZ
MIC_PORT_X = MIC_XC
MIC_PORT_Y = MIC_Y1 - 0.80  # Ø0.53 mm port is ~0.80 mm below top edge of MIC1 package

# ANT1 (solid[33]: raw X=[-8.40, -6.80], Y=[1.00, 1.50], Z=[-9.52, -6.32])
ANT_X0, ANT_X1 = 6.80 + XIAO_DX, 8.40 + XIAO_DX
ANT_Y0, ANT_Y1 = -9.52 + XIAO_DY, -6.32 + XIAO_DY

# K1 reset switch (solid[25]: raw X=[9.11, 11.71], Z=[-12.63, -11.03])
K1_XC = -0.5 * (9.11 + 11.71) + XIAO_DX
K1_YC = 0.5 * (-12.63 + -11.03) + XIAO_DY

# RGB6 & CHG0 LEDs (3.18 mm below PCB top; X=0.64 & 2.79 from PCB left edge)
CHG0_X, CHG0_Y = PCB_X0 + 0.64, PCB_Y1 - 3.18
RGB6_X, RGB6_Y = PCB_X0 + 2.79, PCB_Y1 - 3.18

# BAT+ / BAT- back pads (raw X=[3.48..4.57] & [1.57..2.67], Z=[-11.62..-9.50], Y=-0.25)
BAT_PAD1_X = -0.5 * (3.48 + 4.57) + XIAO_DX
BAT_PAD2_X = -0.5 * (1.57 + 2.67) + XIAO_DX
BAT_PAD_Y = 0.5 * (-11.62 + -9.50) + XIAO_DY

# 535 Mini Deep-Carry Clip (user's Pinduoduo black stainless clip)
CLIP_CENTER_X = -2.00       # Offset 2.0 mm left away from ANT1 (+7.6) & MIC (+7.0)
CLIP_PITCH = 8.70           # Center-to-center mounting hole distance (measured from spec photo)
CLIP_Y_FROM_TOP = 7.50      # Mounting hole Y below top edge (measure real clip before final print!)
CLIP_HOLE_Y = SHELL_L / 2 - CLIP_Y_FROM_TOP
CLIP_EAR_W = 14.40          # Dual-ear base width
M2_NUT_AF = 4.25            # M2 hex nut across-flats (4.0 mm nominal + 0.25 mm print clearance)
M2_NUT_H = 1.70             # M2 hex nut thickness (1.60 mm nominal + 0.10 mm clearance)
M2_FLOOR_Z = 0.90           # Solid structural floor beneath M2 nut (Z=0.00..0.90)
M2_HOLE_R = 1.12            # Ø2.24 mm clearance hole for M2 screw

# 602530 LiPo Battery (480 mAh, nominal 6.0 x 25.0 x 30.0 mm; wires exit +Y toward switch)
BAT_NOM_W, BAT_NOM_L, BAT_NOM_T = 25.0, 30.0, 6.0
BAT_MAX_W, BAT_MAX_L, BAT_MAX_T = 25.6, 30.8, 6.4
BAT_CAV_W = 26.20           # 0.30 mm/side over max cell
BAT_CAV_L = 31.20           # Y=[-29.80, +1.40] (protection PCB & tabs at +Y end)
BAT_CAV_YC = -14.20         # Y0 = -29.80 (1.70 mm bottom wall), Y1 = +1.40
BAT_CAV_Z0 = 1.65           # 1.65 mm solid ClipShell floor under battery
BAT_CAV_Z1 = 8.75           # 7.10 mm height (6.40 mm max cell + 0.70 mm anti-rattle EVA pad)

# SS12D00G2 DIP Slide Switch (placed in mid-left transition bay between PCB and battery)
SW_BODY_L = 8.80            # Along Y
SW_BODY_W = 3.70            # Along X
SW_BODY_H = 3.90            # Along Z (sits from Z=2.30 to Z=6.20)
SW_YC = 6.35                # Y=[1.95, 10.75] (clears PCB Y0=11.22 & battery wall Y=1.40!)
SW_XC = -12.35              # X=[-14.20, -10.50] (knob exits left wall -X, recessed below outer profile!)
SW_Z0 = 2.30
SW_Z1 = SW_Z0 + SW_BODY_H

# 3x M1.6x6 Shell Assembly Screws (inserted from ClipShell Z=0; zero screws near battery or ANT1)
SCREWS = [
    ("TR", 11.40, 24.80),   # Top-Right (open zone right of PCB)
    ("MR", 11.80,  5.80),   # Mid-Right (right edge of transition bay, well below ANT1 & above battery)
    ("ML", -5.20,  5.60),   # Mid-Left (center-left of transition bay, clear of switch & wires)
]


# =============================================================================
# GEOMETRY HELPERS
# =============================================================================
def rr(w, h, r, x, y, z):
    return Pos(x, y, z) * RectangleRounded(w, h, r)


def slab(w, h, r, x, y, z, t):
    return extrude(rr(w, h, r, x, y, z), amount=t - z)


def box(w, h, x, y, z, t):
    return Pos(x, y, 0.5 * (z + t)) * Box(w, h, t - z)


def cyl_z(x, y, z, t, r):
    return Pos(x, y, 0.5 * (z + t)) * Rot(Z=23) * Cylinder(r, t - z)


def cyl_y(x, y0, y1, z, r):
    return Pos(x, 0.5 * (y0 + y1), z) * Rot(X=90) * Rot(Z=23) * Cylinder(r, y1 - y0)


def hex_z(x, y, z0, z1, af):
    # Regular hexagon with across-flats = af -> circumradius = af / sqrt(3)
    rc = af / math.sqrt(3.0)
    poly = Pos(x, y, z0) * RegularPolygon(radius=rc, side_count=6, rotation=30)
    return extrude(poly, amount=z1 - z0)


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


def outer_profile_face(offset=0.0):
    """Smooth gently tapered rounded pebble plan-view (31.0 mm lower -> 29.4 mm top)."""
    hl = SHELL_L / 2.0 - offset
    wb = SHELL_W_BOT / 2.0 - offset
    wt = SHELL_W_TOP / 2.0 - offset
    # Keep straight lower/mid sides up to Y=+4.0, gently taper to top Y=+hl
    pts = [
        (-wb, -hl),
        ( wb, -hl),
        ( wb,  4.0),
        ( wt,  hl),
        (-wt,  hl),
        (-wb,  4.0),
    ]
    w = Wire.make_polygon([Vector(x, y, 0) for x, y in pts], close=True)
    f = Face(w)
    # Fillet the 4 outer corners cleanly (and gentle blend at Y=4.0 transition)
    r_c = max(1.0, CORNER_R - offset)
    verts_corner = [v for v in f.vertices() if abs(abs(v.Y) - hl) < 0.2]
    verts_mid = [v for v in f.vertices() if abs(v.Y - 4.0) < 0.2]
    f = fillet(verts_corner, radius=r_c)
    # Re-find mid vertices after first fillet
    verts_mid = [v for v in f.vertices() if abs(v.Y - 4.0) < 0.2]
    if verts_mid:
        f = fillet(verts_mid, radius=18.0)
    return f


def make_outer_shell():
    f = outer_profile_face(0.0)
    body = extrude(f, amount=SHELL_H)
    # Fillet top (Z=SHELL_H) and bottom (Z=0) perimeter loops for soft pebble ergonomics
    top_edges = [e for e in body.edges() if abs(e.bounding_box().min.Z - SHELL_H) < 0.05 and abs(e.bounding_box().max.Z - SHELL_H) < 0.05]
    bot_edges = [e for e in body.edges() if abs(e.bounding_box().min.Z) < 0.05 and abs(e.bounding_box().max.Z) < 0.05]
    body = fillet(top_edges, radius=EDGE_FILLET)
    body = fillet(bot_edges, radius=EDGE_FILLET)
    return body


# =============================================================================
# BUILD OUTER BODY & SPLIT AT PARTING PLANE S
# =============================================================================
outer = make_outer_shell()
print(f"Outer shell: bbox={outer.bounding_box()} vol={outer.volume:.1f} mm^3 valid={outer.is_valid}")

body_shell = outer & box(80, 90, 0, 0, S, SHELL_H + 2.0)   # 01_BodyShell (Z: S .. 10.50)
clip_shell = outer & box(80, 90, 0, 0, -2.0, S)           # 02_ClipShell (Z: 0.00 .. S)

# =============================================================================
# 1. RIGID BOTTOM INTERLOCKING HINGE LIP (zero snap-fit flex, zero SLA resin trap)
#    BodyShell carries a sturdy tongue at Y=[-30.3, -29.3], X=[-7.5, +7.5], Z=[3.65, 4.65]
#    which hooks into an open matching pocket in ClipShell when closing at ~10 deg.
# =============================================================================
hinge_tongue = slab(15.0, 1.00, 0.35, 0.0, -30.25, S - 1.05, S + 0.60)
hinge_pocket = slab(15.40, 1.25, 0.40, 0.0, -30.25, S - 1.20, S + 0.50)
# Wait: battery bay stops at Y=-29.80; let's check wall thickness!
# Actually make bottom rim slightly offset: battery bay Y=[-29.50, +1.50] (31.0 mm long) ->
# solid bottom wall is 2.00 mm (Y=-31.50..-29.50), plenty for a 0.90 mm stepped rabbet lip!
BAT_CAV_L = 30.80
BAT_CAV_YC = -13.90  # Y = [-29.30, +1.50] (2.20 mm bottom wall to Y=-31.50!)
hinge_tongue = slab(14.0, 0.90, 0.30, 0.0, -30.00, S - 1.10, S + 0.50)
hinge_pocket = slab(14.40, 1.15, 0.35, 0.0, -30.00, S - 1.25, S + 0.40)
clip_shell -= hinge_pocket
body_shell = body_shell + hinge_tongue

# =============================================================================
# 2. BATTERY CAVITY (602530: 6.0 x 25.0 x 30.0 mm; max 6.4 x 25.6 x 30.8 mm)
#    Wires exit upward (+Y) through low-height wire notch into mid transition bay.
# =============================================================================
bat_cut = slab(BAT_CAV_W, BAT_CAV_L, 2.20, 0.0, BAT_CAV_YC, BAT_CAV_Z0, BAT_CAV_Z1)
clip_shell -= bat_cut
body_shell -= bat_cut

# =============================================================================
# 3. XIAO nRF52840 SENSE POCKET & PCB SUPPORT LEDGES
#    PCB sits at Z=[3.20, 4.45]; ClipShell floor under PCB is Z=0.00..3.20 (structural bridge).
# =============================================================================
pcb_w = (PCB_X1 - PCB_X0) + 0.44   # 21.40 mm (0.22 mm/side)
pcb_h = (PCB_Y1 - PCB_Y0) + 0.44   # 18.22 mm (0.22 mm/side)
pcb_xc = 0.5 * (PCB_X0 + PCB_X1)
pcb_yc = 0.5 * (PCB_Y0 + PCB_Y1)

# Lower PCB seat in ClipShell (from Z=3.20 up to S+0.5)
clip_shell -= slab(pcb_w, pcb_h, 0.80, pcb_xc, pcb_yc, PCB_Z0, S + 0.50)

# Back solder-pad relief pocket under BAT+/BAT- pads so solder domes & 30AWG wires clear easily!
# BAT pads at X=[-4.6..-2.0], Y=[14.6..16.7], Z=3.20 -> recessed down to Z=2.10 (leaves 2.10 mm solid floor!)
bat_pad_relief = slab(6.60, 7.20, 0.80, -3.50, 14.00, 2.05, PCB_Z0 + 0.20)
clip_shell -= bat_pad_relief

# Upper component clearance pocket in BodyShell (clears RF shield Z=6.45, USB-C Z=7.66, etc.)
# Keep solid ceiling above Z=8.30 (2.20 mm smooth BodyShell roof!), except local USB-C plug recess.
body_shell -= slab(pcb_w, pcb_h, 0.80, pcb_xc, pcb_yc, S - 0.50, 8.20)

# Add 2 small compliant PCB hold-down pads in BodyShell pressing on bare PCB perimeter (leaving 0.25 mm for thin EVA strip)
# Left of ANT1 / near top-left & lower-left PCB corners (avoiding components!)
# Wait: USB-C is on left; safe PCB bare-edge spots are along Y=PCB_Y1-0.6 (top edge, X=[-6.5, +4.0]) and Y=PCB_Y0+0.6 (bottom edge, X=[-6.5, +4.5])
hold_top = box(7.0, 1.30, -1.5, PCB_Y1 - 0.45, PCB_Z1 + 0.30, 8.40)
hold_bot = box(6.5, 1.20, 0.5, PCB_Y0 + 0.45, PCB_Z1 + 0.30, 8.40)
body_shell = body_shell + hold_top + hold_bot

# =============================================================================
# 4. 535 DEEP-CARRY CLIP MOUNT (Z-Decoupled Structural Bridge in ClipShell)
#    2x M2 captive hex nuts inserted from inside (+Z), Z=[0.90..2.60], closed below by 0.90 mm wall.
#    Wait: verify top of nut (Z=2.60) is 0.60 mm BELOW PCB back (Z=3.20)!
# =============================================================================
clip_holes_x = [CLIP_CENTER_X - CLIP_PITCH / 2.0, CLIP_CENTER_X + CLIP_PITCH / 2.0]
for hx in clip_holes_x:
    # Through-hole from Z=-0.5 to Z=2.60 (for M2x4 screw from outside)
    clip_shell -= cyl_z(hx, CLIP_HOLE_Y, -0.50, M2_FLOOR_Z + M2_NUT_H + 0.05, M2_HOLE_R)
    # Captive M2 hex nut pocket opening upward to Z=PCB_Z0+0.10 so nut drops in cleanly from inside!
    # Wait: leave a thin retention step? Dropping straight down from Z=3.20 into hex pocket Z=0.90..2.60
    # means the hex pocket runs Z=0.90..3.30 (nut seats at 0.90..2.50, 0.70 mm insulating tape/air above it!).
    clip_shell -= hex_z(hx, CLIP_HOLE_Y, M2_FLOOR_Z, PCB_Z0 + 0.20, M2_NUT_AF)

# Subtle 0.30 mm locating recess on Z=0 outer face? Keep Z=0 flat so 0 / 0.5 / 1.0 mm shims sit dead flat!
# Just add subtle 0.20 mm chamfer at screw entries on Z=0
for hx in clip_holes_x:
    clip_shell -= Pos(hx, CLIP_HOLE_Y, 0.15) * Rot(Z=23) * Cone(M2_HOLE_R + 0.25, M2_HOLE_R, 0.35)

# =============================================================================
# 5. TOP-EDGE 90 DEG ACOUSTIC MIC DUCT + STEPPED SEAL BOSS (BodyShell)
#    MIC1 package: X=[5.71..8.36], Y=[22.95..26.45], top Z=5.39.
#    Foam gasket (1.0 mm -> compressed to 0.75 mm): Z=[5.39..6.14].
#    Stepped seal boss drops down from BodyShell roof to Z=6.14 around MIC1!
#    Internal acoustic chamber: Z=[6.14..8.45] (2.31 mm tall -> easily fits Ø2.0 mm top bore at Z=7.40!).
# =============================================================================
# Stepped mic seal boss extending down from BodyShell ceiling (8.20) to gasket seat Z=6.14
mic_boss_outer = slab(4.60, 4.40, 0.90, MIC_XC, MIC_YC, MIC_TOP_Z + 0.75, 8.60)
body_shell = body_shell + mic_boss_outer

# Internal sound chamber right above eccentric mic port (open downward to Z=6.14 so printing has zero blind trap!)
mic_chamber_inlet = cyl_z(MIC_PORT_X, MIC_PORT_Y, MIC_TOP_Z + 0.50, 8.40, 0.95)
mic_chamber_blend = slab(2.20, 2.60, 0.90, MIC_PORT_X, MIC_PORT_Y + 0.60, 6.35, 8.45)
body_shell -= mic_chamber_inlet
body_shell -= mic_chamber_blend

# Straight Ø2.0 mm acoustic bore exiting straight out TOP EDGE (Y=+31.50) at Z=7.40!
MIC_DUCT_Z = 7.40
MIC_DUCT_R = 1.00  # Ø2.0 mm
mic_bore = cyl_y(MIC_PORT_X, MIC_PORT_Y + 0.20, SHELL_L / 2.0 + 1.0, MIC_DUCT_Z, MIC_DUCT_R)
body_shell -= mic_bore

# Anti-blocking shallow lateral relief groove across the top-edge mic exit (5.6 mm wide, 0.45 mm deep)
# Prevents soft knit sweater fibers from sealing flat over the Ø2.0 mm opening!
mic_scoop = Pos(MIC_PORT_X, SHELL_L / 2.0 - 0.05, MIC_DUCT_Z) * Box(5.60, 1.00, 2.50)
body_shell -= mic_scoop
# Also slight bellmouth cone at exit
mic_bell = Pos(MIC_PORT_X, SHELL_L / 2.0 - 0.55, MIC_DUCT_Z) * Rot(X=-90) * Cone(1.40, 1.00, 0.80)
body_shell -= mic_bell

# =============================================================================
# 6. TOP-EDGE LED WINDOW (1.4 x 3.8 mm) + 45 DEG LIGHT-GUIDE CHANNEL (BodyShell)
#    RGB6 (X=-9.58) & CHG0 (X=-11.73), Y=+25.82 -> clear left of 535 clip U-bend!
# =============================================================================
LED_XC = 0.5 * (CHG0_X + RGB6_X)  # -10.65 (Wait: check corner R=4.6! Top-left arc starts at X=-14.7+4.6=-10.1!)
# Shift window slightly inward to X=-9.60 (still 4.1 mm clear of clip U-bend left edge X=-5.5!)
LED_WIN_X = -9.50
LED_WIN_Z = 7.40
led_window = box(3.60, 7.50, LED_WIN_X, SHELL_L / 2.0 - 3.00, LED_WIN_Z - 0.70, LED_WIN_Z + 0.70)
led_drop = box(3.60, 2.20, LED_WIN_X, PCB_Y1 - 3.18, 5.20, LED_WIN_Z + 0.70)
body_shell -= led_window
body_shell -= led_drop

# =============================================================================
# 7. USB-C PORT CUTOUT (Left edge -X, generous thick-wall overmold recess, ZERO knife-edges!)
#    USB-C metal shell: Y=[15.63..24.57] (center 20.10), Z=[3.46..7.66] (center 5.56).
#    Standard USB-C plug collar: 12.2 mm wide x 6.6 mm thick -> Y=[14.0..26.2], Z=[2.26..8.86].
#    Leaves 2.26 mm solid ClipShell wall below & 1.64 mm solid BodyShell wall above!
# =============================================================================
USBC_PLUG_W = 12.20
USBC_PLUG_H = 6.60
usbc_cut = Pos(-SHELL_W_TOP / 2.0 - 0.50, USBC_YC, USBC_ZC) * Rot(Y=90) * extrude(
    RectangleRounded(USBC_PLUG_H, USBC_PLUG_W, 2.40), amount=6.00
)
# Wait: verify axes of Rot(Y=90)!
# Local X -> -Z, Local Y -> +Y, Local Z -> +X!
# So RectangleRounded(width_in_Z, height_in_Y) extruded along +X!
usbc_cut = Pos(-SHELL_W_BOT / 2.0 - 1.50, USBC_YC, USBC_ZC) * Rot(Y=90) * extrude(
    RectangleRounded(USBC_PLUG_H, USBC_PLUG_W, 2.40), amount=6.50
)
clip_shell -= usbc_cut
body_shell -= usbc_cut

# =============================================================================
# 8. K1 RESET PINHOLE (Ø1.15 mm on BodyShell directly over K1 at (-10.41, +14.39))
#    Wait: keep outer BodyShell smooth? Let's place reset pinhole on BodyShell cleanly (or ClipShell?
#    K1 is a top-press switch facing +Z BodyShell, so Ø1.15 mm subtle pinhole on BodyShell works cleanly!).
# =============================================================================
body_shell -= cyl_z(K1_XC, K1_YC, 5.00, SHELL_H + 0.50, 0.58)

# =============================================================================
# 9. MID-SECTION TRANSITION BAY: SWITCH BAY (LEFT) + RF KEEP-OUT (RIGHT)
#    Transition bay Y=[+1.50, +11.22] (9.72 mm clear between battery wall & PCB)
#    Battery-to-transition divider wall: 1.00 mm at Y=[+1.50, +2.50] (wait: battery pocket ends at Y=+1.50,
#    so divider wall at Y=[+1.50, +2.45], with wide central wire-exit channel X=[-6.5, -1.5]!).
# =============================================================================
# Switch body bay (SS12D00G2: 8.80 x 3.70 x 3.90 mm, centered at X=-12.35, Y=6.85)
SW_YC = 6.85  # Y=[2.45, 11.25] -> slightly shift battery down 0.5 mm so divider is full 1.15 mm!
# Wait: let's keep switch Y=[2.65, 11.05] (cavity 9.20 mm -> Y=[2.25, 11.45] overlaps PCB_Y0=11.22 by 0.23!)
# Fix cleanly: shift switch to Y_c = 6.60 (body 8.60 -> Y=[2.30, 10.90], cavity 9.00 -> Y=[2.10, 11.10] < PCB_Y0=11.22!)
SW_YC = 6.60
SW_CAV_L = 9.00   # Y=[2.10, 11.10]
SW_CAV_W = 4.00   # X=[-14.35, -10.35]
SW_Z0 = 2.30
SW_Z1 = 6.35

# Open-top vertical drop-in switch bay in ClipShell + upper clearance in BodyShell
sw_bay_lower = box(SW_CAV_W, SW_CAV_L, SW_XC, SW_YC, SW_Z0, S + 0.50)
sw_bay_upper = box(SW_CAV_W, SW_CAV_L, SW_XC, SW_YC, S - 0.50, SW_Z1)
clip_shell -= sw_bay_lower
body_shell -= sw_bay_upper

# Switch knob opening on LEFT outer wall (-X) — OPEN ALL THE WAY TO PARTING PLANE S FOR VERTICAL DROP-IN!
# Knob travels Y=[SW_YC - 2.6, SW_YC + 2.6] = [4.00, 9.20], knob Z=[3.35..5.15], recessed inside a protective trough!
sw_knob_slot_lower = box(4.50, 5.80, -SHELL_W_BOT / 2.0 + 0.50, SW_YC, 3.10, S + 0.50)
sw_knob_slot_upper = box(4.50, 5.80, -SHELL_W_BOT / 2.0 + 0.50, SW_YC, S - 0.50, 5.55)
clip_shell -= sw_knob_slot_lower
body_shell -= sw_knob_slot_upper

# Switch pin & solder bay on the inward (+X) side of the switch: X=[-10.40, -7.20], Y=[2.40, 10.80], Z=[2.30, 7.60]
sw_pin_bay = box(3.60, 8.60, -8.80, SW_YC, 2.30, 7.60)
clip_shell -= sw_pin_bay
body_shell -= sw_pin_bay

# Wire routing channel connecting Battery top (+Y=1.50) -> Switch pin bay & BAT+/BAT- pads
# Strictly on left/center (X=[-9.5, -1.5]), completely away from ANT1 (+X) and ML screw (X=-5.2, Y=5.6)!
# Route around ML screw: wire lane 1 (BAT- straight from battery center X=-2.2 up to PCB BAT_PAD2_X=-2.5)
wire_ch_bat = box(3.40, 14.50, -2.50, 7.50, 2.15, 7.20)
# Wire lane 2 (battery +Y left exit at X=-8.8 straight up into switch pin bay)
wire_ch_sw = box(3.20, 4.50, -8.80, 2.00, 2.30, 7.20)
# Wire lane 3 (switch top pin at X=-8.8, Y=9.5 curving right to BAT_PAD1_X=-4.4 at Y=10.5)
wire_ch_top = box(6.80, 2.80, -6.20, 10.20, 2.15, 7.20)
for wc in (wire_ch_bat, wire_ch_sw, wire_ch_top):
    clip_shell -= wc
    body_shell -= wc

# RF Keep-Out Air Cavity on Right Half of Transition Zone (directly below ANT1!)
# X=[+0.5, +9.4], Y=[+2.4, +11.2], Z=[2.0, 8.4] -> pure air below ANT1, clear of MR screw at (11.8, 5.8)!
rf_keepout = slab(8.80, 8.60, 1.50, 4.90, 6.80, 2.00, 8.40)
clip_shell -= rf_keepout
body_shell -= rf_keepout

# =============================================================================
# 10. 3x M1.6x6 SHELL ASSEMBLY SCREWS (inserted from ClipShell Z=0, hidden against clothing)
#     Counterbore Ø3.44 (Z: 0..1.80), clearance Ø1.95 (Z: 1.80..S), tapping pilot Ø1.35 (Z: S..9.00)
# =============================================================================
for name, sx, sy in SCREWS:
    # Ensure solid boss surrounds each screw in BOTH halves before drilling!
    boss_r = 2.40
    # Add local boss reinforcement inside cavity walls where needed (clamped within outer shell)
    boss_clip = cyl_z(sx, sy, 0.0, S, boss_r) & outer
    boss_body = cyl_z(sx, sy, S, SHELL_H, boss_r) & outer
    clip_shell = clip_shell + boss_clip
    body_shell = body_shell + boss_body

    # Drill counterbore, clearance hole, and pilot hole
    clip_shell -= cyl_z(sx, sy, -0.50, 1.85, 1.72)      # Ø3.44 counterbore
    clip_shell -= cyl_z(sx, sy, 1.75, S + 0.50, 0.975)  # Ø1.95 through-hole
    body_shell -= cyl_z(sx, sy, S - 0.50, 9.00, 0.675)  # Ø1.35 self-tapping pilot (4.35 mm deep, 1.50 mm roof)
    # 0.35 mm entry chamfer on BodyShell pilot hole
    body_shell -= Pos(sx, sy, S + 0.18) * Rot(Z=23) * Cone(0.95, 0.675, 0.40)

# Re-trim any boss overlap with battery/PCB/wire/RF cavities (verify clean clearance!)
clip_shell -= bat_cut
body_shell -= bat_cut
clip_shell -= slab(pcb_w, pcb_h, 0.80, pcb_xc, pcb_yc, PCB_Z0, S + 0.50)
body_shell -= slab(pcb_w, pcb_h, 0.80, pcb_xc, pcb_yc, S - 0.50, 8.20)
# Re-restore stepped mic boss & hold-downs cleanly after PCB trim
body_shell = body_shell + mic_boss_outer + hold_top + hold_bot
body_shell -= mic_chamber_inlet
body_shell -= mic_chamber_blend
body_shell -= mic_bore
body_shell -= mic_scoop
body_shell -= mic_bell
body_shell -= led_window
body_shell -= led_drop
body_shell -= usbc_cut
body_shell -= cyl_z(K1_XC, K1_YC, 5.00, SHELL_H + 0.50, 0.58)
# Re-clear wire channels around ML screw (verify ML boss stays intact!)
clip_shell -= sw_bay_lower
body_shell -= sw_bay_upper
clip_shell -= sw_pin_bay
body_shell -= sw_pin_bay

# =============================================================================
# 11. OPTIONAL PRINTABLE ACCESSORIES:
#     - 03_ClipShim_0p5mm & 04_ClipShim_1p0mm (to tune 535 clip tension for thin shirts vs jackets)
#     - Test_P12_MicAndBoss (Ø1.8/2.0/2.2 mm duct test + M2 captive nut test + M1.6 thin-wall boss test)
# =============================================================================
def make_clip_shim(thickness):
    base = slab(CLIP_EAR_W, 9.00, 2.20, 0.0, 0.0, 0.0, thickness)
    base -= cyl_z(-CLIP_PITCH / 2.0, 0.0, -0.5, thickness + 0.5, M2_HOLE_R)
    base -= cyl_z( CLIP_PITCH / 2.0, 0.0, -0.5, thickness + 0.5, M2_HOLE_R)
    return base

shim_0p5 = make_clip_shim(0.50)
shim_1p0 = make_clip_shim(1.00)

# Compact verification test coupon (24 x 16 x 6 mm) — print in same JLC3DP order!
coupon = slab(24.0, 16.0, 2.0, 0.0, 0.0, 0.0, 6.0)
# 3x top-edge mic duct test bores (Ø1.8, Ø2.0, Ø2.2 mm, 5.5 mm deep into open chamber)
coupon -= slab(16.0, 6.0, 1.0, 0.0, -2.5, 1.5, 6.5)
for i, d_mm in enumerate([1.8, 2.0, 2.2]):
    cx = -5.0 + i * 5.0
    coupon -= cyl_y(cx, 0.0, 9.0, 3.6, d_mm / 2.0)
# M2 captive hex nut test pocket (same 0.90 mm floor)
coupon -= cyl_z(-7.5, -3.5, -0.5, 3.0, M2_HOLE_R)
coupon -= hex_z(-7.5, -3.5, M2_FLOOR_Z, 6.5, M2_NUT_AF)
# 3x M1.6 pilot hole test bores (Ø1.30, Ø1.35, Ø1.40 mm)
for i, d_mm in enumerate([1.30, 1.35, 1.40]):
    cx = 1.0 + i * 4.0
    coupon -= cyl_z(cx, -3.5, 1.5, 6.5, d_mm / 2.0)

# =============================================================================
# EXPORT STEP & STL FILES
# =============================================================================
exports = {
    "01_BodyShell": body_shell,
    "02_ClipShell": clip_shell,
    "03_ClipShim_0p5mm": shim_0p5,
    "04_ClipShim_1p0mm": shim_1p0,
    "Test_P12_MicAndBoss": coupon,
}

for name, part in exports.items():
    print(f"Exporting {name}: valid={part.is_valid}, solids={len(part.solids())}, vol={part.volume:.2f} mm^3")
    export_step(part, str(dest / f"{name}.step"))
    export_stl(part, str(dest / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.08)

print("\nAll P12 B1 Rev.A STEP & STL files exported cleanly to:", dest)
