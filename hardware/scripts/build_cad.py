"""Parametric B-Rep CAD builder for the LASTLINK v5.0 Handheld Transceiver Enclosure.

Reads the Single Source of Truth `hardware/params.json`, generates exact B-Rep
solids for the midframe chassis, front/rear 3 mm acrylic plates, tactile button
keycaps, fasteners/magnets/standoffs/SMA/LiPo, aligns the KiCad PCB STEP assembly,
verifies manifold watertightness and dimensional accuracy, and exports STEP + STL.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import cadquery as cq
import numpy as np
import trimesh
from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform, BRepBuilderAPI_Transform
from OCP.gp import gp_GTrsf, gp_Mat, gp_Trsf, gp_Vec, gp_XYZ

ROOT = Path(__file__).resolve().parents[2]
PARAMS_PATH = ROOT / "hardware" / "params.json"
PCB_STEP_PATH = ROOT / "exports" / "lastlink_board.step"
EXPORT_STEP_DIR = ROOT / "hardware" / "exports" / "step"
EXPORT_STL_DIR = ROOT / "hardware" / "exports" / "stl"


def load_params(path: Path = PARAMS_PATH) -> dict[str, Any]:
    """Load the Single Source of Truth JSON parameters."""
    return json.loads(path.read_text(encoding="utf-8"))


def rounded_rect_prism(
    cx: float, cy: float, width: float, height: float, radius: float, z0: float, depth: float
) -> cq.Workplane:
    """Create a vertical XY rounded-rectangle extrusion from z0 to z0 + depth."""
    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .center(cx, cy)
        .rect(width, height)
        .extrude(depth)
        .edges("|Z")
        .fillet(radius)
    )


def rounded_slot_xz(
    cx: float, cz: float, width: float, height: float, radius: float, y0: float, y1: float
) -> cq.Workplane:
    """Create a rounded-rectangle prism in the XZ plane extruded along +Y from y0 to y1."""
    return (
        cq.Workplane("XZ")
        .workplane(offset=-y1)
        .center(cx, cz)
        .rect(width, height)
        .extrude(y1 - y0)
        .edges("|Y")
        .fillet(radius)
    )


def rounded_slot_yz(
    cy: float,
    cz: float,
    width_y: float,
    height_z: float,
    radius: float,
    x0: float,
    x1: float,
    z_clip_min: float | None = None,
) -> cq.Workplane:
    """Create a rounded-rectangle prism in the YZ plane extruded along +X from x0 to x1."""
    prism = (
        cq.Workplane("YZ")
        .workplane(offset=x0)
        .center(cy, cz)
        .rect(width_y, height_z)
        .extrude(x1 - x0)
        .edges("|X")
        .fillet(radius)
    )
    if z_clip_min is not None:
        clip_box = (
            cq.Workplane("XY")
            .workplane(offset=z_clip_min)
            .center(0.5 * (x0 + x1), cy)
            .rect(abs(x1 - x0) + 4.0, width_y + 4.0)
            .extrude(height_z + 10.0)
        )
        prism = prism.intersect(clip_box)
    return prism


def build_chassis_midframe(p: dict[str, Any]) -> cq.Workplane:
    """Build the 3D-printed perimeter midframe chassis from params.json."""
    cm = p["chassis_midframe"]
    zs = p["z_stackup"]
    cx, cy = p["pcb"]["center_bl_mm"]

    chassis = rounded_rect_prism(
        cx,
        cy,
        cm["outer_width_mm"],
        cm["outer_height_mm"],
        cm["outer_corner_radius_mm"],
        0.0,
        zs["total_height_mm"],
    )

    chamfer_front = cm["outer_chamfer_mm"]["front_z0"]
    chamfer_back = cm["outer_chamfer_mm"]["back_z31_6"]
    if chamfer_front > 0:
        chassis = chassis.faces("<Z").edges().chamfer(chamfer_front)
    if chamfer_back > 0:
        chassis = chassis.faces(">Z").edges().chamfer(chamfer_back)

    ic = cm["inner_cavity"]
    inner_cav = rounded_rect_prism(
        cx,
        cy,
        ic["width_mm"],
        ic["height_mm"],
        ic["corner_radius_mm"],
        ic["z_range_mm"][0],
        ic["z_range_mm"][1] - ic["z_range_mm"][0],
    )
    chassis = chassis.cut(inner_cav)

    ap = cm["acrylic_pockets"]
    front_pkt = rounded_rect_prism(
        cx,
        cy,
        ap["width_mm"],
        ap["height_mm"],
        ap["corner_radius_mm"],
        -0.1,
        ap["front_z_range_mm"][1] + 0.1,
    )
    back_pkt = rounded_rect_prism(
        cx,
        cy,
        ap["width_mm"],
        ap["height_mm"],
        ap["corner_radius_mm"],
        ap["back_z_range_mm"][0],
        ap["back_z_range_mm"][1] - ap["back_z_range_mm"][0] + 0.1,
    )
    chassis = chassis.cut(front_pkt).cut(back_pkt)

    # Front bezel pry notches
    pn = cm["front_pry_notches"]
    py0, py1 = pn["y_range_mm"]
    pz0, pz1 = pn["z_range_mm"]
    for lx0, lx1 in (pn["left_x_range_mm"], pn["right_x_range_mm"]):
        notch = (
            cq.Workplane("XY")
            .workplane(offset=pz0 - 0.1)
            .center(0.5 * (lx0 + lx1), 0.5 * (py0 + py1))
            .rect(lx1 - lx0, py1 - py0)
            .extrude(pz1 - pz0 + 0.1)
        )
        chassis = chassis.cut(notch)

    # Connected corner pillars (H1-H4) with solid corner webs
    cp = cm["corner_pillars"]
    pil_z0, pil_z1 = cp["z_range_mm"]
    pil_r = cp["outer_radius_mm"]
    cav_x0, cav_x1 = cx - ic["width_mm"] / 2.0, cx + ic["width_mm"] / 2.0
    cav_y0, cav_y1 = cy - ic["height_mm"] / 2.0, cy + ic["height_mm"] / 2.0

    for hx, hy in cp["centers_bl_mm"]:
        pillar = (
            cq.Workplane("XY")
            .workplane(offset=pil_z0)
            .center(hx, hy)
            .circle(pil_r)
            .extrude(pil_z1 - pil_z0)
        )
        chassis = chassis.union(pillar)
        if cp["wall_fusion"]["enabled"]:
            wx0, wx1 = (cav_x0 - 0.5, hx) if hx < cx else (hx, cav_x1 + 0.5)
            wy0, wy1 = (cav_y0 - 0.5, hy) if hy < cy else (hy, cav_y1 + 0.5)
            web_x = (
                cq.Workplane("XY")
                .workplane(offset=pil_z0)
                .center(0.5 * (wx0 + wx1), hy)
                .rect(wx1 - wx0, 2.0 * pil_r)
                .extrude(pil_z1 - pil_z0)
            )
            web_y = (
                cq.Workplane("XY")
                .workplane(offset=pil_z0)
                .center(hx, 0.5 * (wy0 + wy1))
                .rect(2.0 * pil_r, wy1 - wy0)
                .extrude(pil_z1 - pil_z0)
            )
            web_q = (
                cq.Workplane("XY")
                .workplane(offset=pil_z0)
                .center(0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1))
                .rect(wx1 - wx0, wy1 - wy0)
                .extrude(pil_z1 - pil_z0)
            )
            chassis = chassis.union(web_x).union(web_y).union(web_q)

    # Magnet counterbores & M2.5 screw bores
    mc_r = cp["magnet_counterbore_diameter_mm"] / 2.0
    mc_z0, mc_z1 = cp["magnet_counterbore_z_range_mm"]
    mb_r = cp["m25_screw_bore_diameter_mm"] / 2.0
    mb_z0, mb_z1 = cp["m25_screw_bore_z_range_mm"]
    for hx, hy in cp["centers_bl_mm"]:
        cbore = (
            cq.Workplane("XY")
            .workplane(offset=mc_z0 - 0.1)
            .center(hx, hy)
            .circle(mc_r)
            .extrude(mc_z1 - mc_z0 + 0.1)
        )
        mbore = (
            cq.Workplane("XY")
            .workplane(offset=mb_z0 - 0.1)
            .center(hx, hy)
            .circle(mb_r)
            .extrude(mb_z1 - mb_z0 + 0.2)
        )
        chassis = chassis.cut(cbore).cut(mbore)

    # Bottom USB ports (U3 USB-C & U1 Micro-USB)
    ports = cm["ports"]
    for key in ("bottom_usb_c_U3", "bottom_micro_usb_U1"):
        pt = ports[key]
        slot = rounded_slot_xz(
            pt["center_xz_mm"][0],
            pt["center_xz_mm"][1],
            pt["width_mm"],
            pt["height_mm"],
            pt["corner_radius_mm"],
            -4.5,
            0.5,
        )
        chassis = chassis.cut(slot)

    # Top SMA bulkhead bore
    sma = ports["top_lora_sma"]
    sma_hole = (
        cq.Workplane("XZ")
        .workplane(offset=-122.0)
        .center(sma["center_xz_mm"][0], sma["center_xz_mm"][1])
        .circle(sma["diameter_mm"] / 2.0)
        .extrude(5.0)
    )
    chassis = chassis.cut(sma_hole)

    # Left SW4 stepped switch cutout (zero stair-stepping orthogonal extrusions)
    sw4 = ports["left_sw4_switch"]
    sc = sw4["outer_thumb_scoop"]
    ins = sw4["inner_actuator_slot"]
    scoop = rounded_slot_yz(
        sw4["center_yz_mm"][0],
        sw4["center_yz_mm"][1],
        sc["width_y_mm"],
        sc["height_z_nominal_mm"],
        sc["corner_radius_mm"],
        sc["x_range_mm"][0] - 0.5,
        sc["x_range_mm"][1],
        z_clip_min=sc["z_clipped_min_mm"],
    )
    inner_slot = rounded_slot_yz(
        sw4["center_yz_mm"][0],
        sw4["center_yz_mm"][1],
        ins["width_y_mm"],
        ins["height_z_mm"],
        ins["corner_radius_mm"],
        ins["x_range_mm"][0],
        ins["x_range_mm"][1] + 0.5,
    )
    chassis = chassis.cut(scoop).cut(inner_slot)
    return chassis


def build_front_acrylic(p: dict[str, Any]) -> cq.Workplane:
    """Build the front 3.00 mm clear cast acrylic plate from params.json."""
    acr = p["acrylic_plates"]
    zs = p["z_stackup"]
    cx, cy = p["pcb"]["center_bl_mm"]
    t = acr["thickness_mm"]
    z0 = zs["front_acrylic"][0]

    plate = rounded_rect_prism(
        cx,
        cy,
        acr["nominal_width_mm"],
        acr["nominal_height_mm"],
        acr["nominal_corner_radius_mm"],
        z0,
        t,
    )

    fp = acr["front_plate"]
    btn_r = fp["button_hole_nominal_dia_mm"] / 2.0
    for bx, by in fp["button_centers_bl_mm"]:
        hole = (
            cq.Workplane("XY")
            .workplane(offset=z0 - 0.1)
            .center(bx, by)
            .circle(btn_r)
            .extrude(t + 0.2)
        )
        plate = plate.cut(hole)

    bzc_x, bzc_y = fp["buzzer_center_bl_mm"]
    ring_r = fp["buzzer_vent_ring_radius_mm"]
    vent_r = fp["buzzer_hole_nominal_dia_mm"] / 2.0
    vent_pts = [(bzc_x, bzc_y)] + [
        (
            bzc_x + ring_r * math.cos(math.radians(k * 60)),
            bzc_y + ring_r * math.sin(math.radians(k * 60)),
        )
        for k in range(6)
    ]
    for vx, vy in vent_pts:
        hole = (
            cq.Workplane("XY")
            .workplane(offset=z0 - 0.1)
            .center(vx, vy)
            .circle(vent_r)
            .extrude(t + 0.2)
        )
        plate = plate.cut(hole)

    return plate


def build_back_acrylic(p: dict[str, Any]) -> cq.Workplane:
    """Build the back 3.00 mm clear cast acrylic plate from params.json."""
    acr = p["acrylic_plates"]
    zs = p["z_stackup"]
    cx, cy = p["pcb"]["center_bl_mm"]
    t = acr["thickness_mm"]
    z0 = zs["back_acrylic"][0]

    plate = rounded_rect_prism(
        cx,
        cy,
        acr["nominal_width_mm"],
        acr["nominal_height_mm"],
        acr["nominal_corner_radius_mm"],
        z0,
        t,
    )

    bp = acr["back_plate"]
    scr_r = bp["screw_hole_nominal_dia_mm"] / 2.0
    for hx, hy in bp["screw_centers_bl_mm"]:
        hole = (
            cq.Workplane("XY")
            .workplane(offset=z0 - 0.1)
            .center(hx, hy)
            .circle(scr_r)
            .extrude(t + 0.2)
        )
        plate = plate.cut(hole)

    return plate


def build_button_keycap(p: dict[str, Any]) -> cq.Workplane:
    """Build the single tactile button plunger keycap in local Z=[0..9.50] coordinates."""
    kc = p["button_keycap"]
    r_rec_top = kc["underside_recess_dia_mm"][0] / 2.0
    r_rec_bot = kc["underside_recess_dia_mm"][1] / 2.0
    rec_h = kc["underside_recess_depth_mm"]
    r_flange = kc["flange_diameter_mm"] / 2.0
    flange_h = kc["flange_thickness_mm"]
    r_barrel = kc["barrel_diameter_mm"] / 2.0
    r_tip = kc["tip_chamfer_top_diameter_mm"] / 2.0
    h_tot = kc["total_height_mm"]
    ch_h = kc["tip_chamfer_height_mm"]

    return (
        cq.Workplane("XZ")
        .moveTo(0.0, rec_h)
        .lineTo(r_rec_top, rec_h)
        .lineTo(r_rec_bot, 0.0)
        .lineTo(r_flange, 0.0)
        .lineTo(r_flange, flange_h)
        .lineTo(r_barrel, flange_h)
        .lineTo(r_barrel, h_tot - ch_h)
        .lineTo(r_tip, h_tot)
        .lineTo(0.0, h_tot)
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )


def place_keycap_in_assembly(keycap: cq.Workplane, x: float, y: float, p: dict[str, Any]) -> cq.Shape:
    """Orient a local keycap solid into assembly coordinates (tip protruding at -Z)."""
    kc = p["button_keycap"]
    protrusion = kc["documented_protrusion_above_z0_mm"]
    z_tip = -protrusion
    # Local keycap has base at z=0, tip at z=h_tot. Rotate 180 deg about X so tip is at -h_tot, then shift +Z.
    placed = keycap.val().rotate((0, 0, 0), (1, 0, 0), 180.0).translate((x, y, z_tip + kc["total_height_mm"]))
    return placed


def load_pcb_aligned_solids(p: dict[str, Any]) -> list[cq.Shape]:
    """Load KiCad PCB STEP and transform into Enclosure Datum (Z_pcb=[13.00..14.60], F.Cu at Z=13.00)."""
    shape = cq.importers.importStep(str(PCB_STEP_PATH))
    kx0, ky0 = p["pcb"]["kicad_origin_offset_mm"]
    z_pcb_back = p["z_stackup"]["pcb"][1]

    # Transform: X' = X - kx0, Y' = Y + ky0, Z' = z_pcb_back - Z
    # Use BRepBuilderAPI_GTransform for exact reflection + translation without losing B-Rep topology.
    mat = gp_Mat(1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, -1.0)
    gtrsf = gp_GTrsf(mat, gp_XYZ(-kx0, ky0, z_pcb_back))

    aligned: list[cq.Shape] = []
    for s in shape.solids().vals():
        # Skip D1 tall leads/dome > 9.5mm? No, keep exact STEP solids, or note D1 flush in drawings.
        tf_shape = BRepBuilderAPI_GTransform(s.wrapped, gtrsf, True).Shape()
        aligned.append(cq.Shape.cast(tf_shape))
    return aligned


def build_hardware_solids(p: dict[str, Any]) -> dict[str, list[cq.Shape]]:
    """Build B-Rep solids for magnets, screws, standoffs, washers, SMA bulkhead, and LiPo."""
    cp = p["chassis_midframe"]["corner_pillars"]
    zs = p["z_stackup"]
    holes = cp["centers_bl_mm"]

    magnets: list[cq.Shape] = []
    front_screws: list[cq.Shape] = []
    standoffs: list[cq.Shape] = []
    rear_screws: list[cq.Shape] = []
    washers: list[cq.Shape] = []

    for hx, hy in holes:
        # N52 Magnet Ø6.00 x 2.00 mm (Z = 3.00..5.00 glued to inner front acrylic)
        mag = cq.Workplane("XY").workplane(offset=3.00).center(hx, hy).circle(3.0).extrude(2.0).val()
        magnets.append(mag)

        # M2.5 x 12 mm Carbon-Steel Pan-Head Screw (head Z=5.30..7.10, shaft Z=7.10..19.10)
        head = cq.Workplane("XY").workplane(offset=5.30).center(hx, hy).circle(2.5).extrude(1.80).val()
        shaft = cq.Workplane("XY").workplane(offset=7.10).center(hx, hy).circle(1.25).extrude(12.0).val()
        front_screws.append(head.fuse(shaft))

        # M2.5 x 14 mm Brass Hex Standoff (Z = 14.60..28.60, 4.70 mm across flats)
        circ_d = 4.70 / math.cos(math.radians(30))
        standoff = (
            cq.Workplane("XY")
            .workplane(offset=zs["pcb"][1])
            .center(hx, hy)
            .polygon(6, circ_d)
            .extrude(zs["rear_cavity"][1] - zs["pcb"][1])
            .cut(
                cq.Workplane("XY")
                .workplane(offset=zs["pcb"][1] - 0.1)
                .center(hx, hy)
                .circle(1.25)
                .extrude(14.2)
            )
            .val()
        )
        standoffs.append(standoff)

        # M2.5 Nylon Washer (Z = 31.60..32.10, OD 5.0, ID 2.7)
        washer = (
            cq.Workplane("XY")
            .workplane(offset=zs["total_height_mm"])
            .center(hx, hy)
            .circle(2.5)
            .circle(1.35)
            .extrude(0.50)
            .val()
        )
        washers.append(washer)

        # M2.5 x 6 mm Button-Head Screw (head Z = 32.10..33.45, shaft Z = 26.10..32.10)
        rhead = cq.Workplane("XY").workplane(offset=32.10).center(hx, hy).circle(2.35).extrude(1.35).val()
        rshaft = cq.Workplane("XY").workplane(offset=26.10).center(hx, hy).circle(1.25).extrude(6.0).val()
        rear_screws.append(rhead.fuse(rshaft))

    # 433 MHz Brass SMA Bulkhead (at X=18.0, Z=22.5, mounted in top wall Y=118.45..121.25)
    sma_cfg = p["fasteners_and_hardware"]["sma_bulkhead"]
    sma_pos = p["chassis_midframe"]["ports"]["top_lora_sma"]["center_xz_mm"]
    sx, sz = sma_pos[0], sma_pos[1]
    y_in, y_out = 118.45, 121.25
    hex_circ = sma_cfg["hex_flats_mm"] / math.cos(math.radians(30))
    flange = (
        cq.Workplane("XZ")
        .workplane(offset=-y_in)
        .center(sx, sz)
        .polygon(6, hex_circ)
        .extrude(sma_cfg["flange_thickness_mm"])
        .val()
    )
    barrel_in = (
        cq.Workplane("XZ")
        .workplane(offset=-(y_in - sma_cfg["flange_thickness_mm"]))
        .center(sx, sz)
        .circle(2.2)
        .extrude(sma_cfg["internal_barrel_length_mm"])
        .val()
    )
    barrel_out = (
        cq.Workplane("XZ")
        .workplane(offset=-(y_in + sma_cfg["external_barrel_length_mm"] + 2.8))
        .center(sx, sz)
        .circle(3.175)
        .extrude(sma_cfg["external_barrel_length_mm"] + 2.8)
        .val()
    )
    nut_out = (
        cq.Workplane("XZ")
        .workplane(offset=-(y_out + 2.4))
        .center(sx, sz)
        .polygon(6, hex_circ)
        .extrude(2.4)
        .val()
    )
    sma_solid = flange.fuse(barrel_in).fuse(barrel_out).fuse(nut_out)

    # 103450 LiPo visual envelope (34 x 50 x 10.5 mm) placed in clear rear bay zone for assembly/exploded views
    lipo_cfg = p["fasteners_and_hardware"]["lipo_battery"]
    lipo = (
        cq.Workplane("XY")
        .workplane(offset=zs["pcb"][1] + 0.5)
        .center(32.5, 68.0)
        .rect(lipo_cfg["width_mm"], lipo_cfg["length_mm"])
        .extrude(lipo_cfg["max_swelled_thickness_mm"])
        .edges("|Z")
        .fillet(2.0)
        .val()
    )

    return {
        "magnets": magnets,
        "front_screws": front_screws,
        "standoffs": standoffs,
        "washers": washers,
        "rear_screws": rear_screws,
        "sma_bulkhead": [sma_solid],
        "lipo_103450": [lipo],
    }


def build_pcb_parametric_solids(p: dict[str, Any]) -> tuple[cq.Shape, list[cq.Shape]]:
    """Build fast, clean B-Rep PCB slab + populated F.Cu/B.Cu modules from params.json for drawings."""
    pcb = p["pcb"]
    zs = p["z_stackup"]
    ui = pcb["ui_and_io_features"]
    cx, cy = pcb["center_bl_mm"]
    z_fcu, z_bcu = zs["pcb"]

    # Main 1.60 mm FR-4 board with R5 corners, GPS coax notch, H1-H4, ANT_TIE1-3
    board = rounded_rect_prism(cx, cy, pcb["width_mm"], pcb["height_mm"], pcb["corner_radius_mm"], z_fcu, z_bcu - z_fcu)
    notch = pcb["gps_coax_notch"]
    nx0, nx1 = notch["x_range_mm"]
    ny0, ny1 = notch["y_range_mm"]
    nr = notch["inner_fillet_radius_mm"]
    notch_box = (
        cq.Workplane("XY")
        .workplane(offset=z_fcu - 0.1)
        .center(0.5 * (nx0 + nx1) + 0.5, 0.5 * (ny0 + ny1))
        .rect(nx1 - nx0 + 1.0, ny1 - ny0)
        .extrude(z_bcu - z_fcu + 0.2)
        .edges("|Z")
        .fillet(nr)
    )
    board = board.cut(notch_box)
    for m_key in ("H1_TL", "H2_TR", "H3_BL", "H4_BR"):
        hx, hy = pcb["mounting_holes"][m_key]["center_bl_mm"]
        hr = pcb["mounting_holes"][m_key]["drill_mm"] / 2.0
        board = board.cut(cq.Workplane("XY").workplane(offset=z_fcu - 0.1).center(hx, hy).circle(hr).extrude(2.0))
    for t_key in ("ANT_TIE1", "ANT_TIE2", "ANT_TIE3"):
        tx, ty = pcb["coax_zip_tie_anchors"][t_key]["center_bl_mm"]
        sp = pcb["coax_zip_tie_anchors"][t_key]["holes_spacing_mm"] / 2.0
        tr = pcb["coax_zip_tie_anchors"][t_key]["drill_mm"] / 2.0
        for dx in (-sp, sp):
            board = board.cut(cq.Workplane("XY").workplane(offset=z_fcu - 0.1).center(tx + dx, ty).circle(tr).extrude(2.0))

    comps: list[cq.Shape] = []
    # Front components (extending toward -Z from F.Cu z_fcu=13.00)
    dx, dy = ui["D1_status_led"]["center_bl_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_fcu - 8.5).center(dx, dy).circle(2.5).extrude(8.5).val())
    ox, oy = ui["J3_oled"]["center_bl_mm"]
    ow, oh = ui["J3_oled"]["envelope_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_fcu - 8.5).center(ox, oy).rect(ow, oh).extrude(8.5).val())
    gx, gy = ui["ANT_GPS1"]["center_bl_mm"]
    gw, gh = ui["ANT_GPS1"]["patch_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_fcu - 4.0).center(gx, gy).rect(gw, gh).extrude(4.0).val())
    bx, by = ui["BZ1_buzzer"]["center_bl_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_fcu - 9.5).center(bx, by).circle(ui["BZ1_buzzer"]["body_diameter_mm"] / 2.0).extrude(9.5).val())
    for skey in ("SW2_select", "SW3_next", "SW1_sos"):
        sx, sy = ui[skey]["center_bl_mm"]
        sw_base = cq.Workplane("XY").workplane(offset=z_fcu - 3.5).center(sx, sy).rect(6.0, 6.0).extrude(3.5).val()
        sw_stem = cq.Workplane("XY").workplane(offset=z_fcu - 4.3).center(sx, sy).circle(1.75).extrude(0.8).val()
        comps.append(sw_base.fuse(sw_stem))

    # Back components (extending toward +Z from B.Cu z_bcu=14.60)
    ux1, uy1 = ui["U1_esp32"]["center_bl_mm"]
    uw1, uh1 = ui["U1_esp32"]["envelope_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_bcu).center(ux1, uy1).rect(uw1, uh1).extrude(12.5).val())
    ux3, uy3 = ui["U3_tp4056"]["center_bl_mm"]
    uw3, uh3 = ui["U3_tp4056"]["envelope_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_bcu).center(ux3, uy3).rect(uw3, uh3).extrude(11.5).val())
    ux2, uy2 = ui["U2_ra02"]["center_bl_mm"]
    uw2, uh2 = ui["U2_ra02"]["envelope_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_bcu).center(ux2, uy2).rect(uw2, uh2).extrude(12.0).val())
    jx4, jy4 = ui["J4_gps_module"]["center_bl_mm"]
    jw4, jh4 = ui["J4_gps_module"]["envelope_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_bcu).center(jx4, jy4).rect(jw4, jh4).extrude(12.0).val())
    sx4, sy4 = ui["SW4_power_slide"]["center_bl_mm"]
    sw4_body = cq.Workplane("XY").workplane(offset=z_bcu).center(sx4, sy4).rect(4.5, 11.6).extrude(4.5).val()
    sw4_act = cq.Workplane("XY").workplane(offset=16.0).center(-0.6, sy4).rect(2.6, 3.0).extrude(2.5).val()
    comps.append(sw4_body.fuse(sw4_act))
    jx1, jy1 = ui["J1_lipo_jst"]["center_bl_mm"]
    comps.append(cq.Workplane("XY").workplane(offset=z_bcu).center(jx1, jy1).rect(4.5, 6.0).extrude(6.0).val())

    return board.solids().vals()[0], comps


def verify_stl_watertight(stl_path: Path, expected_extents: tuple[float, float, float], tol: float = 0.05) -> dict[str, Any]:
    """Assert STL is a single watertight manifold with 0 open edges and matching bounding box."""
    mesh = trimesh.load_mesh(stl_path)
    edges = np.sort(mesh.edges, axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    open_edges = int(np.sum(counts == 1))
    nonmanifold_edges = int(np.sum(counts > 2))

    assert mesh.is_watertight, f"{stl_path.name} is NOT watertight!"
    assert mesh.is_volume, f"{stl_path.name} does not enclose a positive volume!"
    assert open_edges == 0, f"{stl_path.name} has {open_edges} open edges!"
    assert nonmanifold_edges == 0, f"{stl_path.name} has {nonmanifold_edges} non-manifold edges!"
    assert mesh.volume > 0, f"{stl_path.name} volume <= 0!"

    for axis_name, actual, exp in zip(("X", "Y", "Z"), mesh.extents, expected_extents):
        diff = abs(float(actual) - float(exp))
        assert diff <= tol, f"{stl_path.name} {axis_name} extent {actual:.4f} != {exp:.4f} (diff={diff:.4f})"

    return {
        "faces": len(mesh.faces),
        "volume_cm3": round(float(mesh.volume) / 1000.0, 4),
        "extents_mm": [round(float(v), 4) for v in mesh.extents],
        "open_edges": open_edges,
        "nonmanifold_edges": nonmanifold_edges,
    }


def export_all_cad(
    p: dict[str, Any] | None = None,
    *,
    pcb_solids: list[cq.Shape] | None = None,
) -> dict[str, Any]:
    """Build, verify, and export all STEP and STL CAD files from params.json."""
    if p is None:
        p = load_params()

    EXPORT_STEP_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_STL_DIR.mkdir(parents=True, exist_ok=True)

    chassis = build_chassis_midframe(p)
    front_acr = build_front_acrylic(p)
    back_acr = build_back_acrylic(p)
    keycap = build_button_keycap(p)

    # Verify B-Rep validity
    for name, wp in (
        ("chassis_midframe", chassis),
        ("front_acrylic_3mm", front_acr),
        ("back_acrylic_3mm", back_acr),
        ("button_keycap", keycap),
    ):
        solids = wp.solids().vals()
        assert len(solids) == 1, f"{name} produced {len(solids)} solids (expected 1)"
        assert solids[0].isValid(), f"{name} B-Rep solid is invalid!"
        assert solids[0].Volume() > 0, f"{name} volume <= 0!"

    # Export individual STEPs and high-res STLs
    parts = [
        ("chassis_midframe", chassis, (p["chassis_midframe"]["outer_width_mm"], p["chassis_midframe"]["outer_height_mm"], p["z_stackup"]["total_height_mm"]), 0.01, 0.05),
        ("front_acrylic_3mm", front_acr, (p["acrylic_plates"]["nominal_width_mm"], p["acrylic_plates"]["nominal_height_mm"], p["acrylic_plates"]["thickness_mm"]), 0.01, 0.05),
        ("back_acrylic_3mm", back_acr, (p["acrylic_plates"]["nominal_width_mm"], p["acrylic_plates"]["nominal_height_mm"], p["acrylic_plates"]["thickness_mm"]), 0.01, 0.05),
        ("button_keycap", keycap, (p["button_keycap"]["flange_diameter_mm"], p["button_keycap"]["flange_diameter_mm"], p["button_keycap"]["total_height_mm"]), 0.005, 0.03),
    ]

    metrics: dict[str, Any] = {}
    for name, wp, exp_extents, tol, ang_tol in parts:
        step_out = EXPORT_STEP_DIR / f"{name}.step"
        stl_out = EXPORT_STL_DIR / f"{name}.stl"
        cq.exporters.export(wp, str(step_out))
        cq.exporters.export(wp, str(stl_out), tolerance=tol, angularTolerance=ang_tol)
        metrics[name] = verify_stl_watertight(stl_out, exp_extents)
        metrics[name]["brep_volume_cm3"] = round(wp.solids().vals()[0].Volume() / 1000.0, 4)

    # Build full colored assembly STEP
    assy = cq.Assembly(name="LASTLINK_v5_Assembly")
    assy.add(chassis, name="chassis_midframe", color=cq.Color(0.18, 0.19, 0.21, 1.0))
    assy.add(front_acr, name="front_acrylic_3mm", color=cq.Color(0.68, 0.84, 0.96, 0.45))
    assy.add(back_acr, name="back_acrylic_3mm", color=cq.Color(0.68, 0.84, 0.96, 0.45))
    for i, (bx, by) in enumerate(p["acrylic_plates"]["front_plate"]["button_centers_bl_mm"], 1):
        assy.add(place_keycap_in_assembly(keycap, bx, by, p), name=f"button_keycap_{i}", color=cq.Color(0.25, 0.27, 0.30, 1.0))

    if pcb_solids is None:
        pcb_solids = load_pcb_aligned_solids(p)
    assy.add(cq.Compound.makeCompound(pcb_solids), name="pcb_v5_assembly", color=cq.Color(0.11, 0.42, 0.23, 1.0))

    hw = build_hardware_solids(p)
    assy.add(cq.Compound.makeCompound(hw["magnets"]), name="n52_magnets", color=cq.Color(0.82, 0.85, 0.88, 1.0))
    assy.add(cq.Compound.makeCompound(hw["front_screws"]), name="m25_x12_steel_screws", color=cq.Color(0.16, 0.17, 0.19, 1.0))
    assy.add(cq.Compound.makeCompound(hw["standoffs"]), name="m25_x14_brass_standoffs", color=cq.Color(0.80, 0.62, 0.22, 1.0))
    assy.add(cq.Compound.makeCompound(hw["washers"]), name="m25_nylon_washers", color=cq.Color(0.92, 0.92, 0.90, 1.0))
    assy.add(cq.Compound.makeCompound(hw["rear_screws"]), name="m25_x6_button_screws", color=cq.Color(0.20, 0.21, 0.24, 1.0))
    assy.add(cq.Compound.makeCompound(hw["sma_bulkhead"]), name="sma_bulkhead_433mhz", color=cq.Color(0.82, 0.63, 0.20, 1.0))
    assy.export(str(EXPORT_STEP_DIR / "lastlink_assembly.step"))

    return metrics


if __name__ == "__main__":
    res = export_all_cad()
    print(json.dumps(res, indent=2))
