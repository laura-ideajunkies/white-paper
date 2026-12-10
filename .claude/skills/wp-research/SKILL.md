---
name: wp-research
description: Run desk research and expert-commentary review for a whitepaper project and build the evidence ledger. Use after the brief gate is approved.
---

Precondition: `python3 tools/wp.py status <slug>` shows brief=yes. If not, stop.

1. From the brief's decision statement, write 4 to 8 research questions: what the evidence says about the reader's starting point, scale of the problem, what changes outcomes, what readers can do, and what a sceptic would say. Add the question "what would make the intended insight wrong?".
2. Launch one `source-scout` agent per question, in parallel, each with the slug, its question and the evidence bar.
3. Launch one `transcript-analyst` agent if the brief names experts, transcripts, files in `sources/` or findings topics.
4. Read what comes back. Do not trust the summaries: open `source-log.csv` and `evidence-ledger.csv`, spot-check at least a third of the statistics by re-opening the source, and fix or reject rows that do not hold. Set `status=verified` only after you have seen the figure in the source: `python3 tools/wp.py set <slug> ledger E-xxx status=verified`.
5. Run `python3 tools/wp.py ledger-check <slug>` and fix every error.
6. Write `01-research-notes.md`: evidence by theme, what each expert adds, contradictions, gaps, sources set aside. Keep gaps as gaps.
7. Report to Laura: counts, strongest findings, contradictions, gaps, and outstanding permissions. Then `/wp-thesis`.
