#!/usr/bin/env python3
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import project_prefix, load_policy, rows, result

project = Path(sys.argv[1]); prefix = project_prefix(project); policy = load_policy(prefix)
checks = {}; ev = {}
plan = project / f"{prefix}_production_plan.csv"
timing = project / f"{prefix}_sentence_timing.json"
vo = project / "VO_render"
plan_rows = rows(plan) or []
expected = sorted([r.get("P") for r in plan_rows if r.get("P")])
tts = list(vo.glob(f"{prefix}_P*_vo.mp3"))
actual = []
for p in tts:
    m = re.search(rf"{re.escape(prefix)}_(P\d+)_vo\.mp3$", p.name)
    if m: actual.append(m.group(1))
actual = sorted(actual)
checks["production_plan"] = "pass" if plan_rows else "fail"
checks["tts"] = "pass" if len(tts) >= int(policy.get("tts_min", 1)) else "fail"
checks["p_numbering"] = "pass" if expected == actual else "fail"
checks["full_audio"] = "pass" if (vo / f"{prefix}_EN_full.mp3").exists() else "fail"
checks["srt"] = "pass" if (project / f"{prefix}_EN_full.srt").exists() else "fail"
checks["sentence_timing"] = "pass" if timing.exists() else "fail"
if timing.exists():
    try:
        t = json.loads(timing.read_text(encoding="utf-8"))
        checks["timing_rows"] = "pass" if t.get("sentences") else "fail"
        ev["timing_rows"] = len(t.get("sentences", [])); ev["audio_duration"] = t.get("audio_duration")
    except Exception:
        checks["timing_rows"] = "fail"
else:
    checks["timing_rows"] = "fail"
ev["expected_P"] = expected; ev["actual_P"] = actual; ev["tts_files"] = len(tts)
raise SystemExit(result("gate1b_writing", checks, ev))
