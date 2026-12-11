#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Align a rendered video's scene cuts to shot_plan t_in boundaries.

usage: python audit-cuts.py <video.mp4> <shot_plan.csv> <out_dir> [tolerance_sec]
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

def probe_duration(video: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nk=1:nw=1", video
    ], text=True).strip()
    return float(out)

def detect_cuts(video: str, out_txt: Path, threshold: str = "0.15"):
    cmd = ["ffmpeg", "-hide_banner", "-i", video,
           "-filter:v", f"select='gt(scene,{threshold})',showinfo",
           "-an", "-f", "null", "-"]
    p = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    lines = [l for l in p.stderr.splitlines() if "pts_time" in l]
    out_txt.write_text("\n".join(lines), encoding="utf-8")
    return [float(re.search(r"pts_time:([0-9.]+)", l).group(1)) for l in lines]

def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    video, plan, outdir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    tol = float(sys.argv[4]) if len(sys.argv) > 4 else 0.1
    outdir.mkdir(parents=True, exist_ok=True)
    duration = probe_duration(video)
    cuts = detect_cuts(video, outdir / "scene_cuts_raw.txt")
    rows = list(csv.DictReader(open(plan, encoding="utf-8-sig")))
    shots = []
    for r in rows:
        shots.append({
            "placement_id": r.get("placement_id") or r.get("id"),
            "P": r.get("P"),
            "asset_id": r.get("asset_id"),
            "t_in": float(r["t_in"]), "t_out": float(r["t_out"]),
        })
    # Estimate a global video/plan offset from raw nearest-cut errors.
    raw_offsets = []
    for s in shots:
        if s["t_in"] <= 0.001 or not cuts:
            continue
        c = min(cuts, key=lambda x: abs(x - s["t_in"]))
        raw_offsets.append(c - s["t_in"])
    import statistics
    global_offset = statistics.median(raw_offsets) if raw_offsets else 0.0
    corrected_cuts = [c - global_offset for c in cuts]
    pairs = []
    for s in shots:
        if s["t_in"] <= 0.001:
            pairs.append({**s, "nearest_cut": 0.0, "offset": 0.0, "status": "start"})
            continue
        c = min(corrected_cuts, key=lambda x: abs(x - s["t_in"])) if corrected_cuts else None
        off = (c - s["t_in"]) if c is not None else None
        pairs.append({**s, "nearest_cut": c, "offset": off,
                      "status": "ok" if off is not None and abs(off) <= tol else "mismatch"})
    extra = []
    for c in corrected_cuts:
        if c <= 0.001:
            continue
        nearest = min(shots, key=lambda s: abs(s["t_in"] - c))
        if abs(nearest["t_in"] - c) > tol:
            extra.append(c)
    report = {
        "video": str(video), "duration": duration,
        "cuts": len(cuts), "shots": len(shots),
        "raw_global_offset_sec": global_offset,
        "tolerance_sec": tol,
        "mismatch": [p for p in pairs if p["status"] == "mismatch"],
        "extra_cuts": extra,
        "max_offset": max((abs(p["offset"]) for p in pairs if p["offset"] is not None), default=0),
        "mean_offset": (sum(abs(p["offset"]) for p in pairs if p["offset"] is not None) /
                        max(1, sum(1 for p in pairs if p["offset"] is not None))),
    }
    (outdir / "cut_alignment.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with (outdir / "cut_alignment.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["placement_id", "P", "asset_id", "t_in", "t_out", "nearest_cut", "offset", "status"])
        w.writeheader()
        w.writerows(pairs)
    print(json.dumps({k: report[k] for k in ("cuts", "shots", "raw_global_offset_sec", "max_offset", "mean_offset", "extra_cuts")}, ensure_ascii=False))
    print("mismatches:", len(report["mismatch"]))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
