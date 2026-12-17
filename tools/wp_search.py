#!/usr/bin/env python3
"""Search academic indexes and follow citations. Standard library only.

  python3 tools/wp_search.py search "<query>" [--index openalex|semanticscholar|pmc|arxiv|all]
                             [--limit 25] [--from-year 2015] [--save projects/<slug>/data/coded-synthesis/search]
  python3 tools/wp_search.py chain <doi> [--direction references|citations|both] [--limit 50] [--save DIR]

Every result comes back in one shape (index, id, title, authors, year, venue, doi, url, open_access_url,
abstract_available, cited_by). With --save, the raw query, the date, the index and the results are written
to a dated JSON file, so a coded synthesis has a search someone else can repeat.

Indexes and what they need:
  openalex         api.openalex.org            free, no key
  semanticscholar  api.semanticscholar.org     free, no key at low rates (a key raises the limit)
  pmc              eutils.ncbi.nlm.nih.gov     free, no key at low rates (PubMed Central, open-access papers;
                                               health topics, and a full-text route when publishers block access.
                                               Use a quoted Boolean query: plain words match too loosely)
  arxiv            export.arxiv.org            free, no key (preprints: not peer-reviewed)

Pattern adapted from gpt-researcher's retrievers (https://github.com/assafelovic/gpt-researcher, Apache 2.0).
No code is copied from that project.
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = {"User-Agent": "whitepaper-harness/1.0 (research tool)"}


def get(url, accept_json=True, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                body = r.read().decode("utf-8", errors="replace")
            return json.loads(body) if accept_json else body
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:  # rate limited: back off and try again
                wait = 5 * 2 ** i
                print(f"rate limited by the index; waiting {wait}s and trying again", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    return None


def clean_doi(d):
    d = (d or "").strip()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d, flags=re.I).lower()


def rec(index, rid, title, authors, year, venue, doi, url, oa, has_abs, cited):
    return {"index": index, "id": rid, "title": (title or "").strip(), "authors": authors[:8],
            "year": year, "venue": venue or "", "doi": clean_doi(doi), "url": url or "",
            "open_access_url": oa or "", "abstract_available": bool(has_abs), "cited_by": cited}


# ---------------------------------------------------------------- indexes
def openalex(q, limit, from_year):
    f = f"&filter=from_publication_date:{from_year}-01-01" if from_year else ""
    d = get(f"https://api.openalex.org/works?search={urllib.parse.quote(q)}&per-page={min(limit, 200)}{f}")
    return [openalex_rec(w) for w in d.get("results", [])]


def openalex_rec(w):
    loc = w.get("primary_location") or {}
    return rec("openalex", w.get("id", ""), w.get("title") or w.get("display_name"),
               [a.get("author", {}).get("display_name", "") for a in w.get("authorships", [])],
               w.get("publication_year"), (loc.get("source") or {}).get("display_name", ""),
               w.get("doi"), loc.get("landing_page_url") or w.get("id"),
               (w.get("open_access") or {}).get("oa_url"), bool(w.get("abstract_inverted_index")),
               w.get("cited_by_count"))


S2_FIELDS = "title,authors,year,venue,externalIds,url,openAccessPdf,abstract,citationCount"


def s2_rec(p):
    ext = p.get("externalIds") or {}
    return rec("semanticscholar", p.get("paperId", ""), p.get("title"),
               [a.get("name", "") for a in p.get("authors") or []], p.get("year"), p.get("venue"),
               ext.get("DOI"), p.get("url"), (p.get("openAccessPdf") or {}).get("url"),
               bool(p.get("abstract")), p.get("citationCount"))


def semanticscholar(q, limit, from_year):
    y = f"&year={from_year}-" if from_year else ""
    d = get(f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(q)}"
            f"&limit={min(limit, 100)}&fields={S2_FIELDS}{y}")
    return [s2_rec(p) for p in d.get("data", [])]


def pmc(q, limit, from_year):
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    term = q + (f" AND {from_year}:3000[pdat]" if from_year else "")
    ids = get(f"{base}esearch.fcgi?db=pmc&retmode=json&sort=relevance&retmax={min(limit, 100)}&term={urllib.parse.quote(term)}")
    idlist = ids.get("esearchresult", {}).get("idlist", [])
    if not idlist:
        return []
    s = get(f"{base}esummary.fcgi?db=pmc&retmode=json&id={','.join(idlist)}")
    out = []
    for i in idlist:
        r = s.get("result", {}).get(i, {})
        doi = next((x.get("value") for x in r.get("articleids", []) if x.get("idtype") == "doi"), "")
        year = (re.findall(r"\d{4}", r.get("pubdate", "")) or [None])[0]
        url = f"https://pmc.ncbi.nlm.nih.gov/articles/PMC{i}/"
        out.append(rec("pmc", f"PMC{i}", r.get("title"), [a.get("name", "") for a in r.get("authors", [])],
                       int(year) if year else None, r.get("fulljournalname") or r.get("source"), doi, url, url,
                       True, None))
    return out


def arxiv(q, limit, from_year):
    body = get(f"https://export.arxiv.org/api/query?search_query=all:{urllib.parse.quote(q)}"
               f"&max_results={min(limit, 100)}", accept_json=False)
    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    out = []
    for e in ET.fromstring(body).findall("a:entry", ns):
        year = int(e.findtext("a:published", "0000", ns)[:4])
        if from_year and year < from_year:
            continue
        pdf = next((l.get("href") for l in e.findall("a:link", ns) if l.get("title") == "pdf"), "")
        out.append(rec("arxiv", e.findtext("a:id", "", ns), re.sub(r"\s+", " ", e.findtext("a:title", "", ns)),
                       [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)], year,
                       "arXiv preprint (not peer-reviewed)", e.findtext("x:doi", "", ns),
                       e.findtext("a:id", "", ns), pdf, True, None))
    return out


INDEXES = {"openalex": openalex, "semanticscholar": semanticscholar, "pmc": pmc, "arxiv": arxiv}


# ---------------------------------------------------------------- chaining
def chain(doi, direction, limit):
    """References (what the paper cites) and citations (what cites it), from OpenAlex, then Semantic Scholar."""
    doi = clean_doi(doi)
    out, errors = {"references": [], "citations": []}, []
    try:
        w = get(f"https://api.openalex.org/works/doi:{urllib.parse.quote(doi)}")
        if direction in ("references", "both") and w.get("referenced_works"):
            ids = "|".join(x.rsplit("/", 1)[-1] for x in w["referenced_works"][:limit])
            d = get(f"https://api.openalex.org/works?filter=openalex:{ids}&per-page={min(limit, 200)}")
            out["references"] = [openalex_rec(x) for x in d.get("results", [])]
        if direction in ("citations", "both"):
            d = get(f"https://api.openalex.org/works?filter=cites:{w['id'].rsplit('/', 1)[-1]}&per-page={min(limit, 200)}")
            out["citations"] = [openalex_rec(x) for x in d.get("results", [])]
    except Exception as e:  # fall back to Semantic Scholar
        errors.append(f"openalex: {e}")
    for key, path, field in (("references", "references", "citedPaper"), ("citations", "citations", "citingPaper")):
        if out[key] or direction not in (key, "both"):
            continue
        try:
            d = get(f"https://api.semanticscholar.org/graph/v1/paper/DOI:{urllib.parse.quote(doi)}/{path}"
                    f"?limit={min(limit, 100)}&fields={S2_FIELDS}")
            out[key] = [s2_rec(x[field]) for x in d.get("data", []) if x.get(field)]
        except Exception as e:
            errors.append(f"semanticscholar {key}: {e}")
    return out, errors


# ---------------------------------------------------------------- output
def dedupe(rows):
    seen, out = set(), []
    for r in rows:
        k = r["doi"] or re.sub(r"\W+", " ", r["title"].lower()).strip()
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def save(dirpath, payload, stem):
    d = Path(dirpath)
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{dt.date.today().isoformat()}-{stem}.json"
    n = 2
    while f.exists():
        f = d / f"{dt.date.today().isoformat()}-{stem}-{n}.json"
        n += 1
    f.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return f


def show(rows):
    for r in rows:
        oa = "open access" if r["open_access_url"] else "no open copy found"
        who = ", ".join(r["authors"][:3]) + (" et al." if len(r["authors"]) > 3 else "")
        print(f"- [{r['index']}] {r['title']} ({r['year']}). {who}. {r['venue']}. "
              f"{'doi:' + r['doi'] if r['doi'] else r['url']} | {oa}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("search")
    x.add_argument("query")
    x.add_argument("--index", default="openalex", choices=list(INDEXES) + ["all"])
    x.add_argument("--limit", type=int, default=25)
    x.add_argument("--from-year", type=int)
    x.add_argument("--save")
    x.add_argument("--json", action="store_true")
    x = sp.add_parser("chain")
    x.add_argument("doi")
    x.add_argument("--direction", default="both", choices=["references", "citations", "both"])
    x.add_argument("--limit", type=int, default=50)
    x.add_argument("--save")
    x.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.cmd == "search":
        names = list(INDEXES) if a.index == "all" else [a.index]
        rows, errors = [], []
        for n in names:
            try:
                rows += INDEXES[n](a.query, a.limit, a.from_year)
            except Exception as e:
                errors.append(f"{n}: {e}")
        rows = dedupe(rows)
        payload = {"query": a.query, "indexes": names, "from_year": a.from_year, "limit_per_index": a.limit,
                   "run": dt.datetime.now().isoformat(timespec="seconds"), "errors": errors,
                   "count": len(rows), "results": rows}
    else:
        res, errors = chain(a.doi, a.direction, a.limit)
        rows = dedupe(res["references"] + res["citations"])
        payload = {"chain_from": clean_doi(a.doi), "direction": a.direction,
                   "run": dt.datetime.now().isoformat(timespec="seconds"), "errors": errors,
                   "references": res["references"], "citations": res["citations"],
                   "count": len(rows), "results": rows}  # results: both lists combined, same shape as a search
    if a.save and errors and not rows:
        print("nothing saved: every index failed (see the warnings). Try again in a few minutes.", file=sys.stderr)
    elif a.save:
        if "projects/" not in str(Path(a.save).resolve()):
            print("warn : --save is outside a projects/<slug>/ folder; did you mean projects/<slug>/data/...?",
                  file=sys.stderr)
        stem = re.sub(r"[^a-z0-9]+", "-", (a.query if a.cmd == "search" else "chain-" + clean_doi(a.doi)).lower())[:50]
        print(f"saved {save(a.save, payload, stem)}")
    if a.json:
        print(json.dumps(payload, indent=1, ensure_ascii=False))
    else:
        print(f"{len(rows)} result(s)")
        show(rows)
    for e in errors:
        print("warn :", e, file=sys.stderr)
    sys.exit(1 if errors and not rows else 0)


if __name__ == "__main__":
    main()
