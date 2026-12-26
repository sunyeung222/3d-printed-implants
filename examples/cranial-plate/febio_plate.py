#!/usr/bin/env python3
"""Generate a simplified FEBio model of the synthetic cranial plate and,
if a FEBio binary is available, run it.

Model (illustrative engineering demo, NOT a clinical simulation):
- curved plate on a spherical surface (R=85 mm, cap radius 45 mm,
  thickness 4 mm), structured hex8 mesh, staircase rim
- material: isotropic elastic, E=3600 MPa (within the 3-4 GPa unfilled-PEEK
  range in data/materials.csv of this repo), nu=0.36 (assumed, stated here)
- boundary: rim nodes fully fixed (screw fixation idealisation)
- load: uniform pressure 0.01 MPa (=10 kPa) on the outer surface,
  chosen only to produce a visible, linear-range deflection

Usage:
  python3 examples/cranial-plate/febio_plate.py            # write plate.feb
  FEBIO_BIN=/path/to/febio4 python3 examples/cranial-plate/febio_plate.py --run

Without FEBIO_BIN the model file is written and the run is skipped --
no result is claimed in that case.
Research/education only -- not for clinical use.
"""
import argparse
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def build_mesh(R=85.0, cap=45.0, thickness=4.0, h=3.0, layers=2):
    xs = np.arange(-cap, cap + h / 2, h)
    index = {}
    nodes = []
    z_rim = np.sqrt(R ** 2 - cap ** 2)
    for layer in range(layers + 1):
        for j, y in enumerate(xs):
            for i, x in enumerate(xs):
                r2 = x ** 2 + y ** 2
                if r2 > cap ** 2:
                    continue
                z = np.sqrt(R ** 2 - r2) - z_rim - thickness * layer / layers
                index[(layer, i, j)] = len(nodes) + 1
                nodes.append((x, y, z))
    elems, outer_facets = [], []
    for layer in range(layers):
        for j in range(len(xs) - 1):
            for i in range(len(xs) - 1):
                corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if not all((layer, a, b) in index and
                           (layer + 1, a, b) in index for a, b in corners):
                    continue
                # FEBio hex8: bottom face (layer+1, inner) then top (layer)
                bot = [index[(layer + 1, a, b)] for a, b in corners]
                top = [index[(layer, a, b)] for a, b in corners]
                elems.append(bot + top)
                if layer == 0:
                    outer_facets.append(top)
    # rim nodes: nodes on the cap boundary ring (r > cap - h)
    rim = [nid for (layer, i, j), nid in index.items()
           if xs[i] ** 2 + xs[j] ** 2 > (cap - h) ** 2]
    return nodes, elems, outer_facets, rim


def write_feb(path, nodes, elems, facets, rim, E=3600.0, nu=0.36,
              pressure=0.01):
    with open(path, "w") as f:
        f.write('<?xml version="1.0" encoding="ISO-8859-1"?>\n')
        f.write('<febio_spec version="4.0">\n  <Module type="solid"/>\n')
        f.write("""  <Control>
    <analysis type="static"/>
    <time_steps>5</time_steps>
    <step_size>0.2</step_size>
    <solver type="solid">
      <max_refs>15</max_refs>
      <diverge_reform>1</diverge_reform>
      <reform_each_time_step>1</reform_each_time_step>
      <qn_method type="BFGS">
        <max_ups>10</max_ups>
        <max_buffer_size>0</max_buffer_size>
        <cycle_buffer>0</cycle_buffer>
      </qn_method>
    </solver>
    <time_stepper type="default">
      <dtmin>0.001</dtmin>
      <dtmax>0.2</dtmax>
      <max_retries>5</max_retries>
      <opt_iter>10</opt_iter>
    </time_stepper>
  </Control>
  <Material>
    <material id="1" name="PEEK_illustrative" type="isotropic elastic">
      <density>1.3e-9</density>
      <E>%g</E>
      <v>%g</v>
    </material>
  </Material>
  <Mesh>
    <Nodes name="plate">
""" % (E, nu))
        for i, (x, y, z) in enumerate(nodes, 1):
            f.write(f'      <node id="{i}">{x:.4f},{y:.4f},{z:.4f}</node>\n')
        f.write('    </Nodes>\n    <Elements type="hex8" name="plate_el">\n')
        for i, e in enumerate(elems, 1):
            f.write(f'      <elem id="{i}">' + ",".join(map(str, e)) + "</elem>\n")
        f.write('    </Elements>\n    <Surface name="outer">\n')
        for i, q in enumerate(facets, 1):
            f.write(f'      <quad4 id="{i}">' + ",".join(map(str, q)) + "</quad4>\n")
        f.write('    </Surface>\n    <NodeSet name="rim">'
                + ",".join(map(str, rim)) + "</NodeSet>\n")
        f.write('    <NodeSet name="all">'
                + ",".join(str(i) for i in range(1, len(nodes) + 1))
                + "</NodeSet>\n  </Mesh>\n")
        f.write("""  <MeshDomains>
    <SolidDomain name="plate_el" mat="PEEK_illustrative"/>
  </MeshDomains>
  <Boundary>
    <bc name="fix_rim" type="zero displacement" node_set="rim">
      <x_dof>1</x_dof><y_dof>1</y_dof><z_dof>1</z_dof>
    </bc>
  </Boundary>
  <Loads>
    <surface_load name="pressure" type="pressure" surface="outer">
      <pressure lc="1">%g</pressure>
      <symmetric_stiffness>0</symmetric_stiffness>
    </surface_load>
  </Loads>
  <LoadData>
    <load_controller id="1" type="loadcurve">
      <interpolate>LINEAR</interpolate>
      <points><pt>0,0</pt><pt>1,1</pt></points>
    </load_controller>
  </LoadData>
  <Output>
    <logfile>
      <node_data name="disp" data="ux;uy;uz" node_set="all"/>
    </logfile>
  </Output>
</febio_spec>
""" % pressure)


def parse_log(path):
    """Parse FEBio logfile node_data -> {node_id: (ux,uy,uz)} at last step."""
    disp, current = {}, {}
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 4:
                try:
                    nid = int(parts[0])
                    current[nid] = tuple(float(v) for v in parts[1:])
                except ValueError:
                    continue
            elif line.startswith("*") and current:
                disp, current = current, {}
    if current:
        disp = current
    return disp


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", action="store_true",
                    help="run FEBio if FEBIO_BIN env var points to a binary")
    args = ap.parse_args()
    nodes, elems, facets, rim = build_mesh()
    feb = os.path.join(HERE, "plate.feb")
    write_feb(feb, nodes, elems, facets, rim)
    print(f"model written: {feb} ({len(nodes)} nodes, {len(elems)} hex8, "
          f"{len(rim)} rim nodes fixed, pressure 0.01 MPa)")
    if not args.run:
        print("not run (pass --run with FEBIO_BIN set). No result claimed.")
        return
    febio = os.environ.get("FEBIO_BIN")
    if not febio:
        print("FEBIO_BIN not set; simulation NOT run. No result claimed.")
        sys.exit(2)
    proc = subprocess.run([febio, "-i", feb], cwd=HERE,
                          capture_output=True, text=True, timeout=600)
    print(proc.stdout[-2000:])
    if proc.returncode != 0:
        print(proc.stderr[-2000:])
        sys.exit(proc.returncode)
    log = os.path.join(HERE, "plate.log")
    disp = parse_log(log)
    mags = {k: float(np.linalg.norm(v)) for k, v in disp.items()}
    kmax = max(mags, key=mags.get)
    print(f"FEBio run finished. nodes with displacement data: {len(disp)}")
    print(f"max |u| = {mags[kmax]:.4f} mm at node {kmax} "
          f"(illustrative load/material; not a clinical result)")


if __name__ == "__main__":
    main()
