#!/usr/bin/env python3
"""End-to-end check of tools/wp.py: one throwaway project that uses all four analysis methods.

Run: python3 tests/smoke.py   (exits non-zero on the first failure; removes its project afterwards)
"""
import csv, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "zz-smoke-test"
P = ROOT / "projects" / SLUG


def wp(*args, ok=True):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "wp.py"), *args], capture_output=True, text=True)
    if ok is True and r.returncode != 0:
        sys.exit(f"FAIL (expected success): wp.py {' '.join(args)}\n{r.stdout}\n{r.stderr}")
    if ok is False and r.returncode == 0:
        sys.exit(f"FAIL (expected refusal): wp.py {' '.join(args)}\n{r.stdout}")
    return r.stdout + r.stderr


def fill(path):
    t = path.read_text()
    path.write_text(re.sub(r"\{\{.*?\}\}", "filled", t, flags=re.S))


def rows(path):
    return list(csv.DictReader(open(path)))


def write(path, fields, data):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(data)


shutil.rmtree(P, ignore_errors=True)
try:
    assert "/wp-topic" in wp("new", SLUG, "--title", "Smoke Test")
    assert "/wp-topic" in wp("status", SLUG)                   # no topic yet
    t = P / "00-topic.md"; t.write_text(t.read_text().split("## Chosen topic")[0] + "## Chosen topic\n\nSupplied by Laura.\n")
    assert "/wp-brief" in wp("status", SLUG)
    seeds = subprocess.run([sys.executable, str(ROOT / "tools" / "wp_topic.py"), "seed", "--count", "2", "--no-log"],
                           capture_output=True, text=True, check=True).stdout.strip().splitlines()
    assert len(seeds) == 2 and all({"angle", "lens", "tension", "evidence"} <= set(json.loads(x)) for x in seeds)
    wp("methods", SLUG, "coded-synthesis", "open-data", "document-corpus", "case-studies")
    wp("approve", SLUG, "brief", ok=False)                    # placeholders in the brief
    fill(P / "00-brief.md"); wp("approve", SLUG, "brief")
    wp("approve", SLUG, "protocol", ok=False)                 # literature review not done
    fill(P / "01-research-notes.md")
    wp("approve", SLUG, "protocol", ok=False)                 # protocols not written
    for m in ("coded-synthesis", "open-data", "document-corpus", "case-studies"):
        assert "protocol gate is not approved" in wp("method-check", SLUG, m, ok=False)
        fill(P / "protocols" / f"{m}.md")
    wp("approve", SLUG, "thesis", ok=False)                   # gate order
    wp("approve", SLUG, "protocol")
    assert "re-approved" in wp("approve", SLUG, "protocol", "--note", "amended search")   # amendments are logged
    assert len(json.loads((P / "state.json").read_text())["gate_history"]) == 3
    wp("methods", SLUG, "case-studies", ok=False)             # methods fixed after the gate
    sid = wp("add", SLUG, "sources", "--set", "title=Fixture", "--set", "url_or_ref=fixture", "--set", "tier=1",
             "--set", "read=full", "--set", "published=2026-01-01").strip()

    # ---- coded methods
    for m in ("coded-synthesis", "document-corpus"):
        d = P / "data" / m
        ids = []
        for i in range(12):
            extra = ["--set", "full_text=yes"] if m == "coded-synthesis" else []
            if m == "document-corpus":
                (d / "documents" / f"doc{i}.txt").write_text("copy")
                extra = ["--set", "captured=2026-12-01", "--set", f"file=data/{m}/documents/doc{i}.txt"]
            ids.append(wp("add", SLUG, "corpus", "--method", m, "--set", f"item=Item {i}", "--set", "decision=included",
                          *extra).strip())
        ex = wp("add", SLUG, "corpus", "--method", m, "--set", "item=Left out", "--set", "decision=excluded").strip()
        assert "excluded without a reason" in wp("method-check", SLUG, m, ok=False)
        wp("set", SLUG, "corpus", ex, "reason=out of scope", "--method", m)
        if m == "coded-synthesis":                             # abstract-only papers cannot be coded
            wp("set", SLUG, "corpus", ids[0], "full_text=no", "--method", m)
            assert "full text only" in wp("method-check", SLUG, m, ok=False)
            wp("set", SLUG, "corpus", ids[0], "full_text=yes", "--method", m)
        fill(d / "codebook.md")
        A = [{"item_id": i, "variable": "design", "value": "survey" if n % 2 else "interview", "evidence": "p.1"}
             for n, i in enumerate(ids)]
        B = [dict(r) for r in A]; B[0]["value"] = "case study"
        write(d / "coding-A.csv", ["item_id", "variable", "value", "evidence"], A)
        write(d / "coding-B.csv", ["item_id", "variable", "value", "evidence"], B)
        out = wp("agreement", SLUG, m, "--not-independent"); assert "NOT independent" in out, out
        out = wp("agreement", SLUG, m); assert "1 disagreements" in out and "kappa" in out, out
        wp("spotcheck", SLUG, m, ok=False)                    # disagreement unresolved
        coded = rows(d / "coded.csv")
        for r in coded:
            if r["agreed"] == "no":
                r.update(value="interview", evidence="p.1", agreed="resolved", resolution_note="codebook rule 1")
        write(d / "coded.csv", list(coded[0].keys()), coded)
        out = wp("spotcheck", SLUG, m); assert "5 of 12 items" in out, out    # 10% of 12 is 2; the floor is 5
        assert "waiting for Laura" in wp("method-check", SLUG, m, ok=False)
        assert "8 of 12 items" in wp("spotcheck", SLUG, m, "--pct", "60")   # Laura raises the sample
        sc = rows(d / "spotcheck.csv")
        for r in sc: r["verdict"] = "agree"
        sc[0]["verdict"] = "disagree"; sc[0]["note"] = "should be survey"
        write(d / "spotcheck.csv", list(sc[0].keys()), sc)
        assert "not yet acted on" in wp("method-check", SLUG, m, ok=False)
        coded = rows(d / "coded.csv")
        for r in coded:
            if (r["item_id"], r["variable"]) == (sc[0]["item_id"], sc[0]["variable"]): r["value"] = "survey"
        write(d / "coded.csv", list(coded[0].keys()), coded)
        assert "Laura disagreed with 1" in wp("spotcheck", SLUG, m, "--report")
        (d / "analysis" / "counts.py").write_text(
            "import csv, collections\n"
            f"rows = list(csv.DictReader(open('data/{m}/coded.csv')))\n"
            "c = collections.Counter(r['value'] for r in rows)\n"
            f"open('data/{m}/outputs/counts.csv', 'w').write(''.join(f'{{k}},{{v}}\\n' for k, v in sorted(c.items())))\n")
        assert "analysis not run" in wp("method-check", SLUG, m, ok=False)
        wp("analysis-run", SLUG, m); wp("analysis-run", SLUG, m, "--check")
        wp("add", SLUG, "ledger", "--set", "claim=Seven of 12 items used a survey", "--set", "type=original-analysis",
           "--set", f"method={m}", "--set", f"source_id={sid}", "--set", f"location=data/{m}/outputs/counts.csv",
           "--set", "sample_or_denominator=12 items", "--set", "basis=measured", "--set", "does_not_show=quality")
        assert "complete" in wp("method-check", SLUG, m)

    # ---- open data
    d = P / "data" / "open-data"
    (d / "raw" / "t.csv").write_text("size,pct\nsmall,44\nmedium,73\n")
    did = wp("add", SLUG, "datasets", "--set", "title=Survey", "--set", "publisher=Gov", "--set", "url=https://example.org",
             "--set", "licence=OGL", "--set", "sample=2000").strip()
    assert "needs 'file'" in wp("method-check", SLUG, "open-data", ok=False)
    wp("set", SLUG, "datasets", did, "file=data/open-data/raw/t.csv", "question_wording=Do you have a plan?")
    (d / "analysis" / "gap.py").write_text(
        "import csv\nr = {x['size']: int(x['pct']) for x in csv.DictReader(open('data/open-data/raw/t.csv'))}\n"
        "open('data/open-data/outputs/gap.txt', 'w').write(str(r['medium'] - r['small']))\n")
    wp("analysis-run", SLUG, "open-data")
    wp("add", SLUG, "ledger", "--set", "claim=Gap of 29 points", "--set", "type=original-analysis", "--set", "method=open-data",
       "--set", f"source_id={sid}", "--set", "location=data/open-data/analysis/gap.py", "--set", "sample_or_denominator=2000",
       "--set", "basis=measured", "--set", "does_not_show=cause")
    assert "complete" in wp("method-check", SLUG, "open-data")
    (d / "raw" / "t.csv").write_text("size,pct\nsmall,40\nmedium,73\n")     # data changed: re-run must notice
    assert "did not reproduce" in wp("analysis-run", SLUG, "open-data", "--check", ok=False)
    (d / "raw" / "t.csv").write_text("size,pct\nsmall,44\nmedium,73\n"); wp("analysis-run", SLUG, "open-data", "--check")

    # ---- case studies
    d = P / "data" / "case-studies"
    cid = wp("add", SLUG, "corpus", "--method", "case-studies", "--set", "item=Case A", "--set", "decision=included").strip()
    assert "selected without a recorded reason" in wp("method-check", SLUG, "case-studies", ok=False)
    wp("set", SLUG, "corpus", cid, "reason=best public record", "--method", "case-studies")
    shutil.copy(d / "case-template.md", d / "cases" / f"{cid}.md")
    assert "has {{placeholders}}" in wp("method-check", SLUG, "case-studies", ok=False)
    fill(d / "cases" / f"{cid}.md")
    wp("add", SLUG, "ledger", "--set", "claim=The firm moved orders to the phone", "--set", "type=case", "--set", "method=case-studies",
       "--set", f"source_id={sid}", "--set", "basis=reported", "--set", "permission=n/a")
    assert "complete" in wp("method-check", SLUG, "case-studies")

    # ---- ledger rules, thesis gate, import, endnotes
    wp("add", SLUG, "ledger", "--set", "claim=x", "--set", "type=original-analysis", "--set", f"source_id={sid}", "--set", "basis=measured")
    assert "original-analysis needs method" in wp("ledger-check", SLUG, ok=False)
    led = rows(P / "evidence-ledger.csv")[:-1]; write(P / "evidence-ledger.csv", list(led[0].keys()), led)
    wp("ledger-check", SLUG)
    (P / "research").mkdir(exist_ok=True)
    (P / "research" / "scout.json").write_text(json.dumps({
        "contradictions": ["source a and an expert disagree"], "gaps": ["no UK data"],
        "sources": [{"key": "a", "title": "Opened", "authors": ["Smith, J.", "Jones, K."], "url": "https://example.org/a", "read": "full", "tier": "1"},
                    {"key": "b", "title": "Not opened", "url": "https://example.org/b", "read": "not-opened"}],
        "claims": [{"claim": "44% have a plan", "type": "statistic", "source_key": "a", "basis": "reported"},
                   {"claim": "should be dropped", "type": "statistic", "source_key": "b"}]}))
    assert "imported 1 sources and 1 claims" in wp("import-research", SLUG)
    assert "imported 0 sources and 0 claims" in wp("import-research", SLUG)      # no double import
    assert "starts round 2" in wp("followups", SLUG)
    (P / "research" / "long.txt").write_text("Intro text. " * 300 + "Name a deputy for out of hours decisions. " + "Filler. " * 300)
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "wp_passages.py"), "deputy out of hours", str(P / "research" / "long.txt"), "--top", "1"],
                       capture_output=True, text=True, check=True)
    assert "deputy" in r.stdout, r.stdout
    fill(P / "02-thesis.md")
    assert "chosen thesis" in wp("approve", SLUG, "thesis", ok=False)        # one-word thesis is refused
    t = P / "02-thesis.md"; t.write_text(t.read_text().split("## Chosen thesis")[0]
                                         + "## Chosen thesis\n\nMost small firms report a plan that nobody has tested.\n")
    wp("approve", SLUG, "thesis")
    for r in rows(P / "evidence-ledger.csv"):
        if r["type"] != "statistic":                           # the imported claim stays unverified
            wp("set", SLUG, "ledger", r["id"], "status=verified")
    ids = [r["id"] for r in rows(P / "evidence-ledger.csv")]
    (P / "04-draft.md").write_text(f"# T\n\nSeven of 12 items used a survey [{ids[0]}]. The gap is wide [{ids[2]}].\n")
    wp("draft-check", SLUG)
    assert "endnotes" in wp("endnotes", SLUG, "--version", "v1")
    assert "own analysis (coded synthesis)" in next((P / "exports").glob("*.md")).read_text()
    assert "next" in wp("status", SLUG)
    print("smoke test passed: all four methods, gates, coder agreement, spot-check, re-run check, import, endnotes")
finally:
    shutil.rmtree(P, ignore_errors=True)
