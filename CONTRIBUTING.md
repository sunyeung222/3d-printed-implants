# Contributing / 贡献指南

Thanks for helping. This repository is a **source-cited** dataset plus small
engineering tools. Research/education only — nothing here is for clinical use.

## Data contributions

1. Every new or changed record needs a **verifiable public source** in the
   `source` column: FDA record, standard, manufacturer IFU/datasheet, or
   peer-reviewed paper (with DOI where available).
2. If a value cannot be verified, write `unknown` (待核实) — **never invent**
   510(k) numbers, mechanical properties, or references.
3. Do not add patient data of any kind, and do not add proprietary/company
   production data.
4. Glossary terms need a verifiable source before `status=verified`; brand/
   process trade names are aliases or product records, not generic terms.
   Patient-matched, custom-made and adaptable are distinct classes. New CSV
   fields must be added to `data/data-dictionary.csv` in the same change.
5. Run the validator before submitting:

   ```bash
   python3 scripts/validate.py
   python3 -m pytest tests/ -q   # or: python3 tests/run_tests.py
   ```

## Code contributions

- Pure Python + numpy preferred; keep tools single-purpose with a
  `--self-test` that actually runs.
- Do not claim a simulation or tool is "verified" unless you ran it and
  state the command, version, and result in the pull request.
- Synthetic/example geometry must be labelled synthetic in code and docs.

## Licensing

By contributing you agree your code is licensed under Apache-2.0 and your
data/documentation under CC BY 4.0. Third-party material must keep its own
source and licence note; do not paste copyrighted text or figures.

---

中文要点：每条数据必须带可核查出处，查不到写 `unknown`（待核实），绝不编造
510(k) 号、力学数值或文献；不提交任何患者数据或公司生产数据；术语标 `verified` 前须有可核查来源；患者匹配/定制/可适配是不同类别，不得合并；新增 CSV 字段须同步登记数据字典。提交前跑
`python3 scripts/validate.py` 与测试；代码贡献按 Apache-2.0、数据与文档按
CC BY 4.0 授权，第三方内容注明来源与许可。
