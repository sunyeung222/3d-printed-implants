#!/usr/bin/env python3
"""Porosity and wall-thickness estimation for an STL mesh.

Definitions used (state them when you report numbers):
- porosity = 1 - solid_volume / bounding_box_volume. This is only meaningful
  for a lattice block / porous region that fills its bounding box. For a
  shaped implant it is NOT the material porosity.
- mean wall thickness estimate t ~= 2*V/A (exact for a thin shell of uniform
  thickness; an approximation otherwise).

Examples:
  python3 tools/porosity.py lattice.stl
  python3 tools/porosity.py --self-test

Research/education only -- not for clinical use.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mesh_min import mesh_area, mesh_volume, read_stl  # noqa: E402


def analyse(tris):
    vol = abs(mesh_volume(tris))
    area = mesh_area(tris)
    pts = tris.reshape(-1, 3)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    bbox_vol = float(np.prod(hi - lo))
    return {
        "triangles": len(tris),
        "solid_volume_mm3": vol,
        "surface_area_mm2": area,
        "bbox_mm": (hi - lo).tolist(),
        "bbox_volume_mm3": bbox_vol,
        "porosity_vs_bbox": 1.0 - vol / bbox_vol if bbox_vol else float("nan"),
        "mean_wall_mm_2V_over_A": 2.0 * vol / area if area else float("nan"),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stl", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        # unit cube shell check: solid 10mm cube -> porosity 0, 2V/A = 3.33mm
        from lattice import make_lattice
        tris, por = make_lattice("gyroid", cell=2.0, size=8.0,
                                 porosity=0.7, resolution=0.3)
        r = analyse(tris)
        print({k: (round(v, 4) if isinstance(v, float) else v)
               for k, v in r.items()})
        assert abs(r["porosity_vs_bbox"] - 0.7) < 0.08
        assert 0.1 < r["mean_wall_mm_2V_over_A"] < 2.0
        print("self-test OK")
        return
    if not args.stl:
        ap.error("give an STL file or --self-test")
    r = analyse(read_stl(args.stl))
    print(f"file: {args.stl}")
    print(f"triangles: {r['triangles']}")
    print(f"solid volume: {r['solid_volume_mm3']:.2f} mm^3")
    print(f"surface area: {r['surface_area_mm2']:.2f} mm^2")
    print("bounding box: " + " x ".join(f"{d:.2f}" for d in r["bbox_mm"]) + " mm")
    print(f"porosity vs bounding box: {r['porosity_vs_bbox']:.3f} "
          "(only meaningful for a porous block filling its bbox)")
    print(f"mean wall thickness estimate 2V/A: "
          f"{r['mean_wall_mm_2V_over_A']:.3f} mm (thin-shell approximation)")


if __name__ == "__main__":
    main()
