#!/usr/bin/env python3
import sys, csv, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import project_prefix, load_policy, rows, result, validate_contract, run, has_approval

project = Path(sys.argv[1]); prefix = project_prefix(project); policy = load_policy(prefix)
checks = {}; ev = {}
shot = project / f"{prefix}_shot_plan.csv"
if shot.exists():
    errs, info = validate_contract(shot, "shot_plan.json")
    checks["shot_schema"] = "pass" if not errs else "fail"
    code, out = run("scripts/validate_shot_plan.py", project, prefix)
    checks["shot_validator"] = "pass" if code == 0 else "fail"
    ev["shot"] = info; ev["validator"] = out[-1500:]
else:
    checks["shot_schema"] = checks["shot_validator"] = "fail"
media = project / f"{prefix}_media_manifest.csv"
mr = rows(media)
if mr:
    bad = [r for r in mr if str(r.get("match", "")).lower() not in ("true", "yes", "1")]
    checks["media_manifest"] = "pass" if not bad else "fail"
    ev["media_rows"] = len(mr); ev["media_bad"] = bad[:10]
else:
    checks["media_manifest"] = "fail"
# i2v plan: unit/duration/quantity/first-frame rules
i2v = project / f"{prefix}_i2v_plan.csv"
timing = project / f"{prefix}_sentence_timing.json"
units = rows(project / f"{prefix}_visual_units.csv") or []
p_sec = {}
if timing.exists():
    try:
        tj = json.loads(timing.read_text(encoding="utf-8"))
        for s in tj.get("sentences", []):
            p_sec[s.get("P")] = p_sec.get(s.get("P"), 0.0) + float(s.get("t_out", 0)) - float(s.get("t_in", 0))
    except Exception:
        pass
unit_count = {}
for u in units:
    unit_count[u.get("P")] = unit_count.get(u.get("P"), 0) + 1
import math
expected = {}
for p in [r.get("P") for r in (rows(project / f"{prefix}_production_plan.csv") or []) if r.get("P")]:
    n = unit_count.get(p, 0); sec = p_sec.get(p, 0.0)
    if n >= 4 and math.floor(sec / 3) >= 4:
        expected[p] = (4, min(8, n, math.floor(sec / 3)))
    else:
        expected[p] = (0, 0)
if i2v.exists():
    ierr, iinfo = validate_contract(i2v, "i2v_plan.json")
    checks["i2v_contract"] = "pass" if not ierr else "fail"
    ir = rows(i2v) or []
    counts = {}
    for r in ir:
        counts[r.get("P")] = counts.get(r.get("P"), 0) + 1
    bad_count = {p: (counts.get(p, 0), expected.get(p)) for p in expected if not (expected[p][0] <= counts.get(p, 0) <= expected[p][1])}
    checks["i2v_count"] = "pass" if not bad_count else "fail"
    bad_unit = [r.get("i2v_index") for r in ir if r.get("unit_id") not in {u.get("unit_id") for u in units if u.get("P") == r.get("P")}]
    checks["i2v_unit"] = "pass" if not bad_unit else "fail"
    pairs = [(r.get("P"), r.get("unit_id")) for r in ir]
    checks["i2v_unit_unique"] = "pass" if len(pairs) == len(set(pairs)) else "fail"
    frames = [r.get("first_frame_asset") for r in ir]
    checks["i2v_frame_unique"] = "pass" if len(frames) == len(set(frames)) else "fail"
    bad_dur = [r.get("i2v_index") for r in ir if not (3.0 <= float(r.get("duration", 0)) <= 9.0)]
    checks["i2v_duration"] = "pass" if not bad_dur else "fail"
    ev.update({"i2v": iinfo, "i2v_expected": expected, "i2v_counts": counts, "i2v_bad": bad_count, "i2v_errors": ierr[:10]})
else:
    if any(lo > 0 for lo, _ in expected.values()):
        checks["i2v_contract"] = checks["i2v_count"] = checks["i2v_unit"] = checks["i2v_unit_unique"] = checks["i2v_frame_unique"] = checks["i2v_duration"] = "fail"
        ev["i2v_missing"] = True
    else:
        for k in ("i2v_contract", "i2v_count", "i2v_unit", "i2v_unit_unique", "i2v_frame_unique", "i2v_duration"):
            checks[k] = "pass"
        ev["i2v_skipped"] = True
plate = project / f"{prefix}_plate_meta.csv"
checks["plate_meta"] = "pass" if plate.exists() and rows(plate) else "fail"
review = project / f"{prefix}_step25_review.json"
review_code, review_out = run("scripts/step25_review.py", project, prefix)
if review.exists():
    try:
        rv = json.loads(review.read_text(encoding="utf-8"))
        base = review_code == 0 and str(rv.get("status", "")).upper() == "PASS" and bool(rv.get("checks")) and all(v == "pass" for v in rv.get("checks", {}).values())
        checks["step25"] = "pass" if base else "fail"
        checks["step25_independent"] = "pass" if rv.get("reviewer_mode") == "independent_gate" else "fail"
        checks["step25_evidence"] = "pass" if bool(rv.get("evidence")) else "fail"
        ev["step25"] = rv
    except Exception:
        checks["step25"] = checks["step25_independent"] = checks["step25_evidence"] = "fail"
else:
    checks["step25"] = checks["step25_independent"] = checks["step25_evidence"] = "fail"
ev["step25_review_run"] = {"code": review_code, "output": review_out[-1000:]}
# actual usage is a step4 concern; search/planned were checked at step2.5
pool = project / policy.get("candidate_pool", f"{prefix}_search_candidate_pool.csv")
pre = project / f"{prefix}_pre_shot_plan.csv"
if shot.exists() and pre.exists() and pool.exists():
    code, out = run("scripts/time_coverage.py", shot, project / f"{prefix}_sentence_timing.json", pool, project / f"{prefix}_coverage.json", pre)
    try:
        cov = json.loads((project / f"{prefix}_coverage.json").read_text(encoding="utf-8"))
        checks["actual_usage"] = "pass" if cov.get("usage_gate") is True else "fail"
        ev["coverage"] = cov
    except Exception:
        checks["actual_usage"] = "fail"
else:
    checks["actual_usage"] = "fail"
req = policy.get("required_approvals", {}).get("step4", [])
checks["approval"] = "pass" if all(has_approval(project, x) for x in req) else "fail"
raise SystemExit(result("gate4_shot_ready", checks, ev))
