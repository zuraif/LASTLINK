"""ISO 128 3-Sheet Vector Engineering Drawing Package generator for LASTLINK v5.0.

Reads `hardware/params.json`, generates pure vector SVG sheets:
  - Sheet 1: ISO A3 Master Assembly, 3rd-Angle Multi-View & Shaded 3D Isometric Render
  - Sheet 2: Cross-Sectional Mechanical Stackup (Sections A-A, B-B, C-C & Plan View)
  - Sheet 3: Exploded Isometric Component Detail (with Local Cutaways), BOM & IQC Sign-Off

Compiles the 3 SVG sheets via Typst into `hardware/exports/LASTLINK_TechPack.pdf`
and renders 200 DPI PNGs into `hardware/exports/qa/` for visual inspection.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import cadquery as cq
import pypdfium2 as pdfium
import typst

import build_cad
import render_iso_3d
import svg_iso as iso

ROOT = Path(__file__).resolve().parents[2]
PARAMS_PATH = ROOT / "hardware" / "params.json"
SVG_DIR = ROOT / "hardware" / "exports" / "svg"
QA_DIR = ROOT / "hardware" / "exports" / "qa"
PDF_OUT = ROOT / "hardware" / "exports" / "LASTLINK_TechPack.pdf"


def _add_rounded_rect_svg(
    svg: iso.SvgCanvas,
    cx: float,
    cy: float,
    w: float,
    h: float,
    r: float,
    *,
    layer: str = "visible",
    stroke: str = "#000000",
    sw: float = iso.LW_VISIBLE,
    fill: str = "none",
    dasharray: str | None = None,
) -> None:
    """Draw a rounded rectangle centered at (cx, cy) with corner radius r."""
    x0, y0 = cx - w / 2.0, cy - h / 2.0
    x1, y1 = cx + w / 2.0, cy + h / 2.0
    d = (
        f"M {x0 + r:.3f} {y0:.3f} L {x1 - r:.3f} {y0:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x1:.3f} {y0 + r:.3f} L {x1:.3f} {y1 - r:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x1 - r:.3f} {y1:.3f} L {x0 + r:.3f} {y1:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x0:.3f} {y1 - r:.3f} L {x0:.3f} {y0 + r:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x0 + r:.3f} {y0:.3f} Z"
    )
    svg.path(d, layer=layer, stroke=stroke, sw=sw, fill=fill, dasharray=dasharray)


# ==============================================================================
# SHEET 1: ISO A3 Master Assembly, 3rd-Angle Multi-View & Shaded 3D Iso Render
# ==============================================================================
def build_sheet1(
    p: dict[str, Any],
    chassis: cq.Shape,
    front_acr: cq.Shape,
    back_acr: cq.Shape,
    keycaps: list[cq.Shape],
    hw: dict[str, list[cq.Shape]],
    iso_png_path: Path,
) -> Path:
    svg = iso.SvgCanvas()
    iso.draw_a3_iso_frame(
        svg,
        sheet_num=1,
        total_sheets=3,
        dwg_title="LASTLINK v5.0 HANDHELD ENCLOSURE",
        subtitle="MASTER ASSEMBLY, ORTHOGRAPHIC MULTI-VIEW & SHADED ISO",
        scale_text="1:1",
        material_text="PETG/PLA+ & 3mm ACRYLIC",
    )

    cm = p["chassis_midframe"]
    acr = p["acrylic_plates"]
    pcb = p["pcb"]

    front_assy = [chassis, front_acr, back_acr] + keycaps + hw["sma_bulkhead"] + hw["washers"] + hw["rear_screws"]

    # Aligned 3rd-Angle Origins (Scale 1:1 -> 1 mm = 1 mm), generous gaps for clean dimensions
    lx0, ly0 = 66.0, 204.0   # Left View:  X=[34.40..66.00],  Y=[82.75..207.25]
    fx0, fy0 = 96.0, 204.0   # Front View: X=[92.75..164.25], Y=[82.75..207.25]
    tx0, ty0 = 96.0, 62.0    # Top View:   X=[92.75..164.25], Y=[30.40..62.00]
    bx0, by0 = 96.0, 228.0   # Bottom View:X=[92.75..164.25], Y=[228.00..259.60]
    rx0, ry0 = 186.0, 204.0  # Right View: X=[186.00..217.60],Y=[82.75..207.25]

    # 1. Orthographic HLR Projections
    iso.render_hlr_view(svg, [chassis, front_acr] + keycaps + hw["sma_bulkhead"], (0, 0, -1), (1, 0, 0), fx0, fy0, include_hidden=False)
    _add_rounded_rect_svg(svg, fx0 + 32.5, fy0 - 59.0, pcb["width_mm"], pcb["height_mm"], pcb["corner_radius_mm"], layer="hidden", stroke="#444444", sw=iso.LW_HIDDEN, dasharray="2.2,1.2")
    _add_rounded_rect_svg(svg, fx0 + 32.5, fy0 - 96.5, 27.0, 27.0, 0.5, layer="hidden", stroke="#444444", sw=iso.LW_HIDDEN, dasharray="2.0,1.2")
    _add_rounded_rect_svg(svg, fx0 + 32.5, fy0 - 68.5, 25.0, 25.0, 0.5, layer="hidden", stroke="#444444", sw=iso.LW_HIDDEN, dasharray="2.0,1.2")
    for hx, hy in cm["corner_pillars"]["centers_bl_mm"]:
        svg.circle(fx0 + hx, fy0 - hy, 3.0, layer="hidden", stroke="#444444", sw=iso.LW_HIDDEN, dasharray="1.8,1.0")
        iso.draw_centerline_cross(svg, fx0 + hx, fy0 - hy, 4.5)
    for bx, by in acr["front_plate"]["button_centers_bl_mm"]:
        iso.draw_centerline_cross(svg, fx0 + bx, fy0 - by, 4.2)
    bzc_x, bzc_y = acr["front_plate"]["buzzer_center_bl_mm"]
    iso.draw_centerline_cross(svg, fx0 + bzc_x, fy0 - bzc_y, 6.0)
    iso.draw_centerline_cross(svg, fx0, fy0, 3.6)

    iso.render_hlr_view(svg, front_assy, (0, 1, 0), (1, 0, 0), tx0, ty0, include_hidden=True)
    iso.render_hlr_view(svg, front_assy, (0, -1, 0), (1, 0, 0), bx0, by0, include_hidden=True)
    iso.render_hlr_view(svg, front_assy, (-1, 0, 0), (0, 0, -1), lx0, ly0, include_hidden=True)
    iso.render_hlr_view(svg, front_assy, (1, 0, 0), (0, 0, 1), rx0, ry0, include_hidden=True)

    # Alignment centerlines
    svg.line(fx0 + 32.5, 25.0, fx0 + 32.5, 263.0, layer="center", sw=iso.LW_CENTER, dasharray="6,1.5,1,1.5")
    svg.line(31.0, fy0 - 59.0, 221.0, fy0 - 59.0, layer="center", sw=iso.LW_CENTER, dasharray="6,1.5,1,1.5")

    # View titles
    svg.text(fx0 + 32.5, fy0 + 9.2, "FRONT VIEW", layer="annotations", size=2.9, weight="bold")
    svg.text(tx0 + 32.5, ty0 + 5.6, "TOP VIEW", layer="annotations", size=2.8, weight="bold")
    svg.text(bx0 + 32.5, by0 + 36.2, "BOTTOM VIEW", layer="annotations", size=2.8, weight="bold")
    svg.text(lx0 - 15.8, ly0 + 9.2, "LEFT VIEW", layer="annotations", size=2.8, weight="bold")
    svg.text(rx0 + 15.8, ry0 + 9.2, "RIGHT VIEW", layer="annotations", size=2.8, weight="bold")

    # 2. Clean Dimensions & Leaders (placed strictly in open zones, ZERO overlaps!)
    # Top View (Zone A-2 / A-3)
    iso.dim_h(svg, tx0 - 3.25, tx0 + 68.25, ty0 - 31.60, ty0 - 31.60, 21.0, "71.50 ±0.20")
    iso.dim_h(svg, tx0, tx0 + 18.0, ty0 - 22.50, ty0 - 22.50, 26.2, "18.00", font_size=2.3)
    iso.dim_v(svg, ty0 - 31.60, ty0, tx0 + 68.25, tx0 + 68.25, tx0 + 75.5, "31.60 ±0.20", text_left=False)
    iso.dim_leader(svg, tx0 + 18.0, ty0 - 35.0, 178.0, 26.0, "SMA BULKHEAD Ø6.50 +0.15/-0.05", subtext="1/4-36 UNS (X=18.00, Z=22.50)", shelf_len=36.0, font_size=2.2)

    # Left Gap (between Left View x=66.0 and Front View x=92.75 -> 26.75 mm wide)
    iso.dim_v(svg, fy0 - 121.25, fy0 + 3.25, fx0 - 3.25, fx0 - 3.25, 73.5, "124.50 ±0.20", text_left=True)
    iso.dim_v(svg, fy0 - 118.85, fy0 + 0.85, fx0 - 0.85, fx0 - 0.85, 79.8, "119.70 (ACRYLIC)", text_left=True, font_size=2.3)
    iso.dim_v(svg, fy0 - 92.0, fy0, fx0 + 9.5, fx0, 85.8, "92.00 (SW2)", text_left=True, font_size=2.2)

    # Right Gap (between Front View x=164.25 and Right View x=186.0 -> 21.75 mm wide)
    iso.dim_v(svg, fy0 - 62.0, fy0, fx0 + 55.5, fx0, 171.0, "62.00 (SW1)", text_left=False, font_size=2.2)
    iso.dim_v(svg, fy0 - 113.0, fy0 - 5.0, fx0 + 60.0, fx0 + 60.0, 177.5, "108.00 (H1-H4)", text_left=False, font_size=2.2)

    # Front Horizontal Dims
    iso.dim_h(svg, fx0 - 0.85, fx0 + 65.85, fy0 - 118.85, fy0 - 118.85, 75.5, "66.70 (ACRYLIC)", font_size=2.3)
    iso.dim_h(svg, fx0 + 5.0, fx0 + 60.0, fy0 - 5.0, fy0 - 5.0, 218.5, "55.00 (H1-H4 PITCH)", text_above=False, font_size=2.3)

    # Zone A-1 Leaders (above Left View: shelf ending at kx, text to LEFT so diagonal never crosses text)
    iso.dim_leader(svg, lx0 - 17.25, ly0 - 62.0, 49.0, 46.0, "SW4 STEPPED CUTOUT", subtext="15x9.5 R2.5 SCOOP + 9x4.9 SLOT", shelf_len=32.0, font_size=2.05, text_side="left")
    iso.dim_leader(svg, fx0 + 9.5, fy0 - 92.0, 62.0, 62.0, "3x KEYCAP Ø4.85 / Ø5.15", subtext="SW2(9.5,92), SW3(9.5,76), SW1(55.5,62)", shelf_len=44.0, font_size=2.05, dot_tip=True, text_side="left")

    # Zone D-1 Leaders (below Left View: shelf ending at kx, text to LEFT so upward diagonal never crosses text)
    iso.dim_leader(svg, lx0 - 1.1, ly0 - 40.0, 62.0, 224.0, "2x PRY NOTCH (Y=36..44, Z=0..2.2)", subtext="1.20 mm INNER RELIEF (1.00 RIM)", shelf_len=44.0, font_size=2.05, text_side="left")
    iso.dim_leader(svg, fx0, fy0, 62.0, 240.0, "DATUM (0,0) = PCB BL @ Z=0", shelf_len=44.0, font_size=2.05, dot_tip=True, text_side="left")
    iso.dim_leader(svg, bx0 + 11.5, by0 + 24.0, 62.0, 256.0, "USB-C (U3) & MICRO-USB (U1)", subtext="2x 13.00 x 8.00 R2.00 @ Z=24.00", shelf_len=44.0, font_size=2.05, text_side="left")

    # Zone A-3 Leaders (above Right View: x=170..235, y=42..76)
    iso.dim_leader(svg, fx0 + 32.5, fy0 - 96.5, 184.0, 48.0, "J3 OLED 27x27 (CLEAR WINDOW)", subtext="NO FRONT CUTOUT; <=9.5 mm HEIGHT", shelf_len=38.0, font_size=2.1, dot_tip=True, text_side="right")
    iso.dim_leader(svg, fx0 + 66.8, fy0 - 119.5, 184.0, 62.0, "R8.25 OUTER / R5.85 ACRYLIC", shelf_len=36.0, font_size=2.1, text_side="right")

    # Right View Dims (cleanly clear of PNG image at x=238)
    iso.dim_h(svg, rx0, rx0 + 31.60, ry0 - 121.25, ry0 - 121.25, 75.5, "31.60", font_size=2.3)
    iso.dim_leader(svg, rx0 + 0.4, ry0 - 120.85, 222.0, 88.0, "0.80 x 45° CHAMFER", subtext="TYP. FRONT & BACK", shelf_len=20.0, font_size=2.0)

    # Zone C-3 / D-3 BZ1 Leader (clean space between Bottom View x=164 and Notes x=216)
    iso.dim_leader(svg, fx0 + 43.0, fy0 - 27.0, 173.0, 220.0, "BZ1 VENT: 7x Ø2.00", subtext="HEX R3.20 @ (43.00, 27.00)", shelf_len=34.0, font_size=2.05, dot_tip=True)

    # Bottom View Dims
    iso.dim_h(svg, bx0, bx0 + 18.0, by0 + 24.0, by0 + 24.0, by0 + 42.5, "18.00", text_above=False, font_size=2.2)
    iso.dim_h(svg, bx0 + 18.0, bx0 + 43.0, by0 + 24.0, by0 + 24.0, by0 + 42.5, "25.00", text_above=False, font_size=2.2)
    iso.dim_v(svg, by0, by0 + 31.60, bx0 + 68.25, bx0 + 68.25, bx0 + 75.5, "31.60", text_left=False, font_size=2.3)

    # 3. Right Side: High-Contrast Shaded 3D Isometric Assembly Render
    rel_img = iso_png_path.relative_to(SVG_DIR).as_posix()
    svg.add(
        "overlay_img",
        f'<image x="242.0" y="20.0" width="156.0" height="182.0" href="{rel_img}" xlink:href="{rel_img}" preserveAspectRatio="xMidYMid meet"/>',
    )
    svg.text(320.0, 209.0, "ISOMETRIC ASSEMBLY VIEW (SHADED CAD)", layer="annotations", size=3.0, weight="bold")

    # Manufacturing Notes Panel above Title Block (x=216..406, y=214..243)
    svg.rect(216.0, 214.0, 190.0, 29.0, layer="annotations", fill="#fafafa", stroke="#000000", sw=0.28)
    svg.text(218.5, 218.8, "GENERAL MANUFACTURING & ASSEMBLY NOTES:", layer="annotations", size=2.3, anchor="start", weight="bold")
    notes = [
        "1. DATUM (0,0,0): PCB BOTTOM-LEFT PROJECTED ONTO FRONT BEZEL FACE (Z=0.00). +Z TOWARD REAR.",
        "2. CHASSIS & KEYCAPS: PETG/PLA+, PRINT FRONT-DOWN (Z=0 ON PLATE), ZERO SUPPORTS, WALLS >=2.0 MM.",
        "3. ACRYLIC PLATES: 3.00 MM CLEAR CAST PMMA; DXFs COMPENSATED FOR 0.15 MM KERF (+/-0.075 RADIAL).",
        "4. ASSEMBLY FIT: SOLDER D1 LED & J3 OLED FLUSH (<=9.50 MM); CA-GLUE 4x N52 MAGNETS TO FRONT LID.",
    ]
    for idx, line in enumerate(notes):
        svg.text(218.5, 223.8 + idx * 4.6, line, layer="annotations", size=2.0, anchor="start", fill="#111111")

    out_svg = SVG_DIR / "sheet1_assembly.svg"
    out_svg.write_text(svg.to_svg(), encoding="utf-8")
    return out_svg


# ==============================================================================
# SHEET 2: Cross-Sectional Mechanical Stackup (Sections A-A, B-B, C-C & Plan)
# ==============================================================================
def _render_section_cut(
    svg: iso.SvgCanvas,
    part_groups: list[tuple[str, list[cq.Shape], str]],
    axis: str,
    coord: float,
    keep_positive: bool,
    view_normal: tuple[float, float, float],
    view_x: tuple[float, float, float],
    x0: float,
    y0: float,
    scale: float,
    uv_mode: str,
) -> None:
    """Slice all parts at a cutting plane, render HLR background + hatched cut faces."""
    cut_solids_all: list[cq.Shape] = []
    for _name, solids, hatch_id in part_groups:
        for s in solids:
            cut_s, face_paths = iso.extract_cut_face_svg_paths(
                s, axis, coord, x0, y0, scale, uv_mode=uv_mode, keep_positive=keep_positive
            )
            if cut_s is not None:
                cut_solids_all.append(cut_s)
            for fp in face_paths:
                svg.path(fp, layer="hatches", fill=f"url(#{hatch_id})", fill_rule="evenodd", stroke="#000000", sw=iso.LW_VISIBLE)

    if cut_solids_all:
        iso.render_hlr_view(
            svg,
            cut_solids_all,
            view_normal,
            view_x,
            x0,
            y0,
            scale=scale,
            include_hidden=False,
            sw_visible=iso.LW_VISIBLE_THIN,
            layer_visible="visible_thin",
        )


def build_sheet2(
    p: dict[str, Any],
    chassis: cq.Shape,
    front_acr: cq.Shape,
    back_acr: cq.Shape,
    keycaps: list[cq.Shape],
    pcb_board: cq.Shape,
    pcb_comps: list[cq.Shape],
    hw: dict[str, list[cq.Shape]],
) -> Path:
    svg = iso.SvgCanvas()
    iso.register_iso_hatch_patterns(svg)
    iso.draw_a3_iso_frame(
        svg,
        sheet_num=2,
        total_sheets=3,
        dwg_title="LASTLINK v5.0 CROSS-SECTIONAL STACKUP",
        subtitle="SECTIONS A-A (PILLAR STACKUP), B-B (SW4 & KEYCAP), C-C (RF/USB) & PLAN",
        scale_text="2:1 / 1.25:1 / 1:1",
        material_text="MULTI-PART ASSEMBLY",
    )

    cm = p["chassis_midframe"]
    pcb = p["pcb"]

    part_groups = [
        ("chassis", [chassis], "hatch_chassis"),
        ("acrylic", [front_acr, back_acr], "hatch_acrylic"),
        ("keycaps", keycaps, "hatch_keycap"),
        ("pcb", [pcb_board], "hatch_pcb"),
        ("pcb_comps", pcb_comps, "hatch_module"),
        ("magnets", hw["magnets"], "hatch_magnet"),
        ("steel_screws", hw["front_screws"] + hw["rear_screws"], "hatch_steel"),
        ("brass", hw["standoffs"] + hw["sma_bulkhead"], "hatch_brass"),
        ("washers", hw["washers"], "hatch_acrylic"),
    ]

    # ------------------------------------------------------------------
    # 1. TOP-LEFT: SECTION A-A (Y = 5.00 mm, Scale 2:1)
    # ------------------------------------------------------------------
    sa_x0, sa_y0, sa_s = 44.0, 36.0, 2.0  # X=[-3.25..68.25] -> [37.5..180.5], Z=[0..31.6] -> [36.0..99.2]
    _render_section_cut(svg, part_groups, "Y", 5.00, True, (0, -1, 0), (1, 0, 0), sa_x0, sa_y0, sa_s, "XZ")

    for hx in (5.0, 60.0):
        svg.line(sa_x0 + sa_s * hx, sa_y0 - 5.0, sa_x0 + sa_s * hx, sa_y0 + sa_s * 34.0, layer="center", sw=iso.LW_CENTER, dasharray="5.5,1.2,0.9,1.2")
    svg.text(sa_x0 + sa_s * 32.5, 22.0, "SECTION A-A  (CUT AT Y = 5.00 MM  —  SCALE 2:1)", layer="annotations", size=3.1, weight="bold")

    # Clean multi-tier Z-stackup dimensions on LEFT of Section A-A (ZERO collisions!)
    lx_ref = sa_x0 - sa_s * 3.25  # 37.5
    rx_ref = sa_x0 + sa_s * 68.25 # 180.5
    # Tier 1 (x=29.5): 10.00 (Z=3..13) & 14.00 (Z=14.6..28.6)
    iso.dim_v(svg, sa_y0 + sa_s * 3.0, sa_y0 + sa_s * 13.0, lx_ref, lx_ref, 29.5, "10.00", text_left=True, font_size=2.3)
    iso.dim_v(svg, sa_y0 + sa_s * 14.6, sa_y0 + sa_s * 28.6, lx_ref, lx_ref, 29.5, "14.00", text_left=True, font_size=2.3)
    # Tier 2 (x=23.5): Front 3.00 (Z=0..3) & Rear 3.00 (Z=28.6..31.6)
    iso.dim_v(svg, sa_y0 + sa_s * 0.0, sa_y0 + sa_s * 3.0, lx_ref, lx_ref, 23.5, "3.00", text_left=True, font_size=2.2)
    iso.dim_v(svg, sa_y0 + sa_s * 28.6, sa_y0 + sa_s * 31.6, lx_ref, lx_ref, 23.5, "3.00", text_left=True, font_size=2.2)
    # Tier 3 (x=17.5): Overall 31.60 +/- 0.20
    iso.dim_v(svg, sa_y0, sa_y0 + sa_s * 31.6, lx_ref, lx_ref, 17.5, "31.60 ±0.20", text_left=True, font_size=2.3)

    # Right side of Section A-A (cleanly staggered, including 1.60 PCB!)
    iso.dim_v(svg, sa_y0 + sa_s * 3.0, sa_y0 + sa_s * 7.1, sa_x0 + sa_s * 60.0, rx_ref, rx_ref + 5.5, "4.10 CBORE", text_left=False, font_size=2.1)
    iso.dim_v(svg, sa_y0, sa_y0 + sa_s * 13.0, rx_ref, rx_ref, rx_ref + 12.5, "13.00 PCB SEAT", text_left=False, font_size=2.1)
    iso.dim_leader(svg, rx_ref, sa_y0 + sa_s * 13.8, rx_ref + 4.0, sa_y0 + sa_s * 19.5, "1.60 PCB", shelf_len=14.0, font_size=2.0, dot_tip=True, text_side="right")

    # Horizontal & clean external leaders BELOW Section A-A (y = 105..120, completely clear of Plan View!)
    iso.dim_h(svg, sa_x0 - sa_s * 3.25, sa_x0 + sa_s * 68.25, sa_y0, sa_y0, 27.5, "71.50 (2:1)", font_size=2.3)
    iso.dim_h(svg, sa_x0 + sa_s * 5.0, sa_x0 + sa_s * 60.0, sa_y0 + sa_s * 31.6, sa_y0 + sa_s * 31.6, 104.5, "55.00 (H3-H4 PITCH)", text_above=False, font_size=2.3)

    iso.dim_leader(svg, sa_x0 + sa_s * 5.0, sa_y0 + sa_s * 4.0, 56.0, 113.0, "N52 Ø6x2 (Ø6.50 CBORE)", shelf_len=36.0, font_size=1.95, dot_tip=True, text_side="right")
    iso.dim_leader(svg, sa_x0 + sa_s * 5.0, sa_y0 + sa_s * 32.8, 56.0, 119.0, "M2.5x6 + NYLON WASHER", shelf_len=34.0, font_size=1.95, dot_tip=True, text_side="right")
    iso.dim_leader(svg, sa_x0 + sa_s * 60.0, sa_y0 + sa_s * 6.2, 152.0, 113.0, "M2.5x12 STEEL (Ø2.80 BORE)", shelf_len=38.0, font_size=1.95, dot_tip=True, text_side="right")
    iso.dim_leader(svg, sa_x0 + sa_s * 60.0, sa_y0 + sa_s * 21.5, 152.0, 119.0, "M2.5x14 BRASS STANDOFF", shelf_len=36.0, font_size=1.95, dot_tip=True, text_side="right")

    # ------------------------------------------------------------------
    # 2. TOP-RIGHT: SECTION B-B (Y = 62.00 mm, Scale 2:1)
    # ------------------------------------------------------------------
    sb_x0, sb_y0, sb_s = 236.0, 36.0, 2.0  # X=[-3.25..68.25] -> [229.5..372.5], Z=[0..31.6] -> [36.0..99.2]
    _render_section_cut(svg, part_groups, "Y", 62.00, True, (0, -1, 0), (1, 0, 0), sb_x0, sb_y0, sb_s, "XZ")

    svg.line(sb_x0 + sb_s * 55.5, sb_y0 - 6.0, sb_x0 + sb_s * 55.5, sb_y0 + sb_s * 16.0, layer="center", sw=iso.LW_CENTER, dasharray="5.5,1.2,0.9,1.2")
    svg.line(sb_x0 - sb_s * 5.5, sb_y0 + sb_s * 17.25, sb_x0 + sb_s * 8.0, sb_y0 + sb_s * 17.25, layer="center", sw=iso.LW_CENTER, dasharray="5.5,1.2,0.9,1.2")
    svg.text(sb_x0 + sb_s * 32.5, 22.0, "SECTION B-B  (CUT AT Y = 62.00 MM  —  SCALE 2:1)", layer="annotations", size=3.1, weight="bold")

    # Clean non-overlapping dims on Section B-B
    iso.dim_h(svg, sb_x0 - sb_s * 0.45, sb_x0 + sb_s * 65.45, sb_y0 + sb_s * 31.6, sb_y0 + sb_s * 31.6, 105.0, "65.90 INNER CAVITY (0.45/SIDE)", text_above=False, font_size=2.3)
    iso.dim_v(svg, sb_y0 + sb_s * 14.8, sb_y0 + sb_s * 19.7, sb_x0 - sb_s * 3.25, sb_x0 - sb_s * 3.25, 222.0, "4.90", text_left=True, font_size=2.2)
    iso.dim_v(svg, sb_y0 + sb_s * 13.0, sb_y0 + sb_s * 22.0, sb_x0 - sb_s * 3.25, sb_x0 - sb_s * 3.25, 215.5, "9.00", text_left=True, font_size=2.2)
    iso.dim_v(svg, sb_y0 - sb_s * 0.80, sb_y0, sb_x0 + sb_s * 55.5, sb_x0 + sb_s * 68.25, 396.0, "0.80", text_left=False, font_size=2.1)

    # Clean external callouts around Section B-B (KEYCAP placed top-right clear of hatch section)
    iso.dim_leader(svg, sb_x0 - sb_s * 2.2, sb_y0 + sb_s * 17.25, 226.0, 114.5, "SW4 STEPPED CUTOUT", subtext="1.80 SCOOP + 1.00 SLOT", shelf_len=28.0, font_size=2.0)
    iso.dim_leader(svg, sb_x0 + sb_s * 32.5, sb_y0 + sb_s * 11.0, 304.0, 114.5, "ANT_GPS1 25x25 PATCH", subtext="SOLID B.Cu GND COUNTERPOISE", shelf_len=32.0, font_size=2.0, dot_tip=True)
    iso.dim_leader(svg, sb_x0 + sb_s * 55.5, sb_y0 - sb_s * 0.3, 356.0, 25.0, "KEYCAP Ø4.85 / Ø7.80", subtext="IN Ø5.15 HOLE (9.50 H)", shelf_len=30.0, font_size=2.0, dot_tip=True, text_side="right")
    iso.dim_leader(svg, sb_x0 + sb_s * 66.8, sb_y0 + sb_s * 20.0, 380.0, 76.0, "2.80 WALL", subtext="(>=2.00 MIN)", shelf_len=16.0, font_size=2.0, dot_tip=True)

    # ------------------------------------------------------------------
    # 3. BOTTOM-LEFT: ALIGNED XY PLAN VIEW (Scale 1:1) WITH CUTTING PLANES
    # ------------------------------------------------------------------
    px0, py0 = 54.0, 256.0  # X=[50.75..122.25], Y=[134.75..259.25]
    iso.render_hlr_view(svg, [chassis, front_acr] + keycaps + hw["sma_bulkhead"], (0, 0, -1), (1, 0, 0), px0, py0, include_hidden=False)
    _add_rounded_rect_svg(svg, px0 + 32.5, py0 - 59.0, pcb["width_mm"], pcb["height_mm"], pcb["corner_radius_mm"], layer="hidden", stroke="#444444", sw=iso.LW_HIDDEN, dasharray="2.2,1.2")
    for hx, hy in cm["corner_pillars"]["centers_bl_mm"]:
        svg.circle(px0 + hx, py0 - hy, 3.25, layer="hidden", stroke="#444444", sw=iso.LW_HIDDEN, dasharray="1.8,1.0")
        iso.draw_centerline_cross(svg, px0 + hx, py0 - hy, 4.5)

    # Cutting Plane A-A (Y = 5.00, looking +Y UP)
    ya = py0 - 5.0
    svg.line(px0 - 11.0, ya, px0 + 76.0, ya, layer="annotations", sw=0.25, dasharray="7.0,1.5,1.0,1.5")
    svg.line(px0 - 11.0, ya, px0 - 6.0, ya, layer="annotations", sw=iso.LW_CUT_THICK)
    svg.line(px0 + 71.0, ya, px0 + 76.0, ya, layer="annotations", sw=iso.LW_CUT_THICK)
    for ax in (px0 - 9.0, px0 + 74.0):
        svg.line(ax, ya, ax, ya - 5.5, layer="annotations", sw=0.35)
        iso.draw_arrowhead(svg, ax, ya, ax, ya - 5.5, layer="annotations")
    svg.text(px0 - 13.0, ya - 4.0, "A", layer="annotations", size=3.3, weight="bold")
    svg.text(px0 + 77.0, ya - 4.0, "A", layer="annotations", size=3.3, weight="bold")

    # Cutting Plane B-B (Y = 62.00, looking +Y UP)
    yb = py0 - 62.0
    svg.line(px0 - 11.0, yb, px0 + 76.0, yb, layer="annotations", sw=0.25, dasharray="7.0,1.5,1.0,1.5")
    svg.line(px0 - 11.0, yb, px0 - 6.0, yb, layer="annotations", sw=iso.LW_CUT_THICK)
    svg.line(px0 + 71.0, yb, px0 + 76.0, yb, layer="annotations", sw=iso.LW_CUT_THICK)
    for ax in (px0 - 9.0, px0 + 74.0):
        svg.line(ax, yb, ax, yb - 5.5, layer="annotations", sw=0.35)
        iso.draw_arrowhead(svg, ax, yb, ax, yb - 5.5, layer="annotations")
    svg.text(px0 - 13.0, yb - 4.0, "B", layer="annotations", size=3.3, weight="bold")
    svg.text(px0 + 77.0, yb - 4.0, "B", layer="annotations", size=3.3, weight="bold")

    # Cutting Plane C-C (X = 18.00, looking toward -X LEFT)
    xc = px0 + 18.0
    svg.line(xc, py0 + 8.0, xc, py0 - 127.0, layer="annotations", sw=0.25, dasharray="7.0,1.5,1.0,1.5")
    svg.line(xc, py0 + 3.0, xc, py0 + 8.0, layer="annotations", sw=iso.LW_CUT_THICK)
    svg.line(xc, py0 - 127.0, xc, py0 - 122.0, layer="annotations", sw=iso.LW_CUT_THICK)
    for ay in (py0 + 6.0, py0 - 125.0):
        svg.line(xc, ay, xc - 5.5, ay, layer="annotations", sw=0.35)
        iso.draw_arrowhead(svg, xc, ay, xc - 5.5, ay, layer="annotations")
    svg.text(xc - 8.5, py0 + 7.0, "C", layer="annotations", size=3.3, weight="bold")
    svg.text(xc - 8.5, py0 - 124.0, "C", layer="annotations", size=3.3, weight="bold")

    # Plan View outer dims & title cleanly placed right of top-right corner
    iso.dim_h(svg, px0, px0 + 65.0, py0, py0, 275.5, "65.00 PCB", text_above=False, font_size=2.3)
    iso.dim_v(svg, py0 - 118.0, py0, px0, px0, px0 - 17.5, "118.00 PCB", text_left=True, font_size=2.3)
    svg.text(132.0, 146.0, "XY PLAN VIEW", layer="annotations", size=2.9, anchor="start", weight="bold")
    svg.text(132.0, 150.2, "(SCALE 1:1)", layer="annotations", size=2.4, anchor="start", fill="#333333")

    # ------------------------------------------------------------------
    # 4. MIDDLE-RIGHT: SECTION C-C (X = 18.00 mm, Scale 1.25:1 rotated horizontal)
    # ------------------------------------------------------------------
    sc_x0, sc_y0, sc_s = 192.0, 154.0, 1.25  # Y=[-3.25..121.25] -> [187.9..343.6], Z=[0..31.6] -> [154.0..193.5]
    _render_section_cut(svg, part_groups, "X", 18.00, False, (1, 0, 0), (0, 1, 0), sc_x0, sc_y0, sc_s, "YZ")

    svg.line(sc_x0 - sc_s * 6.0, sc_y0 + sc_s * 24.0, sc_x0 + sc_s * 12.0, sc_y0 + sc_s * 24.0, layer="center", sw=iso.LW_CENTER, dasharray="5.0,1.2,0.8,1.2")
    svg.line(sc_x0 + sc_s * 112.0, sc_y0 + sc_s * 22.5, sc_x0 + sc_s * 135.0, sc_y0 + sc_s * 22.5, layer="center", sw=iso.LW_CENTER, dasharray="5.0,1.2,0.8,1.2")

    lipo_y0, lipo_y1 = 62.0, 112.0
    svg.rect(sc_x0 + sc_s * lipo_y0, sc_y0 + sc_s * 14.8, sc_s * (lipo_y1 - lipo_y0), sc_s * 10.5, layer="hidden", stroke="#000000", sw=0.25, fill="url(#hatch_module)", dasharray="2.0,1.2")
    svg.rect(sc_x0 + sc_s * 87.0 - 14.5, sc_y0 + sc_s * 20.6 - 2.3, 29.0, 3.1, layer="annotations", stroke="none", fill="#ffffff")
    svg.text(sc_x0 + sc_s * 87.0, sc_y0 + sc_s * 20.6, "103450 LiPo (10.5 MAX)", layer="annotations", size=2.0)
    svg.rect(sc_x0 + sc_s * 87.0 - 11.5, sc_y0 + sc_s * 27.2 - 2.1, 23.0, 2.8, layer="annotations", stroke="none", fill="#ffffff")
    svg.text(sc_x0 + sc_s * 87.0, sc_y0 + sc_s * 27.2, "3.5 AIR/SWELL GAP", layer="annotations", size=1.85, fill="#222222")

    svg.text(sc_x0 + sc_s * 59.0, 138.0, "SECTION C-C  (LONGITUDINAL CUT AT X = 18.00 MM  —  SCALE 1.25:1)", layer="annotations", size=2.9, weight="bold")
    iso.dim_h(svg, sc_x0 - sc_s * 3.25, sc_x0 + sc_s * 121.25, sc_y0, sc_y0, 146.0, "124.50 OUTER Y", font_size=2.2)

    iso.dim_leader(svg, sc_x0 - sc_s * 1.5, sc_y0 + sc_s * 24.0, 178.0, 200.5, "USB-C SLOT (13x8 @ Z=24.0)", shelf_len=28.0, font_size=2.0, text_side="left")
    iso.dim_leader(svg, sc_x0 + sc_s * 124.0, sc_y0 + sc_s * 22.5, 360.0, 174.0, "SMA BULKHEAD Ø6.50", subtext="1/4-36 UNS @ Z=22.50", shelf_len=36.0, font_size=2.0, dot_tip=True, text_side="right")
    iso.dim_leader(svg, sc_x0 + sc_s * 32.5, sc_y0 + sc_s * 8.0, 232.0, 203.0, "FRONT UI CAVITY 10.00 MM (D1/J3 <=9.50 FLUSH)", shelf_len=58.0, font_size=2.0, dot_tip=True, text_side="right")

    # ------------------------------------------------------------------
    # 5. MATERIAL HATCH LEGEND (above Title Block x=196..406, y=214..243)
    # ------------------------------------------------------------------
    lx, ly, lw, lh = 196.0, 214.0, 210.0, 29.0
    svg.rect(lx, ly, lw, lh, layer="annotations", fill="#ffffff", stroke="#000000", sw=0.30)
    svg.text(lx + 3.0, ly + 4.8, "SECTION HATCH & MATERIAL LEGEND", layer="annotations", size=2.4, anchor="start", weight="bold")
    legend_items = [
        ("hatch_chassis", "Midframe Chassis (PETG/PLA+)"),
        ("hatch_acrylic", "3.00 mm Clear Cast Acrylic"),
        ("hatch_pcb", "1.60 mm 2-Layer FR-4 PCB"),
        ("hatch_brass", "Brass Standoffs & SMA"),
        ("hatch_steel", "Carbon-Steel M2.5 Screws"),
        ("hatch_magnet", "N52 NdFeB Magnets"),
        ("hatch_keycap", "Tactile Keycap Plungers"),
        ("hatch_module", "PCB Modules & 103450 LiPo"),
    ]
    for idx, (pat, lbl) in enumerate(legend_items):
        col = idx % 2
        row = idx // 2
        sx = lx + 4.0 + col * 104.0
        sy = ly + 7.2 + row * 5.2
        svg.rect(sx, sy, 8.0, 3.8, layer="annotations", fill=f"url(#{pat})", stroke="#000000", sw=0.25)
        svg.text(sx + 10.5, sy + 2.8, lbl, layer="annotations", size=2.1, anchor="start")

    out_svg = SVG_DIR / "sheet2_sections.svg"
    out_svg.write_text(svg.to_svg(), encoding="utf-8")
    return out_svg


# ==============================================================================
# SHEET 3: Exploded Isometric Component Detail, Cutaways, BOM & IQC Table
# ==============================================================================
def _render_centered_detail(
    svg: iso.SvgCanvas,
    shapes: list[cq.Shape],
    cut_faces: list[cq.Face],
    view_normal: tuple[float, float, float],
    view_x: tuple[float, float, float],
    target_cx: float,
    target_cy: float,
    scale: float,
) -> tuple[float, float]:
    """Project detail shapes + cutaway hatch faces and auto-center inside (target_cx, target_cy)."""
    vis, _ = iso.project_hlr_paths(shapes, view_normal, view_x, include_hidden=False)
    min_u, min_v, max_u, max_v = iso.compute_paths_bbox(vis)
    mid_u = 0.5 * (min_u + max_u)
    mid_v = 0.5 * (min_v + max_v)
    x0 = target_cx - scale * mid_u
    y0 = target_cy - scale * mid_v

    for d in vis:
        svg.path(iso.transform_svg_path(d, x0, y0, scale=scale), layer="visible", stroke="#000000", sw=iso.LW_VISIBLE_THIN)
    for pstr in iso.project_faces_to_svg_paths(cut_faces, view_normal, view_x, x0, y0, scale):
        svg.path(pstr, layer="hatches", fill="url(#hatch_cutaway)", fill_rule="evenodd", stroke="#000000", sw=iso.LW_VISIBLE_THIN)
    return x0, y0


def build_sheet3(
    p: dict[str, Any],
    chassis: cq.Shape,
    front_acr: cq.Shape,
    back_acr: cq.Shape,
    keycap_local: cq.Workplane,
    pcb_solids: list[cq.Shape],
    hw: dict[str, list[cq.Shape]],
) -> Path:
    svg = iso.SvgCanvas()
    iso.register_iso_hatch_patterns(svg)
    iso.draw_a3_iso_frame(
        svg,
        sheet_num=3,
        total_sheets=3,
        dwg_title="LASTLINK v5.0 EXPLODED ASSEMBLY & BOM",
        subtitle="ISOMETRIC COMPONENT BREAKDOWN, LOCAL CUTAWAYS & IQC SIGN-OFF",
        scale_text="0.66:1 / 2.6:1 / 2.2:1",
        material_text="SEE BOM TABLE",
    )

    acr = p["acrylic_plates"]

    # Isometric Front-Right-Top direction (+X right, +Y up, +Z exploding Up-and-Right)
    iso_n = (0.85, 0.45, -1.0)
    iso_vx = (1.0, 0.0, 0.85)

    # Local corner cutaway on Chassis at H2 (60, 113) facing viewer (+X, +Y, -Z)
    cut_wedge = (
        cq.Workplane("XY")
        .workplane(offset=-2.0)
        .center(65.0, 118.0)
        .rect(10.0, 10.0)
        .extrude(17.0)
        .val()
    )
    chassis_cutaway = chassis.cut(cut_wedge)
    cut_faces_ch = [
        f
        for f in chassis_cutaway.Faces()
        if (
            (abs(f.BoundingBox().xmin - 60.0) < 1e-3 and abs(f.BoundingBox().xmax - 60.0) < 1e-3 and f.BoundingBox().ymax > 112.9)
            or (abs(f.BoundingBox().ymin - 113.0) < 1e-3 and abs(f.BoundingBox().ymax - 113.0) < 1e-3 and f.BoundingBox().xmin > 59.9)
        )
    ]

    ox, oy, sc = 76.0, 196.0, 0.65

    def tr(sh: cq.Shape, dx: float = 0.0, dy: float = 0.0, dz: float = 0.0) -> cq.Shape:
        return sh.translate((dx, dy, dz))

    keycaps_placed = [
        build_cad.place_keycap_in_assembly(keycap_local, bx, by, p)
        for bx, by in acr["front_plate"]["button_centers_bl_mm"]
    ]
    pcb_compound = cq.Compound.makeCompound(pcb_solids)

    items_to_draw: list[tuple[list[cq.Shape], float]] = [
        ([tr(front_acr, dz=-72.0)], iso.LW_VISIBLE),
        ([tr(m, dz=-46.0) for m in hw["magnets"]], iso.LW_VISIBLE_THIN),
        ([tr(k, dz=-42.0) for k in keycaps_placed], iso.LW_VISIBLE_THIN),
        ([tr(s, dz=-25.0) for s in hw["front_screws"]], iso.LW_VISIBLE_THIN),
        ([chassis_cutaway], iso.LW_VISIBLE),
        ([tr(hw["sma_bulkhead"][0], dy=28.0)], iso.LW_VISIBLE_THIN),
        ([tr(pcb_compound, dz=54.0)], iso.LW_VISIBLE_THIN),
        ([tr(hw["lipo_103450"][0], dz=100.0)], iso.LW_VISIBLE),
        ([tr(st, dz=128.0) for st in hw["standoffs"]], iso.LW_VISIBLE_THIN),
        ([tr(back_acr, dz=154.0)], iso.LW_VISIBLE),
        ([tr(w, dz=180.0) for w in hw["washers"]] + [tr(rs, dz=184.0) for rs in hw["rear_screws"]], iso.LW_VISIBLE_THIN),
    ]

    for sh_list, lw in items_to_draw:
        iso.render_hlr_view(svg, sh_list, iso_n, iso_vx, ox, oy, scale=sc, include_hidden=False, sw_visible=lw)

    for pstr in iso.project_faces_to_svg_paths(cut_faces_ch, iso_n, iso_vx, ox, oy, sc):
        svg.path(pstr, layer="hatches", fill="url(#hatch_cutaway)", fill_rule="evenodd", stroke="#000000", sw=iso.LW_VISIBLE_THIN)

    def proj_pt(x: float, y: float, z: float, px0: float, py0: float, vn: tuple[float, float, float], vxp: tuple[float, float, float], psc: float) -> tuple[float, float]:
        n_len = math.sqrt(sum(v * v for v in vn))
        n = tuple(v / n_len for v in vn)
        dot = sum(a * b for a, b in zip(vxp, n))
        vx_r = tuple(a - dot * b for a, b in zip(vxp, n))
        vx_l = math.sqrt(sum(v * v for v in vx_r))
        vx_u = tuple(v / vx_l for v in vx_r)
        vy_u = (n[1] * vx_u[2] - n[2] * vx_u[1], n[2] * vx_u[0] - n[0] * vx_u[2], n[0] * vx_u[1] - n[1] * vx_u[0])
        u = x * vx_u[0] + y * vx_u[1] + z * vx_u[2]
        v = x * vy_u[0] + y * vy_u[1] + z * vy_u[2]
        return px0 + psc * u, py0 + psc * v

    def proj(x: float, y: float, z: float) -> tuple[float, float]:
        return proj_pt(x, y, z, ox, oy, iso_n, iso_vx, sc)

    # Dash-dot explosion axes
    for hx, hy in ((5.0, 113.0), (60.0, 5.0)):
        p_start = proj(hx, hy, -76.0)
        p_end = proj(hx, hy, 218.0)
        svg.line(p_start[0], p_start[1], p_end[0], p_end[1], layer="center", sw=iso.LW_CENTER, dasharray="5.0,1.4,0.9,1.4")
    sma_p0 = proj(18.0, 116.0, 22.5)
    sma_p1 = proj(18.0, 162.0, 22.5)
    svg.line(sma_p0[0], sma_p0[1], sma_p1[0], sma_p1[1], layer="center", sw=iso.LW_CENTER, dasharray="5.0,1.4,0.9,1.4")

    # Cleanly spaced numbered leader balloons (1..11)
    balloons = [
        (1, proj(60.0, 116.0, 6.0), (132.0, 44.0)),           # Chassis midframe (pointing near H2 cutaway)
        (2, proj(9.5, 119.0, -72.0), (24.0, 64.0)),            # Front acrylic
        (3, proj(60.0, 119.0, 184.0), (199.0, 62.0)),          # Rear acrylic
        (4, proj(9.5, 92.0, -46.0), (24.0, 102.0)),            # Tactile button plungers
        (5, proj(5.0, 5.0, -45.0), (24.0, 176.0)),             # N52 magnets
        (6, proj(5.0, 113.0, -24.0), (50.0, 48.0)),            # M2.5x12 screws (pointing to TL screw)
        (7, proj(5.0, 113.0, 134.0), (178.0, 44.0)),           # Brass standoffs
        (8, proj(60.0, 5.0, 217.0), (206.0, 186.0)),           # M2.5x6 + nylon washers
        (9, proj(32.5, 118.0, 68.0), (154.0, 40.0)),           # PCB assembly
        (10, proj(18.0, 152.0, 22.5), (96.0, 32.0)),           # SMA bulkhead
        (11, proj(49.5, 52.0, 120.0), (170.0, 204.0)),         # 103450 LiPo exposed right corner
    ]
    for num, p_target, p_bal in balloons:
        iso.draw_balloon(svg, p_target[0], p_target[1], p_bal[0], p_bal[1], num, radius=3.3)

    svg.text(114.0, 21.5, "EXPLODED ISOMETRIC ASSEMBLY (SCALE 0.65:1)", layer="annotations", size=3.1, weight="bold")

    # ------------------------------------------------------------------
    # LOCAL DETAIL INSET (Bottom-Left: x=18..154, y=214..279)
    # ------------------------------------------------------------------
    svg.rect(18.0, 214.0, 136.0, 65.0, layer="background", fill="#ffffff", stroke="#000000", sw=0.30)
    svg.rect(18.0, 214.0, 136.0, 65.0, layer="annotations", fill="none", stroke="#000000", sw=0.30)
    svg.line(86.0, 214.0, 86.0, 279.0, layer="annotations", sw=0.25)

    # Detail A: Quarter-Sectioned Keycap (Part 4) auto-centered inside (x=18..86, y=224..277)
    kc_local_s = keycap_local.solids().vals()[0]
    kc_cut_box = cq.Workplane("XY").workplane(offset=-1.0).center(3.0, -3.0).rect(6.0, 6.0).extrude(12.0).val()
    kc_sec = kc_local_s.cut(kc_cut_box)
    kc_faces = [
        f
        for f in kc_sec.Faces()
        if (abs(f.BoundingBox().xmin) < 1e-3 and abs(f.BoundingBox().xmax) < 1e-3)
        or (abs(f.BoundingBox().ymin) < 1e-3 and abs(f.BoundingBox().ymax) < 1e-3)
    ]
    kc_n = (1.0, -1.0, 0.7)
    kc_vx = (-1.0, -1.0, 0.0)
    kx0, ky0 = _render_centered_detail(svg, [kc_sec], kc_faces, kc_n, kc_vx, 34.0, 250.0, 2.5)
    svg.text(52.0, 220.0, "DETAIL A: KEYCAP CUTAWAY (2.5:1)", layer="annotations", size=2.2, weight="bold")
    p_ka = proj_pt(0.0, 0.0, 6.5, kx0, ky0, kc_n, kc_vx, 2.5)
    p_kb = proj_pt(3.5, 0.0, 0.8, kx0, ky0, kc_n, kc_vx, 2.5)
    p_kc = proj_pt(0.0, 0.0, 0.2, kx0, ky0, kc_n, kc_vx, 2.5)
    iso.dim_leader(svg, p_ka[0], p_ka[1], 48.0, 232.0, "Ø4.85 BARREL / 9.50 H", shelf_len=30.0, font_size=1.9, dot_tip=True, text_side="right")
    iso.dim_leader(svg, p_kb[0], p_kb[1], 48.0, 254.0, "Ø7.80 x 1.50 FLANGE", shelf_len=28.0, font_size=1.9, dot_tip=True, text_side="right")
    iso.dim_leader(svg, p_kc[0], p_kc[1], 48.0, 271.0, "0.30 RECESS (Ø3.6)", shelf_len=26.0, font_size=1.9, dot_tip=True, text_side="right")

    # Detail B: Enlarged Corner Pillar Cutaway (Part 1 H2) auto-centered inside (x=86..154, y=224..277)
    pillar_zoom_box = cq.Workplane("XY").workplane(offset=-1.0).center(61.5, 113.5).rect(15.0, 16.0).extrude(16.0).val()
    ch_zoom = chassis_cutaway.intersect(pillar_zoom_box)
    zf_faces = [
        f
        for f in ch_zoom.Faces()
        if (
            (abs(f.BoundingBox().xmin - 60.0) < 1e-3 and abs(f.BoundingBox().xmax - 60.0) < 1e-3 and f.BoundingBox().ymax > 112.9)
            or (abs(f.BoundingBox().ymin - 113.0) < 1e-3 and abs(f.BoundingBox().ymax - 113.0) < 1e-3 and f.BoundingBox().xmin > 59.9)
        )
    ]
    z_n = (0.85, 0.55, -0.95)
    z_vx = (0.55, -0.85, 0.0)
    bx0, by0 = _render_centered_detail(svg, [ch_zoom], zf_faces, z_n, z_vx, 105.0, 251.0, 1.8)
    svg.text(120.0, 220.0, "DETAIL B: CORNER WEB CUTAWAY (1.8:1)", layer="annotations", size=2.2, weight="bold")
    p_cb = proj_pt(57.8, 110.8, 5.0, bx0, by0, z_n, z_vx, 1.8)
    p_br = proj_pt(59.0, 112.0, 10.2, bx0, by0, z_n, z_vx, 1.8)
    iso.dim_leader(svg, p_cb[0], p_cb[1], 122.0, 232.0, "Ø6.50 CBORE", shelf_len=24.0, font_size=1.9, dot_tip=True, text_side="right")
    iso.dim_leader(svg, p_br[0], p_br[1], 122.0, 268.0, "Ø2.80 BORE + WEB", shelf_len=24.0, font_size=1.9, dot_tip=True, text_side="right")

    # ------------------------------------------------------------------
    # RIGHT SIDE: BOM TABLE & IQC SIGN-OFF TABLE (x=220..406, width=186)
    # ------------------------------------------------------------------
    bx, bw = 220.0, 186.0

    svg.text(bx, 18.2, "BILL OF MATERIALS (LASTLINK v5.0 ENCLOSURE ASSEMBLY)", layer="annotations", size=2.7, anchor="start", weight="bold")
    bom_cols = [bx, bx + 9.0, bx + 63.0, bx + 74.0, bx + 111.0, bx + 156.0, bx + bw]
    bom_hdrs = ["NO", "PART NAME", "QTY", "MATERIAL", "KEY SPEC", "PROCESS"]
    row_h = 8.4
    hdr_h = 7.0
    bom_rows = [
        ("1", "Perimeter Midframe Chassis", "1", "PETG / PLA+", "71.50x124.50x31.60 mm", "FDM 3D Print"),
        ("2", "Front Clear Acrylic Plate", "1", "Cast PMMA 3mm", "66.70x119.70, 3xØ5.15, 7xØ2.0", "Laser Cut"),
        ("3", "Rear Clear Acrylic Plate", "1", "Cast PMMA 3mm", "66.70x119.70, 4xØ2.80", "Laser Cut"),
        ("4", "Tactile Button Plunger", "3", "PETG / PLA+", "Ø4.85 Barrel / Ø7.80 Flange", "FDM 3D Print"),
        ("5", "Neodymium Disc Magnet", "4", "NdFeB N52", "Ø6.00 x 2.00 mm (CA Glued)", "COTS"),
        ("6", "Front Pillar Screw (Mag.)", "4", "Carbon Steel", "M2.5 x 12 mm Pan Head", "COTS"),
        ("7", "Rear Hex Standoff", "4", "Brass", "M2.5 x 14 mm Female-Female", "COTS"),
        ("8", "Rear Screw + Washer", "4+4", "Steel / Nylon", "M2.5 x 6 mm Btn + M2.5 Wsh", "COTS"),
        ("9", "LASTLINK v5.0 PCB Assy", "1", "FR-4 2L 1.6mm", "65.00x118.00, R5, NOTCH_GPS", "PCB + THT"),
        ("10", "433 MHz SMA Bulkhead", "1", "Gold Brass", "1/4-36 UNS Pigtail (Ø6.50)", "COTS"),
        ("11", "103450 LiPo Battery", "1", "LiPo 1S 3.7V", "34.0x50.0x10.5 mm Max", "COTS"),
    ]
    bom_tot_h = hdr_h + len(bom_rows) * row_h
    by_top = 20.0
    svg.rect(bx, by_top, bw, bom_tot_h, layer="annotations", fill="#ffffff", stroke="#000000", sw=0.35)
    svg.rect(bx, by_top, bw, hdr_h, layer="annotations", fill="#e9ecef", stroke="#000000", sw=0.30)
    for cx_b in bom_cols[1:-1]:
        svg.line(cx_b, by_top, cx_b, by_top + bom_tot_h, layer="annotations", sw=0.20)
    for i, h in enumerate(bom_hdrs):
        svg.text(0.5 * (bom_cols[i] + bom_cols[i + 1]), by_top + 4.7, h, layer="annotations", size=2.1, weight="bold")
    for r_i, row_vals in enumerate(bom_rows):
        ry = by_top + hdr_h + r_i * row_h
        svg.line(bx, ry, bx + bw, ry, layer="annotations", sw=0.18)
        ty = ry + 5.3
        for c_i, val in enumerate(row_vals):
            if c_i in (0, 2):
                svg.text(0.5 * (bom_cols[c_i] + bom_cols[c_i + 1]), ty, val, layer="annotations", size=2.05)
            else:
                svg.text(bom_cols[c_i] + 1.8, ty, val, layer="annotations", size=2.0, anchor="start")

    iy_top = by_top + bom_tot_h + 10.0
    svg.text(bx, iy_top - 2.0, "FIRST ARTICLE & INCOMING QC (IQC) SIGN-OFF", layer="annotations", size=2.7, anchor="start", weight="bold")
    iqc_cols = [bx, bx + 15.0, bx + 66.0, bx + 118.0, bx + 151.0, bx + 167.0, bx + bw]
    iqc_hdrs = ["ID", "CHECK FEATURE", "SPEC / TOLERANCE", "METHOD", "PASS", "SIGN"]
    iqc_rows = [
        ("IQC-01", "Outer Envelope (X x Y x Z)", "71.50 x 124.50 x 31.60 ±0.20", "Calipers", "____"),
        ("IQC-02", "Inner PCB Cavity & Corners", "65.90 x 118.90 +0.20/-0.05", "Calipers / PCB", "____"),
        ("IQC-03", "Magnet Counterbore (4x)", "Ø6.50 +0.15/-0.05 x 4.10 D", "Pin Gauge", "____"),
        ("IQC-04", "M2.5 Screw & SMA Bores", "Ø2.80 ±0.10 / SMA Ø6.50", "Pin Gauge", "____"),
        ("IQC-05", "SW4 / USB Orthogonal Ports", "15x9.5, 9x4.9 / 2x 13x8 R2", "Visual / Gauge", "____"),
        ("IQC-06", "Acrylic Drop-In & Keycaps", "66.70x119.70 / 0.80 Proud", "Fit Check", "____"),
        ("IQC-07", "D1 LED & J3 OLED Height", "<= 9.50 mm Above F.Cu", "Depth Gauge", "____"),
        ("IQC-08", "STL & PCB CAD Gates", "0 Open Edges / 0 DRC/ERC", "CAD Script", "____"),
    ]
    iqc_rh = 8.4
    iqc_hh = 7.0
    iqc_tot_h = iqc_hh + len(iqc_rows) * iqc_rh
    svg.rect(bx, iy_top, bw, iqc_tot_h, layer="annotations", fill="#ffffff", stroke="#000000", sw=0.35)
    svg.rect(bx, iy_top, bw, iqc_hh, layer="annotations", fill="#e9ecef", stroke="#000000", sw=0.30)
    for cx_i in iqc_cols[1:-1]:
        svg.line(cx_i, iy_top, cx_i, iy_top + iqc_tot_h, layer="annotations", sw=0.20)
    for i, h in enumerate(iqc_hdrs):
        svg.text(0.5 * (iqc_cols[i] + iqc_cols[i + 1]), iy_top + 4.7, h, layer="annotations", size=2.1, weight="bold")
    for r_i, (rid, feat, spec, meth, sign) in enumerate(iqc_rows):
        ry = iy_top + iqc_hh + r_i * iqc_rh
        svg.line(bx, ry, bx + bw, ry, layer="annotations", sw=0.18)
        ty = ry + 5.3
        svg.text(0.5 * (iqc_cols[0] + iqc_cols[1]), ty, rid, layer="annotations", size=2.0)
        svg.text(iqc_cols[1] + 1.8, ty, feat, layer="annotations", size=2.0, anchor="start")
        svg.text(iqc_cols[2] + 1.8, ty, spec, layer="annotations", size=2.0, anchor="start")
        svg.text(iqc_cols[3] + 1.8, ty, meth, layer="annotations", size=2.0, anchor="start")
        # Clean vector checkbox in PASS column
        cb_cx = 0.5 * (iqc_cols[4] + iqc_cols[5])
        svg.rect(cb_cx - 1.6, ry + 2.6, 3.2, 3.2, layer="annotations", sw=0.25, fill="none")
        svg.text(0.5 * (iqc_cols[5] + iqc_cols[6]), ty, sign, layer="annotations", size=2.0)

    out_svg = SVG_DIR / "sheet3_exploded_bom.svg"
    out_svg.write_text(svg.to_svg(), encoding="utf-8")
    return out_svg


def compile_typst_and_qa(svg_paths: list[Path]) -> list[Path]:
    """Compile the 3 A3 SVG sheets into LASTLINK_TechPack.pdf via Typst and export 200 DPI PNGs."""
    QA_DIR.mkdir(parents=True, exist_ok=True)
    typ_path = SVG_DIR / "techpack.typ"

    pages = []
    for p_svg in svg_paths:
        rel = p_svg.relative_to(SVG_DIR).as_posix()
        pages.append(f'#image("{rel}", width: 420mm, height: 297mm)')

    typ_src = (
        "#set page(width: 420mm, height: 297mm, margin: 0mm)\n"
        + "\n#pagebreak()\n".join(pages)
        + "\n"
    )
    typ_path.write_text(typ_src, encoding="utf-8")

    pdf_bytes = typst.compile(str(typ_path), font_paths=[r"C:\Windows\Fonts"])
    PDF_OUT.parent.mkdir(parents=True, exist_ok=True)
    PDF_OUT.write_bytes(pdf_bytes)

    doc = pdfium.PdfDocument(str(PDF_OUT))
    qa_pngs: list[Path] = []
    for idx in range(len(doc)):
        page = doc[idx]
        bmp = page.render(scale=200.0 / 72.0)
        img = bmp.to_pil()
        out_png = QA_DIR / f"sheet{idx + 1}_200dpi.png"
        img.save(out_png)
        qa_pngs.append(out_png)
    return qa_pngs


def generate_all_drawings(
    p: dict[str, Any] | None = None,
    *,
    pcb_solids: list[cq.Shape] | None = None,
) -> dict[str, Any]:
    """Build all 3 ISO 128 sheets, compile PDF via Typst, and render 200 DPI QA PNGs."""
    if p is None:
        p = build_cad.load_params()

    SVG_DIR.mkdir(parents=True, exist_ok=True)
    chassis = build_cad.build_chassis_midframe(p).solids().vals()[0]
    front_acr = build_cad.build_front_acrylic(p).solids().vals()[0]
    back_acr = build_cad.build_back_acrylic(p).solids().vals()[0]
    keycap_local = build_cad.build_button_keycap(p)
    keycaps = [
        build_cad.place_keycap_in_assembly(keycap_local, bx, by, p)
        for bx, by in p["acrylic_plates"]["front_plate"]["button_centers_bl_mm"]
    ]
    if pcb_solids is None:
        pcb_solids = build_cad.load_pcb_aligned_solids(p)
    hw = build_cad.build_hardware_solids(p)

    iso_png = SVG_DIR / "iso_shaded_assembly.png"
    render_iso_3d.render_shaded_assembly_iso(p, iso_png, pcb_solids=pcb_solids)

    pcb_board_param, pcb_comps_param = build_cad.build_pcb_parametric_solids(p)

    s1 = build_sheet1(p, chassis, front_acr, back_acr, keycaps, hw, iso_png)
    s2 = build_sheet2(p, chassis, front_acr, back_acr, keycaps, pcb_board_param, pcb_comps_param, hw)
    s3 = build_sheet3(p, chassis, front_acr, back_acr, keycap_local, [pcb_board_param] + pcb_comps_param, hw)

    qa_pngs = compile_typst_and_qa([s1, s2, s3])
    return {
        "pdf": str(PDF_OUT),
        "svgs": [str(s1), str(s2), str(s3)],
        "qa_pngs": [str(q) for q in qa_pngs],
    }


if __name__ == "__main__":
    print(json.dumps(generate_all_drawings(), indent=2))
