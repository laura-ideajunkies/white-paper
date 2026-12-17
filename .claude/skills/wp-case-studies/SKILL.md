---
name: wp-case-studies
description: Select and write up case studies for a whitepaper project against a fixed set of questions. Use after the protocol gate when the project's methods include case-studies.
---

Precondition: protocol gate approved. Work only from `protocols/case-studies.md`.

1. **List candidates.** Add each: `python3 tools/wp.py add <slug> corpus --method case-studies --set item="<case>" --set where_found="<how>"`.
2. **Select** against the protocol's rules. Set `decision=included|excluded` and record the `reason` for both, so a reader can see the cases were not chosen to fit the thesis.
3. **Research each case** from primary accounts first. Log every source in the source log and every fact in the ledger: `type=case`, `method=case-studies`, with what the source does not show. A workaround being used does not show it was planned.
4. **Write each case** from `data/case-studies/case-template.md` into `data/case-studies/cases/<corpus id>.md`, answering the protocol's fixed questions in order. Tag every fact with its ledger row.
5. **Compare across cases.** Build the comparison table planned in the protocol and add what it shows to the ledger as `type=original-analysis`, `method=case-studies`, `location=` the comparison file.
6. Apply the data plan: cases drawn from confidential material are anonymised on the way in.
7. `python3 tools/wp.py method-check <slug> case-studies` must report "complete".

A case shows what happened once. Never present one as typical.
