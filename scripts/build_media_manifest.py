#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build downstream media_manifest.csv (source + mirror hashes).

Usage:
  build_media_manifest.py <project_dir> <prefix> <out.csv> [mirror_asset_root]

Without mirror_asset_root, all rows have match=false by design; the caller
must pass the downstream public/assets root to produce a renderable manifest.
"""
import csv, hashlib, sys
from pathlib import Path

root = Path(sys.argv[1]); prefix = sys.argv[2]; out = Path(sys.argv[3])
mirror_root = Path(sys.argv[4]) if len(sys.argv) > 4 else None
plan = root / f"{prefix}_shot_plan.csv"
rows = list(csv.DictReader(open(plan, encoding="utf-8-sig")))
seen = set(); items = []
for r in rows:
    aid = r["asset_id"]
    if aid in seen: continue
    seen.add(aid)
    if r["asset_type"] == "i2v":
        src = root / "Agent_Work/video" / f"{prefix}_{aid}_i2v.mp4"
    else:
        src = next((root / "Agent_Work/image" / f"{aid}{ext}" for ext in (".png", ".jpg", ".jpeg", ".webp")
                    if (root / "Agent_Work/image" / f"{aid}{ext}").exists()), None)
    if not src or not src.exists():
        items.append({"asset_id": aid, "source_file": "", "mirror_file": "", "sha256": "", "mirror_sha256": "", "size": "", "match": "false"})
        continue
    src_hash = hashlib.sha256(src.read_bytes()).hexdigest()
    mirror = mirror_root / src.relative_to(root) if mirror_root else None
    mh = hashlib.sha256(mirror.read_bytes()).hexdigest() if mirror and mirror.exists() else ""
    items.append({"asset_id": aid, "source_file": str(src), "mirror_file": str(mirror) if mirror else "",
                  "sha256": src_hash, "mirror_sha256": mh, "size": src.stat().st_size,
                  "match": "true" if mh and mh == src_hash else "false"})
with out.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["asset_id","source_file","mirror_file","sha256","mirror_sha256","size","match"])
    w.writeheader(); w.writerows(items)
print(out, len(items), "unmatched", sum(1 for x in items if x["match"] != "true"))
