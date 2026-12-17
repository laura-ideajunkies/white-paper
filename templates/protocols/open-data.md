# Protocol: open data reanalysis ({{TITLE}})

Drafted {{DATE}}. Approved at the protocol gate before any analysis.

## Question
{{The question, and this method's job in the paper}}

## Datasets
List each in `data/open-data/datasets.csv` (publisher, licence, wave, fieldwork dates, sample and base sizes, question wording, saved file under data/open-data/raw/).

| Dataset | Why it is needed | Published tables or record-level data |
|---|---|---|
| {{}} | {{}} | {{Record-level files usually need a registered person: Laura supplies them}} |

## Planned comparisons
{{Each cut or comparison, decided now. No fishing afterwards.}}

## Reporting rules
- Smallest base size reported: {{for example 50, and which base: unweighted, weighted or effective}}
- Scoping look taken before this protocol: {{which tables and base sizes were inspected, with no comparisons run}}
- Every figure carries its base, question wording and fieldwork date.
- Check each derived figure against the publisher's own headline numbers.
- Two surveys that ask different questions are shown side by side, never added or ranked.

## Analysis
Python scripts in `data/open-data/analysis/` read from `raw/` and write to `outputs/`. `wp.py analysis-run --check` must reproduce them.

## Limits to state in the paper
{{The project inherits the questions someone else asked; self-report; response rates; anything specific}}

## Amendments
None. (After approval, record any change here with the date, the reason and what had already been collected. Laura approves each one.)
