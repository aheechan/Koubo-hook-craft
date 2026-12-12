#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Migrate legacy asset_registry roles + entity_id for old projects.

Usage: python scripts/migrate_roles.py <project>/EPxx_asset_registry.csv
"""
import csv, re, sys
from pathlib import Path

ROLE_MAP = {"broll": "concept", "visual": "concept", "shot": "scene", "i2v_source": "i2v_frame"}


def infer_entity_id(asset_id):
    m = re.search(r"ENT[_-]?([A-Za-z]?\d+)", str(asset_id or ""), re.I)
    return m.group(1) if m else ""


def main():
    p = Path(sys.argv[1])
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    if not rows:
        print("migrated 0")
        return
    fields = list(rows[0].keys())
    if "entity_id" not in fields:
        fields.append("entity_id")
    for r in rows:
        if r.get("role") in ROLE_MAP:
            r["role"] = ROLE_MAP[r["role"]]
        r.setdefault("entity_id", "")
        if r.get("role") == "person" and not r.get("entity_id"):
            r["entity_id"] = infer_entity_id(r.get("asset_id", ""))
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(f"migrated {len(rows)}")


if __name__ == "__main__":
    main()
