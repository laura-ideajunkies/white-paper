---
name: wp-draft
description: Draft the whitepaper from the approved outline and ledger. Use after /wp-outline.
---

Read `docs/playbook-rules.md` sections 3 and 4, `CLAUDE.md` conventions, `03-outline.md` and the ledger.

1. Write `04-draft.md` in UK English, plain and direct. Page one carries the conclusion, why it matters and the action.
2. Every statistic, expert view and case gets an `[E-xxx]` tag. Put each caveat next to its number. Phrase expert views as one practitioner's view, not as prevalence.
3. Label illustrative scenarios and practitioner interpretation in the text.
4. Show the tension where an expert or source cuts against the thesis.
5. Keep long background at the end. No filler section to reach a length.
6. Run `python3 tools/wp.py draft-check <slug>`. Fix every error. Review warnings (untagged figures, banned phrases) and fix or justify each.
7. Write in active voice. Name the actor in each sentence; keep passive only where the actor is unknown or irrelevant. Review the passive warnings from `draft-check`.
8. Run the `ai-ism-checker:ai-ism-checker` skill over the prose and apply fixes, then re-run `draft-check`.
