#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scan a folder of oral-script transcripts and produce coding aids.

This script does NOT judge hook quality. It only extracts mechanical signals
(sentence stats, question/number/contrast density, opening candidates) so the
agent can spend its attention on the causal coding in hook-ledger.csv.

Usage:
    python scan_corpus.py <corpus_dir> [-o <out_dir>]

Outputs:
    corpus_scan.csv
    hook_candidates.md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from statistics import mean

SUPPORTED = {".md", ".markdown", ".txt"}
CJK = re.compile(r"[\u4e00-\u9fff]")
SENTENCE_SPLIT = re.compile(r"(?<=[。！？!?；;])\s*|(?<=[.!?])\s+|\n+")
PARAGRAPH_SPLIT = re.compile(r"\n\s*\n+")
QUESTION = re.compile(r"[?？]")
NUMBER = re.compile(r"\d+(?:\.\d+)?%?")
SECOND_PERSON = re.compile(r"你|您|你们")
CONTRAST = re.compile(r"但|但是|然而|其实|反而|却|不过")
CAUSAL = re.compile(r"因为|所以|因此|导致|结果|于是")
FILLER = re.compile(r"嗯|呃|那个|就是说|然后呢|你知道吗")


@dataclass
class ScriptStats:
    script_id: str
    title: str
    file: str
    platform: str
    duration_s: str
    total_chars: int
    cjk_chars: int
    sentences: int
    paragraphs: int
    avg_sentence_chars: float
    questions: int
    numbers: int
    second_person: int
    contrast: int
    causal: int
    filler: int
    est_duration_s: int
    first_sentences: str
    last_sentences: str


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    if not text.startswith("---"):
        return meta, text
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return meta, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return meta, text
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"').strip("'")
    body = "\n".join(lines[end + 1 :])
    return meta, body.lstrip("\n")


def normalize(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in SENTENCE_SPLIT.split(text) if p and p.strip()]
    return [p for p in parts if p not in {"。", "！", "？", "!", "?", "；", ";"}]


def estimate_duration(text: str) -> int:
    cjk = len(CJK.findall(text))
    words = len(re.findall(r"[A-Za-z']+", text))
    seconds = cjk / 4.5 + words / 2.8
    return max(1, int(round(seconds)))


def one_line(text: str, limit: int = 120) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def analyze(path: Path, index: int) -> tuple[ScriptStats, list[dict[str, str]]]:
    raw = read_text(path)
    meta, body = parse_frontmatter(raw)
    body = normalize(body)
    sentences = split_sentences(body)
    paragraphs = [p for p in PARAGRAPH_SPLIT.split(body) if p.strip()]
    total_chars = len(re.sub(r"\s", "", body))
    cjk_chars = len(CJK.findall(body))
    title = meta.get("title") or path.stem
    script_id = meta.get("id") or f"S{index:02d}"
    first = " / ".join(sentences[:3])
    last = " / ".join(sentences[-3:]) if len(sentences) > 3 else first
    stats = ScriptStats(
        script_id=script_id,
        title=title,
        file=path.name,
        platform=meta.get("platform", ""),
        duration_s=meta.get("duration_s", ""),
        total_chars=total_chars,
        cjk_chars=cjk_chars,
        sentences=len(sentences),
        paragraphs=len(paragraphs),
        avg_sentence_chars=round(mean([len(s) for s in sentences]), 1) if sentences else 0.0,
        questions=len(QUESTION.findall(body)),
        numbers=len(NUMBER.findall(body)),
        second_person=len(SECOND_PERSON.findall(body)),
        contrast=len(CONTRAST.findall(body)),
        causal=len(CAUSAL.findall(body)),
        filler=len(FILLER.findall(body)),
        est_duration_s=estimate_duration(body),
        first_sentences=one_line(first),
        last_sentences=one_line(last),
    )

    candidates: list[dict[str, str]] = []
    seen: set[str] = set()

    def add(sentence: str, reason: str) -> None:
        key = sentence.strip()
        if not key or key in seen or len(candidates) >= 10:
            return
        seen.add(key)
        candidates.append(
            {
                "script_id": script_id,
                "title": title,
                "sentence": one_line(sentence, 200),
                "reason": reason,
            }
        )

    for i, sentence in enumerate(sentences[:3], 1):
        add(sentence, f"开头第 {i} 句")

    for idx, sentence in enumerate(sentences, 1):
        reasons = []
        if QUESTION.search(sentence):
            reasons.append("含问句")
        if NUMBER.search(sentence):
            reasons.append("含数字")
        if CONTRAST.search(sentence):
            reasons.append("含转折")
        if SECOND_PERSON.search(sentence):
            reasons.append("含第二人称")
        if reasons:
            add(sentence, f"第 {idx} 句·" + "、".join(reasons))

    return stats, candidates


def write_csv(path: Path, rows: list[ScriptStats]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(rows[0]).keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))


def write_candidates(path: Path, candidates: list[dict[str, str]]) -> None:
    lines = [
        "# 钩子候选句（机械扫描）",
        "",
        "> 这些句子只是候选，不是结论。请回到原文判断它是否真的制造了问题、承诺和兑现。",
        "",
    ]
    current = None
    for item in candidates:
        if item["title"] != current:
            if current is not None:
                lines.append("")
            current = item["title"]
            lines.extend([f"## {item['script_id']} · {item['title']}", ""])
        lines.append(f"- **[{item['reason']}]** {item['sentence']}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def print_summary(rows: list[ScriptStats]) -> None:
    print(f"扫描完成：{len(rows)} 篇")
    print(f"总中文字符：{sum(r.cjk_chars for r in rows):,}")
    print(f"估算总时长：{sum(r.est_duration_s for r in rows) / 60:.1f} 分钟")
    print("")
    print(f"{'ID':<6}{'句数':>5}{'中文字':>8}{'均句长':>8}{'问句':>6}{'数字':>6}{'估时':>7}  标题")
    for r in rows:
        print(
            f"{r.script_id:<6}{r.sentences:>5}{r.cjk_chars:>8}"
            f"{r.avg_sentence_chars:>8}{r.questions:>6}{r.numbers:>6}"
            f"{r.est_duration_s:>7}  {one_line(r.title, 40)}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan oral-script transcripts for coding aids.")
    parser.add_argument("corpus_dir", type=Path, help="Folder containing .md/.txt transcripts")
    parser.add_argument("-o", "--out", type=Path, default=None, help="Output folder")
    parser.add_argument("--min-chars", type=int, default=50, help="Skip files shorter than this")
    args = parser.parse_args()

    corpus = args.corpus_dir
    if not corpus.is_dir():
        print(f"错误：找不到目录 {corpus}", file=sys.stderr)
        return 2

    files = sorted(p for p in corpus.rglob("*") if p.suffix.lower() in SUPPORTED and p.is_file())
    if not files:
        print(f"错误：{corpus} 下没有 .md/.txt 文件", file=sys.stderr)
        return 2

    rows: list[ScriptStats] = []
    all_candidates: list[dict[str, str]] = []
    skipped: list[str] = []
    for i, path in enumerate(files, 1):
        _, body = parse_frontmatter(read_text(path))
        if len(re.sub(r"\s", "", body)) < args.min_chars:
            skipped.append(path.name)
            continue
        stats, candidates = analyze(path, i)
        rows.append(stats)
        all_candidates.extend(candidates)

    if not rows:
        print("错误：所有文件都太短，没有可分析的稿件", file=sys.stderr)
        return 2

    out = args.out or (corpus / "_scan")
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "corpus_scan.csv", rows)
    write_candidates(out / "hook_candidates.md", all_candidates)
    print_summary(rows)
    if skipped:
        print("")
        print("已跳过（低于 min-chars）：" + "、".join(skipped))
    print("")
    print(f"输出：{out / 'corpus_scan.csv'}")
    print(f"输出：{out / 'hook_candidates.md'}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
