#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate shot_plan (R1/R2 + timing/uniqueness), paths from registry."""
import sys, csv, json
from pathlib import Path
from collections import Counter

def unit_key(r):
    return r.get("visual_unit_id") or r.get("unit_id") or ""

def main():
    root = Path(sys.argv[1]); prefix = sys.argv[2]
    st = json.loads((root / f"{prefix}_sentence_timing.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(root / f"{prefix}_shot_plan.csv", encoding="utf-8-sig")))
    reg = {r["asset_id"]: r for r in csv.DictReader(open(root / f"{prefix}_asset_registry.csv", encoding="utf-8-sig"))}
    i2v_plan = list(csv.DictReader(open(root / f"{prefix}_i2v_plan.csv", encoding="utf-8-sig"))) if (root / f"{prefix}_i2v_plan.csv").exists() else []
    sids = {x["sentence_id"] for x in st["sentences"]}
    sent_dur = {x["sentence_id"]: float(x["t_out"]) - float(x["t_in"]) for x in st["sentences"]}
    errs = []
    shot_i2v = set()
    for r in rows:
        d = float(r["t_out"]) - float(r["t_in"])
        a = reg.get(r["asset_id"])
        if not a:
            errs.append(("R1", r["placement_id"], "asset not in registry")); continue
        mt = str(a.get("media_type", "")); f = str(a.get("file", ""))
        suf = Path(f).suffix.lower()
        if r["asset_type"] == "image":
            if mt != "image" or suf not in (".jpg", ".jpeg", ".png", ".webp"):
                errs.append(("R1", r["placement_id"], f"image points to {mt}/{suf}"))
        elif r["asset_type"] in ("i2v", "video"):
            if mt not in ("i2v", "video") or suf != ".mp4":
                errs.append(("R1", r["placement_id"], f"{r['asset_type']} points to {mt}/{suf}"))
            p = root / f
            if not p.exists() or p.stat().st_size <= 50_000:
                errs.append(("R2", r["placement_id"], "i2v file missing or <=50KB"))
            shot_i2v.add((r["P"], unit_key(r)))
        if r["status"] != "resolved": errs.append(("status", r["placement_id"]))
        if r["sentence_id"] not in sids: errs.append(("sentence", r["placement_id"]))
        if d < 1.5 - 1e-6: errs.append(("short<1.5", r["placement_id"], d))
        if r["asset_type"] == "image" and d > 5.001: errs.append(("image>5", r["placement_id"], d))
        if r["asset_type"] == "i2v":
            if d < 3.0 - 1e-6: errs.append(("i2v<3", r["placement_id"], d))
            if d > 9.001: errs.append(("i2v>9", r["placement_id"], d))
            if float(r.get("trim_in") or 0) < 1.0: errs.append(("trim_in<1", r["placement_id"]))
        if r["asset_type"] == "video" and d > 9.001: errs.append(("video>9", r["placement_id"]))
        if r["asset_type"] not in ("image", "i2v", "video"):
            errs.append(("asset_type", r["placement_id"], r["asset_type"]))
        p = root / f
        if not p.exists():
            errs.append(("asset", r["placement_id"], r["asset_id"]))
    plan_i2v = {(r.get("P"), r.get("unit_id")) for r in i2v_plan}
    if shot_i2v != plan_i2v:
        errs.append(("R2", "i2v set", f"shot={len(shot_i2v)} plan={len(plan_i2v)} missing={sorted(plan_i2v-shot_i2v)[:5]} extra={sorted(shot_i2v-plan_i2v)[:5]}"))
    for p in {r["P"] for r in rows}:
        xs = sorted([r for r in rows if r["P"] == p], key=lambda r: float(r["t_in"]))
        for a, b in zip(xs, xs[1:]):
            if float(b["t_in"]) < float(a["t_out"]) - 0.01:
                errs.append(("overlap", p, a["placement_id"], b["placement_id"]))
    c = Counter((r["P"], r["asset_id"]) for r in rows)
    for k, v in c.items():
        if v > 1: errs.append(("reuse", k, v))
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
