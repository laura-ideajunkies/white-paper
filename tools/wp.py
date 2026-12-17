#!/usr/bin/env python3
"""Whitepaper harness helper. Standard library only.

Commands
  new <slug> --title T [--client C]     scaffold projects/<slug>
  status [slug]                         stage, gates, ledger health, next step
  add <slug> ledger|sources --set k=v   append a row, prints the new ID
  set <slug> ledger|sources ID k=v ...  update a row
  ledger-check <slug>                   validate ledger and source log
  draft-check <slug> [--file F]         check a draft against the ledger
  approve <slug> brief|protocol|thesis|publication
  methods <slug> [m ...]                choose research methods; scaffolds protocols/ and data/
  add|set <slug> corpus|datasets --method M ...   rows in a method's corpus table or dataset register
  agreement <slug> <method>             compare the two coders, write coded.csv and disagreements.csv
  spotcheck <slug> <method> [--pct N]   draw (or extend) the human spot-check sample; --report for results
  analysis-run <slug> [method] [--check]  run saved analysis scripts; --check confirms outputs reproduce
  method-check <slug> [method]          is a method's work complete and consistent?
  import-research <slug>                merge research/*.json from research agents into the logs
  verify <slug> [--cited]               re-open source pages and confirm quoted wording and figures
  followups <slug>                      list round one's gaps and contradictions for a second research round
  export <slug> --version v1            copy deliverables using the house naming convention
  endnotes <slug> --version v1          reader copy of the draft with numbered endnotes
"""
import argparse
import csv
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"
TEMPLATES = ROOT / "templates"
BANNED = ROOT / "docs" / "banned-phrases.txt"

GATES = ["brief", "protocol", "thesis", "publication"]
LEGACY_GATES = ["brief", "thesis", "publication"]  # projects created before the protocol gate
ANALYSIS_METHODS = ["coded-synthesis", "open-data", "document-corpus", "case-studies"]
CODED_METHODS = ["coded-synthesis", "document-corpus"]
METHODS = ["literature-review", "expert-commentary"] + ANALYSIS_METHODS

LEDGER_FIELDS = ["id", "claim", "type", "method", "source_id", "location", "sample_or_denominator",
                 "basis", "does_not_show", "permission", "status", "used_in", "notes"]
SOURCE_FIELDS = ["id", "title", "publisher", "url_or_ref", "published", "accessed", "tier",
                 "read", "commissioned_by", "notes", "authors"]
TYPES = {"statistic", "expert-view", "case", "illustrative", "original-analysis"}
BASES = {"measured", "reported", "interpretation"}
PERMS = {"n/a", "needed", "granted"}
STATUSES = {"unverified", "verified", "rejected"}
TIERS = {"1", "2", "3", "4"}
READS = {"full", "partial", "abstract-only", "paywalled", "transcript"}

PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(?!(?:need|used to|supposed)\b)\w+(?:ed|en)\b(?:\s+by\b)?", re.I)
TAG = re.compile(r"\[(E-\d+(?:\s*,\s*E-\d+)*)\]")
FIGURE = re.compile(r"\d+(?:\.\d+)?\s?%|£\s?\d|\$\s?\d|\b(?!(?:19|20)\d\d\b)\d{2,}\b")

STAGE_FILES = {
    "topic": "00-topic.md", "brief": "00-brief.md", "notes": "01-research-notes.md", "thesis": "02-thesis.md",
    "outline": "03-outline.md", "draft": "04-draft.md", "audit": "05-audit.md",
    "methods": "06-methods-note.md", "asset": "07-action-asset.md",
    "pubcheck": "08-publication-check.md",
}
EXPORTS = {"04-draft.md": "Whitepaper", "05-audit.md": "Audit report",
           "06-methods-note.md": "Methods note", "07-action-asset.md": "Action asset",
           "evidence-ledger.csv": "Evidence ledger", "source-log.csv": "Source log"}


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(2)


def proj(slug):
    p = PROJECTS / slug
    if not p.is_dir():
        die(f"no project '{slug}' (looked in {PROJECTS})")
    return p


def state(p):
    return json.loads((p / "state.json").read_text())


def save_state(p, s):
    (p / "state.json").write_text(json.dumps(s, indent=2) + "\n")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def has_placeholders(path):
    return (not path.exists()) or "{{" in path.read_text(encoding="utf-8")


CORPUS_FIELDS = ["id", "item", "where_found", "url_or_ref", "captured", "decision", "reason",
                 "full_text", "quality", "file", "notes"]
DATASET_FIELDS = ["id", "title", "publisher", "url", "licence", "wave", "fieldwork", "sample",
                  "question_wording", "file", "downloaded", "notes"]
DECISIONS = {"candidate", "included", "excluded"}


def gates_for(s):
    return GATES if s.get("pipeline", 1) >= 2 else LEGACY_GATES


def analysis_methods(s):
    return [m for m in s.get("methods", []) if m in ANALYSIS_METHODS]


def mdir(p, method):
    return p / "data" / method


def table(kind, a=None, p=None):
    if kind == "ledger":
        return ("evidence-ledger.csv", LEDGER_FIELDS, "E-")
    if kind == "sources":
        return ("source-log.csv", SOURCE_FIELDS, "S-")
    method = getattr(a, "method", None)
    if kind == "corpus":
        if method not in ("coded-synthesis", "document-corpus", "case-studies"):
            die("corpus needs --method coded-synthesis | document-corpus | case-studies")
        return (f"data/{method}/corpus.csv", CORPUS_FIELDS, "C-")
    if kind == "datasets":
        return ("data/open-data/datasets.csv", DATASET_FIELDS, "D-")
    die(f"unknown table '{kind}'")


# ---------------------------------------------------------------- new
def cmd_new(a):
    p = PROJECTS / a.slug
    if p.exists():
        die(f"{p} already exists")
    (p / "sources").mkdir(parents=True)
    (p / "exports").mkdir()
    subs = {"{{TITLE}}": a.title, "{{SLUG}}": a.slug, "{{CLIENT}}": a.client or "",
            "{{DATE}}": dt.date.today().isoformat()}
    for t in TEMPLATES.iterdir():
        if not t.is_file():
            continue
        if t.suffix == ".csv":
            shutil.copy(t, p / t.name)
            continue
        txt = t.read_text(encoding="utf-8")
        for k, v in subs.items():
            txt = txt.replace(k, v)
        (p / t.name).write_text(txt, encoding="utf-8")
    save_state(p, {"slug": a.slug, "title": a.title, "client": a.client or "",
                   "created": dt.datetime.now().isoformat(timespec="seconds"),
                   "pipeline": 2, "methods": ["literature-review"], "spotcheck_pct": 10,
                   "gates": {g: None for g in GATES}})
    print(f"created {p}\nnext: /wp-topic if Laura wants topic ideas, otherwise record her topic in 00-topic.md and run /wp-brief. "
          f"Source material goes in {p/'sources'}. `wp.py status {a.slug}` shows the next step at any time.")


# ---------------------------------------------------------------- add / set
def cmd_add(a):
    p = proj(a.slug)
    fname, fields, prefix = table(a.kind, a, p)
    if not (p / fname).exists():
        die(f"{fname} does not exist; run: wp.py methods {a.slug} <method ...>")
    rows = read_csv(p / fname)
    nums = [int(r["id"].split("-")[1]) for r in rows if re.fullmatch(prefix + r"\d+", r["id"])]
    new_id = f"{prefix}{(max(nums) if nums else 0) + 1:03d}"
    row = {f: "" for f in fields}
    row["id"] = new_id
    for kv in a.set:
        k, _, v = kv.partition("=")
        if k not in fields or k == "id":
            die(f"unknown or protected field '{k}'. Fields: {', '.join(fields)}")
        row[k] = v
    if a.kind == "ledger":
        row["status"] = row["status"] or "unverified"
        if not row["permission"]:
            row["permission"] = "needed" if row["type"] in ("expert-view", "case") else "n/a"
    elif a.kind == "sources":
        row["accessed"] = row["accessed"] or dt.date.today().isoformat()
    elif a.kind == "corpus":
        row["decision"] = row["decision"] or "candidate"
    elif a.kind == "datasets":
        row["downloaded"] = row["downloaded"] or dt.date.today().isoformat()
    rows.append(row)
    write_csv(p / fname, fields, rows)
    print(new_id)


def cmd_set(a):
    p = proj(a.slug)
    fname, fields, _ = table(a.kind, a, p)
    rows = read_csv(p / fname)
    hit = [r for r in rows if r["id"] == a.id]
    if not hit:
        die(f"{a.id} not found in {fname}")
    for kv in a.set:
        k, _, v = kv.partition("=")
        if k not in fields or k == "id":
            die(f"unknown or protected field '{k}'")
        hit[0][k] = v
    write_csv(p / fname, fields, rows)
    print(f"updated {a.id}")


# ---------------------------------------------------------------- ledger-check
def ledger_problems(p):
    errs, warns = [], []
    sources = {r["id"]: r for r in read_csv(p / "source-log.csv")}
    rows = read_csv(p / "evidence-ledger.csv")
    seen = set()
    for s in sources.values():
        if s["tier"] and s["tier"] not in TIERS:
            errs.append(f"{s['id']}: tier must be 1-4")
        if s["read"] and s["read"] not in READS:
            errs.append(f"{s['id']}: read must be one of {sorted(READS)}")
        if s["tier"] == "4":
            warns.append(f"{s['id']}: tier 4 source, a lead only, not citable as evidence")
    for r in rows:
        i = r["id"]
        if i in seen:
            errs.append(f"{i}: duplicate ID")
        seen.add(i)
        for f in ("claim", "type", "source_id", "basis", "status"):
            if not r[f].strip():
                errs.append(f"{i}: '{f}' is empty")
        if r["type"] and r["type"] not in TYPES:
            errs.append(f"{i}: type must be one of {sorted(TYPES)}")
        if r["basis"] and r["basis"] not in BASES:
            errs.append(f"{i}: basis must be one of {sorted(BASES)}")
        if r["permission"] and r["permission"] not in PERMS:
            errs.append(f"{i}: permission must be one of {sorted(PERMS)}")
        if r["status"] and r["status"] not in STATUSES:
            errs.append(f"{i}: status must be one of {sorted(STATUSES)}")
        if r["source_id"] and r["source_id"] not in sources:
            errs.append(f"{i}: source_id {r['source_id']} is not in source-log.csv")
        if r["type"] in ("expert-view", "case") and not r["permission"]:
            errs.append(f"{i}: expert-view/case needs a permission value")
        m = (r.get("method") or "").strip()
        if m and m not in METHODS:
            errs.append(f"{i}: method must be one of {METHODS}")
        if r["type"] == "original-analysis":
            if m not in ANALYSIS_METHODS:
                errs.append(f"{i}: original-analysis needs method = one of {ANALYSIS_METHODS}")
            loc = r["location"].strip()
            if not loc or not (p / loc.split("#")[0]).exists():
                errs.append(f"{i}: original-analysis 'location' must be the project-relative path of the "
                            f"script, output or case file behind the claim (got '{loc}')")
            for f in ("sample_or_denominator", "does_not_show"):
                if not r[f].strip():
                    errs.append(f"{i}: original-analysis needs '{f}'")
        if r["status"] == "verified":
            if r["type"] == "statistic":
                for f in ("sample_or_denominator", "does_not_show"):
                    if not r[f].strip():
                        errs.append(f"{i}: verified statistic needs '{f}'")
                src = sources.get(r["source_id"])
                if src and not src["published"].strip():
                    errs.append(f"{i}: source {src['id']} has no published date")
            if r["type"] == "illustrative" and r["basis"] != "interpretation":
                warns.append(f"{i}: illustrative items should have basis=interpretation")
    return rows, sources, errs, warns


def cmd_ledger_check(a):
    p = proj(a.slug)
    rows, sources, errs, warns = ledger_problems(p)
    print(f"{len(rows)} ledger rows, {len(sources)} sources")
    for w in warns:
        print("warn :", w)
    for e in errs:
        print("ERROR:", e)
    sys.exit(1 if errs else 0)


# ---------------------------------------------------------------- draft-check
def cmd_draft_check(a):
    p = proj(a.slug)
    path = p / (a.file or STAGE_FILES["draft"])
    if not path.exists():
        die(f"{path} not found")
    rows, _, lerrs, _ = ledger_problems(p)
    ledger = {r["id"]: r for r in rows}
    text = path.read_text(encoding="utf-8")
    errs, warns = [], []
    used = set()
    for m in TAG.finditer(text):
        for i in re.split(r"\s*,\s*", m.group(1)):
            used.add(i)
    for i in sorted(used):
        r = ledger.get(i)
        if not r:
            errs.append(f"{i}: cited in draft but not in ledger")
            continue
        if r["status"] != "verified":
            errs.append(f"{i}: cited but status is '{r['status']}'")
        if r["permission"] == "needed":
            errs.append(f"{i}: third-party material cited without permission (permission=needed)")
    paras = [x.strip() for x in re.split(r"\n\s*\n", text)]
    for n, para in enumerate(paras, 1):
        if para.startswith(("#", "|", "---", "```")):
            continue
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z\[\"])", para):
            if FIGURE.search(sent) and not TAG.search(sent):
                warns.append(f"paragraph {n}: figure with no [E-xxx] tag: \"{sent[:70]}\"")
    if BANNED.exists():
        low = text.lower()
        for ph in [x.strip().lower() for x in BANNED.read_text().splitlines() if x.strip()]:
            c = len(re.findall(r"(?<![\w'])" + re.escape(ph) + r"(?![\w'])", low))
            if c:
                warns.append(f"banned phrase '{ph}' x{c}")
    pas = 0
    for para in paras:
        if para.startswith(("#", "|", "---", "```")):
            continue
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z\[\"])", para):
            if PASSIVE.search(sent):
                pas += 1
                if pas <= 15:
                    warns.append(f"possible passive: \"{sent[:90]}\"")
    if pas > 15:
        warns.append(f"...and {pas - 15} more possible passives")
    unused = [i for i, r in ledger.items() if r["status"] == "verified" and r["type"] == "statistic" and i not in used]
    print(f"{len(used)} evidence IDs cited; {len(unused)} verified statistics unused"
          + (f" ({', '.join(unused[:12])}{' ...' if len(unused) > 12 else ''})" if unused else ""))
    for e in lerrs:
        print("LEDGER ERROR:", e)
    for e in errs:
        print("ERROR:", e)
    for w in warns:
        print("warn :", w)
    sys.exit(1 if (errs or lerrs) else 0)


# ---------------------------------------------------------------- approve / status / export
def cmd_approve(a):
    p = proj(a.slug)
    s = state(p)
    gates = gates_for(s)
    if a.gate not in gates:
        die(f"this project was created before the '{a.gate}' gate existed; its gates are {gates}")
    idx = gates.index(a.gate)
    for g in gates[:idx]:
        if not s["gates"].get(g):
            die(f"gate '{g}' must be approved first")
    if a.gate == "protocol":
        if has_placeholders(p / STAGE_FILES["notes"]):
            die("the literature review comes first: 01-research-notes.md is missing or has {{placeholders}}")
        for m in analysis_methods(s):
            if has_placeholders(p / "protocols" / f"{m}.md"):
                die(f"protocols/{m}.md is missing or has {{{{placeholders}}}}")
    if a.gate == "thesis" and s.get("pipeline", 1) >= 2:
        import wp_methods
        for m in analysis_methods(s):
            errs, _ = wp_methods.method_problems(sys.modules[__name__], p, s, m)
            if errs:
                die(f"method '{m}' is not complete; run: wp.py method-check {a.slug} {m}")
    if a.gate == "brief" and has_placeholders(p / STAGE_FILES["brief"]):
        die("00-brief.md still has {{placeholders}}")
    if a.gate == "thesis" and has_placeholders(p / STAGE_FILES["thesis"]):
        die("02-thesis.md is missing or has {{placeholders}}")
    if a.gate == "thesis":
        sec = (p / STAGE_FILES["thesis"]).read_text(encoding="utf-8").split("## Chosen thesis", 1)
        body = sec[1].split("\n", 1)[1] if len(sec) > 1 and "\n" in sec[1] else ""
        if len(re.findall(r"\w+", body.split("\n## ")[0])) < 5:
            die("write Laura's chosen thesis under '## Chosen thesis' in 02-thesis.md before approving")
    if a.gate == "publication":
        _, _, errs, _ = ledger_problems(p)
        if errs:
            die("ledger has errors; run ledger-check")
    again = bool(s["gates"].get(a.gate))
    s["gates"][a.gate] = dt.datetime.now().isoformat(timespec="seconds")
    s.setdefault("gate_history", []).append({"gate": a.gate, "at": s["gates"][a.gate],
                                             "note": a.note or ("re-approved" if again else "")})
    save_state(p, s)
    print(f"gate '{a.gate}' {'re-approved (logged in gate_history)' if again else 'approved'}")


def next_step(p, s):
    g = s["gates"]
    ledger = read_csv(p / "evidence-ledger.csv")
    topic = p / STAGE_FILES["topic"]
    if topic.exists() and has_placeholders(p / STAGE_FILES["brief"]):
        chosen = topic.read_text(encoding="utf-8").split("## Chosen topic", 1)[-1]
        if "{{" in chosen:
            return "/wp-topic: shortlist three topics (or record Laura's own topic under 'Chosen topic')"
    if has_placeholders(p / STAGE_FILES["brief"]):
        return "/wp-brief: complete the decision brief"
    if not g["brief"]:
        return "Review 00-brief.md, then: wp.py approve <slug> brief"
    if len(ledger) < 5 or has_placeholders(p / STAGE_FILES["notes"]):
        return "/wp-research: literature review (every project), build the evidence ledger"
    if s.get("pipeline", 1) >= 2:
        am = analysis_methods(s)
        for m in am:
            if has_placeholders(p / "protocols" / f"{m}.md"):
                return f"/wp-protocol: write protocols/{m}.md"
        if not g.get("protocol"):
            return "Review protocols/, then: wp.py approve <slug> protocol" if am else \
                   "No analysis method chosen. Confirm, then: wp.py approve <slug> protocol"
        import wp_methods
        for m in am:
            errs, _ = wp_methods.method_problems(sys.modules[__name__], p, s, m)
            if errs:
                return f"/wp-{m}: {errs[0]}"
    if has_placeholders(p / STAGE_FILES["thesis"]):
        return "/wp-thesis: propose three candidate conclusions"
    if not g["thesis"]:
        return "Choose the thesis, then: wp.py approve <slug> thesis"
    if has_placeholders(p / STAGE_FILES["outline"]):
        return "/wp-outline: one claim per section, expert roles"
    if has_placeholders(p / STAGE_FILES["draft"]):
        return "/wp-draft: write the paper"
    if has_placeholders(p / STAGE_FILES["audit"]):
        return "/wp-audit: independent claims audit and 60-second test"
    if has_placeholders(p / STAGE_FILES["asset"]) or has_placeholders(p / STAGE_FILES["methods"]):
        return "/wp-package: action asset and methods note"
    if has_placeholders(p / STAGE_FILES["pubcheck"]):
        return "/wp-publish-check: pre-publication checklist"
    if not g["publication"]:
        return "Review 08-publication-check.md, then: wp.py approve <slug> publication"
    return "Done. wp.py export <slug> --version v1"


def cmd_status(a):
    slugs = [a.slug] if a.slug else sorted(x.name for x in PROJECTS.iterdir() if x.is_dir())
    for slug in slugs:
        p = proj(slug)
        s = state(p)
        rows = read_csv(p / "evidence-ledger.csv")
        src = read_csv(p / "source-log.csv")
        by = {k: sum(1 for r in rows if r["status"] == k) for k in STATUSES}
        pend = sum(1 for r in rows if r["permission"] == "needed")
        print(f"== {s['title']} ({slug})")
        print("gates   :", ", ".join(f"{g}={'yes' if s['gates'].get(g) else 'no'}" for g in gates_for(s)))
        if s.get("pipeline", 1) >= 2:
            print("methods :", ", ".join(s.get("methods", [])))
        print(f"sources : {len(src)}   ledger: {len(rows)} ({by['verified']} verified, {by['unverified']} unverified, {by['rejected']} rejected)")
        print(f"permissions outstanding: {pend}")
        print("next    :", next_step(p, s))


def cmd_export(a):
    p = proj(a.slug)
    s = state(p)
    stamp = dt.date.today().strftime("%b-%y")
    out = p / "exports"
    out.mkdir(exist_ok=True)
    safe = lambda x: re.sub(r'[\\/:*?"<>|]', "", x)
    n = 0
    for fn, doc in EXPORTS.items():
        src = p / fn
        if src.exists() and not has_placeholders(src) if src.suffix == ".md" else src.exists():
            dest = out / f"{safe(s['title'])} - {doc} - {a.version} - {stamp}{src.suffix}"
            shutil.copy(src, dest)
            print("wrote", dest.name)
            n += 1
    if not n:
        print("nothing to export yet")


# ---------------------------------------------------------------- endnotes
def nice_date(d):
    """2026-04-30 -> 30 April 2026; anything else is returned unchanged."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", d or "")
    if not m:
        return d or ""
    return f"{int(m.group(3))} {dt.date(2000, int(m.group(2)), 1).strftime('%B')} {m.group(1)}"


def cmd_endnotes(a):
    """Write a reader-facing copy of the draft with numbered endnotes in place of [E-xxx] tags."""
    p = proj(a.slug)
    path = p / (a.file or STAGE_FILES["draft"])
    text = path.read_text(encoding="utf-8")
    ledger = {r["id"]: r for r in read_csv(p / "evidence-ledger.csv")}
    sources = {r["id"]: r for r in read_csv(p / "source-log.csv")}
    notes, order = {}, []

    def cite(eid):
        r = ledger.get(eid)
        if not r:
            return None
        s = sources.get(r["source_id"], {})
        ref = s.get("url_or_ref", "")
        sp = re.search(r"SPEAKER: ([^.]+)\.", r["notes"])
        if r["type"] == "original-analysis":
            n = r["sample_or_denominator"].strip()
            c = (f"This paper's own analysis ({(r.get('method') or '').replace('-', ' ')}): "
                 f"{s.get('title', r['source_id']).rstrip('.')}.")
            if ref.startswith("http"):
                c += " Data: " + ref
        elif ref.startswith("http"):
            au = [x.strip() for x in (s.get("authors") or "").split(";") if x.strip()]
            who = (", ".join(au[:3]) + (" et al" if len(au) > 3 else "")) if au else ""
            bits = [x.strip().rstrip(".") for x in (who, s.get("title", ""), s.get("publisher", ""),
                                                    nice_date(s.get("published", ""))) if x and x.strip()]
            c = ". ".join(bits) + ". " + ref
            if s.get("read") == "abstract-only":
                c += " (abstract only read)"
        else:
            c = s.get("title", r["source_id"]) + "."
            if sp and sp.group(1).split(",")[0] not in c:
                c = sp.group(1).split(",")[0] + ", during the " + c[0].lower() + c[1:]
        return c

    def repl(m):
        nums = []
        for eid in re.split(r"\s*,\s*", m.group(1)):
            c = cite(eid)
            if c is None:
                continue
            key = ledger[eid]["source_id"]  # one endnote for each source
            if key not in notes:
                order.append(c)
                notes[key] = len(order)
            if notes[key] not in nums:
                nums.append(notes[key])
        return "".join(f"[^{n}]" for n in nums)

    body = re.sub(r" ?\[(E-\d+(?:\s*,\s*E-\d+)*)\]", repl, text)
    api = [c for c in order if re.search(r"https?://[^ ]*(eutils|/api/|api\.|export\.arxiv)", c)]
    if api:
        print(f"warn : {len(api)} endnote(s) link to an API address, which readers cannot use. "
              f"Set the source's url_or_ref to the article page or DOI link.")
    body = re.sub(r"((?:\[\^\d+\])+)([.,;:])", r"\2\1", body)  # note marks follow punctuation
    body = body.rstrip() + "\n\n## Endnotes\n\n" + "\n".join(f"[^{i}]: {c}" for i, c in enumerate(order, 1)) + "\n"
    out = p / "exports"
    out.mkdir(exist_ok=True)
    stamp = dt.date.today().strftime("%b-%y").lower()
    title = re.sub(r'[\\/:*?"<>|]', "", state(p)["title"]).upper()
    dest = out / f"{title} - Whitepaper - {a.version} - {stamp}.md"
    dest.write_text(body, encoding="utf-8")
    print(f"wrote {dest} ({len(order)} endnotes)")



def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("new"); x.add_argument("slug"); x.add_argument("--title", required=True); x.add_argument("--client"); x.set_defaults(f=cmd_new)
    x = sp.add_parser("status"); x.add_argument("slug", nargs="?"); x.set_defaults(f=cmd_status)
    kinds = ["ledger", "sources", "corpus", "datasets"]
    x = sp.add_parser("add"); x.add_argument("slug"); x.add_argument("kind", choices=kinds); x.add_argument("--method"); x.add_argument("--set", action="append", default=[], metavar="k=v"); x.set_defaults(f=cmd_add)
    x = sp.add_parser("set"); x.add_argument("slug"); x.add_argument("kind", choices=kinds); x.add_argument("id"); x.add_argument("set", nargs="+", metavar="k=v"); x.add_argument("--method"); x.set_defaults(f=cmd_set)
    x = sp.add_parser("ledger-check"); x.add_argument("slug"); x.set_defaults(f=cmd_ledger_check)
    x = sp.add_parser("draft-check"); x.add_argument("slug"); x.add_argument("--file"); x.set_defaults(f=cmd_draft_check)
    x = sp.add_parser("approve"); x.add_argument("slug"); x.add_argument("gate", choices=GATES); x.add_argument("--note", help="why, for a re-approval after an amendment"); x.set_defaults(f=cmd_approve)
    x = sp.add_parser("export"); x.add_argument("slug"); x.add_argument("--version", default="v1"); x.set_defaults(f=cmd_export)
    x = sp.add_parser("endnotes"); x.add_argument("slug"); x.add_argument("--version", default="v1"); x.add_argument("--file"); x.set_defaults(f=cmd_endnotes)
    import wp_methods
    wp_methods.register(sp, sys.modules[__name__])
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
