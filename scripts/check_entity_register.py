#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate EPxx_entity_register.csv before search."""
import csv, json, sys
from pathlib import Path
reg, timing = Path(sys.argv[1]), Path(sys.argv[2])
rows = list(csv.DictReader(open(reg, encoding="utf-8-sig")))
st = {x["sentence_id"] for x in json.loads(timing.read_text(encoding="utf-8"))["sentences"]}
need = {"entity_id","entity_type","canonical_name","first_sentence_id","first_P","required_asset","search_queries","source_classes","search_priority","status"}
errs = []
for i, r in enumerate(rows, 2):
    missing = [k for k in need if not r.get(k)]
    if missing: errs.append(f"row {i} missing {missing}")
    if r.get("first_sentence_id") not in st: errs.append(f"row {i} bad first_sentence_id {r.get('first_sentence_id')}")
    if len([q for q in (r.get("search_queries") or "").split("|") if q.strip()]) < 3:
        errs.append(f"row {i} search_queries < 3")
    classes = [q.strip().lower() for q in (r.get("source_classes") or "").split("|") if q.strip()]
    if len(classes) < 3:
        errs.append(f"row {i} source_classes < 3")
    if not any(x in ("bing", "google", "baidu") for x in classes):
        errs.append(f"row {i} source_classes missing web_search (bing/google/baidu)")
    if r.get("search_priority") not in ("P0", "P1", "P2"):
        errs.append(f"row {i} bad search_priority {r.get('search_priority')}")
    if r.get("entity_type") == "PERSON" and r.get("required_asset") != "portrait" and not r.get("notes"):
        errs.append(f"row {i} PERSON first asset should be portrait")
print("rows", len(rows), "errors", len(errs))
for e in errs[:30]: print("ERR", e)
sys.exit(1 if errs else 0)
