#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Asset allocator: plan / finalize.

Usage:
  python scripts/assign_assets.py <project> <prefix> --phase plan [--report]
  python scripts/assign_assets.py <project> <prefix> --phase finalize [--report]

The allocator is the only writer of pre_shot_plan asset bindings.
"""
import argparse, csv, hashlib, json, math, shutil, subprocess, sys
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "gates"))
from common import load_policy
TODAY = date.today().isoformat()
PERSON_ROLES = {"person", "portrait", "lip_sync_source"}
RESERVED_ROLES = PERSON_ROLES | {"data_card", "i2v_frame"}


def read(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project_asset(project, row):
    p = Path(str(row.get("file", "")))
    return p if p.is_absolute() else project / p


def media_mirror(project, prefix, shot, reg):
    """Copy every shot asset into the delivery mirror so manifest match can be true."""
    policy = load_policy(prefix)
    root = project / policy.get("media_mirror_root", "delivery")
    for r in shot:
        rel = next((x.get("file") for x in reg if x.get("asset_id") == r.get("asset_id")), "")
        if not rel:
            continue
        src = project / rel
        if not src.exists():
            continue
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return root


def clip_len(project, row):
    p = project_asset(project, row)
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
            capture_output=True, text=True, timeout=10).stdout.strip()
        return float(out) if out else 1e9
    except Exception:
        return 1e9


def timing_map(project, prefix):
    p = project / f"{prefix}_sentence_timing.json"
    if not p.exists():
        raise SystemExit(f"missing {p.name}")
    data = json.loads(p.read_text(encoding="utf-8"))
    out = {}
    for s in data.get("sentences", []):
        out[s["sentence_id"]] = float(s["t_out"]) - float(s["t_in"])
    return out, {s["sentence_id"]: s for s in data.get("sentences", [])}


def unit_time(unit, sents, secs):
    ids = [x.strip() for x in str(unit.get("sentence_ids", "")).split("|") if x.strip()]
    ids = [x for x in ids if x in sents]
    if not ids:
        return 0.0, 0.0
    return min(float(sents[x]["t_in"]) for x in ids), max(float(sents[x]["t_out"]) for x in ids)


def choose_asset(rows, unit, used):
    p = unit.get("P"); uid = unit.get("unit_id")
    cand = [r for r in rows if r.get("status") == "approved"
            and r.get("role") not in RESERVED_ROLES
            and str(r.get("media_type")) == "image"
            and r.get("asset_id") not in used
            and (r.get("visual_id") or r.get("sha256")) not in used]
    exact = [r for r in cand if r.get("unit_id") == uid]
    same_p = [r for r in cand if r.get("P") == p]
    return (exact or same_p or cand or [None])[0]


def unit_sentence_ids(unit):
    return [x.strip() for x in str(unit.get("sentence_ids", "")).split("|") if x.strip()]


def split_ids(s):
    return [x.strip() for x in str(s or "").replace("|", ",").split(",") if x.strip()]


def bind_card(rows, unit):
    return next((r for r in rows if r.get("role") == "data_card"
                 and r.get("unit_id") == unit.get("unit_id")
                 and r.get("status") == "approved"), None)


def bind_person(rows, unit, first_person, used):
    for sid in unit_sentence_ids(unit):
        eid = first_person.get(sid)
        if not eid:
            continue
        r = next((x for x in rows if x.get("role") == "person"
                  and x.get("entity_id") == eid
                  and x.get("asset_id") not in used), None)
        if r:
            return r
    return None


def pick_person_unit(units, sentence_id):
    """Pick the plate/portrait unit for a person sentence.

    A sentence may be split into a portrait unit and a normal scene unit.
    Only the portrait/plate unit consumes the person asset; the other units
    stay in the general asset pool. If the sentence has no portrait/plate unit,
    no person asset is forced.
    """
    cand = [u for u in units if sentence_id in unit_sentence_ids(u)]
    for u in cand:
        text = f"{u.get('shot_brief', '')} {u.get('carrier', '')}".lower()
        if any(k in text for k in ("肖像", "portrait", "plate", "人物")):
            return u
    return None


def prepare_frame(project, prefix, source, unit_id):
    outdir = project / "Agent_Work" / "shot_plan" / "i2v_frames"
    outdir.mkdir(parents=True, exist_ok=True)
    dst = outdir / f"{prefix}_{unit_id}_16x9.jpg"
    cmd = [sys.executable, str(SKILL / "scripts" / "prepare_i2v_frame.py"),
           str(project_asset(project, source)), str(dst)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise SystemExit(f"prepare_i2v_frame failed: {p.stdout}{p.stderr}")
    return dst


def plan(project, prefix, report=False):
    chk = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_new_project.py"),
                          str(project), prefix], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if chk.returncode != 0:
        print(chk.stdout or chk.stderr)
        raise SystemExit("new-project preflight failed")
    reg = read(project / f"{prefix}_asset_registry.csv")
    units = read(project / f"{prefix}_visual_units.csv")
    ents = {r.get("entity_id"): r for r in read(project / f"{prefix}_entity_register.csv")}
    occ = read(project / f"{prefix}_entity_occurrence.csv")
    ent_name = {}
    for e in ents.values():
        for k in [e.get("entity_id"), e.get("canonical_name")]:
            if k:
                ent_name[str(k).strip()] = e.get("entity_id")
        for k in split_ids(e.get("aliases_zh", "")) + split_ids(e.get("aliases_en", "")):
            ent_name[k] = e.get("entity_id")
    first_person = {}
    for o in occ:
        if str(o.get("first_appearance", "")).lower() != "true" or str(o.get("entity_type", "")).upper() != "PERSON":
            continue
        raw = o.get("entity") or o.get("entity_id") or ""
        first_person[o.get("sentence_id")] = ent_name.get(str(raw).strip(), raw)
    secs, sents = timing_map(project, prefix)
    if not reg or not units:
        raise SystemExit("need asset_registry + visual_units")
    # normalize lifecycle and person verification
    by_id = {r.get("asset_id"): r for r in reg}
    for r in reg:
        r.setdefault("lifecycle", "available")
        r.setdefault("entity_id", "")
        if r.get("role") == "person":
            eid = str(r.get("entity_id", "")).strip()
            e = ents.get(eid) if eid else None
            if not e or e.get("status") != "verified_identity":
                raise SystemExit(f"person not verified or no entity_id: {r.get('asset_id')}")
            r["lifecycle"] = "person_verified"
    # group units by P
    by_p = {}
    for u in units:
        by_p.setdefault(u.get("P"), []).append(u)
    pre, i2v, used = [], [], set()
    for p in sorted(by_p):
        us = sorted(by_p[p], key=lambda u: unit_time(u, sents, secs)[0])
        sec = sum(secs.get(x, 0.0) for x in [s.strip() for u in us for s in str(u.get("sentence_ids", "")).split("|") if s.strip()])
        n = len(us)
        if n >= 4 and math.floor(sec / 3) >= 4:
            want = 4 if n >= 6 else 1
        else:
            want = 0
        person_units = set()
        for sid in first_person:
            pu = pick_person_unit(us, sid)
            if pu:
                person_units.add(pu.get("unit_id"))
        card_units = {u.get("unit_id") for u in us if bind_card(reg, u)}
        eligible = [u for u in us if u.get("unit_id") not in person_units
                    and u.get("unit_id") not in card_units
                    and choose_asset(reg, u, used)]
        want = min(want, len(eligible))
        chosen_i2v = {u.get("unit_id") for u in eligible[:want]}
        for idx, u in enumerate(us, 1):
            t0, t1 = unit_time(u, sents, secs)
            is_i2v = u.get("unit_id") in chosen_i2v
            if is_i2v:
                a = choose_asset(reg, u, used)
                if not a:
                    raise SystemExit(f"no non-person asset for i2v {u.get('unit_id')}")
                used.add(a.get("asset_id")); used.add(a.get("visual_id") or a.get("sha256"))
                fid = f"{prefix}_FRAME_{u.get('unit_id')}"
                if not report:
                    frame = prepare_frame(project, prefix, a, u.get("unit_id"))
                    reg.append({
                        "asset_id": fid, "visual_id": a.get("visual_id") or a.get("sha256"),
                        "dhash": a.get("dhash", ""), "sha256": sha(frame),
                        "file": str(frame.relative_to(project)), "media_type": "image",
                        "source_type": a.get("source_type", "upload"), "role": "i2v_frame",
                        "P": p, "unit_id": u.get("unit_id"), "status": "approved",
                        "used_in": "", "sourcing_status": a.get("sourcing_status", ""),
                        "search_status": a.get("search_status", ""), "source_url": a.get("source_url", ""),
                        "license": a.get("license", ""), "author": a.get("author", ""),
                        "retrieved_at": a.get("retrieved_at", ""), "lifecycle": "framed",
                    })
                a["lifecycle"] = "selected_frame"
                pre.append({"placement_id": f"PL_{p}_{idx:02d}", "P": p,
                            "sentence_id": str(u.get("sentence_ids", "")).split("|")[0],
                            "unit_id": u.get("unit_id"), "t_in": t0, "t_out": t1,
                            "asset_id": "", "asset_type": "i2v",
                            "first_frame_asset": fid, "duration": round(t1 - t0, 3)})
                i2v.append({"P": p, "i2v_index": f"{idx:02d}", "unit_id": u.get("unit_id"),
                            "start": t0, "end": t1, "duration": round(t1 - t0, 3),
                            "first_frame_asset": fid})
            else:
                a = bind_card(reg, u)
                if not a and u.get("unit_id") in person_units:
                    a = bind_person(reg, u, first_person, used)
                    if not a:
                        raise SystemExit(
                            f"person unit {u.get('unit_id')} has no verified person asset; "
                            f"check asset_registry.entity_id / status")
                if not a and u.get("unit_id") not in person_units:
                    a = choose_asset(reg, u, used)
                if not a:
                    raise SystemExit(f"no asset for unit {u.get('unit_id')}")
                used.add(a.get("asset_id")); used.add(a.get("visual_id") or a.get("sha256"))
                a["lifecycle"] = "used_still"
                pre.append({"placement_id": f"PL_{p}_{idx:02d}", "P": p,
                            "sentence_id": str(u.get("sentence_ids", "")).split("|")[0],
                            "unit_id": u.get("unit_id"), "t_in": t0, "t_out": t1,
                            "asset_id": a.get("asset_id"), "asset_type": "image",
                            "first_frame_asset": "", "duration": round(t1 - t0, 3)})
    fields_pre = ["placement_id", "P", "sentence_id", "unit_id", "t_in", "t_out",
                  "asset_id", "asset_type", "first_frame_asset", "duration"]
    fields_i2v = ["P", "i2v_index", "unit_id", "start", "end", "duration", "first_frame_asset"]
    if report:
        print(json.dumps({"pre": pre, "i2v": i2v}, ensure_ascii=False, indent=2))
        return
    write(project / f"{prefix}_pre_shot_plan.csv", pre, fields_pre)
    write(project / f"{prefix}_i2v_plan.csv", i2v, fields_i2v)
    reg_fields = list(reg[0].keys())
    if "entity_id" not in reg_fields:
        reg_fields.append("entity_id")
    write(project / f"{prefix}_asset_registry.csv", reg, reg_fields)
    print(f"plan rows={len(pre)} i2v={len(i2v)}")


def finalize(project, prefix, report=False):
    pre = read(project / f"{prefix}_pre_shot_plan.csv")
    i2v = read(project / f"{prefix}_i2v_plan.csv")
    reg = read(project / f"{prefix}_asset_registry.csv")
    for r in reg:
        r.setdefault("lifecycle", "available")
        r.setdefault("entity_id", "")
    by_id = {r.get("asset_id"): r for r in reg}
    idir = project / "Agent_Work" / "shot_plan" / "i2v"
    used = set()
    for r in i2v:
        p, idx = r["P"], str(r["i2v_index"]).zfill(2)
        candidates = [idir / f"{prefix}_I2V_{p}_{idx}.mp4", idir / f"{prefix}_{p}_{idx}_i2v.mp4"]
        f = next((x for x in candidates if x.exists()), None)
        if not f:
            raise SystemExit(f"missing i2v clip for {p}/{idx}")
        aid = f"I2V_{p}_{idx}"
        used.add(aid)
        if aid not in by_id:
            reg.append({"asset_id": aid, "visual_id": f"i2v_{p}_{idx}", "dhash": "",
                        "sha256": sha(f), "file": str(f.relative_to(project)),
                        "media_type": "i2v", "source_type": "ai", "role": "scene",
                        "P": p, "unit_id": r.get("unit_id"), "status": "approved",
                        "used_in": "", "sourcing_status": "generated", "search_status": "",
                        "source_url": "", "license": "", "author": "", "retrieved_at": TODAY,
                        "lifecycle": "used_i2v"})
            by_id[aid] = reg[-1]
        else:
            by_id[aid]["lifecycle"] = "used_i2v"
        for row in pre:
            if row.get("P") == p and row.get("unit_id") == r.get("unit_id"):
                row["asset_id"] = aid
        src = by_id.get(r.get("first_frame_asset"))
        if src:
            src["lifecycle"] = "i2v_source"
    shot = []
    plates = {r.get("placement_id"): r for r in read(project / f"{prefix}_plate_meta.csv")}
    units = {u.get("unit_id"): u for u in read(project / f"{prefix}_visual_units.csv")}
    for r in pre:
        a = by_id.get(r.get("asset_id"))
        if not a:
            raise SystemExit(f"asset missing in finalize: {r.get('asset_id')}")
        a["lifecycle"] = "used_i2v" if r.get("asset_type") == "i2v" else "used_still"
        pl = plates.get(r["placement_id"], {})
        u = units.get(r["unit_id"], {})
        ai_flag = "true" if ("_AI" in str(r.get("asset_id", "")) or a.get("source_type") == "ai") else "false"
        dur = float(r["t_out"]) - float(r["t_in"])
        trim_in = "1.0" if r.get("asset_type") in ("i2v", "video") else "0.0"
        trim_out = f"{min(clip_len(project, a), 1.0 + dur):.2f}" if r.get("asset_type") in ("i2v", "video") else f"{dur:.2f}"
        shot.append({"placement_id": r["placement_id"], "P": r["P"],
                     "sentence_id": r["sentence_id"], "visual_unit_id": r["unit_id"],
                     "t_in": r["t_in"], "t_out": r["t_out"], "asset_id": r["asset_id"],
                     "asset_type": r["asset_type"], "role": "shot",
                     "motion": (u.get("shot_brief") or "")[:60],
                     "status": "resolved", "plate_person": pl.get("plate_person", ""),
                     "plate_ai": ai_flag,
                     "plate_person_verified": pl.get("plate_person_verified", "false"),
                     "trim_in": trim_in, "trim_out": trim_out})
    spare = [{"asset_id": a.get("asset_id"), "reason": "unused i2v", "created_at": TODAY}
             for a in reg if a.get("media_type") == "i2v" and a.get("asset_id") not in used]
    if report:
        print(json.dumps({"shot": len(shot), "spare": spare}, ensure_ascii=False, indent=2))
        return
    write(project / f"{prefix}_shot_plan.csv", shot, list(shot[0].keys()) if shot else [])
    write(project / f"{prefix}_spare_i2v.csv", spare, ["asset_id", "reason", "created_at"])
    reg_fields = list(reg[0].keys())
    if "entity_id" not in reg_fields:
        reg_fields.append("entity_id")
    write(project / f"{prefix}_asset_registry.csv", reg, reg_fields)
    mirror = media_mirror(project, prefix, shot, reg)
    subprocess.run([sys.executable, str(SKILL / "scripts" / "build_media_manifest.py"),
                    str(project), prefix, str(project / f"{prefix}_media_manifest.csv"),
                    str(mirror)], check=False)
    print(f"finalize shot={len(shot)} spare={len(spare)} mirror={mirror}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project"); ap.add_argument("prefix")
    ap.add_argument("--phase", choices=["plan", "finalize"], required=True)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.phase == "plan":
        plan(Path(a.project), a.prefix, a.report)
    else:
        finalize(Path(a.project), a.prefix, a.report)


if __name__ == "__main__":
    main()
