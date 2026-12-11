#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Async API supervisor: submit, poll, detect lost queue, requeue, ledger.

Use only for idempotent generation stages (tts/i2v/lipsync).
"""
import csv
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

def _fail(name):
    print(f"missing {name} — run: python scripts/check_credentials.py")
    raise SystemExit(2)


GATEWAY = os.environ.get("API_GATEWAY") or _fail("API_GATEWAY")
COMFY = os.environ.get("COMFY_URL") or _fail("COMFY_URL")
TOKEN = os.environ.get("COMFY_API_TOKEN") or _fail("COMFY_API_TOKEN")
HEADERS = {"X-API-Token": TOKEN}
SESSION = requests.Session()
SESSION.trust_env = False  # never let a local proxy hijack LAN requests
MAX_ATTEMPTS = 3
LOST_AFTER_EMPTY_CHECKS = 3


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def log(path: Path, msg: str) -> None:
    print(msg, flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")


def queue_empty() -> bool:
    try:
        q = SESSION.get(COMFY + "/queue", timeout=5).json()
        return not q.get("queue_running") and not q.get("queue_pending")
    except Exception:
        return False


def result(prompt_id: str) -> dict:
    r = SESSION.get(GATEWAY + f"/result/{prompt_id}", headers=HEADERS, timeout=20)
    if r.status_code == 500:
        # 8188 restart window: not a task failure; keep the same prompt_id.
        return {"status": "pending", "transient_500": True}
    r.raise_for_status()
    return r.json()


def submit(path: str, payload: dict) -> str:
    r = SESSION.post(GATEWAY + path, headers=HEADERS, json=payload, timeout=60)
    r.raise_for_status()
    return r.json()["prompt_id"]


def wait_health(path: Path, timeout=180) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            h = SESSION.get(GATEWAY + "/health", timeout=5).json()
            if h.get("api") == "ok" and h.get("comfy") == "ok":
                return True
        except Exception:
            pass
        time.sleep(5)
    log(path, f"{now()} health timeout")
    return False


def run_task(stage, task_id, submit_path, payload, out_path, ledger, log_path, poll=10):
    """Submit one task; explicit lost -> requeue up to MAX_ATTEMPTS."""
    out_path = Path(out_path)
    if out_path.exists() and out_path.stat().st_size > 100_000:
        return "skip"
    if not wait_health(log_path):
        return "health_fail"
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            prompt_id = submit(submit_path, payload)
        except Exception as e:
            log(log_path, f"{now()} {stage} {task_id} submit_fail attempt={attempt} {e}")
            time.sleep(5 * attempt)
            continue
        end = time.time() + 2400
        while time.time() < end:
            try:
                j = result(prompt_id)
                st = j.get("status")
                if st == "completed":
                    files = j.get("files", [])
                    f = next((x for x in files if x.get("filename", "").lower().endswith((".mp4", ".mp3", ".wav"))), None)
                    if not f:
                        raise RuntimeError("completed without media")
                    data = SESSION.get(GATEWAY + f["url"], headers=HEADERS, timeout=300).content
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(data)
                    ledger.append((stage, task_id, prompt_id, attempt, "completed", now(), ""))
                    log(log_path, f"{now()} {stage} {task_id} completed attempt={attempt} bytes={len(data)}")
                    return "completed"
                if st == "lost":
                    ledger.append((stage, task_id, prompt_id, attempt, "lost", now(), "server reported lost"))
                    log(log_path, f"{now()} {stage} {task_id} lost attempt={attempt} prompt_id={prompt_id}")
                    break
                if j.get("transient_500"):
                    log(log_path, f"{now()} {stage} {task_id} result_500 transient; keep prompt_id")
                    time.sleep(poll)
                    continue
                if st in ("failed", "error"):
                    ledger.append((stage, task_id, prompt_id, attempt, "failed", now(), str(j)[:200]))
                    log(log_path, f"{now()} {stage} {task_id} failed attempt={attempt} {j}")
                    break
            except Exception as e:
                log(log_path, f"{now()} {stage} {task_id} poll_error {e}")
            time.sleep(poll)
        else:
            log(log_path, f"{now()} {stage} {task_id} timeout attempt={attempt}")
        time.sleep(3 * attempt)
    ledger.append((stage, task_id, "", MAX_ATTEMPTS, "exhausted", now(), "max attempts"))
    log(log_path, f"{now()} {stage} {task_id} exhausted")
    return "exhausted"


def write_ledger(path: Path, rows) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["stage", "task_id", "prompt_id", "attempt", "status", "updated_at", "error"])
        w.writerows(rows)
