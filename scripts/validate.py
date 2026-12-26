#!/usr/bin/env python3
"""Validate the CSV tables: schema, mandatory source, 510(k) format, duplicates."""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K_RE = re.compile(r"^K\d{6}$")
errors = []

def load(name, required):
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
        if not (r.get("source") or "").strip():
            errors.append(f"{name} line {i}: empty source")
    print(f"{name}: {len(rows)} records")
    return rows

load("materials.csv", ["material","am_processes","standards","source"])
devices = load("devices.csv", ["device","manufacturer","anatomy","material","process","fda_510k","year","source"])
load("design-parameters.csv", ["parameter","range_or_value","finding","source"])
load("standards.csv", ["standard_id","title","scope","year_or_version","applies_to","source"])
load("companies.csv", ["company","headquarters_country","product_lines","materials","processes","notable_products","source"])
evidence = load("evidence.csv", ["study","authors","year","design","anatomy","device_or_material","sample_size","key_finding","doi","source"])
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

if errors:
    print("\nFAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("All checks passed.")
