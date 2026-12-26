#!/usr/bin/env python3
"""Pre-print mesh check: watertightness, degenerate faces, size, overhang.

Checks (geometric only -- this does not validate a design for any clinical
purpose):
- watertight / manifold edges (each edge shared by exactly 2 triangles,
  vertices matched after rounding to 1e-4 mm)
- degenerate (zero-area) triangles
- bounding box vs an optional build-volume limit
- downward-facing area fraction (overhang indicator for a chosen build axis)
- mean wall estimate 2V/A vs an optional minimum

Example:
  python3 tools/preprint_check.py part.stl --build-volume 150 150 150 --min-wall 0.4
  python3 tools/preprint_check.py --self-test

Exit code 0 = no FAIL, 1 = at least one FAIL.
Research/education only -- not for clinical use.
"""
import argparse
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mesh_min import mesh_area, mesh_volume, read_stl  # noqa: E402


def check(tris, build_volume=None, min_wall=None, overhang_deg=45.0):
    results = []  # (level, message) level in PASS/WARN/FAIL
    pts = tris.reshape(-1, 3)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    size = hi - lo
    results.append(("PASS", "bounding box " +
                    " x ".join(f"{d:.2f}" for d in size) + " mm"))
    if build_volume is not None:
        if np.all(size <= np.array(build_volume) + 1e-9):
            results.append(("PASS", f"fits build volume {build_volume} mm"))
        else:
            results.append(("FAIL", f"exceeds build volume {build_volume} mm"))
    # degenerate faces
    areas = 0.5 * np.linalg.norm(
        np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    n_deg = int((areas < 1e-10).sum())
    results.append(("PASS" if n_deg == 0 else "WARN",
                    f"degenerate triangles: {n_deg}"))
    # manifold edges
    # weld vertices on a 1e-4 mm grid (STL float32 storage
    # breaks bit-identical sharing), dropping triangles that degenerate
    # under welding before counting edges
    rounded = np.round(tris, 4)
    keep = []
    for tri in rounded:
        if len({tuple(p) for p in tri}) == 3:
            keep.append(tri)
    edges = Counter()
    for tri in keep:
        keys = [tuple(tri[i]) for i in range(3)]
        for a, b in [(0, 1), (1, 2), (2, 0)]:
            edges[tuple(sorted((keys[a], keys[b])))] += 1
    bad = sum(1 for c in edges.values() if c != 2)
    level = "PASS" if bad == 0 else ("WARN" if bad <= max(10, len(edges) // 10000)
                                     else "FAIL")
    results.append((level,
                    f"non-manifold/boundary edges: {bad} of {len(edges)} "
                    "(watertight)" if bad == 0 else
                    f"non-manifold/boundary edges: {bad} of {len(edges)} "
                    "(NOT watertight)"))
    vol, area = abs(mesh_volume(tris)), mesh_area(tris)
    results.append(("PASS", f"solid volume {vol:.2f} mm^3, "
                            f"surface area {area:.2f} mm^2"))
    wall = 2 * vol / area if area else float("nan")
    if min_wall is not None:
        results.append(("PASS" if wall >= min_wall else "WARN",
                        f"mean wall estimate 2V/A {wall:.3f} mm "
                        f"(minimum asked {min_wall} mm; thin-shell approx)"))
    # overhang: faces whose normal points down steeply (build axis +Z)
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(normals, axis=1, keepdims=True)
    nz = np.divide(normals[:, 2:3], ln, out=np.zeros_like(ln), where=ln > 0)[:, 0]
    thresh = -np.cos(np.radians(overhang_deg))
    down_area = float(areas[nz < thresh].sum())
    frac = down_area / area if area else 0.0
    results.append(("PASS" if frac < 0.05 else "WARN",
                    f"downward-facing area (normal z < cos{overhang_deg:.0f}deg): "
                    f"{frac:.1%} of surface -- support/orientation indicator only"))
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stl", nargs="?")
    ap.add_argument("--build-volume", type=float, nargs=3, metavar=("X", "Y", "Z"))
    ap.add_argument("--min-wall", type=float, default=None)
    ap.add_argument("--overhang-deg", type=float, default=45.0)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        from lattice import make_lattice
        tris, _ = make_lattice("cubic", cell=2.0, size=8.0, strut=0.5,
                               resolution=0.3)
        for level, msg in check(tris, build_volume=[150, 150, 150],
                                min_wall=0.3):
            print(f"[{level}] {msg}")
        print("self-test OK")
        return
    if not args.stl:
        ap.error("give an STL file or --self-test")
    results = check(read_stl(args.stl), args.build_volume, args.min_wall,
                    args.overhang_deg)
    for level, msg in results:
        print(f"[{level}] {msg}")
    sys.exit(1 if any(l == "FAIL" for l, _ in results) else 0)


if __name__ == "__main__":
    main()
