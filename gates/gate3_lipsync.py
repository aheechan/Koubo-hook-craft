#!/usr/bin/env python3
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import project_prefix, load_policy, rows, result, validate_contract

project = Path(sys.argv[1]); prefix = project_prefix(project); policy = load_policy(prefix)
checks = {}; ev = {}
sel = project / f"{prefix}_lipsync_selection.csv"
man = project / "VO_face render" / f"{prefix}_lipsync_manifest.csv"
face_file = (project / "VO_face render" / "character_ref.png").resolve()
face_dir = (project / "VO_face render").resolve()
audio_dir = (project / "VO_render").resolve()

# actual P duration from sentence_timing
timing = project / f"{prefix}_sentence_timing.json"
p_sec = {}
if timing.exists():
    try:
        t = json.loads(timing.read_text(encoding="utf-8"))
        for s in t.get("sentences", []):
            p_sec[s.get("P")] = p_sec.get(s.get("P"), 0.0) + (float(s.get("t_out", 0)) - float(s.get("t_in", 0)))
    except Exception:
        pass
plan = rows(project / f"{prefix}_production_plan.csv") or []
pids = [r.get("P") for r in plan if r.get("P")]
want = set()
if pids:
    want.add(pids[0]); want.add(pids[-1])
for p, sec in p_sec.items():
    if sec < 25.0:
        want.add(p)

# face registry: exact source file
reg = project / f"{prefix}_asset_registry.csv"
fr = rows(reg) or []
faces = {r.get("asset_id"): r for r in fr if r.get("role") == "lip_sync_source"
         and r.get("status") == "approved" and r.get("source_type") in ("upload", "ai")}
checks["face_registered"] = "pass" if faces else ("fail" if policy.get("require_lipsync_face_in_registry", True) else "pass")
bad_face = []
for aid, r in faces.items():
    fp = (project / str(r.get("file", ""))).resolve()
    if fp != face_file or not face_file.exists():
        bad_face.append(aid)
checks["face_exact_character_ref"] = "pass" if faces and not bad_face else "fail"
ev["face"] = str(face_file); ev["face_missing"] = bad_face[:10]

if sel.exists():
    serr, sinfo = validate_contract(sel, "lipsync_selection.json")
    checks["selection_contract"] = "pass" if not serr else "fail"
    sr = [r for r in (rows(sel) or []) if r.get("required") == "true"]
    got = {r.get("P") for r in sr}
    checks["first_last_short"] = "pass" if want and got == want else "fail"
    bad_sec = [r.get("P") for r in sr if r.get("P") in p_sec and abs(float(r.get("vo_sec", 0)) - p_sec[r.get("P")]) > 0.1]
    checks["selection_vo_sec"] = "pass" if not bad_sec else "fail"
    ev.update({"selection": sinfo, "expected": sorted(want), "selected": sorted(got), "selection_errors": serr[:10], "bad_vo_sec": bad_sec[:10]})
else:
    checks["selection_contract"] = checks["first_last_short"] = checks["selection_vo_sec"] = "fail"
    sr = []

if man.exists():
    merr, minfo = validate_contract(man, "lipsync_manifest.json")
    checks["manifest_contract"] = "pass" if not merr else "fail"
    mr = rows(man) or []
    checks["manifest"] = "pass" if mr else "fail"
    checks["selection_match"] = "pass" if {r.get("P") for r in sr} == {r.get("P") for r in mr} else "fail"
    bad = [r.get("P") for r in mr if r.get("status") != "ok"]
    checks["all_ok"] = "pass" if mr and not bad else "fail"
    bad_video = []
    bad_hash = []
    for r in mr:
        vp = (project / str(r.get("video_file", ""))).resolve(); ap = (project / str(r.get("audio_file", ""))).resolve()
        if not vp.exists() or not ap.exists() or not str(vp).startswith(str(face_dir)) or not str(ap).startswith(str(audio_dir)):
            bad_video.append(r.get("P"))
        elif r.get("sha256") and hashlib.sha256(vp.read_bytes()).hexdigest() != r.get("sha256"):
            bad_hash.append(r.get("P"))
    checks["audio_video_files"] = "pass" if not bad_video else "fail"
    checks["video_sha256"] = "pass" if not bad_hash else "fail"
    checks["manifest_face"] = "pass" if all(r.get("face_asset_id") in faces for r in mr) else "fail"
    ev.update({"manifest": minfo, "rows": len(mr), "bad": bad[:10], "bad_video": bad_video[:10], "bad_hash": bad_hash[:10]})
else:
    checks["manifest_contract"] = checks["manifest"] = checks["selection_match"] = checks["all_ok"] = checks["audio_video_files"] = checks["video_sha256"] = checks["manifest_face"] = "fail"

raise SystemExit(result("gate3_lipsync", checks, ev))
