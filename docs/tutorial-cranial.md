# Tutorial: cranial plate workflow (research/education only)

> **Not for clinical use.** This tutorial shows an engineering software
> workflow on **synthetic** geometry. It does not produce a medical device
> design. Never upload non-anonymised patient data (including facial
> features) to a public repository.

Pipeline: CT imaging → segmentation (3D Slicer) → implant design →
mechanical simulation (FEBio) → pre-print check.

## 0. Data: synthetic example + public datasets

This repo ships a **procedurally generated synthetic plate**
(`examples/cranial-plate/make_plate.py`): a spherical-cap shell
(R = 85 mm, cap radius 45 mm, thickness 4 mm, 6 screw holes). It is not
derived from any patient scan, so it carries no privacy or licence risk.

For real imaging practice, use a public research dataset under its own
terms, e.g. the **AutoImplant / SkullBreak–SkullFix** cranial implant
design challenge data (MICCAI AutoImplant; dataset descriptor:
Li et al., in *Towards the Automatization of Cranial Implant Design in
Cranioplasty*, Springer 2020, DOI 10.1007/978-3-030-64327-0_2;
challenge site: https://autoimplant2021.grand-challenge.org/).
Download it yourself from the challenge site and respect its licence;
do not redistribute it here.

## 1. Segmentation in 3D Slicer (manual GUI steps)

These steps are written as an operating guide; they were **not** executed
in a GUI by the maintainers of this repo — verify against your Slicer
version's documentation.

1. Install 3D Slicer (https://www.slicer.org/) and load a DICOM/NIfTI
   head CT from a public dataset (step 0).
2. Open **Segment Editor**, create a segmentation, and threshold bone
   (cortical bone is typically well above soft tissue in HU; pick the
   threshold from the image histogram, do not copy a number blindly).
3. Clean up with Islands / Smoothing effects; keep the skull only.
4. Export the segment as STL (right-click segmentation → Export visible
   segments to models, or use the Segmentations module).
5. Inspect the mesh: units must be mm, no facial soft-tissue surface,
   no patient identifiers in file names or metadata.

## 2. Implant design

For the synthetic example:

```bash
python3 examples/cranial-plate/make_plate.py
# synthetic cranial plate -> examples/cranial-plate/plate.stl
# triangles: ~376k, volume: ~27420 mm^3, bbox: 90.0 x 90.0 x 17.6 mm
```

For a porous/lattice region, generate a lattice block and estimate its
porosity and mean wall thickness:

```bash
python3 tools/lattice.py --type gyroid --cell 2.0 --size 10 --porosity 0.7 --out gyroid.stl
python3 tools/porosity.py gyroid.stl
```

Porosity here is `1 - solid volume / bounding-box volume` and the wall
estimate is `2V/A` (thin-shell approximation). Both are nominal mesh
estimates — printed parts must be measured (gravimetric, micro-CT, …).

Design-parameter evidence (pore size, porosity, lattice choice) is in
`data/design-parameters.csv`, each row with its source.

## 3. Mechanical simulation (FEBio)

```bash
python3 examples/cranial-plate/febio_plate.py            # writes plate.feb
FEBIO_BIN=/path/to/febio4 python3 examples/cranial-plate/febio_plate.py --run
```

Model: structured hex8 curved plate, rim nodes fixed, uniform pressure
0.01 MPa on the outer surface, isotropic elastic E = 3600 MPa (within the
3–4 GPa unfilled-PEEK range in `data/materials.csv`), nu = 0.36 (assumed).
These are illustrative values to demonstrate the workflow, **not** a
validated device simulation. A reference run by the maintainers
(FEBio 4.13) finished with max |displacement| ≈ 0.0032 mm under this
load; your number will differ with mesh/material choices. If FEBio is
not installed, the script writes the model and clearly says it was not run.

## 4. Pre-print check

```bash
python3 tools/preprint_check.py examples/cranial-plate/plate.stl \
    --build-volume 150 150 150 --min-wall 0.4
```

Checks watertightness/manifold edges, degenerate triangles, bounding box
vs build volume, downward-facing (overhang) area fraction, and the mean
wall estimate. Geometric checks only — passing them says nothing about
clinical suitability. See also `docs/qc-checklist.md`.

## 5. One-command quick start

```bash
python3 examples/cranial-plate/run_all.py
```

Runs steps 2–4 in sequence (simulation only if `FEBIO_BIN` is set).
