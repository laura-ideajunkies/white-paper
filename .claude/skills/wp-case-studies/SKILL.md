---
name: wp-case-studies
description: Select and write up case studies for a whitepaper project against a fixed set of questions. Use after the protocol gate when the project's methods include case-studies.
---

Precondition: protocol gate approved. Work only from `protocols/case-studies.md`.

1. **List candidates.** Add each: `python3 tools/wp.py add <slug> corpus --method case-studies --set item="<case>" --set where_found="<how>"`.
2. **Select** against the protocol's rules. Set `decision=included|excluded` and record the `reason` for both, so a reader can see the cases were not chosen to fit the thesis.
   Change a row with `python3 tools/wp.py set <slug> corpus C-001 --method case-studies decision=included` (several `key=value` pairs are fine).
3. **Research each case** from primary accounts first. You are the only writer at this stage, so use `wp.py add` directly. Log each source (`python3 tools/wp.py add <slug> sources --set title=... --set publisher=... --set url_or_ref=<url> --set published=<date> --set tier=1 --set read=full`) and each fact (`python3 tools/wp.py add <slug> ledger --set type=case --set method=case-studies --set source_id=S-xxx --set claim="..." --set location="<page or section>" --set basis=reported --set permission=n/a --set does_not_show="..."`). Use `permission=needed` where the case comes from someone's private account. Mark a fact `verified` once you have read it in the source. A workaround being used does not show it was planned.
4. **Write each case** from `data/case-studies/case-template.md` into `data/case-studies/cases/<corpus id>.md`, answering the protocol's fixed questions in order. Tag every fact with its ledger row.
5. **Compare across cases.** Write the comparison table planned in the protocol to `data/case-studies/outputs/comparison.md`. Log it as a source (`--set title="Cross-case comparison of <n> cases" --set publisher="This paper's own analysis" --set url_or_ref=data/case-studies/outputs/comparison.md --set tier=1 --set read=full --set published=<today>`), then add what it shows to the ledger as `type=original-analysis`, `method=case-studies`, `source_id=` that row, `location=data/case-studies/outputs/comparison.md`, `sample_or_denominator="<n> cases"`, with its limit.
6. Apply the data plan: cases drawn from confidential material are anonymised on the way in.
7. `python3 tools/wp.py method-check <slug> case-studies` must report "complete", and `python3 tools/wp.py ledger-check <slug>` must pass.

A case shows what happened once. Never present one as typical.
