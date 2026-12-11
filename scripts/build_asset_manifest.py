#!/usr/bin/env python3
"""Build asset_manifest.csv for assets referenced by shot_plan."""
import csv, hashlib, sys
from pathlib import Path
from PIL import Image
plan = Path(sys.argv[1]); root = plan.parent.parent.parent
rows = list(csv.DictReader(open(plan, encoding="utf-8-sig")))
seen = {}
for r in rows:
    aid = r["asset_id"]
    if aid in seen: continue
    if r["asset_type"] == "i2v":
        f = plan.parent / "i2v" / f"{Path(plan).stem.split('_')[0]}_{aid.replace('_AI','')}_i2v.mp4"
        # try both EP20_/EP21_ naming patterns
        cands = list((plan.parent / "i2v").glob(f"*{aid}*i2v.mp4"))
        if not cands:
            cands = list((plan.parent / "i2v").glob(f"*{aid.replace('_AI','')}*i2v.mp4"))
        f = cands[0] if cands else f
    else:
        cands = list((plan.parent / "footage").glob(f"{aid}.*"))
        f = cands[0] if cands else None
    item = {"asset_id": aid, "file": str(f.relative_to(root)).replace("\\","/") if f and str(f).startswith(str(root)) else (str(f) if f else ""), "exists": "yes" if f and f.exists() else "no", "sha256": "", "width": "", "height": "", "used_in": ""}
    if f and f.exists():
        item["sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
        if f.suffix.lower() in (".png",".jpg",".jpeg",".webp"):
            try:
                with Image.open(f) as im: item["width"], item["height"] = im.size
            except Exception: pass
    item["used_in"] = ";".join(x["placement_id"] for x in rows if x["asset_id"] == aid)
    seen[aid] = item
out = Path(sys.argv[2])
with out.open("w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["asset_id","file","exists","sha256","width","height","used_in"]); w.writeheader(); w.writerows(seen.values())
print(out, len(seen), "missing", sum(1 for x in seen.values() if x["exists"] == "no"))
