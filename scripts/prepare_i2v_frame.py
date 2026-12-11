# -*- coding: utf-8 -*-
"""Prepare a first frame for I2V: exact 16:9, cover-crop, never stretch.

Usage:
  python prepare_i2v_frame.py INPUT OUTPUT [--width 1920] [--height 1080]
Writes OUTPUT (JPEG/PNG by suffix) and OUTPUT.json with source/crop metadata.
"""
import argparse, json
from pathlib import Path
from PIL import Image

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    a = ap.parse_args()
    src, dst = Path(a.input), Path(a.output)
    im = Image.open(src).convert("RGB")
    w, h = im.size
    target = a.width / a.height
    source_ratio = w / h
    scale = max(a.width / w, a.height / h)
    nw, nh = round(w * scale), round(h * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - a.width) // 2
    top = (nh - a.height) // 2
    im = im.crop((left, top, left + a.width, top + a.height))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, quality=95)
    meta = {
        "source": str(src), "output": str(dst),
        "source_size": [w, h], "source_ratio": round(source_ratio, 6),
        "target_size": [a.width, a.height], "target_ratio": round(target, 6),
        "mode": "cover-crop", "stretched": False,
        "crop_box_on_resized": [left, top, left + a.width, top + a.height],
    }
    Path(str(dst) + ".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False))

if __name__ == "__main__":
    main()
