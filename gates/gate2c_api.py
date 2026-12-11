#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""API generation gate: search-gated, unit-bound, unique, and timed.

Checks:
1. quantity: API assets bound to visual units; i2v count <= distinct units; 4-8 if any i2v
2. richness: unique visual_id, unique first_frame, distinct shot_brief, repeat axes
3. timing: image 1.5-5s, i2v 3-9s, pre_shot inside sentence, total = audio
"""
import sys, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import project_prefix, load_policy, rows, result, validate_contract, run

project = Path(sys.argv[1]); prefix = project_prefix(project); policy = load_policy(prefix)
checks = {}; ev = {}

def num(x, default=0.0):
    try: return float(x)
    except Exception: return default

def axes(s):
    return [x.strip() for x in re.split(r"[|,;，；]", str(s or "")) if x.strip()]

# 1. search gate
cov_p = project / f"{prefix}_coverage.json"
cov = json.loads(cov_p.read_text(encoding="utf-8")) if cov_p.exists() else {}
checks["search_gate"] = "pass" if cov.get("search_gate") is True else "fail"
ev["search_coverage"] = cov.get("search_coverage")

reg = project / f"{prefix}_entity_register.csv"
if reg.exists():
    code, _ = run("scripts/check_core_entities.py", reg)
    checks["p0_core"] = "pass" if code == 0 else "fail"
else:
    checks["p0_core"] = "fail"

# contracts
for fname, cname in [(f"{prefix}_api_gen_log.csv", "api_gen_log.json"),
                     (f"{prefix}_visual_units.csv", "visual_units.json"),
                     (f"{prefix}_pre_shot_plan.csv", "pre_shot_plan.json")]:
    p = project / fname
    if not p.exists():
        checks[cname] = "fail"; continue
    errs, info = validate_contract(p, cname)
    checks[cname] = "pass" if not errs else "fail"
    ev[cname] = info
    if errs: ev[cname + "_errors"] = errs[:10]

api = rows(project / f"{prefix}_api_gen_log.csv") or []
units = rows(project / f"{prefix}_visual_units.csv") or []
pre = rows(project / f"{prefix}_pre_shot_plan.csv") or []
unit_ids = {u.get("unit_id") for u in units}

# 2. unit binding and files
bad_unit = [r.get("asset_id") for r in api if r.get("unit_id") not in unit_ids]
checks["unit_binding"] = "pass" if not bad_unit else "fail"
compat = {
    "failure": {"real_asset", "ai_scene", "img2img", "archive", "compare", "place", "body_gesture"},
    "arrogance": {"real_asset", "ai_scene", "img2img", "archive", "place", "body_gesture"},
    "desire": {"ai_scene", "img2img", "body_gesture", "real_asset", "place"},
    "fear": {"ai_scene", "img2img", "real_asset", "body_gesture", "place"},
    "corruption": {"real_asset", "archive", "ai_scene", "place", "compare"},
    "exploitation": {"real_asset", "archive", "ai_scene", "body_gesture", "place"},
    "hope": {"real_asset", "ai_scene", "img2img", "place", "body_gesture"},
    "loneliness": {"ai_scene", "img2img", "real_asset", "place", "body_gesture"},
    "innovation": {"real_asset", "ai_scene", "diagram", "compare", "archive"},
    "fate": {"real_asset", "archive", "ai_scene", "place", "compare"},
}
bad_proxy = [u.get("unit_id") for u in units if u.get("proxy_class") not in compat.get(u.get("concept_class"), set())]
checks["proxy_compatible"] = "pass" if not bad_proxy else "fail"
ev["bad_proxy"] = bad_proxy[:10]
ev["bad_unit"] = bad_unit[:10]

api_dir = project / "Agent_Work" / "online_search" / "image" / "api_gen"
missing = []
for r in api:
    f = project / str(r.get("file", ""))
    if not f.exists(): missing.append(r.get("asset_id"))
checks["api_files"] = "pass" if not missing else "fail"
ev["missing_files"] = missing[:10]

# 3. uniqueness
vids = [r.get("visual_id") for r in api if r.get("visual_id")]
checks["visual_id_unique"] = "pass" if len(vids) == len(set(vids)) else "fail"
ev["duplicate_visual_ids"] = [v for v in set(vids) if vids.count(v) > 1][:10]

# one primary per unit (variants must use _AI_02 etc; do not count as another primary)
from collections import Counter
unit_counts = Counter(r.get("unit_id") for r in api)
checks["one_primary_per_unit"] = "pass" if all(v == 1 for v in unit_counts.values()) else "fail"
ev["unit_counts"] = dict(unit_counts)

# 4. quantity: i2v <= distinct units; 4-8 if any i2v
i2v = [r for r in api if r.get("media_type") in ("i2v", "video")]
per_p_i2v = Counter(r.get("P") for r in i2v)
per_p_units = Counter(u.get("P") for u in units)
over = {p: n for p, n in per_p_i2v.items() if n > per_p_units.get(p, 0)}
checks["i2v_le_units"] = "pass" if not over else "fail"
ev["i2v_over_units"] = over
mn, mx = int(policy.get("i2v_per_p_min", 4)), int(policy.get("i2v_per_p_max", 8))
short = {p: n for p, n in per_p_i2v.items() if 0 < n and per_p_units.get(p, 0) < mn}
checks["i2v_unit_shortfall"] = "pass" if not short else "fail"
ev["i2v_unit_shortfall"] = short
bad_count = {}
for p, n in per_p_i2v.items():
    u = per_p_units.get(p, 0)
    lo, hi = min(mn, u), min(mx, u)
    if n < lo or n > hi:
        bad_count[p] = n
checks["i2v_per_p"] = "pass" if not bad_count else "fail"
ev["i2v_per_p"] = dict(per_p_i2v)

# 5. first frame uniqueness for i2v
frames = [r.get("first_frame_asset") for r in i2v if r.get("first_frame_asset")]
checks["first_frame_unique"] = "pass" if len(frames) == len(set(frames)) else "fail"
ev["duplicate_frames"] = [f for f in set(frames) if frames.count(f) > 1][:10]

# 6. richness: shot_brief distinct per P; repeat axes >=2
briefs = {}
for u in units:
    briefs.setdefault(u.get("P"), []).append(u.get("shot_brief"))
same_brief = {p: len(v) - len(set(v)) for p, v in briefs.items() if len(v) != len(set(v))}
checks["shot_brief_distinct"] = "pass" if not same_brief else "fail"
ev["same_brief"] = same_brief
allowed_cats = set(policy.get("axis_categories", []))
bad_repeat = []; bad_third = []; bad_axes = []
repeat_count = Counter(u.get("repeat_of") for u in units if u.get("repeat_of"))
for u in units:
    if not u.get("repeat_of"):
        continue
    cats = set(); invalid = False
    for x in axes(u.get("variation_axes")):
        if ":" not in x:
            invalid = True; continue
        cat, val = x.split(":", 1)
        if cat not in allowed_cats or not val.strip():
            invalid = True; continue
        cats.add(cat)
    if invalid or len(cats) < 2:
        bad_repeat.append(u.get("unit_id")); bad_axes.append(u.get("unit_id"))
    if repeat_count.get(u.get("repeat_of"), 0) >= 3 and not ({"space", "narrative"} & cats):
        bad_third.append(u.get("unit_id"))
checks["repeat_axes"] = "pass" if not bad_repeat else "fail"
checks["repeat_third"] = "pass" if not bad_third else "fail"
ev["bad_repeat"] = bad_repeat[:10]; ev["bad_third"] = bad_third[:10]; ev["bad_axes"] = bad_axes[:10]

# 7. timing
timing = json.loads((project / f"{prefix}_sentence_timing.json").read_text(encoding="utf-8"))
sents = {x["sentence_id"]: x for x in timing.get("sentences", [])}
audio = num(timing.get("audio_duration"))
t_errors = []; sent_sum = Counter()
for r in pre:
    d = num(r.get("t_out")) - num(r.get("t_in"))
    sid = r.get("sentence_id"); s = sents.get(sid)
    if not s: t_errors.append(f"{r.get('placement_id')}: unknown sentence"); continue
    imin=float(policy.get("image_min",1.5)); imax=float(policy.get("image_max",5.0))
    vmin=float(policy.get("i2v_min",3.0)); vmax=float(policy.get("i2v_max",9.0))
    if d < imin - 1e-6: t_errors.append(f"{r.get('placement_id')}: <{imin}")
    if r.get("asset_type") == "image" and d > imax + 1e-6: t_errors.append(f"{r.get('placement_id')}: image>{imax}")
    if r.get("asset_type") in ("i2v", "video") and not (vmin - 1e-6 <= d <= vmax + 1e-6): t_errors.append(f"{r.get('placement_id')}: i2v not {vmin}-{vmax}")
    if num(r.get("t_in")) < num(s.get("t_in")) - 0.01 or num(r.get("t_out")) > num(s.get("t_out")) + 0.01:
        t_errors.append(f"{r.get('placement_id')}: outside sentence")
    sent_sum[sid] += d
for sid, total in sent_sum.items():
    s = sents.get(sid)
    if s and abs(total - (num(s.get("t_out")) - num(s.get("t_in")))) > 0.05:
        t_errors.append(f"{sid}: pre_shot sum {total} != sentence")
checks["timing"] = "pass" if not t_errors else "fail"
ev["timing_errors"] = t_errors[:12]
sentence_total = sum(num(x.get("t_out")) - num(x.get("t_in")) for x in sents.values())
checks["audio_total"] = "pass" if abs(sum(sent_sum.values()) - sentence_total) <= 0.1 else "fail"
ev["pre_shot_total"] = round(sum(sent_sum.values()), 3); ev["sentence_total"] = round(sentence_total, 3); ev["audio"] = audio

raise SystemExit(result("gate2c_api", checks, ev))
