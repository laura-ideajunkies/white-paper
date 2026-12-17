---
name: wp-coded-synthesis
description: Run a coded synthesis (systematic review with coding) for a whitepaper project. Use after the protocol gate when the project's methods include coded-synthesis.
---

Precondition: protocol gate approved. Work only from `protocols/coded-synthesis.md`. If the protocol proves unworkable, stop and tell Laura; do not improvise a new one.

1. **Search.** Run the documented search exactly as written (OpenAlex API by default: `https://api.openalex.org/works?search=...`). Save the raw results under `data/coded-synthesis/search/` with the date and the query.
2. **Corpus table.** Add every result: `python3 tools/wp.py add <slug> corpus --method coded-synthesis --set item="<citation>" --set where_found="<query>" --set url_or_ref=<doi or url>`.
3. **Screen** in two stages against the protocol. Set `decision=included|excluded` and a `reason` for every exclusion.
   Change a row with `python3 tools/wp.py set <slug> corpus C-001 --method coded-synthesis decision=included` (several `key=value` pairs are fine).
4. **Full text.** Obtain each included paper (open repositories, Consensus, SciSpace, Wiley where connected). Save the PDF or its extracted text under `data/coded-synthesis/papers/` and set `full_text=yes`, `file=data/coded-synthesis/papers/<name>` (project-relative) and `quality=` the protocol's rating. Read the whole paper before coding it. A paper you can read only as an abstract is excluded with reason "abstract only". It can still be cited in the literature review.
5. **Pilot the codebook** on about ten papers (or a third of the corpus if it is smaller), revise once, mark it frozen.
6. **Code twice.** Launch two `coder` agents in parallel. Coder A writes `coding-A.csv`, coder B writes `coding-B.csv`. Give each the codebook, the corpus table and the papers. Never give one coder the other's file.
   If this session cannot launch helper agents, do the two passes yourself, the second without opening the first file, and run `agreement` with `--not-independent`. Tell Laura: the agreement figure then says little, and her spot-check carries the weight.
7. `python3 tools/wp.py agreement <slug> coded-synthesis`. Resolve each disagreement in `coded.csv` by the protocol's rule: fill `value`, set `agreed=resolved`, note the rule. If the coders disagree on more than about one item in five for a variable, the definition is the problem: tell Laura before going on. With a small corpus, read the agreement count, not the kappa.
8. **Spot-check.** `python3 tools/wp.py spotcheck <slug> coded-synthesis` draws 10% of items. Give Laura `spotcheck.csv` with the papers. She fills each verdict and may ask for a larger or smaller sample (`--pct N`). Act on every disagreement: correct `coded.csv`, and the codebook rule if it misled both coders.
9. **Analyse.** Write scripts in `data/coded-synthesis/analysis/` that read `coded.csv` and write tables to `outputs/`. Scripts are Python, run from the project folder, read from `data/coded-synthesis/` and write to `data/coded-synthesis/outputs/`. Any derived number the paper will quote (a difference, a ratio, a count) comes from a script output, never from arithmetic in the prose. Run `python3 tools/wp.py analysis-run <slug> coded-synthesis`.
10. **Logging method work.** You are the only writer at this stage, so use `wp.py add` directly (the JSON rule is for parallel research agents).
   - Source row for the coded corpus: `python3 tools/wp.py add <slug> sources --set title="Coded synthesis of <n> studies on <topic>" --set publisher="This paper's own analysis" --set url_or_ref=data/coded-synthesis/corpus.csv --set tier=1 --set read=full --set published=<today>`
   - Finding: `python3 tools/wp.py add <slug> ledger --set type=original-analysis --set method=coded-synthesis --set source_id=S-xxx --set claim="..." --set location=data/coded-synthesis/outputs/<file> --set sample_or_denominator="<n> studies" --set basis=measured --set does_not_show="..."`
   - `location` is ONE project-relative path: the output file the number can be read from.
   - Set `status=verified` only after `analysis-run` has passed and you have read the number in that output file.
11. `python3 tools/wp.py method-check <slug> coded-synthesis` must report "complete", and `python3 tools/wp.py ledger-check <slug>` must pass. Record the flow counts (found, screened, excluded by reason, included) in the research notes.
