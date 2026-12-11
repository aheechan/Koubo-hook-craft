#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail unless every P0 entity is certifiable and has a verified asset."""
import csv, sys
from pathlib import Path
reg = Path(sys.argv[1])
rows = list(csv.DictReader(open(reg, encoding="utf-8-sig")))
allowed = {"verified_identity","verified_edition","verified_logo","verified_building","verified_archive","verified_reference"}
errs = []
for i, r in enumerate(rows, 2):
    if r.get("search_priority") != "P0":
        continue
    if r.get("status") not in allowed:
        errs.append(f"row {i} {r.get('entity_id')} P0 status={r.get('status')} not verified")
    if not r.get("verified_asset_ids"):
        errs.append(f"row {i} {r.get('entity_id')} P0 missing verified_asset_ids")
    elif any("_ai" in x.lower() or "ai_" in x.lower() for x in r.get("verified_asset_ids","").replace("|",",").split(",")):
        errs.append(f"row {i} {r.get('entity_id')} P0 uses an AI asset id")
print("P0", sum(1 for r in rows if r.get("search_priority")=="P0"), "errors", len(errs))
for e in errs: print("ERR", e)
sys.exit(1 if errs else 0)
