#!/usr/bin/env python3
"""Render README figures with matplotlib (programmatic rendering, no AI images).

Outputs docs/images/cranial-plate.svg and docs/images/lattice.svg.
If plate.log (FEBio output) exists, also docs/images/febio-displacement.svg.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
from mesh_min import read_stl  # noqa: E402


def render_mesh(tris, path, title, max_tris=350):
    if len(tris) > max_tris:
        idx = np.linspace(0, len(tris) - 1, max_tris).astype(int)
        tris = tris[idx]
    fig = plt.figure(figsize=(6, 5))
    ax = fig.add_subplot(111, projection="3d")
    coll = Poly3DCollection(tris, alpha=0.9, linewidths=0)
    coll.set_facecolor("#7fb3d5")
    ax.add_collection3d(coll)
    pts = tris.reshape(-1, 3)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(hi - lo)
    ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)"); ax.set_zlabel("z (mm)")
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


def main():
    img = os.path.join(ROOT, "docs", "images")
    os.makedirs(img, exist_ok=True)
    plate = os.path.join(HERE, "plate.stl")
    if os.path.exists(plate):
        render_mesh(read_stl(plate), os.path.join(img, "cranial-plate.svg"),
                    "Synthetic cranial plate (procedural, not patient data)")
    from lattice import make_lattice
    tris, por = make_lattice("gyroid", cell=2.0, size=8.0, porosity=0.7,
                             resolution=0.3)
    render_mesh(tris, os.path.join(img, "lattice.svg"),
                f"Gyroid lattice, cell 2 mm, porosity ~{por:.2f} (tools/lattice.py)")
    log = os.path.join(HERE, "plate.log")
    if os.path.exists(log):
        from febio_plate import build_mesh, parse_log
        nodes, _, _, _ = build_mesh()
        disp = parse_log(log)
        ids = sorted(disp)
        xyz = np.array([nodes[i - 1] for i in ids])
        mag = np.array([np.linalg.norm(disp[i]) for i in ids])
        fig, ax = plt.subplots(figsize=(6, 5))
        sc = ax.scatter(xyz[:, 0], xyz[:, 1], c=mag, s=8, rasterized=True, cmap="viridis")
        fig.colorbar(sc, ax=ax, label="|displacement| (mm)")
        ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
        ax.set_aspect("equal")
        ax.set_title("FEBio demo: synthetic plate, 10 kPa pressure, "
                     "rim fixed\n(illustrative only, not a clinical result)",
                     fontsize=10)
        fig.tight_layout()
        out = os.path.join(img, "febio-displacement.svg")
        fig.savefig(out, dpi=80)
        plt.close(fig)
        print("wrote", out, f"max|u|={mag.max():.4f} mm")


if __name__ == "__main__":
    main()
