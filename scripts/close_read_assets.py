#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a candidate->sentence close-read worklist and contact sheets.

usage: close_read_assets.py <project_dir> <prefix> <pool.csv> <shot_plan.csv> <timing.json>
"""
import csv, json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw

proj, prefix, pool, plan, timing = map(Path, sys.argv[1:6])
outdir = proj / "close_read"
outdir.mkdir(exist_ok=True)

st = json.loads(timing.read_text(encoding="utf-8"))
sentences = st["sentences"]
prod = {}
pp = proj / f"{prefix}_production_plan.csv"
if pp.exists():
    for r in csv.DictReader(open(pp, encoding="utf-8-sig")):
        prod[r["P"]] = r.get("chapter", "")
cands = list(csv.DictReader(open(pool, encoding="utf-8-sig")))
stop = set("the a an of and or to in on for with from by is are was were this that google".split())
def toks(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in stop and len(w) > 2}
rows = []
for c in cands:
    q = " ".join([c.get("title", ""), c.get("query", "")])
    qt = toks(q)
    best = None
    for s in sentences:
        ov = len(qt & toks(s["text"]))
        if best is None or ov > best[0]:
            best = (ov, s)
    ov, s = best if best else (0, None)
    rows.append({
        "asset_id": c["asset_id"],
        "file": c.get("file", ""),
        "query": q,
        "visible_subject": "",
        "visible_action": "",
        "visible_setting": "",
        "visible_text": "",
        "prematch_P": s["P"] if ov >= 2 and s else "",
        "prematch_sentence_id": s["sentence_id"] if ov >= 2 and s else "",
        "prematch_evidence": q if ov >= 2 else "",
        "match_score": "",
        "decision": "pending",
        "reading_status": "not_visually_read",
        "secondary_use": "",
    })
work = outdir / f"{prefix}_close_read_worklist.csv"
with work.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# contact sheets of 25
items = [r for r in rows if (proj / r["file"]).exists()]
for start in range(0, len(items), 25):
    batch = items[start:start + 25]
    cols, rowsn, tw, th = 5, 5, 300, 220
    sheet = Image.new("RGB", (cols * tw, rowsn * th), "white")
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(batch):
        try:
            im = Image.open(proj / r["file"]).convert("RGB"); im.thumbnail((tw, th - 34))
            px, py = (i % cols) * tw, (i // cols) * th
            sheet.paste(im, (px, py))
            d.text((px + 2, py + th - 30), r["asset_id"], fill="black")
            d.text((px + 2, py + th - 16), (r["prematch_sentence_id"] or "-")[:38], fill="black")
        except Exception:
            pass
    sheet.save(outdir / f"{prefix}_close_read_{start//25+1}.jpg", quality=85)
print(work, len(rows), "prematch", sum(bool(r["prematch_sentence_id"]) for r in rows))
