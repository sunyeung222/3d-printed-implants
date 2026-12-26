# Benchmark — GitHub landscape for 3D-printed / additively manufactured implants

Surveyed 2026-12-26 via the GitHub connector (`search_repositories`, sorted by stars).
Queries: `3d printed implant`, `additive manufacturing medical`, `medical 3d printing`,
`3d printing medical`, `patient specific implant`, `3d printed medical device`,
`orthopedic implant`, `lattice implant`, `bioprinting scaffold`, `cranial implant 3d`,
`510k dataset`, `FDA 510k implant dataset`, `medical additive manufacturing dataset`,
`additive manufacturing orthopedic`, `3d printing orthopedic implant`,
`dental implant 3d printing`, `awesome 3d printing medical`.

## Findings

| Query | Total repos | Largest repo (stars) | Content type |
|---|---|---|---|
| 3d printed implant | 13 | pozel/Neuropixel-2.0-Probe-Holder (2★); this repo `sunyeung222/3d-printed-implants` (0★) | Animal-research hardware, one cochlea-model paper code (chonlei/3PNN, 1★) |
| additive manufacturing medical | 7 | syringe prototype design (1★) | Student CAD/prototype showcases |
| medical 3d printing / 3d printing medical | 36 | Mark-William-Schumacher/Medical-3D-Printing (9★, 8 forks) | Undergrad project: 3D-printed moulds from medical images (anatomical models, not implants) |
| patient specific implant | 29 | AutoImplants / OrbitalPSI-GPT (2★ each) | Research code for implant design / orbital PSI, no device dataset |
| orthopedic implant | 39 | ravipatelxyz/orthopedic-implant-identifier (7★) | CNN X-ray implant classifier |
| lattice implant | 9 | TopOpt_Lattice_Hip_Stem (1★) | Thesis topology-optimisation code |
| 510k dataset | 9 | all 0★ | Generic openFDA 510(k) dumps/APIs, none filtered to AM implants |
| FDA 510k implant dataset / medical additive manufacturing dataset / additive manufacturing orthopedic / 3d printing orthopedic implant / dental implant 3d printing / awesome 3d printing medical | 0 each | — | No repository exists under these terms |

## Conclusion

- **There is no structured-data competitor.** The largest adjacent repository has
  **9 stars** and is an anatomical-model/mould project, not an implant dataset.
  No GitHub repository found in this survey maintains a source-cited table of
  FDA-cleared additively manufactured implants, implant materials, or lattice
  design parameters.
- Adjacent content clusters into: (1) anatomical models / surgical guides /
  moulds (excluded here by design — models and guides are not implants),
  (2) one-off research code (topology optimisation, lattice generators,
  classifiers), (3) generic openFDA 510(k) dumps with no AM filtering or
  device-level curation.
- **Differentiation of this repository:** structured CSV data (materials,
  110 FDA-cleared AM implant records as of 2026-12-26, design parameters),
  every record carrying a verifiable `source`, unverified 510(k) numbers marked
  `unknown` instead of guessed, a validator script, and CC BY 4.0 data licensing.
  With 0★ at survey time the gap is discoverability, not content: the niche
  (curated, source-cited AM-implant data) is unoccupied on GitHub.
