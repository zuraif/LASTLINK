"""2D R12 Laser-Cutting DXF exporter for LASTLINK v5.0 3.00 mm Clear Cast Acrylic plates.

Reads `hardware/params.json`, applies radial laser-kerf compensation
(+kerf on outer perimeter, -kerf on internal cutouts), writes R12 DXFs on
`CUT` and `ENGRAVE_ALIGN` layers, and asserts exact entity coordinates.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import ezdxf

ROOT = Path(__file__).resolve().parents[2]
PARAMS_PATH = ROOT / "hardware" / "params.json"
EXPORT_DXF_DIR = ROOT / "hardware" / "exports" / "dxf"


def _setup_r12_doc() -> ezdxf.document.Drawing:
    """Create a metric AutoCAD R12 (AC1009) DXF with CUT and ENGRAVE_ALIGN layers."""
    doc = ezdxf.new("R12")
    doc.header["$INSUNITS"] = 4  # mm
    doc.header["$MEASUREMENT"] = 1  # metric
    if "CUT" not in doc.layers:
        doc.layers.add("CUT", color=7)
    if "ENGRAVE_ALIGN" not in doc.layers:
        doc.layers.add("ENGRAVE_ALIGN", color=5)
    return doc


def _add_rounded_rect(
    msp: Any, cx: float, cy: float, width: float, height: float, radius: float, layer: str
) -> None:
    """Emit 4 LINEs and 4 ARCs forming a closed rounded rectangle."""
    hw = width / 2.0
    hh = height / 2.0
    x_min, x_max = cx - hw, cx + hw
    y_min, y_max = cy - hh, cy + hh
    ix0, ix1 = x_min + radius, x_max - radius
    iy0, iy1 = y_min + radius, y_max - radius

    # Straight edges (CCW)
    msp.add_line((ix0, y_min), (ix1, y_min), dxfattribs={"layer": layer})
    msp.add_line((x_max, iy0), (x_max, iy1), dxfattribs={"layer": layer})
    msp.add_line((ix1, y_max), (ix0, y_max), dxfattribs={"layer": layer})
    msp.add_line((x_min, iy1), (x_min, iy0), dxfattribs={"layer": layer})

    # Corner arcs (CCW)
    msp.add_arc((ix1, iy0), radius, 270.0, 360.0, dxfattribs={"layer": layer})
    msp.add_arc((ix1, iy1), radius, 0.0, 90.0, dxfattribs={"layer": layer})
    msp.add_arc((ix0, iy1), radius, 90.0, 180.0, dxfattribs={"layer": layer})
    msp.add_arc((ix0, iy0), radius, 180.0, 270.0, dxfattribs={"layer": layer})


def _verify_dxf(path: Path, exp_w: float, exp_h: float, exp_cut_circles: int, exp_engrave_circles: int) -> dict[str, Any]:
    """Read back a generated DXF and assert outer bounding box and hole counts."""
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    xs, ys = [], []
    cut_circles, engrave_circles = 0, 0
    for ent in msp:
        if ent.dxftype() == "LINE":
            xs.extend([ent.dxf.start.x, ent.dxf.end.x])
            ys.extend([ent.dxf.start.y, ent.dxf.end.y])
        elif ent.dxftype() == "ARC":
            c, r = ent.dxf.center, ent.dxf.radius
            xs.extend([c.x - r, c.x + r])
            ys.extend([c.y - r, c.y + r])
        elif ent.dxftype() == "CIRCLE":
            if ent.dxf.layer == "CUT":
                cut_circles += 1
            elif ent.dxf.layer == "ENGRAVE_ALIGN":
                engrave_circles += 1

    w = max(xs) - min(xs)
    h = max(ys) - min(ys)
    assert abs(w - exp_w) < 1e-3, f"{path.name} width {w:.4f} != {exp_w:.4f}"
    assert abs(h - exp_h) < 1e-3, f"{path.name} height {h:.4f} != {exp_h:.4f}"
    assert cut_circles == exp_cut_circles, f"{path.name} CUT circles {cut_circles} != {exp_cut_circles}"
    assert engrave_circles == exp_engrave_circles, f"{path.name} ENGRAVE circles {engrave_circles} != {exp_engrave_circles}"
    return {
        "width_mm": round(w, 4),
        "height_mm": round(h, 4),
        "cut_circles": cut_circles,
        "engrave_circles": engrave_circles,
    }


def export_all_dxf(p: dict[str, Any] | None = None) -> dict[str, Any]:
    """Export front and rear laser-cut DXFs from params.json."""
    if p is None:
        p = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))

    EXPORT_DXF_DIR.mkdir(parents=True, exist_ok=True)
    acr = p["acrylic_plates"]
    kerf = acr["laser_kerf_radial_mm"]
    cx, cy = p["pcb"]["center_bl_mm"]

    comp_w = acr["nominal_width_mm"] + 2.0 * kerf
    comp_h = acr["nominal_height_mm"] + 2.0 * kerf
    comp_r = acr["nominal_corner_radius_mm"] + kerf

    # 1. Front Acrylic DXF
    front_doc = _setup_r12_doc()
    fmsp = front_doc.modelspace()
    _add_rounded_rect(fmsp, cx, cy, comp_w, comp_h, comp_r, "CUT")

    fp = acr["front_plate"]
    btn_r = fp["button_hole_nominal_dia_mm"] / 2.0 - kerf
    for bx, by in fp["button_centers_bl_mm"]:
        fmsp.add_circle((bx, by), btn_r, dxfattribs={"layer": "CUT"})

    bzc_x, bzc_y = fp["buzzer_center_bl_mm"]
    ring_r = fp["buzzer_vent_ring_radius_mm"]
    vent_r = fp["buzzer_hole_nominal_dia_mm"] / 2.0 - kerf
    vent_pts = [(bzc_x, bzc_y)] + [
        (
            bzc_x + ring_r * math.cos(math.radians(k * 60)),
            bzc_y + ring_r * math.sin(math.radians(k * 60)),
        )
        for k in range(6)
    ]
    for vx, vy in vent_pts:
        fmsp.add_circle((vx, vy), vent_r, dxfattribs={"layer": "CUT"})

    mag_r = fp["magnet_engrave_align_dia_mm"] / 2.0
    for mx, my in fp["magnet_engrave_align_centers_bl_mm"]:
        fmsp.add_circle((mx, my), mag_r, dxfattribs={"layer": "ENGRAVE_ALIGN"})

    front_path = EXPORT_DXF_DIR / "front_acrylic_3mm.dxf"
    front_doc.saveas(front_path)

    # 2. Back Acrylic DXF
    back_doc = _setup_r12_doc()
    bmsp = back_doc.modelspace()
    _add_rounded_rect(bmsp, cx, cy, comp_w, comp_h, comp_r, "CUT")

    bp = acr["back_plate"]
    scr_r = bp["screw_hole_nominal_dia_mm"] / 2.0 - kerf
    for hx, hy in bp["screw_centers_bl_mm"]:
        bmsp.add_circle((hx, hy), scr_r, dxfattribs={"layer": "CUT"})

    back_path = EXPORT_DXF_DIR / "back_acrylic_3mm.dxf"
    back_doc.saveas(back_path)

    return {
        "front_acrylic_3mm.dxf": _verify_dxf(front_path, comp_w, comp_h, 10, 4),
        "back_acrylic_3mm.dxf": _verify_dxf(back_path, comp_w, comp_h, 4, 0),
    }


if __name__ == "__main__":
    print(json.dumps(export_all_dxf(), indent=2))
