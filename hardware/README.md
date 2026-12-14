# LASTLINK v5.0 Mechanical CAD & Manufacturing Documentation Pipeline

Deterministic **Code-as-CAD + ISO 128 Vector Engineering Drawing** pipeline for the **LASTLINK v5.0 Slim 31.60 mm Dual-Clear Handheld Transceiver Enclosure**.

---

## Single Source of Truth & Regeneration

All enclosure, laser-cut acrylic, hardware, and drawing dimensions are governed by [`hardware/params.json`](./params.json) (extracted and reconciled from `hardware/kicad/LASTLINK'.kicad_pcb`, `exports/lastlink_board.step`, `enclosure/`, `docs/MECHANICAL_SPEC.md`, and `GEMINI.md`).

To regenerate all 3D B-Rep models, watertight STLs, kerf-compensated laser DXFs, and the 3-sheet A3 ISO 128 PDF drawing package, run:

```powershell
python hardware/scripts/build_all.py
```

### Dependencies
- `cadquery`, `trimesh`, `ezdxf`, `shapely`, `typst`, `pypdfium2`, `vtk`, `numpy`, `Pillow`

---

## Manufacturing Deliverables Guide (`hardware/exports/`)

### 1. 3D Printing (FDM — `PETG` / `PLA+`)
Print orientation: **front-down (`Z = 0.00 mm` on build plate)**, support-free (`0` supports), `>= 2.0 mm` perimeter walls.

| File | Qty | Notes |
| :--- | :---: | :--- |
| [`exports/stl/chassis_midframe.stl`](./exports/stl/chassis_midframe.stl) (or [`step/chassis_midframe.step`](./exports/step/chassis_midframe.step)) | `1×` | Watertight manifold (`0` open/non-manifold edges), `71.50 × 124.50 × 31.60 mm`, wall-fused `H1`–`H4` corner pillars, `0.80 mm` outer chamfers, orthogonal `USB-C` / `Micro-USB` / `SMA` / stepped `SW4` ports |
| [`exports/stl/button_keycap.stl`](./exports/stl/button_keycap.stl) (or [`step/button_keycap.step`](./exports/step/button_keycap.step)) | `3×` | Tactile plungers (`Ø4.85 mm` barrel, `Ø7.80 mm` flange, `9.50 mm` tall, `0.80 mm` proud above front bezel) |

### 2. Laser Cutting (`3.00 mm` Clear Cast Acrylic / PMMA)
Both DXFs are AutoCAD R12 metric profiles compensated for **`0.15 mm` total laser beam width (`±0.075 mm` radial kerf)**.

| File | Qty | Layers | Notes |
| :--- | :---: | :--- | :--- |
| [`exports/dxf/front_acrylic_3mm.dxf`](./exports/dxf/front_acrylic_3mm.dxf) | `1×` | `CUT`, `ENGRAVE_ALIGN` | Nominal `66.70 × 119.70 mm` (`R5.85`); `3× Ø5.15 mm` button holes (`SW2, SW3, SW1`); `7× Ø2.00 mm` hexagonal buzzer rosette (`BZ1`); `4× Ø6.00 mm` magnet alignment rings |
| [`exports/dxf/back_acrylic_3mm.dxf`](./exports/dxf/back_acrylic_3mm.dxf) | `1×` | `CUT` | Nominal `66.70 × 119.70 mm` (`R5.85`); `4× Ø2.80 mm` M2.5 mounting holes (`H1`–`H4`) |

*(3D reference previews: [`exports/stl/front_acrylic_3mm.stl`](./exports/stl/front_acrylic_3mm.stl), [`exports/stl/back_acrylic_3mm.stl`](./exports/stl/back_acrylic_3mm.stl), and full colored assembly [`exports/step/lastlink_assembly.step`](./exports/step/lastlink_assembly.step).)*

### 3. PCB Fabrication & Assembly (`KiCad 8`)
- Source project: [`hardware/kicad/LASTLINK'.kicad_pro`](./kicad/LASTLINK'.kicad_pro) / [`.kicad_pcb`](./kicad/LASTLINK'.kicad_pcb) / [`.kicad_sch`](./kicad/LASTLINK'.kicad_sch)
- Production Gerbers & drill file: [`../exports/gerbers/`](../exports/gerbers/) (`65.00 × 118.00 × 1.60 mm`, 2-layer FR-4)
- PCB 3D STEP model: [`../exports/lastlink_board.step`](../exports/lastlink_board.step)
- **Critical Assembly Gate:** Solder `D1` (`5 mm` status LED) and `J3` (`0.96"` OLED) flush (`<= 9.50 mm` above `F.Cu`) to clear the `10.00 mm` front UI cavity (`Z = 3.00..13.00 mm`).

### 4. Manufacturer Technical Drawing Package (`ISO 128` / `ISO 2768-m`)
- [`exports/LASTLINK_TechPack.pdf`](./exports/LASTLINK_TechPack.pdf) — 3-sheet A3 vector drawing package:
  - **Sheet 1:** Master Assembly, 3rd-Angle Orthographic Multi-View (`1:1`), and High-Contrast Shaded 3D Isometric Render
  - **Sheet 2:** Cross-Sectional Mechanical Stackup (`Section A-A` Pillar/Magnet/Screw/Standoff Stackup, `Section B-B` Stepped `SW4` & Tactile Keycap, `Section C-C` Longitudinal RF/USB/LiPo, and `XY` Plan View)
  - **Sheet 3:** Exploded Isometric Component Detail with Hatched Cutaways (`①`–`⑪`), Structured BOM, and First Article / IQC Sign-Off Table

---

## Script Architecture (`hardware/scripts/`)

| Script | Purpose |
| :--- | :--- |
| [`build_all.py`](./scripts/build_all.py) | Single-command orchestrator running all exports and verification assertions |
| [`build_cad.py`](./scripts/build_cad.py) | CadQuery B-Rep builder, STEP/STL exporter, and watertightness/bounds verifier |
| [`build_dxf.py`](./scripts/build_dxf.py) | Kerf-compensated R12 laser DXF generator and entity verifier |
| [`render_iso_3d.py`](./scripts/render_iso_3d.py) | High-DPI VTK offscreen shaded isometric CAD renderer |
| [`svg_iso.py`](./scripts/svg_iso.py) | ISO 128 SVG drafting primitives, OCP `HLRBRep_Algo` projector, and B-Rep cut-face hatcher |
| [`build_drawings.py`](./scripts/build_drawings.py) | 3-sheet A3 SVG builder, Typst PDF compiler, and 200 DPI `pypdfium2` QA renderer |
