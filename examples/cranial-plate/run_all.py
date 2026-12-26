#!/usr/bin/env python3
"""Quick start: run the whole synthetic cranial-plate example end to end.

  python3 examples/cranial-plate/run_all.py

Steps: generate synthetic plate STL -> pre-print check -> gyroid lattice ->
porosity estimate -> write FEBio model (run it only if FEBIO_BIN is set).
Expected: each step prints PASS/WARN lines and a summary; exit code 0.
Research/education only -- not for clinical use.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")


def run(cmd, env=None):
    print("\n$ " + " ".join(cmd))
    proc = subprocess.run(cmd, env=env)
    if proc.returncode != 0:
        print(f"step failed with exit code {proc.returncode}")
        sys.exit(proc.returncode)


def main():
    py = sys.executable
    run([py, os.path.join(HERE, "make_plate.py")])
    run([py, os.path.join(ROOT, "tools", "preprint_check.py"),
         os.path.join(HERE, "plate.stl"),
         "--build-volume", "150", "150", "150", "--min-wall", "0.4"])
    lattice_stl = os.path.join(HERE, "gyroid.stl")
    run([py, os.path.join(ROOT, "tools", "lattice.py"), "--type", "gyroid",
         "--cell", "2.0", "--size", "10", "--porosity", "0.7",
         "--out", lattice_stl])
    run([py, os.path.join(ROOT, "tools", "porosity.py"), lattice_stl])
    febio_cmd = [py, os.path.join(HERE, "febio_plate.py")]
    if os.environ.get("FEBIO_BIN"):
        febio_cmd.append("--run")
    run(febio_cmd)
    print("\nquick start finished OK")


if __name__ == "__main__":
    main()
