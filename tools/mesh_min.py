"""Minimal mesh utilities: binary STL I/O and marching-tetrahedra isosurface.

Pure Python + numpy. Part of the 3d-printed-implants repository.
Research/education only -- not for clinical use.
"""
import struct

import numpy as np


def write_stl(path, triangles):
    """Write binary STL. triangles: (n, 3, 3) float array (mm)."""
    tris = np.asarray(triangles, dtype=np.float64)
    n = len(tris)
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, ln, out=np.zeros_like(normals), where=ln > 0)
    with open(path, "wb") as f:
        f.write(b"synthetic/research mesh - not for clinical use".ljust(80, b"\0"))
        f.write(struct.pack("<I", n))
        rec = np.zeros(n, dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])
        rec["n"] = normals.astype("<f4")
        rec["v"] = tris.reshape(n, 9).astype("<f4")
        f.write(rec.tobytes())
    return n


def read_stl(path):
    """Read binary or ASCII STL -> (n, 3, 3) float64 array."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) >= 84:
        n = struct.unpack("<I", data[80:84])[0]
        if len(data) == 84 + 50 * n:
            rec = np.frombuffer(data[84:], dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])
            return rec["v"].astype(np.float64).reshape(-1, 3, 3)
    verts = []
    for line in data.decode("utf-8", "ignore").splitlines():
        parts = line.split()
        if len(parts) == 4 and parts[0] == "vertex":
            verts.append([float(x) for x in parts[1:]])
    return np.array(verts, dtype=np.float64).reshape(-1, 3, 3)


def mesh_volume(tris):
    """Signed volume (mm^3) via divergence theorem."""
    return float(np.einsum("ij,ij->i", tris[:, 0],
                           np.cross(tris[:, 1], tris[:, 2])).sum() / 6.0)


def mesh_area(tris):
    return float(0.5 * np.linalg.norm(
        np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1).sum())


# 6 tetrahedra per cube, corner indices in (x,y,z) bit order
_TETS = [(0, 1, 3, 7), (0, 1, 5, 7), (0, 2, 3, 7),
         (0, 2, 6, 7), (0, 4, 5, 7), (0, 4, 6, 7)]
def cleanup(tris, weld_decimals=6):
    """Weld near-identical vertices, drop degenerate/duplicate triangles."""
    tris = np.round(np.asarray(tris, float), weld_decimals)
    areas = 0.5 * np.linalg.norm(
        np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    tris = tris[areas > 1e-12]
    seen, keep = set(), []
    for tri in tris:
        key = tuple(sorted(tuple(p) for p in tri))
        if key not in seen:
            seen.add(key)
            keep.append(tri)
    return np.array(keep)
_CORNERS = np.array([[i & 1, (i >> 1) & 1, (i >> 2) & 1] for i in range(8)], float)


def marching_tetrahedra(values, origin, spacing, level=0.0):
    """Isosurface of a scalar grid. values[i,j,k] at origin + spacing*(i,j,k).

    Solid is where value < level. Returns (n,3,3) triangles with outward
    orientation (verified by signed volume; flipped if needed).
    """
    v = np.asarray(values, dtype=np.float64)
    origin = np.asarray(origin, float)
    spacing = np.asarray(spacing, float)
    tris = []

    def interp(pa, pb, va, vb):
        t = (level - va) / (vb - va) if vb != va else 0.5
        return pa + t * (pb - pa)

    # only visit cubes that straddle the level
    cmin = np.minimum.reduce([v[:-1, :-1, :-1], v[1:, :-1, :-1], v[:-1, 1:, :-1],
                              v[1:, 1:, :-1], v[:-1, :-1, 1:], v[1:, :-1, 1:],
                              v[:-1, 1:, 1:], v[1:, 1:, 1:]])
    cmax = np.maximum.reduce([v[:-1, :-1, :-1], v[1:, :-1, :-1], v[:-1, 1:, :-1],
                              v[1:, 1:, :-1], v[:-1, :-1, 1:], v[1:, :-1, 1:],
                              v[:-1, 1:, 1:], v[1:, 1:, 1:]])
    cells = np.argwhere((cmin < level) & (cmax >= level))
    for i, j, k in cells:
        base = origin + spacing * np.array([i, j, k], float)
        pts = base + _CORNERS * spacing
        vals = np.array([v[i + int(c[0]), j + int(c[1]), k + int(c[2])]
                         for c in _CORNERS])
        for tet in _TETS:
            tp = [pts[t] for t in tet]
            tv = [vals[t] for t in tet]
            inside = [m for m in range(4) if tv[m] < level]
            outside = [m for m in range(4) if tv[m] >= level]
            if not inside or not outside:
                continue
            inside_c = np.mean([tp[m] for m in inside], axis=0)

            def orient(tri):
                tri = [np.asarray(p, float) for p in tri]
                normal = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                if np.dot(normal, np.mean(tri, axis=0) - inside_c) < 0:
                    tri = tri[::-1]
                return tri

            if len(inside) == 1:
                a = inside[0]
                tris.append(orient([interp(tp[a], tp[b], tv[a], tv[b])
                                    for b in outside]))
            elif len(inside) == 3:
                a = outside[0]
                tris.append(orient([interp(tp[a], tp[b], tv[a], tv[b])
                                    for b in inside]))
            else:  # 2-2 quad
                a, b = inside
                c, d = outside
                pac = interp(tp[a], tp[c], tv[a], tv[c])
                pad = interp(tp[a], tp[d], tv[a], tv[d])
                pbc = interp(tp[b], tp[c], tv[b], tv[c])
                pbd = interp(tp[b], tp[d], tv[b], tv[d])
                tris.append(orient([pac, pbc, pbd]))
                tris.append(orient([pac, pbd, pad]))
    tris = np.array(tris, dtype=np.float64).reshape(-1, 3, 3)
    if len(tris) and mesh_volume(tris) < 0:
        tris = tris[:, ::-1, :]
    return tris
