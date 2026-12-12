#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared helpers for A-prime gates."""
import csv, json, re, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]

def project_prefix(project: Path) -> str:
    import os
    p = os.environ.get("KOUBO_PREFIX")
    if p:
        return p
    m = re.search(r"ep[-_ ]?(\d+)", project.name, re.I)
    return f"EP{int(m.group(1)):02d}" if m else "EP00"

def load_policy(prefix: str) -> dict:
    base = json.loads((SKILL / "policy/default.json").read_text(encoding="utf-8"))
    p = SKILL / "policy" / f"{prefix.lower()}.json"
    if p.exists():
        base.update(json.loads(p.read_text(encoding="utf-8")))
    base["project_prefix"] = prefix
    return base

def rows(path: Path):
    if not path.exists():
        return None
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def approvals(project: Path):
    p = project / "Agent_Work" / "state" / f"{project_prefix(project)}_approvals.json"
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("approvals", [])
    except Exception:
        return []

def has_approval(project: Path, name: str) -> bool:
    return any(a.get("approval") == name for a in approvals(project))

def result(name, checks, evidence=None):
    ok = all(v == "pass" for v in checks.values())
    out = {
        "gate": name,
        "status": "pass" if ok else "fail",
        "checks": checks,
        "evidence": evidence or {},
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if ok else 1

def run(script, *args):
    cmd = [sys.executable, str(SKILL / script), *map(str, args)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")

def validate_contract(path: Path, contract_name: str):
    c = json.loads((SKILL / "contracts" / contract_name).read_text(encoding="utf-8"))
    rs = rows(path)
    if rs is None:
        return [f"missing {path.name}"], {}
    if not rs:
        return ([] if c.get("allow_empty") else [f"empty {path.name}"]), {}
    header = list(rs[0].keys())
    errs = [f"missing field {x}" for x in c["required"] if x not in header]
    pk = c.get("primary_key")
    if isinstance(pk, list):
        if all(k in header for k in pk):
            vals = [tuple(r.get(k, "") for k in pk) for r in rs]
            if len(vals) != len(set(vals)):
                errs.append(f"duplicate {'+'.join(pk)}")
    elif pk and pk in header:
        vals = [r[pk] for r in rs]
        if len(vals) != len(set(vals)):
            errs.append(f"duplicate {pk}")
    for r in rs:
        for f in c.get("nonempty", []):
            if not str(r.get(f, "")).strip():
                errs.append(f"empty {f} in {r.get(pk, '?')}")
        for f, allowed in c.get("enums", {}).items():
            if r.get(f) and r[f] not in allowed:
                errs.append(f"bad {f}={r[f]} in {r.get(pk, '?')}")
    return errs, {"rows": len(rs), "header": header}

def unit_key(row):
    """shot_plan uses visual_unit_id; pre_shot/i2v use unit_id."""
    return row.get("visual_unit_id") or row.get("unit_id") or ""

def visual_key(row):
    return row.get("sha256") or row.get("visual_id") or ""

def lifecycle_of(reg_rows, asset_id):
    return next((r.get("lifecycle") for r in reg_rows if r.get("asset_id") == asset_id), None)

def hamming(a, b):
    try:
        return (int(str(a), 16) ^ int(str(b), 16)).bit_count()
    except Exception:
        return 64

def spare_read(project: Path, prefix: str):
    return rows(project / f"{prefix}_spare_i2v.csv") or []

