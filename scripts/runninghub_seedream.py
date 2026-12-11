#!/usr/bin/env python3
"""Generate an image through RunningHub's AI App API, poll, and download it.

Secret lookup order:
1. RUNNINGHUB_API_KEY environment variable
2. ~/.dsh/secrets/runninghub.env (KEY=VALUE lines)

The API key is never printed. Result URLs expire after ~24h, so this script
downloads immediately.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_APP_ID = "2130919237806985218"
DEFAULT_NODE_ID = "14"
DEFAULT_FIELD = "text"
BASE = "https://www.runninghub.ai/openapi/v2"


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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", help="text prompt")
    ap.add_argument("output", help="output image path, e.g. image/foo.png")
    ap.add_argument("--app-id", default=DEFAULT_APP_ID)
    ap.add_argument("--node-id", default=DEFAULT_NODE_ID)
    ap.add_argument("--field-name", default=DEFAULT_FIELD)
    ap.add_argument("--instance-type", default="default", choices=["default", "plus", "ultra"])
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    key = load_key()
    payload = {
        "nodeInfoList": [
            {
                "nodeId": args.node_id,
                "fieldName": args.field_name,
                "fieldValue": args.prompt,
                "description": None,
            }
        ],
        "instanceType": args.instance_type,
        "usePersonalQueue": "false",
    }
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
        status = result.get("status")
        print(f"status={status}")
        if status == "SUCCESS":
            break
        if status in ("FAILED", "CANCELLED"):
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
    # RunningHub result URLs can contain spaces (e.g. "Seedream V5 Lite").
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
