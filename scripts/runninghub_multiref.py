#!/usr/bin/env python3
"""Generate an image with RunningHub's multi-reference AI App.

Uploads local reference images, submits the app, polls, and downloads the result.
The API key is never printed.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
import urllib.request
from pathlib import Path

DEFAULT_APP_ID = "2130919237806985218"
BASE = "https://www.runninghub.ai/openapi/v2"
TEXT_NODE = "14"
REF_NODES = ["15", "16", "18", "19", "20", "22"]


def load_key() -> str:
    key = os.environ.get("RUNNINGHUB_API_KEY", "").strip()
    if key:
        return key
    p = Path.home() / ".dsh" / "secrets" / "runninghub.env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("RUNNINGHUB_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise SystemExit("RUNNINGHUB_API_KEY not found")


def post_json(url: str, key: str, payload: dict, timeout: int = 90) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def upload_file(path: Path, key: str) -> str:
    boundary = "----DSH" + uuid.uuid4().hex
    data = path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode("utf-8") + data + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(
        f"{BASE}/media/upload/binary",
        data=body,
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        obj = json.loads(r.read().decode("utf-8"))
    d = obj.get("data") or {}
    ref = d.get("fileName") or d.get("download_url")
    if not ref:
        raise RuntimeError(f"upload failed: {obj}")
    print(f"uploaded={path.name} ref={ref}")
    return ref


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("output")
    ap.add_argument("--ref", action="append", default=[], help="local reference image; repeat up to 6")
    ap.add_argument("--app-id", default=DEFAULT_APP_ID)
    ap.add_argument("--instance-type", default="default", choices=["default", "plus", "ultra"])
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()
    if not args.ref:
        raise SystemExit("at least one --ref is required")

    key = load_key()
    refs = [upload_file(Path(p), key) for p in args.ref[:6]]
    nodes = [{"nodeId": TEXT_NODE, "fieldName": "text", "fieldValue": args.prompt, "description": None}]
    for node_id, ref in zip(REF_NODES, refs):
        nodes.append({"nodeId": node_id, "fieldName": "image", "fieldValue": ref, "description": None})
    payload = {"nodeInfoList": nodes, "instanceType": args.instance_type, "usePersonalQueue": "false"}
    submit = post_json(f"{BASE}/run/ai-app/{args.app_id}", key, payload)
    task_id = submit.get("taskId")
    if not task_id:
        print(json.dumps(submit, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    print(f"taskId={task_id} status={submit.get('status')}")

    deadline = time.time() + args.timeout
    result = None
    while time.time() < deadline:
        time.sleep(4)
        try:
            result = post_json(f"{BASE}/query", key, {"taskId": task_id})
        except Exception as e:
            print(f"query retry: {e}", file=sys.stderr)
            continue
        print(f"status={result.get('status')}")
        if result.get("status") == "SUCCESS":
            break
        if result.get("status") in ("FAILED", "CANCELLED"):
            print(json.dumps(result, ensure_ascii=False, indent=2), file=sys.stderr)
            return 1
    else:
        print("timeout waiting for task", file=sys.stderr)
        return 1

    results = result.get("results") or []
    if not results:
        print("no results", file=sys.stderr)
        return 1
    url = results[0].get("url")
    if not url:
        print("result has no url", file=sys.stderr)
        return 1
    url = url.replace(" ", "%20")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "DSH-runninghub/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    out.write_bytes(data)
    print(f"downloaded={out} bytes={len(data)}")
    print(json.dumps({"taskId": task_id, "usage": result.get("usage"), "result": results[0]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
