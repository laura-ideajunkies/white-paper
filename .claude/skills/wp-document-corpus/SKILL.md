---
name: wp-document-corpus
description: Collect and code a corpus of comparable documents for a whitepaper project. Use after the protocol gate when the project's methods include document-corpus.
---

Precondition: protocol gate approved. Work only from `protocols/document-corpus.md` and the brief's data plan.

1. **Build the frame** by the protocol's rule. Add every document found: `python3 tools/wp.py add <slug> corpus --method document-corpus --set item="<name>" --set where_found="<how>" --set url_or_ref=<url>`.
2. **Decide** each one: `decision=included|excluded`, with a `reason` for exclusions.
3. **Capture.** Save a dated copy of each included document under `data/document-corpus/documents/` and set `captured=` and `file=`. Apply the data plan as you save: strip confidential identifiers and individuals' names before the copy is written. Respect each site's terms of use.
4. **Pilot the codebook** on about ten documents, revise once, mark it frozen.
5. **Code twice.** Launch two `coder` agents in parallel, writing `coding-A.csv` and `coding-B.csv`. Never give one coder the other's file.
6. `python3 tools/wp.py agreement <slug> document-corpus`, then resolve each disagreement in `coded.csv` by the protocol's rule. Poor agreement on a variable means the definition is the problem: tell Laura.
7. **Spot-check.** `python3 tools/wp.py spotcheck <slug> document-corpus` draws 10% of items. Laura fills the verdicts and may change the sample size (`--pct N`). Act on every disagreement.
8. **Analyse** with scripts in `data/document-corpus/analysis/`; run `python3 tools/wp.py analysis-run <slug> document-corpus`.
9. **Ledger.** Log the corpus as a source, then add findings: `type=original-analysis`, `method=document-corpus`, `location=` the output file, `sample_or_denominator=` the number of documents, `does_not_show=` its limit. Follow the data plan on naming: where a small group is recognisable, report it in aggregate.
10. `python3 tools/wp.py method-check <slug> document-corpus` must report "complete".
