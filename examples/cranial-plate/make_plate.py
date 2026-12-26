#!/usr/bin/env python3
"""Generate a SYNTHETIC cranial plate (spherical cap shell with screw holes).

This is a procedurally generated geometric model for software demonstration.
It is NOT patient data, NOT derived from any CT scan, and NOT a medical
device design. Do not use it clinically.

Geometry: spherical cap shell, outer radius R, thickness t, cap (defect)
radius a, with n screw holes of diameter d on a bolt circle. Built from a
signed-distance field + marching tetrahedra (tools/mesh_min.py).

Usage: python3 examples/cranial-plate/make_plate.py [--out plate.stl]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
from mesh_min import cleanup, marching_tetrahedra, mesh_volume, write_stl  # noqa: E402


def plate_field(X, Y, Z, R=85.0, thickness=4.0, cap_radius=45.0,
                n_holes=6, hole_d=3.0, bolt_radius=38.0):
    """SDF-like field; solid where < 0. Sphere centre at origin, cap on +Z."""
    r = np.sqrt(X ** 2 + Y ** 2 + Z ** 2)
    shell = np.maximum(r - R, (R - thickness) - r)          # spherical shell
    radial = np.sqrt(X ** 2 + Y ** 2)
    cap = radial - cap_radius                               # cap extent
    # keep only the upper cap (avoid the mirrored lower shell)
    cap = np.maximum(cap, -(Z - (R - thickness) * 0.5))
    f = np.maximum(shell, cap)
    for k in range(n_holes):                                # screw holes
        ang = 2 * np.pi * k / n_holes
        hx, hy = bolt_radius * np.cos(ang), bolt_radius * np.sin(ang)
        # hole axis along the local sphere normal approx: vertical cylinder
        # is adequate for this synthetic demo and is stated as such
        hole = np.hypot(X - hx, Y - hy) - hole_d / 2.0
        f = np.maximum(f, -hole)
    return f


def make_plate(resolution=0.6, **kw):
    R = kw.get("R", 85.0)
    a = kw.get("cap_radius", 45.0)
    z_top = R + 2
    z_bot = np.sqrt(max(R ** 2 - a ** 2, 1.0)) - 8
    xs = np.arange(-a - 3, a + 3 + resolution, resolution)
    zs = np.arange(z_bot, z_top + resolution, resolution)
    X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij")
    # tiny offset avoids degenerate triangles where the field is exactly 0
    # on grid points (symmetric geometry)
    vals = plate_field(X, Y, Z, **kw) + 1e-6
    vals = np.pad(vals, 1, constant_values=1.0)
    origin = (xs[0] - resolution, xs[0] - resolution, zs[0] - resolution)
    tris = marching_tetrahedra(vals, origin, (resolution,) * 3)
    # shift so the plate rim sits near z=0 for printing/simulation convenience
    tris[:, :, 2] -= z_bot + 8 - 2
    return tris


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "plate.stl"))
    ap.add_argument("--resolution", type=float, default=0.6)
    args = ap.parse_args()
    tris = make_plate(resolution=args.resolution)
    write_stl(args.out, tris)
    pts = tris.reshape(-1, 3)
    size = pts.max(axis=0) - pts.min(axis=0)
    print(f"synthetic cranial plate -> {args.out}")
    print(f"triangles: {len(tris)}, volume: {abs(mesh_volume(tris)):.1f} mm^3, "
          f"bbox: {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm")
    print("NOTE: synthetic geometry, not patient data, not for clinical use.")


if __name__ == "__main__":
    main()
