---
name: wp-coded-synthesis
description: Run a coded synthesis (systematic review with coding) for a whitepaper project. Use after the protocol gate when the project's methods include coded-synthesis.
---

Precondition: protocol gate approved. Work only from `protocols/coded-synthesis.md`. If the protocol proves unworkable, stop and tell Laura; do not improvise a new one.

1. **Search.** Run the documented search exactly as written (OpenAlex API by default: `https://api.openalex.org/works?search=...`). Save the raw results under `data/coded-synthesis/search/` with the date and the query.
2. **Corpus table.** Add every result: `python3 tools/wp.py add <slug> corpus --method coded-synthesis --set item="<citation>" --set where_found="<query>" --set url_or_ref=<doi or url>`.
3. **Screen** in two stages against the protocol. Set `decision=included|excluded` and a `reason` for every exclusion.
4. **Full text.** Obtain each included paper (open repositories, Consensus, SciSpace, Wiley where connected). Save it under `data/coded-synthesis/papers/` and set `full_text=yes` and `file=`. A paper you can read only as an abstract is excluded with reason "abstract only". It can still be cited in the literature review.
5. **Pilot the codebook** on about ten papers, revise once, mark it frozen.
6. **Code twice.** Launch two `coder` agents in parallel. Coder A writes `coding-A.csv`, coder B writes `coding-B.csv`. Give each the codebook, the corpus table and the papers. Never give one coder the other's file.
7. `python3 tools/wp.py agreement <slug> coded-synthesis`. Resolve each disagreement in `coded.csv` by the protocol's rule: fill `value`, set `agreed=resolved`, note the rule. If agreement on a variable is poor (kappa under about 0.6), the definition is the problem: tell Laura before going on.
8. **Spot-check.** `python3 tools/wp.py spotcheck <slug> coded-synthesis` draws 10% of items. Give Laura `spotcheck.csv` with the papers. She fills each verdict and may ask for a larger or smaller sample (`--pct N`). Act on every disagreement: correct `coded.csv`, and the codebook rule if it misled both coders.
9. **Analyse.** Write scripts in `data/coded-synthesis/analysis/` that read `coded.csv` and write tables to `outputs/`. Run `python3 tools/wp.py analysis-run <slug> coded-synthesis`.
10. **Ledger.** Add each finding: `type=original-analysis`, `method=coded-synthesis`, `location=` the output file, `sample_or_denominator=` the number of studies, `does_not_show=` its limit. Log the corpus as a source first.
11. `python3 tools/wp.py method-check <slug> coded-synthesis` must report "complete". Record the flow counts (found, screened, excluded by reason, included) in the research notes.
