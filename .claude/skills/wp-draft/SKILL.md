---
name: wp-draft
description: Draft the whitepaper from the approved outline and ledger. Use after /wp-outline.
---

Read `docs/playbook-rules.md` sections 3 and 4, `CLAUDE.md` conventions, `03-outline.md` and the ledger.

1. Write `04-draft.md` in UK English, plain and direct. Page one carries the conclusion, why it matters and the action.
2. Every statistic, expert view and case gets an `[E-xxx]` tag. Put each caveat next to its number. Phrase expert views as one practitioner's view, not as prevalence.
3. Report original analysis with its method, its sample and its limit beside the figure ("of the 35 frameworks we coded, ..."). Follow the brief's data plan on what is named, anonymised or aggregated. Never do arithmetic in the prose: a difference or ratio the paper quotes has its own ledger row, from a script output.
4. Label illustrative scenarios and practitioner interpretation in the text.
5. Show the tension where an expert or source cuts against the thesis.
6. Keep long background at the end. No filler section to reach a length.
7. Run `python3 tools/wp.py draft-check <slug>`. Fix every error. Review warnings (untagged figures, banned phrases) and fix or justify each.
8. Write in active voice. Name the actor in each sentence; keep passive only where the actor is unknown or irrelevant. Review the passive warnings from `draft-check`.
9. Run the `ai-ism-checker:ai-ism-checker` skill over the prose and apply fixes, then re-run `draft-check`.
10. Give Laura the reader copy, never the tagged file: `python3 tools/wp.py endnotes <slug> --version vN` replaces the `[E-xxx]` tags with numbered endnotes. Convert it to Word with `pandoc` if she wants to share it.
