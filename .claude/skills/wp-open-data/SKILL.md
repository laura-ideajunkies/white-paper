---
name: wp-open-data
description: Reanalyse official or open datasets for a whitepaper project. Use after the protocol gate when the project's methods include open-data.
---

Precondition: protocol gate approved. Work only from `protocols/open-data.md`.

1. **Download** each dataset's published tables into `data/open-data/raw/`. Record-level files that need a registered user come from Laura.
2. **Register** each one: `python3 tools/wp.py add <slug> datasets --set title=... --set publisher=... --set url=... --set licence=... --set wave=... --set fieldwork=... --set sample=... --set question_wording="..." --set file=data/open-data/raw/<file>`.
3. **Analyse** with Python scripts in `data/open-data/analysis/`. Scripts are Python, run from the project folder, read from `data/open-data/` and write to `data/open-data/outputs/`. Any derived number the paper will quote (a difference, a ratio, a count) comes from a script output, never from arithmetic in the prose. Run only the comparisons in the protocol. Use the `dataviz` skill for charts.
4. **Check** each derived figure against the publisher's own headline numbers. If they differ, find out why before using either.
5. Respect the smallest base size in the protocol, and say which base it means (unweighted, weighted or effective). Report a suppressed or missing cell as suppressed; never estimate it. Never add or rank figures from surveys that ask different questions.
6. `python3 tools/wp.py analysis-run <slug> open-data`.
7. **Logging method work.** You are the only writer at this stage, so use `wp.py add` directly (the JSON rule is for parallel research agents).
   - Source row for the dataset (one row for each dataset, with its real publisher and URL in place of the values shown): `python3 tools/wp.py add <slug> sources --set title="<dataset title>" --set publisher="This paper's own analysis" --set url_or_ref=<dataset url> --set tier=1 --set read=full --set published=<today>`
   - Finding: `python3 tools/wp.py add <slug> ledger --set type=original-analysis --set method=open-data --set source_id=S-xxx --set claim="..." --set location=data/open-data/outputs/<file> --set sample_or_denominator="<base size and which base>" --set basis=measured --set does_not_show="..."`
   - `location` is ONE project-relative path: the output file the number can be read from.
   - Set `status=verified` only after `analysis-run` has passed and you have read the number in that output file.
   In `does_not_show`, give the limit: question wording, self-report, population.
8. `python3 tools/wp.py method-check <slug> open-data` must report "complete", and `python3 tools/wp.py ledger-check <slug>` must pass.
