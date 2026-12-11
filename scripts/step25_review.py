#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent step25 review: rerun lower gates and write their evidence.

Usage: step25_review.py <project_dir> <prefix>
"""
import sys, json, subprocess, hashlib
from datetime import datetime, timezone
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
project = Path(sys.argv[1]); prefix = sys.argv[2]
gates = ["gates/gate0_structure.py", "gates/gate1a_writing.py", "gates/gate1b_writing.py", "gates/gate2_search.py", "gates/gate2c_api.py", "gates/gate2b_asset.py", "gates/gate3_lipsync.py"]
checks = {}; evidence = []
ok = True
for g in gates:
    p = subprocess.run([sys.executable, str(SKILL / g), str(project)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        data = json.loads(p.stdout)
    except Exception:
        data = {"gate": g, "status": "fail", "raw": (p.stdout or "") + (p.stderr or "")}
    status = data.get("status", "fail")
    checks[Path(g).stem.replace("gate", "gate_")] = status
    if status != "pass": ok = False
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True)
    evidence.append({"gate": g, "status": status, "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest()})
review = {
    "episode": prefix,
    "attempt": 1,
    "status": "PASS" if ok else "REVISE",
    "checks": checks,
    "failures": [] if ok else [{"code": "INDEPENDENT_GATE_FAIL", "detail": checks}],
    "reviewer_mode": "independent_gate",
    "evidence": evidence,
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
}
out = project / f"{prefix}_step25_review.json"
out.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(review, ensure_ascii=False, indent=2))
raise SystemExit(0 if ok else 1)
