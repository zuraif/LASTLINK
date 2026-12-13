# LASTLINK Slim 31.60 mm Dual-Clear Magnetic Enclosure

Parametric CAD source & fabrication files for the **LASTLINK Shield v5.0** (`71.50 × 124.50 × 31.60 mm`).

## Contents

| File | Purpose |
| :--- | :--- |
| [`stl/chassis_midframe.stl`](./stl/chassis_midframe.stl) | 3D-printed perimeter chassis (print **front-down**, `Z = 0` on bed, support-free) |
| [`stl/button_keycap.stl`](./stl/button_keycap.stl) | Captive tactile plunger keycaps (`9.50 mm` tall for `4.30 mm` `SW_PUSH_6mm`) — **print `3×`** |
| [`stl/front_acrylic_3mm.stl`](./stl/front_acrylic_3mm.stl) | 3D assembly preview of the Front `3 mm` clear acrylic plate |
| [`stl/back_acrylic_3mm.stl`](./stl/back_acrylic_3mm.stl) | 3D assembly preview of the Back `3 mm` clear acrylic plate |
| [`laser/front_acrylic_3mm.dxf`](./laser/front_acrylic_3mm.dxf) | R12 laser DXF (`CUT` + `ENGRAVE_ALIGN` magnet glue circles, `0.075 mm` radial kerf compensated) |
| [`laser/back_acrylic_3mm.dxf`](./laser/back_acrylic_3mm.dxf) | R12 laser DXF (`4 × M2.5` mounting holes, `0.075 mm` radial kerf compensated) |
| [`build_lastlink_enclosure_slim.py`](./build_lastlink_enclosure_slim.py) | Editable CadQuery script (`pip install cadquery`) regenerating all `.step`, `.stl`, and plate geometry |
| [`enclosure_spec.json`](./enclosure_spec.json) | Machine-readable datum, port coordinates, kerf, and fastener BOM |
| [`lastlink_enclosure_slim_stackup.png`](./lastlink_enclosure_slim_stackup.png) | Cross-sectional Z-stackup reference (`Z = 0.00..31.60 mm`) |

## Hardware & Assembly Notes

* **Fasteners & Magnets:**
  * `4 × M2.5 × 14 mm` female–female brass hex standoffs (`B.Cu` PCB → Back Acrylic)
  * `4 × M2.5 × 12 mm` **carbon-steel** (magnetic, non-stainless) pan-head screws (Front pillar seat → brass standoffs)
  * `4 × M2.5 × 6 mm` button-head screws + `4 × M2.5` nylon washers (Back Acrylic → brass standoffs)
  * `4 × Ø6 × 2 mm` N52 neodymium magnets (CA-glued onto inner `ENGRAVE_ALIGN` rings of Front Acrylic)
* **Critical Fit Checks Before Closing:**
  * Solder `D1` (`5 mm` LED) flush and keep `J3` OLED (`83..110 mm`) low-profile (`≤ 9.5 mm` above `F.Cu`) to clear the `10.00 mm` front cavity (`Z = 3.00..13.00 mm`).
  * Trim protruding THT component leads flush and insulate with Kapton tape beneath the rear battery area.
