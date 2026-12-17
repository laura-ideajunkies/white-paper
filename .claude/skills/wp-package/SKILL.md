---
name: wp-package
description: Produce the reader-owned action asset (worksheet) and the methods note. Use after the audit is resolved.
---

1. Read the brief's reader-owned action and the draft. Build `07-action-asset.md` as a standalone page: fill-in fields that map to the paper's decisions, a one-line instruction for each field, and an optional commercial CTA only if the brief has one, framed around bringing the completed sheet to a discussion of one gap rather than a generic demo.
2. Fill `06-methods-note.md` from `source-log.csv`, the ledger, the protocols and each method's corpus table. For each method used, state what was searched or sampled, the counts found, excluded (by reason) and included, how the coding was checked (agreement rate from `agreement.json`, size and result of Laura's spot-check), and its limits. Also state: who commissioned it, how many sources by tier and date range, how they were found, the contributor mix (roles, not private details beyond what permission allows), and limitations. Do not imply interviews measure prevalence.
3. Suggest the short entry point (summary) and which format is gated, if the brief says. Do not invent conversion claims.
4. Write all of this in active voice, then run `ai-ism-checker:ai-ism-checker` over the worksheet, CTA, methods note and any summary copy.
5. Give the designer a hierarchy: heading levels, labelled boxes, caption and source per figure, worksheet as a standalone page.
