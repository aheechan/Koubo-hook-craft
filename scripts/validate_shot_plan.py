#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate <Project>_shot_plan.csv against v153 handoff rules.

Usage: python validate_shot_plan.py <project_dir> <prefix>
"""
import sys, csv, json
from pathlib import Path
from collections import Counter

def main():
    root = Path(sys.argv[1]); prefix = sys.argv[2]
    table = json.loads(next(root.glob("*_素材定位总表.json")).read_text(encoding="utf-8"))
    st = json.loads((root / f"{prefix}_sentence_timing.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(root / f"{prefix}_shot_plan.csv", encoding="utf-8-sig")))
    sids = {x["sentence_id"] for x in st["sentences"]}
    sent_dur = {x["sentence_id"]: float(x["t_out"]) - float(x["t_in"]) for x in st["sentences"]}
    errs = []
    for r in rows:
        d = float(r["t_out"]) - float(r["t_in"])
        if r["status"] != "resolved": errs.append(("status", r["placement_id"]))
        if r["sentence_id"] not in sids: errs.append(("sentence", r["placement_id"]))
        if d < 1.5 - 1e-6: errs.append(("short<1.5", r["placement_id"], d))
        if r["asset_type"] == "image" and d > 5.001: errs.append(("image>5", r["placement_id"], d))
        if r["asset_type"] == "i2v":
            if d < 3.0 - 1e-6: errs.append(("i2v<3", r["placement_id"], d))
            if d > 9.001: errs.append(("i2v>9", r["placement_id"], d))
            if float(r.get("trim_in") or 0) < 1.0: errs.append(("trim_in<1", r["placement_id"]))
        if r["asset_type"] == "video" and d > 9.001: errs.append(("video>9", r["placement_id"], d))
        if r["asset_type"] not in ("image", "i2v", "video"):
            errs.append(("asset_type", r["placement_id"], r["asset_type"]))
        if r["asset_type"] == "i2v":
            p = root / "Agent_Work/video" / f"{prefix}_{r['asset_id']}_i2v.mp4"
        else:
            cands = [root / r["asset_id"], root / "Agent_Work/image" / (r["asset_id"] + ".png"),
                     root / "Agent_Work/image" / (r["asset_id"] + ".jpg"),
                     root / "Agent_Work/image" / (r["asset_id"] + ".jpeg"),
                     root / "Agent_Work/image" / (r["asset_id"] + ".webp")]
            p = next((x for x in cands if x.exists()), None)
        if not p or not Path(p).exists():
            errs.append(("asset", r["placement_id"], r["asset_id"]))
    for p in {r["P"] for r in rows}:
        xs = sorted([r for r in rows if r["P"] == p], key=lambda r: float(r["t_in"]))
        for a, b in zip(xs, xs[1:]):
            if float(b["t_in"]) < float(a["t_out"]) - 0.01:
                errs.append(("overlap", p, a["placement_id"], b["placement_id"]))
    c = Counter((r["P"], r["asset_id"]) for r in rows)
    for k, v in c.items():
        if v > 1: errs.append(("reuse", k, v))
    # one shot for <=5s; >5s may split into multiple images/i2v
    sent_count = Counter(r["sentence_id"] for r in rows)
    for sid, n in sent_count.items():
        dur = sent_dur.get(sid, 0)
        if dur <= 5.0 and n > 1:
            errs.append(("multi_shot<=5s", sid, n))
    print("rows", len(rows), "errors", len(errs))
    for e in errs[:40]: print(e)
    raise SystemExit(1 if errs else 0)

if __name__ == "__main__":
    main()
