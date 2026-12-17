---
name: wp-open-data
description: Reanalyse official or open datasets for a whitepaper project. Use after the protocol gate when the project's methods include open-data.
---

Precondition: protocol gate approved. Work only from `protocols/open-data.md`.

1. **Download** each dataset's published tables into `data/open-data/raw/`. Record-level files that need a registered user come from Laura.
2. **Register** each one: `python3 tools/wp.py add <slug> datasets --set title=... --set publisher=... --set url=... --set licence=... --set wave=... --set fieldwork=... --set sample=... --set question_wording="..." --set file=data/open-data/raw/<file>`.
3. **Analyse** with Python scripts in `data/open-data/analysis/`. Scripts read from `raw/` and write tables or charts to `outputs/`. Run only the comparisons in the protocol. Use the `dataviz` skill for charts.
4. **Check** each derived figure against the publisher's own headline numbers. If they differ, find out why before using either.
5. Respect the smallest base size in the protocol. Never add or rank figures from surveys that ask different questions.
6. `python3 tools/wp.py analysis-run <slug> open-data`.
7. **Ledger.** Log each dataset in the source log, then add each finding: `type=original-analysis`, `method=open-data`, `location=` the script or output file, `sample_or_denominator=` the base, `does_not_show=` its limit (question wording, self-report, population).
8. `python3 tools/wp.py method-check <slug> open-data` must report "complete".
