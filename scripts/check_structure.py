#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check Agent_Work directory contract.

Usage: check_structure.py <project_dir>
"""
import sys, json
from pathlib import Path

project = Path(sys.argv[1])
root = project / "Agent_Work"
allow_top = {"online_search", "shot_plan", "state"}
# downstream-owned dirs are outside this skill's gate
_pol = Path(__file__).resolve().parents[1] / "policy" / "default.json"
if _pol.exists():
    allow_top |= set(json.loads(_pol.read_text(encoding="utf-8")).get("extra_top_dirs", []))
allow_archive_prefix = "_archive_"
required = {
    "online_search/image", "online_search/video", "online_search/entity",
    "online_search/visual_units", "online_search/logs",
    "online_search/image/candidates", "online_search/image/api_gen", "online_search/image/api_gen_refs",
    "online_search/visual_units/search", "online_search/visual_units/search_all",
    "shot_plan/footage", "shot_plan/data_cards", "shot_plan/i2v",
    "shot_plan/i2v_frames",
}
forbidden = {
    "api_gen", "api_gen_refs", "image", "video", "entity_search",
    "online_search_candidates", "visual_unit_search", "visual_unit_search_all",
    "web manual_search refs", "web manual_search i2i",
}
errs = []
for child in root.iterdir():
    if not child.is_dir():
        continue
    if child.name.startswith(allow_archive_prefix):
        continue
    if child.name not in allow_top:
        errs.append(f"unexpected top-level dir: {child.name}")
for d in sorted(required):
    if not (root / d).exists():
        errs.append(f"missing required dir: {d}")
for d in sorted(forbidden):
    if (root / d).exists():
        errs.append(f"forbidden legacy dir: {d}")
for child in root.iterdir():
    if child.is_file() and child.suffix.lower() in (".mp4", ".png", ".jpg", ".jpeg", ".webp"):
        errs.append(f"media file at Agent_Work root: {child.name}")
for d in ("VO_render", "VO_face render"):
    if not (project / d).exists():
        errs.append(f"missing project dir: {d}")
print("Agent_Work:", root)
print("errors", len(errs))
for e in errs:
    print("ERR", e)
sys.exit(1 if errs else 0)
