"""Research-method commands for wp.py. Standard library only.

Each analysis method keeps its working files in projects/<slug>/data/<method>/:

  corpus.csv          every item found, with decision and reason (coded-synthesis, document-corpus, case-studies)
  datasets.csv        dataset register (open-data)
  codebook.md         codes, definitions, decision rules (coded methods)
  coding-A.csv        first coder's work      item_id,variable,value,evidence
  coding-B.csv        second coder's work     (same columns; coder B never sees coding-A.csv)
  coded.csv           agreed values, plus disagreements for the lead to resolve by the protocol's rule
  disagreements.csv   where the coders differed
  spotcheck.csv       the human spot-check sample and Laura's verdicts
  cases/<id>.md       one write-up for each selected case (case-studies)
  analysis/*.py       saved scripts that produce every table and figure
  outputs/            what the scripts wrote, plus manifest.json for the re-run check
"""
import csv
import datetime as dt
import hashlib
import html
import json
import math
import random
import re
import shutil
import subprocess
import sys

CODING_FIELDS = ["item_id", "variable", "value", "evidence"]
CODED_FIELDS = ["item_id", "variable", "value", "evidence", "agreed", "resolution_note"]
SPOT_FIELDS = ["item_id", "variable", "value", "evidence", "verdict", "note", "judged_by"]
VERDICTS = {"agree", "disagree"}
SPOT_FLOOR = 5  # never sample fewer items than this (or the whole set, if smaller)


def norm(v):
    return re.sub(r"\s+", " ", (v or "").strip().lower())


def read_opt(core, path):
    return core.read_csv(path) if path.exists() else []


# ---------------------------------------------------------------- methods
def cmd_methods(core, a):
    p = core.proj(a.slug)
    s = core.state(p)
    if s.get("pipeline", 1) < 2:
        core.die("this project predates research methods; start a new project to use them")
    if not a.methods:
        print("methods :", ", ".join(s.get("methods", [])))
        print("choices :", ", ".join(core.METHODS))
        return
    bad = [m for m in a.methods if m not in core.METHODS]
    if bad:
        core.die(f"unknown method(s) {bad}. Choices: {core.METHODS}")
    if s["gates"].get("protocol"):
        core.die("the protocol gate is approved; methods are fixed for this project")
    chosen = ["literature-review"] + [m for m in core.METHODS if m in a.methods and m != "literature-review"]
    s["methods"] = chosen
    core.save_state(p, s)
    subs = {"{{TITLE}}": s["title"], "{{SLUG}}": s["slug"], "{{DATE}}": dt.date.today().isoformat()}

    def copy(src, dest):
        if dest.exists():
            return
        txt = src.read_text(encoding="utf-8")
        for k, v in subs.items():
            txt = txt.replace(k, v)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(txt, encoding="utf-8")

    for m in core.analysis_methods(s):
        d = core.mdir(p, m)
        (d / "analysis").mkdir(parents=True, exist_ok=True)
        (d / "outputs").mkdir(exist_ok=True)
        copy(core.TEMPLATES / "protocols" / f"{m}.md", p / "protocols" / f"{m}.md")
        if m == "open-data":
            if not (d / "datasets.csv").exists():
                core.write_csv(d / "datasets.csv", core.DATASET_FIELDS, [])
            (d / "raw").mkdir(exist_ok=True)
        else:
            if not (d / "corpus.csv").exists():
                core.write_csv(d / "corpus.csv", core.CORPUS_FIELDS, [])
        if m in core.CODED_METHODS:
            copy(core.TEMPLATES / "method" / "codebook.md", d / "codebook.md")
        if m == "document-corpus":
            (d / "documents").mkdir(exist_ok=True)
        if m == "case-studies":
            (d / "cases").mkdir(exist_ok=True)
            copy(core.TEMPLATES / "method" / "case.md", d / "case-template.md")
    print("methods :", ", ".join(chosen))
    for m in core.analysis_methods(s):
        print(f"  {m}: protocols/{m}.md, data/{m}/")


# ---------------------------------------------------------------- agreement
def kappa(pairs):
    """Cohen's kappa for a list of (a, b) category pairs. None if undefined."""
    n = len(pairs)
    if not n:
        return None
    po = sum(1 for x, y in pairs if x == y) / n
    cats = set(x for x, _ in pairs) | set(y for _, y in pairs)
    pe = sum((sum(1 for x, _ in pairs if x == c) / n) * (sum(1 for _, y in pairs if y == c) / n) for c in cats)
    if pe >= 1:
        return None
    return (po - pe) / (1 - pe)


def cmd_agreement(core, a):
    p = core.proj(a.slug)
    if a.method not in core.CODED_METHODS:
        core.die(f"agreement applies to {core.CODED_METHODS}")
    d = core.mdir(p, a.method)
    A, B = read_opt(core, d / "coding-A.csv"), read_opt(core, d / "coding-B.csv")
    if not A or not B:
        core.die(f"need both data/{a.method}/coding-A.csv and coding-B.csv")
    ka = {(r["item_id"], r["variable"]): r for r in A}
    kb = {(r["item_id"], r["variable"]): r for r in B}
    prior = {(r["item_id"], r["variable"]): r for r in read_opt(core, d / "coded.csv")}
    coded, dis, by_var = [], [], {}
    for key in sorted(set(ka) | set(kb)):
        ra, rb = ka.get(key), kb.get(key)
        va, vb = (ra or {}).get("value", ""), (rb or {}).get("value", "")
        by_var.setdefault(key[1], []).append((norm(va) or "<missing>", norm(vb) or "<missing>"))
        if ra and rb and norm(va) == norm(vb):
            coded.append({"item_id": key[0], "variable": key[1], "value": va, "evidence": ra["evidence"],
                          "agreed": "yes", "resolution_note": ""})
            continue
        dis.append({"item_id": key[0], "variable": key[1], "coder_a": va, "coder_b": vb,
                    "evidence_a": (ra or {}).get("evidence", ""), "evidence_b": (rb or {}).get("evidence", "")})
        old = prior.get(key, {})
        keep = old.get("agreed") == "resolved" and old.get("value", "").strip()
        coded.append({"item_id": key[0], "variable": key[1], "value": old["value"] if keep else "",
                      "evidence": old.get("evidence", "") if keep else "",
                      "agreed": "resolved" if keep else "no",
                      "resolution_note": old.get("resolution_note", "") if keep else f"A: {va} | B: {vb}"})
    core.write_csv(d / "coded.csv", CODED_FIELDS, coded)
    core.write_csv(d / "disagreements.csv",
                   ["item_id", "variable", "coder_a", "coder_b", "evidence_a", "evidence_b"], dis)
    total = sum(len(v) for v in by_var.values())
    agree = sum(1 for v in by_var.values() for x, y in v if x == y)
    report = {"date": dt.date.today().isoformat(), "independent_coders": not a.not_independent,
              "decisions": total, "agreed": agree,
              "percent_agreement": round(100 * agree / total, 1) if total else None, "variables": {}}
    if a.not_independent:
        print("NOTE: these two passes were NOT independent (one coder did both), so the agreement below "
              "does not measure reliability. The spot-check carries the weight.")
    print(f"{total} coding decisions; coders agreed on {agree} ({report['percent_agreement']}%)")
    for var, pairs in sorted(by_var.items()):
        k = kappa(pairs)
        pa = round(100 * sum(1 for x, y in pairs if x == y) / len(pairs), 1)
        report["variables"][var] = {"n": len(pairs), "percent_agreement": pa,
                                    "kappa": None if k is None else round(k, 2)}
        print(f"  {var}: n={len(pairs)}, agreement {pa}%, kappa {'n/a' if k is None else round(k, 2)}")
    (d / "agreement.json").write_text(json.dumps(report, indent=2) + "\n")
    if any(len(v) < 20 for v in by_var.values()):
        print("note: with fewer than about 20 decisions for a variable, kappa swings on one disagreement; "
              "read the agreement count, not the kappa")
    if a.not_independent:
        print("recorded in agreement.json as not independent; say so in the methods note.")
    left = sum(1 for r in coded if r["agreed"] == "no")
    print(f"{len(dis)} disagreements written to disagreements.csv; {left} still to resolve in coded.csv "
          f"(fill 'value', set agreed=resolved, note the protocol rule used)")


# ---------------------------------------------------------------- spot-check
def cmd_spotcheck(core, a):
    p = core.proj(a.slug)
    if a.method not in core.CODED_METHODS:
        core.die(f"spotcheck applies to {core.CODED_METHODS}")
    d = core.mdir(p, a.method)
    s = core.state(p)
    coded = read_opt(core, d / "coded.csv")
    if not coded:
        core.die("no coded.csv yet; run agreement first")
    existing = read_opt(core, d / "spotcheck.csv")
    if a.report:
        done = [r for r in existing if norm(r["verdict"]) in VERDICTS]
        items = sorted(set(r["item_id"] for r in existing))
        wrong = [r for r in done if norm(r["verdict"]) == "disagree"]
        print(f"spot-check: {len(items)} items, {len(existing)} coded values; {len(done)} judged, "
              f"{len(existing) - len(done)} waiting")
        if done:
            print(f"Laura disagreed with {len(wrong)} of {len(done)} ({round(100 * len(wrong) / len(done), 1)}%)")
            for r in wrong:
                print(f"  {r['item_id']} / {r['variable']}: coded '{r['value']}' - {r['note']}")
        all_items = len(set(r["item_id"] for r in coded))
        rate = s.get("spotcheck", {}).get(a.method, s.get("spotcheck_pct", 10))
        print(f"sample: {len(items)} of {all_items} coded items ({round(100 * len(items) / all_items)}%). "
              f"Rate set at {rate}%, with a floor of {SPOT_FLOOR} items. "
              f"Raise or lower it with: wp.py spotcheck {a.slug} {a.method} --pct N")
        return
    if any(r["agreed"] == "no" for r in coded):
        core.die("resolve the open disagreements in coded.csv before drawing the spot-check sample")
    pct = a.pct if a.pct is not None else s.get("spotcheck", {}).get(a.method, s.get("spotcheck_pct", 10))
    if not 1 <= pct <= 100:
        core.die("--pct must be between 1 and 100")
    s.setdefault("spotcheck", {})[a.method] = pct  # Laura can raise or lower this per method
    core.save_state(p, s)
    items = sorted(set(r["item_id"] for r in coded))
    target = min(len(items), max(math.ceil(len(items) * pct / 100), SPOT_FLOOR))
    have = []
    for r in existing:
        if r["item_id"] not in have:
            have.append(r["item_id"])
    judged = set(r["item_id"] for r in existing if norm(r["verdict"]) in VERDICTS)
    rng = random.Random(f"{s['slug']}:{a.method}")
    pool = [i for i in items if i not in have]
    rng.shuffle(pool)
    if len(have) > target:  # lowering the sample: keep judged items first
        have = [i for i in have if i in judged] + [i for i in have if i not in judged]
        have = have[:max(target, len(judged))]
    chosen = have + pool[:max(0, target - len(have))]
    old = {(r["item_id"], r["variable"]): r for r in existing}
    rows = []
    for r in coded:
        if r["item_id"] in chosen:
            o = old.get((r["item_id"], r["variable"]), {})
            rows.append({"item_id": r["item_id"], "variable": r["variable"], "value": r["value"],
                         "evidence": r["evidence"], "verdict": o.get("verdict", ""), "note": o.get("note", ""),
                         "judged_by": o.get("judged_by", "")})
    core.write_csv(d / "spotcheck.csv", SPOT_FIELDS, rows)
    print(f"spot-check sample: {len(chosen)} of {len(items)} items ({pct}%, floor {SPOT_FLOOR}); "
          f"{len(rows)} coded values in data/{a.method}/spotcheck.csv")
    print("Laura fills 'verdict' (agree | disagree), 'note' and 'judged_by' for each row.")


# ---------------------------------------------------------------- analysis-run
def output_hashes(d):
    out = {}
    for f in sorted((d / "outputs").rglob("*")):
        if f.is_file() and f.name != "manifest.json":
            out[str(f.relative_to(d / "outputs"))] = hashlib.sha256(f.read_bytes()).hexdigest()
    return out


def cmd_analysis_run(core, a):
    p = core.proj(a.slug)
    s = core.state(p)
    methods = [a.method] if a.method else core.analysis_methods(s)
    failed = False
    for m in methods:
        d = core.mdir(p, m)
        scripts = sorted((d / "analysis").glob("*.py")) if (d / "analysis").exists() else []
        if not scripts:
            print(f"{m}: no scripts in data/{m}/analysis/")
            continue
        man_path = d / "outputs" / "manifest.json"
        before = json.loads(man_path.read_text()) if man_path.exists() else None
        for sc in scripts:
            r = subprocess.run([sys.executable, "-I", str(sc)], cwd=p, capture_output=True, text=True)
            if r.returncode:
                failed = True
                print(f"ERROR: {m}: {sc.name} failed\n{r.stderr.strip()[-600:]}")
        now = output_hashes(d)
        if a.check:
            if before is None:
                failed = True
                print(f"ERROR: {m}: no manifest to check against; run analysis-run without --check first")
            else:
                diff = sorted(k for k in set(now) | set(before["outputs"]) if now.get(k) != before["outputs"].get(k))
                if diff:
                    failed = True
                    print(f"ERROR: {m}: outputs did not reproduce: {diff}")
                else:
                    print(f"{m}: {len(scripts)} script(s) re-run; {len(now)} output file(s) reproduce exactly")
        else:
            man_path.write_text(json.dumps({"ran": dt.datetime.now().isoformat(timespec="seconds"),
                                            "scripts": [x.name for x in scripts], "outputs": now}, indent=2) + "\n")
            print(f"{m}: ran {len(scripts)} script(s); {len(now)} output file(s) recorded in outputs/manifest.json")
    sys.exit(1 if failed else 0)


# ---------------------------------------------------------------- method-check
def method_problems(core, p, s, m):
    errs, warns = [], []
    d = core.mdir(p, m)
    if core.has_placeholders(p / "protocols" / f"{m}.md"):
        errs.append(f"protocols/{m}.md is missing or has {{{{placeholders}}}}")
    if not s["gates"].get("protocol"):
        errs.append("the protocol gate is not approved; no data collection before it")
        return errs, warns
    ledger = core.read_csv(p / "evidence-ledger.csv")
    mine = [r for r in ledger if (r.get("method") or "") == m]

    if m == "open-data":
        ds = read_opt(core, d / "datasets.csv")
        if not ds:
            errs.append("datasets.csv has no datasets; register each one before analysing it")
        for r in ds:
            for f in ("title", "publisher", "url", "licence", "sample", "file"):
                if not r[f].strip():
                    errs.append(f"{r['id']}: dataset register needs '{f}'")
            if r["file"].strip() and not (p / r["file"]).exists():
                errs.append(f"{r['id']}: file '{r['file']}' not found in the project")
            if not r["question_wording"].strip():
                warns.append(f"{r['id']}: no question wording recorded")
    else:
        corpus = read_opt(core, d / "corpus.csv")
        inc = [r for r in corpus if r["decision"] == "included"]
        if not inc:
            errs.append("corpus.csv has no included items")
        for r in corpus:
            if r["decision"] not in core.DECISIONS:
                errs.append(f"{r['id']}: decision must be one of {sorted(core.DECISIONS)}")
            if r["decision"] == "candidate":
                errs.append(f"{r['id']}: still a candidate; mark it included or excluded")
            if r["decision"] == "excluded" and not r["reason"].strip():
                errs.append(f"{r['id']}: excluded without a reason")
        if m == "coded-synthesis":
            for r in inc:
                if norm(r["full_text"]) != "yes":
                    errs.append(f"{r['id']}: included without full text. A coded synthesis codes full text only; "
                                f"exclude it (reason: abstract only) or obtain the paper")
        if m == "document-corpus":
            for r in inc:
                if not r["captured"].strip():
                    errs.append(f"{r['id']}: no capture date")
                if not r["file"].strip() or not (p / r["file"]).exists():
                    errs.append(f"{r['id']}: no saved copy (set 'file' to the dated copy under data/{m}/documents/)")
        if m == "case-studies":
            for r in inc:
                if not r["reason"].strip():
                    errs.append(f"{r['id']}: selected without a recorded reason")
                if core.has_placeholders(d / "cases" / f"{r['id']}.md"):
                    errs.append(f"{r['id']}: cases/{r['id']}.md is missing or has {{{{placeholders}}}}")
            if inc and len(mine) < len(inc):
                warns.append("fewer ledger rows than cases; each case's key facts belong in the ledger")
        if m in core.CODED_METHODS:
            if core.has_placeholders(d / "codebook.md"):
                errs.append("codebook.md is missing or has {{placeholders}}")
            coded = read_opt(core, d / "coded.csv")
            if not coded:
                errs.append("no coded.csv; two coders code independently, then run: wp.py agreement")
            else:
                ids = set(r["item_id"] for r in coded)
                for r in inc:
                    if r["id"] not in ids:
                        errs.append(f"{r['id']}: included but not coded")
                stray = ids - set(r["id"] for r in inc)
                if stray:
                    errs.append(f"coded items that are not included in the corpus: {sorted(stray)}")
                left = [r for r in coded if r["agreed"] == "no" or not r["value"].strip()]
                if left:
                    errs.append(f"{len(left)} coding disagreement(s) unresolved in coded.csv")
                if not (d / "agreement.json").exists():
                    errs.append("no agreement.json; run: wp.py agreement")
                elif not json.loads((d / "agreement.json").read_text()).get("independent_coders", True):
                    warns.append("the two coding passes were not independent; say so in the methods note")
                sc = read_opt(core, d / "spotcheck.csv")
                if not sc:
                    errs.append("no spot-check sample; run: wp.py spotcheck")
                elif any(norm(r["verdict"]) not in VERDICTS for r in sc):
                    errs.append("spot-check waiting for Laura: fill every 'verdict' in spotcheck.csv")
                else:
                    cur = {(r["item_id"], r["variable"]): r["value"] for r in coded}
                    bad = [r for r in sc if norm(r["verdict"]) == "disagree"
                           and cur.get((r["item_id"], r["variable"])) == r["value"]]
                    if bad:
                        errs.append(f"{len(bad)} spot-check disagreement(s) not yet acted on: correct coded.csv "
                                    f"(and the codebook rule if it misled both coders), then re-run the analysis")

    if m != "case-studies":
        man = d / "outputs" / "manifest.json"
        if not list((d / "analysis").glob("*.py")) if (d / "analysis").exists() else True:
            errs.append(f"no analysis script in data/{m}/analysis/; every figure comes from a saved script")
        elif not man.exists():
            errs.append("analysis not run; run: wp.py analysis-run")
    if not [r for r in mine if r["type"] in ("original-analysis", "case")]:
        errs.append(f"no ledger rows with method={m}; findings enter the ledger as original-analysis rows")
    ids = set(r["id"] for r in mine)
    _, _, lerrs, _ = core.ledger_problems(p)
    errs += [f"ledger: {e}" for e in lerrs if e.split(":")[0] in ids]
    warns.append("'complete' means the records are in place and consistent. It does not check that the "
                 "numbers are right: confirm figures against the source's headline numbers yourself")
    return errs, warns


def cmd_method_check(core, a):
    p = core.proj(a.slug)
    s = core.state(p)
    methods = [a.method] if a.method else core.analysis_methods(s)
    if not methods:
        print("no analysis methods chosen for this project")
        return
    bad = False
    for m in methods:
        errs, warns = method_problems(core, p, s, m)
        print(f"== {m}: {'complete' if not errs else str(len(errs)) + ' problem(s)'}")
        for w in warns:
            print("warn :", w)
        for e in errs:
            print("ERROR:", e)
        bad = bad or bool(errs)
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------- import-research
def cmd_import(core, a):
    """Merge research/*.json written by research agents. Agents never write the CSVs themselves."""
    p = core.proj(a.slug)
    s = core.state(p)
    done = set(s.get("imported", []))
    src = core.read_csv(p / "source-log.csv")
    led = core.read_csv(p / "evidence-ledger.csv")
    by_url = {r["url_or_ref"].split("#")[0]: r["id"] for r in src if r["url_or_ref"]}
    ns = max([int(r["id"][2:]) for r in src if re.fullmatch(r"S-\d+", r["id"])] or [0])
    ne = max([int(r["id"][2:]) for r in led if re.fullmatch(r"E-\d+", r["id"])] or [0])
    leads_path = p / "research" / "unopened-leads.json"
    leads = json.loads(leads_path.read_text()) if leads_path.exists() else []
    read_ok = {"full", "partial", "abstract-only", "transcript"}
    added_s = added_e = 0
    for f in sorted((p / "research").glob("*.json")):
        if f.name == "unopened-leads.json" or f.name in done:
            continue
        d = json.loads(f.read_text())
        tag, kmap = f.stem, {}
        for x in d.get("sources", []):
            k, rd = x.get("key"), str(x.get("read", "")).lower()
            if x.get("source_id"):  # already in the log (for example a transcript Laura supplied)
                kmap[k] = x["source_id"]
                continue
            url = (x.get("url") or x.get("url_or_ref") or "").strip()
            if rd not in read_ok:
                leads.append({"file": tag, **x})
                continue
            if url and url.split("#")[0] in by_url:
                kmap[k] = by_url[url.split("#")[0]]
                continue
            ns += 1
            sid = f"S-{ns:03d}"
            kmap[k] = sid
            if url:
                by_url[url.split("#")[0]] = sid
            src.append({"id": sid, "title": x.get("title", ""), "publisher": x.get("publisher", ""),
                        "url_or_ref": url, "published": str(x.get("published", "")),
                        "accessed": dt.date.today().isoformat(),
                        "tier": (re.sub(r"\D", "", str(x.get("tier", ""))) or "3")[:1], "read": rd,
                        "commissioned_by": x.get("commissioned_by", ""),
                        "notes": (f"[{tag}] " + str(x.get("notes", "")))[:600],
                        "authors": "; ".join(x["authors"]) if isinstance(x.get("authors"), list) else str(x.get("authors", ""))})
            added_s += 1
        for c in d.get("claims", []):
            sid = kmap.get(c.get("source_key"))
            if not sid:
                continue  # the source was never opened, so the claim cannot enter the ledger
            typ = str(c.get("type", "")).lower()
            typ = typ if typ in core.TYPES and typ != "original-analysis" else "expert-view"
            basis = str(c.get("basis", "")).lower()
            basis = "interpretation" if typ == "illustrative" else (basis if basis in core.BASES else "reported")
            extra = []
            if str(c.get("quote") or "").strip():
                extra.append('QUOTE: "' + str(c["quote"]).strip() + '"')
            if c.get("relates_to"):
                extra.append("RELATES: " + str(c["relates_to"]))
            if c.get("speaker"):
                extra.insert(0, f"SPEAKER: {c['speaker']}.")
            perm = str(c.get("permission", "")).lower()
            if perm not in core.PERMS:
                perm = "needed" if d.get("interviews") or typ == "expert-view" and c.get("speaker") else "n/a"
            ne += 1
            led.append({"id": f"E-{ne:03d}", "claim": str(c.get("claim", "")).strip(), "type": typ,
                        "method": c.get("method") or d.get("method") or "literature-review", "source_id": sid,
                        "location": str(c.get("location", "")),
                        "sample_or_denominator": str(c.get("sample_or_denominator", "")), "basis": basis,
                        "does_not_show": str(c.get("does_not_show", "")), "permission": perm,
                        "status": "unverified", "used_in": "",
                        "notes": (f"[{tag}] " + str(c.get("notes", "")) + " " + " | ".join(extra)).strip()})
            added_e += 1
        done.add(f.name)
    core.write_csv(p / "source-log.csv", core.SOURCE_FIELDS, src)
    core.write_csv(p / "evidence-ledger.csv", core.LEDGER_FIELDS, led)
    thin = [r["id"] for r in led if r["type"] == "statistic" and r["status"] == "unverified"
            and not (r["sample_or_denominator"].strip() and r["does_not_show"].strip())]
    if thin:
        print(f"{len(thin)} statistic(s) lack a sample or a 'does not show' note and cannot be verified "
              f"until filled: {' '.join(thin[:15])}")
    leads_path.parent.mkdir(exist_ok=True)
    leads_path.write_text(json.dumps(leads, indent=1) + "\n")
    s["imported"] = sorted(done)
    core.save_state(p, s)
    print(f"imported {added_s} sources and {added_e} claims (all unverified); "
          f"{len(leads)} unopened leads kept in research/unopened-leads.json, not citable")


# ---------------------------------------------------------------- follow-up round
def cmd_followups(core, a):
    """Gather the gaps and contradictions the research agents reported, for a second, targeted round."""
    p = core.proj(a.slug)
    s = core.state(p)
    files = sorted(f for f in (p / "research").glob("*.json") if f.name != "unopened-leads.json")
    if not files:
        core.die("no research files yet; run the first round of the literature review")
    rnd = s.get("research_round", 1)
    lines = [f"# Follow-up round {rnd + 1}: gaps and contradictions from round {rnd}", "",
             "Pick the items that matter for the brief's decision. Turn each into one research question.",
             "Blocked or unreachable sites are an access problem, not a research question: list them for Laura instead.",
             "At most six questions. Do not chase gaps that would not change the paper.", ""]
    n = 0
    for f in files:
        d = json.loads(f.read_text())
        items = [("Contradiction", str(c)) for c in d.get("contradictions", [])] + \
                [("Gap", str(g)) for g in d.get("gaps", [])]
        if not items:
            continue
        lines.append(f"## {f.stem}")
        for kind, text in items:
            n += 1
            lines.append(f"{n}. **{kind}.** {text}")
        lines.append("")
    out = p / "research" / f"followups-round-{rnd + 1}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    s["research_round"] = rnd + 1
    core.save_state(p, s)
    print(f"{n} gaps and contradictions written to {out.relative_to(p)}. This starts round {rnd + 1}.")
    if rnd + 1 > 2:
        print("warn : this is round 3 or later. A third round needs Laura's go-ahead; tell her why it is worth it.")


# ---------------------------------------------------------------- verify
def page_text(url, cache):
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / hashlib.md5(url.split("#")[0].encode()).hexdigest()
    if not f.exists() or f.stat().st_size < 500:
        subprocess.run(["curl", "-sL", "-m", "45", "-A", "Mozilla/5.0", "-o", str(f), url.split("#")[0]],
                       capture_output=True)
    if not f.exists():
        return ""
    raw = f.read_bytes()
    if raw[:4] == b"%PDF" and shutil.which("pdftotext"):
        subprocess.run(["pdftotext", str(f), str(f) + ".txt"], capture_output=True)
        t = (f.parent / (f.name + ".txt"))
        raw = t.read_bytes() if t.exists() else b""
    t = raw.decode("utf-8", errors="ignore")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def squash(t):
    return re.sub(r"[^a-z0-9%£$.]+", " ", t.lower().replace("’", "'").replace("'", "")).strip()


def cmd_verify(core, a):
    """Mark a row verified only when its quoted wording, or every figure in the claim, is on the source page."""
    p = core.proj(a.slug)
    src = {r["id"]: r for r in core.read_csv(p / "source-log.csv")}
    rows = core.read_csv(p / "evidence-ledger.csv")
    cited = None
    if a.cited:
        d = p / core.STAGE_FILES["draft"]
        cited = set(re.findall(r"E-\d+", d.read_text(encoding="utf-8"))) if d.exists() else set()
    cache = p / "research" / ".pages"
    ok, miss, skip = 0, [], 0
    for r in rows:
        if r["status"] != "unverified" or (cited is not None and r["id"] not in cited):
            continue
        ref = src.get(r["source_id"], {}).get("url_or_ref", "")
        local = p / ref if ref and not ref.startswith("http") else None
        if ref.startswith("http"):
            text = squash(page_text(ref, cache))
        elif local is not None and local.is_file():
            text = squash(local.read_text(encoding="utf-8", errors="ignore"))
        else:
            skip += 1
            continue
        q = re.search(r'QUOTE: "(.*?)"(?: \||$)', r["notes"], re.S)
        nums = set(re.findall(r"\d+(?:\.\d+)?%|£[\d,.]*\d", r["claim"]))
        parts = [squash(x)[:120] for x in re.split(r"\.\.\.|…", q.group(1)) if len(squash(x)) >= 30] if q else []
        found = bool(text) and ((parts and all(x in text for x in parts)) or
                                (not parts and nums and all(squash(n) in text for n in nums)))
        if found:
            r["status"] = "verified"
            what = "quoted wording" if parts else "every figure in the claim"
            r["notes"] += f" | CHECK {dt.date.today().isoformat()}: {what} found in the source (automated match)."
            ok += 1
        else:
            miss.append(r["id"])
    core.write_csv(p / "evidence-ledger.csv", core.LEDGER_FIELDS, rows)
    print(f"verified {ok}; not matched {len(miss)}; no reachable source {skip} "
          f"(rows already verified or rejected are left alone)")
    print("'verified' here means the quoted wording or the figures are on the source page. "
          "It does not confirm the claim is a fair reading of them: read each row you rely on.")
    if miss:
        print("not matched (open the source and check by hand):", " ".join(miss[:60]))


# ---------------------------------------------------------------- register
def register(sp, core):
    def bind(fn):
        return lambda a: fn(core, a)
    x = sp.add_parser("methods"); x.add_argument("slug"); x.add_argument("methods", nargs="*"); x.set_defaults(f=bind(cmd_methods))
    x = sp.add_parser("agreement"); x.add_argument("slug"); x.add_argument("method"); x.add_argument("--not-independent", action="store_true", help="record that one coder did both passes"); x.set_defaults(f=bind(cmd_agreement))
    x = sp.add_parser("spotcheck"); x.add_argument("slug"); x.add_argument("method"); x.add_argument("--pct", type=int); x.add_argument("--report", action="store_true"); x.set_defaults(f=bind(cmd_spotcheck))
    x = sp.add_parser("analysis-run"); x.add_argument("slug"); x.add_argument("method", nargs="?"); x.add_argument("--check", action="store_true"); x.set_defaults(f=bind(cmd_analysis_run))
    x = sp.add_parser("method-check"); x.add_argument("slug"); x.add_argument("method", nargs="?"); x.set_defaults(f=bind(cmd_method_check))
    x = sp.add_parser("import-research"); x.add_argument("slug"); x.set_defaults(f=bind(cmd_import))
    x = sp.add_parser("followups"); x.add_argument("slug"); x.set_defaults(f=bind(cmd_followups))
    x = sp.add_parser("verify"); x.add_argument("slug"); x.add_argument("--cited", action="store_true"); x.set_defaults(f=bind(cmd_verify))
