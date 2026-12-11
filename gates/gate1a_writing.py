#!/usr/bin/env python3
import sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import project_prefix, load_policy, rows, result, validate_contract

project = Path(sys.argv[1]); prefix = project_prefix(project); policy = load_policy(prefix)
checks = {}; ev = {}
plan = project / f"{prefix}_production_plan.csv"
fact = project / f"{prefix}_fact_check.csv"
redline = project / f"{prefix}_redline_review.csv"
checks["production_plan"] = "pass" if rows(plan) else "fail"

if fact.exists():
    ferrs, finfo = validate_contract(fact, "fact_check.json")
    checks["fact_contract"] = "pass" if not ferrs else "fail"
    fr = rows(fact) or []
    allowed = set(policy.get("fact_statuses", []))
    bad_status = [r.get("claim_id") for r in fr if r.get("status") not in allowed]
    bad_tier = [r.get("claim_id") for r in fr if str(r.get("source_tier")) not in {str(x) for x in policy.get("source_tiers", [])}]
    blocking = [r.get("claim_id") for r in fr if r.get("status") in policy.get("forbidden_fact_statuses", [])]
    checks["fact_status"] = "pass" if not bad_status else "fail"
    checks["source_tier"] = "pass" if not bad_tier else "fail"
    checks["fact"] = "pass" if not blocking else "fail"
    ev.update({"fact_rows": len(fr), "fact_errors": ferrs[:10], "bad_status": bad_status[:10], "bad_tier": bad_tier[:10], "blocking": blocking[:10]})
else:
    checks["fact_contract"] = checks["fact_status"] = checks["source_tier"] = checks["fact"] = "fail"

if policy.get("require_redline", True):
    if redline.exists():
        rerrs, rinfo = validate_contract(redline, "redline_review.json")
        checks["redline_contract"] = "pass" if not rerrs else "fail"
        rr = rows(redline) or []
        bad = [r.get("review_id") for r in rr if r.get("status") in policy.get("redline_block_statuses", [])]
        checks["redline"] = "pass" if not bad else "fail"
        ev.update({"redline_rows": len(rr), "redline_errors": rerrs[:10], "redline_fail": bad[:10]})
        text = ""
        for name in [f"{prefix}_source_zh.txt", f"{prefix}_source_en.txt", f"{prefix}_中英双语_orig.txt"]:
            p = project / name
            if p.exists(): text += p.read_text(encoding="utf-8", errors="ignore")
        signals = {
            "first_person_experience": r"我(实测|亲历|亲测|采访)|I (tested|experienced|interviewed)",
            "fake_deadline": r"(最后\s*\d+\s*天|限时|只剩|仅剩|立刻|马上|倒计时|deadline)",
            "threat": r"(否则你会|再不.{0,12}就|你会后悔|will regret|or else)",
        }
        for sig, pat in signals.items():
            if re.search(pat, text, re.I):
                has = any(r.get("signal") == sig and r.get("status") == "pass" for r in rr)
                checks[f"signal_{sig}"] = "pass" if has else "fail"
            else:
                checks[f"signal_{sig}"] = "pass"
    else:
        checks["redline_contract"] = checks["redline"] = "fail"
        ev["redline_missing"] = True
else:
    checks["redline_contract"] = checks["redline"] = "pass"

raise SystemExit(result("gate1a_writing", checks, ev))
