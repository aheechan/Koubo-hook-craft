#!/usr/bin/env python3
import sys, json, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SKILL, project_prefix, load_policy, rows, result, validate_contract, run

project = Path(sys.argv[1]); prefix = project_prefix(project); policy = load_policy(prefix)
checks = {}; ev = {}
reg = project / f"{prefix}_entity_register.csv"
occ = project / f"{prefix}_entity_occurrence.csv"
checks["register_contract"] = "pass" if reg.exists() else "fail"
if reg.exists():
    errs, info = validate_contract(reg, "entity_register.json")
    checks["register_schema"] = "pass" if not errs else "fail"; ev["register"] = info; ev["register_errors"] = errs[:8]
else:
    checks["register_schema"] = "fail"
checks["occurrence"] = "pass" if (occ.exists() or not policy.get("require_occurrence", True)) else "fail"
if occ.exists():
    errs, info = validate_contract(occ, "entity_occurrence.json")
    checks["occurrence_schema"] = "pass" if not errs else "fail"; ev["occurrence"] = info; ev["occurrence_errors"] = errs[:8]
elif policy.get("require_occurrence", True):
    checks["occurrence_schema"] = "fail"
else:
    checks["occurrence_schema"] = "pass"
if reg.exists():
    c1,_ = run("scripts/check_entity_register.py", reg, project / f"{prefix}_sentence_timing.json")
    checks["search_gate"] = "pass" if c1 == 0 else "fail"
    c2,_ = run("scripts/check_core_entities.py", reg)
    checks["p0_core"] = "pass" if c2 == 0 else "fail"
else:
    checks["search_gate"] = checks["p0_core"] = "fail"
# coverage
pool = project / policy.get("candidate_pool", f"{prefix}_search_candidate_pool.csv")
shot = project / f"{prefix}_shot_plan.csv"
pre = project / f"{prefix}_pre_shot_plan.csv"
if pool.exists():
    perr, pinfo = validate_contract(pool, "search_candidate_pool.json")
    checks["candidate_pool_contract"] = "pass" if not perr else "fail"
    ev["candidate_pool"] = pinfo; ev["candidate_pool_errors"] = perr[:10]
else:
    checks["candidate_pool_contract"] = "fail"
if pool.exists() and pre.exists():
    code, out = run("scripts/time_coverage.py", shot, project / f"{prefix}_sentence_timing.json", pool, project / f"{prefix}_coverage.json", pre)
    try:
        cov = json.loads((project / f"{prefix}_coverage.json").read_text(encoding="utf-8"))
        ev["coverage"] = cov
        checks["search_coverage"] = "pass" if cov.get("search_gate") is True else "fail"
        checks["close_read"] = "pass" if cov.get("close_read_gate") is True else "fail"
        checks["planned_usage"] = "pass" if cov.get("planned_gate") is True else "fail"
    except Exception:
        checks["search_coverage"] = checks["planned_usage"] = checks["close_read"] = "fail"
else:
    checks["search_coverage"] = checks["planned_usage"] = checks["close_read"] = "fail"
# actual_usage belongs to step4; do not require shot_plan here.

# data inventory + data cards
data = project / f"{prefix}_data_inventory.csv"
cards = project / f"{prefix}_data_card_inventory.csv"
if not policy.get("require_data_inventory", True):
    for k in ("data_inventory", "data_card_inventory", "one_card_per_fact", "card_text_unique", "ai_redraw_approved"):
        checks[k] = "pass"
    ev["data_inventory_skipped"] = True
else:
    if data.exists():
        derrs, dinfo = validate_contract(data, "data_inventory.json")
        checks["data_inventory"] = "pass" if not derrs else "fail"
        ev["data_inventory"] = dinfo; ev["data_errors"] = derrs[:10]
    else:
        checks["data_inventory"] = "fail"
        ev["data_inventory_hint"] = "create header-only file if the project has no numeric data"
    if cards.exists():
        cerrs, cinfo = validate_contract(cards, "data_card_inventory.json")
        checks["data_card_inventory"] = "pass" if not cerrs else "fail"
        ev["data_card_inventory"] = cinfo; ev["card_errors"] = cerrs[:10]
        cr = rows(cards) or []
        from collections import Counter
        cnt = Counter(r.get("data_id") for r in cr)
        checks["one_card_per_fact"] = "pass" if all(v == 1 for v in cnt.values()) else "fail"
        texts = [r.get("card_text") for r in cr if r.get("card_text")]
        checks["card_text_unique"] = "pass" if len(texts) == len(set(texts)) else "fail"
        bad_ai = [r.get("card_id") for r in cr if r.get("ai_redraw") == "true" and (r.get("status") != "approved" or not r.get("source_url"))]
        checks["ai_redraw_approved"] = "pass" if not bad_ai else "fail"
        ev["ai_redraw_bad"] = bad_ai[:10]
    else:
        checks["data_card_inventory"] = checks["one_card_per_fact"] = checks["card_text_unique"] = checks["ai_redraw_approved"] = "fail"
        ev["data_card_hint"] = "create header-only file if the project has no numeric data"
raise SystemExit(result("gate2_search", checks, ev))
