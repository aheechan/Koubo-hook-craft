#!/usr/bin/env python3
import sys, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import project_prefix, load_policy, rows, result, validate_contract, has_approval

project = Path(sys.argv[1]); prefix = project_prefix(project); policy = load_policy(prefix)
p = project / f"{prefix}_asset_registry.csv"
checks = {}; ev = {}
if not p.exists():
    checks["registry"] = "fail"
    raise SystemExit(result("gate2b_asset", checks, ev))
errs, info = validate_contract(p, "asset_registry.json")
checks["schema"] = "pass" if not errs else "fail"
rs = rows(p) or []
approved = [r for r in rs if r.get("status") == "approved"]
checks["approved"] = "pass" if approved else "fail"
bad_card_units = [r.get("asset_id") for r in approved
                  if r.get("role") == "data_card" and not str(r.get("unit_id", "")).strip()]
checks["data_card_unit_id"] = "pass" if not bad_card_units else "fail"
ev["data_card_missing_unit"] = bad_card_units[:10]
missing = [r["asset_id"] for r in approved if not (project / r.get("file", "")).exists()]
checks["files"] = "pass" if not missing else "fail"
# unique identity: asset_id / sha256 / dhash / visual_id
for field, label in [("sha256", "sha256_unique"), ("dhash", "dhash_unique"), ("visual_id", "visual_id_unique")]:
    vals = [r.get(field) for r in rs if r.get(field)]
    checks[label] = "pass" if len(vals) == len(set(vals)) else "fail"
# hash on disk must match registry
bad_hash = []
for r in approved:
    fp = project / r.get("file", "")
    if fp.exists() and r.get("sha256"):
        actual = hashlib.sha256(fp.read_bytes()).hexdigest()
        if actual != r["sha256"]:
            bad_hash.append(r.get("asset_id"))
checks["sha256_match"] = "pass" if not bad_hash else "fail"
# ownership for core roles
own_roles = set(policy.get("ownership_roles", []))
bad_own = [r.get("asset_id") for r in approved if r.get("role") in own_roles
           and not all(str(r.get(k, "")).strip() for k in ("source_url", "license", "author", "retrieved_at"))]
checks["ownership"] = "pass" if not bad_own else "fail"
bad_footage = [r.get("asset_id") for r in approved
               if r.get("role") in ("lip_sync_source", "data_card")
               and "shot_plan/footage" in str(r.get("file", "")).lower().replace("\\", "/")]
checks["footage_whitelist"] = "pass" if not bad_footage else "fail"
req = policy.get("required_approvals", {}).get("step2.5b", [])
checks["approval"] = "pass" if all(has_approval(project, x) for x in req) else "fail"
ev.update(info); ev.update({"approved": len(approved), "missing": missing[:10], "errors": errs[:10],
                            "bad_hash": bad_hash[:10], "bad_ownership": bad_own[:10]})
raise SystemExit(result("gate2b_asset", checks, ev))
