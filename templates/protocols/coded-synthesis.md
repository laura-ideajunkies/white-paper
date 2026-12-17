# Protocol: coded synthesis ({{TITLE}})

Drafted {{DATE}}. Approved at the protocol gate before any searching or coding. A coded synthesis is a systematic review with coding. Call it a meta-analysis only if studies report effect sizes that can be pooled.

## Question
{{The question this synthesis answers, and its job in the paper}}

## Search
- Indexes for the documented search (repeatable): {{OpenAlex and Semantic Scholar by default; PubMed Central for health topics, or as a full-text route when publishers block access; arXiv only if preprints are acceptable, since they are not peer-reviewed}}
- Tool: `tools/wp_search.py`, with every run saved to `data/coded-synthesis/search/`
- Search strings: {{exact strings}}
- Date range and languages: {{}}
- Other routes: {{citation chaining with `wp_search.py chain` from each included paper; hand-picked seeds from the literature review}}
- Access tools for full text: {{Consensus / SciSpace / Wiley / open repositories}}
- Access trial: {{the two or three sample papers you tried to open by this route, and the result. If the route fails, change it now, before approval.}}

## Inclusion and exclusion
- Include: {{study types, populations, countries, years}}
- Exclude: {{}}
- Full text only. A paper read as an abstract is excluded from coding (reason: abstract only) and counted in the flow. It may still inform the literature review.

## Screening
1. Title and abstract against the rules above.
2. Full text against the rules above.
Record every item in `data/coded-synthesis/corpus.csv` with its decision and reason.

## Quality rating
{{The scale used for each study, for example design, sample and transparency, each rated high / medium / low, with the rule for each}}

## Codebook
Variables to extract are defined in `data/coded-synthesis/codebook.md`. Pilot on about ten papers, revise once, then freeze.

## Coding and checks
- Two coders work independently. Coder B never sees coder A's file.
- Disagreements are settled by this rule: {{for example: re-read the passage; the lead decides against the codebook definition and records why}}
- Laura spot-checks a sample (10% to start; she can raise or lower it after seeing the sample).

## Analysis plan
{{The tables and comparisons to produce, decided now. Scripts live in data/coded-synthesis/analysis/.}}

## Limits to state in the paper
{{Search and codebook bound the result; publication bias; anything specific}}

## Amendments
None. (After approval, record any change here with the date, the reason and what had already been collected. Laura approves each one.)
