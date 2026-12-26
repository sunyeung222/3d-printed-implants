# 3D-Printed Implants — Structured Open Database

An open, source-cited dataset on additively manufactured (3D-printed) medical implants:
materials, FDA-cleared devices, design parameters for bone ingrowth, and manufacturing/QC
checklists. Maintained by **sunyeung222**. Every record carries a `source`; values that
could not be verified are marked `unknown` rather than guessed.

> **Not medical advice.** This repository is an information and engineering reference only.
> It does not recommend any device, material, or treatment for any patient. Clinical
> decisions belong to qualified professionals using the manufacturer's instructions for use.

## Data tables

| File | Records | Contents |
|---|---|---|
| `data/devices.csv` | 188 | 3D-printed implants by regulatory route: 135 with verified FDA 510(k) numbers, plus FDA PMA/HDE/De Novo, CE-marked (EU) standard products and EU MDR custom-made devices (not CE-marked, labelled as such in `source`) — spine, hip, knee, shoulder, ankle/foot, craniofacial, dental (incl. subperiosteal), trauma, limb salvage |
| `data/materials.csv` | 25 | Implant materials (Ti alloys incl. Ti-6Al-7Nb/TiZr/Ti-13Nb-13Zr, CoCr, tantalum, niobium, PEEK/CFR-PEEK/PEKK, zirconia, alumina, HA, β-TCP, bioactive glass, Mg/Zn alloys, 316L, PCL/PLA, NiTi, UHMWPE): AM processes, modulus/strength ranges, standards, post-processing, sterilization |
| `data/design-parameters.csv` | 26 | Pore size / porosity / lattice (TPMS, BCC, honeycomb) evidence for bone ingrowth, fatigue, roughness, cleaning validation, wall thickness, coatings, sterilization effects — with DOI/literature citations |
| `data/standards.csv` | 32 | ASTM / ISO / FDA / EU / IMDRF standards and guidance for AM implants: scope, version, applicability |
| `data/companies.csv` | 28 | Major AM implant manufacturers: product lines, materials, processes, notable products, HQ country |
| `data/evidence.csv` | 33 | Clinical evidence: systematic reviews/meta-analyses, RCTs and cohorts on AM implants (spine, hip/pelvis, dental, CMF, trauma, knee, ankle) with verified DOIs; note some trauma/knee rows cover printed models/instrumentation, not the implant itself |
| `data/processes.csv` | 31 | AM process x material-class parameter windows (LPBF/SLM, EBM, DED, binder jetting, FDM/FFF, SLS, SLA/DLP, material jetting, robocasting, cold spray): layer thickness, atmosphere, post-processing, limitations — unverified values marked `unknown` |

See `docs/qc-checklist.md` for print-parameter and quality-control checklists
(general public knowledge; no proprietary production data), and `docs/benchmark.md`
for how this dataset compares with other GitHub repositories in the field.

## Validation

```bash
python3 scripts/validate.py
```

Checks: required columns, non-empty `source` on every row, 510(k) number format
(`K` + 6 digits or `unknown`), no duplicate devices.

## Contributing

Pull requests welcome. Rules: (1) every new/changed record needs a verifiable public
source (FDA record, standard, manufacturer IFU, peer-reviewed paper); (2) mark unverified
values `unknown` — never invent 510(k) numbers or mechanical properties; (3) run the
validator before submitting.

## License

Code: MIT (see `LICENSE`). Data (`data/*.csv`, `docs/`): CC BY 4.0 — cite this repository
when reusing.

---

## 中文说明

3D 打印（增材制造）医疗植入物的结构化开放数据库：器械 188 条（135 条带核实 FDA 510(k) 号，另含 PMA/HDE/De Novo、
CE 标记欧洲器械与 EU MDR 定制器械）、材料 25 种、骨长入设计参数 26 条、标准/指南 32 条、
厂商 28 家、临床证据 33 条（带 DOI）、工艺参数窗 31 条，
另有打印与质检清单及同领域对标（`docs/benchmark.md`）。每条记录带出处，查不到的标 `unknown`，
绝不编造 510(k) 号或力学数值。**本库仅供信息与工程参考，不是医疗建议**，临床决策
请遵医嘱与厂家说明书。代码 MIT 许可，数据 CC BY 4.0（引用请注明本库）。
