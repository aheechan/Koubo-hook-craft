#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Preflight credentials for TTS / i2v / lip-sync / i2i."""
import os, json, sys
from pathlib import Path

token = bool(os.environ.get("COMFY_API_TOKEN"))
gateway = bool(os.environ.get("API_GATEWAY"))
comfy = bool(os.environ.get("COMFY_URL"))
rh_file = Path.home() / ".dsh" / "secrets" / "runninghub.env"
rh = bool(os.environ.get("RUNNINGHUB_API_KEY")) or rh_file.exists()
checks = {
    "tts_i2v_lipsync": {"ok": token and gateway, "token_set": token, "gateway_set": gateway},
    "comfyui": {"ok": comfy, "url_set": comfy},
    "runninghub_i2i": {"ok": rh, "key_set": bool(os.environ.get("RUNNINGHUB_API_KEY")), "env_file": str(rh_file), "env_file_exists": rh_file.exists()},
}
missing = [k for k, v in checks.items() if not v["ok"]]
print(json.dumps({"missing": missing, "detail": checks}, ensure_ascii=False, indent=2))
raise SystemExit(1 if missing else 0)
