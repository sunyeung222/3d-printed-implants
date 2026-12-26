#!/usr/bin/env python3
"""Parametric lattice generator (gyroid / diamond TPMS, cubic strut).

Generates a lattice block as binary STL using signed-distance / implicit
fields + marching tetrahedra. Pure Python + numpy.

Examples:
  python3 tools/lattice.py --type gyroid --cell 2.0 --size 10 --porosity 0.7 --out gyroid.stl
  python3 tools/lattice.py --type cubic  --cell 2.0 --size 10 --strut 0.4 --out cubic.stl
  python3 tools/lattice.py --self-test

Research/education only -- not for clinical use. Porosity here is the
voxel-estimated void fraction of the generated block; verify printed parts
by measurement (e.g. gravimetric / micro-CT), do not trust the nominal value.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mesh_min import cleanup, marching_tetrahedra, mesh_volume, write_stl  # noqa: E402


def field(kind, X, Y, Z, cell, param):
    """Implicit field; solid where field < 0. param = threshold or strut radius."""
    w = 2 * np.pi / cell
    if kind == "gyroid":
        f = (np.sin(w * X) * np.cos(w * Y) + np.sin(w * Y) * np.cos(w * Z)
             + np.sin(w * Z) * np.cos(w * X))
        return f - param
    if kind == "diamond":
        f = (np.sin(w * X) * np.sin(w * Y) * np.sin(w * Z)
             + np.sin(w * X) * np.cos(w * Y) * np.cos(w * Z)
             + np.cos(w * X) * np.sin(w * Y) * np.cos(w * Z)
             + np.cos(w * X) * np.cos(w * Y) * np.sin(w * Z))
        return f - param
    if kind == "cubic":
        # distance to the nearest grid line (struts along x/y/z through cell corners)
        def fold(a):
            return np.abs(((a / cell) % 1.0) - 0.5) * cell  # 0 at cell centre planes
        dx, dy, dz = fold(X), fold(Y), fold(Z)
        # struts run along edges: distance in the two perpendicular folded axes,
        # measured from the edge lines where folded coords are maximal (cell/2)
        ex, ey, ez = cell / 2 - dx, cell / 2 - dy, cell / 2 - dz
        d = np.minimum(np.minimum(np.hypot(ey, ez), np.hypot(ex, ez)),
                       np.hypot(ex, ey))
        return d - param
    raise ValueError(kind)


def make_lattice(kind, cell=2.0, size=10.0, porosity=None, strut=None,
                 threshold=None, resolution=0.25):
    """Return (triangles, achieved_porosity_voxel_estimate)."""
    n = int(round(size / resolution)) + 1
    ax = np.linspace(0, size, n)
    X, Y, Z = np.meshgrid(ax, ax, ax, indexing="ij")
    if kind == "cubic":
        param = (strut if strut is not None else 0.4) / 2.0
        vals = field(kind, X, Y, Z, cell, param)
    else:
        if threshold is None:
            target_solid = 1.0 - (porosity if porosity is not None else 0.7)
            base = field(kind, X, Y, Z, cell, 0.0)
            lo, hi = -2.0, 2.0
            for _ in range(40):  # bisect threshold for target solid fraction
                mid = 0.5 * (lo + hi)
                if (base < mid).mean() < target_solid:
                    lo = mid
                else:
                    hi = mid
            threshold = 0.5 * (lo + hi)
        vals = field(kind, X, Y, Z, cell, threshold)
    # intersect with the block [0,size]^3 so boundary faces are planar
    def outside(a):
        return np.maximum(np.maximum(-a, a - size), 0.0)
    box = np.sqrt(outside(X) ** 2 + outside(Y) ** 2 + outside(Z) ** 2)
    inside_dist = np.minimum(np.minimum(X, size - X),
                             np.minimum(np.minimum(Y, size - Y),
                                        np.minimum(Z, size - Z)))
    box_sdf = np.where(box > 0, box, -inside_dist)
    vals = np.maximum(vals, box_sdf)
    # pad with outside values so the block boundary is closed
    vals = np.pad(vals, 1, constant_values=1.0)
    tris = marching_tetrahedra(vals, (-resolution,) * 3, (resolution,) * 3)
    vol = abs(mesh_volume(tris))
    achieved = 1.0 - vol / size ** 3
    # correction passes: voxel fraction != mesh volume fraction near the
    # block boundary; nudge the threshold and regenerate (max 3 passes)
    for _ in range(3):
        if kind == "cubic" or porosity is None or abs(achieved - porosity) <= 0.02:
            break
        threshold = threshold + (achieved - porosity) * 2.0
        vals = field(kind, X, Y, Z, cell, threshold)
        vals = np.maximum(vals, box_sdf)
        vals = np.pad(vals, 1, constant_values=1.0)
        tris = marching_tetrahedra(vals, (-resolution,) * 3, (resolution,) * 3)
        achieved = 1.0 - abs(mesh_volume(tris)) / size ** 3
    return tris, achieved


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--type", choices=["gyroid", "diamond", "cubic"], default="gyroid")
    ap.add_argument("--cell", type=float, default=2.0, help="unit cell size, mm")
    ap.add_argument("--size", type=float, default=10.0, help="block edge, mm")
    ap.add_argument("--porosity", type=float, default=None,
                    help="target void fraction 0-1 (TPMS types)")
    ap.add_argument("--strut", type=float, default=None,
                    help="strut diameter, mm (cubic)")
    ap.add_argument("--resolution", type=float, default=0.25, help="voxel size, mm")
    ap.add_argument("--out", default="lattice.stl")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        for kind, kw in [("gyroid", {"porosity": 0.7}),
                         ("diamond", {"porosity": 0.6}),
                         ("cubic", {"strut": 0.4})]:
            tris, por = make_lattice(kind, cell=2.0, size=8.0, resolution=0.3, **kw)
            assert len(tris) > 100, kind
            print(f"self-test {kind}: {len(tris)} triangles, "
                  f"porosity={por:.3f}")
            if "porosity" in kw:
                assert abs(por - kw["porosity"]) < 0.08, (kind, por)
        print("self-test OK")
        return
    tris, por = make_lattice(args.type, args.cell, args.size,
                             porosity=args.porosity, strut=args.strut,
                             resolution=args.resolution)
    write_stl(args.out, tris)
    print(f"{args.type} cell={args.cell}mm size={args.size}mm -> {args.out}: "
          f"{len(tris)} triangles, estimated porosity {por:.3f} "
          f"(voxel/mesh estimate, verify by measurement)")


if __name__ == "__main__":
    main()
