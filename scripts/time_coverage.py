#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compute search coverage / actual usage / planned usage.

At step2.5 the shot_plan may not exist yet; pass a missing path and only
search_gate / planned_gate are meaningful. actual_usage is checked at step4.

Usage:
  time_coverage.py <shot_plan.csv> <sentence_timing.json> <candidate_pool.csv> <out.json> [pre_shot_plan.csv]
"""
import csv, json, sys
from pathlib import Path

plan, timing, pool, out = map(Path, sys.argv[1:5])
pre_shot = Path(sys.argv[5]) if len(sys.argv) > 5 else None
st = json.loads(timing.read_text(encoding="utf-8"))
total = float(st["audio_duration"])
rows = list(csv.DictReader(open(plan, encoding="utf-8-sig"))) if plan.exists() else []
cands = list(csv.DictReader(open(pool, encoding="utf-8-sig"))) if pool.exists() else []

def fnum(x, default):
    try: return float(x)
    except Exception: return default

# close-read gate: if pool has decision/match_score, require keep && >=3
has_decision = bool(cands) and all(c.get("decision") and c.get("match_score") for c in cands)
close_read_gate = bool(cands) and has_decision
seen, search_sec, kept = set(), 0.0, 0
for c in cands:
    if has_decision and (c.get("decision") != "keep" or fnum(c.get("match_score"), 0) < 3):
        continue
    k = c.get("file") or c.get("asset_id")
    if not k or k in seen: continue
    seen.add(k)
    dur = fnum(c.get("duration"), 5.0)
    search_sec += min(5.0, max(0.0, dur))
    kept += 1

used_sec = 0.0
used = []
for r in rows:
    aid = r.get("asset_id", "")
    if "_AI" in aid or r.get("asset_type") == "i2v":
        continue
    used_sec += fnum(r.get("t_out"), 0) - fnum(r.get("t_in"), 0)
    used.append(r.get("placement_id"))

planned_sec = None
if pre_shot and pre_shot.exists():
    pr = list(csv.DictReader(open(pre_shot, encoding="utf-8-sig")))
    planned_sec = 0.0
    for r in pr:
        aid = r.get("asset_id", "")
        if r.get("asset_type") == "i2v" or "_AI" in aid or aid.startswith("data_") or aid.startswith("card_"):
            continue
        planned_sec += fnum(r.get("t_out"), 0) - fnum(r.get("t_in"), 0)

def ratio(x): return round(x / total, 4) if total else 0
res = {
    "audio_duration": round(total, 3),
    "search_candidates_unique": len(seen),
    "search_candidates_kept": kept,
    "T_search_sec": round(search_sec, 3),
    "search_coverage": ratio(search_sec),
    "T_used_sec": round(used_sec, 3),
    "actual_usage": ratio(used_sec),
    "used_placements": len(used),
    "close_read_gate": close_read_gate,
    "search_gate": (search_sec / total) >= 0.26 if total else False,
    "usage_gate": (used_sec / total) >= 0.13 if total else False,
    "search_upper_soft": (search_sec / total) > 0.39 if total else False,
    "usage_upper_soft": (used_sec / total) > 0.26 if total else False,
}
if planned_sec is not None:
    res["planned_usage"] = ratio(planned_sec)
    res["planned_gate"] = (planned_sec / total) >= 0.13 if total else False
    res["planned_upper_soft"] = (planned_sec / total) > 0.26 if total else False
out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=2))
