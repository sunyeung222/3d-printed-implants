# 3D-Printed Implants — Open Database + Cranial-Plate Example

**One line:** a source-cited open database of 3D-printed (additively
manufactured) medical implants, plus small runnable tools and a synthetic
cranial-plate worked example (design → lattice/porosity → FEBio simulation
→ pre-print check). Maintained by **sunyeung222**. Every data record carries
a `source`; unverified values are marked `unknown` （待核实）, never guessed.

> **Research and education only — not for clinical use.** This repository
> does not recommend any device, material, or treatment. The example plate
> is synthetic geometry, not patient data and not a device design.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25675632.svg)](https://doi.org/10.5281/zenodo.25675632)

![Synthetic cranial plate](docs/images/cranial-plate.svg)
![Gyroid lattice](docs/images/lattice.svg)
![FEBio demo displacement](docs/images/febio-displacement.svg)

## Quick start

Requires Python 3 + numpy (matplotlib only for figures).

```bash
git clone https://github.com/sunyeung222/3d-printed-implants
cd 3d-printed-implants
python3 examples/cranial-plate/run_all.py
```

Expected output (abridged): synthetic plate generated (~376k triangles,
90 x 90 x 17.6 mm), pre-print check PASS/WARN lines with no FAIL, gyroid
lattice at ~0.70 estimated porosity, porosity/wall-thickness report, FEBio
model written (simulated only if `FEBIO_BIN` points to a FEBio binary),
ending with `quick start finished OK`.

Tools:

```bash
python3 tools/lattice.py --type gyroid --cell 2.0 --size 10 --porosity 0.7 --out gyroid.stl
python3 tools/porosity.py gyroid.stl
python3 tools/preprint_check.py part.stl --build-volume 150 150 150 --min-wall 0.4
python3 scripts/validate.py          # validate all data tables
python3 tests/run_tests.py           # run tests (or: python3 -m pytest tests/ -q)
```

Full workflow tutorial (CT → 3D Slicer segmentation → design → FEBio →
pre-print check): [`docs/tutorial-cranial.md`](docs/tutorial-cranial.md).

## Data tables

| File | Records | Contents |
|---|---|---|
| `data/devices.csv` | 325 | 3D-printed implants by region/regulatory route (`region`, `regulatory_id` columns): US 226 (220 with verified FDA 510(k) numbers, plus PMA/HDE/De Novo), EU 38 (CE-marked standard products and EU MDR custom-made, labelled in `source`), CN 31 (NMPA registrations, e.g. AK Medical), JP 11 (PMDA), KR 10 (MFDS), 9 region unknown — spine, hip, knee, shoulder, ankle/foot, craniofacial, dental (incl. subperiosteal), trauma, limb salvage |
| `data/materials.csv` | 25 | Implant materials (Ti alloys incl. Ti-6Al-7Nb/TiZr/Ti-13Nb-13Zr, CoCr, tantalum, niobium, PEEK/CFR-PEEK/PEKK, zirconia, alumina, HA, β-TCP, bioactive glass, Mg/Zn alloys, 316L, PCL/PLA, NiTi, UHMWPE): AM processes, modulus/strength ranges, standards, post-processing, sterilization |
| `data/design-parameters.csv` | 26 | Pore size / porosity / lattice (TPMS, BCC, honeycomb) evidence for bone ingrowth, fatigue, roughness, cleaning validation, wall thickness, coatings, sterilization effects — with DOI/literature citations |
| `data/standards.csv` | 36 | ASTM / ISO / FDA / EU / IMDRF standards and guidance for AM implants: scope, version, applicability |
| `data/companies.csv` | 49 | Major AM implant manufacturers: product lines, materials, processes, notable products, HQ country |
| `data/evidence.csv` | 143 | Clinical evidence: systematic reviews/meta-analyses, RCTs and cohorts on AM implants (spine, hip/pelvis, dental, CMF, trauma, knee, ankle) with verified DOIs (incl. tumour/limb-salvage prostheses, cranial repair, subperiosteal dental implants long-term follow-up); note some trauma/knee rows cover printed models/instrumentation, not the implant itself |
| `data/patents.csv` | 33 | Key AM-implant patents (porous lattice, spinal cages, acetabular cups, PEEK printing, dental, custom CMF): publication number, title, assignee, priority year — each verified on Google Patents |
| `data/processes.csv` | 31 | AM process x material-class parameter windows (LPBF/SLM, EBM, DED, binder jetting, FDM/FFF, SLS, SLA/DLP, material jetting, robocasting, cold spray): layer thickness, atmosphere, post-processing, limitations — unverified values marked `unknown` |
| `data/glossary.csv` | 20 | Verified bilingual glossary terms with sources (AM, patient-matched/custom-made/adaptable, lattice/TPMS, LPBF/EBM/DED, HIP, osseointegration, design envelope, production V&V) |
| `data/data-dictionary.csv` | 83 | Field definitions across 10 tables: unit, allowed values, `unknown` semantics, source requirement |

See `docs/glossary.md` for the bilingual controlled glossary, `docs/timeline.md` for a sourced history of AM implants (1985–2022), `docs/qc-checklist.md` for print-parameter and quality-control checklists
(general public knowledge; no proprietary production data), and `docs/benchmark.md`
for how this dataset compares with other GitHub repositories in the field.

## Roadmap

- [x] Source-cited database: devices / materials / design parameters /
      standards / companies / evidence / processes
- [x] Synthetic cranial-plate MVP: generator, lattice + porosity tools,
      pre-print check, FEBio demo model, tutorial, tests
- [ ] More anatomy worked examples (same synthetic-first approach)
- [ ] Static searchable web view of the tables (GitHub Pages)
- [x] Bilingual glossary + data dictionary
- [x] Zenodo release DOI for citable snapshots (10.5281/zenodo.25675632)

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Short version: every record needs
a verifiable public source, unverified = `unknown`, no patient data, run
the validator and tests before submitting. Issue templates are provided
for bug reports and data corrections.

## License

Code: **Apache-2.0** (see `LICENSE`). Own data and documentation
(`data/*.csv`, `docs/`): **CC BY 4.0** — cite this repository when reusing
(see `CITATION.cff`). Third-party material (e.g. public datasets linked
from the tutorial, standards and papers cited in `source` columns) remains
under its own licence; only bibliographic references are included here.

---

## 中文说明

**一句话：** 3D 打印（增材制造）医疗植入物的结构化开放数据库（每条带出处，
查不到标 `unknown`/待核实，绝不编造），外加可直接运行的小工具与一个合成
颅骨修补板完整示例（设计→晶格/孔隙率→FEBio 仿真→打印前检查）。

**仅供研究学习，不可直接用于临床。** 示例修补板是程序化合成几何，
不是患者数据，也不是器械设计。

快速开始：`python3 examples/cranial-plate/run_all.py`（需 Python 3 + numpy；
FEBio 仿真仅在设置 `FEBIO_BIN` 时运行，未设置时只生成模型文件并明说未运行）。

术语：`docs/glossary.md` 双语术语表，`data/glossary.csv` 机读词表，`data/data-dictionary.csv` 字段字典。
数据表：器械 325 条（220 条带核实 FDA 510(k) 号，另含 PMA/HDE/De Novo、
CE 标记欧洲器械与 EU MDR 定制器械）、材料 25 种、骨长入设计参数 26 条、
标准/指南 36 条、厂商 49 家、临床证据 143 条（带 DOI）、工艺参数窗 31 条，
另有打印质检清单（`docs/qc-checklist.md`）、同领域对标
（`docs/benchmark.md`）与颅骨修补板教程（`docs/tutorial-cranial.md`）。

许可证：代码 Apache-2.0，自有数据与文档 CC BY 4.0（引用见 `CITATION.cff`）；
第三方内容（教程链接的公开数据集、数据表中引用的标准与论文）保留其原有
许可，本库仅含书目引用。贡献规则见 `CONTRIBUTING.md`。

---

## Support

This is independent, self-funded research with no institutional or company
backing. If this database is useful to you, a small donation helps cover
computing, hosting and archiving costs.

Donations are accepted in **USDC on Base network** only:

`0x83060b5f333c68658a36ee143eeec7f6ec46bc46`

Please send **USDC on the Base network** to this address. Do not send other
tokens or use other networks (such as Ethereum mainnet or Tron); funds sent
on the wrong network may be lost.

Current open project on Manifund: [Open verification toolkit for personalised medical device data](https://manifund.org/projects/open-verification-toolkit-for-personalised-medical-device-data).
