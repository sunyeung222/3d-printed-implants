# 3d-printed-implants v0.2.0

Research and education only — not for clinical use. Every record carries a source; unverified values are marked `unknown`, never guessed. The cranial-plate example is synthetic geometry, not patient data and not a device design.

## What's new since v0.1.0

- Bilingual controlled glossary: `docs/glossary.md` + `data/glossary.csv` — 20 verified terms (additive manufacturing, patient-matched/custom-made/adaptable device, lattice/TPMS, porosity/pore size/wall thickness, build orientation, layer thickness, LPBF/EBM/DED, HIP, surface roughness, osseointegration, stress shielding, specified design envelope, production verification and validation), each with a verifiable source.
- Data dictionary: `data/data-dictionary.csv` — 83 fields across 10 tables (unit, allowed values, `unknown` semantics, source requirement).
- Validator now checks glossary sources/abbreviations, dictionary coverage of every CSV field, and glossary completeness.
- Data expansion since v0.1.0 counts: devices 306, materials 25, design parameters 26, standards 32, companies 45, evidence 76, patents 33, processes 31.

## Validation

- `python3 scripts/validate.py` — All checks passed.
- `python3 tests/run_tests.py` — ALL PASS.

## Licence

Code Apache-2.0; own data/docs CC BY 4.0. Third-party material remains under its own licence; only bibliographic references are included.
