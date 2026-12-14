"""High-resolution VTK offscreen shaded 3D assembly renderer for LASTLINK TechPack Sheet 1.

Loads the exact B-Rep CAD parts & KiCad PCB STEP assembly, converts from the
enclosure datum (X right, Y up, Z into page) into right-handed camera space
(Z' = -Z out of page), applies studio lighting, clear acrylic translucency,
metallic brass/nickel, dark charcoal chassis, FR-4 green PCB, and crisp dark
CAD feature edges, and exports a high-DPI PNG.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cadquery as cq
import vtk
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

import build_cad

ROOT = Path(__file__).resolve().parents[2]


def _cq_shapes_to_vtk_polydata(shapes: list[cq.Shape], linear_deflection: float = 0.06) -> vtk.vtkPolyData:
    """Tessellate B-Rep shapes into right-handed VTK space (X, Y, -Z) with outward winding."""
    points = vtk.vtkPoints()
    polys = vtk.vtkCellArray()
    pt_offset = 0

    for sh in shapes:
        wrapped = sh.wrapped if hasattr(sh, "wrapped") else sh
        BRepMesh_IncrementalMesh(wrapped, linear_deflection, False, 0.20, True)
        exp = TopExp_Explorer(wrapped, TopAbs_FACE)
        while exp.More():
            face = TopoDS.Face_s(exp.Current())
            loc = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(face, loc)
            if tri is not None:
                trsf = loc.Transformation()
                nb_nodes = tri.NbNodes()
                nb_tris = tri.NbTriangles()
                # Reflection Z -> -Z flips winding, so reverse normal orientation parity
                is_reversed = face.Orientation() == 1
                for i in range(1, nb_nodes + 1):
                    p = tri.Node(i).Transformed(trsf)
                    points.InsertNextPoint(p.X(), p.Y(), -p.Z())
                for t in range(1, nb_tris + 1):
                    n1, n2, n3 = tri.Triangle(t).Get()
                    cell = vtk.vtkTriangle()
                    if is_reversed:
                        cell.GetPointIds().SetId(0, pt_offset + n1 - 1)
                        cell.GetPointIds().SetId(1, pt_offset + n2 - 1)
                        cell.GetPointIds().SetId(2, pt_offset + n3 - 1)
                    else:
                        cell.GetPointIds().SetId(0, pt_offset + n1 - 1)
                        cell.GetPointIds().SetId(1, pt_offset + n3 - 1)
                        cell.GetPointIds().SetId(2, pt_offset + n2 - 1)
                    polys.InsertNextCell(cell)
                pt_offset += nb_nodes
            exp.Next()

    pd = vtk.vtkPolyData()
    pd.SetPoints(points)
    pd.SetPolys(polys)
    return pd


def _add_part_actor(
    ren: vtk.vtkRenderer,
    shapes: list[cq.Shape],
    color: tuple[float, float, float],
    *,
    opacity: float = 1.0,
    specular: float = 0.35,
    specular_power: float = 28.0,
    diffuse: float = 0.78,
    ambient: float = 0.22,
    edge_color: tuple[float, float, float] | None = (0.06, 0.06, 0.07),
    edge_width: float = 1.4,
    feature_angle: float = 42.0,
    deflection: float = 0.05,
) -> None:
    """Add shaded mesh actor plus clean CAD feature-edge wireframe overlay to VTK renderer."""
    raw_pd = _cq_shapes_to_vtk_polydata(shapes, linear_deflection=deflection)

    clean = vtk.vtkCleanPolyData()
    clean.SetInputData(raw_pd)
    clean.Update()

    normals = vtk.vtkPolyDataNormals()
    normals.SetInputConnection(clean.GetOutputPort())
    normals.SetFeatureAngle(feature_angle)
    normals.SplittingOn()
    normals.ConsistencyOn()
    normals.AutoOrientNormalsOn()
    normals.ComputePointNormalsOn()
    normals.Update()

    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normals.GetOutputPort())
    mapper.ScalarVisibilityOff()

    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop = actor.GetProperty()
    prop.SetColor(*color)
    prop.SetOpacity(opacity)
    prop.SetSpecular(specular)
    prop.SetSpecularPower(specular_power)
    prop.SetDiffuse(diffuse)
    prop.SetAmbient(ambient)
    ren.AddActor(actor)

    if edge_color is not None:
        fe = vtk.vtkFeatureEdges()
        fe.SetInputConnection(clean.GetOutputPort())
        fe.BoundaryEdgesOff()
        fe.NonManifoldEdgesOff()
        fe.ManifoldEdgesOff()
        fe.FeatureEdgesOn()
        fe.SetFeatureAngle(feature_angle)
        fe.Update()

        emapper = vtk.vtkPolyDataMapper()
        emapper.SetInputConnection(fe.GetOutputPort())
        emapper.ScalarVisibilityOff()
        emapper.SetResolveCoincidentTopologyToPolygonOffset()
        emapper.SetRelativeCoincidentTopologyPolygonOffsetParameters(-1.5, -1.5)

        eactor = vtk.vtkActor()
        eactor.SetMapper(emapper)
        eprop = eactor.GetProperty()
        eprop.SetColor(*edge_color)
        eprop.SetLineWidth(edge_width)
        eprop.SetOpacity(min(1.0, opacity + 0.45) if opacity < 1.0 else 1.0)
        eprop.SetAmbient(1.0)
        eprop.SetDiffuse(0.0)
        eprop.SetSpecular(0.0)
        ren.AddActor(eactor)


def render_shaded_assembly_iso(
    p: dict[str, Any],
    out_png: Path,
    *,
    pcb_solids: list[cq.Shape] | None = None,
) -> Path:
    """Render high-contrast shaded isometric assembly image directly from B-Rep CAD parts."""
    out_png.parent.mkdir(parents=True, exist_ok=True)

    chassis = build_cad.build_chassis_midframe(p).solids().vals()
    front_acr = build_cad.build_front_acrylic(p).solids().vals()
    back_acr = build_cad.build_back_acrylic(p).solids().vals()
    keycap = build_cad.build_button_keycap(p)
    keycaps = [
        build_cad.place_keycap_in_assembly(keycap, bx, by, p)
        for bx, by in p["acrylic_plates"]["front_plate"]["button_centers_bl_mm"]
    ]
    if pcb_solids is None:
        pcb_solids = build_cad.load_pcb_aligned_solids(p)
    hw = build_cad.build_hardware_solids(p)

    pcb_sorted = sorted(pcb_solids, key=lambda s: s.Volume(), reverse=True)
    pcb_board = [pcb_sorted[0]]
    pcb_comps = pcb_sorted[1:]

    ren = vtk.vtkRenderer()
    ren.SetBackground(1.0, 1.0, 1.0)

    # Add opaque parts first, translucent acrylic parts last (painter's order, zero GL depth-peeling bugs)
    _add_part_actor(ren, chassis, (0.21, 0.23, 0.26), opacity=1.0, specular=0.35, edge_color=(0.05, 0.05, 0.06), edge_width=1.6)
    _add_part_actor(ren, keycaps, (0.28, 0.30, 0.34), opacity=1.0, specular=0.45, edge_color=(0.05, 0.05, 0.06), edge_width=1.4)
    _add_part_actor(ren, pcb_board, (0.09, 0.48, 0.24), opacity=1.0, specular=0.25, edge_color=(0.04, 0.22, 0.10), edge_width=1.1, deflection=0.08)
    _add_part_actor(ren, pcb_comps, (0.20, 0.22, 0.25), opacity=1.0, specular=0.42, edge_color=(0.06, 0.06, 0.08), edge_width=0.9, deflection=0.10)
    _add_part_actor(ren, hw["magnets"], (0.78, 0.81, 0.85), opacity=1.0, specular=0.75, specular_power=50, edge_color=(0.20, 0.22, 0.25), edge_width=1.1)
    _add_part_actor(ren, hw["front_screws"], (0.14, 0.15, 0.17), opacity=1.0, specular=0.60, edge_color=(0.04, 0.04, 0.04), edge_width=1.0)
    _add_part_actor(ren, hw["standoffs"], (0.82, 0.62, 0.20), opacity=1.0, specular=0.72, specular_power=45, edge_color=(0.25, 0.18, 0.04), edge_width=1.1)
    _add_part_actor(ren, hw["sma_bulkhead"], (0.85, 0.64, 0.20), opacity=1.0, specular=0.80, specular_power=55, edge_color=(0.24, 0.16, 0.04), edge_width=1.4)
    _add_part_actor(ren, back_acr, (0.68, 0.85, 0.96), opacity=0.18, specular=0.65, edge_color=(0.15, 0.28, 0.40), edge_width=1.1, feature_angle=55.0)
    _add_part_actor(ren, front_acr, (0.74, 0.88, 0.98), opacity=0.18, specular=0.75, specular_power=60, edge_color=(0.12, 0.24, 0.36), edge_width=1.4, feature_angle=55.0)

    cx, cy = p["pcb"]["center_bl_mm"]
    cz = -p["z_stackup"]["total_height_mm"] / 2.0  # Because Z' = -Z
    for pos, intensity in (
        ((cx - 190.0, cy + 200.0, 240.0), 0.95),
        ((cx + 210.0, cy - 140.0, 180.0), 0.48),
        ((cx, cy + 180.0, -220.0), 0.30),
    ):
        light = vtk.vtkLight()
        light.SetPosition(*pos)
        light.SetFocalPoint(cx, cy, cz)
        light.SetIntensity(intensity)
        ren.AddLight(light)

    # Isometric Front-Left-Top camera in right-handed (X, Y, -Z):
    # Camera at (-X, +Y, +Z') places Left wall (SW4) on LEFT, Front (Z'=0) toward viewer, Top (Brass SMA) on TOP!
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(cx, cy + 2.0, cz)
    cam.SetPosition(cx - 210.0, cy + 165.0, cz + 235.0)
    cam.SetViewUp(0.0, 1.0, 0.0)
    cam.ParallelProjectionOn()
    ren.ResetCamera()
    cam.Zoom(1.03)

    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.SetMultiSamples(8)
    rw.AddRenderer(ren)
    rw.SetSize(1800, 2100)
    rw.Render()

    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(rw)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    w2i.Update()

    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(out_png))
    writer.SetInputConnection(w2i.GetOutputPort())
    writer.Write()
    return out_png


if __name__ == "__main__":
    params = build_cad.load_params()
    out = ROOT / "hardware" / "exports" / "svg" / "iso_shaded_assembly.png"
    render_shaded_assembly_iso(params, out)
    print("Rendered:", out)
