#!/usr/bin/env python3
import sys, csv, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import project_prefix, load_policy, rows, result, validate_contract, run, has_approval, unit_key, visual_key, spare_read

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

# R3: no unregistered orphan i2v clips
shot_rows = rows(shot) or []
reg_rows = rows(project / f"{prefix}_asset_registry.csv") or []
reg_file = {r.get("asset_id"): r.get("file", "") for r in reg_rows}
spare = spare_read(project, prefix)
spare_ids = {r.get("asset_id") for r in spare}
shot_ids = {r.get("asset_id") for r in shot_rows}
idir = project / "Agent_Work" / "shot_plan" / "i2v"
if idir.exists():
    orphans = []
    for f in idir.glob("*.mp4"):
        aid = f.stem.replace(f"{prefix}_", "", 1)
        if aid not in shot_ids and aid not in spare_ids:
            orphans.append(str(f.relative_to(project)))
    checks["i2v_no_orphan"] = "pass" if not orphans else "fail"
    ev["i2v_orphans"] = orphans[:20]
else:
    checks["i2v_no_orphan"] = "pass"

# R5: manifest must cover every shot asset; extra i2v must be spare
if mr:
    have = {r.get("asset_id") for r in mr if str(r.get("match", "")).lower() in ("true", "yes", "1")}
    missing = sorted(x for x in shot_ids if x and x not in have)
    extra = sorted(x for x in have if x and x not in shot_ids and x not in spare_ids and str(reg_file.get(x, "")).lower().endswith(".mp4"))
    checks["manifest_coverage"] = "pass" if not missing and not extra else "fail"
    ev["manifest_missing"] = missing[:20]; ev["manifest_extra"] = extra[:20]
else:
    checks["manifest_coverage"] = "fail"

# R7: pre_shot and shot_plan structure must stay in sync (asset_id excluded)
pre_rows = rows(project / f"{prefix}_pre_shot_plan.csv") or []
if pre_rows and shot_rows:
    pby = {r.get("placement_id"): r for r in pre_rows}
    sby = {r.get("placement_id"): r for r in shot_rows}
    bad = []
    for pid in sorted(set(pby) | set(sby)):
        a, b = pby.get(pid), sby.get(pid)
        if not a or not b:
            bad.append(pid); continue
        if (a.get("P") != b.get("P") or a.get("sentence_id") != b.get("sentence_id")
                or unit_key(a) != unit_key(b) or a.get("asset_type") != b.get("asset_type")
                or abs(float(a.get("t_in", 0)) - float(b.get("t_in", 0))) > 0.01
                or abs(float(a.get("t_out", 0)) - float(b.get("t_out", 0))) > 0.01):
            bad.append(pid)
    checks["pre_shot_sync"] = "pass" if not bad else "fail"
    ev["pre_shot_sync_bad"] = bad[:20]
else:
    checks["pre_shot_sync"] = "fail"

# visual_id uniqueness across shot_plan
if shot_rows:
    vids = {}
    for r in shot_rows:
        v = next((x.get("visual_id") for x in reg_rows if x.get("asset_id") == r.get("asset_id")), "")
        if v:
            vids.setdefault(v, []).append(r.get("placement_id"))
    dup = {k: v for k, v in vids.items() if len(v) > 1}
    checks["visual_id_unique"] = "pass" if not dup else "fail"
    ev["visual_id_duplicates"] = list(dup.items())[:10]
else:
    checks["visual_id_unique"] = "fail"

# I3: retired i2v_source originals must never reappear in shot_plan
i2v_sources = {r.get("asset_id") for r in reg_rows if r.get("lifecycle") == "i2v_source"}
reused_src = [r.get("placement_id") for r in shot_rows if r.get("asset_id") in i2v_sources]
checks["i2v_source_reuse"] = "pass" if not reused_src else "fail"
ev["i2v_source_reuse"] = reused_src[:20]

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
        lo = 4 if n >= 6 else 1
        expected[p] = (lo, min(8, n, math.floor(sec / 3)))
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
    # every first frame must be a prepared 16:9 cover-crop with .json, never a person/search crop
    reg_rows = rows(project / f"{prefix}_asset_registry.csv") or []
    by_id = {r.get("asset_id"): r for r in reg_rows}
    by_name = {Path(str(r.get("file", ""))).name: r for r in reg_rows}
    bad_prep = []; bad_person = []
    for r in ir:
        f = by_id.get(r.get("first_frame_asset"))
        if not f or f.get("role") != "i2v_frame":
            bad_prep.append(r.get("i2v_index")); continue
        fp = project / str(f.get("file", ""))
        side = Path(str(fp) + ".json")
        if not fp.exists() or not side.exists():
            bad_prep.append(r.get("i2v_index")); continue
        try:
            meta = json.loads(side.read_text(encoding="utf-8"))
            w, h = meta.get("target_size", [0, 0])
            if meta.get("mode") != "cover-crop" or meta.get("stretched") is not False or not w or not h or abs(w / h - 16 / 9) > 0.01:
                bad_prep.append(r.get("i2v_index")); continue
        except Exception:
            bad_prep.append(r.get("i2v_index")); continue
        src = meta.get("source", "")
        srow = by_name.get(Path(src).name)
        if not srow:
            bad_person.append(r.get("i2v_index")); continue
        role = str(srow.get("role", "")).lower(); sfile = str(srow.get("file", "")).lower()
        if role in ("person", "portrait", "lip_sync_source") or "_ent_" in sfile or "person" in sfile or "portrait" in sfile:
            bad_person.append(r.get("i2v_index"))
    checks["i2v_frame_prepared"] = "pass" if not bad_prep else "fail"
    checks["i2v_person_safe"] = "pass" if not bad_person else "fail"
    ev["i2v_bad_prep"] = bad_prep[:10]; ev["i2v_bad_person"] = bad_person[:10]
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
