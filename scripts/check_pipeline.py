#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hard pipeline gate for koubo-hook-craft steps 1-4.

Usage:
  python check_pipeline.py <project_dir> <prefix> <step>
  step: 1 | 2 | 3 | 4
"""
import sys, json, csv
from pathlib import Path

def fail(msg):
    print("BLOCKED:", msg)
    raise SystemExit(1)

def ok(msg):
    print("OK:", msg)

root = Path(sys.argv[1]); prefix = sys.argv[2]; step = int(sys.argv[3])
plan = root / f"{prefix}_production_plan.csv"
timing = root / f"{prefix}_sentence_timing.json"
if not plan.exists() or not timing.exists():
    fail("step1 未完成：缺 production_plan 或 sentence_timing")
plan_rows = list(csv.DictReader(open(plan, encoding="utf-8-sig")))
pids = [r["P"] for r in plan_rows]
ok(f"step1: {len(pids)} P")

if step >= 2:
    ok("step2 allowed")

if step >= 3:
    tts = list((root / "VO_render").glob(f"{prefix}_P*_vo.mp3"))
    if len(tts) < len(pids):
        fail(f"step2 未完成：TTS {len(tts)}/{len(pids)}")
    if not (root / "VO_render" / f"{prefix}_EN_full.mp3").exists():
        fail("step2 未完成：缺完整音频")
    if not (root / f"{prefix}_EN_full.srt").exists():
        fail("step2 未完成：缺 SRT")
    ok(f"step2: TTS {len(tts)}/{len(pids)} + full audio + SRT")

if step >= 4:
    tables = sorted(root.glob("*_素材定位总表.json"))
    timelines = sorted(root.glob("*_中英对照素材时间线.txt"))
    if not tables or not timelines:
        fail("step4 未完成：缺素材定位总表或中英对照时间线")
    table = json.loads(tables[0].read_text(encoding="utf-8"))
    assets = {a for r in table for a in r.get("assets", [])}
    missing = [a for a in assets if not (root / a).exists()]
    if missing:
        fail(f"step4 素材缺失：{missing[:5]}")
    man = root / "VO_face render" / f"{prefix}_lipsync_manifest.csv"
    if not man.exists():
        fail("step3 未完成：缺 lipsync manifest")
    rows = list(csv.DictReader(man.open(encoding="utf-8-sig")))
    bad = [r for r in rows if r.get("status") != "ok"]
    if bad:
        fail(f"step3 未完成：{len(bad)} 条 lip-sync 非 ok")
    ok(f"step4: lip-sync {len(rows)}/{len(rows)} ok")
ok(f"step{step} allowed")
