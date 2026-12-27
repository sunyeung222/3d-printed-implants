#!/usr/bin/env python3
"""Validate the CSV tables: schema, mandatory source, 510(k) format, duplicates."""
import csv, glob, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K_RE = re.compile(r"^K\d{6}$")
errors = []

def load(name, required, require_source=True):
    path = ROOT / "data" / name
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        errors.append(f"{name}: empty")
        return rows
    missing = [c for c in required if c not in rows[0]]
    if missing:
        errors.append(f"{name}: missing columns {missing}")
    for i, r in enumerate(rows, start=2):
        if require_source and not (r.get("source") or "").strip():
            errors.append(f"{name} line {i}: empty source")
    print(f"{name}: {len(rows)} records")
    return rows

load("materials.csv", ["material","am_processes","standards","source"])
devices = load("devices.csv", ["device","manufacturer","anatomy","material","process","fda_510k","year","region","regulatory_id","source"])
load("design-parameters.csv", ["parameter","range_or_value","finding","source"])
load("standards.csv", ["standard_id","title","scope","year_or_version","applies_to","source"])
load("companies.csv", ["company","headquarters_country","product_lines","materials","processes","notable_products","source"])
evidence = load("evidence.csv", ["study","authors","year","design","anatomy","device_or_material","sample_size","key_finding","doi","source"])
patents = load("patents.csv", ["publication_number","title","assignee","priority_year","family_or_status","topic","source"])
load("processes.csv", ["process","material_class","typical_parameters","layer_thickness_um","build_atmosphere","post_processing","implant_applications","limitations","source"])
dois = [r["doi"].strip().lower() for r in evidence]
if len(dois) != len(set(dois)): errors.append("evidence.csv: duplicate DOI")
for i, r in enumerate(evidence, start=2):
    if not r["doi"].strip().startswith("10."): errors.append(f"evidence.csv line {i}: bad DOI {r['doi']!r}")

seen = set()
for i, r in enumerate(devices, start=2):
    k = (r.get("fda_510k") or "").strip()
    if k != "unknown" and not K_RE.match(k):
        errors.append(f"devices.csv line {i}: bad 510(k) format {k!r}")
    key = (r["device"].strip().lower(), k)
    if key in seen:
        errors.append(f"devices.csv line {i}: duplicate device {r['device']!r}")
    seen.add(key)


pubs=[r["publication_number"].strip() for r in patents]
if len(pubs)!=len(set(pubs)): errors.append("patents.csv: duplicate publication_number")
for i,r in enumerate(patents,start=2):
    if "patents.google.com/patent/" not in r["source"]: errors.append(f"patents.csv line {i}: source not Google Patents URL")
for i,r in enumerate(devices,start=2):
    if r["region"].strip() not in {"US","EU","CN","JP","KR","unknown"}: errors.append(f"devices.csv line {i}: bad region {r['region']!r}")

glossary = load("glossary.csv", ["term_id","term_en","term_zh","scope","definition_en","definition_zh","source","status"])
seen_term_ids, seen_terms, seen_abbr = set(), set(), {}
for i, r in enumerate(glossary, start=2):
    for field in ("term_id", "term_en", "term_zh", "scope", "status"):
        if not (r.get(field) or "").strip():
            errors.append(f"glossary.csv line {i}: empty {field}")
    if r["term_id"] in seen_term_ids:
        errors.append(f"glossary.csv line {i}: duplicate term_id {r['term_id']}")
    seen_term_ids.add(r["term_id"])
    term_key = r["term_en"].strip().lower()
    if term_key in seen_terms:
        errors.append(f"glossary.csv line {i}: duplicate term_en {r['term_en']!r}")
    seen_terms.add(term_key)
    if r["status"] not in ("verified", "pending-source", "deprecated"):
        errors.append(f"glossary.csv line {i}: bad status {r['status']!r}")
    if r["status"] == "verified":
        for field in ("definition_en", "definition_zh", "source"):
            if not (r.get(field) or "").strip():
                errors.append(f"glossary.csv line {i}: verified term missing {field}")
        if "http" not in r["source"]:
            errors.append(f"glossary.csv line {i}: verified term source has no URL")
    abbr = (r.get("abbreviation") or "").strip()
    if abbr:
        key = (abbr.lower(), r["scope"].strip().lower())
        if key in seen_abbr and seen_abbr[key] != r["term_en"]:
            errors.append(f"glossary.csv line {i}: abbreviation {abbr!r} already used in scope {r['scope']!r}")
        seen_abbr[key] = r["term_en"]

dictionary = load("data-dictionary.csv", ["table","field","description_en","description_zh","unit","allowed_values","unknown_semantics","source_requirement"], require_source=False)
seen_dict = set()
for i, r in enumerate(dictionary, start=2):
    for field in ("table", "field", "description_en", "description_zh", "unit",
                  "allowed_values", "unknown_semantics", "source_requirement"):
        if not (r.get(field) or "").strip():
            errors.append(f"data-dictionary.csv line {i}: empty {field}")
    key = (r["table"], r["field"])
    if key in seen_dict:
        errors.append(f"data-dictionary.csv line {i}: duplicate {key}")
    seen_dict.add(key)

for path in sorted(glob.glob(str(ROOT / "data" / "*.csv"))):
    table = Path(path).name
    with open(path, newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
    for field in header:
        if (table, field) not in seen_dict:
            errors.append(f"data-dictionary.csv: missing {table}:{field}")
    for dict_table, dict_field in seen_dict:
        if dict_table == table and dict_field not in header:
            errors.append(f"data-dictionary.csv: stale {table}:{dict_field}")

glossary_doc_path = ROOT / "docs" / "glossary.md"
if glossary_doc_path.exists():
    glossary_doc = glossary_doc_path.read_text(encoding="utf-8")
    for r in glossary:
        if r["term_en"] not in glossary_doc:
            errors.append(f"docs/glossary.md: missing term {r['term_en']!r}")
else:
    errors.append("docs/glossary.md: missing")

if errors:
    print("\nFAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("All checks passed.")
