---
name: wp-document-corpus
description: Collect and code a corpus of comparable documents for a whitepaper project. Use after the protocol gate when the project's methods include document-corpus.
---

Precondition: protocol gate approved. Work only from `protocols/document-corpus.md` and the brief's data plan.

1. **Build the frame** by the protocol's rule. Add every document found: `python3 tools/wp.py add <slug> corpus --method document-corpus --set item="<name>" --set where_found="<how>" --set url_or_ref=<url>`.
2. **Decide** each one: `decision=included|excluded`, with a `reason` for exclusions.
   Change a row with `python3 tools/wp.py set <slug> corpus C-001 --method document-corpus decision=included` (several `key=value` pairs are fine).
3. **Capture.** Save a plain-text copy of each included document as `data/document-corpus/documents/<corpus id>-<yyyy-mm-dd>.txt`, with navigation and page furniture removed, and set `captured=<yyyy-mm-dd>` and `file=` that project-relative path. (The `full_text` and `quality` columns are for coded synthesis; leave them blank.) Apply the data plan as you save: strip confidential identifiers and individuals' names before the copy is written. Respect each site's terms of use.
4. **Pilot the codebook** on about ten documents (or a third of the corpus if it is smaller), revise once, mark it frozen.
5. **Code twice.** Launch two `coder` agents in parallel, writing `coding-A.csv` and `coding-B.csv`. Never give one coder the other's file.
   If this session cannot launch helper agents, do the two passes yourself, the second without opening the first file, and run `agreement` with `--not-independent`. Tell Laura: the agreement figure then says little, and her spot-check carries the weight.
6. `python3 tools/wp.py agreement <slug> document-corpus`, then resolve each disagreement in `coded.csv` by the protocol's rule. Poor agreement on a variable means the definition is the problem: tell Laura.
7. **Spot-check.** `python3 tools/wp.py spotcheck <slug> document-corpus` draws 10% of items. Laura fills the verdicts and may change the sample size (`--pct N`). Act on every disagreement.
8. **Analyse** with scripts in `data/document-corpus/analysis/`. Scripts are Python, run from the project folder, read from `data/document-corpus/` and write to `data/document-corpus/outputs/`. Any derived number the paper will quote (a difference, a ratio, a count) comes from a script output, never from arithmetic in the prose. Then run `python3 tools/wp.py analysis-run <slug> document-corpus`.
9. **Logging method work.** You are the only writer at this stage, so use `wp.py add` directly (the JSON rule is for parallel research agents).
   - Source row for the corpus: `python3 tools/wp.py add <slug> sources --set title="Corpus of <n> <document type>, captured <dates>" --set publisher="This paper's own analysis" --set url_or_ref=data/document-corpus/corpus.csv --set tier=1 --set read=full --set published=<today>`
   - Finding: `python3 tools/wp.py add <slug> ledger --set type=original-analysis --set method=document-corpus --set source_id=S-xxx --set claim="..." --set location=data/document-corpus/outputs/<file> --set sample_or_denominator="<n> documents" --set basis=measured --set does_not_show="..."`
   - `location` is ONE project-relative path: the output file the number can be read from.
   - Set `status=verified` only after `analysis-run` has passed and you have read the number in that output file.
   Follow the data plan on naming: where a small group is recognisable, report it in aggregate.
10. `python3 tools/wp.py method-check <slug> document-corpus` must report "complete", and `python3 tools/wp.py ledger-check <slug>` must pass.
