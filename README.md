# 3D-Printed Implants — Structured Open Database

An open, source-cited dataset on additively manufactured (3D-printed) medical implants:
materials, FDA-cleared devices, design parameters for bone ingrowth, and manufacturing/QC
checklists. Maintained by **sunyeung222**. Every record carries a `source`; values that
could not be verified are marked `unknown` rather than guessed.

> **Not medical advice.** This repository is an information and engineering reference only.
> It does not recommend any device, material, or treatment for any patient. Clinical
> decisions belong to qualified professionals using the manufacturer's instructions for use.

## Data tables

| File | Contents |
|---|---|
| `data/materials.csv` | Implant materials (Ti alloys, CoCr, tantalum, PEEK/PEKK, zirconia, Mg alloys, PCL/PLA, NiTi): AM processes, modulus/strength ranges, standards (ASTM F2924/F3001/F1580, ISO 13356…), post-processing, sterilization |
| `data/devices.csv` | FDA 510(k)-cleared 3D-printed implants: device, manufacturer, anatomy, material, process, 510(k) number/year |
| `data/design-parameters.csv` | Pore size / porosity / lattice evidence for bone ingrowth, with literature citations |

See `docs/qc-checklist.md` for print-parameter and quality-control checklists
(general public knowledge; no proprietary production data).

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

3D 打印（增材制造）医疗植入物的结构化开放数据库：材料、FDA 已获批器械、骨长入设计
参数（孔径/孔隙率/晶格）、打印与质检清单。每条记录带出处，查不到的标 `unknown`，
绝不编造 510(k) 号或力学数值。**本库仅供信息与工程参考，不是医疗建议**，临床决策
请遵医嘱与厂家说明书。代码 MIT 许可，数据 CC BY 4.0（引用请注明本库）。
