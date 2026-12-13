"""
LASTLINK Handheld Enclosure — Slim Revision (31.60 mm Total)
Architecture: Dual-Clear 3 mm Acrylic + 3D-Printed Perimeter Chassis + 14 mm Brass Standoffs
LiPo Placement: 103450 taped directly to PCB back (parallel to rear modules, not stacked)

Run with:
    pip install cadquery
    python build_lastlink_enclosure_slim.py

Outputs (all single-body manifold, units = mm):
    - chassis_midframe.step / .stl
    - front_acrylic_3mm.step
    - back_acrylic_3mm.step
    - button_keycap.step / .stl  (print 3x)
"""
import math
import cadquery as cq

# --- DATUM & COORDINATE CONVENTION ---
# XY Origin (0,0) = Bottom-Left corner of PCB (65.00 x 118.00, R=5.00)
# Z = 0.00 at Front Outer Face, +Z toward Back Outer Face
CX, CY = 32.50, 59.00
HOLES = [(5.00, 113.00), (60.00, 113.00), (5.00, 5.00), (60.00, 5.00)]  # H1..H4

# --- Z STACKUP (SLIM: 31.60 mm Total) ---
Z_FRONT_ACR   = 3.00    # 0.00 .. 3.00  (Front 3 mm Clear Cast Acrylic)
Z_FRONT_CAV   = 13.00   # 3.00 .. 13.00 (10.00 mm Front UI Cavity)
Z_PCB_BACK    = 14.60   # 13.00 .. 14.60 (1.60 mm FR-4 PCB)
Z_REAR_CAV    = 28.60   # 14.60 .. 28.60 (14.00 mm Rear Cavity: modules & 103450 LiPo side-by-side)
Z_TOTAL       = 31.60   # 28.60 .. 31.60 (Back 3 mm Clear Cast Acrylic)

# --- XY ENVELOPE ---
OUTER_W, OUTER_H, OUTER_R = 71.50, 124.50, 8.25   # 2.80 mm main wall, 2.20 mm bezel rim
CAV_W,   CAV_H,   CAV_R   = 65.90, 118.90, 5.45   # 0.45 mm PCB clearance per side
PKT_W,   PKT_H,   PKT_R   = 67.10, 120.10, 6.05   # 0.60 mm seating ledge, 0.20 mm acrylic clearance
ACR_W,   ACR_H,   ACR_R   = 66.70, 119.70, 5.85   # Nominal 3 mm acrylic plates

def rounded_rect_wp(w, h, r, z=0.0):
    return (
        cq.Workplane("XY")
        .workplane(offset=z)
        .center(CX, CY)
        .rect(w, h)
        .vertices()
        .fillet(r)
    )

# ==============================================================================
# PART 1: chassis_midframe (Print Front-Down, Z=0 on build plate — Zero Supports)
# ==============================================================================
chassis = rounded_rect_wp(OUTER_W, OUTER_H, OUTER_R, 0.0).extrude(Z_TOTAL)
chassis = chassis.faces("<Z or >Z").edges().chamfer(0.80)

# Hollow main inner cavity (Z = 3.00 .. 28.60)
inner_cav = rounded_rect_wp(CAV_W, CAV_H, CAV_R, Z_FRONT_ACR).extrude(Z_REAR_CAV - Z_FRONT_ACR)
chassis = chassis.cut(inner_cav)

# Front & Back flush recessed acrylic pockets (Z = 0..3.00 and Z = 28.60..31.60)
front_pkt = rounded_rect_wp(PKT_W, PKT_H, PKT_R, 0.0).extrude(Z_FRONT_ACR)
back_pkt  = rounded_rect_wp(PKT_W, PKT_H, PKT_R, Z_REAR_CAV).extrude(Z_TOTAL - Z_REAR_CAV)
chassis = chassis.cut(front_pkt).cut(back_pkt)

# 2x Shallow fingernail pry notches on Left & Right front bezel rims (Y=36..44, Z=0..2.2)
pry_left  = cq.Workplane("XY").center(-1.85, 40.0).rect(3.0, 8.0).extrude(2.2)
pry_right = cq.Workplane("XY").center(66.85, 40.0).rect(3.0, 8.0).extrude(2.2)
chassis = chassis.cut(pry_left).cut(pry_right)

# 4x Smart Corner Pillars (Z = 3.00 .. 13.00) — concentric with H1..H4
for hx, hy in HOLES:
    pillar = (
        cq.Workplane("XY").workplane(offset=Z_FRONT_ACR)
        .center(hx, hy).circle(4.70).extrude(Z_FRONT_CAV - Z_FRONT_ACR)
    )
    chassis = chassis.union(pillar)

for hx, hy in HOLES:
    mag_cbore = (
        cq.Workplane("XY").workplane(offset=Z_FRONT_ACR)
        .center(hx, hy).circle(3.25).extrude(4.10)  # Z = 3.00 .. 7.10 (Ø6x2 magnet + M2.5 pan head)
    )
    m25_bore = (
        cq.Workplane("XY").workplane(offset=Z_FRONT_ACR)
        .center(hx, hy).circle(1.40).extrude(Z_FRONT_CAV - Z_FRONT_ACR)  # Z = 3.00 .. 13.00
    )
    chassis = chassis.cut(mag_cbore).cut(m25_bore)

# --- PERIMETER PORT CUTOUTS (PCB Z = 13.00 .. 14.60, Rear Cavity Z = 14.60 .. 28.60) ---
# Bottom Wall: USB-C (U3) at X=18.0, Z=25.00 and Micro-USB (U1) at X=43.0, Z=25.00
# Note: 9.0 mm tall slot spans Z=20.50..29.50 -> kept inside Z=20.00..28.00 (8.0 mm tall) to stay clear of back acrylic pocket (Z=28.60)
for ux in [18.00, 43.00]:
    slot = (
        cq.Workplane("XZ").workplane(offset=4.0)
        .center(ux, 24.00).slot2D(13.0, 8.0, 0).extrude(-10.0)
    )
    chassis = chassis.cut(slot)

# Top Wall: LoRa SMA Bulkhead Ø6.50 mm at X=18.00, Z=22.50
sma_hole = (
    cq.Workplane("XZ").workplane(offset=-116.0)
    .center(18.00, 22.50).circle(3.25).extrude(-10.0)
)
chassis = chassis.cut(sma_hole)

# Left Wall: Power Switch SW4 (9.0 x 4.9 mm) at Y=62.00, Z=17.25 + Chamfered Finger Scoop
sw4_slot = (
    cq.Workplane("YZ").workplane(offset=-5.0)
    .center(62.00, 17.25).slot2D(9.0, 4.9, 0).extrude(8.0)
)
sw4_scoop = (
    cq.Workplane("YZ").workplane(offset=-3.25)
    .center(62.00, 17.25).rect(16.0, 10.0)
    .workplane(offset=2.00)
    .center(0.0, 0.0).rect(9.6, 5.4)
    .loft()
)
chassis = chassis.cut(sw4_slot).cut(sw4_scoop)

cq.exporters.export(chassis, "chassis_midframe.step")
cq.exporters.export(chassis, "chassis_midframe.stl", tolerance=0.05, angularTolerance=0.1)

# ==============================================================================
# PART 2 & 3: Front & Back 3 mm Clear Cast Acrylic
# ==============================================================================
front_acr = rounded_rect_wp(ACR_W, ACR_H, ACR_R, 0.0).extrude(Z_FRONT_ACR)
for bx, by in [(9.50, 92.00), (9.50, 76.00), (55.50, 62.00)]:
    front_acr = front_acr.cut(
        cq.Workplane("XY").center(bx, by).circle(5.15 / 2.0).extrude(Z_FRONT_ACR)
    )
bz_pts = [(43.00, 27.00)] + [
    (43.00 + 3.20 * math.cos(math.radians(k * 60)), 27.00 + 3.20 * math.sin(math.radians(k * 60)))
    for k in range(6)
]
for vx, vy in bz_pts:
    front_acr = front_acr.cut(
        cq.Workplane("XY").center(vx, vy).circle(1.00).extrude(Z_FRONT_ACR)
    )
cq.exporters.export(front_acr, "front_acrylic_3mm.step")

back_acr = rounded_rect_wp(ACR_W, ACR_H, ACR_R, Z_REAR_CAV).extrude(Z_TOTAL - Z_REAR_CAV)
for hx, hy in HOLES:
    back_acr = back_acr.cut(
        cq.Workplane("XY").workplane(offset=Z_REAR_CAV).center(hx, hy).circle(1.40).extrude(3.00)
    )
cq.exporters.export(back_acr, "back_acrylic_3mm.step")

# ==============================================================================
# PART 4: button_keycap (Print 3x — 9.50 mm Total Height for 4.3 mm SW_PUSH_6mm)
# ==============================================================================
keycap = (
    cq.Workplane("XZ")
    .moveTo(0.000, 0.300)
    .lineTo(1.800, 0.300)
    .lineTo(1.900, 0.000)
    .lineTo(3.900, 0.000)
    .lineTo(3.900, 1.500)
    .lineTo(2.425, 1.500)
    .lineTo(2.425, 9.000)
    .lineTo(1.925, 9.500)
    .lineTo(0.000, 9.500)
    .close()
    .revolve(360, (0, 0, 0), (0, 1, 0))
)
cq.exporters.export(keycap, "button_keycap.step")
cq.exporters.export(keycap, "button_keycap.stl", tolerance=0.02, angularTolerance=0.05)

print("All Slim Revision (31.60 mm) STEP & STL files generated successfully!")
