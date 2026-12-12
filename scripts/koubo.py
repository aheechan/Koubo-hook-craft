#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A-prime single entry: state / next / gate / advance / approve / ready."""
import argparse, json, subprocess, sys, os, csv
from datetime import datetime, timezone
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "gates"))
from common import project_prefix, load_policy

WORKFLOW = json.loads((SKILL / "workflow.json").read_text(encoding="utf-8"))
STEPS = {s["id"]: s for s in WORKFLOW["steps"]}
ORDER = [s["id"] for s in WORKFLOW["steps"]]

def now(): return datetime.now(timezone.utc).isoformat()
def state_dir(p): return p / "Agent_Work" / "state"
def state_path(p): return state_dir(p) / f"{project_prefix(p)}_state.json"
def approvals_path(p): return state_dir(p) / f"{project_prefix(p)}_approvals.json"

def read_json(p, default=None):
    if not p.exists(): return default
    return json.loads(p.read_text(encoding="utf-8"))

def write_json(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, p)

def scaffold(p):
    dirs = [
        "online_search/image/candidates", "online_search/image/api_gen", "online_search/image/api_gen_refs",
        "online_search/video", "online_search/entity", "online_search/visual_units/search",
        "online_search/visual_units/search_all", "online_search/logs",
        "shot_plan/footage", "shot_plan/data_cards", "shot_plan/i2v", "shot_plan/i2v_frames",
        "state",
    ]
    for d in dirs: (p / "Agent_Work" / d).mkdir(parents=True, exist_ok=True)
    for d in ("VO_render", "VO_face render"):
        (p / d).mkdir(parents=True, exist_ok=True)

def require_state(p):
    s = read_json(state_path(p))
    if not s:
        print(json.dumps({"error": "state not initialized", "hint": "python koubo.py init <project> --step step0"}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    return s

def seed_templates(p):
    """Copy empty CSV headers for a new project; never overwrite existing files."""
    td = SKILL / "templates"
    if not td.exists():
        return
    prefix = project_prefix(p)
    for f in td.glob("*.csv"):
        dst = p / f"{prefix}_{f.name}"
        if not dst.exists():
            dst.write_bytes(f.read_bytes())

def cmd_init(args):
    p = Path(args.project)
    if args.step != "step0":
        print(json.dumps({"error": "init only allows step0", "hint": "use adopt --confirm for legacy projects"}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    scaffold(p)
    seed_templates(p)
    step = "step0"
    s = {"project": project_prefix(p), "step": step, "status": "active", "attempt": 0,
         "workflow_version": WORKFLOW["version"], "updated_at": now()}
    write_json(state_path(p), s)
    cr = subprocess.run([sys.executable, str(SKILL / "scripts/check_credentials.py")],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if cr.stdout.strip():
        print(cr.stdout.strip())
    print(json.dumps(s, ensure_ascii=False, indent=2))

def cmd_adopt(args):
    p = Path(args.project)
    if not args.confirm:
        print(json.dumps({"error": "adopt requires --confirm", "hint": "adopt records a legacy takeover and must be explicit"}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    if args.step not in STEPS:
        print(json.dumps({"error": "unknown step", "step": args.step}, ensure_ascii=False, indent=2)); raise SystemExit(2)
    scaffold(p)
    s = {"project": project_prefix(p), "step": args.step, "status": "active", "attempt": 0,
         "workflow_version": WORKFLOW["version"], "adopted": True, "updated_at": now()}
    write_json(state_path(p), s)
    print(json.dumps(s, ensure_ascii=False, indent=2))

def cmd_status(args):
    p = Path(args.project); print(json.dumps(read_json(state_path(p), {"initialized": False}), ensure_ascii=False, indent=2))

def cmd_next(args):
    p = Path(args.project); s = require_state(p); step = STEPS.get(s["step"])
    if not step:
        print(json.dumps({"error": "unknown step", "step": s["step"]}, ensure_ascii=False, indent=2)); return
    print(json.dumps({"step": step["id"], "title": step["title"], "status": s.get("status"),
                      "gate": step["gate"], "allowed_actions": step["allowed_actions"],
                      "forbidden_actions": step["forbidden_actions"],
                      "next": step["next"]}, ensure_ascii=False, indent=2))

def preflight(p, step):
    prefix = project_prefix(p)
    missing = []
    for req in step.get("requires", []):
        q = p / req.replace("EPxx", prefix)
        if not q.exists():
            missing.append(str(q.relative_to(p)))
    return missing

def run_gate(p, step):
    missing = preflight(p, step)
    if missing:
        data = {"gate": step["gate"], "status": "fail",
                "checks": {"requires": "fail"},
                "evidence": {"missing_requires": missing}}
        return 1, data, json.dumps(data, ensure_ascii=False, indent=2)
    code = subprocess.run([sys.executable, str(SKILL / step["gate"]), str(p)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = (code.stdout or "") + (code.stderr or "")
    try:
        data = json.loads(code.stdout)
    except Exception:
        data = {"gate": step["gate"], "status": "fail", "raw": text[-4000:]}
    return code.returncode, data, text

def record_failure(s, p, step, data):
    if step["id"] != s.get("step"):
        s["status"] = "blocked"
        s["blocked_reason"] = f"gate {step['id']} failed"
        return
    s["attempt"] = int(s.get("attempt", 0)) + 1
    s["last_gate_status"] = "fail"
    s["blocked_reason"] = (data.get("evidence") or {}).get("next_action") or f"gate {step['id']} failed"
    max_attempts = int(load_policy(project_prefix(p)).get("max_gate_attempts", 3))
    if s["attempt"] >= max_attempts:
        s["status"] = "blocked"
        s["blocked_reason"] = f"blocked after {max_attempts} failures: {s['blocked_reason']}"
    else:
        s["status"] = "active"

def cmd_gate(args):
    p = Path(args.project); s = require_state(p)
    step = STEPS.get(args.step or s["step"])
    if not step:
        print(json.dumps({"error": "unknown step"}, ensure_ascii=False, indent=2)); raise SystemExit(2)
    code, data, text = run_gate(p, step)
    if args.dry_run:
        print(text if text.strip().startswith("{") else json.dumps(data, ensure_ascii=False, indent=2))
        raise SystemExit(code)
    ev = state_dir(p) / f"{project_prefix(p)}_gate_{step['id']}.json"
    write_json(ev, data)
    s.update({"last_gate": str(ev.relative_to(p)), "last_gate_status": data.get("status"), "updated_at": now()})
    if step["id"] == s.get("step"):
        if code == 0:
            s["status"] = "ready"; s["attempt"] = 0; s.pop("blocked_reason", None)
        else:
            record_failure(s, p, step, data)
    write_json(state_path(p), s)
    print(text if text.strip().startswith("{") else json.dumps(data, ensure_ascii=False, indent=2))
    raise SystemExit(code)

def cmd_advance(args):
    p = Path(args.project); s = require_state(p)
    if s.get("status") == "blocked":
        print(json.dumps({"error": "blocked", "reason": s.get("blocked_reason"), "hint": "koubo approve <project> unblock --unblock"}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    step = STEPS.get(s["step"])
    if not step: print(json.dumps({"error": "unknown step"}, ensure_ascii=False)); raise SystemExit(2)
    code, data, text = run_gate(p, step)
    if code != 0:
        record_failure(s, p, step, data)
        write_json(state_path(p), s); print(text); raise SystemExit(1)
    nxt = step["next"]
    s.update({"step": nxt, "status": "ready" if nxt == "ready" else "active", "attempt": 0, "updated_at": now()})
    s.pop("blocked_reason", None)
    if nxt == "ready":
        s["status"] = "ready"
    write_json(state_path(p), s)
    print(json.dumps({"advanced_to": nxt, "state": s}, ensure_ascii=False, indent=2))

def cmd_approve(args):
    p = Path(args.project); s = require_state(p)
    a = read_json(approvals_path(p), {"project": project_prefix(p), "approvals": []})
    a["approvals"].append({"approval": args.name, "scope": args.scope or [], "message": args.message or "",
                           "approved_by": "user", "timestamp": now()})
    write_json(approvals_path(p), a)
    if args.unblock:
        s["status"] = "active"; s["attempt"] = 0; s.pop("blocked_reason", None)
        write_json(state_path(p), s)
    print(json.dumps({"approvals": a, "state": s}, ensure_ascii=False, indent=2))

def cmd_ready(args):
    p = Path(args.project); s = require_state(p)
    if s.get("step") not in ("step4", "ready"):
        print(json.dumps({"error": "ready requires step4 or ready", "current_step": s.get("step")}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    step = STEPS.get("step4")
    code, data, text = run_gate(p, step)
    if code != 0:
        print(text); raise SystemExit(1)
    need = [p / f"{project_prefix(p)}_{n}" for n in ["shot_plan.csv", "media_manifest.csv", "plate_meta.csv", "step25_review.json"]]
    missing = [str(x.name) for x in need if not x.exists()]
    if missing:
        print(json.dumps({"error": "missing", "files": missing}, ensure_ascii=False)); raise SystemExit(1)
    import hashlib
    def sha(x): return hashlib.sha256(x.read_bytes()).hexdigest()
    prefix = project_prefix(p)
    shot_rows = list(csv.DictReader(open(p / f"{prefix}_shot_plan.csv", encoding="utf-8-sig")))
    media_rows = list(csv.DictReader(open(p / f"{prefix}_media_manifest.csv", encoding="utf-8-sig")))
    reg_rows = list(csv.DictReader(open(p / f"{prefix}_asset_registry.csv", encoding="utf-8-sig")))
    spare_rows = list(csv.DictReader(open(p / f"{prefix}_spare_i2v.csv", encoding="utf-8-sig"))) if (p / f"{prefix}_spare_i2v.csv").exists() else []
    reg_mt = {r.get("asset_id"): r.get("media_type") for r in reg_rows}
    shot_i2v = sum(1 for r in shot_rows if r.get("asset_type") in ("i2v", "video"))
    reg_i2v = sum(1 for r in shot_rows if r.get("asset_type") in ("i2v", "video") and reg_mt.get(r.get("asset_id")) in ("i2v", "video"))
    counts = {"i2v_placements": shot_i2v, "registry_i2v": reg_i2v,
              "spare_i2v": len(spare_rows), "media_rows": len(media_rows), "shot_rows": len(shot_rows)}
    if shot_i2v != reg_i2v:
        print(json.dumps({"error": "R6 counts mismatch", "counts": counts}, ensure_ascii=False)); raise SystemExit(1)
    ready = {"status": "ready", "project": prefix, "finished_at": now(),
             "files": {x.name: sha(x) for x in need}, "counts": counts, "gate": data}
    write_json(p / f"{project_prefix(p)}_READY.json", ready)
    s["status"] = "done"; write_json(state_path(p), s)
    print(json.dumps(ready, ensure_ascii=False, indent=2))

def main():
    ap = argparse.ArgumentParser(prog="koubo")
    sub = ap.add_subparsers(dest="cmd", required=True)
    def add(name, fn):
        x = sub.add_parser(name); x.add_argument("project"); x.set_defaults(fn=fn); return x
    x = add("init", cmd_init); x.add_argument("--step", default="step0")
    x = add("adopt", cmd_adopt); x.add_argument("--step", required=True); x.add_argument("--confirm", action="store_true")
    add("status", cmd_status); add("next", cmd_next); add("advance", cmd_advance); add("ready", cmd_ready)
    x = add("gate", cmd_gate); x.add_argument("--step", default=None); x.add_argument("--dry-run", action="store_true")
    x = add("approve", cmd_approve); x.add_argument("name"); x.add_argument("--scope", nargs="*", default=[]); x.add_argument("--message", default=""); x.add_argument("--unblock", action="store_true")
    args = ap.parse_args(); args.fn(args)

if __name__ == "__main__":
    main()
