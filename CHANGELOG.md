# Changelog

## v0.2.0 — 2026-12-27

- Added bilingual controlled glossary: `docs/glossary.md` + `data/glossary.csv`
  (20 verified terms, each with source).
- Added `data/data-dictionary.csv` (83 fields across 10 tables: unit, allowed
  values, `unknown` semantics, source requirement).
- `scripts/validate.py` now checks glossary sources/abbreviations, dictionary
  coverage of every CSV field, and glossary doc completeness.

## v0.1.0 — 2026-12-27

First public release. Research/education only, not for clinical use.

### Data (every record sourced; unverified values marked `unknown`)
- `data/devices.csv` — 265 regulatory-cleared devices (US 166 / EU 38 /
  CN 31 / JP 11 / KR 10 / unknown 9; 160 verified 510(k) numbers)
- `data/materials.csv` — 25 materials
- `data/design-parameters.csv` — 26 design-parameter evidence rows
- `data/standards.csv` — 32 standards/guidelines
- `data/companies.csv` — 28 companies
- `data/evidence.csv` — 64 clinical-evidence records (DOI-verified)
- `data/patents.csv` — 33 key patents
- `data/processes.csv` — 31 process × material parameter windows

### Example and tools (self-tested)
- `examples/cranial-plate/` — synthetic cranial-plate workflow,
  `run_all.py` one-command quick start, FEBio simulation example
  (reference run: FEBio 4.13, max |displacement| ≈ 0.0032 mm at 0.01 MPa)
- `tools/lattice.py`, `tools/porosity.py`, `tools/preprint_check.py`
- `scripts/validate.py`, `tests/run_tests.py`

### Docs
- Bilingual README with figures, `docs/tutorial-cranial.md`
  (CT → 3D Slicer → design → FEBio → pre-print check, troubleshooting),
  QC checklist, timeline, benchmark
- `CITATION.cff`, `CONTRIBUTING.md`, issue templates, `.zenodo.json`

### Licence
- Code Apache-2.0; data/docs CC BY 4.0; third-party content per cited source.
