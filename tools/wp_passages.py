#!/usr/bin/env python3
"""Find the passages in long documents that answer a question, before reading them. Standard library only.

  python3 tools/wp_passages.py "<question or keywords>" FILE [FILE ...] [--top 8] [--words 180]

Splits each file into overlapping passages, ranks them with BM25 keyword scoring and prints the best ones
with where they sit (page for PDFs, passage number otherwise), so you can open the right part of a long
transcript, report or paper. It ranks words, not meaning: a passage that uses different words for the same
idea can be missed, so read around what it finds, and never treat "no match" as "not in the document".

Reads .txt, .md, .json (all string values), .pdf (needs pdftotext) and .html.
The approach mirrors the keyword filter in gpt-researcher (https://github.com/assafelovic/gpt-researcher,
Apache 2.0). No code is copied from that project.
"""
import argparse
import html
import json
import math
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

STOP = set("""a an and are as at be but by for from has have how i if in into is it its of on or that the
their them there these they this to was we were what when where which who why will with you your not no do does
did so than then also can could would should may might our us he she his her one more most other some such""".split())


def tokens(t):
    return [w for w in re.findall(r"[a-z0-9]+(?:'[a-z]+)?", t.lower()) if w not in STOP and len(w) > 1]


def read(path):
    p = Path(path)
    suf = p.suffix.lower()
    if suf == ".pdf":
        if not shutil.which("pdftotext"):
            sys.exit("pdftotext is needed for PDFs")
        out = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
        return [(f"page {i}", pg) for i, pg in enumerate(out.split("\f"), 1) if pg.strip()]
    raw = p.read_text(encoding="utf-8", errors="ignore")
    if suf == ".json":
        try:
            vals = []

            def walk(x):
                if isinstance(x, str):
                    vals.append(x)
                elif isinstance(x, dict):
                    for v in x.values():
                        walk(v)
                elif isinstance(x, list):
                    for v in x:
                        walk(v)
            walk(json.loads(raw))
            raw = "\n".join(vals)
        except ValueError:
            pass
    if suf in (".html", ".htm") or re.search(r"</\w+>|<br\s*/?>", raw):
        raw = re.sub(r"<br\s*/?>", "\n", raw)
        raw = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S)))
    return [("", raw)]


def passages(path, size):
    out = []
    for where, text in read(path):
        words = text.split()
        step = max(1, size * 2 // 3)
        for i in range(0, max(1, len(words)), step):
            chunk = words[i:i + size]
            if not chunk:
                break
            out.append({"file": str(path), "where": where or f"passage {len(out) + 1}",
                        "text": " ".join(chunk)})
            if i + size >= len(words):
                break
    return out


def bm25(query, docs, k1=1.5, b=0.75):
    q = tokens(query)
    toks = [tokens(d["text"]) for d in docs]
    n = len(docs)
    avg = sum(len(t) for t in toks) / n if n else 0
    df = Counter(w for t in toks for w in set(t))
    scores = []
    for t in toks:
        tf = Counter(t)
        s = 0.0
        for w in q:
            if w not in tf:
                continue
            idf = math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
            s += idf * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * len(t) / (avg or 1)))
        scores.append(s)
    return scores


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--words", type=int, default=180)
    ap.add_argument("--per-file", type=int, help="at most this many passages from any one file")
    a = ap.parse_args()
    docs = [d for f in a.files for d in passages(f, a.words)]
    if not docs:
        sys.exit("no text found")
    scores = bm25(a.query, docs)
    best = max(scores) or 0
    ranked, per = [], {}
    for s, d in sorted(zip(scores, docs), key=lambda x: -x[0]):
        if s <= 0 or s < best * 0.3 or len(ranked) >= a.top:
            break
        if a.per_file and per.get(d["file"], 0) >= a.per_file:
            continue
        per[d["file"]] = per.get(d["file"], 0) + 1
        ranked.append((s, d))
    if not ranked:
        print("no passage shares words with the query. Try other words; this does not mean the document is silent.")
        return
    for s, d in ranked:
        print(f"== {Path(d['file']).name} | {d['where']} | score {s:.1f}\n{d['text']}\n")


if __name__ == "__main__":
    main()
