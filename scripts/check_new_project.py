#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""New-project preflight before assign_assets --phase plan.

Usage: python scripts/check_new_project.py <project> <prefix>
"""
import csv, json, sys
from pathlib import Path


def rows(p):
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    project = Path(sys.argv[1]); prefix = sys.argv[2]
    errs = []
    required = {
        "production_plan": ["P", "duration"],
        "entity_register": ["entity_id", "status"],
        "entity_occurrence": ["sentence_id", "entity", "entity_type"],
        "visual_units": ["unit_id", "P", "sentence_ids"],
        "asset_registry": ["asset_id", "media_type", "role", "status", "lifecycle", "entity_id"],
    }
    data = {}
    for name, cols in required.items():
        p = project / f"{prefix}_{name}.csv"
        if not p.exists():
            errs.append(f"missing {p.name}: create it (template in skill/templates/)"); continue
        rs = rows(p); data[name] = rs
        if rs:
            for c in cols:
                if c not in rs[0]:
                    errs.append(f"{p.name} missing column {c}")
    timing = project / f"{prefix}_sentence_timing.json"
    if not timing.exists():
        errs.append(f"missing {timing.name}: generate TTS timing")
        sents = {}
    else:
        try:
            sents = {s["sentence_id"]: s for s in json.loads(timing.read_text(encoding="utf-8")).get("sentences", [])}
        except Exception:
            errs.append(f"{timing.name} unreadable")
            sents = {}
    for r in data.get("asset_registry", []):
        if r.get("role") == "person" and not str(r.get("entity_id", "")).strip():
            errs.append(f"person {r.get('asset_id')} missing entity_id")
        if r.get("role") == "data_card" and not str(r.get("unit_id", "")).strip():
            errs.append(f"data_card {r.get('asset_id')} missing unit_id")
    uids = [r.get("unit_id") for r in data.get("visual_units", []) if r.get("unit_id")]
    if len(uids) != len(set(uids)):
        errs.append("visual_units has duplicate unit_id")
    for u in data.get("visual_units", []):
        for sid in [x.strip() for x in str(u.get("sentence_ids", "")).split("|") if x.strip()]:
            if sents and sid not in sents:
                errs.append(f"unit {u.get('unit_id')} references unknown sentence {sid}")
    if errs:
        print(json.dumps({"status": "fail", "errors": errs[:50],
                          "fix": "fill the missing files/columns, then rerun"},
                         ensure_ascii=False, indent=2))
        raise SystemExit(1)
    print(json.dumps({"status": "pass", "prefix": prefix, "units": len(uids)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
