"""Single-command deterministic Code-as-CAD + ISO Drawing pipeline for LASTLINK v5.0.

Usage:
    python hardware/scripts/build_all.py

Reads `hardware/params.json` and regenerates:
  1. Watertight B-Rep STEP & STL exports under `hardware/exports/step/` & `hardware/exports/stl/`
  2. Kerf-compensated R12 laser DXFs under `hardware/exports/dxf/`
  3. 3-sheet ISO 128 Vector PDF package `hardware/exports/LASTLINK_TechPack.pdf` + 200 DPI QA PNGs
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_cad
import build_drawings
import build_dxf


def main() -> int:
    t0 = time.time()
    p = build_cad.load_params()

    print("[1/3] Loading KiCad PCB STEP & generating B-Rep 3D CAD exports (.step / .stl)...")
    pcb_solids = build_cad.load_pcb_aligned_solids(p)
    cad_metrics = build_cad.export_all_cad(p, pcb_solids=pcb_solids)

    print("[2/3] Generating 2D laser-cutting DXFs (.dxf)...")
    dxf_metrics = build_dxf.export_all_dxf(p)

    print("[3/3] Generating 3-sheet ISO 128 vector SVG + Typst PDF + 200 DPI QA PNGs...")
    drw_metrics = build_drawings.generate_all_drawings(p, pcb_solids=pcb_solids)

    elapsed = round(time.time() - t0, 2)
    summary = {
        "status": "PASS",
        "elapsed_sec": elapsed,
        "cad_metrics": cad_metrics,
        "dxf_metrics": dxf_metrics,
        "drawings": drw_metrics,
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
