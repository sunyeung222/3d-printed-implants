"""Tests for tools/ and the data validator. Run: python3 -m pytest tests/ -q
or without pytest: python3 tests/run_tests.py"""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "examples", "cranial-plate"))


def test_validate_data():
    proc = subprocess.run([sys.executable,
                           os.path.join(ROOT, "scripts", "validate.py")],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_lattice_porosity():
    from lattice import make_lattice
    from porosity import analyse
    tris, por = make_lattice("gyroid", cell=2.0, size=8.0, porosity=0.7,
                             resolution=0.3)
    assert len(tris) > 1000
    assert abs(por - 0.7) < 0.08
    r = analyse(tris)
    assert 0.1 < r["mean_wall_mm_2V_over_A"] < 2.0


def test_cubic_lattice_watertight():
    from lattice import make_lattice
    from preprint_check import check
    tris, _ = make_lattice("cubic", cell=2.0, size=8.0, strut=0.5,
                           resolution=0.3)
    results = check(tris, build_volume=[150, 150, 150])
    assert not any(level == "FAIL" for level, _ in results), results


def test_synthetic_plate():
    from make_plate import make_plate
    from mesh_min import mesh_volume
    tris = make_plate(resolution=1.0)  # coarse for test speed
    assert len(tris) > 1000
    assert abs(mesh_volume(tris)) > 1000  # mm^3, order of magnitude only


def test_febio_model_generation():
    from febio_plate import build_mesh, write_feb
    nodes, elems, facets, rim = build_mesh()
    assert len(nodes) > 100 and len(elems) > 100 and rim
    out = os.path.join(ROOT, "tests", "_tmp_plate.feb")
    write_feb(out, nodes, elems, facets, rim)
    text = open(out).read()
    os.remove(out)
    assert "isotropic elastic" in text and "pressure" in text
